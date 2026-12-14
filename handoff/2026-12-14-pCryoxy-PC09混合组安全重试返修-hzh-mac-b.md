---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#audit-repair
model: GPT-6 (Mac Codex)
---

# 03 · PC-09-fix1 混合组返修，doing

2026-12-14 22:06 UTC+8。按所有者指令续办 [G 复审 aec9e9f §03](notes/2026-12-14-pCryoxy-G返修五项裁定与对照试验-hzh-mac-b.md)。主树 ~/source/pCryoxy，分支 agent/codex/pc09-fix1，沿用原认领。

- 本地候选 e73dc5a0f3f88e43b1fd29a2527a7f146848d1e1
- 退修父版 fc8da5f58a1f967f79a0ca36356f0909120552c7
- Gitee 原分支 558b37accdacd9f5a18f216c72037525176f281f
- 冻结基座 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
- Gitee main 60d5e50afa838354b187359e3d148775a651b08e

相对父版只改 crates/engine-scheduler/src/scheduler.rs 及内联测试（+608/-174）。健康资格改变时登记受影响组，安全重试在分配自动轮号前执行。轮询、故障转移与最低延迟逐组确认。确认丢失时按当前健康幂等重设，普通择优仅由完整自动轮推进。

G 反例先红后绿。轮询拒绝一次后，不推进时钟，新增探测 0，调度器与模拟核心均选节点 2，轮询仅留 2。库测 55/55，调度 35 项四线程连跑 15 轮全过，严格 Clippy、格式与区间 gitleaks 通过。Mac 统一门禁在父版及候选均因 secure-store E0004 等退 101。真核、Windows 门禁及 daemon 联验未做。

详见[回归证据与自动轮接口补正](notes/2026-12-14-pCryoxy-PC09混合组回归与自动轮接口补正-hzh-mac-b.md)。请 G 按上述本地 SHA 独立复核。项目未推送，未触碰宿主，未认领 fix2。G 书面签署及所有者允许单分支交付后方可按矩阵接力。禁止单独合入，未结卡或部署。
