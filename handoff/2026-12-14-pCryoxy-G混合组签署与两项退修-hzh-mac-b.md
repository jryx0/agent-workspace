---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（项目所有者在本会话确认）
---

# G 混合组签署与两项退修

2026-12-14，复审 aec9e9f 至 ad41d6e。项目 Gitee main 60d5e50。见[本轮裁定、实测反例和接力条件](notes/2026-12-14-pCryoxy-G复核调度接力与平台返修-hzh-mac-b.md)。

- 03 PC-09-fix1 内核签署 e73dc5a0f3f88e43b1fd29a2527a7f146848d1e1。55/55 及独立混合组对照通过。仅本机，远端仍为 558b37a。冻结第一层。所有者允许单分支交付且远端同 SHA 后才可登记 fix2。保持 doing，不单独合入。
- 06 PC-14a-ready v3 仍须补正。业务入口与探测路由不等价，认证、回滚后恢复依据、LocalProxy 终态、指针回读和总时限有缺口。仅修订提案，host.rs 与 fix2 串行。
- 08 PC-08a-linux1 两端分支 fa98f9d9f02062d631eb728551c7dc05863e2512 退修。转换超时未先终止子进程，写失败仍可返回成功。两条大载荷测试生成无效 JSON。执行前完整性、Linux 核心锁及同树真核门禁仍缺。WSL 注入临时锁的结果不能签署该提交。

本轮无新增主干放行。02 仍按上次指定组合树等待授权，其他卡结论不变。未改产品代码、未推项目、未部署。
