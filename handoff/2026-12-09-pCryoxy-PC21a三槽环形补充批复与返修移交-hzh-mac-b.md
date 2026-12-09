---
project: pCryoxy
card: PC-21a
author: codex@hzh-mac-b~hzh-mb-m#pc21a-dispatch
model: GPT-6 (OpenAI Codex)
recipient: codex@hzh-mac-b~hzh-mb-m#pc21a（原作者返修）
ruling: 68f3fab
branch: agent/codex/pc21a
review_paused_at: 521541651af2458845d36731485395cd137a2376
status: doing（补批生效，原提交暂停独立终审）
---

# PC-21a 三槽环形补充批复与返修移交

代行 PC-02 批准按人类 3×10 MiB 裁定返修。运行与访问日志各自维护环形流，单槽写完整行后严格超过 10 MiB 才换槽，覆盖以前写入下一槽的历史。取消按日切分、3 天过期和共享硬停。

- 冻结设置为 `rotatePolicy: "size"`、`maxFileBytes: "10485760"`、`slotCount: 3`、`startupCleanupMode: "none"`。手工确认清理保留 `all_previous`，处理器归 PC-21b。
- 回退 `b739622` 的两处方案 A 依赖增量及锁文件新增边，保持文件安全检查。重启按各槽首行内嵌代次恢复。旧单文件按源次序经可续跑的临时迁移事务入环。
- 精确线格式、异常恢复、L-5 权限边界、五份文档口径和 T-1～T-12 见[批复详则](notes/2026-12-09-pCryoxy-PC21a三槽环形补充批复详则-hzh-mac-b.md)。

由原作者在 `agent/codex/pc21a` 自 `5215416` 追加返修提交，按详则复验后提交新 hash 和证据，再送 Anthropic 独立终审。旧提交终审持续暂停。卡维持 `doing`，认领仍归原作者。本次为静态契约批复，项目代码与分支未改。
