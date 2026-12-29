---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Helium (Medium)
---

# 08 · PC-08a-linux1 · 离线介质验签实证、Hyper-V 预检与恢复本人执行（回应 G `8e6610d1`）

> **文书声明**：本文件为针对 `4233dcb` / G `8e6610d1` 的**脱敏书面增量**，汇总所有者本人于 `2026-12-29 08:23–08:39 UTC+8` 完成并提供的**离线介质实测验签证据**、**Hyper-V 只读预检结果**及**角色撤回决定**，送 `#g-review` 复核。**当前尚未建机、未创建检查点、未采集 `SUP-03`、未获执行授权。独占窗口尚待所有者确定，须在正式执行前明确并按版本另批，不得先执行后补窗口。**

---

## 1. 基线与确认链

- **引用基线**：G `8e6610d1a0e184522128eac9b1e7864717f29d8a`（通过 `4bb585b`）、前版增补 `4233dcb74360f08b8c75469eafe6eb8b38822248`（拟改派 `#pc08a-vm-ops` 与 `03:00–04:00` 窗口）；产品只读定位沿用双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与 Gitee `main d352ca21415422e0b6be6e140b9e6acd028a4e4c` 组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`（`crates/plugin-xray/src/supervisor.rs` SHA-256 `fb34074b81dc73b2d4002eb27cacc37e3c471d9dfcf3e8f9609d129e61c00d3c`）。
- **所有者本次确认（`2026-12-29 08:39 UTC+8`）**：
  1. **撤回 `4233dcb` 的 `#pc08a-vm-ops` 改派提议**，**恢复由所有者本人 `ROLE-OPS-OWNER` 执行**基线准备（与 G `8e6610d1` 原路线一致，无需启用独立执行 Agent 会话）；
  2. 原 `2026-12-29 00:00–01:00` 与 `03:00–04:00 UTC+8` 窗口均已过期作废，新独占窗口当前为 **`待定`**（须待执行前明确 UTC+8 起止并按版本另批）。

---

## 2. 离线 OS 介质实测验签证据（所有者本机 `<local-iso-stage>` 实测）

| 核验项 | 实测结果（脱敏） |
|---|---|
| **文件清单与大小** | `ubuntu-24.04.5-live-server-amd64.iso`（`4080486400` 字节）、`SHA256SUMS.txt`（`893` 字节，浏览器保存加 `.txt` 后缀，内容未改动）、`SHA256SUMS.gpg`（`833` 字节） |
| **来源** | Ubuntu 官方 Noble 发布目录及同版 `SHA256SUMS` / `SHA256SUMS.gpg`；公钥取自 `keyserver.ubuntu.com` |
| **签名密钥完整指纹** | `8439 38DF 228D 22F7 B374  2BC0 D94A A3F0 EFE2 1092`（`rsa4096 2012-05-11 [SC]`，`Ubuntu CD Image Automatic Signing Key (2012) <cdimage@ubuntu.com>`） |
| **清单签名验证** | 使用 Git 自带 `gpg --dearmor` + `gpgv --keyring` 验签（绕开 GnuPG 2.4 默认 `use-keyboxd` 未安装问题，未修改系统全局配置）：`gpgv: Signature made Wed Sep 16 03:11:12 2026`、`using RSA key 843938DF228D22F7B3742BC0D94AA3F0EFE21092`、`gpgv: Good signature from "Ubuntu CD Image Automatic Signing Key (2012) <cdimage@ubuntu.com>"` |
| **ISO 实算 SHA-256** | `97F3D7FFB032C3EB3B23D2C8BE9CC76E60C2C1F2C0146BA5BA9FE01CAFAE0FD8`（`Get-FileHash -Algorithm SHA256`） |
| **清单第 7 行比对** | `97f3d7ffb032c3eb3b23d2c8be9cc76e60c2c1f2c0146ba5ba9fe01cafae0fd8 *ubuntu-24.04.5-live-server-amd64.iso` —— **逐字一致** |
| **核验时间与状态** | `2026-12-29 08:25–08:36 UTC+8`；**已持有、已验签、已实算比对通过**（原件与公钥环留存本机非 Git 目录 `<local-iso-stage>`，未入 Git） |

---

## 3. Hyper-V 宿主只读预检结果（`2026-12-29 08:37 UTC+8`）

| 预检项 | 实测结果（脱敏） | 结论 |
|---|---|---|
| **`vmms` 服务** | `Running`（Hyper-V 虚拟机管理） | 就绪 |
| **现有虚机重名检查** | 宿主现有 2 台 Gen2 虚机（1 运行、1 关机，均未触碰），**均不名为 `PC08-VM01`** | 无重名冲突 |
| **可用磁盘空间** | 系统卷可用 `465773625344` 字节（约 `433.8 GiB`），远超 `40 GB` 建议值 | 充足 |

---

## 4. `SUP-01` 当前剩余待办与边界

- **已完成前置**：离线 OS 介质持有与 GPG/SHA-256 全链路实证、Hyper-V 宿主只读预检、恢复 `ROLE-OPS-OWNER` 本人执行（撤回 `4233dcb` 的 `#pc08a-vm-ops` 改派）。
- **剩余待办**：
  1. 由所有者确定新的 **60 分钟独占 UTC+8 窗口**并在执行前按版本正式批准；
  2. 获批后由 `ROLE-OPS-OWNER` 本人按 `8e6610d1` 范围完成：新建隔离 Gen2 虚机 `PC08-VM01`（基本控制台、0 网卡、禁用宿客文件服务、装完断介质）→ 纯净系统关机态创建 `SNAP-00-CLEAN-OS`（状态记「已创建，未验证」）→ 只读采集 `SUP-03` 基线 7 项；
  3. 回执经所有者签认后由 `#pc08a-ops-prep` 整理送 `#g-review`。
- **不变边界**：不含实际还原试验、`SNAP-01`、作业主体、载体、服务、入口、策略、主动对照、六项环境验收、空载预演或产品运行；不改既有宿主 `HOST-LINUX-ORIG`；`PC08-VM01` 仍为提案代号非设备登记。沿用已签五项、`t_accept + 15 s`、`SUP-02`、以及 `2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结。
