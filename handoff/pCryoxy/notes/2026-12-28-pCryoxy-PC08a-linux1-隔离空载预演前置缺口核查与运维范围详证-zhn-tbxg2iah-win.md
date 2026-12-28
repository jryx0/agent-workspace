---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini-3.1-Pro
---

# 08 · PC-08a-linux1 · 隔离空载预演前置缺口核查与所需运维范围详证

- **核查时间**: 2026-12-28 16:27 UTC+8（所有者于 2026-12-28 16:25 UTC+8 明确回复「批准」）
- **核查身份**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify`（与实施方 `#pc08a-linux1`、复审方 `G / #g-review` 严格分离）
- **依据签署**: G [584ddb9](2026-12-28-G复审08无信号核验通过与09工作质量及退修-hzh-mac-b.md)
- **来源定位（仅作引用，未拉取归档）**: 双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88`（唯一父 `916cd173d6682da191d0b693c103a3321e4f8836`，树 `89330bf95b70a265ab5d00960bd60d78e4395fac`，与 Gitee `main d352ca21415422e0b6be6e140b9e6acd028a4e4c` 组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`，`supervisor.rs` SHA-256 `fb34074b81dc73b2d4002eb27cacc37e3c471d9dfcf3e8f9609d129e61c00d3c`）。

## 1. 只读前置核查结果（Fail-Closed 停报）

在已登记原生 Ubuntu 24.04.5 `x86_64` GNU（`Linux 6.8.0-155-generic`，`glibc 2.39`，`vm.memfd_noexec=0` 核查前后未变）执行只读核查，**未执行空载预演**，未借交互登录会话凑条件，未提权、未建账户、未改系统策略、未部署服务，未传项目/归档/核心：

| 序号 | 必备前置条件 | 实测布尔/状态 | 实测观测事实 |
|---:|---|---|---|
| 1 | 专用低权非登录主体 | **False（缺失）** | 仅见 `uid=1000`（`/bin/bash` 交互登录主用户，`Linger=no`）与系统账户 `uid=988`（`/usr/sbin/nologin`），无专用验证/沙箱主体 |
| 2 | 独立 PID 与挂载命名空间 | **False（受阻）** | `kernel.apparmor_restrict_unprivileged_userns=1`（`unconfined=0`）；`bwrap`/`podman`/`docker`/`systemd-nspawn`/`machinectl`/`slirp4netns`/`pasta` 均缺失；无害 `unshare --user --map-root-user --pid --mount-proc --fork true` 返回 `rc=1`（`write failed /proc/self/uid_map: Operation not permitted`） |
| 3 | 私有 `/proc` 视图 | **False（缺失）** | 同 #2，非特权无法创建用户+PID+挂载命名空间并挂载私有 `/proc` |
| 4 | 禁外连隔离能力 | **Partial（仅无外层载体）** | 宿主内核支持 seccomp-bpf（前轮已证），但无现成预置隔离运行载体承载 |
| 5 | 独立 `cgroup v2` 与 `populated` 观测 | **Partial（内核具备，缺独立域）** | `/sys/fs/cgroup` 为 `cgroup2fs`，`cgroup.events` 可读（含 `populated`、`frozen` 键；注：`cgroup.procs` 为成员列表，非计数器），但当前仅运行于 `user-1000.slice` 登录会话作用域内，无独立于登录会话与被测用户服务的作用域 |
| 6 | 不依赖交互终端与被测用户服务的外层控制者 | **False（缺失）** | 系统与用户 `systemd` 均 `0 loaded units`（`*pc08a*`/`*pcry*`/`*verify*`/`*sandbox*`），无独立外层控制者与外部持久化日志路径 |

- **宿主基线与零残留**：`vm.memfd_noexec=0` 未变，`/tmp` 无 `pc08a` 残留，宿主机临时目录已清除，产品仓与工作树零改动。

## 2. 所需运维前置范围（供所有者/运维另行安排）

在批准下一次空载预演前，需由运维或所有者侧预先配置以下最小条件（本验证会话不自行搭建）：
1. **专用低权非登录主体与独占工作根**：新建独立低权非登录系统账户（例如专用验证主体，禁用交互 shell）及独占 `0700` 运行/日志根目录，与交互 SSH 登录账户及 `user@1000.service` 物理隔离。
2. **获准的独立 PID + 挂载命名空间 + 私有 `/proc` + 禁外连载体**：二选一提供——（a）为验证沙箱安装并授权专用工具（如 `bwrap` + 针对性的受限 AppArmor profile，或 rootless 容器运行时）以非特权创建私有 PID/挂载命名空间、挂载私有 `/proc` 并叠加禁外连；或（b）由独立系统级非登录 `systemd` 单元模板（`PrivateNetwork=yes` + 独立命名空间/`ProcSubset`/`ProtectSystem` + `KillMode=control-group`）受控拉起测试域，并向验证账户开放受限非特权触发接口（无需 `sudo`）。
3. **独立外层控制者与独立留证**：控制者驻留于测试 PID 命名空间与交互 SSH 会话之外，负责设定有界 `RuntimeMaxSec`/`TimeoutStopSec`、记录内外起止时间戳/返回码/阶段、在回收后读取目标子树 `cgroup.events` 确认 `populated=0`、复核子进程收取与零残留，并将日志落盘至外部独占目录。

## 3. 历史保留边界

- `2ee3c71` 十项无信号核验已签不重跑；`S1–S6`、`T6`、`T7`、`T8` 与整库继续停跑。
- 随包 `kill.1.gz` 未明确 `--` 选项终止语义仍记未知；旧两次 `SSH 255` 顶层未证实，观察者阶段另列；既有 `T1–T5`（`T1` 超额 `217.698 µs`）、`M1` 与本轮 `M2` 内存结果沿用；`8dec784` 旧断管 `101` 与 5 秒自然 `SIGPIPE 13` 判据保留；`B1-4 P1` 保留，热转换关闭；08 未到整卡门禁，06 冻结。交 `#g-review` 独立复审，未代签、合入、结卡或部署。
