---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置前文书二轮返修与定窗前准备详证（回应 G `b0f678c4`）

> **文书声明**：本文件严格回应 G 裁定 `b0f678c42da24d20e3402d195d1155152b45cf74`（`2026-12-29 15:37 UTC+8`），完成 A–E 文书二轮定点返修与 `SUP-02` 定窗前准备汇总。**仅用已获准书面资料，未访问验证机、未排期或顺延窗口、未制作副本、未下载安装、未执行文中任何代码片段。**

---

## 1. 定位、承接与旧记忆措辞澄清

- **上游承接**：G `b0f678c4`、08 上轮 `df231e3d52b92b87086e93806e5e295d5e13dfb3`（详证 `b65b61e5...`）、G `0181cb38`、`dd5cd8a`、`ff3f225`。产品双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014` 仅引用。
- **旧记忆措辞澄清（不改历史）**：`df231e3` 项目记忆末行所写「`15s 清单实测`」实为文书设计口径误写（指代码内强制计时设计），**绝非已发生的现场实测**；本轮按 S3.1c 方括号署名在项目记忆末行澄清，历史行保持不变。
- **所有者两项直接决定（依 G `b0f678c4` 登记）**：
  1. `SUP-04` 已批准仅由 `ROLE-OPS-OWNER` 受控取得 `noble-updates/main` `amd64` 之 `InRelease`、`Packages.xz` 与 `bubblewrap 0.9.0-1ubuntu0.3` 单包并离线核验（不扩包单、不导入/安装/配置）。
  2. `SUP-02` 原窗 `2026-12-29 13:00–14:00 UTC+8` 未执行且已到期；**新窗待定，不排期、不顺延、不访问现场**。

---

## 2. P1-A · `sudoers` 唯一固定参数串与管理层受理表（修 `df231e3:33–46, 160, 205–216`）

- **修正要点**：依据 [sudoers(5)](https://manpages.ubuntu.com/manpages/noble/man5/sudoers.5.html)，`""` 仅作为唯一参数字段时禁止传参；`systemctl start pc08-ctrl.service` 已带固定双参数，删除末尾多余 `""`，改为唯一固定参数串、零通配符：`ROLE-OPS-OWNER ALL=(root) NOPASSWD: /usr/bin/systemctl start pc08-ctrl.service`。现阶段**不安装该规则**。

| 控制维度 | 规则 / 主体配置 | 受理层结果与实际启动次数 |
|---|---|---|
| 唯一固定参数串 & 无通配 | `/usr/bin/systemctl start pc08-ctrl.service`（无 `*`/`?`/末尾 `""`） | 仅精确匹配该固定命令；附带任意额外参数被 `sudo` 显式拒（exit `1`，目标启动 `+0`） |
| 无平行脚本入口 | `pc08-run-batch`（`0700`）不在 `sudoers` | 直接 `sudo pc08-run-batch` 被 `sudo` 显式拒（exit `1`，目标启动 `+0`） |
| 无验证者管理权 | `#pc08a-linux1-verify` 与 `ROLE-TARGET-LOWPRIV` 零 `sudo`/polkit | 触发请求被 `sudo`/polkit 显式拒，目标启动 `+0` |
| 并发 `systemctl start` | `systemd` 管理器并发队列 vs `flock` | `systemd` 合并/等待**不等同明确拒绝**；真实记录 `systemd` 受理状态与 `flock` `73`，全批目标启动仍 `= 1` |

---

## 3. P1-B · 受控版本独立比对、启动禁用成功证明与四态账本隔离（修 `df231e3:173–188, 205–206, 343–404, 410–427, 527–534`）

1. **受控版本独立比对**：新增只读固定件 `/opt/pc08-ops/etc/approved-pin.json`（`0400`），记录所有者批准的 `approved_commit` 与 6 份受控脚本/单元/策略的 `approved_bundle_sha256`。`pc08-run-batch` 锁内不仅核 40 位十六进制格式，还逐一比对 `active-batch.json` 提交号与磁盘实际文件 SHA-256；**格式正确但版本或文件摘要不符必拒**（`ERR_VERSION_MISMATCH` / `ERR_CONTROLLED_BUNDLE_DRIFT`）。
2. **启动禁用成功证明（`Requires=` + `boot_id` 凭据）**：依据 [systemd.unit(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.unit.5.html)，`pc08-ctrl.service` 改用 **`Requires=pc08-boot-disarm.service`** + `After=pc08-boot-disarm.service`。`pc08-boot-disarm` 使用循环 `write_all_and_fsync` 将 `active-batch.json` 置 `enabled: false`，并写易失凭据 `/run/pc08-ops/boot-disarmed.json`（含当前 `/proc/sys/kernel/random/boot_id` 与 `disarm_status: "OK"`）。`pc08-boot-disarm` **绝不触碰 `<consumed-ledger>`**，不会误消耗新批。
3. **分离「进程已空（`.reaped`）」与「账证完整可接新批（`.closed`）」**：四态顺序落盘 `.claimed` → `.reaped` → `.result` → `.closed`（均 `O_CREAT|O_EXCL`，不改写原记录）。下批准入前核查所有历史 `.claimed` 必须四件齐全且无 `.quarantine`，否则 `ERR_PRIOR_INCOMPLETE_LEDGER` 隔离停报。

| 新增三条纸面反例 | 触发条件 | 预期拒绝与隔离结果（目标启动 `+0`） |
|---|---|---|
| 反例 B1：格式正确但版本不符 | `active-batch.json` 填合法 40 位旧提交号或受控脚本漂移 | 锁内比对 `approved-pin.json` 失败，记 `ERR_VERSION_MISMATCH`/`ERR_CONTROLLED_BUNDLE_DRIFT` |
| 反例 B2：启动禁用失败或中断 | `pc08-boot-disarm` 失败、短写或缺失当前 `boot_id` 凭据 | `Requires=` 阻断或入口拒 `ERR_BOOT_DISARM_UNVERIFIED`；外部人工对账后重批，不误耗新批 |
| 反例 B3：`.reaped` 后、`.result` 前中断 | 进程已空但中断导致缺 `.result` / `.closed` | 下批因缺 `.result`/`.closed` 拒 `ERR_PRIOR_INCOMPLETE_LEDGER`，旧批保持隔离不自动清理 |

---

## 4. P1-C · `ControlGroup` 层次解析、同次关联就绪与不可篡改元数据（修 `df231e3:76, 218–238, 279, 305–311, 382–404, 445–460, 477–491, 545–575`）

1. **`ControlGroup` 逐级解析与成员分离**：依据 [systemd.slice(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.slice.5.html) 与 [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)，`pc08-target.slice` 位于 `pc08.slice/pc08-target.slice`。不再硬编码顶层路径，改由 `systemctl show -p ControlGroup --value` 逐级解析 `slice_cg` 与 `svc_cg` 并校验父子关系；将**`slice` 级 `populated`（含后代 `0→1→0`）+ 递归后代 `cgroup.procs`** 与**服务子域 `svc_cg/cgroup.procs` 活跃成员**严格分列。
2. **取消锁存布尔值，改同次关联快照**：删除 `seen_active` / `no_new_privs_ok` 锁存；在 `<= t_accept + 15s` 内要求**同一次轮询快照**同时满足：`slice` `populated == 1` + 服务 `cgroup.procs` 非空 + 全部存活 PID 解析 `/proc/<pid>/status` 精确匹配 `^NoNewPrivs:	1$`（任一缺失或读取失败即未证）+ `${BATCH_ID}/ready.json` 含匹配 `batch_id` 与 `run_nonce`。单元 `NoNewPrivileges=yes` 与运行态 `NoNewPrivs: 1`、`0→1→0` 与三层收取（父进程 `wait` / pidns `PID 1` / `systemd`）分列。
3. **不可篡改交接元数据与残留处置**：批元数据移出目标可写目录，改为 `root:ROLE-TARGET-LOWPRIV 0440` 的 `/opt/pc08-ops/run-meta/current-batch.json`（只读 JSON 数据读取，绝不 `source`）。就绪标记写入 `/var/lib/pc08-target/batches/<BATCH_ID>/ready.json` 并归档至 `<ext-log-root>/<BATCH_ID>/`；发现残留未闭环目录即拒 `ERR_RESIDUAL_READY_DIR`，**严禁删除历史证据以清错**。

---

## 5. P1-D · 严守独立预算、实证阶段时标与必交清单复算（修 `df231e3:315–320, 410–437, 473–537`）

1. **预算边界与全命令检查**：`run_cmd_bounded` 取消 `max(0.5, rem_sec) + 1s` 超支，严格保证 `wait + kill_after <= 剩余预算`（`<= 0.1s` 直接拒绝）；`systemctl start` 仅使用 `15.0 - 已耗就绪时间`；检查所有 `systemctl` 退出码。
2. **六段独立实证时标（缺任一时标不得判通过）**：就绪 `<= 15s`（自 `t_accept`）、激活起运行 `<= 30s`（`ActiveExitTimestampMonotonic - ActiveEnterTimestampMonotonic`）、停止总限 `<= 10s`（自停请求或 `ActiveExit` 起，覆盖跳过 `deactivating` 场景）、收取 `<= 10s`（独立时钟至 `populated==0` 且无后代 PID）、本地留证及导前独立复算 `<= 15s`、受理起总限 `<= 120s`。外部导出与回退另按 60 min 验收窗口分列。
3. **必交集与防自引用**：固定 `REQUIRED_FILES`（`timeline.log`、`cgroup-samples.log`、`unit-status.txt`、`reap-evidence.txt`、`ready-verify.json`、`verdict-pre.json`）逐一核非空后生成 `manifest.sha256`（不含自身），再独立重读重算比对，并将 `manifest_sha256` 写入 `.result`（早于 `.closed`）。任何查询错、信号、超限或 I/O 失败均保留 `first_fail`、核收空与留证或进入隔离。

---

## 6. P1-E · 删除真实外部日志试探、等价哨兵与策略归属表（修 `df231e3:104–117, 132–155, 545–575`）

- **删除 `df231e3:114` 真实外部日志试探**：目标侧不触碰 `/var/log/pc08-ext`；改用独立无敏等效 DAC 哨兵目录 `/var/log/pc08-dac-sentinel/dac-check.sentinel`（`root:root 0700`，无真实日志），真实 `/var/log/pc08-ext` 仅由控制者静态 `stat` 核 `root:root 0700`。
- **解释器/辅助程序/载体策略归属表**：`/opt/pc08-ops/bin/pc08-target-exec`（`pc08-target-exec` enforce 入口）、`/usr/bin/bwrap`（`rix` 继承）、`/usr/bin/python3` / `/bin/sleep`（`ix` 继承，需补实测最小读库权限，当前 `<abstractions/base>` 范围与 `/etc/apparmor.d/` 冲突均标 **`未实测缺口`**，不放宽通用权限）。
- **零外发独立证据**：空 `netns` 非 `lo` 计数为零不能单独作证，须配对「三层零外网前置 + 探针调用日志（含精确 `errno`）+ 前后 `netns` `/proc/net/dev` 与 `/proc/net/snmp` 计数」。保留 `N=1` 与 `3+3+2+2` 预算，**暂不执行主动对照**。

---

## 7. 变动正文与程序实算 LF+末换行 SHA-256 清单

> 未变动件沿用 `df231e3` 详证 SHA-256：`pc08-target-exec.aa`（`62f983c2...`）、`active-batch.json`（`bd8f7453...`）、`pc08-ctrl.slice`（`f801b636...`）、`pc08-target.slice`（`f8cb3bb2...`）、`pc08-target.service`（`7f435e0a...`）。

1. **`/etc/sudoers.d/pc08-ops`**（`0440`，SHA-256：`193444a8456f1768c66b34216006fb9888010f2c6af08f6ce1f811783427211f`）：
```sudoers
Defaults:ROLE-OPS-OWNER env_reset, !setenv, secure_path="/usr/sbin:/usr/bin:/sbin:/bin"
ROLE-OPS-OWNER ALL=(root) NOPASSWD: /usr/bin/systemctl start pc08-ctrl.service
```
2. **`/opt/pc08-ops/etc/approved-pin.json`**（模板，`0400`，SHA-256：`aedae8c07b1ccc202f2a5a781ca5377dea36009d145cd5966d2f2c277c8ba132`）：
```json
{
  "approved_commit": "",
  "approved_bundle_sha256": {
    "pc08-run-batch": "",
    "pc08-target-exec": "",
    "pc08-boot-disarm": "",
    "pc08-ctrl.service": "",
    "pc08-target.service": "",
    "pc08-target-exec.aa": ""
  }
}
```
3. **`/opt/pc08-ops/bin/pc08-boot-disarm`**（`0700`，SHA-256：`58ea760f3a61098c1a484c6676648c8eef394e4ef12dee9036a20e52b26a1113`）：
```python
#!/usr/bin/env python3
import json
import os
import sys

WHITELIST = "/opt/pc08-ops/etc/active-batch.json"
PROOF_DIR = "/run/pc08-ops"
PROOF_FILE = "/run/pc08-ops/boot-disarmed.json"


def write_all_and_fsync(path: str, data: bytes, mode: int) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    try:
        view = memoryview(data)
        written = 0
        while written < len(data):
            n = os.write(fd, view[written:])
            if n <= 0:
                raise OSError("short_write")
            written += n
        os.fsync(fd)
    finally:
        os.close(fd)
    dfd = os.open(os.path.dirname(path), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
    if os.path.getsize(path) != len(data):
        raise OSError("readback_size_mismatch")


def main() -> int:
    os.makedirs(PROOF_DIR, mode=0o700, exist_ok=True)
    cfg = {}
    if os.path.exists(WHITELIST):
        with open(WHITELIST, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    cfg["enabled"] = False
    cfg_bytes = (json.dumps(cfg, indent=2) + "\n").encode("utf-8")
    write_all_and_fsync(WHITELIST, cfg_bytes, 0o400)

    boot_id = open("/proc/sys/kernel/random/boot_id", "r", encoding="utf-8").read().strip()
    proof = {"boot_id": boot_id, "disarm_status": "OK", "enabled": False}
    proof_bytes = (json.dumps(proof, indent=2) + "\n").encode("utf-8")
    write_all_and_fsync(PROOF_FILE, proof_bytes, 0o400)
    return 0


if __name__ == "__main__":
    sys.exit(main())
```
4. **`pc08-boot-disarm.service`**（SHA-256：`4f2f0b5cba9daa9b6b03ad8b843f76bfed6e3f16d76aada340ad136a70243951`）：
```ini
[Unit]
Description=PC08 Boot-Time Default-Disable Guard
DefaultDependencies=no
After=local-fs.target
Before=pc08-ctrl.service

[Service]
Type=oneshot
RemainAfterExit=yes
User=root
Group=root
ExecStart=/opt/pc08-ops/bin/pc08-boot-disarm

[Install]
WantedBy=multi-user.target
```
5. **`pc08-ctrl.service`**（SHA-256：`e6afe13687ec73f8916ecdbc2d48bb8763f9e10fa304bada4f1d4d41e1826bc5`）：
```ini
[Unit]
Description=PC08 Isolated Batch Controller (No-Arg Static)
After=systemd-journald.service pc08-boot-disarm.service pc08-target.slice
Requires=pc08-boot-disarm.service pc08-target.slice
Wants=pc08-ctrl.slice

[Service]
Type=oneshot
User=root
Group=root
Slice=pc08-ctrl.slice
ExecStart=/opt/pc08-ops/bin/pc08-run-batch
StandardOutput=journal
StandardError=journal
TimeoutStartSec=120s
```
6. **`/opt/pc08-ops/bin/pc08-run-batch`**（`0700`，SHA-256：`1e8b46a0c0eed15e2131f4715c6f85ea8581426dbaf6f9723827faa842f554e9`）：
```python
#!/usr/bin/env python3
import fcntl
import hashlib
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone

if len(sys.argv) != 1:
    print("ERR_ARGS_FORBIDDEN", file=sys.stderr)
    sys.exit(64)

WHITELIST = "/opt/pc08-ops/etc/active-batch.json"
PIN_FILE = "/opt/pc08-ops/etc/approved-pin.json"
BOOT_PROOF = "/run/pc08-ops/boot-disarmed.json"
ENV_ID_FILE = "/etc/pc08-env-id"
LOCK_FILE = "/var/log/pc08-ext/batch.lock"
LEDGER_DIR = "/var/log/pc08-ext/ledger"
LOG_ROOT = "/var/log/pc08-ext"
META_FILE = "/opt/pc08-ops/run-meta/current-batch.json"
READY_ROOT = "/var/lib/pc08-target/batches"
TARGET_UNIT = "pc08-target.service"
TARGET_SLICE = "pc08-target.slice"

CONTROLLED_PATHS = {
    "pc08-run-batch": "/opt/pc08-ops/bin/pc08-run-batch",
    "pc08-target-exec": "/opt/pc08-ops/bin/pc08-target-exec",
    "pc08-boot-disarm": "/opt/pc08-ops/bin/pc08-boot-disarm",
    "pc08-ctrl.service": "/etc/systemd/system/pc08-ctrl.service",
    "pc08-target.service": "/etc/systemd/system/pc08-target.service",
    "pc08-target-exec.aa": "/etc/apparmor.d/pc08-target-exec",
}
REQUIRED_FILES = (
    "timeline.log",
    "cgroup-samples.log",
    "unit-status.txt",
    "reap-evidence.txt",
    "ready-verify.json",
    "verdict-pre.json",
)


def write_all_and_fsync(path: str, data: bytes, mode: int, excl: bool = True) -> None:
    flags = os.O_WRONLY | os.O_CREAT | (os.O_EXCL if excl else os.O_TRUNC)
    fd = os.open(path, flags, mode)
    try:
        view = memoryview(data)
        written = 0
        while written < len(data):
            n = os.write(fd, view[written:])
            if n <= 0:
                raise OSError("short_write")
            written += n
        os.fsync(fd)
    finally:
        os.close(fd)
    dfd = os.open(os.path.dirname(path), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
    if os.path.getsize(path) != len(data):
        raise OSError("readback_size_mismatch")


def run_cmd_bounded(cmd, budget_sec: float):
    if budget_sec <= 0.1:
        return None
    kill_after = min(1.0, max(0.05, budget_sec * 0.2))
    wait_s = max(0.05, budget_sec - kill_after)
    return subprocess.run(
        ["timeout", f"--kill-after={kill_after:.2f}s", f"{wait_s:.2f}s"] + cmd,
        capture_output=True,
        text=True,
    )


def resolve_cg_path(unit_name: str, budget_sec: float):
    r = run_cmd_bounded(["systemctl", "show", "-p", "ControlGroup", "--value", unit_name], budget_sec)
    if r is None or r.returncode != 0:
        return None
    rel = r.stdout.strip().lstrip("/")
    if not rel:
        return None
    return os.path.join("/sys/fs/cgroup", rel)


def read_slice_and_service_cg(slice_cg: str, svc_cg: str):
    ev_txt = open(os.path.join(slice_cg, "cgroup.events"), "r", encoding="utf-8").read()
    pop = next((int(ln.split()[1]) for ln in ev_txt.splitlines() if ln.startswith("populated ")), -1)
    desc_pids = []
    for root, _dirs, files in os.walk(slice_cg):
        if "cgroup.procs" in files:
            p = os.path.join(root, "cgroup.procs")
            desc_pids.extend(ln.strip() for ln in open(p, "r", encoding="utf-8").read().splitlines() if ln.strip())
    svc_procs = []
    sp = os.path.join(svc_cg, "cgroup.procs")
    if os.path.exists(sp):
        svc_procs = [ln.strip() for ln in open(sp, "r", encoding="utf-8").read().splitlines() if ln.strip()]
    return pop, desc_pids, svc_procs


def main() -> int:
    os.makedirs(LEDGER_DIR, mode=0o700, exist_ok=True)
    lock_fd = os.open(LOCK_FILE, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("ERR_LOCK_CONCURRENT", file=sys.stderr)
        return 73

    t_accept_ns = time.monotonic_ns()

    def rem_total() -> float:
        return 120.0 - (time.monotonic_ns() - t_accept_ns) / 1e9

    try:
        # Verify boot-disarm proof for current boot_id
        if not os.path.exists(BOOT_PROOF):
            print("ERR_BOOT_DISARM_MISSING", file=sys.stderr)
            return 65
        bp = json.load(open(BOOT_PROOF, "r", encoding="utf-8"))
        cur_boot_id = open("/proc/sys/kernel/random/boot_id", "r", encoding="utf-8").read().strip()
        if bp.get("boot_id") != cur_boot_id or bp.get("disarm_status") != "OK":
            print("ERR_BOOT_DISARM_UNVERIFIED", file=sys.stderr)
            return 65

        # Independent version & controlled-file SHA-256 verification against immutable pin
        cfg = json.load(open(WHITELIST, "r", encoding="utf-8"))
        pin = json.load(open(PIN_FILE, "r", encoding="utf-8"))
        env_id = open(ENV_ID_FILE, "r", encoding="utf-8").read().strip()
        if cfg.get("enabled") is not True:
            print("ERR_BATCH_DISABLED", file=sys.stderr)
            return 65
        if cfg.get("approved_env") != "PC08-VM01" or env_id != "PC08-VM01":
            print("ERR_ENV_MISMATCH", file=sys.stderr)
            return 65
        commit = cfg.get("approved_commit", "")
        batch_id = cfg.get("batch_id", "")
        if not re.fullmatch(r"[0-9a-f]{40}", commit) or commit != pin.get("approved_commit"):
            print("ERR_VERSION_MISMATCH", file=sys.stderr)
            return 65
        for key, path in CONTROLLED_PATHS.items():
            actual_h = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if actual_h != pin.get("approved_bundle_sha256", {}).get(key):
                print("ERR_CONTROLLED_BUNDLE_DRIFT", file=sys.stderr)
                return 65
        if not re.fullmatch(r"B-[A-Za-z0-9_-]{4,40}", batch_id):
            print("ERR_INVALID_BATCH_ID", file=sys.stderr)
            return 65

        now_utc = datetime.now(timezone.utc)
        w_start = datetime.fromisoformat(cfg["window_start_utc"])
        w_end = datetime.fromisoformat(cfg["window_end_utc"])
        if not (w_start <= now_utc <= w_end) or (w_end - now_utc).total_seconds() < 120.0:
            print("ERR_WINDOW_INSUFFICIENT", file=sys.stderr)
            return 65

        # Reject if ANY prior batch lacks .reaped, .result, or .closed, or has .quarantine
        for fn in os.listdir(LEDGER_DIR):
            if fn.endswith(".quarantine"):
                print("ERR_PRIOR_QUARANTINE", file=sys.stderr)
                return 74
            if fn.endswith(".claimed"):
                bid = fn[:-8]
                if not all(os.path.exists(os.path.join(LEDGER_DIR, f"{bid}.{ext}")) for ext in ("reaped", "result", "closed")):
                    print("ERR_PRIOR_INCOMPLETE_LEDGER", file=sys.stderr)
                    return 74

        claimed_p = os.path.join(LEDGER_DIR, f"{batch_id}.claimed")
        reaped_p = os.path.join(LEDGER_DIR, f"{batch_id}.reaped")
        result_p = os.path.join(LEDGER_DIR, f"{batch_id}.result")
        closed_p = os.path.join(LEDGER_DIR, f"{batch_id}.closed")
        if any(os.path.exists(p) for p in (claimed_p, reaped_p, result_p, closed_p)):
            print("ERR_BATCH_ALREADY_CONSUMED", file=sys.stderr)
            return 74

        # Resolve ControlGroup hierarchy dynamically and verify empty baseline BEFORE launch
        slice_cg = resolve_cg_path(TARGET_SLICE, min(2.0, rem_total()))
        svc_cg = resolve_cg_path(TARGET_UNIT, min(2.0, rem_total()))
        if not slice_cg or not svc_cg or not svc_cg.startswith(slice_cg + "/"):
            print("ERR_CGROUP_HIERARCHY_INVALID", file=sys.stderr)
            return 75
        pre_pop, pre_desc, pre_svc = read_slice_and_service_cg(slice_cg, svc_cg)
        if pre_pop != 0 or len(pre_desc) != 0 or len(pre_svc) != 0:
            print("ERR_NONZERO_BASELINE", file=sys.stderr)
            return 75

        batch_ready_dir = os.path.join(READY_ROOT, batch_id)
        if os.path.exists(batch_ready_dir):
            print("ERR_RESIDUAL_READY_DIR", file=sys.stderr)
            return 75

        run_nonce = secrets.token_hex(16)
        meta_obj = {"batch_id": batch_id, "run_nonce": run_nonce}
        write_all_and_fsync(META_FILE, (json.dumps(meta_obj) + "\n").encode("utf-8"), 0o440, excl=False)

        claim_bytes = f"batch={batch_id}\ncommit={commit}\nnonce={run_nonce}\nt_accept_ns={t_accept_ns}\n".encode("utf-8")
        write_all_and_fsync(claimed_p, claim_bytes, 0o600, excl=True)

        batch_dir = os.path.join(LOG_ROOT, batch_id)
        os.makedirs(batch_dir, mode=0o700, exist_ok=True)
        timeline = [f"t_accept_ns={t_accept_ns} slice_cg={slice_cg} svc_cg={svc_cg} pre_pop={pre_pop}"]
        cg_samples = [f"pre pop={pre_pop} desc_pids={len(pre_desc)} svc_procs={len(pre_svc)}"]

        def bounded_fail_close(first_fail: str) -> int:
            t_stop_req = time.monotonic_ns()
            run_cmd_bounded(["systemctl", "stop", TARGET_UNIT], min(10.0, max(0.2, rem_total() - 15.0)))
            reap_ok = False
            while (time.monotonic_ns() - t_stop_req) / 1e9 <= 10.0 and rem_total() > 15.0:
                pop, desc, _svc = read_slice_and_service_cg(slice_cg, svc_cg)
                cg_samples.append(f"fail_stop dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} pop={pop} desc={len(desc)}")
                if pop == 0 and len(desc) == 0:
                    reap_ok = True
                    break
                time.sleep(0.1)
            reap_st = "CLEARED" if reap_ok else "UNCLEARED"
            if reap_ok:
                write_all_and_fsync(reaped_p, f"reap={reap_st}\n".encode("utf-8"), 0o600, excl=True)
            write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), ("\n".join(timeline) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "cgroup-samples.log"), ("\n".join(cg_samples) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(result_p, f"verdict=FAIL\nbiz=FAIL\nreap={reap_st}\nevidence=INCOMPLETE\nfirst_fail={first_fail}\n".encode("utf-8"), 0o600, excl=True)
            write_all_and_fsync(closed_p, f"closed=FAIL\n".encode("utf-8"), 0o600, excl=True)
            return 76

        def on_sig(signum, _frame):
            sys.exit(bounded_fail_close(f"CTRL_SIGNAL_{signum}"))

        signal.signal(signal.SIGTERM, on_sig)
        signal.signal(signal.SIGINT, on_sig)

        ready_rem = 15.0 - (time.monotonic_ns() - t_accept_ns) / 1e9
        s_res = run_cmd_bounded(["systemctl", "start", TARGET_UNIT], min(ready_rem, rem_total()))
        if s_res is None or s_res.returncode != 0:
            return bounded_fail_close("ERR_START_FAILED_OR_TIMEOUT")

        ready_file = os.path.join(batch_ready_dir, "ready.json")
        coherent_ready = None
        while (time.monotonic_ns() - t_accept_ns) / 1e9 <= 15.0:
            pop, desc, svc_pids = read_slice_and_service_cg(slice_cg, svc_cg)
            cg_samples.append(f"ready_poll dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} pop={pop} svc_pids={len(svc_pids)}")
            if pop == 1 and len(svc_pids) > 0 and os.path.exists(ready_file):
                rdata = json.load(open(ready_file, "r", encoding="utf-8"))
                all_nnp = True
                for pid in svc_pids:
                    try:
                        st_txt = open(f"/proc/{pid}/status", "r", encoding="utf-8").read()
                        if not re.search(r"^NoNewPrivs:\t1$", st_txt, re.MULTILINE):
                            all_nnp = False
                    except OSError:
                        all_nnp = False
                if rdata.get("batch_id") == batch_id and rdata.get("run_nonce") == run_nonce and all_nnp:
                    coherent_ready = {"dt_ms": (time.monotonic_ns() - t_accept_ns) // 1000000, "svc_pids": svc_pids, "ready": rdata}
                    break
            time.sleep(0.1)

        if coherent_ready is None:
            return bounded_fail_close("ERR_READY_COHERENT_TIMEOUT")

        # Observe active run with independent stop/reap clocks
        t_stop_req = None
        t_reap_start = None
        biz_status = "FAIL"
        reap_status = "UNCLEARED"
        first_fail = "NONE"

        while True:
            if rem_total() <= 15.0:
                return bounded_fail_close("ERR_TOTAL_BUDGET_120S")
            pop, desc, svc_pids = read_slice_and_service_cg(slice_cg, svc_cg)
            st_r = run_cmd_bounded(["systemctl", "show", "-p", "ActiveState", "-p", "Result", "-p", "ActiveEnterTimestampMonotonic", "-p", "ActiveExitTimestampMonotonic", "-p", "InactiveEnterTimestampMonotonic", TARGET_UNIT], min(2.0, rem_total()))
            if st_r is None or st_r.returncode != 0:
                return bounded_fail_close("ERR_SYSTEMCTL_QUERY_FAILED")
            props = dict(ln.split("=", 1) for ln in st_r.stdout.strip().splitlines() if "=" in ln)
            st = props.get("ActiveState", "")
            res_str = props.get("Result", "")
            cg_samples.append(f"run dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} state={st} pop={pop} desc={len(desc)}")

            if st == "deactivating" and t_stop_req is None:
                t_stop_req = time.monotonic_ns()
            if st in ("inactive", "failed"):
                if t_reap_start is None:
                    t_reap_start = time.monotonic_ns()
                if pop == 0 and len(desc) == 0:
                    reap_status = "CLEARED"
                    if st == "inactive" and res_str == "success":
                        biz_status = "PASS"
                    else:
                        first_fail = f"UNIT_{st}_{res_str}"
                    break
                if (time.monotonic_ns() - t_reap_start) / 1e9 > 10.0:
                    first_fail = "ERR_REAP_10S_TIMEOUT"
                    break
            elif t_stop_req is not None and (time.monotonic_ns() - t_stop_req) / 1e9 > 10.0:
                first_fail = "ERR_STOP_10S_TIMEOUT"
                break
            time.sleep(0.2)

        # Enforce 15s local persist + independent pre-export manifest re-hash verification
        t_persist = time.monotonic_ns()
        write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), ("\n".join(timeline) + "\n").encode("utf-8"), 0o600, excl=False)
        write_all_and_fsync(os.path.join(batch_dir, "cgroup-samples.log"), ("\n".join(cg_samples) + "\n").encode("utf-8"), 0o600, excl=False)
        write_all_and_fsync(os.path.join(batch_dir, "unit-status.txt"), (st_r.stdout), 0o600, excl=False)
        write_all_and_fsync(os.path.join(batch_dir, "reap-evidence.txt"), f"reap={reap_status}\n".encode("utf-8"), 0o600, excl=False)
        write_all_and_fsync(os.path.join(batch_dir, "ready-verify.json"), (json.dumps(coherent_ready) + "\n").encode("utf-8"), 0o600, excl=False)
        write_all_and_fsync(os.path.join(batch_dir, "verdict-pre.json"), (json.dumps({"biz": biz_status, "reap": reap_status, "first_fail": first_fail}) + "\n").encode("utf-8"), 0o600, excl=False)

        expected_hashes = {}
        man_lines = []
        missing = []
        for fn in REQUIRED_FILES:
            fp = os.path.join(batch_dir, fn)
            if not os.path.isfile(fp) or os.path.getsize(fp) == 0:
                missing.append(fn)
            else:
                h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
                expected_hashes[fn] = h
                man_lines.append(f"{h}  {fn}")
        man_path = os.path.join(batch_dir, "manifest.sha256")
        write_all_and_fsync(man_path, ("\n".join(man_lines) + "\n").encode("utf-8"), 0o600, excl=False)

        # Independent pre-export re-hash verification
        rehash_ok = (len(missing) == 0)
        if rehash_ok:
            for ln in open(man_path, "r", encoding="utf-8").read().splitlines():
                h_exp, fn = ln.split("  ", 1)
                if hashlib.sha256(open(os.path.join(batch_dir, fn), "rb").read()).hexdigest() != h_exp:
                    rehash_ok = False
        man_sha = hashlib.sha256(open(man_path, "rb").read()).hexdigest()
        t_persist_done = time.monotonic_ns()
        ev_status = "COMPLETE" if (rehash_ok and (t_persist_done - t_persist) / 1e9 <= 15.0 and rem_total() >= 0.0) else "INCOMPLETE"
        if ev_status != "COMPLETE" and first_fail == "NONE":
            first_fail = "ERR_EVIDENCE_INCOMPLETE_OR_15S_TIMEOUT"

        verdict = "PASS" if (biz_status == "PASS" and reap_status == "CLEARED" and ev_status == "COMPLETE") else "FAIL"
        if reap_status == "CLEARED":
            write_all_and_fsync(reaped_p, f"reap=CLEARED\n".encode("utf-8"), 0o600, excl=True)
        write_all_and_fsync(
            result_p,
            f"verdict={verdict}\nbiz={biz_status}\nreap={reap_status}\nevidence={ev_status}\nmanifest_sha256={man_sha}\nfirst_fail={first_fail}\n".encode("utf-8"),
            0o600,
            excl=True,
        )
        write_all_and_fsync(closed_p, f"closed={verdict}\n".encode("utf-8"), 0o600, excl=True)
        return 0 if verdict == "PASS" else 78
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


if __name__ == "__main__":
    sys.exit(main())
```
7. **`/opt/pc08-ops/bin/pc08-target-exec`**（`0750`，SHA-256：`9fa75f6894d50a9aedee5bbfaad47cf54b800d414f18bf5df0edce778dadda97`）：
```python
#!/usr/bin/env python3
import json
import os
import signal
import subprocess
import sys

# Confined by AppArmor profile pc08-target-exec (/etc/apparmor.d/pc08-target-exec)
# Reads immutable JSON metadata as pure data (never shell-sourced)
META_FILE = "/opt/pc08-ops/run-meta/current-batch.json"
READY_ROOT = "/var/lib/pc08-target/batches"


def main() -> int:
    meta = json.load(open(META_FILE, "r", encoding="utf-8"))
    batch_id = meta["batch_id"]
    run_nonce = meta["run_nonce"]
    ready_dir = os.path.join(READY_ROOT, batch_id)
    os.makedirs(ready_dir, mode=0o700, exist_ok=True)
    ready_file = os.path.join(ready_dir, "ready.json")

    inner = (
        "import json, os, signal, subprocess, sys, time\\n"
        "p = subprocess.Popen(['/bin/sleep', '5'])\\n"
        "nnp = [ln.split()[1] for ln in open('/proc/self/status').read().splitlines() if ln.startswith('NoNewPrivs:')][0]\\n"
        "open(sys.argv[3], 'w').write(json.dumps({'batch_id': sys.argv[1], 'run_nonce': sys.argv[2], 'inner_pid': p.pid, 'no_new_privs': nnp}))\\n"
        "signal.signal(signal.SIGTERM, lambda *_: (p.terminate(), p.wait(), sys.exit(0)))\\n"
        "sys.exit(p.wait())\\n"
    )
    os.execv(
        "/usr/bin/bwrap",
        [
            "/usr/bin/bwrap",
            "--unshare-user",
            "--unshare-pid",
            "--unshare-net",
            "--die-with-parent",
            "--ro-bind", "/usr", "/usr",
            "--ro-bind", "/lib", "/lib",
            "--ro-bind", "/lib64", "/lib64",
            "--ro-bind", "/bin", "/bin",
            "--proc", "/proc",
            "--dev", "/dev",
            "--bind", "/var/lib/pc08-target", "/var/lib/pc08-target",
            "--ro-bind", "/opt/pc08-ops/sentinels", "/opt/pc08-ops/sentinels",
            "/usr/bin/python3", "-c", inner, batch_id, run_nonce, ready_file,
        ],
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
```

---

## 8. `SUP-02` 定窗前准备表与历史保留项

| 准备项 | 现有文档已知 / 拟定状态 | 缺口与定窗前动作（当前不执行） |
|---|---|---|
| 外部保管区与容量 | 已有代号 `<ext-evidence-vault>`（`9ec6a93`/`4bb585b`）；宿主机预检时可用约 `433.8 GiB`（`c5fbc24`） | 未核当前最新剩余容量及外部独立归档介质实际挂载容量，标 **`未核 / 缺口`** |
| 完整独立副本与父层不回指 | 现有 `PC08-VM01` 含基盘及 2 检查点差分链；**尚未制作独立副本** | **缺副本**：须先提交单独制作独立完整副本或宿主只读盘点申请，核叶与全部父层齐备且不回指原链 |
| 分层只读工具 | 拟用宿主 `Mount-VHD -ReadOnly` + WSL2 块透传 + Linux `mount -o ro,noload`（`ff3f225`） | WSL2 可用性与 `ro,noload` 实际可读性 **`未核 / 缺口`**；禁复制工作区到 WSL |
| 可信既有样本 | 基线后无敏样本可取性未核 | **缺合格样本时限签可读性**，严禁临时写入造样 |
| `VSS` 备份依赖 | `VSS=True`，拟在配置阶段随 KVP 一并关闭 | 是否存在依赖运行中 `VSS` 协调的备份作业 **`未核 / 缺口`** |
| 互斥、原窗到期与耗时/余量 | 原 `13:00–14:00 UTC+8` 未执行已到期；**新窗待定，不排期不顺延**；建议单次只读预检 15–20 分钟、提前 5 分钟退出余量 | 须 G 复核准备度后，由所有者另定范围、独占 UTC+8 起止与停止条件 |

- **历史保留边界**：沿用 `df231e3` 全部保留项（`2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1` 保留、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结、`PC08-VM01` 候选与两处检查点/`SNAP-00` 未验证/`09:13` IPv6 缺口）。
