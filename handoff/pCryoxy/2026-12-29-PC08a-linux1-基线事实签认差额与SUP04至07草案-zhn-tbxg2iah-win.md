---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 基线事实签认差额与 `SUP-04` 至 `SUP-07` 草案

`2026-12-29 10:53 UTC+8`。依据 G `239fb9df` 与所有者 `10:51 UTC+8` 确认，`#pc08a-ops-prep` 提交基线差额与 `SUP-04`~`07` 设计草案送 `#g-review`。**未访问验证机、未启虚机/改 KVP/动检查点/碰产品，未获配置/还原/验收/预演/运行授权。**

## 核心结论

- **事实签认与偏差**：`ROLE-OPS-OWNER` 确认 `c5fbc24`（文本 `bce69ba6...`）与 `dc21ae2`（文本 `92d97826...`），两摘要仅标识脱敏文本、**不代原件摘要（原件摘要标 `缺口`）**；确认 `08:46–09:14:16` 实操早于父件复核且新窗未事前批（不追认），保留 `PC08-VM01` 作候选。
- **独占、接入与 KVP**：`08:46–09:14:16` 本人独占（审计日志标 `缺口`）；安装期与终态均基本控制台无共享/重定向/直通/网卡/外网（策略快照与 `ip -6 route` 标 `缺口`）；`来宾服务接口=False`，KVP 未主动用（底层交换 `未知/缺口`），**拟配置阶段关闭 KVP（现状未改）**。
- **关机与留证**：`EV-BASE-01`~`06` 串接断介质、`09:13` 采 `SUP-03`（`6.8.0-139-generic`）、`sudo poweroff`（秒级日志 `缺口`）、`09:14:16` `SNAP-00-CLEAN-OS`（`已创建，未验证`）；`09:01:42` 自动点分列保留。
- **`SUP-04`~`07` 草案与既签五项**：离线 `bwrap` 非 `setuid`（`04`）、单条 `enforce` `<aa-profile-pc08>`（`05`）、固定无参双单元/`Type=exec`/`NoNewPrivileges=yes`/锁释放后一次性批次账本（`06`）、无损哨兵与 RFC 5737/3849 安全拒绝对照（`07`）；仅引 `da07931`/`84d778e` 并沿用 `dc21ae2` 全部保留项。

送 `#g-review`；详证见 [notes](notes/2026-12-29-PC08a-linux1-基线事实签认差额与SUP04至07草案详证-zhn-tbxg2iah-win.md)。
