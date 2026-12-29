project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium)

# 09 · PC-09-fix2 · 内部观测三文件定点返修回执详证（回应 G `cedf9da2`）

- **时间**：2026-12-29 11:43 +0800
- **实施与署名**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl`
- **依据**：所有者原三文件授权 + G 静审 `cedf9da286af66ce09031c45bb21f1c7c5b14d67`
- **共享仓基线**：`faf9e0de84b48b1704ce9c1ebb7eb9a1bf74a849`

## 1. 产品仓 Git 坐标与改动统计

- **分支**：`agent/antigravity/pc09-fix2`（仅快进推送 Gitee `origin`，未推 GitHub）
- **新 `HEAD`**：`bbe52c0d1b25ceb5849655865e6ee48a13c165b6`
- **直接父**：`5991e33c49633624989ebf67572b57ed2eba86f8`
- **树**：`08ec28b56b65d39c5606f1693d58bad1b37a9913`
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- **只读组合树（`git merge-tree --write-tree origin/main HEAD`）**：`3ff680b994bc6a0c5ba24bdb7230290bf2d777e4`
- **本轮差异（`5991e33c..bbe52c0d`）**：
  - `crates/runtime-host/src/host.rs`：`+201 / -42`
  - `crates/daemon-server/src/service.rs`：`+1158 / -229`（仅 `#[cfg(test)]` 区域，未改动生产代码与已签外部首例）
  - `crates/engine-scheduler/src/scheduler.rs`：本轮零改动
- **累计差异（`80949b36..bbe52c0d`）**：
  - `crates/daemon-server/src/service.rs`：`+2760 / -0`
  - `crates/engine-scheduler/src/scheduler.rs`：`+102 / -0`
  - `crates/runtime-host/src/host.rs`：`+359 / -7`
- **排除区核对**：零触碰 `H/recovery.rs`、各 `lib.rs`、生产网关、`plugin-xray`、SDK/`public_dto.rs`、协议、`Cargo.toml`、`Cargo.lock` 及生成物。

## 2. 公开接口与普通构建开销清单（未新增公开类型或额外堆分配）

- **公开只读方法**：与 `5991e33c` 一致，未新增公开类型或改变方法签名（`ProbeReceipt::{redacted_identity, planned_node_ids}`、`Scheduler::{mapping_telemetry_counts, confirmed_node_ids, round_counters}`、`BlockingTracker::telemetry_counts`、`PreparedProbeBatch::{redacted_identity, planned_node_ids}`、`CompletedProbeBatch::{redacted_identity, planned_node_ids, raw_result_len, result_outcomes, status_flags, batch_telemetry}`、`RuntimeHost::{mapping_telemetry_counts, confirmed_node_ids, round_counters, transport_telemetry_counts}`）。
- **传输单点位置区分**：父版 `80949b3` 为 `H/host.rs:334`，上轮候选 `5991e33` 为 `H/host.rs:497-499`，本轮候选 `bbe52c0` 为 `H/host.rs:501-502`（`TransportCallGuard::enter` 包裹 `transport.probe`）。
- **普通构建开销**：`S/scheduler.rs` 保持 7 个 `u64` 无锁饱和计数；`H/host.rs` 保持每批 1 次 `Arc<BatchRunTelemetry>` 分配（移除了 `BatchPermitGuard` 包装，改为由 `BlockingPermit` 直接在现有 `gate` 锁临界区内更新 `BatchTrackerCounters`），不新增锁、阻塞或改变锁序；实际性能影响待测。

## 3. 逐项定点返修说明

1. **P1-1（`H/host.rs` 批内许可峰值序列化）**：
   - 删除 `BatchPermitGuard`，在 `BlockingPermit` 中增加 `batch: Option<(Arc<BatchRunTelemetry>, bool)>`。
   - 获取许可时由 `BlockingTracker::permit_with_batch` 在调用方持 `self.gate()` 期间同步更新全局/批内计数；释放许可时在 `BlockingPermit::drop` 现有 `self.inner.gate.lock()` 临界区内、释放 `ticket` 前同步递增 `released` 并递减 `active`。
   - 无核心单测：`pc09_batch_permit_peaks_serialize_under_real_gates_and_separate_from_historical_peak` 与 `pc09_run_tracked_cancel_before_and_after_permit_records_exact_batch_telemetry`。
2. **P1-2（`D/service.rs` 端到端内部闭环与全量实时快照）**：
   - 补全 `Ready -> begin -> prepare(Some) -> commit -> prepare(None) -> finish -> replay -> post-stop` 全阶段记录（`BeginRecord`、`PreparedBatchRecord`、`PrepareNoneRecord`、`CommittedBatchRecord`、`FinishRecord`）与 `verify_internal_obs_chain`、`verify_replay_internal_zero_delta`、`verify_post_stop_internal`。
   - `HostInternalSnapshot` 新增 `stamp_epoch`、`stamp_revision` 与脱敏 `same_instance_as_ready: Option<bool>`（绝不打印原始 `instance_id`）；`ObsReplayCounterSnapshot` 包含全部适配器计数、`begin_lease_ids`、实时 `global_tracker` 与每条 `local_trackers` 4 元组；`ObservingHostAdapter::stop` 与 `dispatch` 采集停机前后及业务阶段实时宿主快照。
   - 新增单字段突变反例单测 `pc09_internal_obs_chain_and_replay_reject_single_field_mutations`（覆盖 `post_host` 增映射、`prepare` 非零 `active`、`prepare(None)` 错租约、重放 `local_trackers` 额外取还回零、重放映射/实例变化、停后传输增量 6 类突变）。
3. **P1-3（`D/service.rs` 事件就绪、原阶段期限与业务核验）**：
   - `run_observed_business_flow` 复用原 `open_ready_event_stream`，恢复 `NodesList(before)` `health == "unknown"`、`AppSnapshot(healthSettings)` 设置回读、`daemon_spawned_at` 20s/60s/`LOOPBACK_TEST_SERVICE_WINDOW` 三处期限、`AppSnapshot(ready)` 非空 `instanceId`、`RuntimeLogsSnapshot(pre)` 零健康日志、12 字段全零 `snap_pre`、`NodesList(after)` `active` + 有限延迟及 `RuntimeLogsSnapshot(after)` 2 条新增 `healthy` 日志。
   - 新增无核心单测 `pc09_event_readiness_gate_blocks_unready_and_rejects_timeout` 验证未就绪流不会放行首轮探测并按期判败。
4. **P1-4 & P2-1（`D/service.rs` 隔离目录、真实预构造失败与有界等待）**：
   - 新增 `OwnedTestDir`（`std::env::temp_dir()` 下 `fs::create_dir` 原子建新目录 + `.pc09-unit-owner` 标记，绝不复用或删除未持标目录，校验 `remove_dir_all` 返回值及 `!path.exists()`），并新增 `pc09_owned_test_dir_preserves_existing_directory_and_marker` 非破坏性反例单测。
   - `pc09_lifecycle_pre_adapter_failure_reports_zero_construct_zero_drop` 改为经过真实 `WriterGuard::acquire` 装配边界失败并验证失败后 `WriterGuard` 立即可重取、`constructed == 0 && dropped == 0`；`normal_exit`、`module_register_failure`、`early_ipc_failure` 均加 `tokio::time::timeout(5s)` 有界等待并核验停后可重取 `WriterGuard`。
5. **P2-2 & P2-3（清场前脱敏输出与交接格式）**：
   - `windows_offline_loopback_two_node_manual_probe_internal_obs` 在 `cleanup_fixture_root` 前采集 `constructed`/`dropped`/`post_stop_internal_res`/批统计并输出脱敏 `pc09-win-loopback-internal-obs:` 摘要行（不含地址、原票据、原始 `instance_id`、凭据或原始业务载荷）。
   - 本次摘要与详证已补齐 `S3.4a` 文件头、可点击相对链接与 `S3.1c` 记忆格式。

## 4. 实际检查命令与退出码（`RUSTUP_AUTO_INSTALL=0`）

| 命令 | 退出码 | 结果摘要 |
|---|---|---|
| `cargo fmt --check` | `0` | `FMT_OK` |
| `cargo clippy --offline --locked -p engine-scheduler -p runtime-host -p pcryoxy-daemon --all-targets -- -D warnings` | `0` | `CLIPPY_OK` |
| `cargo test --offline --locked -p engine-scheduler --lib` | `0` | `67 passed; 0 failed; 0 ignored` (0.38s) |
| `cargo test --offline --locked -p runtime-host --lib` | `0` | `134 passed; 0 failed; 1 ignored` (15.69s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib pc09_internal_obs_unit_tests` | `0` | `9 passed; 0 failed; 0 ignored` (0.02s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib windows_offline_loopback_two_node_manual_probe_internal_obs -- --ignored --list` | `0` | 列出 1 项默认忽略样本（未执行） |
| `git diff --check` | `0` | `DIFF_CHECK_OK` |
| `gitleaks protect --staged --verbose` | `0` | `no leaks found` (63.74 KB) |
| `gitleaks git --log-opts=HEAD~1..HEAD --verbose` | `0` | `no leaks found` (63.74 KB) |

## 5. 未测项与保留/冻结口径

- 未执行真核与新 Windows 2/16 样本 `windows_offline_loopback_two_node_manual_probe_internal_obs`（待 G 静审后由独立验证另批执行）。
- 沿用 `80949b3` 外部首例（不重跑）、Linux 写锁 P1 与 Windows `154/0/2`。
- 矩阵余项（`17/16`、`33/16`、`17/3`、`2/1`）、自动与 Direct、重试、停启、撤权、停机逐段、更新重放及统一门禁 `check-all` 仍待验。
- `H` 未交还，`B2` 草案，`06` 冻结。
