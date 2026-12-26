---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 异常恢复状态转移表（回应 G `0fefa6c`）

2026-12-26 23:20 UTC+8。原 `#pc08a-linux1` 仅补异常重启失败后回收状态转移表，不重写已采纳部分。`1a5c422` 冻结停写，`#pc08a-linux1-verify` 独立，热转换关闭，B1-4 P1 保留；零新增 `unsafe`/依赖，报批 5 项不变。

- **独立恢复推进者**：新增进程级安全常驻驱动 `"pcryoxy-reaper-recovery"`（`RecoveryDriverState: NotStarted|Starting|Running`，空闲 `cvar.wait` 零 CPU，不占 64 名额）。`acquire` 第 0 步须 `Running` 否则 fail-closed 零创建。
- **状态转移核心**：`Starting` 期间 `Drop`/移交 O(1) 入队并 `notify_all`（零等待/零重拉）；`Starting` 启动失败且 `has_backlog()` 转 `RecoveryBackoff`（指数退避 `10..160 ms`），由 `"pcryoxy-reaper-recovery"` 在**无新流量**下重启排空 `pending`/`pending_joins`（含 `kill` 曾失败项）至 `Stopped`；`outstanding >= 64` 新 `acquire` 直接拒绝，绝不放行第 65 个子进程。
- **不可达与范围区分**：证明生产 `(recovery_driver != Running && has_backlog())` 不可达；严格区分①存活进程线程创建失败（`RecoveryBackoff` 适用）、② test/unwind 构建线程展开（不作 release 保证）、③ `profile.release` `panic = "abort"`（仅靠 `PR_SET_PDEATHSIG(SIGKILL)` + S1–S6）。
- **验证矩阵与口径确认**：列明 1/63/64（100 次全拒）/仅 join/`kill`+启动双故障/`Starting` 末次移交/unwind panic/正常启动失败 8 项测试；确认 `lib.rs:1020`、`linux_core.rs` 6 起始行、`--locked --offline`、`ECHILD` 与 S2b-2 写端、`8dec784` `204.708/327.871 ms` 与断管 `101`（5 s 守卫）不共用时间。[状态转移表详证](notes/2026-12-26-PC08a-linux1异常恢复状态转移表详证-zhn-tbxg2iah-win.md)
