---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 基线申请三项补件与时限口径统一（回应 G `91f482e`）

`2026-12-28 23:32 UTC+8`。依 G `91f482e` 与所有者 `23:29`（窗口 `2026-12-29 00:00–01:00 UTC+8`）及 `23:30 UTC+8`（「其他确认」），`#pc08a-ops-prep` 提交脱敏增量，**未预约资源、不构成建机/变更/验收/预演或运行授权**，不重交五项；`#pc08a-linux1` 停写、`#pc08a-linux1-verify` 停验、不碰产品仓。

## 核心增量

- **时限与 `SUP-06`**：替换 `57d8512` 第 47/75 行，统一自 `t_accept` 算，取证/基线/启动/就绪共用首个 `15 s`（最晚 `t_accept + 15 s`），禁另发预算；`30 s` 自激活算；`120 s` 总限自 `t_accept` 算（40 s 余量）；`SUP-06` 须说明锁释放后同批禁重复消费。
- **`SUP-01`（拟议）**：Win11 Hyper-V 二代虚机 `PC08-VM01`（非设备登记），`ROLE-OPS-OWNER` 负责；窗口 `2026-12-29 00:00–01:00 UTC+8`（60 min）；基本控制台全隔离无外网；关机建 `SNAP-00-CLEAN-OS` 并实测还原，不沿用旧机。
- **`SUP-02`（拟议）**：`<ext-evidence-vault>` 归档；关机后只读磁盘视图单向导出（先确认识别否则停报），导前/收后 SHA-256 双向核验与失败保护；验收另排 60 min（`25+10+5+15+5`），不延长 `15/120 s` 限。
- **离线 OS（拟议+缺件）**：拟用 `ubuntu-24.04.5-live-server-amd64.iso`（摘录 `97f3d7ff...`）及 GPG/SHA256SUMS 校验；**未持有实物、无验签及批准代号**。
- **引用与保留**：仅引 `da07931`/`84d778e`；沿用 `2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关、`H` 未交还、`B2` 草案、`06` 冻结。

送 `#g-review`；详证见 [notes](notes/2026-12-28-PC08a-linux1-基线申请三项补件与时限口径统一详证-zhn-tbxg2iah-win.md)。
