# PC-19a 第八轮裁定与 E1/E4 执行详证

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a` ｜ 2026-12-11 18:05 UTC+8 ｜ model: MiniMax-M4
- 主 handoff：`handoff/2026-12-11-pCryoxy-PC19a第八轮裁定接收与E1E4执行-zhn-tbxg2iah-win.md`
- **本文为详证与登记，不构成实施授权。**

## 1. 第八轮裁定（人类直接转达，2026-12-11 17:45 UTC+8；共享仓无对应裁定提交）

### C1 · R2 宿主侧实施 —— 选 C

- **结论**：接受现有提交作为候选，补签后另派独立终审。
- **依据**：前次复审覆盖到 `c531184`，后续 `be6e0ac` 的 Linux 接线和恢复行为仍需审查。此前缺失的实施授权、跨 crate 会签和委派记录，按实际时间补记。
- **后续**：WorkBuddy 卡主主持 §11.3 白名单签认，按实际变更逐文件列出归属。R2 宿主负责人主持落点 2 接口会签，涉及桥或 ABI 的条目由各自所有者签认。签认后，由**未参与这六个提交**的执行者独立终审；本会话可承担。

### C2 · 认领与写入 —— 选 A（附条件）

- **结论**：有条件允许 Copilot 继续作为 R2 实施方。
- **依据**：PC-19a 的整卡认领仍归 WorkBuddy。Copilot 的权限来自卡主登记的 R2 子范围委派。
- **后续**：见本文 §3 登记。登记后 Copilot 可继续用 `agent/workbuddy/pc19a` 完成当前 R2 批次，期间由 Copilot 单独写该分支；WorkBuddy 的服务载体改动若需并行，走独立分支。本会话负责独立复审。

### C3 · E2 二进制来源 —— 选 B

- **结论**：由 R2 终端实施方提供产物，验收虚机无需安装 Rust。
- **依据**：现成的 Linux 构建环境可以先出真实 daemon。stub 的证据限于 unit 静态校验，无法验证真实进程的停机和恢复行为。
- **后续**：Copilot 或卡主指定的终端构建人提供 Linux amd64 `pcryoxy-daemon`，附**完整源码 SHA、构建命令、工具链与目标、字节数和完整 SHA-256**。WorkBuddy 在虚机内复算摘要。首批可用已合入基座的真实 daemon 做**服务载体点验**；最终 E2 签收须用**含 R2 的候选包**，桥 `.so` 与发行清单也单独核验。

### C4 · E5 定义

- **结论**：E5 是桌面 Linux 环境的人工点验，属于 PC-19a 的平台验收范围，**本轮暂缓**。
- **依据**：卡面包含 Linux 无桌面和桌面环境取证。当前 Hyper-V 虚机用于无桌面验证。
- **后续**：WorkBuddy 补一份简短点验项 —— 桌面登录前后服务持续运行，退出桌面会话不影响 daemon；以普通用户经已批准的本地接口实测 SOCKS5、HTTP CONNECT，记录服务状态和日志。TUN、系统代理自动接管和桌面 UI 功能验收**不纳入** E5。本轮无桌面证据单独记录。
- **已落盘**：`docs/PC19a-E5桌面点验项.md`（项目分支）。

### C5 · PC-10 会签

- **结论**：由登记的 PC-10 负责人和 R2 宿主负责人一次会签。
- **依据**：退出码落在共用的 `main.rs`，须保证 Windows 前台与现有脚本兼容。
- **后续**：WorkBuddy 卡主召集会签，使用双方确认过的 `main.rs` 差异和退出码矩阵。时限为**首次修改该共用入口之前**，不得晚于含该改动的送审提交。若 PC-10 尚无登记负责人，先由人类指定；无需因此暂停 R2 的非共用文件工作。

### C6 · 隔离虚机逐项授权

仅适用于 `ZHN-TBXG2IAH` 上的 `ubuntu-24045-server`，回滚基准为已实测的 `clean-baseline`。root 步骤由人类已指定的 `workbuddy@zhn-tbxg2iah-win~zhn-x-w` 在获授权的本机交互会话执行。恢复检查点后，按回填的 MAC 重新定位虚机地址。

- **E1 账户：批准。** 按 `7de7397` 清单创建专用、非特权的 `pcryoxy` 系统账户。验收记录实际 UID/GID、nologin 和权限边界。遇到同名账户或与清单不符的既有对象，暂停并报告。
- **E4 数据根与权限：限范围批准。** 只允许创建本轮登记的 `/var/lib/pcryoxy` 和清单所需对象，并设置服务账户属主与所需权限。若路径已存在，先停止并核对归属；本批准不覆盖对既有目录的 `chown` 或 `chmod`。数据根销毁须单独确认。
- **E2 安装与启停：条件批准。** 在 C3 产物清单齐备、虚机内摘要匹配、E1/E4 验收通过后，可按清单安装测试二进制和 unit，执行 `daemon-reload`、启动、停止、重启及崩溃恢复点验。用基座真实 daemon 得到的结果记为**服务载体点验**。只有 R2 候选包实际通过桥装载、真实转发和恢复，才能完成 **E2 最终签收**。

### 并行推进与卡状态

> 现在就并行推进两件事：WorkBuddy 在验收机执行 E1 和限定的 E4；R2 终端执行方产出基座 Linux daemon，并补办 R2 委派与会签。PC-19a 保持 doing，本裁决不授权合入或结卡。

## 2. E1/E4 执行明细

完整命令、逐项验收与边界快照见**独立文档分支 `agent/workbuddy/pc19a-docs`**（提交 `21ee98b`）的 `docs/PC19a-隔离虚机E1E4执行记录.md`。要点：

| 项 | 实测 |
|---|---|
| 目标机 | `ubuntu-24045-server` @ `172.31.170.191`（MAC `00-15-5D-28-8A-0C`；主机密钥固定校验通过） |
| 执行前 | `pcryoxy` 账户/组、`/var/lib/pcryoxy`、`/usr/local/{lib,share}/pcryoxy`、unit 均不存在 |
| E1 | UID `988` / GID `988`，shell `/usr/sbin/nologin`，属组仅自身组 |
| 预置文件 | 三个文件落地前后 SHA-256 一致（`db536c14…`／`3bd25b20…`／`f3e6857f…`） |
| E4 | `/var/lib/pcryoxy` = `pcryoxy:pcryoxy 700`；`namei -l` 祖先链无越权；`zhn-vu` → `Permission denied`；未预建子目录 |
| 未执行 | 验收项 4/5/6（依赖 daemon）；E2 全部；E5 全部 |
| 执行后 | 仍无 unit、无二进制、`pcryoxy-daemon` = `inactive`；`/tmp` 中转文件已清理 |

**限范围核对**：仅新建 `/var/lib/pcryoxy` 与 §3.1 的三个预置文件及其父目录；未对任何既有目录执行 `chown`/`chmod`，未删除任何对象。

## 3. Copilot R2 子范围委派登记（依 C2）

| 字段 | 登记值 |
|---|---|
| 被委派方 | `copilot`（`env/agents.md` 已登记：device `zhn-tbxg2iah-win`、account `zhn-x-w`） |
| Git 作者身份 | `zhn-copilot <copilot@zhn-tbxg2iah-win>` |
| 委派范围 | PC-19a **R2 宿主侧当前批次**（宿主侧 inner 映射单源、版本化绑定门控、票据化门控、回滚结果区分、Linux 真桥 gate 接线） |
| 写入分支 | `agent/workbuddy/pc19a`（登记后由 Copilot **单独写**；WorkBuddy 并行改动走独立分支） |
| 交付 SHA | `3ba8c70`、`b732f26`、`f8628a3`、`2d0d8c3`、`c531184`、`be6e0ac`（14:05–17:24） |
| 整卡认领 | **仍归 WorkBuddy**（`workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a`） |
| 复审 | 本会话独立复审；C1 终审须由未参与该六提交者执行 |

> **一处需人类确认的差异**：`env/agents.md` 中 agent 名为 `copilot`，而提交作者名为 `zhn-copilot <copilot@zhn-tbxg2iah-win>`（未带三段式账号段 `~zhn-x-w`）。本登记按 agent 名 `copilot` 归并，Git 作者串原样保留；是否要求 Copilot 改用 `copilot@zhn-tbxg2iah-win~zhn-x-w` 署名，请人类确认。

## 4. 本方边界行为

- 本轮仅执行 C6 授权范围内的 E1 与限范围 E4，**未**创建/修改 unit、**未**安装二进制、**未**启停任何服务。
- 未触碰 `crates/**`、`Cargo.toml`/lock、`native/**`、`services/linux/**`；本轮仅在**独立文档分支**新增两份 `docs/` 文件，任务分支 `agent/workbuddy/pc19a` 未写入。
- 未碰他人未提交改动、未代提交、未强 rebase（R5）；密码未写入任何文件、日志或记忆（R1）。
- 未改 `global/` 规范正文（R4）；未改动项目仓 git 配置（避免影响 Copilot 正在使用的身份）。

## 5. 署名问题（须人类确认）

项目仓当前 git 身份为 `zhn-copilot <copilot@zhn-tbxg2iah-win>`（`git config user.name/user.email`）。因此本方此前三个文档提交的作者被记为 zhn-copilot：

| 提交 | 时间 | 实际撰写方 | 记录的作者 |
|---|---|---|---|
| `8539372` | 12-11 08:53 | workbuddy | `zhn-copilot <copilot@zhn-tbxg2iah-win>` |
| `434554b` | 12-11 09:12 | workbuddy | `zhn-copilot <copilot@zhn-tbxg2iah-win>` |
| `7de7397` | 12-11 17:34 | workbuddy | `zhn-copilot <copilot@zhn-tbxg2iah-win>` |

更早的 `62badaa`（12-10 19:00）与 `99f759d`（12-10 19:19）作者为 `zhn-workbuddy <workbuddy@zhn-tbxg2iah-win>`，可见身份在 12-10 20:08（`bc366a9`）前后被改为 copilot。

**本轮处置**：新提交用 `git -c user.name='zhn-workbuddy' -c user.email='workbuddy@zhn-tbxg2iah-win'` 显式署名，**未改动仓库配置**，**未重写已推送历史**（R5）。请人类确认：① 是否要求 Copilot 改用三段式 `copilot@zhn-tbxg2iah-win~zhn-x-w` 署名；② 上述三个提交是否需要补记作者更正（建议以追加说明方式，不重写历史）。

