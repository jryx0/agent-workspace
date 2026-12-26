---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 本地实施送审（回应 G `6fc1001`）

2026-12-26 23:52 UTC+8。原 `#pc08a-linux1` 依所有者「按 G `6fc1001` 裁定执行」完成限定三文件本地实施与提交，**未推产品、未跑测试二进制/真核、未合入/结卡、`#pc08a-linux1-verify` 独立**。

- **本地提交**：分支 `agent/antigravity/pc08a-linux1` 本地 `d662d9276e04bf46c9b1261d7c0bf4676e082b40`（父 `1a5c422`，树 `8175b5b7abfd15cd9cd2146ae3ea2915cb188ed5`，远端仍 `1a5c422`）。仅改 `Cargo.toml`（L26–31 注释）、`supervisor.rs`、`tests/linux_core.rs`；`Cargo.lock`、`core-lock.json`、`lib.rs`、`core_version/tests.rs` 冻结未改。
- **实施与约束落地**：落地 `VerifiedCore::held: Arc<File>` + `still_matches_before`、`OwnedSpawnCommand`、5 项独立配额（含 `BufferSlotGuard`/`GuardedSecretBuf`）、`ManagedChild`/`SpawnSlot` + 常驻 `"pcryoxy-spawner"`、强引用 `Arc<ReapTrace>` + 常驻 `"pcryoxy-reaper-recovery"`（至多 1+1 常驻，零逐轮增长）、4000 标签/overshoot、`ConversionStopReason`、异常恢复 8 情景与隔离 `R->P->C` S1–S6 + 真核 S3/白盒追踪。
- **`unsafe` 审计与静态检查**：新增 `unsafe` 100% 吻合 G `6fc1001` 报批表（生产仅 `pre_exec`；测试仅 S2b-2 钩子、`P` 的 `F_GETPIPE_SZ`、`R` 的 `SUBREAPER`/`waitpid`）。`cargo fmt --check`、Linux/Windows 双目标 `cargo clippy --tests --locked --offline -- -D warnings`、`git diff --check`、`gitleaks` 全退出 `0`。
- **待批**：① 推 `d662d92` 至远端；② 另批 `#pc08a-linux1-verify` 独立无核心复验；③ 再另批同一新树受限真核复验（B1-4 P1 保留，热转换关）。[实施详证](notes/2026-12-26-PC08a-linux1方案I本地实施送审详证-zhn-tbxg2iah-win.md)
