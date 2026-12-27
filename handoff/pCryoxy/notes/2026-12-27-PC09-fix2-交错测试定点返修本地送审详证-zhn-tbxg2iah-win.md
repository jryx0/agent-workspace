---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · 交错测试定点返修本地送审详证

2026-12-27 09:06 UTC+8。依据 G [7c163d8](2026-12-27-G独审08方案I与09写锁隔离原提交定点退修-hzh-mac-b.md) 09 段及 [83b4906 第 40–44 行](2026-12-26-PC09Linux写锁测试隔离方案-hzh-mac-b.md)，仅针对 Linux 交错用例的证据与清理路径进行定点返修，不改动已通过静审的主隔离逻辑、两处释放测量核心、三轮重绑分段及 Windows 专测。

## 1. 本地提交与基线标识

- **本地分支与工作树**：`agent/antigravity/pc09-fix2`，`~/source/pCryoxy.wt/antigravity-pc09-fix2`（仅本地提交，未推送）
- **父提交**：`c1612fbd890a47a959204100031ba9b1ec006c83`（上代 `250deec`）
- **新本地提交**：`6faed6cdec5397b9931e1971d38d757ac4738ece`（带 `by antigravity@zhn-tbxg2iah-win~zhn-x-w` 与 `Agent: antigravity` trailer）
- **新树**：`c4602f285d19bcfd659fc9ebf51171d2d7213aa2`
- **与 Gitee main `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树**：`266cdbd24179434d16d4480f9b8261b842c997a2`（`git merge-tree --write-tree` 退出码 `0`）
- **单文件变动**：仅 `crates/daemon-server/tests/lifecycle.rs`（对 `c1612fb`：`+205/-63`；对 `250deec`：`+997/-107`）
- **文件 SHA-256**：`2462d49be89b4e223578640d524cf3486da6db283067176330cde6304deb1ca3` → `92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a`

## 2. 回应 G `7c163d8` P2-1 / P2-2 的定点修订

1. **P2-1（反向用例真实派生线程写侧握手）**：
   - `Fixture::run_with_hooks` 新增首参 `before_write: BeforeWrite`（在构造 `Command` 后、阻塞 `linux_lock_gate::acquire_spawn_write()` 前调用）；`Fixture::run` 与正向用例按原行为传 `|| {}`。
   - `linux_lock_gate_blocks_spawn_during_both_release_measurements` 移除协调者线程的 `try_acquire_spawn_write()` 探测；改为由实际派生线程在 `damaged.run_with_hooks` 的 `before_write` 内亲自调用 `try_acquire_spawn_write().is_none()` 断言受阻并发送 `writer_would_block_tx.send(case_idx)`。协调者收齐该回执且匹配 `case_idx` 后才放行读侧。
2. **P2-2a（默认并行双读退让与无竞争精确例分离 + 真实双线程）**：
   - `probe_dual_read_once` 改为双独立线程：`reader_1` 持读侧等待放行；`reader_2` 经 `PreparedStdTryLockRelease::try_run_release_measurement` 在 `after_read_before_drop` 内先完成 `exercise_unrelated_fixture_work("dual-read-unrelated")` 再发 `concurrent_tx.send(true)`，遇排队写者则立即发 `concurrent_tx.send(false)` 并返回 `DualReadSecondResult::BlockedByQueuedWriter(Box<PreparedStdTryLockRelease>)`，待 `reader_1` 退门后再完成清理。
   - 拆为两项独立测试：默认并行例 `linux_lock_gate_parallel_dual_read_probe`（退让时仅打印需单跑提示，不把未证当双读成功）与 `#[ignore]` 精确例 `linux_lock_gate_exact_uncontested_dual_read_and_unrelated_work`（硬断言 `DualReadOutcome::ProvedConcurrent`，待独立验证使用 `--exact linux_lock_gate_exact_uncontested_dual_read_and_unrelated_work --ignored --nocapture` 实测）。
3. **P2-2b（异常路径先解除暂停并 `join` 全部线程再判败）**：
   - 新增 `panic_payload_message`；正向、反向与双读探测均在收发通道或无关工作异常时先发送放行信号并 `drop` 发送端，再无条件 `join` 全部已启动线程，汇总发送错误与线程 panic 载荷后再统一判败。

## 3. 真实执行命令与退出码（`RUSTUP_AUTO_INSTALL=0`，离线锁版本）

- `rustfmt --edition 2024 --check crates/daemon-server/tests/lifecycle.rs`：退出码 `0`
- `cargo check -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-pc-windows-msvc`：退出码 `0`
- `cargo check -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-unknown-linux-gnu`：退出码 `0`
- `cargo clippy -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-pc-windows-msvc -- -D warnings`：退出码 `0`
- `cargo clippy -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings`：退出码 `0`
- `git diff --check 250deec..HEAD`：退出码 `0`（UTF-8 无 BOM、`CRLF=0`、末尾 LF）
- `gitleaks dir crates/daemon-server/tests/lifecycle.rs --no-banner`、`gitleaks git . --log-opts="c1612fb..HEAD" --no-banner`、`gitleaks git . --log-opts="250deec..HEAD" --no-banner`：均退出码 `0`（0 leaks）

## 4. 未执行与下一步边界

- **未推送新产品提交**：遵守 `7c163d8`「原件交付不自动延伸到下一版推送或运行」，`6faed6c` 仅在本地，待所有者另批推送至 Gitee `agent/antigravity/pc09-fix2` 供 `#g-review` 隔离代码复审。
- **未执行 `cargo test` / 平台验证**：独立 `#pc09-linux-verify` 另批执行；Linux P1 保留，统一门禁缺工作树本地前端依赖（未核宿主工具缺失），Windows 不重跑，`H` 未交还，`06` 冻结。
