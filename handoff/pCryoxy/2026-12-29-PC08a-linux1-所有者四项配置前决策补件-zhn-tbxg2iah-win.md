---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 所有者四项配置前决策补件（dd5cd8a 增量）

仅文书登记 `ROLE-OPS-OWNER` 于 `2026-12-29 12:06 UTC+8` 对 `dd5cd8a` 四项待决事项的明确裁定，**当前不执行任何现场操作**（对应 G `12f32d69`；产品 `da07931`/`84d778e` 仅引用）。详见[详证](notes/2026-12-29-PC08a-linux1-所有者四项配置前决策补件详证-zhn-tbxg2iah-win.md)。

1. **SUP-02**：拟采用 `Mount-VHD -ReadOnly` + WSL2 `mount -o ro,noload`（无 WSL2 则改只读副本/Live ISO），待只读预检窗口实证（原 `.avhdx` 链零回写）。
2. **SUP-04**：待 G 复核 `dd5cd8a` 后由所有者本人离线按 `apt-secure(8)` 下载验签。
3. **VSS**：配置阶段拟随 `键值对交换`（KVP）一并关闭（`False`），仅保留 `检测信号`、`关闭`、`时间同步`（当前未改动）。
4. **预检窗口**：待 G 复核后单列一次最小只读预检窗口（不并入配置窗口），UTC+8 起止届时另定。
