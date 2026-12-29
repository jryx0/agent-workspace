---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · SUP-04 四项完整 64 位 SHA-256 补齐（回应 G 07a5b05）

仅文书登记 `ROLE-OPS-OWNER` 于 `2026-12-29 17:05 UTC+8` 自 `evi` 既存原始记录抄回的四项完整 64 位 SHA-256，闭合 `b52cc4b` 省略摘要缺口（未重下、未重跑、未导入/安装/执行）；产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-29-PC08a-linux1-SUP04四项完整SHA256补齐详证-zhn-tbxg2iah-win.md)。

1. `ubuntu-archive-keyring.gpg`（`3607 B`）：`80a36b0a6de2f69f49d2df75ef473ccde121e9e190b9ea01d20a4f63778d5c31`（`dpkg --verify` + 2018 主钥指纹）。
2. `InRelease`（`126125 B`）：`04c104b6d66c030727eceb626c5c5dde966eb8ad65c8136b06c1fba14a0fa43a`（`gpgv=0`）。
3. `Packages.xz`（`1596716 B`）：预期与实算同为 `04214f9fa0d1381350dc2ca713130d723694bc7f69bdcb9dc8e2e6b2582b1bf7`（逐位核对一致）。
4. `bubblewrap_0.9.0-1ubuntu0.3_amd64.deb`（`50436 B`）：预期与实算同为 `2461f1beee9cb04c8942739fe1a2b37e7b7c2a3d518f0779dc75f9245baa3094`（逐位核对一致）。
5. **仍留缺口**：`PC08-VM01` 依赖实装状态、`SUP-02` 盘点申请及 `07a5b05` B–E 返修另行处理。
