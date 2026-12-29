project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 内部观测定点再返修回执详证（回应 G `12f32d69`）

- **时间**：2026-12-29 12:13 +0800
- **实施与署名**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl`
- **依据**：所有者原三文件授权 + G 再审 `12f32d69606b72547d40eff168b28a04e90c6f90`
- **共享仓基线**：`ff3f22548e0709668d55cd72c50e3478f442931e`（G 09 裁定 `12f32d69606b72547d40eff168b28a04e90c6f90` 之后仅两笔 08 文书）

## 1. 产品仓 Git 坐标与改动边界

- **分支**：`agent/antigravity/pc09-fix2`（仅快进推送 Gitee `origin`，未推 GitHub）
- **新 `HEAD`**：`6e8268c5606ee95d5f38c7ce8dcb072b3b497296`
- **直接父**：`bbe52c0d1b25ceb5849655865e6ee48a13c165b6`
- **树**：`d1847179c002673af32ff64dda4d3617a558b762`
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- **只读组合树（`git merge-tree --write-tree origin/main HEAD`）**：`8c91a3576d923c98901df15d61d7f5a76ef37d2d`
- **GitHub `main`**：`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（无同名 `09` 分支）
- **本轮差异（`bbe52c0d..6e8268c5`）**：
  - `crates/daemon-server/src/service.rs`：`+2479 / -1183`（`L1..=7313` 与 `80949b36` 逐字节完全一致，共 `11371` 行、`496141` 字节，SHA-256 `904ba14a8c4289a2e8ae3534ed9f0e83e29507d7337fbb6d4780acfd503aa343`）
  - `crates/runtime-host/src/host.rs`：`+196 / -52`（仅 `#[cfg(test)]` 字段/钩子与单元测试，共 `13555` 行、`528150` 字节，SHA-256 `0e6194866ad5c29d97a93e752ef408f2c76d3f6e978168fd097394c4196853b2`）
  - `crates/engine-scheduler/src/scheduler.rs`：`0` 改动（SHA-256 `e90a153a52de32bec685ae3bd3d5f7ac86134be9d8dbbc3599433986a25358f2`）
- **累计差异（`80949b36..6e8268c5`）**：`D/service.rs` `+4056/-0`、`S/scheduler.rs` `+102/-0`、`H/host.rs` `+503/-7`。
- **排除区**：零触碰 `S/scheduler.rs`、`D/gateway.rs`、`H/recovery.rs`、各 `lib.rs`、`plugin-xray`、SDK/`public_dto.rs`、协议、`Cargo.toml`/`Cargo.lock` 及生成物；0 新增 `unsafe`。

## 2. 普通构建开销与 `H:281-292` 顺序核正

- **普通构建开销**：本轮 `H/host.rs` 新增的 `pre_call_hook`（`H:270`）、`set_pre_call_hook`/`pre_call_hook`（`H:333-346`）与 `run_tracked` 钩子调用（`H:517`）全部标 `#[cfg(test)]`，在普通构建下零大小、零分配、零运行时开销；`D/service.rs` 改动全部位于 `#[cfg(test)]`。既有普通构建开销与 `bbe52c0` 一致（未新增公开接口或依赖）。
- **`H:281-292` 顺序核正**：确认 `BlockingPermit::drop` 在获取 `self.inner.gate.lock()` 临界区后，于 `H:281-283` 当 `active == 1` 时先 `ticket.take()` 释放最后许可，再于 `H:284-292` 递增 `batch` 归还并递减 `batch.active`、`self.inner.released` 与 `self.inner.active`，最后触发 `notify_waiters()`。

## 3. 逐项定点返修与可证区间说明

1. **P1-A（`D/service.rs` `pc09_internal_obs_core` / `pc09_internal_obs_unit_tests`）**：
   - `verify_internal_obs_chain` 与 `ObsSink`/`FinishCommandRecord` 将 `finish_calls`（`1`）与 `finish_probe_command_calls`（`1`）分列，并校验 `fin_cmd.pre_host == fin.post_host`、`fin_cmd.post_host == fin_cmd.pre_host`；`restart_for_probe_calls` 保持 `0`。
   - 无核心正例 `pc09_coreless_manual_probe_gateway_flow_passes_and_transitions_on_stop` 经真实 `Gateway::with_ipc_confirmation` 走手动 `Command::ProbeStart` 完成 `finish_calls == 1 && finish_probe_command_calls == 1`；`pc09_internal_obs_chain_replay_and_stop_matrix` 对两计数器分别注入 `0` 和 `2` 均判败。
2. **P1-B（重放时点、分段不变性与正常 `stop()` 跃迁）**：
   - **明确可证区间与缺口（不扩大修改）**：在 `D/service.rs` 测试区不改动生产 `D/gateway.rs` 的前提下，重放两侧的**即时值**为 `ObsReplayCounterSnapshot`（`live_before_replay` / `live_after_replay`，直接取自 `ProbeStart(replay)` 前后）；而**宿主内部快照**（`HostInternalSnapshot`）仅在 `dispatch` 返回或 `begin/prepare/commit/finish/stop` 回调点刷新，因此 `verify_replay_internal_zero_delta` 显式将其标注为扩展宿主窗口 `[OperationGet return .. RuntimeLogsSnapshot(after) return]`，不伪称重放瞬间宿主快照。
   - **分段核验**：补全 `prepare -> commit` 身份/代次一致性核验（`verify_internal_obs_chain`）；新增 `verify_finish_to_before_replay`、`verify_business_end_to_pre_stop`、`verify_post_stop_host_transition` 与完整 `verify_post_stop_internal`（补齐 `prepare_err_calls`、`restart_for_probe_calls`、`finish_probe_command_calls` 等）。
   - **跨 `stop()` 跃迁**：`ObservingHostAdapter::stop` 在停前同时采 `pre_stop_host` 与 `pre_stop_live`，停后采 `post_stop_host`；用 `InstanceObsState::{Absent, UnboundBeforeReady, MatchesReady, DifferentFromReady}` 脱敏校验正常跃迁（`host_generation + 1`、`round_counters.0 + 1`、`stamp_epoch = None`、`instance_state = Absent`，其余不变）。反例覆盖少变、多变与非法漂移。
3. **P1-C（两套传输峰值独立性）**：
   - `verify_internal_obs_chain` 分别核批内 `batch_telemetry.7..=9` 与宿主 `comm.pre_host.transport` 均为 `(2, 0, 1..=2)`，移除 `ht_peak == t_peak` 强绑定；`pc09_internal_obs_chain_replay_and_stop_matrix` 覆盖 `(batch_t_peak=2, host_t_peak=1)` 与 `(1, 2)` 两种不等正例及 `0`/`3` 越界反例。
4. **P1-D（Linux 条件编译拆分与合规测试目录）**：
   - `pc09_windows_internal_obs`（`D/service.rs:7315`，含 Windows 专属 `run_local_with_options_observed`、`run_observed_business_flow` 与 `#[ignore]` 样本 `L7987`）留于 `#[cfg(windows)]` 内；平台中立类型、纯判据、`ObservingHostAdapter`、`run_observed_assembly_with_opener`、`open_ready_event_stream_bounded` 与 `OwnedTestDir` 迁至同级无条件编译模块 `pc09_internal_obs_core`（`D/service.rs:8581`），单元测试 `pc09_internal_obs_unit_tests`（`D/service.rs:9925`）不再导入 `windows_loopback_first_case`。
   - `OwnedTestDir` 改用 `crate::tests::fixture_base()`（非 `/tmp`），Linux 创建 `0o700` 叶目录并校验 `is_dir`/`!is_symlink`/`(dev, ino)`/`canonicalize` 及 `create_new(true)` 写入的唯一标记内容，新增 `safe_to_cleanup`（`require_confirmed_teardown` / `mark_safe_to_cleanup`）；失败或未确认时保留目录并向 `eprintln!` 报告。`pc09_owned_test_dir_conflict_preserves_preexisting_sentinel` 实际走 `create_at_unique_path` 验证冲突拒绝与哨兵完好。
5. **P2（五项无核心证据补实与清场顺序）**：
   - **P2-1（`H/host.rs:13339`）**：`pc09_run_tracked_cancel_before_and_after_permit_records_exact_batch_telemetry` 使用两个独立 `BlockingTracker`（`!Arc::ptr_eq`），分列（1）取许可前取消（`global` / `local`）、（2）已取许可经 `#[cfg(test)] pre_call_hook`（`H:270, 517`）拦截到达 `arrived_count == 2` 后在进 `transport.probe` 前取消（`t_calls == 0`、`status_flags == (true, true)`）、（3）`meter.active == 2` 已在途后取消；全部先发释放信号再有界会合 `run_handle` 与双 `wait_idle()` 后再断言。
   - **P2-2（`D/service.rs` `pc09_event_readiness_gate_connected_distinguishes_connect_timeout_and_ready`）**：经 `run_observed_assembly_with_opener` 启动真正已连通的无核心 `LocalIpc` 守护进程（先通过 `Command::AppSnapshot` 确认连通），依次验证未启动目录报 `EventsOpen:ipc_err(...)`、已连通无 `Traffic` 事件等待 `>= 200ms` 后报超时、`CorelessManualProbeHost` 注入真实 `EventPayload::Traffic` 后精确放行 `1` 次且 `probe_calls == 0`。
   - **P2-3（`pc09_lifecycle_pre_adapter_failure_reports_zero_construct_zero_drop`）**：直接经过同一测试装配边界 `run_observed_assembly_with_opener` 注入 `CoreUnavailable` 及 `WriterGuard` 锁冲突 `PermissionDenied`，核原错误、`constructed == 0 && dropped == 0`、`gateway_slot` 为空及 `WriterGuard` 立即重取。
   - **P2-4（`pc09_blocking_tracker_*`）**：消除 `Barrier` 与无界忙等，全部采用 `Condvar::wait_timeout_while` 有界工作线程，所有分支先发释放、再有界 `timeout(5s)` 会合 `JoinHandle` 与 `wait_idle()` 后再断言。
   - **P2-5（Windows 2/16 样本 `L7987` 与 `evaluate_internal_obs_cleanup_precondition`）**：先保存并 `println!` 脱敏 `first_err`、各段判据、双许可与两套传输、外部快照与收取门控，将 `adapter_release_confirmed` 纳入清场前提，再条件执行 `cleanup_fixture_root` 并独立核验 `final_empty_res`；无核心单测验证未释放适配器拒绝清场。

## 4. 离线检查命令、平台覆盖与未测项（`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`）

| 命令 | 目标平台 | 退出码 | 结果摘要 |
|---|---|---|---|
| `cargo fmt --check` | 跨平台 | `0` | 格式一致 |
| `cargo check --offline --locked -p engine-scheduler -p runtime-host -p pcryoxy-daemon --all-targets` | `x86_64-pc-windows-msvc` | `0` | 零错误零警告 |
| `cargo check --offline --locked --target x86_64-unknown-linux-gnu -p engine-scheduler -p runtime-host -p pcryoxy-daemon --lib --tests` | `x86_64-unknown-linux-gnu` | `0` | 零错误零警告（仅交叉静态编译） |
| `cargo clippy --offline --locked -p engine-scheduler -p runtime-host -p pcryoxy-daemon --all-targets -- -D warnings` | `x86_64-pc-windows-msvc` | `0` | 严格 Clippy 全过 |
| `cargo clippy --offline --locked --target x86_64-unknown-linux-gnu -p engine-scheduler -p runtime-host -p pcryoxy-daemon --lib --tests -- -D warnings` | `x86_64-unknown-linux-gnu` | `0` | 严格 Clippy 全过（仅交叉静态检查） |
| `cargo test --offline --locked -p engine-scheduler --lib` | `x86_64-pc-windows-msvc` | `0` | `67 passed; 0 failed; 0 ignored` |
| `cargo test --offline --locked -p runtime-host --lib` | `x86_64-pc-windows-msvc` | `0` | `134 passed; 0 failed; 1 ignored` |
| `cargo test --offline --locked -p pcryoxy-daemon --lib pc09_internal_obs_unit_tests` | `x86_64-pc-windows-msvc` | `0` | `10 passed; 0 failed; 0 ignored` (0.35s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib windows_offline_loopback_two_node_manual_probe_internal_obs -- --ignored --list` | `x86_64-pc-windows-msvc` | `0` | 仅列出 1 项，未运行 |
| `git diff --check` / `gitleaks protect --staged` / `gitleaks git --log-opts=HEAD~1..HEAD` | 产品仓 | `0` | 无行尾/空白问题，0 泄漏（127.77 KB） |

- **未测项与保留/冻结口径**：Linux 目标仅完成离线交叉 `cargo check` 与 `clippy`，未在 Linux 主机实跑测试；新 Windows 2/16 样本 `windows_offline_loopback_two_node_manual_probe_internal_obs` 仅列清单未运行，待 G 静审后另批独验。沿用 `80949b3` 外部首例（不重跑）、Linux 写锁 P1 与 Windows `154/0/2`。`17/16`、`33/16`、`17/3`、`2/1`、自动与 Direct、重试、停启、撤权、停机逐段、更新重放及统一门禁 `check-all` 仍待验。`H` 未交还，`B2` 草案，`06` 冻结。未合入、结卡、部署。
