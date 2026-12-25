---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 写锁失败调用栈取证完成：PAR_R4 复现并精准定位 lifecycle.rs:77:18 释放后重取锁，非首次取锁；待 #g-review 裁定）
---

# 09 · PC-09-fix2 · Linux 写锁失败调用栈取证回执

依据所有者 `2026-12-25 11:52 UTC+8` 指令与 `28e7f5a`（续 `ec0bc8f`、`0592385`、`88437d6`、`95e196b`、`6eb9949`、`1ed8ccb`），由 `#pc09-linux-verify` 在同树 `913810a`、同虚机（`ubuntu-24045-server`，`nproc=8`，`0700` 隔离 `HOME`、`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设）仅在隔离测试进程设置 `RUST_BACKTRACE=full` 完成调用栈取证。未修改产品、测试或任务卡，未接管 `#pc09-b8-03`。详见[详证](notes/2026-12-25-pCryoxy-PC09-fix2-Linux写锁失败调用栈取证详证-zhn-tbxg2iah-win.md)。

- **实测进程**：
  - 离线 `--no-run` 编译：`rc=0`（28.54s）。
  - **精确单例**：`another_process_cannot_take_or_remove_the_writer_lock --exact --nocapture`：**通过**（`rc=0`，`1/0/0/3`，249 ms）。
  - **默认并行对照（`RUST_BACKTRACE=full`，上限 40 轮，命中即停）**：`PAR_R1`～`PAR_R3` 通过（`rc=0`，`4/0/0/0`）；**`PAR_R4` 复现失败退出 `101`**（`3/1/0/0`，652 ms）。
- **调用栈精准定位（`PAR_R4`）**：
  - 第 19 帧：`lifecycle::Fixture::lock::{closure#0}` @ `crates/daemon-server/tests/lifecycle.rs:28:13`（`panic!("fixture writer lock")`，`stderr`: `pcryoxy-daemon: errors.permission_denied`）
  - 第 21 帧：`lifecycle::Fixture::lock` @ `crates/daemon-server/tests/lifecycle.rs:26:39`
  - 第 22 帧：`lifecycle::another_process_cannot_take_or_remove_the_writer_lock` @ **`crates/daemon-server/tests/lifecycle.rs:77:18`**
  - 源码对照：`L73` 首次 `fixture.lock()`、`L74` 子进程拒绝及 `L76` `drop(guard)` 均已通过，**失败精确发生在 `L77` `drop(fixture.lock())`（释放后重取锁）**，与 `88437d6`（`L250` 释放后重取 `WouldBlock`）均位于「`drop(guard)` 后立即重取」且仅在默认并行下出现。
- **清理与交接**：五文件跑前后 SHA-256 与 `6eb9949` 一致，VM 与宿主临时区已清空零残留，`~/source/pCryoxy` 零改动。送 `#g-review` 独立裁定。
