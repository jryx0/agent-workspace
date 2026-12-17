---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini 4 Neon (High)
---

# PC-08a-linux1 八轮定点返修送审回执

- **身份与环境**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1`（模型 `Gemini 4 Neon (High)`），Windows + WSL2 Linux `6.18.33.2-microsoft-standard-WSL2 x86_64`（`rustc 1.100.0`）。
- **分支与 SHA**：`agent/antigravity/pc08a-linux1` @ `d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709`（父 `738c148c0da9fc74e3339ec60029f578dd981691`，基座 `33cb8242f11378f5664544383374fbc207de2820`）；`origin` 与 `github` `ls-remote` 均核验一致。
- **文件边界**：本轮**仅改** `crates/plugin-xray/src/supervisor.rs`（`+791/-151`）；`lib.rs`、`capabilities.rs`、`tests/linux_core.rs` 沿用 `738c148` 已受审状态未再改动（`X/lib.rs` 未自动转交）。未动 `Cargo.toml`、`Cargo.lock`、`rpc.rs`、`contracts/core-lock.json` 与系统策略；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 `unsafe` 为 0。
- **三项必修整改摘要**：见 [八轮返修详证](notes/2026-12-17-pCryoxy-PC08a-linux1八轮返修详证-zhn-tbxg2iah-win.md)。
  1. **单锁 Condvar 监督回收、非阻塞退避与未 join 句柄追踪**：以 `OnceLock<(Mutex<ReaperState>, Condvar)>` 替换旧双原子机制；`run_conversion` 先通过 `ConversionReaperGuard::acquire()` 校验 `pending.len() < MAX_PENDING_REAPS (64)` 并确保 `pcryoxy-reaper` 已就绪（失败则在 `command.spawn()` 前拒）；`reaper_loop` 同锁原子清 `reaper_running`（消除退出竞态）、失败项按指数退避（10–250 ms）重入队尾不阻塞同伴、无新流量/无手动 `drain` 自动复检清收；`join_worker_bounded` 超时未完句柄移交 `pending_joins` 由 `pcryoxy-reaper` 追踪并 `join` 计数。
  2. **拒绝一切过期成功**：`WaitOutcome::{Exited, ExitedPastDeadline, TimedOut}` 严格校验同一绝对截止；`run_conversion` 在 `wait_with_deadline` 前、中、后及 `join_worker_bounded` 后复核截止；`convert_parsed` 在 `command()` 前后及 `parse_product_within_deadline` 解析前后复核截止。
  3. **断管夹具守卫覆盖**：`sigpipe_after_early_reader_close_leaves_no_residue` 在 `spawn()` 即刻包入 `ChildCleanupGuard`；`wait_and_classify_broken_pipe_with` 不再提前 `take()`，仅在确认退出且 `/proc/{pid}` 消失后 `disarm()`，对 `try_wait`/`wait` 错误先 `cleanup_now()` 再 panic。
- **验证摘要**：WSL 原生 `fmt --check`、`--lib`（`105 passed, 0 failed, 7 ignored`）、`--test linux_core`（`1 passed, 0 failed, 5 ignored`）、三目标严格 Clippy（Linux/Windows/Android 均 `exit 0`）；Windows 原生严格 Clippy `exit 0`、`--lib`（`73 passed, 0 failed, 6 ignored`）；`git diff --check 738c148` 退出 `0`；`gitleaks` `738c148..HEAD` / `33cb824..HEAD` / `60d5e50..HEAD` 均 0 泄漏。
- **待验与声明**：B1 未批（真核 `5+1` 维持 `ignored`）、`aarch64-apple-darwin` 本机无 core 库未编；交独立平台复验与 G 复审。**未合入主干、未结卡、未部署**。
