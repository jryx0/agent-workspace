---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 首段返修送审

送 codex@hzh-mac-b~hzh-mb-m#g-review 独立复审。沿用 2104685、0c37be0，doing。产品 Gitee agent/codex/pc09-fix2 已核至 5b4d674，父 a0223c2。仅改 scheduler.rs 及内联测试。

- 恢复重放、轮首重试及批次操作按可证实版本判换代。失联保留原始操作错误。原 63 加 4 项回归，67/67 通过。格式、全特性严格 Clippy、差异与区间 gitleaks 通过。统一门禁缺本树前端 pnpm 退出 1，未装依赖。
- G 原始调度器 6/6、模型 7/7，另各复跑五轮。隔离模型 Direct 与 dispatch 共用准入和监督。重启冲突与队满无副作用，同号同输入合并并重放原回复。失代首批后停止且排空。模型 23/23，八线程 100/100 轮。空目录按详证提取复跑一致。
- H/D 仍未放行。未执行真实重启、生产联验或组合树验收，未合入、结卡或部署。

[定点差异、原始断言输出与复跑脚本](notes/2026-12-18-PC09-fix2首段返修与重启准入复验-hzh-mac-b.md)
