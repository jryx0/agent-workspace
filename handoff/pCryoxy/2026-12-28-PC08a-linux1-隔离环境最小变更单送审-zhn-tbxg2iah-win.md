---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 隔离环境最小变更单送审（`PC08-VM01` 方案 B）

`2026-12-28 21:44 UTC+8`。所有者于 `21:42 UTC+8` 明确确认指派 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep` 仅作文书准备，确认当前无现成合格环境，并确认提案代号 `PC08-VM01`（非设备/账号登记）与拟运维负责人 `所有者本人`。本会话与 `#pc08a-linux1`（停写）、`#pc08a-linux1-verify`（停验）、`#g-review`（只审）严格分离，不占原卡、不碰产品仓。

## 核心结论

- **路线与边界**：沿用 G `87178f7` / `887ae3f` 与 `4d39813`，不改既有宿主 `HOST-LINUX-ORIG`；标准 Ubuntu 24.04 排除 A（`systemd 255.4` 无 `PrivatePIDs`），采用**可快照回退专用原生 Ubuntu 24.04 LTS `x86_64` GNU 虚机 `PC08-VM01` 方案 B**（离线非 `setuid` 载体 + 最多 1 条 `enforce` 定向 AppArmor + 固定无参入口 + 不相交双单元 `<ops-ctrl-unit>` / `<ops-target-unit>`，`Type=exec` 规避 `oneshot` 忽略 `RuntimeMaxSec`）。
- **取证、时限与回退**：详证列明六项只读/主动(`N=1`)取证、实值、预期、拒停条件、7 项最小待补件（`SUP-01`~`SUP-07`）及外层 `120 s` 总限（含 40 s 余量）；回退先封入口、收空、导出证据至还原范围外再撤销或还原 `SNAP-00-CLEAN-OS`。
- **引用与保留**：仅引用 `da07931` / `84d778e`（`supervisor.rs` `fb34074b...`），未下载/传递原件、未访问验证机、未实施或预演。`2ee3c71` 10/10 已签，既有 `T1–T5`/`M1`/`M2`、`S1–S6`/`T6–T8`/整库停跑、旧 `SSH 255` 与 `8dec784` 判据、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结均沿用。

送 `#g-review` 二审；详证见 [notes](notes/2026-12-28-PC08a-linux1-隔离环境最小变更单送审详证-zhn-tbxg2iah-win.md)。
