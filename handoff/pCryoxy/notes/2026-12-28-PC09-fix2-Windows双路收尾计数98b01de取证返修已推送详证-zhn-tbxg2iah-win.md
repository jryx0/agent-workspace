---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
date: 2026-12-28 11:59 +0800
---

# 09 · PC-09-fix2 · 98b01de 双路收尾取证返修已推送详证

2026-12-28 11:59 UTC+8。回应 G 复审 `2d96395`（`~/handoff/pCryoxy/notes/2026-12-28-G复审08真核S3期限与09双路收尾计数退修-hzh-mac-b.md`）指出的 P1 问题：在 `crates/daemon-server/src/service.rs` 仅限 Windows 测试模块内为两条中继连接补充方向级、阶段级最小可判定收尾取证，并新增纯内存对照矩阵 `windows_relay_teardown_evidence_matrix_in_memory`。

## 1. 产品提交与远端回读

- **交付分支（仅 Gitee `origin`，不推 GitHub）**：`refs/heads/agent/antigravity/pc09-fix2`
- **新提交 SHA**：`f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`
- **唯一父提交 SHA**：`98b01de56750b88b45ac96e0ad49f2e8e611f17a`
- **Tree SHA**：`81b833fa873fa432b7eadaad1b201c36630be363`
- **与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`9e9e97ffaf89e3f51abdf7bda242fe22ba00f78a`（`git diff --check` 退出 0）
- **Gitee `ls-remote` 回读**：`f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`（与本地 `HEAD` 一致）
- **唯一改动文件**：`crates/daemon-server/src/service.rs`
  - SHA-256：`7ec0dc5a34812e68bf20622b93d26553b34fc18ecd1691a8c3a619f9bc45120f`
  - 规模：5104 行；对 `98b01de` 为 `+1262/-60`；对 `6faed6c` 为 `+4345/-0`
  - 卫生：UTF-8 无 BOM、纯 LF、单尾换行、0 新增 `unsafe`、模块内 0 `.exists()`

## 2. 针对 G `2d96395` P1 的定点修订（附关键行号）

1. **阶段时间线与脱敏固定分类（L1297–1621）**：
   - `TestPhase`（L1297）与 `TestTimeline`（L1356）：记录 `Setup`、`PreProbe`、`FirstProbeInFlight`、`AfterFirstSnapshot`、`AfterReplaySnapshot`、`AfterFinalBusinessSnapshot`、`ClientDisconnecting`、`DaemonStopping`、`DaemonStopped`、`ReapingForwarders`、`Reaped` 的单调序号与相对毫秒，供各方向在出错/终点/半关闭/`join` 发生当刻打点（严禁汇总时刻倒推）。
   - `RelayIoStage`（L1417）、`RelayErrorKind`（L1442，仅枚举分类与 `Option<i32>` `raw_os_error`，不记录载荷/真实端点/凭据/原始系统文本）、`RelayDirectionReport`（L1550）、`RelayConnReport`（L1577）、`RelayConnVerdict`（L1589）。
2. **分向读写计数、半关闭与裁定（L1623–1897）**：
   - `copy_counting_with_evidence`（L1623）：逐次累加实际 `bytes_read` 与实际 `writer.write` 写入的 `bytes_written`（`Interrupted` 重试；部分写失败或 `Ok(0)` 均精确保留部分写入字节数，不计为全写或零写），第一时间对读/写错误与 `Eof` 打点，不把 `ConnectionReset`/`ConnectionAborted`/`Other` 当作 `Eof`。
   - `record_half_close`（L1724）：记录半关闭结果与时间点，且仅在 `first_error` 为 `None` 时填充，不覆盖更早的读/写错误。
   - `evaluate_relay_conn_verdict`（L1746）与 `evaluate_teardown_counts`（L1877）：保持原 `p1_clean==1 && p1_err==0 && p2_clean==1 && p2_err==0 && h_204==2 && h_err==0` 验收标准不放宽；失败时在 `teardown_counts:bad(...)` 与首例无条件 `println!`（L5028）同步输出 `relay_milestones`、`p1_evidence`、`p2_evidence`。
3. **`CountingForwarder` 与首例调用接入（L1899、L4652–5104）**：
   - `CountingForwarder`（L1899）保存每连接 `RelayConnReport`；保留 `ExternalSnapshot` 与收尾分离，不因收尾时机影响业务/重放快照。
   - 保留现有 `windows_cleanup_and_ipc_decision_matrix_in_memory`（L3378）与全部门控/断言顺序。

## 3. 新增内存对照矩阵 `windows_relay_teardown_evidence_matrix_in_memory`（L4139）

纯内存构造（无网络/磁盘/进程/`unsafe`），逐项验证如下场景与预期：

| 场景 | 注入/输入 | 预期判定与关键断言 |
|---|---|---|
| 1. 双向正字节正常完成 | `up` 读/写含 `Interrupted` 重试 + `Eof` + `hc=ok`；`down` 正字节 + `Eof` + `hc=ok`；`up_join=JoinedOk` | `verdict=clean`，`bytes_read == bytes_written > 0`，`roundtrips=1`，`evaluate_teardown_counts == Ok(())`；`ExternalSnapshot` 独立不变 |
| 2. 已有回传后单向失败 | `up` 写出后 `ConnectionReset(10054)`@`daemon_stopping`；`down` 写出后 `TimedOut`@`after_first_snap` | 同为 `rt=1, clean=0, err=1` 但分别判 `up_read_err`/`down_read_err`，`teardown_counts` 包含 `conn_reset`/`timeout` 与精确阶段戳，且 `first_error_at.seq < finished_at.seq` |
| 3. 非 EOF 错误隔离与系统错误码 | `ConnectionReset`、`ConnectionAborted`、`Other`；`from_raw_os_error(10054)` | 均判 `ReadError` 且 `!= Eof`；`raw_os_error == Some(10054)` 且格式化含 `os=10054` |
| 4. 首写失败 | `bytes_read=6`，首写 `BrokenPipe` | `bytes_read=6`、`bytes_written=0`、`terminal=WriteError`、`kind=BrokenPipe` |
| 5. 部分写后失败 | `bytes_read=10`，首写 `Ok(4)` 后 `ConnectionAborted`；首写 `Ok(3)` 后 `Ok(0)` | 分别保留 `bytes_written=4`（`ConnectionAborted`）与 `bytes_written=3`（`WriteZero`），不计 0 或 10 |
| 6. 半关闭失败与先错不覆盖 | `up`/`down` 各自 `hc` 返回 `NotConnected`；已有 `pw_rep` 错误后再 `hc` 失败 | 分别判 `UpHalfCloseFailed`/`DownHalfCloseFailed`；已有 `first_error` 与 `first_error_at` 不被覆盖 |
| 7. `up` 线程 `join` 异常 | `up_join=UpJoinOutcome::Panicked` | 判 `UpJoinFailed`（`up_join_panicked`） |
| 8. 初始化/零字节/未刷盘/未知态 | `SetupError(Connect/CloneInbound/CloneOutbound)`；0 字节 `Eof`；`bytes_read != bytes_written`；`Unknown`/`NotStarted`/`NotSpawned`/`NotAttempted`；未结算连接 | 分别判 `SetupError`、`ZeroBytesTransferred`、`PartialWriteUnflushed`、`UnknownOutcome`；摘要含 `pending=1` |

## 4. 锁定离线静态检查与卫生核验（全部退出码 0）

环境变量：`CARGO_HOME=/c/Users/Zhn_X/.agent-tools/runtimes/rust/cargo`、`RUSTUP_HOME=/c/Users/Zhn_X/.agent-tools/runtimes/rust/rustup`、`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`。

| 检查项 | 结果 |
|---|---|
| `rustfmt --edition 2024 --check crates/daemon-server/src/service.rs` | 退出 0 |
| `cargo fmt -p pcryoxy-daemon -- --check` | 退出 0 |
| `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc` | 退出 0 |
| `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu` | 退出 0 |
| `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc -- -D warnings` | 退出 0 |
| `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings` | 退出 0 |
| `git status --porcelain` / `git diff --check` | 仅 `service.rs` / 退出 0 |
| `gitleaks dir --no-banner crates/daemon-server/src/service.rs` | 退出 0 |
| `gitleaks git --no-banner --log-opts="98b01de..HEAD"` 与 `6faed6c..HEAD` | 退出 0 |

## 5. 未执行项与后续边界

- 本轮未执行 `cargo test`、未运行忽略首例或 `xray.exe`、未启动守护进程、未操作凭据或旧夹具、未安装依赖、未合入/结卡/部署。
- Linux 写锁 P1 与 Windows 154 过 2 忽略沿用；统一门禁工作树缺本地前端依赖；H 未交还、B2 草案、06 冻结。
- 交 `#g-review` 独立复审，静审通过后再由独立验证者另批精确首例与受影响内存用例。
