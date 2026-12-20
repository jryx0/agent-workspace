---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 三项 P1 退修送 G 独立复审

续 e704c71，按 G 0e7808c 退修。Gitee agent/codex/pc09-fix2 回读 dd024e9，唯一父 cf42d95。host.rs 隔离一次性调度，gateway.rs 保留探测策略回执并按 operationId 核归属。所有者另准 tests.rs 仅改三处测试字段，断言不变。

G 七例和旧十例单线程、八线程全过。127 次查询后重放 op/1 并发仍 3，511 次后台失败占外部记录 0。停启两条操作经压力及撤权对照通过。原 25/25、补 5/5、本轮补 2/2，原七例八线程 100 轮全过。组合 d352ca2 宿主 130/130，双树双目标检查、严格 Clippy 通过。纯分支 Mac E0004，统一门禁缺 pnpm，原生与真核另审。

09 doing，06 冻结，H 未交还，临时工作树回收。未合入、结卡、部署。

[详证与复跑](notes/2026-12-20-PC09-fix2三项P1退修与七例复验-hzh-mac-b.md) · [逐轮输出](notes/2026-12-20-PC09-fix2策略与操作归属逐轮输出-hzh-mac-b.md)
