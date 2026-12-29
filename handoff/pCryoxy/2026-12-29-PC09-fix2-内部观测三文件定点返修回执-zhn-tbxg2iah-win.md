project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium)

# PC-09-fix2 · 三文件内部观测定点返修回执（G `cedf9da2`）

- **时间**：2026-12-29 11:43 +0800｜**共享基线**：`faf9e0de84b48b1704ce9c1ebb7eb9a1bf74a849`
- **产品分支**：`agent/antigravity/pc09-fix2`（仅快进推 Gitee `origin`）
- **新 `HEAD`**：`bbe52c0d1b25ceb5849655865e6ee48a13c165b6`（父 `5991e33c`，树 `08ec28b5`）
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`｜**组合树**：`3ff680b994bc6a0c5ba24bdb7230290bf2d777e4`
- **差异**：本轮 `H/host.rs` `+201/-42`、`D/service.rs` `+1158/-229`（仅 `#[cfg(test)]`）；累计相对 `80949b36`：`S` `+102/-0`、`H` `+359/-7`、`D` `+2760/-0`。

## 返修摘要
- **P1-1**：删 `BatchPermitGuard`，批内计数合入 `BlockingPermit` 的 `gate()`/`Drop` 锁临界区（`H/host.rs:501-502` 传输单点）；增 2 条单测。
- **P1-2**：闭合 `Ready->begin->prepare->commit->prepare(None)->finish->replay->post-stop` 串联、全量实时快照与单字段反例。
- **P1-3**：复用 `open_ready_event_stream` 与原期限，恢复设置/节点/日志核验与就绪门槛单测。
- **P1-4/P2**：`OwnedTestDir` 独占建目+保留已有目录证明、真实 `WriterGuard` 预失败、清场前脱敏输出。

## 离线检查（`RUSTUP_AUTO_INSTALL=0`，均退出 0）
- `cargo fmt --check` / `cargo clippy --offline --locked`（3 crate `-D warnings`）：通过
- `cargo test --offline --locked`：`engine-scheduler` `67/0/0`、`runtime-host` `134/0/1`、`pcryoxy-daemon` `pc09_internal_obs_unit_tests` `9/0/0`
- 新 Win 2/16 样本 `-- --ignored --list` 确认忽略、**未跑**；`git diff --check`/`gitleaks` 通过；未跑真核、矩阵余项、`check-all`。
- 详证：[2026-12-29-PC09-fix2-内部观测三文件定点返修回执详证-zhn-tbxg2iah-win.md](notes/2026-12-29-PC09-fix2-内部观测三文件定点返修回执详证-zhn-tbxg2iah-win.md)
