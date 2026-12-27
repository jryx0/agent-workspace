---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 · G 9c93a5b 定点返修送审详证

- **实施会话**：`#pc08a-linux1`（Antigravity `zhn-tbxg2iah-win`，设备策略 `zhn-tbxg2iah-win`）
- **基线与本地提交**：
  - 分支：`agent/antigravity/pc08a-linux1`
  - 基线提交：`c275981c0f7b850ffb09791241dcbb4f3a4c5010`
  - 本地提交：`c39e2290119d790ccd6aeba7f25289821539eacc`（**未推送产品远端**，待所有者授权）
  - 树对象：`84a0080fd43335929bf6b092cc322e21556130cc`
  - `git diff --stat c275981..HEAD`：`crates/plugin-xray/src/supervisor.rs | 928 +++++++++++++++++++++++++++--------`（`+728/-200`）
- **边界声明**：
  - 仅修改白名单单文件 `crates/plugin-xray/src/supervisor.rs`；零新增 `unsafe`；未修改 `Cargo.toml`、`Cargo.lock`、`contracts/core-lock.json`、`crates/plugin-xray/Cargo.toml`、`crates/plugin-xray/tests/linux_core.rs`、`lib.rs`、`rpc.rs`、`capabilities.rs`、`core_version/tests.rs`。
  - 未运行任何测试二进制、Linux VM 或 `PC07_XRAY_BIN` 真核。
  - B1-4 P1 保留；热转换保持关闭；`#pc08a-linux1-verify` 保持独立；卡 `08 · PC-08a-linux1` 保持 `doing`。

## 1. 文件 SHA-256 核验

| 文件 | SHA-256 | 状态 |
| --- | --- | --- |
| `crates/plugin-xray/src/supervisor.rs` | `88590813048D568FD6239AA1451758576A89F3C4009959052BAE90CD79D19F9D` | 唯一返修文件 |
| `Cargo.toml` | `0B69D909F8DC1889ACA1B9511DA5F3BBF22AA8394BD5E7210F0059EF1616D701` | 未改 |
| `Cargo.lock` | `2F0C85DA6795D10E5C309FEF57B96BDF0A81A6D3CA38AA5FC888C8DC687E42CD` | 未改 |
| `contracts/core-lock.json` | `89BD7006F9E122F816D86112E9E09C05D610489ED21D4160543A450AAF6D33F6` | 未改 |
| `crates/plugin-xray/Cargo.toml` | `9D25E80D22469B1D5945867306BC2E14ECDE234A84B4FFC77D4B7F407D04A27D` | 未改 |
| `crates/plugin-xray/tests/linux_core.rs` | `536484851AAA6957D36A935B223920B563C53893C79B3707E0BBD36F3DA0D279` | 未改 |

## 2. 逐项返修明细（对应 G `9c93a5b`）

1. **P1-4（零值下溢阻断修复与事件驱动回收同步）**：
   - 抽取 `consume_reaper_spawn_fail_count(counter: &AtomicUsize)`，内部使用 `try_update(..., |n| n.checked_sub(1))`，彻底消除 `n == 0` 时 `(n > 0).then_some(n - 1)` 实参下溢 panic；在 `spawn_reaper_thread` 每次失败返回 `EAGAIN` 前递增 `REAPER_SPAWN_FAILURE_TOTAL`。
   - 测试专用 `park_worker_join` 与 `reap` 改为 `ensure_recovery_driver_running(...).unwrap_or_else(|_| panic!(...))`，不再静默忽略启动错误。
   - 新增 `wait_for_reaper_recovery_backoff(min_failures, bound)`（基于 `reaper_sync()` 条件变量等待 `RecoveryBackoff`、`REAPER_SPAWN_FAILURE_TOTAL >= min_failures` 与 `recovery_attempts >= 1`）。
   - `abnormal_recovery_state_machine_eight_cases_and_resident_baseline` 新增 `consume_reaper_spawn_fail_count` `0` 与 `2->1->0->false` 溢出检查回归；Case 1 核实 `reaper_gen` 推进、`REAPER_SPAWN_FAIL_COUNT == 0`、`REAPER_SPAWN_FAILURE_TOTAL == fail_before + 2` 与 `Stopped`；Case 2/3、Case 4 及第 5479 行均改用 `wait_for_reaper_recovery_backoff`，Case 3 后先核 `wait_reaper_idle` + `reaper_is_stopped()` 再入 Case 4；Case 7 精确断言 `SPAWNER_ALIVE == 1` 与 `REAPER_RECOVERY_ALIVE == 1`（含再跑一轮后仍为 `1`）。
2. **P1-2（32 真实超时延迟读者 + 写者退出/解析暂停实证）**：
   - `buffer_lifetime_delayed_reader_holds_cap_across_return_and_recovers` 改为 32 个真实超时的 `run_conversion_owned`（每路配 `push_reader_pause_gate` 在 `read_pipe_bounded` 暂停），待全部 32 个返回 `Unavailable` 且 `pending_reaps_len() == 0 && in_flight_reaps_count() == 0` 后，核实 `ACTIVE_PLAINTEXT_BUFFERS == 32`、`CONCURRENT_CONVERSIONS == 0`；第 33 次经真实 `convert_parsed_traced` 拒绝并直接核验 `REHASH_CALL_COUNT == 0`、`SPAWNER_ENQUEUE_COUNT == 0`、`SPAWNER_SPAWN_COUNT == 0`；恰释放 1 个至 `31` 并核 `t_workers_joined.is_some()` 后第 34 次成功，最终全部清零；由 `GateSendersGuard` 保证 panic 释放不悬挂。
   - `buffer_lifetime_queued_cancel_writer_exit_and_worker_spawn_half_fail`：写者早退用例改传 128 KiB 输入确保命中写管道 `BrokenPipe`，并在 `conversion_workers_in_flight() == baseline + 1` 后校验 `RuntimeWriterBrokenPipe`；解析暂停用例构造可执行 `memfd` 脚本并由真实 `convert_parsed_traced` 触发 `PARSE_PAUSE_GATE`，暂停期间同步断言 `CONCURRENT_CONVERSIONS == 1` 与 `ACTIVE_PLAINTEXT_BUFFERS == 1`，释放后归零。`maybe_pause_reader_for_test` 与 `maybe_pause_parse_for_test` 均改 `recv_timeout(10s)`。
3. **P1-3 / P1-5（S1 实写输入、S2b-1 走真实派生线程、有界清场与并发/关读端分列）**：
   - `ConversionStopReason` 新增 `PreWaitDeadlineExpired` 分离进入 `wait_with_deadline` 前的超时，`ChildWaitDeadlineExpired` 仅在 `WaitOutcome::TimedOut`（使用 `exec 2>&-; exec sleep 5`）或 wait 后超时记录。
   - **S1**：脚本改为 `IFS= read -r line; [ "$line" = '{"partial":1' ] || exit 42; printf 'READY_S1\n' >&2; exec sleep 60`，`P` 实写 `"{\"partial\":1\n"` 并保持 stdin 打开直至被杀，且在 `O` 中补零输入负对照（`150 ms` 内不得输出 `READY_S1`）。
   - **S2b-1**：在 `parent` 中经共享辅助 `spawn_via_spawner`（走真实 `pcryoxy-spawner` 线程）创建受控子进程，保留不向 `R` 披露 PID 的同步语义。
   - **有界清场**：新增 `reap_all_adopted_bounded`（循环至 `ECHILD` 或超时）、`read_exact_bounded`、`run_child_bounded` 与 `ObserverChildGuard`（Drop 杀 `P` 并 `reap_all_adopted_bounded`），消除 `read_pcry_msg_bounded`、`s2b_2`、两处 `R` 与外层 `O` 的无界等待或失败残留。
   - **S5 / S6 / 关读端分列**：S5 改用 `S5_READY\n` / `GO\n` 确定性握手；S6 使用 3 个活动期标记文件确保三路子进程真实重叠并核 `t_actual_reap_done.is_some()` 与 `RuntimeOverLimit`；单列 `RuntimeWriterBrokenPipe` 与 `RuntimeIoDeadlineExpired` 活父用例。
4. **P2（取消竞态保护与白盒真核判据）**：
   - `ReapTraceData` 新增 `return_exec_stage: Option<ChildExecStage>`，并新增 `ReapTrace::record_return_indeterminate()`：在 `cancel_spawn_request` 的 `Ok(mc)` 与 `Err(SpawnerFailedIndeterminate)` 两条路径均只写 `return_exec_stage`，且仅当 `exec_stage` 仍为 `NotForked | SpawnedAwaitingTargetEvidence` 时才更新 `exec_stage`，绝不覆写 `FinallyReaped` 或 `ForkedNotExeced`/`SpawnErrorUnknown`；新增回归测试 `cancel_spawn_indeterminate_never_overwrites_terminal_reap_or_error` 覆盖双交错与错误路径。
   - `real_core_phase_trace_matches_deadline_or_beats_zero_tolerance`：`Ok` 分支使用 `HashSet<&str>` 校验全部 4000 个 `pool/t/{i}` 去重标签；`Unavailable` 分支打印 `stop_reason`、`exec_stage`、`return_exec_stage`、`echild` 与时间戳，分列运行/等待/解析超时（须 `child_spawned` 且有实收或 `ECHILD`）与 `TimedOutWhileSpawning`（须达终态），拒绝任何未派生前拒绝对号入座。
5. **S3.1c / S3.4a 记忆署名补记**：
   - `memory/projects/pCryoxy.md` 中 `2026-12-27 09:15`（`c275981` 本地送审）与 `2026-12-27 09:21`（`c275981` 推送回执）两条记录均为本会话 `[@antigravity @zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1]` 于 `UTC+8` 写入；本轮新记录已按 S3.4a 完整署名格式补齐。

## 3. 离线静态门禁与审计结果

- `cargo fmt --check`：exit `0`
- `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline`：exit `0`
- `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings`：exit `0`
- `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings`：exit `0`
- `git diff --check`：exit `0`
- `git diff c275981 -- crates/plugin-xray/src/supervisor.rs` `unsafe` 审计：0 行新增 `unsafe`
- `gitleaks git --log-opts="c275981..HEAD" --no-banner`：1 commit scanned，0 leaks found，exit `0`