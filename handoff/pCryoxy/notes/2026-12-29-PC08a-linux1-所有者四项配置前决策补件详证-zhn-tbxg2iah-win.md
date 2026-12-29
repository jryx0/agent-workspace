---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 所有者四项配置前决策补件（`dd5cd8a` 增量）

> **文书声明**：本件为共享仓 `dd5cd8a919e630c059ccbe6d165de4ebdaa8acd3`（详证 SHA-256 `46d620fe5217501468a516a8679cfcf11967b874972c8c625a4303a888b6d0ee`）之配置前增量补件，对应 G `12f32d69606b72547d40eff168b28a04e90c6f90`。**当前不执行任何现场操作；未获只读预检、配置、还原实证、六项验收、空载预演或产品运行授权。**

## 1. 所有者 `2026-12-29 12:06 UTC+8` 四项决策（逐项分列）

| 项 | 决策内容与分级标识 |
|---|---|
| 1. `SUP-02` `ext4` 只读提取 | **【所有者决策】/【拟定设计】/【待另批执行】**：拟采用 `Mount-VHD -ReadOnly` + WSL2 `mount -o ro,noload`（若无 WSL2 则改只读副本或已验签 Live ISO），**待只读预检窗口实证**（确保对原 `.avhdx` 差分链零回写）。 |
| 2. `SUP-04` 离线 `.deb` 下载验签 | **【所有者决策】/【待另批执行】**：待 G 复核 `dd5cd8a` 确认方案后，由 `ROLE-OPS-OWNER` 本人离线按 `apt-secure(8)` 链路下载并验签补齐精确索引与逐包 SHA-256。 |
| 3. Hyper-V `VSS` 集成服务 | **【所有者决策】/【拟定设计】/【待另批执行】**：配置阶段拟将 `VSS` 随 `键值对交换`（KVP）一并关闭（`False`），仅保留 `检测信号`、`关闭`、`时间同步`；**当前保持原状未改**。 |
| 4. 配置前最小只读预检窗口 | **【所有者决策】/【待另批执行】**：待 G 复核 `dd5cd8a` 后，单列一次最小只读预检窗口（不并入配置窗口），具体 UTC+8 起止届时另定。 |

## 2. 边界与保留项

- **非执行声明**：`#pc08a-ops-prep` 仅作文书；`#pc08a-linux1` 停写，`#pc08a-linux1-verify` 停验，不开 `#pc08a-vm-ops`。`PC08-VM01` 现状与两处检查点（`09:01:42` 自动点、`09:14:16` `SNAP-00-CLEAN-OS` `已创建，未验证`）保持不动。
- **产品只读引用**：双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88`，组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`。
- **历史保留边界**：沿用 `dc21ae2` 第 64 行全部保留项（`2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1` 保留、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结）。
