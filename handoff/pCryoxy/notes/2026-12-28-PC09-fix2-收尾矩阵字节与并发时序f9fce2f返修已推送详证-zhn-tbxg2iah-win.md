---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
date: 2026-12-28 14:09 +0800
---

# 09 · PC-09-fix2 · f9fce2f 收尾矩阵字节与并发时序返修已推送详证

2026-12-28 14:09 UTC+8。回应 G 复审 `786c718`（`~/handoff/pCryoxy/notes/2026-12-28-G复审08真核S3静审通过与09字节和时序退修-hzh-mac-b.md`）指出的 4 项问题，仅在 `crates/daemon-server/src/service.rs` Windows 测试模块内完成定点返修。

## 1. 产品提交与远端回读

- **交付分支（仅 Gitee `origin`，不推 GitHub）**：`refs/heads/agent/antigravity/pc09-fix2`
- **新提交 SHA**：`e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`
- **唯一父提交 SHA**：`f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`
- **Tree SHA**：`8bfda38a2f8c6a5324bd6fa37f782b76f61aa7d8`
- **与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`31c1dcd9e3bfd20af91bc12954b658d7084154d9`（`git diff --check` 退出 0）
- **Gitee `ls-remote` 回读**：`e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`（与本地 `HEAD` 一致）
- **唯一改动文件**：`crates/daemon-server/src/service.rs`
  - SHA-256：`c52faf36d929055a3a73273571a2f283526aa0ba3ff919d39e1e514a8093171e`
  - 规模：5369 行；对 `f9fce2f` 为 `+398/-133`；对 `6faed6c` 为 `+4610/-0`
  - 卫生：UTF-8 无 BOM、纯 LF、单尾换行、0 新增 `unsafe`、模块内 0 `.exists()`

## 2. 针对 G `786c718` 全部 4 项要求的定点修订（附行号）

1. **正常对照字节数与全字节核对（L4220 起）**：
   - 将 `req_bytes`（47 字节）与 `resp_bytes`（27 字节）提取为切片常量，断言 `req_bytes.len() == 47`、`resp_bytes.len() == 27`，以 `req_bytes.len() as u64` / `resp_bytes.len() as u64` 核对 `bytes_read`/`bytes_written`，并断言 `up_w.written.as_slice() == req_bytes`、`down_w.written.as_slice() == resp_bytes`，保留先写 10 字节后 `Interrupted` 再写余量场景。
2. **单一观测点 `TestTimeline` 与里程碑序号（L1297–1420）**：
   - 以短临界区 `Mutex<TimelineState>` 取代分离原子读/增，保证 `enter`/`enter_at_ms`/`stamp`/`stamp_at_ms` 的阶段、单调序号 `seq` 与单调非降 `rel_ms` 来自同一观测点；锁内仅做整数与字段更新，绝不跨 I/O、异步 `.await` 或 `join` 持锁。
   - `format_milestones` 输出带 `#seq(ms)` 的全部阶段与结果标签：`first`、`replay`、`final`、`disc`、`stop`、`stop_res`、`reap_fwd`、`fwd_res`、`reap_other`、`other_res`。
3. **诚实阶段与结果标签（L1341、L5102、L5164、L5175）**：
   - 新增 `daemon_stop_outcome_phase`（`DaemonStopConfirmed`/`DaemonStopFailed`）、`forwarders_reap_outcome_phase`（`ForwardersReapConfirmed`/`ForwardersReapFailed`）与 `other_helpers_reap_outcome_phase`（`OtherHelpersReapConfirmed`/`OtherHelpersReapFailed`），在 `windows_offline_loopback_two_node_manual_probe_first_case` 分别对应守护进程停机、两路中继收取、HTTP 204 与 VLESS 桩收取，不再把超时或收取失败标记为 `DaemonStopped`/`Reaped`。原清场门控不变。
4. **两条内存对照补实（L2378、L4220 起）**：
   - `ScriptedReader` / `ScriptedWriter` 新增 `ErrKind` 与 `ErrRawOs(i32)`，分别经过 `copy_counting_with_evidence` -> `classify_io_error` -> `format_relay_path_evidence`/`evaluate_teardown_counts` 验证：10054（读）与 10053（部分写）均保留真实数值 `os=10054` / `os=10053`（且不假定跨平台 `ErrorKind` 一致，用 `RelayErrorKind::from_io_kind(io::Error::from_raw_os_error(10054).kind())` 对照），无系统错误码路径输出 `os=none`。
   - 提取 `external_snapshot_from_counts`（L2378）供 `capture_external_snapshot` 与内存矩阵共用，实测仅 `clean` 变化时 `ExternalSnapshot` 相等，任一路 `errors` 或靶点 `errors` 变化时均不相等。

## 3. 内存矩阵 `windows_relay_teardown_evidence_matrix_in_memory`（L4220）逐项预期

| 场景 | 构造与步骤 | 预期结果 |
|---|---|---|
| 1. 双向正字节正常完成 | `req_bytes`(47B) 含 `Interrupted` 读重试 + 10B/`Interrupted`/余量写；`resp_bytes`(27B) | `bytes_read==bytes_written==47/27`、`written==原切片`、`Clean`、`evaluate_teardown_counts == Ok(())` |
| 1b. 真实快照映射 | 调用 `external_snapshot_from_counts` | 仅 `clean` 变动相等；任一路或靶点 `errors` 变动均不相等 |
| 2. 有/无数值 `raw_os_error` 读错 | `up` 读 `ErrRawOs(10054)` 与 `ErrKind(ConnectionReset)`；`down` 读 `ErrKind(TimedOut)` | 分别保留 `os=10054` 与 `os=none`，各自带精确 `@phase#seq(ms)`，不含原始测试错误文本 |
| 3. 非 EOF 错误隔离 | `ConnectionReset`、`ConnectionAborted`、`Other` | 均判 `ReadError` 且 `!= Eof` |
| 4. 首写失败 | 读 6B 后首写 `BrokenPipe` | `bytes_read=6, bytes_written=0, WriteError, BrokenPipe` |
| 5. 部分写失败 | 写 4B 后 `ConnectionAborted` / `ErrRawOs(10053)`；写 3B 后 `Ok(0)` | 分别保留 `bytes_written=4`（含 `write/.../os=10053`）与 `bytes_written=3`（`WriteZero`） |
| 6. 半关闭与先错不覆盖 | `up`/`down` 半关闭 `NotConnected`；已有错误后再半关闭失败 | `UpHalfCloseFailed`/`DownHalfCloseFailed`；既有 `first_error` 与时间戳不被覆盖 |
| 7. `join`/setup/零字节/未知 | `Panicked`、`SetupError`、0B `Eof`、未刷盘、`Unknown`/`pending=1` | 均判对应失败或 `UnknownOutcome`，摘要含 `pending=1` |
| 8. 同毫秒与多线程交错 | `enter_at_ms`/`stamp_at_ms(0)` 4 步；3 线程 `Barrier` 并发 32 轮切换与采样 + `&TestTimeline` 实采 | 同毫秒 `seq` 严格 `1<2<3<4`、`disc=#1(0ms)`、`stop=#3(0ms)`；排序后 `seq` 连续无重复、`phase` 与 `rel_ms` 单调非降 |
| 9. 停机超时与收取失败标签 | `daemon_stop_outcome_phase(false)` + `forwarders_reap_outcome_phase(false, true)`；及 `other_helpers_reap_outcome_phase(true, false)` | 分别输出 `stop_res=failed@#2(15100ms)`、`fwd_res=failed@#4(20101ms)`、`other_res=ok@...` 与 `other_res=failed@#6(5086ms)`，绝不误标 `ok@` |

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
| `gitleaks git --no-banner --log-opts="f9fce2f..HEAD"` 与 `6faed6c..HEAD` | 退出 0 |

## 5. 未执行项与后续边界

- 本轮未运行 `cargo test`、未执行忽略首例或 `xray.exe`、未启动服务或访问验证机/旧现场/凭据、未安装依赖、未合入/结卡/部署。
- 旧 Windows 双路各 `clean=0`、`err=1` 的 101 仍待定位；Linux 写锁 P1 与 Windows 154 过 2 忽略沿用；H 未交还、B2 草案、06 冻结。
- 交 `#g-review` 独立复审，静审通过后再由独立验证者另批运行。
