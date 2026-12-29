project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 失败留证与两处测试时序修复回执详证（回应 G `b0f678c4`）

- **时间**：2026-12-29 15:53 +0800
- **实施与署名**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl`
- **依据**：所有者原三文件授权 + G 静审 `b0f678c42da24d20e3402d195d1155152b45cf74`
- **共享仓基线**：`0a1bd5f53a4a124c24ac75d3f531c74e42309f7a`

## 1. 产品仓 Git 坐标与改动边界

- **分支**：`agent/antigravity/pc09-fix2`（仅快进推送 Gitee `origin`，未推 GitHub）
- **新 `HEAD`**：`d72c01180a6fc52d64023e5766927ec61ba78d3d`
- **直接父**：`0f5bf48f1c23b0f1c870537e678163b5a44df592`
- **树**：`c2dc04231a90629c1dba4f707e45246772c98702`
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- **只读组合树（`git merge-tree --write-tree origin/main HEAD`）**：`19b61ff9be90b82b48a2496e149369415c8426c0`
- **GitHub `main`**：`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（无同名 `09` 分支）
- **本轮差异（`0f5bf48f..d72c0118`）**：
  - 仅 `crates/daemon-server/src/service.rs`：`+451 / -241`（`L1..=7313` 与 `80949b36` 逐字节完全一致；共 `12431` 行、`544756` 字节，SHA-256 `5f6bab5153dbd4730f1b7705ed4e02cb86416a9b76298d185b42b822d696e0d3`）。
  - `H/host.rs`、`S/scheduler.rs`、生产区、既签首例、网关、IPC、依赖、锁与生成物均零改动；0 新增 `unsafe`。
- **累计差异（`80949b36..d72c0118`）**：`D/service.rs` `+5116/-0`、`S/scheduler.rs` `+102/-0`、`H/host.rs` `+503/-7`。

## 2. 三项 P2 定点修复与确定性判败例

1. **P2-1（失败留证、判定序与清场核空区分）**：
   - 在 `pc09_internal_obs_core` 新增 `CapturedExternalSamples { first, replay, business_end }` 并传入 `run_observed_business_flow`：`snap_after_first`、`snap_after_replay`、`snap_final` 一经采集即刻写入，不再经 `business_res.ok()` 间接取出；首轮异常、重放漂移与末次漂移时均保留已采数值与精确 `diff(...)`，仅未到达阶段标 `absent`。
   - 统一 `windows_offline_loopback_two_node_manual_probe_internal_obs` 实际判定顺序，与 `select_internal_obs_first_failure` 严格一致：`setup -> business -> drain -> daemon_join -> ipc_probe -> writer_reacquire -> final_pointer -> reap_fwd1..4 -> adapter_release -> pre_stop_internal -> post_stop_internal -> final_gate -> clean_counts`。其中 `post_stop_internal` 仅在非 `NotStarted` 且 `business_res.is_ok()` 且 `daemon_join_status` 无错时才执行 `verify_post_stop_internal`，彻底消除实际执行与跳过标签不一致。
   - 清场后区分：`cleanup_res` 为 `Err` 时 `final_empty_status = ObsStageStatus::Skipped("cleanup_not_completed")`；`cleanup_res` 为 `Ok` 且根目录仍存在时 `final_empty_status = ObsStageStatus::Err("final_empty:measured_not_absent(...)")`。
   - 无核心单测 `pc09_internal_obs_redacted_summary_matrix` 扩充至 8 组确定性场景：全绿正常、单独 `writer_reacquire` 失败、取样前中断（`setup` 失败）、首轮异常（`first` 保留/`replay` 缺）、重放漂移（`first:base,replay:diff(t_204:2->3)`）、末次漂移（`biz_end:diff(p2_err:0->1)`）、双故障（`adapter_release` 先于 `final_gate` 命中 `first_err`）、清场保留（保留原始 `pre_first_err` 与 `skipped(cleanup_not_completed)`）与实测未空（`final_empty:measured_not_absent(Present)`）。
2. **P2-2（同一叶目录并发单测确定性修复）**：
   - `OwnedTestDir::create_at_unique_path` 在 Linux 与 Windows 上均将 `ErrorKind::AlreadyExists` 精确映射为 `"owned_dir:already_exists"`。
   - `pc09_owned_test_dir_concurrent_base_creation_and_path_budget` 嵌套测试使用短名 `b` / `l`；4 线程并发创建同一叶目录时绝不在工作线程内删除获胜目录，而是将 `Result<OwnedTestDir, String>` 全部返回主线程：断言恰好 `1` 个 `Ok(winner)` 与 `3` 个 `Err("owned_dir:already_exists")`；在 `winner` 仍存活持有期间由主线程执行迟到者确定性对照（必返 `"owned_dir:already_exists"`），随后由所有者主线程一次 `cleanup_and_verify()` 清理并核空。
   - 保持对短路径尾段（`<= 42` 字节）仅证相对 `HOME` 占用的口径，超 `107` 字节时由 `check_unix_socket_path_budget` 明确拒绝，不宣称任意 `HOME` 必然满足。
3. **P2-3（事件发送严格绑定订阅成立与有界推迟订阅对照）**：
   - 利用既有网关同步结构（`EventsOpen` 调第 1 次 `event_snapshot()`；`Gateway::subscribe` 在持 `self.state.lock()` 期间调第 2 次 `event_snapshot()` 并注册 `self.events.subscribe()` 接收者；`pump_events` 需持同一把锁才调 `drain_events()`）：在 `CorelessManualProbeHost` 中新增 `emitted_traffic_count` 并将 `traffic_emitter_gate` 改为 `(min_subscribe_open, emitted_once)`，仅当 `open_count >= min_subscribe_open` 时单次发出 1 条 `EventPayload::Traffic`。
   - `pc09_event_readiness_gate_connected_distinguishes_connect_timeout_and_ready` 保留（1）未启动必构 `bad_client` -> `EventsOpen:ipc_err(...)`（`0` 后续）、（2）已连通无事件超时 `>= 200ms`（`0` 后续），新增（3）**有界推迟订阅确定性对照**：设 `before_delayed + 2` 门控后发 `EventsOpen`（计数 `before_delayed + 1`），显式等待 `150ms`（覆盖多个 25ms `pump_events` 周期）后断言 `emitted_traffic_count == emitted_before`（0 提前发送），再调 `subscribe_events`（计数升至 `before_delayed + 2` 并注册接收者）成功收到该唯一 `Traffic` 事件；（4）完整 `open_ready_event_stream_bounded`（`before_open + 2`）驱动 `run_gated_coreless_followup` 真实无核心 `AppSnapshot`（`gated_actions == 1`、`emitted_traffic_count` 精确 `+1`、`probe_calls == 0`）。

## 3. 离线检查命令、平台覆盖与未测项（`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`）

| 命令 | 目标平台 | 退出码 | 结果摘要 |
|---|---|---|---|
| `cargo fmt --check` | 跨平台 | `0` | 格式一致 |
| `cargo check --offline --locked -p pcryoxy-daemon --all-targets` | `x86_64-pc-windows-msvc` | `0` | 零错误零警告 |
| `cargo check --offline --locked --target x86_64-unknown-linux-gnu -p pcryoxy-daemon --lib --tests` | `x86_64-unknown-linux-gnu` | `0` | 零错误零警告（仅交叉静态编译） |
| `cargo clippy --offline --locked -p pcryoxy-daemon --all-targets -- -D warnings` | `x86_64-pc-windows-msvc` | `0` | 严格 Clippy 全过 |
| `cargo clippy --offline --locked --target x86_64-unknown-linux-gnu -p pcryoxy-daemon --lib --tests -- -D warnings` | `x86_64-unknown-linux-gnu` | `0` | 严格 Clippy 全过（仅交叉静态检查） |
| `cargo test --offline --locked -p pcryoxy-daemon --lib pc09_internal_obs_unit_tests` | `x86_64-pc-windows-msvc` | `0` | `12 passed; 0 failed; 0 ignored` (0.50s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib windows_offline_loopback_two_node_manual_probe_internal_obs -- --ignored --list` | `x86_64-pc-windows-msvc` | `0` | 仅列出 1 项，未运行 |
| `git diff --check` / `gitleaks protect --staged` / `gitleaks git --log-opts=HEAD~1..HEAD` | 产品仓 | `0` | 无行尾/空白问题，0 泄漏（23.45 KB） |

- **未测与保留口径**：Linux 目标仅完成离线交叉 `cargo check` 与 `clippy`，未在 Linux 主机实跑测试（缺口）；新 Windows 2/16 样本仅列清单未运行，待 G 静审后另批独验；未重复未变化的 `H`/`S` 整库测试（沿用 `6e8268c` 的 `67/0/0` 与 `134/0/1`）。沿用 `80949b3` 外部首例、Linux 写锁 P1 与 Windows `154/0/2`。`17/16`、`33/16`、`17/3`、`2/1`、自动与 Direct、重试、停启、撤权、停机逐段、更新重放及统一门禁 `check-all` 仍待验。`H` 未交还，`B2` 草案，`06` 冻结。未合入、结卡、部署。
