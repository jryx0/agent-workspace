---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · `SUP-04` 四项完整 64 位 SHA-256 补齐详证（回应 G `07a5b05`）

> **文书声明**：本件为 `b52cc4be0a5bc26746807412d745eabdf337cef4`（详证 `409cd887367cd5fabe57aed4c32f6651c500bb3f71c76e774a93e83405d0eaa1`）之补齐增量，严格依据 G `07a5b05a045545868c77dfcbab7db496f92d4561`（`2026-12-29 16:34 UTC+8`）要求与所有者 `ROLE-OPS-OWNER` 于 `2026-12-29 17:05 UTC+8` 自 `evi` 既存原始记录抄回的四项完整 64 位十六进制 SHA-256 登记。**未重下载、未重跑、未用网页值或省略值推补、未访问 `evi`/`PC08-VM01`/产品仓；是否导入/安装/执行：`否 / 否 / 否`。**

---

## 1. 上游承接

- **G 裁定**：`07a5b05a045545868c77dfcbab7db496f92d4561`（`2026-12-29 16:34 UTC+8`）。
- **既收回执**：`b52cc4be0a5bc26746807412d745eabdf337cef4`（`2026-12-29 16:03–16:06 UTC+8` `ROLE-OPS-OWNER` 实操）；`0a1bd5f53a4a124c24ac75d3f531c74e42309f7a`（08 配置二修）。
- **产品只读引用**：双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88`，组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`。

---

## 2. 四项完整 64 位 SHA-256 对照表（`evi` 既存原始记录）

| 项 | 长度 | 来源（`evi` 既存原始记录） | 签名链预期 SHA-256（64 位） | 离线实算 SHA-256（64 位） | 逐位核对结论 |
|---|---|---|---|---|---|
| `ubuntu-archive-keyring.gpg` | `3607 B` | `ROLE-OPS-OWNER` 2026-12-29 17:05 UTC+8 自 `evi`（本机 WSL Ubuntu-24.04 `ubuntu-keyring 2023.11.28.1` `/usr/share/keyrings/ubuntu-archive-keyring.gpg`，`dpkg --verify` 通过） | 无上级索引（由 `dpkg --verify` 与 2018 主钥指纹 `F6ECB3762474EDA9D21B7022871920D1991BC93C` 确认） | `80a36b0a6de2f69f49d2df75ef473ccde121e9e190b9ea01d20a4f63778d5c31` | 与 `b52cc4b` `80a36b0a…5c31` 前后缀一致，完整 64 位已补齐 |
| `InRelease` | `126125 B` | `ROLE-OPS-OWNER` 2026-12-29 17:05 UTC+8 自 `evi`（`https://archive.ubuntu.com/ubuntu/dists/noble-updates/InRelease`，`gpgv` 退出码 `0`、`VALIDSIG F6ECB3...93C`） | 由 `gpgv` 用上述已确认 2018 归档公钥直接验签（`Date: 2026-12-29 07:27:18 UTC`） | `04c104b6d66c030727eceb626c5c5dde966eb8ad65c8136b06c1fba14a0fa43a` | 与 `b52cc4b` `04c104b6…fa43a` 前后缀一致，完整 64 位已补齐 |
| `Packages.xz` | `1596716 B` | `ROLE-OPS-OWNER` 2026-12-29 17:05 UTC+8 自 `evi`（`main/binary-amd64/Packages.xz`） | `04214f9fa0d1381350dc2ca713130d723694bc7f69bdcb9dc8e2e6b2582b1bf7` | `04214f9fa0d1381350dc2ca713130d723694bc7f69bdcb9dc8e2e6b2582b1bf7` | 预期与实算同值，已逐位核对一致；与 `b52cc4b` `04214f9f…b1bf7` 吻合 |
| `bubblewrap_0.9.0-1ubuntu0.3_amd64.deb` | `50436 B` | `ROLE-OPS-OWNER` 2026-12-29 17:05 UTC+8 自 `evi`（`pool/main/b/bubblewrap/bubblewrap_0.9.0-1ubuntu0.3_amd64.deb`） | `2461f1beee9cb04c8942739fe1a2b37e7b7c2a3d518f0779dc75f9245baa3094` | `2461f1beee9cb04c8942739fe1a2b37e7b7c2a3d518f0779dc75f9245baa3094` | 预期与实算同值，已逐位核对一致；与 `b52cc4b` `2461f1be…a3094` 吻合 |

---

## 3. 缺口收口与保留边界

- **已收口缺口**：`b52cc4b` 第 4 节第 1 项「4 枚完整 64 位 SHA-256 待补」已按所有者 `17:05 UTC+8` 自 `evi` 抄回原值全部补齐。
- **仍保留缺口**：(1) 未访问 `PC08-VM01`，`libc6 (>= 2.38)`、`libcap2 (>= 1:2.10)`、`libselinux1 (>= 3.1~)` 实际安装状态待另批核实，不扩包单；(2) `SUP-02` 宿主只读盘点申请与新窗待定；(3) G `07a5b05` 所列 08 配置文书 B–E 差额待后续另轮返修。
- **非执行与历史保留**：导入/安装/执行均 `否`；沿用全部历史保留项（`2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结、`PC08-VM01` 候选与两检查点/`SNAP-00` 未验证/`09:13` IPv6 缺口）。
