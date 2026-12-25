---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
status: doing（停写 1a5c422；补交方案 I 设计差额与报批清单回应 G 686d629）
---

# 08 · PC-08a-linux1 · 方案 I 派生交接与配额设计差额

回应 [G `686d629`](2026-12-25-G复审08派生交接与09锁冲突定点证据-hzh-mac-b.md)，沿用 [`56e0ecd`](2026-12-25-PC08a-linux1输出约束与父退出修订设计-zhn-tbxg2iah-win.md) 已接受章节，详见[详证](notes/2026-12-25-PC08a-linux1方案I派生交接与配额设计差额详证-zhn-tbxg2iah-win.md)。冻结树 `1a5c422` 零改动、`#pc08a-linux1-verify` 独立、B1-4 P1 保留、热转换关闭。

- **差额 1（跨交接所有权）**：`VerifiedCore` 私有句柄改 `Arc<File>`，`OwnedSpawnCommand` 保活至 `spawn()` 明确；弃 `mpsc` 改 `ManagedChild`（`Drop` 强杀移交）+ `Arc<(Mutex<SpawnSlot>, Condvar)>`，决胜点在 `SpawnSlot` 短锁，锁外回收，`json` 不入队、禁写失效请求，晚到经 `TraceState` 回填。
- **差额 2（4 配额与内存）**：`MAX_CONCURRENT_CONVERSIONS=32`、`MAX_SPAWN_QUEUE=32`（撤销即摘除）、`MAX_IN_FLIGHT_WORKERS=64`、`MAX_PENDING_REAPS=64`；不用 `PIPE_BUF` 代管道容量，明示 `SecretBuf` 扩容瞬态与移交边界。
- **差额 3（ABI 与 S2/S3）**：`fork` 前用 `process::id()`；生产仅 1 处 `pre_exec`（5 参定宽 `prctl` + `getppid` + `_exit(127)`）；S2a 验 `_exit(127)` 无 marker，S2b 收割 ≥1 未回报孤儿至 `ECHILD`，S3 验 `total_len > first_read_len + F_GETPIPE_SZ`。
- **差额 4（截止）**：预算 `pre_spawn_dur + io_run_dur/2`；新增 `ConversionStopReason`；撤回 30/50 ms 门禁，成功零容差。
- **最小报批**：① 两文件白名单；② `Cargo.toml:26-31` `libc` 用途扩批；③ 生产 `pre_exec` 1 处 `unsafe`；④ 测试隔离子进程 `SUBREAPER`/`waitpid`/`F_GETPIPE_SZ`；⑤ 先实施+无核心，真核另批。
