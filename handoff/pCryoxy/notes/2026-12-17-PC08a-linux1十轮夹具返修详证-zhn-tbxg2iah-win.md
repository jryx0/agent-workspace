---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 第十轮仅修测试夹具详证

依据 [G 复审 `f0ed605`](../2026-12-17-G复审08原生回执与09五版-hzh-mac-b.md) 及[第九轮原生复验 `67b773f`](2026-12-17-pCryoxy-PC08a-linux1九轮原生Linux独立复验详证-zhn-tbxg2iah-win.md)，从 `144764339b94685a41084f77d4f1480bc012fd1f` 原实施会话接续完成第十轮内联测试夹具定点返修。

## 1. 交付对象与零生产改动审计

- **分支与提交**：`agent/antigravity/pc08a-linux1` @ `1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b`
- **父提交**：`144764339b94685a41084f77d4f1480bc012fd1f`（基座 `33cb8242f11378f5664544383374fbc207de2820`）
- **树摘要**：`1d323e92989e07cff61d3b1f3cf204c5b79014ce`
- **`supervisor.rs` SHA-256**：`e638f47882ff997493cd4e89762c9f756d4898168510a64dd705cde56e6eac82`
- **双远端核验**：`origin`（Gitee）与 `github` `git ls-remote` 均为 `1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b`
- **改动文件与 Hunk 核对**：`git diff --stat 1447643` 仅 `crates/plugin-xray/src/supervisor.rs`（`+157/-38`）。逐 hunk 核对 `git diff -U0 1447643`，全部变更均位于 `#[cfg(all(test, target_os = "linux", target_arch = "x86_64"))]`（`reaper_snapshot_for` 测试辅助及 `mod tests`）；生产代码、错误处理、时限、封印、容量逻辑、`controlled()` 全局辅助、`lib.rs`、`capabilities.rs`、`rpc.rs`、`tests/linux_core.rs`、`Cargo.toml`、`Cargo.lock`、`contracts/core-lock.json` 与系统策略均零改动；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 0 `unsafe`。

## 2. 第十轮夹具修复明细

1. **失败 1 修复（成功/非阻塞夹具显式消费 stdin）**
   - 保留原 `line 3517`（现 `L3578`，`a_child_ignoring_its_input_is_refused_even_on_exit_zero`）不读 4 MiB 输入以故意触发 `EPIPE` / `InvalidConfig`。
   - 保留 `controlled()` 全局实现不变。
   - 在以下 8 处成功/空输出/超期夹具子命令前显式加入 `cat >/dev/null;`：
     - `exit_zero_with_empty_output_is_refused`（确保命中空输出拒绝而非写端 `BrokenPipe` 抢先退出）
     - `exit_zero_with_junk_output_is_transported_for_the_caller_to_refuse`
     - `conversion_failures_and_junk_never_open_global_capabilities`（并发迟到成功用例）
     - `repeated_timeouts_return_to_the_pre_request_baseline`（恢复后 `ok`）
     - `timeouts_with_live_pipe_holders_still_serve_and_recover`（持管期间 `fresh`）
     - `a_sustained_holder_still_admits_and_recovers_later`（`quick` 与 `again`）
     - `expired_success_is_rejected_before_wait_after_wait_and_after_parse`（确保经 `ReadOutcome::Done` 进入 `PAUSE_BEFORE_WAIT_MS` 超期拒绝）

2. **失败 2 修复（同锁一致快照 + 目标 PID + 在途轮询屏障）**
   - 在 `#[cfg(all(test, target_os = "linux", target_arch = "x86_64"))]` 内新增 `ReaperSnapshot` 与 `reaper_snapshot_for(target_pid: Option<u32>) -> ReaperSnapshot`，一次加锁读取 `pending.len()`、`in_flight_reaps`、`reserved_children`、`pending_joins.len()`、`in_flight_joins`、`active_conversions`、`joined_workers`、`status == Stopped` 及 `target_pid` 是否仍在 `pending`。
   - 审查并更新对应断言（禁止两次加锁相加、禁止用非目标 `reserved_children` 充数）：
     - `reap_retains_responsibility_across_kill_try_wait_spawn_and_wait_failures`：第 1 段保留 `REAPER_SPAWN_FAULT` 下队列断言（`pending_reaps=1, pid_in_pending=true, in_flight_reaps=0, reserved_children=0, is_stopped=true`）；第 2 段同锁验证 `managed_reaps() == 2`、`reserved_children == 0` 且两子进程均在 `/proc` 存活，清故障后全零归位。
     - `reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers`：在 B 退出后同锁核验 A（`managed_reaps() == 1, reserved_children == 0, /proc/{pa}` 存活），并使用 `set_reaper_in_poll_hook` + `Barrier(2)` 确定性停在 A 轮询窗口，同锁实测 `pending_reaps=0, in_flight_reaps=1, managed_reaps=1, reserved_children=0, outstanding_children=1`；释放屏障、清故障后零新流量自动清零。C 故障段亦改同锁快照核验与归零。
     - `join_worker_bounded_tracks_and_joins_unfinished_handle_after_deadline`：同锁核验 `pending_joins + in_flight_joins == 1` 与完成后归零。
     - `reaper_delayed_child_does_not_block_peer_child_or_worker_join_and_recovers_without_new_traffic`：循环及中间断言改用同锁 `reaper_snapshot_for(Some(pa))` 核验 `managed_reaps() == 1`、`pb` 消失、工作句柄完成及清故障后全零归位。

## 3. 本机自测与交叉检查（均在 `1ddd5c9` 实跑）

- **WSL Linux**（`rustc 1.100.0`，`RUSTUP_AUTO_INSTALL=0`）：
  - `cargo fmt -p plugin-xray -- --check`：退出 0；`file crates/plugin-xray/src/supervisor.rs`：`UTF-8 text`（LF）。
  - `cargo test --locked --offline -p plugin-xray --lib`（连续多轮实测含全量）：`108 passed; 0 failed; 7 ignored`（退出 0）。
  - 原两失败项单跑（`--nocapture`）：
    - `a_sustained_holder_still_admits_and_recovers_later`：`1 passed; 0 failed`（`4.02s`）。
    - `reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers`：`1 passed; 0 failed`（`0.18s`）。
  - 第九轮 3 项确定性屏障回归均通过且全零归位（`ROUND9_STARTUP_RACE`、`ROUND9_NONBLOCKING_REAP schedule=[10, 20, 40, 80, 160, 160]`、`ROUND9_CAPACITY_CAP cap=64`）。
  - `cargo test --locked --offline -p plugin-xray --test linux_core`：`1 passed; 0 failed; 5 ignored`（退出 0）。
  - 严格 Clippy（`-D warnings`）：`x86_64-unknown-linux-gnu`、`x86_64-pc-windows-msvc`、`aarch64-linux-android` 三目标均退出 0。
- **Windows 原生**：严格 Clippy 退出 0；`cargo test --locked --offline -p plugin-xray --lib`：`73 passed; 0 failed; 6 ignored`。
- **卫生与密钥扫描**：`git diff --check 1447643` 退出 0；`gitleaks` 扫描 `1447643..HEAD`（1 提交）、`33cb824..HEAD`（4 提交）、`60d5e50..HEAD`（13 提交）均 `no leaks found`。

## 4. 交接与待验边界（不代签）

- 新冻结候选 `1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b` 交回独立原生 Linux x86_64 复验方（`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify`）重跑原生全量、两失败项确定性复验及屏障回归，最终由 G 复审。
- B1 仍未批（静态忽略：库 7 项、`linux_core` 5 项），生产更新、重放、组合树门禁及 Mac `aarch64-apple-darwin`（本机无 macOS core 库未编）待验。未合入、结卡或部署。