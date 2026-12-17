---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini 4 Neon (High)
---

# PC-08a-linux1 八轮定点返修详证

## 1. 基座、分支与文件边界

- **接续分支**：`agent/antigravity/pc08a-linux1`（工作树 `~/source/pCryoxy.wt/antigravity-pc08a-linux1`）
- **本轮提交**：`d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709`（父 `738c148c0da9fc74e3339ec60029f578dd981691`）
  - `origin`（Gitee）`ls-remote`：`d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709`
  - `github` `ls-remote`：`d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709`
- **本轮差异（`git diff --stat 738c148..d3ea196`）**：
  - `crates/plugin-xray/src/supervisor.rs` | `942 +++++++++++++++++++++++++++++------`（`+791/-151`）
- **累计相对 `33cb824`（4 文件）**：`capabilities.rs`、`lib.rs`、`supervisor.rs`、`tests/linux_core.rs`；`X/lib.rs` 本轮零改动且不自动转交。
- **红线核查**：`Cargo.toml`、`Cargo.lock`、`rpc.rs`、`contracts/core-lock.json` 零改动；未改 `vm.memfd_noexec` 系统策略；未注入 B1 摘要；Linux `unsafe` 仅 4 处（全部集中在 `mod sealed_memfd`），测试 `unsafe` 为 0。

---

## 2. 修前复现 vs 修后实测

### 项 1：回收停滞、创建失败、容量上限与未 join 句柄
- **修前复现（`738c148`，WSL `repro_r8_reaper_and_expired_success`）**：
  - `REPRO_R8_1B_WAIT pending=1 active=false z=true`（`REAP_WAIT_FAULT` 清除后无新流量，子进程滞留为僵尸 `Z`，`active=false`）。
- **修后实现**：
  - `REAPER: OnceLock<(Mutex<ReaperState>, Condvar)>`，统一管理 `pending: VecDeque<PendingReap>`、`pending_joins: VecDeque<PendingJoin>`、`active_conversions`、`reaper_running`、`joined_workers`。
  - `ConversionReaperGuard::acquire()` 在 `command.spawn()` 前检查 `pending.len() < MAX_PENDING_REAPS (64)` 并确保 `pcryoxy-reaper` 已启动（启动失败立即拒绝且不建子进程）。
  - `reaper_loop` 同锁原子清 `reaper_running`；`kill`/`wait` 失败项按 `reaper_backoff(attempts)`（`10ms * 2^min(attempts,4)`，上限 `250ms`）重入队尾并 `Condvar::wait_timeout`，不阻塞同伴；无新流量且无手动 `drain` 自动收清。
  - `join_worker_bounded` 超时未完成句柄转入 `pending_joins`，由 `pcryoxy-reaper` 追踪 `join` 并递增 `joined_workers`。
- **修后实测（WSL `--lib`，均无手动 `drain`、无新流量）**：
  - `reaper_exit_race_does_not_strand_new_child_without_new_traffic`：通过
  - `reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers`：通过（A 故障期间同伴 B 先被回收，清故障后 A 自动回收）
  - `reaper_spawn_fault_refuses_before_spawn_and_pending_cap_blocks_admission`：通过（`marker` 不存在，`pending=0`）
  - `join_worker_bounded_tracks_and_joins_unfinished_handle_after_deadline`：通过（`pending_joins >= 1` 后由 `pcryoxy-reaper` 自动 `join`，`joined_workers` 增 1）
  - `reap_retains_responsibility_across_kill_try_wait_spawn_and_wait_failures` & `timeouts_with_live_pipe_holders_still_serve_and_recover`：均通过（已移除全部 `drain_pending_reaps()` 调用）。

### 项 2：过期成功拒绝
- **修前复现（`738c148`）**：
  - `REPRO_R8_2A wait_with_deadline_past_budget=true`（20 ms 预算于 250 ms 进入 `wait_with_deadline` 仍返回 `Some(success)`）。
- **修后实现与实测**：
  - `WaitOutcome::{Exited, ExitedPastDeadline, TimedOut}`；`run_conversion` 在 `wait_with_deadline` 前/中/后及 `join_worker_bounded` 后、`convert_parsed` 在 `command()` 前后与 `parse_product_within_deadline` 解析前后均核对同一绝对截止。
  - `expired_success_is_rejected_before_wait_after_wait_and_after_parse`：实测通过。

### 项 3：断管夹具守卫覆盖
- `sigpipe_after_early_reader_close_leaves_no_residue` 在 `spawn()` 即刻包入 `ChildCleanupGuard`；`wait_and_classify_broken_pipe_with` 保持 `Child` 在守卫内直到确认退出并核 `/proc/{pid}` 消失才 `disarm()`；`try_wait`/`wait` 错误路径先调用 `guard.cleanup_now()` 再 panic。
- `broken_pipe_fixture_cleans_up_before_assert_and_rejects_generic_exit_or_kill`（含注入 `try_wait` `EINVAL` 与 `wait` `EINTR`）：实测通过且 `/proc/{pid}` 确认清除。

---

## 3. 验证矩阵（`RUSTUP_AUTO_INSTALL=0`）

### A. 实测（WSL 原生 Linux `6.18.33.2-microsoft-standard-WSL2 x86_64` + Windows 原生）
| 环境 | 命令 | 退出码 | 结果摘要 |
|---|---|---|---|
| WSL Linux | `cargo fmt -p plugin-xray -- --check` | `0` | 无格式差异 |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --lib` | `0` | `105 passed; 0 failed; 7 ignored`（8.34s） |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --test linux_core` | `0` | `1 passed; 0 failed; 5 ignored`（0.00s） |
| WSL Linux | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-unknown-linux-gnu -- -D warnings` | `0` | 0 warnings |
| Windows 原生 | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-pc-windows-msvc -- -D warnings` | `0` | 0 warnings |
| Windows 原生 | `cargo test --locked --offline -p plugin-xray --lib` | `0` | `73 passed; 0 failed; 6 ignored`（0.02s） |
| Windows Git | `git diff --check 738c148` | `0` | UTF-8 无 BOM + LF |
| Windows Git | `gitleaks.exe git --log-opts="738c148..HEAD" --no-banner -v` | `0` | 1 commit, 30.08 KB, `no leaks found` |
| Windows Git | `gitleaks.exe git --log-opts="33cb824..HEAD" --no-banner -v` | `0` | 2 commits, 75.83 KB, `no leaks found` |
| Windows Git | `gitleaks.exe git --log-opts="60d5e50..HEAD" --no-banner -v` | `0` | 11 commits, 295.05 KB, `no leaks found` |

### B. 交叉检查（WSL 宿主交叉 Clippy）
| 目标 | 命令 | 退出码 | 结果摘要 |
|---|---|---|---|
| `x86_64-pc-windows-msvc` | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-pc-windows-msvc -- -D warnings` | `0` | 0 warnings |
| `aarch64-linux-android` | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target aarch64-linux-android -- -D warnings` | `0` | 0 warnings |

### C. 未测 / 待验项
- **真核 `5+1` 忽略用例**：B1 未批，`contracts/core-lock.json` 未改，维持 `ignored`。
- **`aarch64-apple-darwin`**：本机未安装该目标 core 库，未执行。
- **独立平台复验与 G 复审**：待独立复验与 G 复审；**未合入主干、未结卡、未部署**。
