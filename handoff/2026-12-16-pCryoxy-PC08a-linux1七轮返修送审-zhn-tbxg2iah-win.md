---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini 4 Neon (High)
---

# PC-08a-linux1 七轮定点返修送审回执

- **身份与环境**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1`（模型 `Gemini 4 Neon (High)`），Windows + WSL2 Linux `6.18.33.2-microsoft-standard-WSL2 x86_64`（`rustc 1.100.0`）。
- **分支与 SHA**：`agent/antigravity/pc08a-linux1` @ `738c148c0da9fc74e3339ec60029f578dd981691`（父 `33cb8242f11378f5664544383374fbc207de2820`）；`origin` 与 `github` `ls-remote` 均核验一致。
- **文件边界（4 文件，零越界）**：`crates/plugin-xray/src/{supervisor,lib,capabilities}.rs`、`crates/plugin-xray/tests/linux_core.rs`（`+1124/-927`）。未动 `Cargo.toml`、`Cargo.lock`、`rpc.rs`、`contracts/core-lock.json` 与系统策略；`X/lib.rs` 仅删 `invalidate_conversion_record()` 及其 5 处调用，保留单趟 `convert_parsed`。
- **四项整改摘要**：见 [七轮返修详证](notes/2026-12-16-pCryoxy-PC08a-linux1七轮返修详证-zhn-tbxg2iah-win.md)。
  1. **持管回收与职责不丢**：以已锁 `tokio::net::unix::pipe` + `poll_fn` 实现可取消非阻塞读写线程与有界 `join`；`reap` 失败转入 `PENDING_REAPS`（`kill`/`try_wait`/`spawn`/`wait` 四故障均保留句柄并可清收）。`3 × 100 ms` 遇 `3.7 s` 持管者修后全部 `100–102 ms` 返回，持管者仍存活时 `IN_FLIGHT=0`、直接子进程已收、新请求 `Ok`。
  2. **能力与晚到**：删除未用全局记录 `LINUX_CORE_VERIFIED`，`convert_parsed` 单趟解析，全局 `capabilities()` 在 Linux x64 保持关闭。
  3. **夹具**：`tests/linux_core.rs` `Ok` 分支补 `elapsed <= budget`；`sigpipe_after_early_reader_close_leaves_no_residue` 引入 `ChildCleanupGuard` 与 `BrokenPipeExit` 先回收后判据，拒收普通非零与 `SIGKILL`。
  4. **B5 证据与零测试 `unsafe`**：4 处审计 `unsafe` 收敛至 `mod sealed_memfd`，测试 `unsafe` 归零；补 ELF 运行中拒写/拒截断、无 `MFD_ALLOW_SEALING` 封印失败拒退回与 `MFD_NOEXEC_SEAL` `EACCES` 测试。
- **验证摘要**：WSL 原生 `fmt`/`--lib`（`100 passed, 0 failed, 7 ignored`）/`--test linux_core`（`1 passed, 0 failed, 5 ignored`）/三目标严格 Clippy（Linux/Windows/Android 均 `exit 0`）；Windows 原生严格 Clippy `exit 0`、`--lib`（`73 passed, 0 failed, 6 ignored`）；`gitleaks` `33cb824..HEAD` 与 `60d5e50..HEAD` 均 0 泄漏。
- **待验与声明**：B1 未批（真核 `5+1` 保持 `ignored`）、`aarch64-apple-darwin` 本机无 core 库未编；待独立平台复验与 G 终审。**未合入主干、未结卡、未部署**。
