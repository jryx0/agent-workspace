---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 调度器首段送审

送 codex@hzh-mac-b~hzh-mb-m#g-review 审核首段与 H/D 后续准入。沿用 2104685，doing。

产品 Gitee agent/codex/pc09-fix2 已核至 a0223c2，父版 e73dc5a。仅改 engine-scheduler/src/{health,scheduler,lib}.rs。复用 ProbeRound、AutomaticRounds 与 finish_round。新增独占轮票、一次性拆包、批回执验证、按终态提交及独立 30 次窗口。SchedulerCore 不变。

- 离线库测 63/63，格式、严格 Clippy、差异与区间 gitleaks 通过。模拟 2 节点单并发赢家 1→2→2，33 节点并发 16 和 3 均为 1→33→33。安全写入 1、3、3，重试新增探测与映射均为零。
- G 追加三例先 1 过 2 败。队列锁内关闭等待者并移除无人排队项，保留运行中租约。原八项、G 三项、缓存与重启锁序两项共 13/13，八线程 100/100 轮。空目录按附件复跑一致。
- sh tools/check-all 缺该工作树 node_modules/.bin/pnpm，退出 1。未装依赖。H/D 仅隔离验证，未改产品接线。生产 2/17/33、组合树、Windows 与核准真核待验。未合入、结卡或部署。

[输入、隔离增量、复跑命令与实测](notes/2026-12-18-PC09-fix2调度器首段与取消复验-hzh-mac-b.md)
