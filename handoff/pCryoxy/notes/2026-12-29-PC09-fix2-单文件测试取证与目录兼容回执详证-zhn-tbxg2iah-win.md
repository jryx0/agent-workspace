project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 单文件测试取证与目录兼容回执详证（回应 G `01687b78`）

- **时间**：2026-12-29 12:31 +0800
- **实施与署名**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl`
- **依据**：所有者原三文件授权 + G 静审 `01687b78977dc8e20a7b41e90a4211b975f43e60`
- **共享仓基线**：`df231e3d52b92b87086e93806e5e295d5e13dfb3`

## 1. 产品仓 Git 坐标与改动边界

- **分支**：`agent/antigravity/pc09-fix2`（仅快进推送 Gitee `origin`，未推 GitHub）
- **新 `HEAD`**：`0f5bf48f1c23b0f1c870537e678163b5a44df592`
- **直接父**：`6e8268c5606ee95d5f38c7ce8dcb072b3b497296`
- **树**：`f4c3967d9aca4119b3324b391c4fcaf8e6b37a69`
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- **只读组合树（`git merge-tree --write-tree origin/main HEAD`）**：`896e9266dcd70c6ce4cb13c62c8955ea85dbbb00`
- **GitHub `main`**：`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（无同名 `09` 分支）
- **本轮差异（`6e8268c5..0f5bf48f`）**：
  - 仅 `crates/daemon-server/src/service.rs`：`+1010 / -160`（`L1..=7313` 与 `80949b36` 逐字节完全一致；共 `12221` 行、`534326` 字节，SHA-256 `b6c83aaeaf2911e8d225da6708921b283be88c71e59229824d2ae789261b64c7`）。
  - `H/host.rs`、`S/scheduler.rs`、生产区、网关、IPC、写锁、协议、依赖、锁文件与生成物均零改动；0 新增 `unsafe`。
- **累计差异（`80949b36..0f5bf48f`）**：`D/service.rs` `+4906/-0`、`S/scheduler.rs` `+102/-0`、`H/host.rs` `+503/-7`。

## 2. 三项 P2 定点补证说明

1. **P2-1（独验前完整脱敏摘要）**：
   - 在 `pc09_internal_obs_core` 新增 `ObsStageStatus`（`Ok` / `Err(String)` / `Skipped(&'static str)` / `NotApplicable(&'static str)`）、`RedactedExternalCounts`、`InternalObsSummaryInputs`、`select_internal_obs_first_failure`、`format_external_counts_summary`、`format_internal_obs_precleanup_summary` 与 `format_internal_obs_postcleanup_summary`。
   - `select_internal_obs_first_failure` 按真实时间顺序覆盖：`setup -> business -> drain -> daemon_join -> ipc_probe -> writer_reacquire -> final_pointer -> reap_fwd1 -> reap_fwd2 -> reap_http -> reap_stub -> adapter_release -> pre_stop_internal -> post_stop_internal -> final_gate -> clean_counts`，清场后补 `cleanup` 与 `final_empty`。
   - 在 `windows_offline_loopback_two_node_manual_probe_internal_obs` 中，`ObservedBusinessOutcome` 补回已采的 `snap_after_first`、`snap_after_replay` 与 `snap_final`；`setup` 或 `business` 失败时 `final_gate` 与 `clean_counts` 如实标记为 `skipped(setup_failed)` / `skipped(business_failed)`（绝不输出 `ok`）；外部摘要以首个可用快照输出完整 12 字段数值 `ext_base=t(...) p1(...) p2(...)`，并在 `ext_stages` 中列出 `first`、`replay`、`biz_end`、`post_stop` 的相等性或非零字段差额 `diff(...)` 与 `relay_teardown=p1(clean=.../err=...),p2(clean=.../err=...)`，不含任何地址、原始实例、票据、路径、原载荷或凭据。
   - 新增无核心单测 `pc09_internal_obs_redacted_summary_matrix`，覆盖 5 种场景：（1）全绿正常；（2）仅 `writer_reacquire` 失败（验证 `first_err=shutdown:writer_reacquire(...)` 而非 `none`）；（3）`setup` 前置失败（验证 `daemon_join=na(daemon_not_started)`、`final_gate=skipped(setup_failed)`、`clean_counts=skipped(setup_failed)`）；（4）业务失败跳过；（5）停后外部非零差额 `post_stop:diff(t_err:0->1,p1_err:0->1)`。
2. **P2-2（Linux 测试目录并发首建与 `sun_path` 容量兼容）**：
   - `OwnedTestDir::base_dir()` 缩短为 `fixture_base().join(".p9")`，`unique_child_path` 使用紧凑跨进程唯一叶名 `t{:x}-{:x}-{:x}`（完整 `tag`/`pid`/`seq`/`nanos` 写入 `.pc09-unit-owner` 标记正文）。
   - `OwnedTestDir::ensure_base_dir` 在并发首次创建父目录遇到 `ErrorKind::AlreadyExists` 后不失败，重新执行 `symlink_metadata` 校验 `is_dir && !is_symlink`（Linux 另核 `uid == current_uid() && mode & 0o777 == 0o700`）；独占叶目录 `create_at_unique_path` 保持原子创建并拒绝 `AlreadyExists`。
   - 新增 `LINUX_SUN_PATH_USABLE_MAX = 107` 与 `check_unix_socket_path_budget` 按字节校验 `canonical_dir.join("control.sock")` 不超 107 字节；Linux `create_at_unique_path` 超限时先删除空叶目录并返回 `owned_dir:unix_socket_path_too_long(...)`（不打印原始路径）。
   - 新增无核心单测 `pc09_owned_test_dir_concurrent_base_creation_and_path_budget`：4 线程有界同步并发调用 `ensure_base_dir` 全部成功、4 线程并发创建同一叶目录仅 1 赢 3 拒、校验 `107` 通过 / `108` 拒绝，且紧凑尾段 + `/control.sock` `<= 42` 字节。
3. **P2-3（就绪单测两点更正）**：
   - `pc09_event_readiness_gate_connected_distinguishes_connect_timeout_and_ready` 未启动分支改用直接断言构造 `DaemonClient`，必跑 `open_ready_event_stream_bounded` 并验证命中 `EventsOpen:ipc_err(...)`。
   - 新增 `run_gated_coreless_followup`：仅当门控返回 `Ok(stream)` 时才用 `client` 发起真实无核心 `Command::AppSnapshot`（断言 `ok == true`）并递增 `gated_actions`；连接失败与超时分支 `gated_actions == 0`，就绪分支 `gated_actions == 1` 且 `probe_calls == 0`。
   - 在 `CorelessManualProbeHost` 中新增 `event_snapshot_count` 与 `traffic_emitter_gate`，移除固定 `sleep(30ms)` 竞态：子用例 3 以 `before_open + 1` 作为有界就绪门控条件，仅当其自身 `EventsOpen` 调用 `event_snapshot()` 后才由 `drain_events()` 投递 `EventPayload::Traffic`。

## 3. 离线检查命令、平台覆盖与未测项（`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`）

| 命令 | 目标平台 | 退出码 | 结果摘要 |
|---|---|---|---|
| `cargo fmt --check` | 跨平台 | `0` | 格式一致 |
| `cargo check --offline --locked -p pcryoxy-daemon --all-targets` | `x86_64-pc-windows-msvc` | `0` | 零错误零警告 |
| `cargo check --offline --locked --target x86_64-unknown-linux-gnu -p pcryoxy-daemon --lib --tests` | `x86_64-unknown-linux-gnu` | `0` | 零错误零警告（仅交叉静态编译） |
| `cargo clippy --offline --locked -p pcryoxy-daemon --all-targets -- -D warnings` | `x86_64-pc-windows-msvc` | `0` | 严格 Clippy 全过 |
| `cargo clippy --offline --locked --target x86_64-unknown-linux-gnu -p pcryoxy-daemon --lib --tests -- -D warnings` | `x86_64-unknown-linux-gnu` | `0` | 严格 Clippy 全过（仅交叉静态检查） |
| `cargo test --offline --locked -p pcryoxy-daemon --lib pc09_internal_obs_unit_tests` | `x86_64-pc-windows-msvc` | `0` | `12 passed; 0 failed; 0 ignored` (0.32s) |
| `cargo test --offline --locked -p pcryoxy-daemon --lib windows_offline_loopback_two_node_manual_probe_internal_obs -- --ignored --list` | `x86_64-pc-windows-msvc` | `0` | 仅列出 1 项，未运行 |
| `git diff --check` / `gitleaks protect --staged` / `gitleaks git --log-opts=HEAD~1..HEAD` | 产品仓 | `0` | 无行尾/空白问题，0 泄漏（46.92 KB） |

- **未测与保留口径**：Linux 目标仅完成离线交叉 `cargo check` 与 `clippy`，未在 Linux 主机实跑测试（缺口）；新 Windows 2/16 样本仅列清单未运行，待 G 静审后另批独验；未重复未变化的 `H`/`S` 整库测试（沿用 `6e8268c` 的 `67/0/0` 与 `134/0/1`）。沿用 `80949b3` 外部首例、Linux 写锁 P1 与 Windows `154/0/2`。`17/16`、`33/16`、`17/3`、`2/1`、自动与 Direct、重试、停启、撤权、停机逐段、更新重放及统一门禁 `check-all` 仍待验。`H` 未交还，`B2` 草案，`06` 冻结。未合入、结卡、部署。
