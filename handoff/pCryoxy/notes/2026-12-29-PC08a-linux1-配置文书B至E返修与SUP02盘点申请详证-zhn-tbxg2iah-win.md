---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置文书 B–E 定点返修与 `SUP-02` 宿主只读盘点申请（回应 G `07a5b05`）

> **文书声明**：本文件严格回应 G 裁定 `07a5b05a045545868c77dfcbab7db496f92d4561`（`2026-12-29 16:34 UTC+8`），仅补 B–E 配置前文书差额并附 `SUP-02` 宿主只读盘点申请草案。**未下载、未执行任何代码片段、未接触验证机、未开机、未自行盘点、未代批、未改产品；不开 `#pc08a-vm-ops`，原实施停写，独验停验。**
> 通篇严格区分：**【书面设计】**、**【程序实际判据】**、**【待实测项 / 未证缺口】**。

---

## 1. 定位、A 项引用与承接

- **上游承接**：G `07a5b05`、08 二轮返修 `0a1bd5f53a4a124c24ac75d3f531c74e42309f7a`（详证 `5c780602...`）、`SUP-04` 四项完整 64 位 SHA-256 补齐 `eec8cdad288e475bb8108eb6a880ce0d77dfe36d`。产品双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014` 仅作只读引用。
- **A 项书面通过引用**：`0a1bd5f:25–34, 80–84`（`sudoers` SHA-256 `193444a8...`）已获 G 书面通过，正文不重复。部署前须核 `ROLE-OPS-OWNER`、`ROLE-TARGET-LOWPRIV` 与实际系统主体匹配；退出码与启动次数属验收预期，**【待实测项】**现场另证。

---

## 2. B 项返修（修 `0a1bd5f:40–48, 78, 85–98, 111–188, 220–227, 313–371, 401–419, 531–539`）

### 2.1 B1 · 账本全套内容校核、隔离与四条纸面判定
- **【书面设计】与【程序实际判据】**：`LEDGER_DIR` 内 `.claimed`、`.reaped`、`.result`、`.closed`、`.reconciled` 均采用结构化 JSON，且 `check_prior_ledger_complete()` 遍历目录全部文件名：任何未知文件、`.quarantine`、缺 `.claimed` 的孤件、JSON 解析失败或字段 `batch_id` 不匹配，均拒绝新批；任何 `verdict != "PASS"` 的旧批必须同时具备所有者签发之 `<bid>.reconciled` JSON（含精确匹配的 `prior_result_sha256` 与 `disposition="ISOLATED_AND_CLEARED"`）方可准入新批，**原失败记录文件保持不动**。

| 纸面场景 | 目录 / 内容状态 | 程序实际判据 | 预期判定与新批结论 |
|---|---|---|---|
| 1. 已空但缺证 | 进程已空，`.result` 含 `evidence="INCOMPLETE"` 或 `verdict="FAIL"` 且无 `.reconciled` | `res_obj.get("verdict") != "PASS"` 且无 `.reconciled` | 保留原失败件，拒新批（`ERR_UNRECONCILED_FAIL`） |
| 2. 终件中断 | 有 `.claimed`，缺 `.reaped`/`.result`/`.closed` 之一或 JSON 截断 | 缺项检查与 `json.load` 捕获 `JSONDecodeError` | 隔离旧批，拒新批（`ERR_INCOMPLETE_LEDGER`/`ERR_CORRUPT_LEDGER`） |
| 3. 孤件 | 仅有 `.reaped`/`.result`/`.closed` 却无 `.claimed` 或存在未知文件 | `if "claimed" not in exts` / 文件名正则不匹配 | 拒新批（`ERR_ORPHAN_LEDGER`/`ERR_UNKNOWN_LEDGER_FILE`） |
| 4. 已人工处置后新批 | 旧批保留 `.result(FAIL)`，所有者外部对账后写入有效 `.reconciled` | 复算 `prior_result_sha256` 一致且 `disposition="ISOLATED_AND_CLEARED"` | 保留旧批全部原件，允许不同新批号进入下一流程 |

### 2.2 B2 · 十件受控清单、独立批准与载入状态分列
- **【书面设计】与【程序实际判据】**：`CONTROLLED_PATHS` 与 `approved-pin.json` 扩展至全部 **10 项受控文件**（补齐 `pc08-boot-disarm.service`、`pc08-ctrl.slice`、`pc08-target.slice`、`pc08-ops.sudoers`）；锁内既核磁盘 10 件 SHA-256，又检查 `systemctl show -p NeedDaemonReload --value` 为 `no`（模板保留空值 `""`，不自填批准号）。
- **【待实测项 / 未证缺口】**：`aa-status` 实测 `enforce`、`visudo -cf`、`systemd-analyze verify` 与实机 `NeedDaemonReload` 属**【待实测项】**，部署后另验。

---

## 3. C 项返修（修 `0a1bd5f:54–56, 215, 238–258, 273–295, 373–399, 427–453, 499, 564–578`）

### 3.1 C1 · 冷启动 `ControlGroup` 与三例纸面判定
- **【书面设计】与【程序实际判据】**：依据 `systemd v255` `dbus-unit.c` / `cgroup.c` 语义，启动前仅要求**父 `slice_cg` 可读且 `populated == 0`、递归后代 PID 为空**，不要求冷启动前已有 `svc_cg`；启动后要求 `svc_cg` 为 `slice_cg` 严格子域；退出后若 `svc_cg` 被释放消失，仍通过可读的 `slice_cg`（`populated == 0` 且递归无 PID）与单元终态独立核空，绝不把 `slice_cg` 不可读当空。

| 场景 | `slice_cg` 与 `svc_cg` 状态 | 程序实际判据 | 预期判定 |
|---|---|---|---|
| 1. 首次冷启动无服务子域 | `slice_cg` 可读且 `populated=0`，`svc_cg` 为空串 | 启动前只查 `slice_cg`，允许 `svc_cg` 尚未创建 | 允许进入 `systemctl start` |
| 2. 活动期子域缺失 | 已调用启动，但 `15s` 内 `svc_cg` 始终为空或不属 `slice_cg` | `svc_pids` 为空，`coherent_ready` 不成立 | 判败（`ERR_READY_COHERENT_TIMEOUT`） |
| 3. 退出后服务子域消失 | 单元进 `inactive/success`，`svc_cg` 已被释放 | 读取父 `slice_cg` 可读且 `populated=0`、无后代 PID | 核空成立（`reap=CLEARED`）；若 `slice_cg` 不可读则判 `UNCLEARED` |

### 3.2 C2 · 权属闭环、跨批残留目录与并发就绪原子写入
- **【书面设计】与【程序实际判据】**：`META_DIR`（`/opt/pc08-ops/run-meta`）在运行前校验 `uid==0`、`gid==target_gid`、`mode==0o750`；`current-batch.json` 经 `atomic_replace_meta()` 原子临时文件 + `fchown(0, target_gid)` + `fchmod(0o440)` + `fsync` + `os.replace` + `dir fsync` 落盘，首次与复用均适用。`READY_ROOT` 只要存在**任何未归档/未清理目录（含异号未闭环目录）**即拒 `ERR_RESIDUAL_READY_DIRS_PRESENT`。`pc08-target-exec` 先写 `ready.json.tmp` 并 `fsync` 后 `os.replace` 为 `ready.json`，控制者捕获 `JSONDecodeError` 防半成品误采。
- **【待实测项】**：各级目录遍历权限与低权实际读取 `current-batch.json` 属**【待实测项】**。

### 3.3 C3 · 同次 15s 复核、`NSpid` 关联与三层收取分列
- **【程序实际判据】**：在同次轮询末尾复核 `(now_ready_ns - t_accept_ns) / 1e9 <= 15.0`；同时校验 `rdata["no_new_privs"] == "1"`、存活成员全员 `/proc/<pid>/status` `NoNewPrivs:	1` 且 `rdata["inner_pid"]` 匹配某个存活成员的 `NSpid`。`reap-evidence.json` 严格分列 `parent_reap`、`pid1_reap`（自然退出时显式标 `NOT_PROVEN_BY_NATURAL_EXIT`）与 `systemd_manager_reap`，不以域空互代。

---

## 4. D 项配置前阻断全修（修 `0a1bd5f:63, 238–242, 261–270, 401–425, 438, 466–543`）

1. **D1 修复 `TypeError` 写入阻断**：`write_all_and_fsync` 强制 `isinstance(data, (bytes, bytearray))`，`unit-status.txt` 改为 `st_r.stdout.encode("utf-8")`；发射后全段由 `try/except Exception` 兜底写入 `.quarantine` 并返回 `79`。
2. **D2 `Monotonic` 时标独立判定**：解析并校验 `ActiveEnterTimestampMonotonic`、`ActiveExitTimestampMonotonic`、`InactiveEnterTimestampMonotonic`（均 `> 0` 且单调递增），强制判定 `Run <= 30.0s`、`Stop <= 10.0s`、`Reap <= 10.0s`（先核 `reap_dt <= 10.0` 再设 `CLEARED`）、`Ready <= 15.0s`、`Persist+Rehash <= 15.0s`、`Total <= 120.0s`。
3. **D3 停止返回、清单精确集合与终态后计时**：`bounded_fail_close` 检查 `systemctl stop` 返回码、分离 `t_stop_req` 与 `t_reap`、不夹紧至 `0.2s`；重读 `manifest.sha256` 校验 `len == len(REQUIRED_FILES)` 且 `set == set(REQUIRED_FILES)`（防缺项/重复项）；在写入 `.result` **前**记录 `t_persist_done_ns` 并完成 `15s` 与 `rem_total >= 0` 判定，再落盘 `.result` 与 `.closed`。

| D 项九条纸面反例 | 触发条件 | 程序实际判据与预期结果 |
|---|---|---|
| D1 写入失败/类型错 | 传非 `bytes` 或磁盘满 `OSError` | 捕获异常写 `.quarantine`，不签 `PASS`/`COMPLETE` |
| D2-1 恰在截止 | `Run=30.000s`、`Stop=10.000s`、`Reap=10.000s`、`Persist=15.000s` | `<=` 上界均通过 |
| D2-2 任一段迟到 | `Run=30.001s` 或 `Stop=10.001s` 或 `Reap=10.001s` | 记首败 `ERR_*_TIMEOUT` / `RUN_*`，`verdict=FAIL` |
| D2-3 跳过中间状态 | 直接从 `activating` 进 `inactive/failed` | 仍依 `ActiveExit` 与 `InactiveEnter` 核 `Stop<=10s` 与 `Reap<=10s` |
| D2-4 缺时标或逆序 | 任一 `Monotonic==0` 或 `ax < ae` 或 `ie < ax` | `ts_valid=False`，`biz=FAIL`、`verdict=FAIL` |
| D3-1 `systemctl` 查询失败 | `st_r is None` 或 `returncode != 0` | 调 `bounded_fail_close("ERR_SYSTEMCTL_QUERY_FAILED")` |
| D3-2 信号中断 | 收到 `SIGTERM`/`SIGINT` | `on_sig` 调 `bounded_fail_close("CTRL_SIGNAL_*")` |
| D3-3 收尾中断 | 写清单或账本时 I/O 异常 | `except Exception` 写 `.quarantine`，退 `79` |
| D3-4 终件超时/缺项 | `manifest` 缺件、重复或 `>15s` | `evidence="INCOMPLETE"`、`verdict="FAIL"` |

---

## 5. E 项返修（修 `0a1bd5f:70–72, 78, 550–597`）

- **策略正文与新解释链对齐**：`/etc/apparmor.d/pc08-target-exec` 更新纳入 `/usr/bin/env ix`、`/usr/bin/python3* ix`、`/usr/bin/bwrap rix`、`/bin/sleep ix`、`/usr/bin/sleep ix`、`/usr/lib/python3*/** r`、`/usr/lib/x86_64-linux-gnu/** mr`、`/opt/pc08-ops/run-meta/current-batch.json r`、`/var/lib/pc08-target/batches/** rwk` 与 `@{PROC}/@{pid}/status r`，保留全部 `deny` 规则与 `flags=(enforce)`，**不放宽通用 `bwrap` 或全局保护**。`<abstractions/base>` 与既有 `/etc/apparmor.d/` 冲突属**【待实测项 / 未证缺口】**，须另批核实加载与附着。
- **零外发独立观测者与覆盖范围**：由宿主机 Hyper-V（0 网卡核查）+ 控制者（`netns` 外独立采集）作为独立观测者，按 **IPv4 与 IPv6 分列**覆盖宿主机、来宾与目标 `netns` 三层，不以目标自报或空集合单独作证，**当前不做主动对照**。

---

## 6. 变动正文与程序实算 LF+末换行 SHA-256 清单

> 未变动件沿用 `0a1bd5f`/`df231e3` 实算 SHA-256：`pc08-ops.sudoers`（`193444a8...`）、`active-batch.json`（`bd8f7453...`）、`pc08-boot-disarm`（`58ea760f...`）、`pc08-boot-disarm.service`（`4f2f0b5c...`）、`pc08-ctrl.slice`（`f801b636...`）、`pc08-ctrl.service`（`e6afe136...`）、`pc08-target.slice`（`f8cb3bb2...`）、`pc08-target.service`（`7f435e0a...`）。

1. **`/etc/apparmor.d/pc08-target-exec`**（SHA-256：`4639b942bf3aadeb30d8387c466244e965e4aca1e666d6497780b6b1e42c8f7f`）：
```apparmor
abi <abi/4.0>,
include <tunables/global>

profile pc08-target-exec /opt/pc08-ops/bin/pc08-target-exec flags=(enforce) {
  include <abstractions/base>

  userns,

  /opt/pc08-ops/bin/pc08-target-exec rix,
  /usr/bin/env ix,
  /usr/bin/python3* ix,
  /usr/bin/bwrap rix,
  /bin/sleep ix,
  /usr/bin/sleep ix,

  /usr/lib/python3*/** r,
  /usr/lib/x86_64-linux-gnu/** mr,
  /opt/pc08-ops/run-meta/current-batch.json r,
  /opt/pc08-ops/sentinels/ro-entry.sentinel r,
  /var/lib/pc08-target/batches/ rw,
  /var/lib/pc08-target/batches/** rwk,
  @{PROC}/@{pid}/status r,

  deny /var/log/pc08-ext/** rwxklm,
  deny /var/log/pc08-dac-sentinel/** rwxklm,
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
2. **`/opt/pc08-ops/etc/approved-pin.json`**（10 件模板，`0400`，SHA-256：`767340a7c2ea529b90d9524329d94ab2ad6b70cb1e22da58b018567ec966251d`）：
```json
{
  "approved_commit": "",
  "approved_bundle_sha256": {
    "pc08-run-batch": "",
    "pc08-target-exec": "",
    "pc08-boot-disarm": "",
    "pc08-boot-disarm.service": "",
    "pc08-ctrl.slice": "",
    "pc08-ctrl.service": "",
    "pc08-target.slice": "",
    "pc08-target.service": "",
    "pc08-target-exec.aa": "",
    "pc08-ops.sudoers": ""
  }
}
```
3. **`/opt/pc08-ops/bin/pc08-run-batch`**（`0700`，SHA-256：`99b920b06c1b8361f1f0078acf0db8cd42532d0134cb502775fb2ef7be065e8c`）：
```python
#!/usr/bin/env python3
import fcntl
import hashlib
import json
import os
import re
import secrets
import signal
import stat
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
META_DIR = "/opt/pc08-ops/run-meta"
META_FILE = "/opt/pc08-ops/run-meta/current-batch.json"
READY_ROOT = "/var/lib/pc08-target/batches"
TARGET_DIR = "/var/lib/pc08-target"
TARGET_UNIT = "pc08-target.service"
TARGET_SLICE = "pc08-target.slice"

CONTROLLED_PATHS = {
    "pc08-run-batch": "/opt/pc08-ops/bin/pc08-run-batch",
    "pc08-target-exec": "/opt/pc08-ops/bin/pc08-target-exec",
    "pc08-boot-disarm": "/opt/pc08-ops/bin/pc08-boot-disarm",
    "pc08-boot-disarm.service": "/etc/systemd/system/pc08-boot-disarm.service",
    "pc08-ctrl.slice": "/etc/systemd/system/pc08-ctrl.slice",
    "pc08-ctrl.service": "/etc/systemd/system/pc08-ctrl.service",
    "pc08-target.slice": "/etc/systemd/system/pc08-target.slice",
    "pc08-target.service": "/etc/systemd/system/pc08-target.service",
    "pc08-target-exec.aa": "/etc/apparmor.d/pc08-target-exec",
    "pc08-ops.sudoers": "/etc/sudoers.d/pc08-ops",
}
REQUIRED_FILES = (
    "timeline.log",
    "cgroup-samples.log",
    "unit-status.txt",
    "reap-evidence.json",
    "ready-verify.json",
    "verdict-pre.json",
)


def write_all_and_fsync(path: str, data: bytes, mode: int, excl: bool = True, uid: int = -1, gid: int = -1) -> None:
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data_must_be_bytes")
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
        if uid != -1 or gid != -1:
            os.fchown(fd, uid, gid)
        os.fchmod(fd, mode)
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


def atomic_replace_meta(path: str, data: bytes, gid: int) -> None:
    tmp = f"{path}.tmp.{os.getpid()}"
    write_all_and_fsync(tmp, data, 0o440, excl=True, uid=0, gid=gid)
    os.replace(tmp, path)
    dfd = os.open(os.path.dirname(path), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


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


def read_slice_cg(slice_cg: str):
    ev_txt = open(os.path.join(slice_cg, "cgroup.events"), "r", encoding="utf-8").read()
    pop = next((int(ln.split()[1]) for ln in ev_txt.splitlines() if ln.startswith("populated ")), -1)
    desc_pids = []
    for root, _dirs, files in os.walk(slice_cg):
        if "cgroup.procs" in files:
            p = os.path.join(root, "cgroup.procs")
            desc_pids.extend(ln.strip() for ln in open(p, "r", encoding="utf-8").read().splitlines() if ln.strip())
    return pop, desc_pids


def read_svc_pids(svc_cg: str):
    if not svc_cg:
        return []
    sp = os.path.join(svc_cg, "cgroup.procs")
    if not os.path.exists(sp):
        return []
    return [ln.strip() for ln in open(sp, "r", encoding="utf-8").read().splitlines() if ln.strip()]


def check_prior_ledger_complete() -> tuple[bool, str]:
    entries = os.listdir(LEDGER_DIR)
    by_batch = {}
    for fn in entries:
        if fn.endswith(".quarantine"):
            return False, "ERR_PRIOR_QUARANTINE"
        m = re.fullmatch(r"(B-[A-Za-z0-9_-]{4,40})\.(claimed|reaped|result|closed|reconciled)", fn)
        if not m:
            return False, f"ERR_UNKNOWN_LEDGER_FILE:{fn}"
        by_batch.setdefault(m.group(1), set()).add(m.group(2))

    for bid, exts in by_batch.items():
        if "claimed" not in exts:
            return False, f"ERR_ORPHAN_LEDGER:{bid}"
        if not {"reaped", "result", "closed"}.issubset(exts):
            return False, f"ERR_INCOMPLETE_LEDGER:{bid}"
        try:
            res_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.result"), "r", encoding="utf-8"))
            cls_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.closed"), "r", encoding="utf-8"))
            reap_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.reaped"), "r", encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False, f"ERR_CORRUPT_LEDGER:{bid}"
        if res_obj.get("batch_id") != bid or cls_obj.get("batch_id") != bid or reap_obj.get("batch_id") != bid:
            return False, f"ERR_LEDGER_ID_MISMATCH:{bid}"
        if res_obj.get("verdict") != "PASS":
            if "reconciled" not in exts:
                return False, f"ERR_UNRECONCILED_FAIL:{bid}"
            try:
                rec_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.reconciled"), "r", encoding="utf-8"))
                res_sha = hashlib.sha256(open(os.path.join(LEDGER_DIR, f"{bid}.result"), "rb").read()).hexdigest()
                if rec_obj.get("batch_id") != bid or rec_obj.get("prior_result_sha256") != res_sha or rec_obj.get("disposition") != "ISOLATED_AND_CLEARED":
                    return False, f"ERR_INVALID_RECONCILE:{bid}"
            except (OSError, json.JSONDecodeError):
                return False, f"ERR_CORRUPT_RECONCILE:{bid}"
    return True, "OK"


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
        if not os.path.exists(BOOT_PROOF):
            print("ERR_BOOT_DISARM_MISSING", file=sys.stderr)
            return 65
        bp = json.load(open(BOOT_PROOF, "r", encoding="utf-8"))
        cur_boot_id = open("/proc/sys/kernel/random/boot_id", "r", encoding="utf-8").read().strip()
        if bp.get("boot_id") != cur_boot_id or bp.get("disarm_status") != "OK":
            print("ERR_BOOT_DISARM_UNVERIFIED", file=sys.stderr)
            return 65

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
        nr = run_cmd_bounded(["systemctl", "show", "-p", "NeedDaemonReload", "--value", TARGET_UNIT], min(2.0, rem_total()))
        if nr is None or nr.returncode != 0 or nr.stdout.strip() != "no":
            print("ERR_UNIT_RELOAD_NEEDED", file=sys.stderr)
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

        ok_ledger, ledger_err = check_prior_ledger_complete()
        if not ok_ledger:
            print(ledger_err, file=sys.stderr)
            return 74

        claimed_p = os.path.join(LEDGER_DIR, f"{batch_id}.claimed")
        reaped_p = os.path.join(LEDGER_DIR, f"{batch_id}.reaped")
        result_p = os.path.join(LEDGER_DIR, f"{batch_id}.result")
        closed_p = os.path.join(LEDGER_DIR, f"{batch_id}.closed")
        if any(os.path.exists(p) for p in (claimed_p, reaped_p, result_p, closed_p)):
            print("ERR_BATCH_ALREADY_CONSUMED", file=sys.stderr)
            return 74

        # C1: pre-launch checks parent slice_cg ONLY (cold start may have no svc_cg yet)
        slice_cg = resolve_cg_path(TARGET_SLICE, min(2.0, rem_total()))
        if not slice_cg or not os.path.exists(os.path.join(slice_cg, "cgroup.events")):
            print("ERR_SLICE_UNOBSERVABLE", file=sys.stderr)
            return 75
        pre_pop, pre_desc = read_slice_cg(slice_cg)
        if pre_pop != 0 or len(pre_desc) != 0:
            print("ERR_NONZERO_BASELINE", file=sys.stderr)
            return 75

        # C2: verify ownership/mode on META_DIR & block on ANY residual ready dirs
        target_gid = os.stat(TARGET_DIR).st_gid
        md_st = os.stat(META_DIR)
        if md_st.st_uid != 0 or md_st.st_gid != target_gid or stat.S_IMODE(md_st.st_mode) != 0o750:
            print("ERR_META_DIR_OWNERSHIP", file=sys.stderr)
            return 75
        if os.path.exists(READY_ROOT) and os.listdir(READY_ROOT):
            print("ERR_RESIDUAL_READY_DIRS_PRESENT", file=sys.stderr)
            return 75

        run_nonce = secrets.token_hex(16)
        meta_bytes = (json.dumps({"batch_id": batch_id, "run_nonce": run_nonce}) + "\n").encode("utf-8")
        atomic_replace_meta(META_FILE, meta_bytes, target_gid)

        claim_bytes = (json.dumps({"batch_id": batch_id, "commit": commit, "run_nonce": run_nonce, "t_accept_ns": t_accept_ns}) + "\n").encode("utf-8")
        write_all_and_fsync(claimed_p, claim_bytes, 0o600, excl=True)

        batch_dir = os.path.join(LOG_ROOT, batch_id)
        os.makedirs(batch_dir, mode=0o700, exist_ok=True)
        timeline = [f"t_accept_ns={t_accept_ns} slice_cg={slice_cg} pre_pop={pre_pop}"]
        cg_samples = [f"pre pop={pre_pop} desc_pids={len(pre_desc)}"]
        coherent_ready = None

        def bounded_fail_close(first_fail: str) -> int:
            t_stop_req = time.monotonic_ns()
            stop_rem = min(10.0, rem_total() - 15.0)
            stop_r = run_cmd_bounded(["systemctl", "stop", TARGET_UNIT], stop_rem)
            stop_rc = -1 if stop_r is None else stop_r.returncode
            t_reap = time.monotonic_ns()
            reap_ok = False
            while (time.monotonic_ns() - t_reap) / 1e9 <= 10.0 and rem_total() > 15.0:
                pop, desc = read_slice_cg(slice_cg)
                cg_samples.append(f"fail_stop dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} pop={pop} desc={len(desc)}")
                if pop == 0 and len(desc) == 0:
                    reap_ok = True
                    break
                time.sleep(0.1)
            reap_st = "CLEARED" if (reap_ok and stop_rc == 0) else "UNCLEARED"
            write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), ("\n".join(timeline) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "cgroup-samples.log"), ("\n".join(cg_samples) + "\n").encode("utf-8"), 0o600, excl=False)
            if reap_st == "CLEARED":
                write_all_and_fsync(reaped_p, (json.dumps({"batch_id": batch_id, "reap": reap_st}) + "\n").encode("utf-8"), 0o600, excl=True)
            write_all_and_fsync(result_p, (json.dumps({"batch_id": batch_id, "verdict": "FAIL", "biz": "FAIL", "reap": reap_st, "evidence": "INCOMPLETE", "first_fail": first_fail}) + "\n").encode("utf-8"), 0o600, excl=True)
            write_all_and_fsync(closed_p, (json.dumps({"batch_id": batch_id, "closed": "FAIL"}) + "\n").encode("utf-8"), 0o600, excl=True)
            return 76

        def on_sig(signum, _frame):
            sys.exit(bounded_fail_close(f"CTRL_SIGNAL_{signum}"))

        signal.signal(signal.SIGTERM, on_sig)
        signal.signal(signal.SIGINT, on_sig)

        try:
            ready_rem = 15.0 - (time.monotonic_ns() - t_accept_ns) / 1e9
            s_res = run_cmd_bounded(["systemctl", "start", TARGET_UNIT], min(ready_rem, rem_total()))
            if s_res is None or s_res.returncode != 0:
                return bounded_fail_close("ERR_START_FAILED_OR_TIMEOUT")

            ready_file = os.path.join(READY_ROOT, batch_id, "ready.json")
            svc_cg = None
            while (time.monotonic_ns() - t_accept_ns) / 1e9 <= 15.0:
                svc_cg = resolve_cg_path(TARGET_UNIT, min(1.0, 15.0 - (time.monotonic_ns() - t_accept_ns) / 1e9))
                pop, desc = read_slice_cg(slice_cg)
                svc_pids = read_svc_pids(svc_cg) if (svc_cg and svc_cg.startswith(slice_cg + "/")) else []
                cg_samples.append(f"ready_poll dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} pop={pop} svc_pids={len(svc_pids)}")
                if pop == 1 and len(svc_pids) > 0 and os.path.exists(ready_file):
                    try:
                        rdata = json.load(open(ready_file, "r", encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        rdata = {}
                    all_nnp = True
                    inner_matched = False
                    inner_pid_str = str(rdata.get("inner_pid", ""))
                    for pid in svc_pids:
                        try:
                            st_txt = open(f"/proc/{pid}/status", "r", encoding="utf-8").read()
                            if not re.search(r"^NoNewPrivs:\t1$", st_txt, re.MULTILINE):
                                all_nnp = False
                            m_ns = re.search(r"^NSpid:\t(.+)$", st_txt, re.MULTILINE)
                            if m_ns and inner_pid_str and inner_pid_str in m_ns.group(1).split():
                                inner_matched = True
                        except OSError:
                            all_nnp = False
                    now_ready_ns = time.monotonic_ns()
                    if (
                        (now_ready_ns - t_accept_ns) / 1e9 <= 15.0
                        and rdata.get("batch_id") == batch_id
                        and rdata.get("run_nonce") == run_nonce
                        and rdata.get("no_new_privs") == "1"
                        and all_nnp
                        and inner_matched
                    ):
                        coherent_ready = {"dt_ms": (now_ready_ns - t_accept_ns) // 1000000, "svc_cg": svc_cg, "svc_pids": svc_pids, "ready": rdata}
                        break
                time.sleep(0.1)

            if coherent_ready is None:
                return bounded_fail_close("ERR_READY_COHERENT_TIMEOUT")

            t_stop_req = None
            t_reap_start = None
            biz_status = "FAIL"
            reap_status = "UNCLEARED"
            first_fail = "NONE"

            while True:
                if rem_total() <= 15.0:
                    return bounded_fail_close("ERR_TOTAL_BUDGET_120S")
                pop, desc = read_slice_cg(slice_cg)
                st_r = run_cmd_bounded(
                    ["systemctl", "show", "-p", "ActiveState", "-p", "Result", "-p", "ActiveEnterTimestampMonotonic", "-p", "ActiveExitTimestampMonotonic", "-p", "InactiveEnterTimestampMonotonic", TARGET_UNIT],
                    min(2.0, rem_total() - 15.0),
                )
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
                        reap_dt = (time.monotonic_ns() - t_reap_start) / 1e9
                        ae = int(props.get("ActiveEnterTimestampMonotonic", "0") or "0")
                        ax = int(props.get("ActiveExitTimestampMonotonic", "0") or "0")
                        ie = int(props.get("InactiveEnterTimestampMonotonic", "0") or "0")
                        ts_valid = ae > 0 and ax >= ae and ie >= ax
                        run_s = (ax - ae) / 1e6 if ts_valid else 999.0
                        stop_s = (ie - ax) / 1e6 if ts_valid else 999.0
                        if reap_dt <= 10.0:
                            reap_status = "CLEARED"
                        else:
                            first_fail = "ERR_REAP_10S_TIMEOUT"
                        if reap_status == "CLEARED" and ts_valid and run_s <= 30.0 and stop_s <= 10.0 and st == "inactive" and res_str == "success":
                            biz_status = "PASS"
                        elif first_fail == "NONE":
                            first_fail = f"TS_{ts_valid}_RUN_{run_s:.3f}_STOP_{stop_s:.3f}_UNIT_{st}_{res_str}"
                        break
                    if (time.monotonic_ns() - t_reap_start) / 1e9 > 10.0:
                        first_fail = "ERR_REAP_10S_TIMEOUT"
                        break
                elif t_stop_req is not None and (time.monotonic_ns() - t_stop_req) / 1e9 > 10.0:
                    return bounded_fail_close("ERR_STOP_10S_TIMEOUT")
                time.sleep(0.2)

            t_persist = time.monotonic_ns()
            write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), ("\n".join(timeline) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "cgroup-samples.log"), ("\n".join(cg_samples) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "unit-status.txt"), st_r.stdout.encode("utf-8"), 0o600, excl=False)
            reap_ev = {"parent_reap": "OBSERVED_IN_INNER_LOG", "pid1_reap": "NOT_PROVEN_BY_NATURAL_EXIT", "systemd_manager_reap": reap_status}
            write_all_and_fsync(os.path.join(batch_dir, "reap-evidence.json"), (json.dumps(reap_ev) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "ready-verify.json"), (json.dumps(coherent_ready) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "verdict-pre.json"), (json.dumps({"biz": biz_status, "reap": reap_status, "first_fail": first_fail}) + "\n").encode("utf-8"), 0o600, excl=False)

            man_lines = []
            for fn in REQUIRED_FILES:
                fp = os.path.join(batch_dir, fn)
                if not os.path.isfile(fp) or os.path.getsize(fp) == 0:
                    raise OSError(f"missing_or_empty:{fn}")
                h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
                man_lines.append(f"{h}  {fn}")
            man_path = os.path.join(batch_dir, "manifest.sha256")
            write_all_and_fsync(man_path, ("\n".join(man_lines) + "\n").encode("utf-8"), 0o600, excl=False)

            seen_fns = []
            rehash_ok = True
            for ln in open(man_path, "r", encoding="utf-8").read().splitlines():
                h_exp, fn = ln.split("  ", 1)
                seen_fns.append(fn)
                if hashlib.sha256(open(os.path.join(batch_dir, fn), "rb").read()).hexdigest() != h_exp:
                    rehash_ok = False
            exact_set = (len(seen_fns) == len(REQUIRED_FILES) and set(seen_fns) == set(REQUIRED_FILES))
            man_sha = hashlib.sha256(open(man_path, "rb").read()).hexdigest()

            if reap_status == "CLEARED":
                write_all_and_fsync(reaped_p, (json.dumps({"batch_id": batch_id, "reap": "CLEARED"}) + "\n").encode("utf-8"), 0o600, excl=True)
            t_res_done = time.monotonic_ns()
            ev_ok = rehash_ok and exact_set and (t_res_done - t_persist) / 1e9 <= 15.0 and rem_total() >= 0.0
            ev_status = "COMPLETE" if ev_ok else "INCOMPLETE"
            if not ev_ok and first_fail == "NONE":
                first_fail = "ERR_EVIDENCE_15S_OR_SET_MISMATCH"
            verdict = "PASS" if (biz_status == "PASS" and reap_status == "CLEARED" and ev_status == "COMPLETE") else "FAIL"
            write_all_and_fsync(
                result_p,
                (json.dumps({"batch_id": batch_id, "verdict": verdict, "biz": biz_status, "reap": reap_status, "evidence": ev_status, "manifest_sha256": man_sha, "t_persist_done_ns": t_res_done, "first_fail": first_fail}) + "\n").encode("utf-8"),
                0o600,
                excl=True,
            )
            write_all_and_fsync(closed_p, (json.dumps({"batch_id": batch_id, "closed": verdict}) + "\n").encode("utf-8"), 0o600, excl=True)
            return 0 if verdict == "PASS" else 78
        except Exception as exc:
            q_p = os.path.join(LEDGER_DIR, f"{batch_id}.quarantine")
            if not os.path.exists(q_p):
                write_all_and_fsync(q_p, (json.dumps({"batch_id": batch_id, "error": type(exc).__name__}) + "\n").encode("utf-8"), 0o600, excl=True)
            return 79
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


if __name__ == "__main__":
    sys.exit(main())
```
4. **`/opt/pc08-ops/bin/pc08-target-exec`**（`0750`，SHA-256：`b4753237250e0afd1956b5f42713c1b97f12b0475bc2949ee118a705dca38b96`）：
```python
#!/usr/bin/env python3
import json
import os
import sys

# Confined by AppArmor profile pc08-target-exec (/etc/apparmor.d/pc08-target-exec)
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
        "import json, os, signal, subprocess, sys\n"
        "p = subprocess.Popen(['/bin/sleep', '5'])\n"
        "nnp = [ln.split()[1] for ln in open('/proc/self/status').read().splitlines() if ln.startswith('NoNewPrivs:')][0]\n"
        "tmp = sys.argv[3] + '.tmp'\n"
        "fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o640)\n"
        "os.write(fd, (json.dumps({'batch_id': sys.argv[1], 'run_nonce': sys.argv[2], 'inner_pid': p.pid, 'no_new_privs': nnp}) + '\\n').encode())\n"
        "os.fsync(fd)\n"
        "os.close(fd)\n"
        "os.replace(tmp, sys.argv[3])\n"
        "signal.signal(signal.SIGTERM, lambda *_: (p.terminate(), p.wait(), sys.exit(0)))\n"
        "sys.exit(p.wait())\n"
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

## 7. `SUP-02` 宿主只读盘点申请草案（仅申请草稿，不授予盘点权限）

| 待审字段 | 拟定范围或需要的依据 |
|---|---|
| 主体、对象、时段 | 仅 `ROLE-OPS-OWNER`，登记 Windows 宿主的 `PC08-VM01`，**原机全程 `Off`**。日期及起止**待定**（原 `13:00–14:00 UTC+8` 未执行已过期）。 |
| 盘点申请的读取范围 | 已有 Hyper-V 只读查询（`Get-VM`/`Get-VMSnapshot`/`Get-VHD` 等）及本机现有只读工具清单（工具版本/WSL2 可用性留作**拟盘点项**）。仅查 `PC08-VM01` 状态、策略与通道、两检查点、活动叶至全部父层只读元数据、所在卷与 `<ext-evidence-vault>` 可用容量（不引用历史 `433.8 GiB`）、既有授权无敏样本目录清单及脱敏摘要依据。**只查获准现有记录，不扫盘找样本。** |
| 互斥与回执 | 所有者核备份与维护计划、`VSS` 依赖、磁盘合并及并行作业冲突。回执列每层代号、父子关系、实际占用、独立介质与容量、工具可用性、无敏样本有无及来源。仅在独立保管区记脱敏结果；若需写盘先注明位置、大小与失败保护。 |
| 不含事项 | **不开机、不启动 WSL、不挂接任何盘、不做全盘哈希、不复制、不改父指针、不动 `KVP`/`VSS`/网络/账户或检查点。** 非独占、状态或链变化、需变更状态才能读取即停报。 |
| 后续另案 | 先用盘点结果计算总容量、空间余量与逐层读速，再另拟完整独立副本制作申请（双向核长核摘要、父层引用只落副本、失败保留、撤出复核；副本制作与只读导出分别审批；无可信既有样本限核可读性）。完整副本、分层只读、样本、备份、容量和耗时未齐前**不定导出预检窗**。 |

- **历史保留边界**：保留两处检查点与差分链、`SNAP-00-CLEAN-OS` 已创建未验证、`09:13` IPv6 缺口不回填；沿用 `2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结。
