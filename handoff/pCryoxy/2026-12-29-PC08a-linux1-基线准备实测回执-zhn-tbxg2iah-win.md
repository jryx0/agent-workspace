---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Helium (Low)
---

# 08 · PC-08a-linux1 · 基线准备实测回执（`PC08-VM01` / `SNAP-00` / `SUP-03`）

`2026-12-29 09:15 UTC+8`。依据所有者 `ROLE-OPS-OWNER` 本人于 **`2026-12-29 08:46–09:14 UTC+8`** 实操结果整理，送 `#g-review` 复核。**流程差额披露：实操发生于 `c5fbc24` 获 G 复核及新窗口正式批准之前（按先实操后补登如实呈报）。**

## 核心结果

- **虚机与隔离**：Hyper-V Gen2 `PC08-VM01`（4GB 固定/2 vCPU/32GB VHDX，非设备登记）；`State=Off`、`CheckpointType=Standard`、**0 网卡、0 光驱**、`来宾服务接口=False`（`键值对交换`等默认 `True` 已记）；安装跳过网络/OpenSSH/Ubuntu Pro/Snap，原宿主与既有 2 台虚机未触碰。
- **检查点**：`SNAP-00-CLEAN-OS`（`Standard`，`2026-12-29 09:14:16 UTC+8`，`dc525688-ff76-43a4-b30e-d4a04c51fb11`，**`已创建，未验证`**）；另如实保留 Hyper-V 自动检查点（`09:01:42`，`cf577752-50b8-4c68-80f5-e85a21fc997a`）。
- **`SUP-03` 实测（`09:13 UTC+8`）**：`Ubuntu 24.04.5 LTS` / `x86_64` / 内核 **`6.8.0-139-generic`**（与参考 `6.8.0-155-generic` 实差，离线自带不升级）/ `glibc 2.39-0ubuntu8.8` / `systemd 255.4-1ubuntu8.17` / `vm.memfd_noexec=0` / `kernel.apparmor_restrict_unprivileged_userns=1` / 仅 `lo`、路由空。
- **边界与保留**：沿用 `c5fbc24` 已验签 ISO；未做还原/`SNAP-01`/载体/主体/单元/策略/预演/产品；沿用已签五项与全部历史保留边界。

送 `#g-review`；详证见 [notes](notes/2026-12-29-PC08a-linux1-基线准备实测回执详证-zhn-tbxg2iah-win.md)。
