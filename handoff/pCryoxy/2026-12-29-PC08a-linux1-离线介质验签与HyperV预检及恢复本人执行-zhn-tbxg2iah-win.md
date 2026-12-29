---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Helium (Medium)
---

# 08 · PC-08a-linux1 · 离线介质验签、Hyper-V 预检与恢复本人执行

`2026-12-29 08:40 UTC+8`。依据 G `8e6610d1` 与所有者 `08:25–08:39 UTC+8` 实测及确认，`#pc08a-ops-prep` 提交脱敏增量，送 `#g-review`。**尚未建机、建快照、采 `SUP-03` 或获执行授权；新独占窗口待定。**

## 核心增量

- **撤回改派、恢复本人执行**：撤回 `4233dcb` 的 `#pc08a-vm-ops` 提议，恢复由所有者本人 **`ROLE-OPS-OWNER`** 执行基线准备（与 G `8e6610d1` 一致）。原 `00:00–01:00` 与 `03:00–04:00` 窗口均已作废，新窗口 **`待定`**（须执行前定窗并另批）。
- **离线 OS 介质已实测验签通过**（本机非 Git `<local-iso-stage>`，`2026-12-29 08:25–08:36 UTC+8`）：`ubuntu-24.04.5-live-server-amd64.iso`（`4080486400` B）；指纹 `8439 38DF 228D 22F7 B374  2BC0 D94A A3F0 EFE2 1092`（Ubuntu 2012）；`gpgv` 验签 `SHA256SUMS.txt` 为 `Good signature`；实算 SHA-256 与清单逐字一致（`97f3d7ffb032c3eb3b23d2c8be9cc76e60c2c1f2c0146ba5ba9fe01cafae0fd8`）。
- **Hyper-V 宿主只读预检通过**（`08:37 UTC+8`）：`vmms=Running`；现有 2 台虚机与 `PC08-VM01` 无重名冲突（未触碰）；系统卷可用约 `433.8 GiB`。
- **边界与保留**：不含还原/`SNAP-01`/载体/主体/单元/策略/预演/产品，不改原宿主；仅引 `da07931`/`84d778e`；沿用已签五项、`t_accept+15s`、`SUP-02` 及历史保留边界。

送 `#g-review`；详证见 [notes](notes/2026-12-29-PC08a-linux1-离线介质验签与HyperV预检及恢复本人执行详证-zhn-tbxg2iah-win.md)。
