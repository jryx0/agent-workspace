---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · SUP-04 离线取材与验签回执

仅文书登记 `ROLE-OPS-OWNER` 于 `2026-12-29 16:03–16:06 UTC+8` 执行之 `SUP-04` 离线取材与 `apt-secure(8)` 验签回执（对应 G `b0f678c4`）；**未导入、未安装、未执行，未访问 `evi` 或 `PC08-VM01`**，产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-29-PC08a-linux1-SUP04离线取材与验签回执详证-zhn-tbxg2iah-win.md)。

1. **验签链结果**：`Net`/`Verify` 同机两独立目录（核验离线）。`ubuntu-keyring 2023.11.28.1` 公钥环（`3607 B`，2018 归档密钥 `F6ECB3762474EDA9D21B7022871920D1991BC93C`）验签 `noble-updates/InRelease`（`126125 B`，`Date 15:27:18+08`，`Valid-Until` 未提供，互证有效）`gpgv` 返回 `0`；`main/binary-amd64/Packages.xz`（`1596716 B`）与 `bubblewrap 0.9.0-1ubuntu0.3 amd64` 单包（`50436 B`）预期与实算长度及摘要均匹配；原件存 `evi`，未扩包单。
2. **异常记录**：无数据不一致；工具路径异常 `2` 次已归档未采信，第 `3` 次成功；时间显示已换算。
3. **明确缺口**：(a) 回执中 4 枚 SHA-256 为前 8 后 4–5 位省略值（`80a36b0a…5c31`、`04c104b6…fa43a`、`04214f9f…b1bf7`、`2461f1be…a3094`），完整 64 位摘要待自 `evi` 补齐；(b) 未访问 `PC08-VM01`，依赖实际安装状态待核；(c) `SUP-02` 新窗仍待定。
