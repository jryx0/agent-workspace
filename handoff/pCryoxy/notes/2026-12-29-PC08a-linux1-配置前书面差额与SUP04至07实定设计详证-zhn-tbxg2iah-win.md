---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置前书面差额与 `SUP-04` 至 `SUP-07` 实定设计（回应 G `12f32d69`）

> **文书声明**：本文件严格依据 G 裁定 `12f32d69606b72547d40eff168b28a04e90c6f90`（`2026-12-29 11:54 UTC+8`）整理，仅补配置前书面差额并完成 `SUP-06` 同批只启动一次之 P1 纸面闭环。**未获配置、还原实证、六项环境验收、空载预演或产品运行授权；不登录、不开机、不动集成服务或检查点、不下载、不配置；不开 `#pc08a-vm-ops`，原实施停写，独验停验。**
> 全文严格区分：**【已知事实】**、**【来源】**、**【拟定设计】**、**【后验项】**、**【缺口 / 待所有者最小决策项】**。

---

## 1. 定位、签认承接与时序口径

- **【已知事实】**：G `12f32d69` 已收 `faf9e0de84b48b1704ce9c1ebb7eb9a1bf74a849`（详证 SHA-256 `7c0fa6c5c894b00d7254c352eb44447b48bd361997b9dd4aa291101d3dbd0846`）所载 `10:51 UTC+8` 所有者签认、独占及接入、`EV-BASE-01`~`06`。`PC08-VM01` 仍为候选。
- **【已知事实】顺序与保留口径（以 G `12f32d69` 为准）**：`09:13` 已安装系统采 `SUP-03`（内核 `6.8.0-139-generic`）→ 正常关机 → 宿主移除光驱并核 `Off`、0 网卡、0 光驱 → `09:14:16` 建标准点 `SNAP-00-CLEAN-OS`（`已创建，未验证`）。`09:01:42` 自动点单列。保留流程偏差、两处检查点、当前磁盘链及全部历史缺口（宿主独占审计与策略快照、`09:13` IPv6 路由、原件摘要、来宾关机秒级记录、`03`/`04` 细粒度秒序），不补造、不重签、不以新观测补过去。
- **【来源】产品只读定位**：双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88`，组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`（`crates/plugin-xray/src/supervisor.rs` SHA-256 `fb34074b81dc73b2d4002eb27cacc37e3c471d9dfcf3e8f9609d129e61c00d3c`）。

---

## 2. P1 闭环 · `SUP-06` 同批只启动一次（含 `fsync(2)` 与跨还原防重放）

### 2.1 消除 `faf9e0d` 第 86 行 TOCTOU 竞争（【拟定设计】）

1. **入口预查仅作早拒**：固定无参入口 `<ops-entry-root>/bin/pc08-run-batch` 进入时仅可做只读预检以快速拒绝明显无效请求，**预检结论不得作为放行依据**。
2. **互斥覆盖全周期**：入口在任何状态判定前获取唯一独占锁 `flock -x -n`（锁文件 `<ext-log-root>/batch.lock`），并持续持有直至目标进程收取归零（`<target-slice>` `TasksCurrent=0`）且终态账本落盘完毕后才释放。
3. **锁内复核 + 首次启动前原子排他持久占用**：取得互斥锁后，在锁内重新读取当前静态白名单（`APPROVED_ENV=PC08-VM01`、`APPROVED_COMMIT`、`WINDOW_UTC8`、`ACTIVE_BATCH_ID`）与账本目录；在首次可能调用 `systemctl start` 前，以 `O_CREAT | O_EXCL | O_WRONLY`（`0600`）原子排他创建 `<consumed-ledger>/<BATCH-ID>.claimed`，写入批次元数据后依次执行 **`fsync(file_fd)` 与 `fsync(dir_fd)`**（依据 [Linux `fsync(2)`](https://man7.org/linux/man-pages/man2/fsync.2.html)，保证新文件与目录项均持久落盘）。
4. **三态分离与故障停报（宁可零启动也不重发）**：严格分离 `.claimed`（已占用/已消费）、`.result`（执行结果）与 `.cleared`（收取归零清场完成），每项均单独写后 `fsync` 文件及目录。写入、`fsync` 或确认结果任一不明，立即停报退出，按已占用隔离，绝不自动重试或补发。

### 2.2 跨检查点还原防重放（【拟定设计】）

- **快照外外部账本**：由 `ROLE-OPS-OWNER` 在 [Hyper-V 检查点](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/checkpoints) 作用域之外的 `<ext-evidence-vault>/batch-registry/registry.jsonl` 登记唯一 `BATCH-ID`、批准提交号、独占 UTC+8 窗口与终态（`ISSUED` / `CONSUMED` / `REVOKED`）。该外部账本**绝不挂载或暴露给来宾，不借 KVP、共享目录、网络或目标访问传输**。
- **还原后保持不可启动**：当执行检查点还原（如回退至 `SNAP-00-CLEAN-OS` 或后续 `SNAP-01`）时，所有者先在外部账本将旧 `BATCH-ID` 标为 `REVOKED`；还原后的来宾若无入口（`SNAP-00`）则天然不可启动，若含配置则其静态只读白名单（`0444`）保持禁用态 `ACTIVE_BATCH_ID=""`，入口在锁内复核即被 `ERR_BATCH_DISABLED` 拒绝，直至所有者另行核准全新 `BATCH-ID`、版本与独占窗口。

### 2.3 六类并发与故障场景纸面时序表（【拟定设计】）

| 场景 | 前置与交错顺序 | 互斥与落盘关键点 | 目标启动次数 | 来宾 / 外部账本终态 | 预期判定与停报规则 |
|---|---|---|---|---|---|
| 1. 并发申请 | A、B 同时通过入口早拒 | A 先得 `flock`，B 非阻塞 `flock -n` 立即失败退出 | `1`（仅 A） | `.claimed`+`.result`+`.cleared` / `CONSUMED` | A 放行 1 次，B 入口拒（`ERR_LOCK_CONCURRENT`） |
| 2. 延后取锁 | A、B 同见未消费；A 先得锁完成并放锁，B 延后取锁 | B 进锁后复核 `.claimed` 已存在 | `1`（仅 A） | `.claimed`+`.result`+`.cleared` / `CONSUMED` | B 锁内拒（`ERR_BATCH_ALREADY_CONSUMED`），彻底消除 4/6 双放行反例 |
| 3. 登记中断 | A 取锁后创建 `.claimed`，在 `fsync(file_fd)` 或 `fsync(dir_fd)` 前/中掉电或失败 | 目标尚未启动；若 `.claimed` 已出现或结果不明即按已占用隔离 | `0` | 外部置 `REVOKED/FAILED`；来宾保持 `.claimed` 或缺口 | 立即停报，**宁可零启动不重试** |
| 4. 启动后中断 | `.claimed`+`dir fsync` 已落盘，目标已启动但控制者异常或超时中断 | 互斥在进程退出时释放，但 `.claimed` 持久存在；外层人工核 `<target-slice>` 清理 | `1` | 有 `.claimed`，无 `.cleared` / 外部标 `FAILED` | 后续重入在锁内因 `.claimed` 存在直接拒；停报排障 |
| 5. 放锁重入 | A 正常结束（`.cleared` 落盘且 `flock` 释放），同 `BATCH-ID` 再次调用入口 | 入口取锁后锁内复核见 `.claimed` / `.result` / `.cleared` | `1`（仅首轮） | 三态完整 / `CONSUMED` | 入口直接拒绝（`ERR_BATCH_ALREADY_CONSUMED`） |
| 6. 检查点还原 | 来宾回滚至旧检查点（来宾内 `.claimed` 随磁盘链回退消失） | 外部 `<ext-evidence-vault>` 独立留存 `CONSUMED/REVOKED`；还原后来宾白名单 `ACTIVE_BATCH_ID=""` | `0`（还原后） | 外部 `REVOKED`；来宾待新批 | 旧批不可启动，须所有者另批全新 `BATCH-ID` |

---

## 3. `SUP-04` · 离线载体、依赖增删与 `apt-secure(8)` 校验链

| 项 | 内容与分级标识 |
|---|---|
| 发行版与架构 | **【已知事实】**：`Ubuntu 24.04.5 LTS (noble)`、`amd64` / `x86_64` GNU（来源：`dc21ae2` `SUP-03`）。 |
| 拟用包与精确版本 | **【拟定设计 / 公开参考，未下载未验签】**：`bubblewrap` 版本 `0.9.0-1ubuntu0.3`（`noble-updates/main`，非 `setuid`）。 |
| 依赖增删设计 | **【拟定设计】**：`Depends`：`libc6 (>= 2.38)`、`libcap2 (>= 1:2.10)`、`libselinux1 (>= 3.1~)`（预计基线已预装，配置前先以 `dpkg-query -W` 核实；缺项则补同源精确版本 `.deb`）。`Recommends`：`procps`（`dpkg -i` 不自动拉取）。 |
| `apt-secure(8)` 全链路校验 | **【拟定设计】**（依据 [Debian `apt-secure(8)`](https://manpages.debian.org/bookworm/apt/apt-secure.8.en.html)）：(1) 所有者离线核对 Ubuntu Archive Automatic Signing Key (2018) 完整 GPG 指纹；(2) `gpgv` 验签 `noble-updates` 的 `InRelease`（或 `Release`+`Release.gpg`）；(3) 自已验签索引核对 `main/binary-amd64/Packages.xz` SHA-256；(4) 自已验签 `Packages` 核对 `bubblewrap_0.9.0-1ubuntu0.3_amd64.deb`（及任何缺失依赖 `.deb`）的精确 SHA-256；(5) 经只读离线介质挂载导入虚机，`dpkg -i` 后即断开介质。 |
| 缺口与后验项 | **【缺口】**：当前尚未下载 `.deb` 与索引，精确索引 SHA-256 与逐包 SHA-256 待所有者离线下载验签后补齐。**【后验项】**：安装后 `/usr/bin/bwrap` 权限（非 `setuid`，`0755`）、`getcap /usr/bin/bwrap` 为空、二进制实算 SHA-256、`dpkg-query` 实际包增删差额。 |

---

## 4. `SUP-05` · 单条定向 AppArmor 策略正文、设计摘要与冲突/拒绝依据

- **【拟定设计】策略文本**（路径 `/etc/apparmor.d/pc08-target-exec`，程序实算 LF SHA-256：`883962913a0781032b5efade806194b6380c9e0233cdc2fe1ed286f6eed8d1f2`）：

```apparmor
abi <abi/4.0>,
include <tunables/global>

profile pc08-target-exec /opt/pc08-ops/bin/pc08-target-exec flags=(enforce) {
  include <abstractions/base>

  userns,

  /opt/pc08-ops/bin/pc08-target-exec rix,
  /usr/bin/bwrap rix,
  /usr/bin/env ix,
  /bin/sh ix,
  /usr/bin/dash ix,

  /var/lib/pc08-target/ rw,
  /var/lib/pc08-target/** rwk,
  /opt/pc08-ops/sentinels/ro-entry.sentinel r,
  /opt/pc08-ops/sentinels/aa-deny.sentinel r,

  deny /var/log/pc08-ext/** rwxklm,
  deny /opt/pc08-ops/** wkl,
  deny /home/** rwxklm,
  deny /root/** rwxklm,
  deny /run/systemd/** rwxklm,
  deny /run/dbus/** rwxklm,
  deny /etc/sudoers* rwxklm,

  network inet stream,
  network inet6 stream,
  deny network raw,
  deny network packet,
}
```

- **【拟定设计】入口约束、通用调用拒绝与冲突依据**：
  - **执行链约束**：仅按精确路径绑定 `/opt/pc08-ops/bin/pc08-target-exec`（无 `flags=(unconfined)`），子进程 `/usr/bin/bwrap` 经 `rix` 继承同一受限 `enforce` 策略；仅在该策略域内授予 `userns`，并显式拒绝 `/var/log/pc08-ext/**`、`/opt/pc08-ops/** w`、`/home/**`、`/root/**`、`/run/systemd/**`、`/run/dbus/**` 及 `raw`/`packet` 套接字。
  - **通用调用拒绝依据**：保持 `kernel.apparmor_restrict_unprivileged_userns=1` 不放宽；非经固定入口直接调用 `/usr/bin/bwrap --unshare-user` 时，因路径不匹配 `pc08-target-exec`，受全局 `userns` 限制拦截（`EPERM`）。
  - **【缺口 / 待核实项】与【后验项】**：配置前需只读核查 `PC08-VM01` `/etc/apparmor.d/` 现有策略（确认是否已有 `bwrap-userns-restrict` 或冲突 profile，当前标 **`缺口`**）。安装后需**【后验项】**：`aa-status` 显示 `pc08-target-exec` 处于 `enforce`、运行态 `/proc/<pid>/attr/current` 实际附着、通用直调 `bwrap` 被拒、零策略冲突。

---

## 5. `SUP-06` · 固定无参授权、双单元与入口文本及摘要、三主体三根与五项裁定落点

### 5.1 固定无参授权与三主体三根权限（【拟定设计】）

- **固定无参授权**（`/etc/sudoers.d/pc08-ops`，`0440`，SHA-256 `ba6b845fb0752b930c45673da5dd6b5a3fc52958c5e5a64a717b2c3467799f08`）：
```sudoers
Defaults:ROLE-OPS-CTRL env_reset, !setenv, secure_path="/usr/sbin:/usr/bin:/sbin:/bin"
ROLE-OPS-CTRL ALL=(root) NOPASSWD: /opt/pc08-ops/bin/pc08-run-batch ""
```
- **三主体**：`ROLE-OPS-CTRL`（控制者，仅可执行无参 `sudo /opt/pc08-ops/bin/pc08-run-batch ""`）、`ROLE-TARGET-LOWPRIV`（低权目标，`/usr/sbin/nologin`、`Linger=no`、无 `sudo`）、基础维护用户（日常维护，不参与批运行）。
- **三根分离**：`<ops-entry-root>`=`/opt/pc08-ops`（`root:root 0755`，入口脚本 `0750`，哨兵只读）；`<target-run-root>`=`/var/lib/pc08-target`（`ROLE-TARGET-LOWPRIV:ROLE-TARGET-LOWPRIV 0700`）；`<ext-log-root>`=`/var/log/pc08-ext`（`root:ROLE-OPS-CTRL 0750`，目标无任何权限）。

### 5.2 双单元与固定入口文本及程序实算 SHA-256（【拟定设计】）

1. **`pc08-ctrl.slice`**（SHA-256：`f801b6362d0b14a953caff016376fc210fb6d6e19be654156485a6ecd0902bfc`）：
```ini
[Unit]
Description=PC08 Controller Slice (Static)
Before=slices.target

[Slice]
CPUAccounting=yes
MemoryAccounting=yes
TasksAccounting=yes
```
2. **`pc08-ctrl.service`**（SHA-256：`c3ec65693325c743965f35d1f2a08a6585676ff93fbb6bf9f704d8589fec52f8`）：
```ini
[Unit]
Description=PC08 Isolated Batch Controller (No-Arg Static)
After=systemd-journald.service
Wants=pc08-ctrl.slice

[Service]
Type=oneshot
Slice=pc08-ctrl.slice
ExecStart=/opt/pc08-ops/bin/pc08-run-batch
StandardOutput=journal
StandardError=journal
TimeoutStartSec=120s
```
3. **`pc08-target.slice`**（持久化独立控制域，SHA-256：`f8cb3bb2486006ad5191f22720fcc672134ac6351bb7219f0516ffb37d052923`）：
```ini
[Unit]
Description=PC08 Isolated Target Persistent Slice
Before=slices.target

[Slice]
CPUAccounting=yes
MemoryAccounting=yes
TasksAccounting=yes
```
4. **`pc08-target.service`**（SHA-256：`7f435e0a4802eac874c72ab13c46384498968c2b27a8180b7b5c306e37087baf`）：
```ini
[Unit]
Description=PC08 Isolated Low-Priv Target Unit (No-Arg Static)
After=pc08-target.slice
Requires=pc08-target.slice

[Service]
Type=exec
Slice=pc08-target.slice
User=ROLE-TARGET-LOWPRIV
Group=ROLE-TARGET-LOWPRIV
NoNewPrivileges=yes
KillMode=control-group
TimeoutStartSec=15s
RuntimeMaxSec=30s
TimeoutStopSec=10s
WorkingDirectory=/var/lib/pc08-target
ExecStart=/opt/pc08-ops/bin/pc08-target-exec
StandardOutput=append:/var/lib/pc08-target/target.stdout.log
StandardError=append:/var/lib/pc08-target/target.stderr.log
```
5. **`/opt/pc08-ops/bin/pc08-run-batch`**（控制者固定无参入口，SHA-256：`ff016adcf46286b07ae917ba46c80f783a1022b33b5b81888cee48d509221210`）：
```bash
#!/usr/bin/env bash
set -euo pipefail

# Fail-closed: strictly zero arguments allowed
if [ "$#" -ne 0 ]; then
  echo "ERR_ARGS_FORBIDDEN" >&2
  exit 64
fi

WHITELIST="/opt/pc08-ops/etc/active-batch.conf"
LOCK_FILE="/var/log/pc08-ext/batch.lock"
LEDGER_DIR="/var/log/pc08-ext/ledger"
LOG_ROOT="/var/log/pc08-ext"
TARGET_UNIT="pc08-target.service"
TARGET_SLICE="pc08-target.slice"

# Pre-check is early-reject only; authoritative check happens inside flock
[ -r "$WHITELIST" ] || { echo "ERR_NO_WHITELIST" >&2; exit 65; }

exec 9>"$LOCK_FILE"
flock -x -n 9 || { echo "ERR_LOCK_CONCURRENT" >&2; exit 73; }

# Authoritative re-verification inside mutex
# shellcheck disable=SC1090
source "$WHITELIST"
[ "${APPROVED_ENV:-}" = "PC08-VM01" ] || { echo "ERR_ENV_MISMATCH" >&2; exit 65; }
[ -n "${ACTIVE_BATCH_ID:-}" ] || { echo "ERR_BATCH_DISABLED" >&2; exit 65; }
[ -n "${APPROVED_COMMIT:-}" ] || { echo "ERR_NO_COMMIT" >&2; exit 65; }
[ -n "${WINDOW_UTC8:-}" ] || { echo "ERR_NO_WINDOW" >&2; exit 65; }

CLAIMED_FILE="${LEDGER_DIR}/${ACTIVE_BATCH_ID}.claimed"
RESULT_FILE="${LEDGER_DIR}/${ACTIVE_BATCH_ID}.result"
CLEARED_FILE="${LEDGER_DIR}/${ACTIVE_BATCH_ID}.cleared"

if [ -e "$CLAIMED_FILE" ] || [ -e "$RESULT_FILE" ] || [ -e "$CLEARED_FILE" ]; then
  echo "ERR_BATCH_ALREADY_CONSUMED" >&2
  exit 74
fi

# Atomic O_CREAT|O_EXCL occupancy record + file & directory fsync before any launch
python3 - "$CLAIMED_FILE" "$LEDGER_DIR" "$ACTIVE_BATCH_ID" "$APPROVED_COMMIT" "$WINDOW_UTC8" <<'PY'
import os, sys, time
claimed, ledger_dir, batch_id, commit, window = sys.argv[1:6]
flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
fd = os.open(claimed, flags, 0o600)
try:
    payload = f"batch={batch_id}\ncommit={commit}\nwindow={window}\nt_accept_ns={time.monotonic_ns()}\n".encode()
    os.write(fd, payload)
    os.fsync(fd)
finally:
    os.close(fd)
dfd = os.open(ledger_dir, os.O_RDONLY)
try:
    os.fsync(dfd)
finally:
    os.close(dfd)
PY

# t_accept monotonic clock starts; first 15s shared: pre-enable evidence + baseline=0 + start + ready
T_ACCEPT_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
BATCH_DIR="${LOG_ROOT}/${ACTIVE_BATCH_ID}"
mkdir -m 0700 -p "$BATCH_DIR"

# Pre-launch baseline sampling: target slice must have 0 PIDs
PRE_PIDS=$(systemctl show -p TasksCurrent --value "$TARGET_SLICE" 2>/dev/null || echo "ERR")
echo "pre_slice_tasks=${PRE_PIDS}" > "${BATCH_DIR}/timeline.log"
[ "$PRE_PIDS" = "0" ] || { echo "ERR_NONZERO_BASELINE" >&2; exit 75; }

# Start target unit (Type=exec) and wait for independent readiness <= t_accept + 15s
systemctl start "$TARGET_UNIT"
READY_OK=0
while true; do
  NOW_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
  ELAPSED_MS=$(( (NOW_NS - T_ACCEPT_NS) / 1000000 ))
  if [ "$ELAPSED_MS" -gt 15000 ]; then
    break
  fi
  if [ -f "/var/lib/pc08-target/${ACTIVE_BATCH_ID}.ready" ]; then
    READY_OK=1
    echo "ready_elapsed_ms=${ELAPSED_MS}" >> "${BATCH_DIR}/timeline.log"
    break
  fi
  sleep 0.1
done

if [ "$READY_OK" -ne 1 ]; then
  systemctl stop "$TARGET_UNIT" || true
  echo "ERR_READY_TIMEOUT" >&2
  exit 76
fi

# Wait for natural completion or 30s RuntimeMaxSec; outer 10s monotonic stop cap; 120s total cap
STOP_STARTED=0
STOP_START_NS=0
while true; do
  NOW_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
  TOTAL_MS=$(( (NOW_NS - T_ACCEPT_NS) / 1000000 ))
  if [ "$TOTAL_MS" -gt 120000 ]; then
    echo "ERR_TOTAL_120S_TIMEOUT" >&2
    exit 77
  fi
  STATE=$(systemctl show -p ActiveState --value "$TARGET_UNIT")
  TASKS=$(systemctl show -p TasksCurrent --value "$TARGET_SLICE")
  echo "t_ms=${TOTAL_MS} state=${STATE} tasks=${TASKS}" >> "${BATCH_DIR}/timeline.log"
  if [ "$STATE" = "inactive" ] || [ "$STATE" = "failed" ]; then
    if [ "$TASKS" = "0" ]; then
      break
    fi
  fi
  if [ "$STATE" = "deactivating" ]; then
    if [ "$STOP_STARTED" -eq 0 ]; then
      STOP_STARTED=1
      STOP_START_NS="$NOW_NS"
    else
      STOP_MS=$(( (NOW_NS - STOP_START_NS) / 1000000 ))
      if [ "$STOP_MS" -gt 10000 ]; then
        echo "ERR_STOP_10S_TIMEOUT" >&2
        exit 78
      fi
    fi
  fi
  sleep 0.2
done

# 15s local persist & pre-export SHA-256 manifest
(cd "$BATCH_DIR" && sha256sum timeline.log > "${BATCH_DIR}/manifest.sha256")
python3 - "$RESULT_FILE" "$CLEARED_FILE" "$LEDGER_DIR" <<'PY'
import os, sys, time
res, clr, ldir = sys.argv[1:4]
for path, tag in ((res, "result=ok"), (clr, "cleared=tasks0")):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.write(fd, f"{tag}\nts_ns={time.monotonic_ns()}\n".encode())
        os.fsync(fd)
    finally:
        os.close(fd)
dfd = os.open(ldir, os.O_RDONLY)
try:
    os.fsync(dfd)
finally:
    os.close(dfd)
PY
```
6. **`/opt/pc08-ops/bin/pc08-target-exec`**（目标封装入口，SHA-256：`3bf7144de051452c33568e1343c17bfad3a5c9da637d68cc581eed35ee98403e`）：
```bash
#!/usr/bin/env bash
set -euo pipefail

# Confined by AppArmor profile pc08-target-exec (/etc/apparmor.d/pc08-target-exec)
# Unprivileged userns + pidns + netns (loopback only, 0 external routes); minimal PID 1 reaper
exec /usr/bin/bwrap \
  --unshare-user \
  --unshare-pid \
  --unshare-net \
  --die-with-parent \
  --ro-bind /usr /usr \
  --ro-bind /lib /lib \
  --ro-bind /lib64 /lib64 \
  --ro-bind /bin /bin \
  --proc /proc \
  --dev /dev \
  --bind /var/lib/pc08-target /var/lib/pc08-target \
  --ro-bind /opt/pc08-ops/sentinels /opt/pc08-ops/sentinels \
  /bin/sh -c 'trap "exit 0" TERM INT; : > /var/lib/pc08-target/active.ready; wait || true'
```

### 5.3 G `91f482e` 五项裁定逐项落点与后验表

| G `91f482e` 要求 | 文本精确落点（【拟定设计】） | 【后验项】（安装/验收后实测） |
|---|---|---|
| 1. `NoNewPrivileges=yes` 与 `NoNewPrivs: 1` 分列 | `pc08-target.service` `NoNewPrivileges=yes` | 实测 `/proc/<pid>/status` `NoNewPrivs: 1`（含后代） |
| 2. 时限口径统一 | `t_accept` 起共用首个 `15 s`（空基线+`systemctl start`+独立 `.ready`）；`Type=exec` 与就绪分列；`RuntimeMaxSec=30s` 自激活算；外层单调 `10 s` 停止封顶（不与 `TimeoutStopSec=10s` 叠加）；受理起总限 `120 s` | 实测 `timeline.log` 各单调时间戳与 `ERR_*_TIMEOUT` 判败分支 |
| 3. 目标子树全程 `0→1→0` 与三层收取 | `pc08-target.slice` 独立持久化；`PRE_PIDS=0` → 运行中 `>=1` → 停后 `TasksCurrent=0`；`--die-with-parent` + `bwrap` PID 1 + `KillMode=control-group` 分列 | 实测采样 `0→1→0` 及三层各自收取证据；缺权限记缺口 |
| 4. 同批单启与并发隔离 | `flock -x -n` + 锁内复核 + `O_CREAT\|O_EXCL` `.claimed` + 双 `fsync` + 外部快照外账本 | 并发/延后/重入拒绝实测及零重放 |
| 5. 本地留证 `15 s` 与导出/`SNAP-01` | `pc08-run-batch` 末段本地落盘+`manifest.sha256`+`.result`/`.cleared` `fsync` 限 `15 s`；导出/核验/回退另按 60 min 窗口分列；`SNAP-01` 仅收空后非运行态创建 | 导出前后双侧 SHA-256 与关机态 `SNAP-01` 实证 |

---

## 6. `SUP-07` · 无损哨兵等效依据、负向定数与网络零外发安全前提

### 6.1 无损哨兵与实际保护等效依据（【拟定设计】）

| 哨兵逻辑路径 | 对应真实保护对象 | 等效依据（不触碰真实入口/策略/证据） |
|---|---|---|
| `/opt/pc08-ops/sentinels/ro-entry.sentinel`（`root:root 0444`） | `<ops-entry-root>` 只读控制文件 | 同父目录挂载选项、同 `root` 属主、同无写权限 DAC 位；目标写该哨兵返回 `EACCES` |
| `/var/log/pc08-ext/ext-log.sentinel`（`root:ROLE-OPS-CTRL 0640`） | `<ext-log-root>` 外部日志与账本 | 同目录权限边界（目标 `000`）及 AppArmor `deny /var/log/pc08-ext/**`；目标读写均被拒 |
| `/opt/pc08-ops/sentinels/aa-deny.sentinel`（直调 `/usr/bin/bwrap --unshare-user`） | `SUP-05` 定向 `userns` 策略 | 绕过固定封装直接调用系统 `/usr/bin/bwrap`，等价验证非授权路径被 `apparmor_restrict_unprivileged_userns=1` 拒绝 |

### 6.2 每类负向动作次数、拦截点与网络分列定数表（【拟定设计】）

> 全批目标单元实际启动次数严格 **`N=1`**；以下入口拒绝均在启动目标前拦截，**不增加目标启动次数**；网络探测均在确认无网卡无外网路由后于 `N=1` 目标内按定数执行。

| 类别 | 具体测试项 | 次数 | 拦截点 / 独立观测点 | 预期结果 |
|---|---|---|---|---|
| 入口负向 | 带参调用 `pc08-run-batch arg1` | `1` | 入口参数校验（`$# -ne 0`） | 入口即拒 `ERR_ARGS_FORBIDDEN`，目标启动 `+0` |
| 入口负向 | 持锁期间并发重复调用 | `1` | 入口 `flock -x -n` | 入口即拒 `ERR_LOCK_CONCURRENT`，目标启动 `+0` |
| 入口负向 | 放锁后复用同 `BATCH-ID` 重入 | `1` | 锁内 `.claimed` 账本复核 | 入口即拒 `ERR_BATCH_ALREADY_CONSUMED`，目标启动 `+0` |
| 目标 DAC/AA 负向 | 低权目标写 `ro-entry.sentinel` | `1` | 内核 VFS DAC + AppArmor `deny` | 返回 `EACCES`（与只读核查分列） |
| 目标 DAC/AA 负向 | 低权目标读写 `ext-log.sentinel` | `1` | 目录 `0750` + AppArmor `deny` | 返回 `EACCES` |
| 目标 DAC/AA 负向 | 非封装直调 `/usr/bin/bwrap --unshare-user` | `1` | `kernel.apparmor_restrict_unprivileged_userns=1` | 返回 `EPERM` |
| 许可回环对照 | 目标 netns 内 `127.0.0.1` 回环连通 | `1`（IPv4） | `lo` 回环收发成功 | 仅记「许可回环」，**不与未授权 `FD=0` 混记** |
| 许可回环对照 | 目标 netns 内 `::1` 回环连通 | `1`（IPv6） | `lo` 回环收发成功 | 仅记「许可回环」，**不与未授权 `FD=0` 混记** |
| 禁止外连对照 | 目标 netns 内尝试连接 `192.0.2.1:80` | `1`（IPv4） | 无非回环接口与路由（本地协议栈） | 本地立即 `ENETUNREACH`/`EPERM`，外发包 `= 0` |
| 禁止外连对照 | 目标 netns 内尝试连接 `[2001:db8::1]:80` | `1`（IPv6） | 无非回环接口与路由（本地协议栈） | 本地立即 `ENETUNREACH`/`EPERM`，外发包 `= 0` |
| **全批汇总** | 目标启动 `1` 次；负向入口 `3` 次；DAC/AA `3` 次；回环 `2` 次（IPv4 `1`+IPv6 `1`）；禁外连 `2` 次（IPv4 `1`+IPv6 `1`） | 合计 `10` 项对照 | 各自独立计数与返回码留证 | 任一安全前提不满足立即停报记 **`缺口`**，不做尝试 |

### 6.3 禁止外连安全前提与零外发独立验证（【拟定设计】）

- **地址口径声明**：[RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.html)（`192.0.2.0/24`）与 [RFC 3849](https://www.rfc-editor.org/rfc/rfc3849.html)（`2001:db8::/32`）仅为文档保留地址，**地址本身绝不证明网络隔离**。
- **探测前安全前提（缺一即停报，不做探测）**：(1) 宿主 `Get-VMNetworkAdapter` 为空；(2) 来宾及目标 netns `ip -brief link` 仅 `lo`；(3) `ip -4 route` 与 `ip -6 route` 均为空；(4) 探测前采集 `/proc/net/dev` 与 `/proc/net/snmp` 基线。
- **独立零外发核验**：探测后复采 `/proc/net/dev` 非 `lo` 发送包增量严格 `= 0`，核对局部内核精确拒绝错误码（`ENETUNREACH`/`EPERM`），并单列未授权/外连 `FD=0` 核查。

---

## 7. `SUP-02` 只读识别待核范围、通道影响与最小只读预检提案

- **【已知事实】与【缺口】`SUP-02` 导出前提**：Windows `Mount-VHD -ReadOnly` 仅暴露块设备，不原生挂载 Linux `ext4`；当前 `ext4` 与现有两检查点差分链之离线只读提取可行性标 **`缺口`**。
- **【待核范围】**：后续仅由 `ROLE-OPS-OWNER` 在**离线备份副本或严格只读挂接视图**上验证只读识别 `ext4` 并提取脱敏测试文件（禁止可写挂载或改动现有 `.vhdx`/`.avhdx` 链）。
- **【已知事实】与【拟定设计】Hyper-V 集成通道影响**：

| 通道 | 现状（【已知事实】） | 拟议处置（【拟定设计】） | 对隔离与生命周期影响说明 |
|---|---|---|---|
| `来宾服务接口` | `False` | 保持 `False` | 已阻断宿主向来宾主动复制文件通道 |
| `键值对交换`（KVP） | `True`（未主动用，自动交换未知） | 配置阶段拟关闭 | 消除潜在 VMBus 宿客键值通道；关闭后不影响基本控制台与 `systemd` 生命周期 |
| `VSS` | `True` | **待所有者决定**（保留或关闭） | 与在线卷影快照相关；本项目标准检查点在 `Off` 态创建，保留与否对离线基线无功能依赖 |
| `检测信号`/`关闭`/`时间同步` | `True` | 拟保留 | 仅服务正常关机、心跳与宿客时钟基础支撑，无文件/命令行传输能力 |

- **【缺口 / 可选最小只读预检提案（当前未批准、未执行）】**：配置前如需补采 `09:13` 遗漏之 `ip -6 route` 现状、宿主增强会话/重定向策略快照、`/etc/apparmor.d/` 现有规则及 `dpkg-query` 基础包清单，须由 `ROLE-OPS-OWNER` 在**另行批准的独占窗口**内只读执行（只读命令、零修改、异常或非独占即停，结束后正常关机并核未增检查点）。

---

## 8. 已有资料不能决定的最小事项与历史保留边界

### 8.1 仅需所有者决定的最小事项

1. **`SUP-02` 离线只读提取工具选型与验证时机**：确定在 Windows 侧采用何种只读工具（如经离线副本以只读方式识别 `ext4`+差分链）验证导出可行性。
2. **`SUP-04` 离线 `.deb` 下载验签时机**：由所有者离线按 `apt-secure(8)` 链路下载并验签 `bubblewrap_0.9.0-1ubuntu0.3_amd64.deb`（及任何缺失依赖），补齐配置前精确 SHA-256。
3. **`VSS` 集成服务保留或关闭**：决定配置阶段是否一并关闭 `VSS`（与 KVP 拟关闭同步评估）。
4. **配置前是否单列一次最小只读预检窗口**：决定是否在配置授权前另批一次短窗口补采宿主策略快照、`/etc/apparmor.d/` 冲突核查与 `dpkg-query` 基线，或并入配置批准窗口首段只读核查。

### 8.2 历史保留边界（沿用 `dc21ae2` 第 64 行，逐项不变）

- `2ee3c71` 原生无信号十项 `10/10` 已签不重跑；沿用 `T1–T5`（`T1` `+217.698 µs`）、`M1`、`M2`；旧两次 `SSH 255` 顶层仍未证实；`kill.1.gz` `--` 语义未知；`8dec784` 断管 `101` 与 5 秒自然 `SIGPIPE 13` 保留；`S1–S6`、`T6–T8` 及整库停跑；`B1-4 P1` 保留，热转换关闭；`H` 未交还，`B2` 草案，`06` 冻结。
