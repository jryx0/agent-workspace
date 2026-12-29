# 09 · PC-09-fix2 · 内部观测三文件实施回执详证（交 #g-review 静审）

- **时间**：2026-12-29 10:27 +0800
- **实施与署名**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl`
- **授权依据**：所有者明确批准按 G `ce817836ac06bd37e1a76bebb8454ac55e680487` 裁定与三文件范围从 `80949b3` 接续实施（允许离线格式、编译、严格 Clippy 与无核心定向检查，快进推送 Gitee 原分支并双推共享回执；禁止运行真核、运行新 Windows 样本、接触验证机/凭据/代理/外网、合入、结卡、部署）。
- **共享仓基线**：`dc21ae2c63b51bd606d838465f8199ae2856f142`（`ce817836` 之后增量仅涉及 `08`）。

## 1. 产品仓 Git 坐标与改动统计

- **分支**：`agent/antigravity/pc09-fix2`（仅快进推送 Gitee `origin`）
- **新 `HEAD`**：`5991e33c49633624989ebf67572b57ed2eba86f8`
- **直接父**：`80949b36fd68e6b2f0d449fd13b9d832350cbca0`
- **树**：`0453e80ad18717e7b8e14460ef0f52d46ee6fc45`
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- **只读组合树（`git merge-tree --write-tree origin/main HEAD`）**：`2468debeea368df4501a70070dd85645649691b6`
- **差异统计（`git show --numstat`）**：
  - `crates/daemon-server/src/service.rs`：`+1831 / -0`（仅 `#[cfg(test)]` 末尾追加，未改动生产工厂与已签外部首例）
  - `crates/engine-scheduler/src/scheduler.rs`：`+102 / -0`
  - `crates/runtime-host/src/host.rs`：`+200 / -7`
  - 合计：`3 files changed, 2133 insertions(+), 7 deletions(-)`
- **排除区核对**：未触碰 `H/recovery.rs`、各 `lib.rs`、生产网关逻辑、`plugin-xray`、SDK/`public_dto.rs`、协议、`Cargo.toml`、`Cargo.lock` 及生成物。

## 2. 公开只读接口清单（零地址、零原票据、零实例原值）

| 文件 | 类型 | 新增方法 | 返回语义 |
|---|---|---|---|
| `crates/engine-scheduler/src/scheduler.rs` | `ProbeReceipt` | `redacted_identity(&self)` | `(lease, batch, automatic, generation, host_generation, stamp.epoch, stamp.config_revision)` |
| `crates/engine-scheduler/src/scheduler.rs` | `ProbeReceipt` | `planned_node_ids(&self)` | `Vec<u64>` |
| `crates/engine-scheduler/src/scheduler.rs` | `Scheduler<C>` | `mapping_telemetry_counts(&self)` | `(init_mapping_calls, init_mapping_ok, leased_mapping_calls, leased_mapping_ok, unleased_probe_nodes_calls, unleased_mapping_calls, recovery_replays)` |
| `crates/engine-scheduler/src/scheduler.rs` | `Scheduler<C>` | `confirmed_node_ids(&self)` | `Vec<u64>` |
| `crates/engine-scheduler/src/scheduler.rs` | `Scheduler<C>` | `round_counters(&self)` | `(rounds.generation, rounds.number)` |
| `crates/runtime-host/src/host.rs` | `BlockingTracker` | `telemetry_counts(&self)` | `(active, acquired, released, peak)` |
| `crates/runtime-host/src/host.rs` | `PreparedProbeBatch` | `redacted_identity(&self)` / `planned_node_ids(&self)` | 转发 `ProbeReceipt` 脱敏元组与计划节点 ID |
| `crates/runtime-host/src/host.rs` | `CompletedProbeBatch` | `redacted_identity(&self)` / `planned_node_ids(&self)` / `raw_result_len(&self)` / `result_outcomes(&self)` / `status_flags(&self)` / `batch_telemetry(&self)` | 脱敏批身份、原始结果条数、`(node_id, ok)`、`(failed, cancelled)`、封存后 10 元组 |
| `crates/runtime-host/src/host.rs` | `RuntimeHost` | `mapping_telemetry_counts(&self)` / `confirmed_node_ids(&self)` / `round_counters(&self)` / `transport_telemetry_counts(&self)` | 转发调度器计数及 `H/host.rs:334` 单点传输 `(calls, in_flight, peak_in_flight)` |

## 3. 普通构建开销清单（据实记账，性能影响待测）

- `S/scheduler.rs`：`Scheduler` 增 7 个 `u64` 字段，饱和递增；无新锁、无堆分配、不改控制流与 DTO。
- `H/host.rs`：`BlockingTrackerInner` 增 3 个 `AtomicUsize`（`acquired`/`released`/`peak`）；`RuntimeHost` 增 1 个 `Arc<TransportTelemetry>`（1 个 `AtomicU64` + 2 个 `AtomicUsize`）；不改 `gate` 锁序或阻塞语义。
- `H/host.rs` (`run_tracked`)：每批新建 1 个 `Arc<BatchRunTelemetry>`（含 11 个原子整数 + 1 个 `AtomicBool`），随 `CompletedProbeBatch` 释放；跨任务仅共享独立计数 `Arc`（不捕获 `RuntimeHost`）。
- `D/service.rs`：全量在 `#[cfg(test)]` 内，普通构建零影响。

## 4. 本地编译期修正记录（相对云端草稿 `pc09-fix2-3files.patch`）

云端无 `rustc`/`cargo` 工具链，本地落盘后实编发现并修复以下最小差额（均在三文件范围内）：
1. `crates/engine-scheduler/src/scheduler.rs`：5 处已有单测的 `Scheduler { ... }` 结构体字面量补充 7 个新计数字段初始化为 `0`（`E0063`）。
2. `crates/daemon-server/src/service.rs`：
   - `impl<B, K> ObservingHostAdapter<B, K>` 补充 `B: SystemProxyBackend, K: ConfirmationBackend` 约束以匹配 `capture_host_snapshot`（`E0599`）。
   - `client.subscribe_events(json!({}))` 修正为先 `Command::EventsOpen` 取 `streamId`/`sequence` 再调 `client.subscribe_events(&stream_id, &sequence)`（`E0061`）。
   - `normal_exit` 断言处 `ErrorCode` 不实现 `Debug`，改为与既有 `error_code_label` 等价的 `serde_json::to_string` 脱敏输出（`E0277`/`E0425`）。
   - 新增 `type LeaseRecord = (u64, u64, (u64, u64));` 消除 `clippy::type-complexity`；简化预构造失败测试的 `Err(ErrorCode::CoreUnavailable)` 消除 `clippy::redundant-closure-call`。
   - 运行 `cargo fmt --all` 对齐仓库格式（仅改动上述 3 文件）。

## 5. 退出路径、计数反例与默认忽略样本

1. **无核心跨平台单测（`pc09_internal_obs_unit_tests`，6/6 通过）**：
   - `pc09_lifecycle_pre_adapter_failure_reports_zero_construct_zero_drop`（构造前失败 0/0）
   - `pc09_lifecycle_normal_exit_reports_unique_construct_and_drop`（槽位发布后取独立跟踪句柄并释放强引用，正常停机会合 1/1）
   - `pc09_lifecycle_module_register_failure_quiesces_partial_and_drops_once`（第二模块注册失败 1/1；`L424` 传 `None`，不声称覆盖 `platform.start` 失败）
   - `pc09_lifecycle_early_ipc_failure_exits_and_drops_once`（提前退出经原清理路径会合 1/1）
   - `pc09_blocking_tracker_cumulative_vs_per_batch_peak_counterexample`（同终态 `(0, 4, 4, 2)` 须按单批独占峰值判定）
   - `pc09_blocking_tracker_cancel_before_and_after_permit_semantics`（取许可前取消 `0/0`，取许可后取消随 `Drop` 归还 `2/2`）
2. **默认 `#[ignore]` 样本**：`service::tests::windows_loopback_first_case::pc09_windows_internal_obs::windows_offline_loopback_two_node_manual_probe_internal_obs`（已确认忽略，**未执行**）。

## 6. 实际检查命令与退出码（`RUSTUP_AUTO_INSTALL=0`）

| 命令 | 退出码 | 结果摘要 |
|---|---|---|
| `cargo fmt --check` | `0` | `FMT_OK` |
| `cargo clippy --offline --locked -p engine-scheduler -p runtime-host -p pcryoxy-daemon --all-targets -- -D warnings` | `0` | `CLIPPY_OK` |
| `cargo test --offline --locked -p engine-scheduler --lib` | `0` | `67 passed; 0 failed; 0 ignored` (0.37s) |
| `cargo test --offline --locked -p runtime-host --lib` | `0` | `132 passed; 0 failed; 1 ignored` (8.49s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib pc09_internal_obs_unit_tests` | `0` | `6 passed; 0 failed; 0 ignored` (0.02s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib windows_offline_loopback_two_node_manual_probe_internal_obs -- --ignored --list` | `0` | 列出 1 项默认忽略样本（未执行） |
| `git diff --check` | `0` | `DIFF_CHECK_OK` |
| `gitleaks protect --staged --verbose` | `0` | `no leaks found` (95.39 KB) |
| `gitleaks git --log-opts=HEAD~1..HEAD --verbose` | `0` | `no leaks found` (95.39 KB) |

## 7. 未测项与保留/冻结口径

- 未执行真核与新 Windows 2/16 样本 `windows_offline_loopback_two_node_manual_probe_internal_obs`（待 G 静审后另批独立验证）。
- 沿用 `80949b3` 外部首例（不重跑）、Linux 写锁 P1 与 Windows `154/0/2`。
- 矩阵余项（`17/16`、`33/16`、`17/3`、`2/1`）、自动与 Direct、重试、停启、撤权、停机逐段、更新重放及统一门禁 `check-all` 仍待验。
- `H` 未交还，`B2` 草案，`06` 冻结。
