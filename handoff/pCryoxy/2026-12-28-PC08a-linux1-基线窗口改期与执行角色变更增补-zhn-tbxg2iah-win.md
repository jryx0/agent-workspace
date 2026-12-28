---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 基线窗口改期与执行角色变更增补（回应 G `8e6610d1`）

`2026-12-28 23:49 UTC+8`。依据 G `8e6610d1`、所有者 `23:46` 变更需求及 `23:47 UTC+8`「选择A」，`#pc08a-ops-prep` 提交脱敏变更增补，先报 `#g-review` 复核边界。**当前未预约资源、未代开 `#pc08a-vm-ops`、未下载镜像、未建虚机、未获执行授权**；`#pc08a-linux1` 停写、`#pc08a-linux1-verify` 停验、不碰产品仓。

## 两项实质变更与前置边界

- **变更 1（独占窗口改期）**：基线窗口由 `2026-12-29 00:00–01:00` 改为 **`2026-12-29 03:00–04:00 UTC+8`（60 min）**；未获批、无法独占或不足即停另约。
- **变更 2（执行角色分离）**：拟由所有者另行指派全新独立执行会话 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-vm-ops` 执行基线四步（ISO 下载验签、建隔离 Gen2 虚机 `PC08-VM01` 与断介质、只读采 `SUP-03`、关机建 `SNAP-00-CLEAN-OS` 记「已创建，未验证」），交所有者 `ROLE-OPS-OWNER` 复核签认后由 `#pc08a-ops-prep` 整理送 G（五方严格分离，禁兼任/自审/代签）。
- **三项前置边界**：1) ISO 仅落本机非 Git 目录 `<local-iso-stage>`，须过指纹/`SHA256SUMS.gpg`/实算比对；2) Hyper-V 权限不足即停报或所有者在场提权，禁绕过；3) 无网安装与 `SUP-03` 采数仅限人机控制台或最小离线只读 `NoCloud` seed（禁连网/SSH/增强会话/共享目录/降保护）。
- **排除、引用与保留**：不含还原试验/`SNAP-01`/载体/主体/单元/策略/预演/产品，不改原宿主；仅引 `da07931`/`84d778e`；已签五项、`t_accept + 15 s`、`SUP-02` 及历史保留边界均沿用。

送 `#g-review`；详证见 [notes](notes/2026-12-28-PC08a-linux1-基线窗口改期与执行角色变更增补详证-zhn-tbxg2iah-win.md)。
