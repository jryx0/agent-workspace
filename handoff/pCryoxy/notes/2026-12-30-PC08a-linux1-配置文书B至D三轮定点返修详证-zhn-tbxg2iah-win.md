---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置文书 B–D 三轮定点返修详证（回应 G `4cb3c631`）

> **文书声明**：本文件严格回应 G 裁定 `4cb3c631e51aeb177774ac853210fb99cdf00605`（`2026-12-30 09:52 UTC+8`），仅补 `77f4a1cbf388e3dbec3913369c2fb166744b2cd3`（详证 `fe6c14b7...`）中 B、C、D 三项差额。**仅用已有批准书面资料，不探测、不运行、不执行片段、不访问现场或产品工作树；A、`SUP-04`（`eec8cda` 通过）、E 方向与 WorkBuddy `a67dd07` 均只引用不重复。**
> 全文严格分列：**【书面设计】**、**【程序实际判据】**、**【待实测项 / 缺证处理】**。

---

## 1. 定位与已签项只引用

- **上游引用**：G `4cb3c631`、`77f4a1c`（详证 `fe6c14b7...`）、`eec8cda`（`SUP-04` 通过）、WorkBuddy `a67dd07`（单列不重交）。产品双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014` 仅引用。
- **只引用项**：A 书面通过（`0a1bd5f`）；`SUP-04` 备料验签通过（`eec8cda`）；E（`77f4a1c:83–129`）解释器策略与双栈分列作书面验收方向，实际加载与效果留待独立实证。

---

## 2. B 项返修（逐条对照 `77f4a1c:26, 30, 287–321, 362–370, 445`）

| `77f4a1c` 行号 / 原文 | 修订 | 判定依据 | 缺证处理 | 反例与正常路径 |
|---|---|---|---|---|
| `26, 30, 287–321`（仅查 `claimed` 文件名、另三件比批号、只查 `result!=PASS`） | `check_prior_ledger_complete()` 解析并核对全部 4 件 JSON（`.claimed`/`.reaped`/`.result`/`.closed`）+ `manifest.sha256` 复算一致性；`.claimed` 须含合法 `commit`/`run_nonce`/`t_accept_ns>0` | 同号 `PASS` 若 `evidence!=COMPLETE`、`closed!=PASS` 或清单不一致均属矛盾，不能放行 | 缺任一文件、JSON 损坏或清单缺件即判 `ERR_*` 阻断 | 见下方 B1 四条纸面判定；正常路径四件一致且清单吻合记 `CLEAN_PASS` |
| `301, 445`（`UNCLEARED` 无 `reaped` 也可被 `.reconciled` 解锁） | 明确分列**可对账失败批**（`reaped=CLEARED`、`result=FAIL`、`closed=FAIL`）vs **硬冻结批**（`UNCLEARED`/缺 `.reaped`/缺终件/损坏 `.claimed`/`.quarantine`/`.overrun`/`hard-freeze.flag`） | 未收空或终件缺失不可靠单一 `.reconciled` 自动解锁，须先人工现场隔离、外部台账记 `REVOKED/FAILED` 并还原/重批 | 缺少 `.reaped` 或存在 `.quarantine`/`.overrun` 永久锁死新批准入 | 见下方「已空但缺证」「终件中断」「孤件」「已人工处置后新批」 |
| `362–370`（仅查 `TARGET_UNIT` `NeedDaemonReload`） | `SYSTEMD_UNITS` 覆盖全部 5 个单元，逐一核 `LoadState=="loaded"`、`NeedDaemonReload=="no"`、`FragmentPath==预期路径`；`aa-status`/`visudo -cf` 单列现场实测 | 单查目标单元无法证明 `pc08-boot-disarm.service`、两 `slice` 与 `pc08-ctrl.service` 已实际载入 | 加载状态不符直接 `ERR_UNIT_LOAD_MISMATCH`；`aa-status`/`visudo` 列【待实测项】 | 任一单元未加载或 `NeedDaemonReload=yes` 均拒 `65` |

| B1 四条纸面判定 | 账本与目录状态 | 程序实际判据与所有者处置边界 |
|---|---|---|
| 1. 已空但缺证 | 进程已空、`.reaped=CLEARED`、`.result(verdict=FAIL, evidence=INCOMPLETE)`、`.closed=FAIL` | 属可对账失败批；未补有效 `.reconciled` 前拒 `ERR_UNRECONCILED_FAIL`；所有者外部核证并写 `.reconciled` 后保留原失败件，仅准入新批号 |
| 2. 终件中断 | 有有效 `.claimed`，但缺 `.reaped`/`.result`/`.closed` 之一或 JSON 损坏 | **硬冻结**：`ERR_INCOMPLETE_TERMINAL_HARD_FREEZE`/`ERR_CORRUPT_TERMINAL_JSON`，禁止 `.reconciled` 自动解锁，须所有者离线隔离与重批 |
| 3. 孤件 | 仅有 `.reaped`/`.result`/`.closed` 而无 `.claimed`，或存在未知文件 | **硬冻结**：`ERR_ORPHAN_LEDGER`/`ERR_UNKNOWN_LEDGER_FILE`，禁止自动清理，须人工对账与处置 |
| 4. 已人工处置后新批 | 旧批为可对账失败批且 `.reconciled` 含精确 `prior_result_sha256` 与 `ISOLATED_AND_CLEARED` | 旧批原件不动记 `RECONCILED`；**不同新批号**经全部前置校验后可进入新批；硬冻结批须还原/重批 |

---

## 3. C 项返修（逐条对照 `77f4a1c:267–275, 411–413, 475–495, 558, 590, 629–644`）

| `77f4a1c` 行号 / 原文 | 修订 | 判定依据 | 缺证处理 | 反例与正常路径 |
|---|---|---|---|---|
| `267–275`（`os.walk` 默认忽略权限/读错） | `os.walk(slice_cg, onerror=_raise_walk_err)` 且 `pop not in (0, 1)` 抛 `OSError` | 遍历失败不可误计为空列表 | 任一读错直接异常进 `bounded_fail_close`/隔离 | 反例：权限受限读失败 → 抛 `OSError` 不判 `CLEARED` |
| `411–413, 629–641`（`READY_ROOT` 非空即拒，未区分正常归档） | 归档 `ready.json` 至 `<LOG_ROOT>/<bid>/ready-marker.archived.json` 并入清单；`check_ready_root_clean()` 允许已 `CLEAN_PASS`/`RECONCILED` 且归档 SHA-256 吻合的旧批只读目录，**拒绝同号、未知或未归档残留** | 既支持首批正常结束后下一批再入，又杜绝自动清扫或放行异常残留 | 未归档、摘要不符或未知目录 → `ERR_UNKNOWN_OR_UNCLOSED_READY` | 反例1：正常首批后新批 → 核归档匹配放行；反例2：未知目录 `X` → 拒 `75` |
| `475–495`（`inner_pid_str in m_ns.group(1).split()`） | 严格校验 `len(cols)==2`、`cols[0]==pid`、`cols[1]==inner_pid_str`、`Name:	sleep` 与 `NoNewPrivs:	1` 在同一 `svc_pid` 上 | 防止宿主 PID 恰好等于别层数字的误匹配，锁定同一进程 | 任一字段不符或读取失败不置 `inner_matched` | 反例：仅宿主 PID 与 `inner_pid` 碰巧相同但第二列不等 → 拒 |
| `558, 590, 629–644`（写死 `OBSERVED_IN_INNER_LOG`、无真实日志、复用 `reap_status`、`verdict=PASS` 易混六项） | `pc08-target-exec` 内层实写 `parent-reap.json`（含 `child_pid`、`wait_rc`）；`pid1_reap` 固定 `NOT_PROVEN_BY_NATURAL_EXIT`；`systemd_manager_reap` 独立记录 `KillMode`/`ActiveState`/`Result`/`ExecMainCode`/`ExecMainStatus`/`slice_populated`/`slice_desc_pids`；明示 `verdict=PASS` 不代签六项验收 | 三层收取来源各自独立、不互相替代，不把 `wait` 语句当作已取得日志 | 缺 `parent-reap.json` 记 `MISSING_OR_KILLED`；PID 1 留待单独孤儿探针 | 正常路径：`parent-reap.json` 有实值、`pid1` 标未证、`systemd` 核满 7 字段 |

---

## 4. D 项返修（逐条对照 `77f4a1c:245–247, 430–435, 511–513, 527–543, 585–603`）

| `77f4a1c` 行号 / 原文 | 修订 | 判定依据 | 缺证处理 | 反例（含 G 指定情景） |
|---|---|---|---|---|
| `513, 527–543`（先采空再查状态、以首次见终态起算） | 先 `systemctl show` 取 `InactiveEnterTimestampMonotonic`（`ie`），终态后才采空并记录 `t_empty_us`，要求 `t_empty_us >= ie` 且 `(t_empty_us - ie)/1e6 <= 10.0` | 同一 `CLOCK_MONOTONIC` 锚定终态并在其后确认空 | 缺时标或 `>10.0s` 记 `ERR_REAP_10S_OR_TS_INVALID` | **G 反例**：终态在第 `11s`、`22s` 才采到空 → `reap_s = 11.0s > 10.0s`，判败！ |
| `585–598`（`.result`/`.closed` 落盘前已完成 `15s`/`120s` 判定） | 在 `.result` 与 `.closed` `fsync` 完成后再采 `t_final_disk_ns`；若距 `t_persist > 15.0s` 或距 `t_accept_ns > 120.0s`，立即写 `<bid>.overrun` 冻结该批 | 覆盖最终落盘与目录 `fsync` 全程 | 超时写 `.overrun` 使该批永久失效并退 `78` | **G 反例**：`14.99s` 写前未超，`.result`/`.closed` 耗 `0.02s` → `15.01s > 15.0s` → 写 `.overrun` 判败！ |
| `245–247, 430–435, 511–512`（剩 `<=15s` 进 `bounded_fail_close` 致 `stop_rem<=0`） | 运行轮询在 `rem_total() <= 35.0` 即触发 `bounded_fail_close`，为 `stop(10s)+reap(10s)+persist(15s)` 预留完整正预算 | 保证任何时刻退出均能发 `stop`、核空与留证 | 预算不足不夹紧虚增，直接进入有界收尾 | 反例：运行卡死至 `85.1s`（剩 `34.9s`）→ 触发 `ERR_RUN_BUDGET_RESERVED_35S`，仍有 `10+10+15s` 完成收尾 |
| `599–603`（二次写失败可能丢证无兜底） | `bounded_fail_close` 与外层 `except` 均嵌套 `outer_emergency_freeze()`：二次写失败时向 `stderr`（`journald`）输出结构化 `CRITICAL` 并写 `/run/pc08-ops/hard-freeze.flag`，由 `pc08-ctrl.service` `TimeoutStartSec=120s`+`KillMode=control-group` 作外层独立兜底 | 双重落盘失败时不静默放行下一批 | 任何写失败均置 `hard-freeze.flag` 并退 `79` | 反例：`.quarantine` 写抛 `ENOSPC` → `stderr` 留痕 + `hard-freeze.flag` 阻断后续准入 |

### 分阶段起算、终点、独立预算与失败状态表（严守旧限）

| 阶段 | 起算点（`CLOCK_MONOTONIC`） | 终点 | 独立预算 | 失败 / 超限状态 |
|---|---|---|---|---|
| 1. 就绪 | `t_accept_ns`（锁内受理） | 同次快照完成 + `<= t_accept_ns + 15s` | `15 s` | `ERR_READY_COHERENT_TIMEOUT` / `verdict=FAIL` |
| 2. 运行 | `ActiveEnterTimestampMonotonic` | `ActiveExitTimestampMonotonic` | `30 s` | `RuntimeMaxSec=30s` 或 `ERR_RUN_BUDGET_RESERVED_35S` → `biz=FAIL` |
| 3. 停止 | `min(t_stop_req, ActiveExit)` | `InactiveEnterTimestampMonotonic` | `10 s` | `ERR_STOP_10S_TIMEOUT` / `STOP > 10.0` → `verdict=FAIL` |
| 4. 收空 | `InactiveEnterTimestampMonotonic` | 终态后实测 `pop==0` & `desc==0`（`t_empty_us`） | `10 s` | `ERR_REAP_10S_OR_TS_INVALID` → `reap=UNCLEARED`（硬冻结） |
| 5. 留证 | `t_persist`（进落盘阶段） | `.result` + `.closed` `fsync` 完成（`t_final_disk_ns`） | `15 s` | `ERR_MANIFEST_*` 或 `.overrun`（硬冻结） |
| 6. 总限 | `t_accept_ns` | `t_final_disk_ns`（含 `.closed`） | `120 s` | `.overrun` / `TimeoutStartSec=120s` 外层兜底 |

---

## 5. 更新正文与程序实算 LF+末换行 SHA-256 清单

> 未变动 8 件沿用 `77f4a1c`/`0a1bd5f`/`df231e3` 实算 SHA-256：`pc08-ops.sudoers`（`193444a8...`）、`active-batch.json`（`bd8f7453...`）、`pc08-boot-disarm`（`58ea760f...`）、`pc08-boot-disarm.service`（`4f2f0b5c...`）、`pc08-ctrl.slice`（`f801b636...`）、`pc08-ctrl.service`（`e6afe136...`）、`pc08-target.slice`（`f8cb3bb2...`）、`pc08-target.service`（`7f435e0a...`）、`pc08-target-exec.aa`（`4639b942...`）、`approved-pin.json`（`767340a7...`）。

1. **`/opt/pc08-ops/bin/pc08-run-batch`**（`0700`，SHA-256：`65031a27e396a1c25092b568f4ecf4b74155373aeb1d41250639a472fcdaa372`）：
```python
#!/usr/bin/env python3
import fcntl
import hashlib
import json
import os
import re
import secrets
import shutil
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
HARD_FREEZE_FLAG = "/run/pc08-ops/hard-freeze.flag"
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

SYSTEMD_UNITS = {
    "pc08-boot-disarm.service": "/etc/systemd/system/pc08-boot-disarm.service",
    "pc08-ctrl.slice": "/etc/systemd/system/pc08-ctrl.slice",
    "pc08-ctrl.service": "/etc/systemd/system/pc08-ctrl.service",
    "pc08-target.slice": "/etc/systemd/system/pc08-target.slice",
    "pc08-target.service": "/etc/systemd/system/pc08-target.service",
}
CONTROLLED_PATHS = {
    "pc08-run-batch": "/opt/pc08-ops/bin/pc08-run-batch",
    "pc08-target-exec": "/opt/pc08-ops/bin/pc08-target-exec",
    "pc08-boot-disarm": "/opt/pc08-ops/bin/pc08-boot-disarm",
    **SYSTEMD_UNITS,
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
    "ready-marker.archived.json",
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


def _raise_walk_err(err: OSError) -> None:
    raise err


def read_slice_cg(slice_cg: str):
    ev_txt = open(os.path.join(slice_cg, "cgroup.events"), "r", encoding="utf-8").read()
    pop = next((int(ln.split()[1]) for ln in ev_txt.splitlines() if ln.startswith("populated ")), -1)
    if pop not in (0, 1):
        raise OSError("invalid_populated_value")
    desc_pids = []
    for root, _dirs, files in os.walk(slice_cg, onerror=_raise_walk_err):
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


def verify_manifest_on_disk(batch_dir: str) -> tuple[bool, str]:
    man_path = os.path.join(batch_dir, "manifest.sha256")
    if not os.path.isfile(man_path):
        return False, "ERR_MISSING_MANIFEST"
    seen = []
    for ln in open(man_path, "r", encoding="utf-8").read().splitlines():
        if "  " not in ln:
            return False, "ERR_MALFORMED_MANIFEST"
        h_exp, fn = ln.split("  ", 1)
        seen.append(fn)
        fp = os.path.join(batch_dir, fn)
        if not os.path.isfile(fp) or os.path.getsize(fp) == 0:
            return False, f"ERR_MANIFEST_MISSING_FILE:{fn}"
        if hashlib.sha256(open(fp, "rb").read()).hexdigest() != h_exp:
            return False, f"ERR_MANIFEST_HASH_MISMATCH:{fn}"
    if len(seen) != len(REQUIRED_FILES) or set(seen) != set(REQUIRED_FILES):
        return False, "ERR_MANIFEST_SET_MISMATCH"
    return True, hashlib.sha256(open(man_path, "rb").read()).hexdigest()


def check_prior_ledger_complete() -> tuple[bool, str, dict]:
    if os.path.exists(HARD_FREEZE_FLAG):
        return False, "ERR_HARD_FREEZE_ACTIVE", {}
    entries = os.listdir(LEDGER_DIR)
    by_batch = {}
    for fn in entries:
        m = re.fullmatch(r"(B-[A-Za-z0-9_-]{4,40})\.(claimed|reaped|result|closed|reconciled|quarantine|overrun)", fn)
        if not m:
            return False, f"ERR_UNKNOWN_LEDGER_FILE:{fn}", {}
        by_batch.setdefault(m.group(1), set()).add(m.group(2))

    batch_states = {}
    for bid, exts in by_batch.items():
        if "quarantine" in exts or "overrun" in exts:
            return False, f"ERR_HARD_FREEZE_BATCH:{bid}", {}
        if "claimed" not in exts:
            return False, f"ERR_ORPHAN_LEDGER:{bid}", {}
        try:
            clm = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.claimed"), "r", encoding="utf-8"))
            if clm.get("batch_id") != bid or not re.fullmatch(r"[0-9a-f]{40}", clm.get("commit", "")) or not clm.get("run_nonce") or clm.get("t_accept_ns", 0) <= 0:
                return False, f"ERR_CORRUPT_CLAIMED:{bid}", {}
        except (OSError, json.JSONDecodeError):
            return False, f"ERR_CORRUPT_CLAIMED:{bid}", {}

        if not {"reaped", "result", "closed"}.issubset(exts):
            return False, f"ERR_INCOMPLETE_TERMINAL_HARD_FREEZE:{bid}", {}
        try:
            reap_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.reaped"), "r", encoding="utf-8"))
            res_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.result"), "r", encoding="utf-8"))
            cls_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.closed"), "r", encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False, f"ERR_CORRUPT_TERMINAL_JSON:{bid}", {}
        if reap_obj.get("batch_id") != bid or res_obj.get("batch_id") != bid or cls_obj.get("batch_id") != bid:
            return False, f"ERR_LEDGER_ID_MISMATCH:{bid}", {}
        if reap_obj.get("reap") != "CLEARED":
            return False, f"ERR_UNCLEARED_HARD_FREEZE:{bid}", {}

        is_clean_pass = (
            res_obj.get("verdict") == "PASS"
            and res_obj.get("biz") == "PASS"
            and res_obj.get("reap") == "CLEARED"
            and res_obj.get("evidence") == "COMPLETE"
            and cls_obj.get("closed") == "PASS"
        )
        if res_obj.get("verdict") == "PASS" and not is_clean_pass:
            return False, f"ERR_LEDGER_CONTRADICTION:{bid}", {}
        if is_clean_pass:
            ok_m, man_res = verify_manifest_on_disk(os.path.join(LOG_ROOT, bid))
            if not ok_m or man_res != res_obj.get("manifest_sha256"):
                return False, f"ERR_MANIFEST_CONSISTENCY:{bid}", {}
            batch_states[bid] = "CLEAN_PASS"
        else:
            if "reconciled" not in exts:
                return False, f"ERR_UNRECONCILED_FAIL:{bid}", {}
            try:
                rec_obj = json.load(open(os.path.join(LEDGER_DIR, f"{bid}.reconciled"), "r", encoding="utf-8"))
                res_sha = hashlib.sha256(open(os.path.join(LEDGER_DIR, f"{bid}.result"), "rb").read()).hexdigest()
                if rec_obj.get("batch_id") != bid or rec_obj.get("prior_result_sha256") != res_sha or rec_obj.get("disposition") != "ISOLATED_AND_CLEARED":
                    return False, f"ERR_INVALID_RECONCILE:{bid}", {}
            except (OSError, json.JSONDecodeError):
                return False, f"ERR_CORRUPT_RECONCILE:{bid}", {}
            batch_states[bid] = "RECONCILED"
    return True, "OK", batch_states


def check_ready_root_clean(batch_id: str, batch_states: dict) -> tuple[bool, str]:
    if not os.path.exists(READY_ROOT):
        return True, "OK"
    for entry in os.listdir(READY_ROOT):
        if entry == batch_id:
            return False, "ERR_SAME_BATCH_READY_EXISTS"
        if batch_states.get(entry) not in ("CLEAN_PASS", "RECONCILED"):
            return False, f"ERR_UNKNOWN_OR_UNCLOSED_READY:{entry}"
        archived = os.path.join(LOG_ROOT, entry, "ready-marker.archived.json")
        live = os.path.join(READY_ROOT, entry, "ready.json")
        if not os.path.isfile(archived) or not os.path.isfile(live):
            return False, f"ERR_UNARCHIVED_READY:{entry}"
        if hashlib.sha256(open(archived, "rb").read()).hexdigest() != hashlib.sha256(open(live, "rb").read()).hexdigest():
            return False, f"ERR_ARCHIVED_READY_MISMATCH:{entry}"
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

        # B3: Verify LoadState, NeedDaemonReload, and FragmentPath on ALL 5 systemd units
        for unit_name, exp_frag in SYSTEMD_UNITS.items():
            ur = run_cmd_bounded(["systemctl", "show", "-p", "LoadState", "-p", "NeedDaemonReload", "-p", "FragmentPath", unit_name], min(2.0, rem_total()))
            if ur is None or ur.returncode != 0:
                print(f"ERR_UNIT_QUERY_FAILED:{unit_name}", file=sys.stderr)
                return 65
            uprops = dict(ln.split("=", 1) for ln in ur.stdout.strip().splitlines() if "=" in ln)
            if uprops.get("LoadState") != "loaded" or uprops.get("NeedDaemonReload") != "no" or uprops.get("FragmentPath") != exp_frag:
                print(f"ERR_UNIT_LOAD_MISMATCH:{unit_name}", file=sys.stderr)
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

        ok_ledger, ledger_err, batch_states = check_prior_ledger_complete()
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

        slice_cg = resolve_cg_path(TARGET_SLICE, min(2.0, rem_total()))
        if not slice_cg or not os.path.exists(os.path.join(slice_cg, "cgroup.events")):
            print("ERR_SLICE_UNOBSERVABLE", file=sys.stderr)
            return 75
        pre_pop, pre_desc = read_slice_cg(slice_cg)
        if pre_pop != 0 or len(pre_desc) != 0:
            print("ERR_NONZERO_BASELINE", file=sys.stderr)
            return 75

        target_gid = os.stat(TARGET_DIR).st_gid
        md_st = os.stat(META_DIR)
        if md_st.st_uid != 0 or md_st.st_gid != target_gid or stat.S_IMODE(md_st.st_mode) != 0o750:
            print("ERR_META_DIR_OWNERSHIP", file=sys.stderr)
            return 75
        ok_ready, ready_err = check_ready_root_clean(batch_id, batch_states)
        if not ok_ready:
            print(ready_err, file=sys.stderr)
            return 75

        run_nonce = secrets.token_hex(16)
        atomic_replace_meta(META_FILE, (json.dumps({"batch_id": batch_id, "run_nonce": run_nonce}) + "\n").encode("utf-8"), target_gid)

        claim_bytes = (json.dumps({"batch_id": batch_id, "commit": commit, "run_nonce": run_nonce, "t_accept_ns": t_accept_ns}) + "\n").encode("utf-8")
        write_all_and_fsync(claimed_p, claim_bytes, 0o600, excl=True)

        batch_dir = os.path.join(LOG_ROOT, batch_id)
        os.makedirs(batch_dir, mode=0o700, exist_ok=True)
        timeline = [f"t_accept_ns={t_accept_ns} slice_cg={slice_cg} pre_pop={pre_pop}"]
        cg_samples = [f"pre pop={pre_pop} desc_pids={len(pre_desc)}"]
        coherent_ready = None

        def outer_emergency_freeze(reason: str) -> int:
            print(json.dumps({"critical": "DOUBLE_WRITE_FAIL_FREEZE", "batch_id": batch_id, "reason": reason}), file=sys.stderr)
            try:
                write_all_and_fsync(HARD_FREEZE_FLAG, (json.dumps({"batch_id": batch_id, "reason": reason}) + "\n").encode("utf-8"), 0o400, excl=False)
            except OSError:
                pass
            return 79

        def bounded_fail_close(first_fail: str) -> int:
            try:
                stop_budget = min(10.0, max(0.0, rem_total() - 25.0))
                stop_r = run_cmd_bounded(["systemctl", "stop", TARGET_UNIT], stop_budget)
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
            except Exception as exc:
                return outer_emergency_freeze(f"{first_fail}->{type(exc).__name__}")

        def on_sig(signum, _frame):
            sys.exit(bounded_fail_close(f"CTRL_SIGNAL_{signum}"))

        signal.signal(signal.SIGTERM, on_sig)
        signal.signal(signal.SIGINT, on_sig)

        try:
            ready_rem = 15.0 - (time.monotonic_ns() - t_accept_ns) / 1e9
            s_res = run_cmd_bounded(["systemctl", "start", TARGET_UNIT], min(ready_rem, rem_total() - 35.0))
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
                            m_comm = re.search(r"^Name:\t(.+)$", st_txt, re.MULTILINE)
                            if m_ns and m_comm and inner_pid_str:
                                cols = m_ns.group(1).split()
                                if len(cols) == 2 and cols[0] == pid and cols[1] == inner_pid_str and m_comm.group(1) == "sleep" and re.search(r"^NoNewPrivs:\t1$", st_txt, re.MULTILINE):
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
            biz_status = "FAIL"
            reap_status = "UNCLEARED"
            first_fail = "NONE"
            props = {}
            st_stdout = ""

            # D3: Reserve 35s (10s stop + 10s reap + 15s persist) inside 120s outer cap
            while True:
                if rem_total() <= 35.0:
                    return bounded_fail_close("ERR_RUN_BUDGET_RESERVED_35S")
                st_r = run_cmd_bounded(
                    ["systemctl", "show", "-p", "ActiveState", "-p", "Result", "-p", "ExecMainCode", "-p", "ExecMainStatus", "-p", "KillMode", "-p", "ActiveEnterTimestampMonotonic", "-p", "ActiveExitTimestampMonotonic", "-p", "InactiveEnterTimestampMonotonic", TARGET_UNIT],
                    min(2.0, rem_total() - 35.0),
                )
                if st_r is None or st_r.returncode != 0:
                    return bounded_fail_close("ERR_SYSTEMCTL_QUERY_FAILED")
                st_stdout = st_r.stdout
                props = dict(ln.split("=", 1) for ln in st_stdout.strip().splitlines() if "=" in ln)
                st = props.get("ActiveState", "")
                res_str = props.get("Result", "")

                if st == "deactivating" and t_stop_req is None:
                    t_stop_req = time.monotonic_ns()
                if st in ("inactive", "failed"):
                    # D1: Query terminal timestamp FIRST, then sample empty slice_cg & anchor t_empty_us
                    pop, desc = read_slice_cg(slice_cg)
                    t_empty_us = time.monotonic_ns() // 1000
                    cg_samples.append(f"term_poll dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} state={st} pop={pop} desc={len(desc)}")
                    ae = int(props.get("ActiveEnterTimestampMonotonic", "0") or "0")
                    ax = int(props.get("ActiveExitTimestampMonotonic", "0") or "0")
                    ie = int(props.get("InactiveEnterTimestampMonotonic", "0") or "0")
                    ts_valid = ae > 0 and ax >= ae and ie >= ax and t_empty_us >= ie
                    run_s = (ax - ae) / 1e6 if ts_valid else 999.0
                    stop_s = (ie - ax) / 1e6 if ts_valid else 999.0
                    reap_s = (t_empty_us - ie) / 1e6 if ts_valid else 999.0
                    if pop == 0 and len(desc) == 0:
                        if ts_valid and reap_s <= 10.0:
                            reap_status = "CLEARED"
                        else:
                            first_fail = "ERR_REAP_10S_OR_TS_INVALID"
                        if reap_status == "CLEARED" and run_s <= 30.0 and stop_s <= 10.0 and st == "inactive" and res_str == "success":
                            biz_status = "PASS"
                        elif first_fail == "NONE":
                            first_fail = f"TS_{ts_valid}_RUN_{run_s:.3f}_STOP_{stop_s:.3f}_UNIT_{st}_{res_str}"
                        break
                    if not ts_valid or reap_s > 10.0:
                        first_fail = "ERR_REAP_10S_OR_TS_INVALID"
                        break
                elif t_stop_req is not None and (time.monotonic_ns() - t_stop_req) / 1e9 > 10.0:
                    return bounded_fail_close("ERR_STOP_10S_TIMEOUT")
                else:
                    pop, desc = read_slice_cg(slice_cg)
                    cg_samples.append(f"run dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} state={st} pop={pop} desc={len(desc)}")
                time.sleep(0.2)

            t_persist = time.monotonic_ns()
            shutil.copyfile(ready_file, os.path.join(batch_dir, "ready-marker.archived.json"))
            parent_reap_p = os.path.join(READY_ROOT, batch_id, "parent-reap.json")
            parent_reap_ev = "MISSING_OR_KILLED"
            if os.path.isfile(parent_reap_p):
                pr = json.load(open(parent_reap_p, "r", encoding="utf-8"))
                if pr.get("batch_id") == batch_id and pr.get("run_nonce") == run_nonce:
                    parent_reap_ev = pr
            reap_ev = {
                "parent_reap": parent_reap_ev,
                "pid1_reap": "NOT_PROVEN_BY_NATURAL_EXIT",
                "systemd_manager_reap": {
                    "KillMode": props.get("KillMode", ""),
                    "ActiveState": props.get("ActiveState", ""),
                    "Result": props.get("Result", ""),
                    "ExecMainCode": props.get("ExecMainCode", ""),
                    "ExecMainStatus": props.get("ExecMainStatus", ""),
                    "slice_populated": pop,
                    "slice_desc_pids": len(desc),
                },
            }
            write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), ("\n".join(timeline) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "cgroup-samples.log"), ("\n".join(cg_samples) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "unit-status.txt"), st_stdout.encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "reap-evidence.json"), (json.dumps(reap_ev) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "ready-verify.json"), (json.dumps(coherent_ready) + "\n").encode("utf-8"), 0o600, excl=False)
            write_all_and_fsync(os.path.join(batch_dir, "verdict-pre.json"), (json.dumps({"biz": biz_status, "reap": reap_status, "first_fail": first_fail}) + "\n").encode("utf-8"), 0o600, excl=False)

            man_lines = []
            for fn in REQUIRED_FILES:
                fp = os.path.join(batch_dir, fn)
                if not os.path.isfile(fp) or os.path.getsize(fp) == 0:
                    raise OSError(f"missing_or_empty:{fn}")
                man_lines.append(f"{hashlib.sha256(open(fp, 'rb').read()).hexdigest()}  {fn}")
            man_path = os.path.join(batch_dir, "manifest.sha256")
            write_all_and_fsync(man_path, ("\n".join(man_lines) + "\n").encode("utf-8"), 0o600, excl=False)
            ok_m, man_sha = verify_manifest_on_disk(batch_dir)

            if reap_status == "CLEARED":
                write_all_and_fsync(reaped_p, (json.dumps({"batch_id": batch_id, "reap": "CLEARED"}) + "\n").encode("utf-8"), 0o600, excl=True)
            pre_verdict = "PASS" if (ok_m and biz_status == "PASS" and reap_status == "CLEARED") else "FAIL"
            write_all_and_fsync(
                result_p,
                (json.dumps({"batch_id": batch_id, "verdict": pre_verdict, "biz": biz_status, "reap": reap_status, "evidence": "COMPLETE" if ok_m else "INCOMPLETE", "manifest_sha256": man_sha, "first_fail": first_fail}) + "\n").encode("utf-8"),
                0o600,
                excl=True,
            )
            write_all_and_fsync(closed_p, (json.dumps({"batch_id": batch_id, "closed": pre_verdict}) + "\n").encode("utf-8"), 0o600, excl=True)

            # D2: Verify final disk persistence timestamps AFTER .result and .closed fsync
            t_final_disk_ns = time.monotonic_ns()
            if (t_final_disk_ns - t_persist) / 1e9 > 15.0 or (t_final_disk_ns - t_accept_ns) / 1e9 > 120.0:
                write_all_and_fsync(os.path.join(LEDGER_DIR, f"{batch_id}.overrun"), (json.dumps({"batch_id": batch_id, "overrun": True}) + "\n").encode("utf-8"), 0o600, excl=True)
                return 78
            return 0 if pre_verdict == "PASS" else 78
        except Exception as exc:
            try:
                q_p = os.path.join(LEDGER_DIR, f"{batch_id}.quarantine")
                if not os.path.exists(q_p):
                    write_all_and_fsync(q_p, (json.dumps({"batch_id": batch_id, "error": type(exc).__name__}) + "\n").encode("utf-8"), 0o600, excl=True)
                return 79
            except Exception as exc2:
                return outer_emergency_freeze(f"{type(exc).__name__}->{type(exc2).__name__}")
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


if __name__ == "__main__":
    sys.exit(main())
```
2. **`/opt/pc08-ops/bin/pc08-target-exec`**（`0750`，SHA-256：`243e52f9e8c1e38194b9c792d14cf79e1b694ff4d4bc9940344c071fadc030ee`）：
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
    parent_reap_file = os.path.join(ready_dir, "parent-reap.json")

    inner = (
        "import json, os, signal, subprocess, sys\n"
        "def w_atom(p, obj):\n"
        "    t = p + '.tmp'\n"
        "    fd = os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o640)\n"
        "    os.write(fd, (json.dumps(obj) + '\\n').encode())\n"
        "    os.fsync(fd); os.close(fd); os.replace(t, p)\n"
        "p = subprocess.Popen(['/bin/sleep', '5'])\n"
        "nnp = [ln.split()[1] for ln in open('/proc/self/status').read().splitlines() if ln.startswith('NoNewPrivs:')][0]\n"
        "w_atom(sys.argv[3], {'batch_id': sys.argv[1], 'run_nonce': sys.argv[2], 'inner_pid': p.pid, 'no_new_privs': nnp})\n"
        "signal.signal(signal.SIGTERM, lambda *_: (p.terminate(), rc := p.wait(), w_atom(sys.argv[4], {'batch_id': sys.argv[1], 'run_nonce': sys.argv[2], 'child_pid': p.pid, 'wait_rc': rc}), sys.exit(0)))\n"
        "rc = p.wait()\n"
        "w_atom(sys.argv[4], {'batch_id': sys.argv[1], 'run_nonce': sys.argv[2], 'child_pid': p.pid, 'wait_rc': rc})\n"
        "sys.exit(rc)\n"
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
            "/usr/bin/python3", "-c", inner, batch_id, run_nonce, ready_file, parent_reap_file,
        ],
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
```

---

## 6. 历史保留边界

- 沿用全部历史保留项：`2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结、`PC08-VM01` 候选与两检查点/`SNAP-00` 未验证/`09:13` IPv6 缺口；原实施停写、独验停验、不开 `#pc08a-vm-ops`。
