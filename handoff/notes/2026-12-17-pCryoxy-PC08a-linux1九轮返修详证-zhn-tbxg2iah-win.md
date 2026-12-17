---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 第九轮返修详证

依据 [G 第八轮复审](../2026-12-17-pCryoxy-G复审09三版与08八轮及06原生回执-hzh-mac-b.md)（`6f29d7a`）第九轮限修要求，从 `d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709` 原会话接续完成定点返修。

## 1. 交付对象与硬边界核对

- **分支与提交**：`agent/antigravity/pc08a-linux1` @ `144764339b94685a41084f77d4f1480bc012fd1f`
- **父提交**：`d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709`（基座 `33cb8242f11378f5664544383374fbc207de2820`）
- **树摘要**：`101142db2928fc2e0adadf1cedcf36472d728752`
- **双远端核验**：`origin`（Gitee）与 `github` `git ls-remote` 均为 `144764339b94685a41084f77d4f1480bc012fd1f`
- **改动文件清单**：`git diff --stat d3ea196` 仅 `crates/plugin-xray/src/supervisor.rs | 889 +++++++++++++++++++++++++++++++----`（`+810/-79`）
- **冻结与禁改项核对**：`lib.rs`、`capabilities.rs`、`rpc.rs`、`tests/linux_core.rs`、`Cargo.toml`、`Cargo.lock`、`contracts/core-lock.json`、系统 `sysctl`/策略零改动；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd` 第 271/278/285/295 行），测试 0 `unsafe`。

## 2. 定点修复实现要点

1. **P1 启动状态提前发布（三态受控握手 + 代次校验）**
   - `ReaperState` 使用 `ReaperStatus::{Stopped, Starting, Running}` 与单调递增 `reaper_gen`。
   - `ConversionReaperGuard::acquire(deadline)` 遇 `Starting` 在 `Condvar` 上按调用剩余截止限时等待；遇 `Stopped` 先在锁内预留 `active_conversions += 1`、`reserved_children += 1`、递增 `reaper_gen` 并置 `Starting`，锁外启动线程后再次加锁核对 `status == Starting && reaper_gen == my_gen` 方可发布 `Running`，失败则回滚状态并唤醒等待者；取得许可后在 `run_conversion` 中对 `deadline` 及 `command.spawn()` 前再次复核。
   - `park_for_reap_guarded` 与 `park_worker_join` 共用 `ensure_reaper_running_for_parked`，同样遵守 `Stopped -> Starting -> Running` 握手。
   - `reaper_loop(my_gen)` 带 `ReaperExitGuard(my_gen)`，任何退出路径均在匹配当前 `reaper_gen` 时将 `status` 恢复为 `Stopped` 并 `notify_all()`。

2. **P1 非阻塞回收循环与精确退避更正**
   - 删除 `wait_child`（消除 `reaper_loop` 内阻塞 `child.wait()`），改为非阻塞 `kill_child` + `reaper_try_wait_child`（内部仅调用非阻塞 `child.try_wait()`，未退出或故障立即回入队尾并记录退避）。
   - 更正退避曲线文档与实测：`reaper_backoff(attempts)` 在 `attempts` 自增前调用，第 0～5 次实际间隔为 `10, 20, 40, 80, 160, 160 ms`（修正第八轮回执中 `20, 40, 80, 160, 160 ms` 的表述误差）。

3. **P1 容量预留（准入 + 排队 + 在途轮询）**
   - `ReaperState::outstanding_children()` 统计 `reserved_children + pending.len() + in_flight_reaps`，`ConversionReaperGuard::acquire` 与 `MAX_PENDING_REAPS`（64）比对时计入全部三项。
   - 准入时预留 `reserved_children += 1`；若通过 `reap_with_guard` 移交 `PendingReap`，在同一把锁内原子转交（`reserved_children -= 1`、`pending.push_back`、`slot_handed_off = true`）；出队轮询时先 `in_flight_reaps += 1`，仅在 `reaper_try_wait_child` 确认退出（`Ok(Some(_))` 或 `ECHILD`）并减 `in_flight_reaps` 后才真正归还容量并 `notify_all()`。

## 3. 实测与交叉检查结果（均为本轮 `1447643` 实跑）

### 3.1 WSL Linux 实测（`rustc 1.100.0`，`RUSTUP_AUTO_INSTALL=0`）
- `cargo fmt -p plugin-xray -- --check`：退出 0。
- 新增 3 项确定性屏障回归测试（`--exact --nocapture`）：
  - `supervisor::tests::reaper_startup_failure_blocks_concurrent_conversion_and_leaves_no_orphan`：通过（`ROUND9_STARTUP_RACE ok pending=0 joins=0 outstanding=0 active=0 in_flight=0 stopped=true`），覆盖 `Starting` 阻塞并发、spawn 失败双拒零子进程无新流量归零、并发截止超时及 `park_worker_join` 在 `Starting` 失败后自举接管。
  - `supervisor::tests::reaper_delayed_child_does_not_block_peer_child_or_worker_join_and_recovers_without_new_traffic`：通过（`ROUND9_NONBLOCKING_REAP ok schedule=[10, 20, 40, 80, 160, 160] pending=0 joins=0 outstanding=0 in_flight=0 stopped=true`），覆盖迟滞子进程下同批 40 ms 子进程与工作句柄即时完成，清除迟滞后零新流量自动收清归零。
  - `supervisor::tests::reaper_capacity_reserves_admitted_and_in_flight_entries_strictly_at_cap`：通过（`ROUND9_CAPACITY_CAP ok cap=64 pending=0 joins=0 outstanding=0 in_flight=0 stopped=true`），覆盖 64 守卫上限、63 积压双并发屏障严格放 1 拒 1、以及 63 积压 + 1 在途轮询（`in_flight_reaps=1`）期间拒绝新准入，完成后恢复成功与全零归位。
- `cargo test --locked --offline -p plugin-xray --lib`：`108 passed; 0 failed; 7 ignored`（退出 0）。
- `cargo test --locked --offline -p plugin-xray --test linux_core`：`1 passed; 0 failed; 5 ignored`（退出 0）。
- 严格 Clippy（`-D warnings`）：
  - 默认目标 `x86_64-unknown-linux-gnu`：退出 0。
  - 交叉检查 `x86_64-pc-windows-msvc`：退出 0。
  - 交叉检查 `aarch64-linux-android`：退出 0。

### 3.2 Windows 原生实测（`RUSTUP_AUTO_INSTALL=0`）
- `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps -- -D warnings`：退出 0。
- `cargo test --locked --offline -p plugin-xray --lib`：`73 passed; 0 failed; 6 ignored`（退出 0）。

### 3.3 卫生与密钥扫描
- `git diff --check d3ea196`：退出 0；`file crates/plugin-xray/src/supervisor.rs`：`UTF-8 text`（无 BOM、LF）。
- `gitleaks` 区间扫描：`d3ea196..HEAD`（1 提交）、`33cb824..HEAD`（3 提交）、`60d5e50..HEAD`（12 提交）均 `no leaks found`。

## 4. 待验项（未在本轮覆盖，不代签）

- B1 仍未批，`contracts/core-lock.json` 未解锁，真核 5+1 用例保持 `#[ignore]`。
- 生产更新、重放路径及独立 Linux 原生真机复验。
- Mac `aarch64-apple-darwin` 目标（本机无 macOS core 库未编译）。
- 本轮未合入 `main`、未结卡 `done`、未部署。