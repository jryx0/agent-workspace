---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 第十一轮仅修回收测试同步详证

依据 [G 复审 `bf1e5f3`](../2026-12-17-G复审08十轮与09交还-hzh-mac-b.md)，从 `1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b` 原实施会话接续完成第十一轮测试同步与有界握手返修。

## 1. 交付对象与零生产改动审计

- **分支与提交**：`agent/antigravity/pc08a-linux1` @ `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- **父提交**：`1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b`（基座 `33cb8242f11378f5664544383374fbc207de2820`）
- **树摘要**：`eac3488ae23aa71ff7d527cea8a39a824a8a96a7`
- **`supervisor.rs` SHA-256**：`bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0`
- **双远端核验**：`origin`（Gitee）与 `github` `git ls-remote` 均为 `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- **改动边界**：`git diff --stat 1ddd5c9` 仅 `crates/plugin-xray/src/supervisor.rs`（`+426/-62`）；非测试行为、`ReaperState`、`ReaperStatus`、`reaper_loop` 控制流、`controlled()`、原第 3578 行 4 MiB EPIPE 反例、冻结文件、依赖/锁及系统策略均未变；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 0 `unsafe`。

## 2. 第十一轮修复明细

1. **同锁收尾收敛等待 (`wait_for_peer_reaped_and_target_sole_managed`)**
   - 在 `#[cfg(all(test, target_os = "linux", target_arch = "x86_64"))]` 内新增 `wait_for_peer_reaped_and_target_sole_managed(target_pid, peer_pid, expected_joined_workers, bound)`：在 2 s 上界内先核对对端 `/proc/{peer_pid}` 已消失，再取单锁 `reaper_snapshot_for(Some(target_pid))` 校验目标存活、`managed_reaps() == 1`、`reserved_children == 0`、`pid_in_pending || in_flight_reaps == 1`（及期望工作句柄完成且 `pending_joins == 0 && in_flight_joins == 0`），避免因 `try_wait` 返回与锁内 `in_flight_reaps -= 1` 之间的时隙产生 `managed_reaps() == 2` 误报，同时绝不在目标故障期间调用 `wait_reaper_idle`。
   - 替换 `reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers` 与 `reaper_delayed_child_does_not_block_peer_child_or_worker_join_and_recovers_without_new_traffic` 中的旧等待循环，并保留精确 `== 1` 断言。

2. **有界、unwind-safe 门控 (`BoundedPauseGate` + `GateReleaseGuard`)**
   - 新增基于 `Mutex<(bool, bool)> + Condvar::wait_timeout` 的 `BoundedPauseGate` 与 `Drop` 自动释放守卫 `GateReleaseGuard`。
   - 将 `reaper_recovers_after_wait_and_kill_faults...`、`reaper_capacity_reserves_admitted_and_in_flight_entries_strictly_at_cap` 的 `set_reaper_in_poll_hook` 无超时 `Barrier` 改为 `BoundedPauseGate` + `GateReleaseGuard`，在断言前显式 `release()`。
   - 将 `join_worker_bounded_tracks_and_joins_unfinished_handle_after_deadline` 的 `sleep(60 ms)` 存活估算改为 `BoundedPauseGate` 可控释放，保留 `elapsed < 50 ms`、`pending_joins + in_flight_joins == 1` 与最终 `joined_workers == before + 1` 归零断言。

3. **新增收尾交错与非死锁回归 (`reaper_sync_waits_for_post_reap_accounting_without_false_failure_or_deadlock`)**
   - 借助 `#[cfg(test)]` 私有钩子 `REAP_AFTER_SUCCESS_PID` + `REAPER_AFTER_REAP_HOOK`（位于 `reaper_try_wait_child` 成功分支），在 `/proc/{pb}` 已消失但 `in_flight_reaps` 尚未减一的窗口暂停回收线程，复现 `mid.managed_reaps() == 2` 并证明：
     - **Case 1（A 等待故障 + B 收尾暂停）**：`wait_for_peer_reaped_and_target_sole_managed` 持续等待而非误报，释放后收敛为 `1`，清故障零新流量归零。
     - **Case 2（A 迟滞 + 已完成 join + B 收尾暂停）**：同上在 `joined_workers == before_joins + 1` 满足下等待并在释放后收敛为 `1`，清故障零新流量归零。
     - **Case 3（超时与 unwind 守卫）**：`enter_and_wait(30 ms)` 超时返回 `false`（`< 500 ms`），`GateReleaseGuard` 提前 `drop` 立即唤醒返回 `true`（`< 500 ms`），无卡死。

## 3. 本机自测与交叉检查（均在 `c7e39d1` 实跑）

- **WSL Linux**（`rustc 1.100.0`，`RUSTUP_AUTO_INSTALL=0`）：
  - `cargo fmt -p plugin-xray -- --check`：退出 0；`file crates/plugin-xray/src/supervisor.rs`：`UTF-8 text`（LF）。
  - `cargo test --locked --offline -p plugin-xray --lib`：`109 passed; 0 failed; 7 ignored`（退出 0）。
  - `cargo test --locked --offline -p plugin-xray --test linux_core`：`1 passed; 0 failed; 5 ignored`（退出 0）。
  - 严格 Clippy（`-D warnings`）：`x86_64-unknown-linux-gnu`、`x86_64-pc-windows-msvc`、`aarch64-linux-android` 三目标均退出 0。
- **Windows 原生**：严格 Clippy 退出 0；`cargo test --locked --offline -p plugin-xray --lib`：`73 passed; 0 failed; 6 ignored`。
- **卫生与密钥扫描**：`git diff --check 1ddd5c9` 退出 0；`gitleaks` 扫描 `1ddd5c9..HEAD`（1 提交）、`33cb824..HEAD`（5 提交）、`60d5e50..HEAD`（14 提交）均 `no leaks found`。

## 4. 交接与待验边界（不代签）

- 新冻结候选 `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d` 交独立原生 Linux x86_64 复验方（`#pc08a-linux1-verify`）一次性重跑原生库与集成、原两失败项与本次交错回归、三项屏障、封印及残留复验，最终交 G 终审。
- B1 仍未批（静态忽略：库 7 项、`linux_core` 5 项），生产更新、重放、组合树门禁及 Mac `aarch64-apple-darwin`（本机无 macOS core 库未编）待验。未合入、结卡或部署。