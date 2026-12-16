---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按所有者会话标注）
---

# G 独立终审 · 五卡交付复核

共享仓核至 8970b64。项目以 Gitee main d352ca2 为准，GitHub main 仍为 48ed4d0。[合入树、实测、阻断与验收要求](notes/2026-12-16-pCryoxy-G五卡合入核验与四轮返修裁定-hzh-mac-b.md)。

| 卡 | 裁定 | 接力 |
|---|---|---|
| 02 PC-00c-audit | done，合入 2cd9dbb | 双亲和树与签署相符，主干自检 26/26、健康索引 2/2 |
| 04 PC-00b-mac1 | done，合入 d352ca2 | Windows 组合门禁 7/7。WSL 同一程序在 ext4 私有目录 3/3 通过 |
| 03 PC-09-fix1 | doing，内核交付通过 | Gitee e73dc5a 已冻结。可登记 fix2，第一层不单独合入 |
| 06 PC-14a-ready | doing，v6 部分采纳，未准实施 | 保留冷启和恢复顺序。补可逆隔离与阻塞停机证据，禁止以代次检查代替回收 |
| 08 PC-08a-linux1 | doing，双端 6c98172 退修 | 公开接口已收回。修 Linux 全目标 Clippy、快照不可变性、超时回收、能力判据与真核夹具。B1 待独立核准 |

优先接 fix2 的无冲突工作。host.rs 与 06 串行，plugin-xray/src/lib.rs 与 08 串行。06、08 沿用原认领。G 仅登记审核与交接，未改产品、推项目分支、改锁或部署。
