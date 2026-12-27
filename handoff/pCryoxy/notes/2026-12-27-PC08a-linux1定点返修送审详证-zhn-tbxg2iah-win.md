# 08 · PC-08a-linux1 · G 7c163d8 定点返修送审详证

- **实施会话**：`#pc08a-linux1`（Antigravity `zhn-tbxg2iah-win`，设备策略 `zhn-tbxg2iah-win`）
- **基线与本地提交**：
  - 分支：`agent/antigravity/pc08a-linux1`
  - 基线提交：`d662d9276e04bf46c9b1261d7c0bf4676e082b40`
  - 本地提交：`c275981c0f7b850ffb09791241dcbb4f3a4c5010`（**未推送产品远端**，待所有者授权）
  - 树对象：`7b46bee208d903acf57b7161e8cd8564155bc2d6`
  - `git diff --stat d662d92..HEAD`：`crates/plugin-xray/src/supervisor.rs | 876 ++++++++++++++++++++++++++++-------`（`+716/-160`）
- **边界声明**：
  - 仅修改白名单单文件 `crates/plugin-xray/src/supervisor.rs`；未修改 `Cargo.toml`、`Cargo.lock`、`contracts/core-lock.json`、`crates/plugin-xray/Cargo.toml`、`crates/plugin-xray/tests/linux_core.rs`、`lib.rs`、`rpc.rs`、`capabilities.rs`、`core_version/tests.rs`。
  - 未运行任何测试二进制、Linux VM 或 `PC07_XRAY_BIN` 真核。
  - B1-4 P1 保留；热转换保持关闭；`#pc08a-linux1-verify` 保持独立；卡 `08 · PC-08a-linux1` 保持 `doing`。

## 1. 文件 SHA-256 核验

| 文件 | SHA-256 | 状态 |
| --- | --- | --- |
| `crates/plugin-xray/src/supervisor.rs` | `973E809A8A4CD3A42E1D003EFDE5690AC2236332F1992C2549F38C1B38816BCB` | 唯一返修文件 |
| `Cargo.toml` | `0B69D909F8DC1889ACA1B9511DA5F3BBF22AA8394BD5E7210F0059EF1616D701` | 未改 |
| `Cargo.lock` | `2F0C85DA6795D10E5C309FEF57B96BDF0A81A6D3CA38AA5FC888C8DC687E42CD` | 未改 |
| `contracts/core-lock.json` | `89BD7006F9E122F816D86112E9E09C05D610489ED21D4160543A450AAF6D33F6` | 未改 |
| `crates/plugin-xray/Cargo.toml` | `9D25E80D22469B1D5945867306BC2E14ECDE234A84B4FFC77D4B7F407D04A27D` | 未改 |
| `crates/plugin-xray/tests/linux_core.rs` | `536484851AAA6957D36A935B223920B563C53893C79B3707E0BBD36F3DA0D279` | 未改 |

## 2. 逐项返修明细（对应 G `7c163d8`）

1. **P1-1（`pdeathsig_spawn` 与 `unsafe` 范围收窄）**：
   - `mod pdeathsig_spawn`、`query_pipe_cap_bytes`、`waitpid_any_nohang`、`parent_death_pdeathsig_isolated_topology_s1_to_s6`、`real_core_s3_parent_death_during_output_write_kills_verified_child` 均严格门控为 `#[cfg(all(target_os = "linux", target_arch = "x86_64", target_env = "gnu", target_pointer_width = "64"))]`。
   - `VerifiedCore::conversion_command_before` 与 `#[cfg(test)] run_conversion` 在非 `(gnu, 64)` 目标上显式 fail-closed 返回 `Err(CoreError::UnsupportedCapability)`。
   - 抽取共享测试辅助 `waitpid_any_nohang`，使全仓未增设任何超纲 `unsafe` 块。
2. **P1-2（并发/缓冲配额与真实寿命实证）**：
   - `convert_parsed_traced` 在调用 `core.conversion_command_before(...)`（`still_matches_before` 复算）前先获取 `ConversionRequestGuard::try_acquire()` 与 `BufferSlotGuard::try_acquire(...)`，且 `_req_guard` 存活至 `parse_product_within_deadline` 返回后释放。
   - `BufferSlotGuard` 增加 `allocated: bool`，仅在 `read_pipe_bounded` 实际分配 `SecretBuf` 后置 `true`，`Drop` 时未分配者保持 `BufferDisposition::NotAllocated`。
   - `read_pipe_bounded` 增加 `#[cfg(test)] maybe_pause_reader_for_test()` 与 `READER_PAUSE_GATES`，`still_matches_before` 增加 `#[cfg(test)] REHASH_CALL_COUNT`。
   - 补齐 6 项测试：32 个真实 `GuardedSecretBuf` 跨返回持有后第 33 个 `convert_parsed_traced` 以 `PlaintextBufferCapRejected` + `REHASH_CALL_COUNT == 0` 拒绝；严格释放 1 个后第 34 个通过；队列取消 `NotAllocated`；writer 提前退出时 reader 持缓冲暂停（`concurrent_conversions_count() == 1`）；超时 delayed reader 返回后 `t_workers_joined` 保持 `None` 直至释放并被 reaper 实际 join；32 个 `ConversionRequestGuard` 满额时第 33 个 `convert_parsed_traced` 以 `ConcurrentCapRejected` + `REHASH_CALL_COUNT == 0` 拒绝。
3. **P1-3（`S3_coreless` 同步写满管道与 `ChildWaitDeadlineExpired` 夹具）**：
   - `S3_coreless` 脚本改为 `IFS= read -r _; exec head -c 2097152 /dev/zero >&2`，`P` 先写 `"go\n"` 并关闭 stdin 再读 stderr，避免提前 EPIPE/阻塞；`R` 使用 `read_pcry_msg_bounded`（5s 超时杀 `P` 并 `waitpid_any_nohang` 清空）。
   - `ChildWaitDeadlineExpired` 改为 `cat >/dev/null; printf 'x' >&2; exec 2>&-; sleep 5`（200ms 预算，`PAUSE_BEFORE_WAIT_MS = 0`），确保 stderr 先 EOF 而 `wait_with_deadline` 真实超时。
4. **P1-4（冷启动直接 park 与恢复状态机）**：
   - 测试专用 `reap` 与 `park_worker_join` 入口及 `join_worker_bounded_tracks_and_joins_unfinished_handle_after_deadline` 等孤立用例均先调用 `ensure_recovery_driver_running(...)`。
   - `wait_reaper_idle` 在超时 panic 前检查 `if std::thread::panicking() { return; }` 防止 `Cleanup::drop` 二次 panic abort。
   - 抽取 `ensure_recovery_driver_running_on`，并在 `abnormal_recovery_state_machine_eight_cases_and_resident_baseline` Case 0 实测 `NotStarted -> Starting -> NotStarted -> Starting -> Running`；Case 1 使用 `REAPER_SPAWN_FAIL_COUNT = 2` 实测无新流量自动退避恢复。
5. **P1-5（S1/S2b-1/S4/S5/S6/真核 S3 补强）**：
   - S1 保持 `_stdin_hold` 打开并读取 `{"partial":1\n`；S2b-1 `printf R >&2; exec sleep 60` 并校验 `b'R'`；S4 `while :; do :; done` 并校验 `b"HEAD_"`。
   - S5 短命线程经真实 `pcryoxy-spawner` 提交后完全 `join()`，主线程验证 `/proc/<pid>` 存活、读出 `s5_ok` 并 `wait()` 退出 0。
   - S6 使用 `Barrier::new(3)` 并发并补测提前关闭读端；真核 S3 传递并校验 `PID`/`START`/`CAP`/`FIRST`/`TOTAL` 五字段。
6. **P2（`ChildExecStage` / `WorkerJoinTracker` / 白盒真核追踪）**：
   - `ChildExecStage` 新增 `SpawnedAwaitingTargetEvidence`，仅在目标有输出或 `exit 0` 时调用 `record_target_execed()` 转为 `Execed`；`cancel_spawn_request` 不覆盖已确定的终态。
   - 新增 `WorkerJoinTracker`，`join_worker_bounded` 与 `reaper_loop` 在全部 worker 真实 `join()` 完成后才记录 `t_workers_joined`。
   - 白盒真核测试校验 `Ok` 路径 `CompletedOk` + `HandedOffToCaller`，`Unavailable` 路径通过 `cut_trace.cvar` 有界等待 `t_actual_reap_done` 或 `echild_no_waitable_child`。

## 3. 离线静态门禁与审计结果

- `cargo fmt --check`：exit `0`
- `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline`：exit `0`
- `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings`：exit `0`
- `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings`：exit `0`
- `git diff --check`：exit `0`
- `gitleaks git --log-opts="d662d92..HEAD" --no-banner`：1 commit scanned，0 leaks found，exit `0`