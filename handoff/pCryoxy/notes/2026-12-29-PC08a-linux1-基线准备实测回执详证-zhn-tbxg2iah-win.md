---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Helium (Low)
---

# 08 · PC-08a-linux1 · 基线准备实测回执（`PC08-VM01`、`SNAP-00-CLEAN-OS` 与 `SUP-03`）

> **文书声明**：本文件由 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep` 依据所有者本人 `ROLE-OPS-OWNER` 于 `2026-12-29 08:46–09:14 UTC+8` 在本机实操并提供的输出/截图整理，送 `#g-review` 独立复核。**本会话未操作 Hyper-V、未登录虚机、未代签、未触碰原宿主或产品仓。**

---

## 1. 基本信息与流程差额（如实披露）

- **引用基线**：G `8e6610d1a0e184522128eac9b1e7864717f29d8a`、前版 `c5fbc2455ba8dffb8f7a0eefae15104e827b10c9`；产品只读定位沿用双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与 Gitee `main d352ca21415422e0b6be6e140b9e6acd028a4e4c` 组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`。
- **执行角色**：所有者本人 `ROLE-OPS-OWNER`（已撤回 `4233dcb` 的 `#pc08a-vm-ops` 改派提议）。
- **实际 UTC+8 起止**：`2026-12-29 08:46 UTC+8`（`New-VM` 创建 `PC08-VM01`）至 `2026-12-29 09:14:16 UTC+8`（`SNAP-00-CLEAN-OS` 创建完毕）。
- **流程差额披露（不倒填、不虚构批准）**：本次实际建机与安装发生于 `c5fbc24` 经 `#g-review` 复核之前，且未在执行前正式登记并批准新的独占窗口（旧 `00:00–01:00` 与 `03:00–04:00` 均已过期作废）。本回执按「先实操后补登」如实呈报 G 复核。

---

## 2. 虚机配置与隔离状态（`PC08-VM01`）

| 核验项 | 实测结果（脱敏） |
|---|---|
| **代号与代数** | `PC08-VM01`（提案代号，非设备/账号登记），Hyper-V 第 `2` 代，版本 `12.0`，固定内存 `4 GB`（禁用动态内存），`2` vCPU，动态 VHDX `32 GB`（存放于本机非 Git `<local-iso-stage>`） |
| **固件与启动** | Secure Boot `On`（模板 `MicrosoftUEFICertificateAuthority`），`AutomaticStartAction=Nothing`，`AutomaticStopAction=ShutDown` |
| **网络与介质** | 关机核查 `Get-VMNetworkAdapter` 为**空（0 网卡）**；安装后 `Get-VMDvdDrive` 为**空（0 光驱）**；来宾内 `ip -brief link` 仅 `lo`、`ip route` 为空 |
| **安装选项** | 标准 `Ubuntu Server`（未选 `minimized`、未勾第三方驱动、跳过网络/代理/镜像、跳过 Ubuntu Pro、**未勾 OpenSSH**、未选 snap）；`cloud-init` 首次启动完成（`Datasource DataSourceNone`） |
| **集成服务** | `来宾服务接口`（Guest Service Interface）= **`False`**；其余 5 项默认 `True`（`检测信号`/`键值对交换`/`关闭`/`时间同步`/`VSS`，如后续配置阶段需收紧 `键值对交换` 可另行关闭） |
| **终态与原宿主** | `State=Off`，`CheckpointType=Standard`；既有 2 台 Gen2 虚机与 `HOST-LINUX-ORIG` 未触碰 |

---

## 3. 检查点状态

| 检查点名称 | 类型 | 创建时间（UTC+8） | 标识（Id） | 状态 |
|---|---|---|---|---|
| **自动检查点（Hyper-V 生成）** | `Standard` | `2026-12-29 09:01:42` | `cf577752-50b8-4c68-80f5-e85a21fc997a` | 如实保留，未擅自删除 |
| **`SNAP-00-CLEAN-OS`** | `Standard` | `2026-12-29 09:14:16` | `dc525688-ff76-43a4-b30e-d4a04c51fb11` | **`已创建，未验证`**（本批未执行实际还原试验） |

---

## 4. `SUP-03` 实测系统基线（`2026-12-29 09:13 UTC+8`）

| 项 | 实测值 | 参考基线 | 差异说明 |
|---|---|---|---|
| **OS** | `Ubuntu 24.04.5 LTS (Noble Numbat)`（`VERSION_ID="24.04"`，`UBUNTU_CODENAME=noble`） | `24.04.5 LTS` | 一致 |
| **架构** | `x86_64` | `x86_64` | 一致 |
| **内核** | **`6.8.0-139-generic`** | `6.8.0-155-generic` | **有实差**：离线 ISO 自带 GA 内核，保持原样不联网升级 |
| **glibc** | `2.39`（`Ubuntu GLIBC 2.39-0ubuntu8.8`） | `2.39` | 大版本一致 |
| **systemd** | `255`（`255.4-1ubuntu8.17`） | `255.4` | 一致（排除方案 A，维持方案 B） |
| **`vm.memfd_noexec`** | `0` | `0` | 一致（未修改） |
| **`kernel.apparmor_restrict_unprivileged_userns`** | `1` | `1` | 一致（未修改） |
| **网络接口 / 路由** | 仅 `lo`（`LOOPBACK,UP,LOWER_UP`）/ 路由为空 | 无外网 | 一致 |

---

## 5. 边界与下一步

- **离线介质**：沿用 `c5fbc24` 已验签的 `ubuntu-24.04.5-live-server-amd64.iso`（`4080486400` B，指纹 `8439 38DF 228D 22F7 B374  2BC0 D94A A3F0 EFE2 1092`，`gpgv: Good signature`，实算 SHA-256 `97f3d7ffb032c3eb3b23d2c8be9cc76e60c2c1f2c0146ba5ba9fe01cafae0fd8`）。
- **未执行与保留**：本批不含实际还原试验、`SNAP-01`、作业主体、载体、单元、入口、策略、主动对照、六项环境验收、空载预演或产品运行。沿用 `2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结。
- **下一步**：送 `#g-review` 复核本次基线回执与流程差额；下一步配置前需汇总补齐 `SUP-04`（离线载体与依赖差额）、`SUP-05`（AppArmor 策略与冲突）、`SUP-06`（固定入口/双单元/三根与锁释放后防重复消费设计）、`SUP-07`（无损/网络安全拒绝对照定义）送 G 核边界后再由所有者另批。
