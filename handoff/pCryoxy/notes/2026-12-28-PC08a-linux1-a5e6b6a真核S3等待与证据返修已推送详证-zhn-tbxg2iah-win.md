---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · a5e6b6a 真核 S3 等待与证据返修已推送详证

2026-12-28 UTC+8。回应 G [2d96395](2026-12-28-G复审08真核S3期限与09双路收尾计数退修-hzh-mac-b.md) 的 08 段 P1，接续 `d4a7c79` 独立验证回执。T2 v4.0.2，`startup-check.sh --project pCryoxy` 通过，持锁同步共享仓，挂起表无 `pCryoxy` 项，本人认领 `doing`。依所有者常设授权提交并快进双推产品分支。不重交同版设计，不接管 `#pc08a-linux1-verify`。

## 产品对象与远端回读

- **唯一父**：`a5e6b6a093097eac4d48793c1c198f09d3d7a663`
- **新提交**：`916cd173d6682da191d0b693c103a3321e4f8836`
- **提交树**：`2057da7e45469035e003e64df83fb155a38671b8`
- **与最新 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`122b22dcb121142958ca230be7fd2afe24630b85`
- **改动文件**：仅 `crates/plugin-xray/src/supervisor.rs`（`+670/−49`，零新增 `unsafe`）
  - `supervisor.rs` SHA-256：`0b49248ede508f10091925daab3c700a57bbec5854269e7138425dae55b387b6`
  - 根 `Cargo.toml` 未改动，SHA-256 仍为 `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701`
- **产品远端回读**：
  - `origin`（Gitee）：`916cd173d6682da191d0b693c103a3321e4f8836	refs/heads/agent/antigravity/pc08a-linux1`
  - `github`（GitHub）：`916cd173d6682da191d0b693c103a3321e4f8836	refs/heads/agent/antigravity/pc08a-linux1`

## 修订内容与行号（指 `916cd17` 的 `supervisor.rs`）

1. **脱敏阶段记录与刷盘守卫（`L10395–10556`）**：
   - 新增 `StageState`（`NotReached` / `ObservedOk` / `Failed(&'static str)`）、`RealCoreS3StageRecord` 与 `S3StageFlushGuard`（`Drop` 自动刷盘至 `PCRY_REAL_S3_SUMMARY_PATH`，异常退出仍保最后观测阶段）。
   - 记录内容仅含各阶段状态、终态原始值/解码、收养/错误计数与固定失败类，不含原始 `PCRY_MSG`、路径或载荷。
2. **真核 S3（`real_core_s3_parent_death_during_output_write_kills_verified_child`，`L11619–11883`）**：
   - **`P` 角色**：保留首段、`F_GETPIPE_SZ`、4000 节点对照、身份与 `try_wait() == Ok(None)` 核验及私有 `PCRY_MSG:...` 握手；发出后改在独立 `hold_rx.recv()` 阻塞并保持 `(hold_tx, stderr, child, owned)` 存活，不再 `wait` 或触碰 `C`。
   - **`R` 角色**：`env_remove("PCRY_REAL_S3_SUMMARY_PATH")` 隔离 `P`；按 `subreaper -> handshake -> target_identity -> wait_parent_real(5s) -> collect_adopted_real(5s)` 顺序推进并逐段刷盘。`WaitFailed` 时归还 `p_guard.p` 保持清场责任，记 `SkippedParentUnreaped`；`ObserverReapReport`（`target_pid = Some(c_pid)`、`target_proc_gone`）同时核目标信号 9、`ECHILD` 与 `/proc/<pid>` 消失，失败先刷盘再 panic。
   - **外层 `O` 角色**：`S3SummaryDirGuard` 创建即接管临时目录；跑后先只读读取摘要文件（缺失记 `not_observed`，不断言缺失值），打印脱敏 `real_core_s3 summary: observer=[...] outer_group=... post_small_conversion=...` 后再按 `report.passed()`、`observer_verdict=observed_ok` 与后续 `VerifiedCore::verify` + 小转换结果判定。

## 新增内存对照源码摘录与逐项预期（`L10558–10955`，零派生/零发信号）

```rust
struct S3ClockAdoptOps { now_ms: u64, budget_ms: u64, steps: VecDeque<(u64, AdoptPoll)> }
// poll_any_nohang: self.now_ms = self.now_ms.max(settle_ms);
// timed_out:       self.now_ms >= self.budget_ms  (budget_ms = 5000)
// pause:           self.now_ms += 10
```

| 用例与子项（行号） | 注入时序 / 状态 | 预期结果 |
|---|---|---|
| `observer_real_core_s3_deadline_and_error_matrix` #1（`L10608`） | `4998 ms` 目标 `SIGKILL(9)`，`4999 ms` `ECHILD` | **通过**，`loop_end == Echild`，`adopted[0].pid == 7001` |
| 同上 #2（`L10628`） | `4990 ms` `Pending` -> 睡至 `5000 ms` -> 迟到目标 `9` 与 `ECHILD` | **拒绝**，`loop_end == TimedOut`，`adopted` 为空，`adopt_timed_out` |
| 同上 #3（`L10650`） | `4980 ms` 目标 `9`，`4991 ms` `Pending` -> 睡至 `5001 ms` -> 迟到 `ECHILD` | **拒绝且保留实收**，`loop_end == TimedOut`，`adopted.len() == 1`（`raw=9`/`Signaled(9)`） |
| 同上 #4a / #4b（`L10676`、`L10697`） | 单轮跨界：`4995->5010` 收目标 `9`；或 `4999` 收 `9` 后 `5001` `ECHILD` | **均拒绝**，`loop_end == TimedOut`，保留已收 `9` |
| 同上 #5（`L10718`） | `30 ms` `Error(EINVAL)`，后继 `45 ms` 目标 `9` 与 `46 ms` `ECHILD` | **拒绝且保留错误**，`loop_end == WaitError(Some(EINVAL))`，`wait_errors == [Some(EINVAL)]` |
| 同上 #6（`L10742`） | `10 ms` 非目标 `7002` `SIGKILL(9)`，`15 ms` `ECHILD` | **拒绝**，`failure_classes == ["target_not_sigkill"]` |
| 同上 #7a / #7b（`L10762`、`L10787`） | `ParentFinalStatus::WaitFailed("timed_out")`；或 `TimedOutReaped(9)` 配 `4998/4999 ms` 收养 | **均拒绝**，分别含 `parent_timed_out`+`parent_wait_failed`+`adopt_skipped_parent_unreaped` 与 `parent_timed_out` |
| `observer_real_core_s3_stage_summary_and_cleanup_non_override`（`L10826`） | 早败 `RealCoreS3StageRecord`；超时应用 + 外层 `OuterCleanOps(Empty/Exited(0))` 退出 `101` vs 正常退出 `0` | 早败含 `not_reached`/`failed(handshake_incomplete)` 且无 `PCRY_MSG`；外层干净清场下超时仍报 `["child_failed"]`，正常对照内外均 `passed()` |

## 离线静态核验命令与结果（实施方）

环境变量：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，使用本机离线工具链 `rustc 1.100.0`。

| 命令 | 退出码 | 结果 |
|---|---:|---|
| `cargo fmt --check` | 0 | 通过 |
| `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline` | 0 | 通过 |
| `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `git diff --check` | 0 | 通过 |
| `gitleaks git --log-opts="a5e6b6a..HEAD" --no-banner` | 0 | 1 提交，0 泄漏 |
| UTF-8 无 BOM / LF / 末尾 LF / 新增 `unsafe` 审计 | 0 | `CR=0`、`lastLF=True`、`unsafe=0` |

## 未执行项与分列边界

- **未执行项**：未编译或运行任何测试二进制（含上述内存对照、`--lib`、`--test linux_core`）、未启动服务或核心、未访问验证机或旧现场、未操作账户/凭据、未安装依赖、未合入 `main`、未结卡（仍 `doing`）、未部署、未代签。
- **分列保留**：`d4a7c79` 中 T1–T5 各一次通过（T1 预算 `169.387760 ms`、返回 `169.605458 ms`、超额 `217.698 µs` 单列）、T6 SSH 断连 `255` 无终态、T7–T8 未执行；原断管只认父仍在场时自然 `SIGPIPE 13`，保留旧 `101`；`8dec784`、`32bc281`、`f95a99a` 继续分列；`B1-4` P1 未解除，热转换全局关闭；`#pc08a-linux1-verify` 继续独立，待 `#g-review` 对 `916cd17` 静审后再定受影响项及 T6–T8 复验范围。
