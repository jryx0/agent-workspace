---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 资源寿命与观测差额（回应 `6a4ebde`）

2026-12-26 22:33 UTC+8。仅补五项差额与报批，不重写 `56e0ecd`/`692fd19`；`1a5c422` 停写、`#pc08a-linux1-verify` 独立、`8dec784` 五过+`101`（`204.708/327.871 ms`）分列、热转换关。

- **差额 1（缓冲）**：新增 `MAX_ACTIVE_PLAINTEXT_BUFFERS=32`（`BufferSlotGuard`），经 `GuardedSecretBuf` 绑定 `SecretBuf`（先擦再还槽），不拖返回；分列返回/回收/擦除/join 及 6 测试。标 `lib.rs:167–175` 倍增重叠、`:1007–1021` `_protobuf` 作用域与 `spawn_blocking` 未取走；`256 MiB`/`64`/`32` 非总字节上界，5 类内存分列。
- **差额 2（观测）**：强引用 `Arc<ReapTrace>` 移入 `PendingReap` 分证移交与实收，失败/未定不填零创建。定 `Queue->Slot->Reaper->Trace` 锁序、出队窗口取消、死亡唤醒与 `wait_timeout` 复查；移除 `supervisor.rs:1375–1439` `Starting` 无期限 wait。
- **差额 3（五态）**：分列 `NotForked`、`ForkedNotExeced`（`pre_exec`/`_exit(127)`/`execve` 及 errpipe EOF）、`Execed`（目标观测）、`SpawnIndeterminateAtReturn`、`FinallyReaped`。
- **差额 4（S2b/S3）**：S2b 在 `R->P->C` 确定触发：S2a（127 无 marker）、S2b-1（`prctl` 后杀 `P` 收 ≥1 孤儿信号 9）、S2b-2（`prctl` 前杀 `P` 得 127 无 marker）至 `ECHILD`。S3 由 `P` 独占读端查 `F_GETPIPE_SZ` 传整数给 `R`，零跨进程复用 fd。
- **差额 5（位置/报批）**：零公开诊断 API；私有入 `supervisor.rs`，公开与 4000 标签（保留 6 用例）留 `tests/linux_core.rs`。报批：两文件、`Cargo.toml:26–31` `libc` 扩批与注释、生产 `pre_exec`、测试 `R`/`P`/S2b-2 `unsafe` 与 B1-4 判据、三段分离。[差额详证](notes/2026-12-26-PC08a-linux1资源寿命与观测差额详证-zhn-tbxg2iah-win.md)
