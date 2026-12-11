# PC-19a 隔离虚机就绪与 E1/E2/E4 操作清单送审

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a` ｜ 2026-12-11 17:40 UTC+8 ｜ model: MiniMax-M4
- 状态：**E1/E2/E4 清单已提交待逐项批准；E5 继续暂停。PC-19a 保持 doing，未合入未结卡。**
- **本文不是实施授权。**

## 1. 隔离目标机四项回填（齐备）

| 项 | 值 |
|---|---|
| 1 标识 | 宿主 `ZHN-TBXG2IAH`（Win11 LTSC 26100）／虚机 `Ubuntu`（主机名 `ubuntu-24045-server`，Gen2）／Ubuntu 24.04.5 LTS／内核 `6.8.0-155-generic`／systemd 255（`255.4-1ubuntu8.18`）／8 vCPU / 3.8 GiB / 根 61 GB；SSH，MAC `00-15-5D-28-8A-0C`，`Default Switch` NAT；普通账户仅 `zhn-vu`(uid=1000) |
| 2 检查点 | **`clean-baseline`**（Standard，15:11:52）；恢复耗时 **1 分钟内**；可启动、可 SSH 登录；探针 `/root/rollback-probe` 已消失（`sudo id` 对照排除误判） |
| 3 专用性 | 专用测试机（仅 `zhn-vu` 一个普通账户、698 包、无桌面、仅监听 22 与本地 53） |
| 4 root 执行人 | **`workbuddy@zhn-tbxg2iah-win~zhn-x-w`**（`env/agents.md`、`memory/devices/_devices.md` 三段均已登记；人类显式指定，非自取） |

虚机边界复核：`pcryoxy` 账户不存在、无 `pcryoxy` unit —— E1/E2/E4 均未触碰。

**IP 会漂移**：恢复后 DHCP 重分配（`172.31.174.68` → `172.31.170.191`），须按 MAC 用 `Get-NetNeighbor` 重新定位。

## 2. 交付

- **项目分支**：`7de7397226aa5134dd39846ef6ab7560f93979ca`（持锁提交推送 `be6e0ac..7de7397`；`ls-remote` 复核远端任务分支同值，项目 `main` 仍 `48ed4d0`）。新增 `docs/PC19a-隔离虚机E1E2E4操作清单.md`（15,932 B，UTF-8 无 BOM + LF，`git diff --check` 通过）。
- 清单含 E1 账户、E2 unit 启停、E4 数据根与权限，每项写明**执行命令、验收项、回滚方式**；回滚基准 `clean-baseline`。

## 3. E2 硬阻塞（须先裁定）

**仓库与分支均无 Linux daemon 二进制产物**（`git ls-tree -r HEAD` 无 `pcryoxy-daemon`／`target/release`／`.so`），而 README 第 2 步要求安装它。README 已记录 `systemd-analyze verify` 返回 1（`Command ... is not executable`）。

故 **E2 启停／重启／崩溃恢复验收在二进制来源裁定前无法执行**。三选项：A 虚机内构建（需装 Rust，另行审批）／B 宿主提供产物（需说明构建环境与校验值）／C 先用 stub 验证 systemd 生命周期（verify 返回 0）。**C 不等于验收通过** —— 验证不了逆序停机、`MemoryDenyWriteExecute` 下桥 `dlopen`、非 root 硬门。

## 4. 边界偏离（须人类裁决，本方只陈述事实）

分支已由 `zhn-copilot <copilot@zhn-tbxg2iah-win>` 推进 6 个提交（14:05–17:24），改动 `crates/daemon-server/src/linux_runtime.rs`、`crates/runtime-host/src/{relay,host,lib}.rs`，新增 `LinuxBridgeGate` 等公开符号。**交接单「`crates/**` 零改」已不成立。**

与既有裁定三处不符：① 第七轮裁定「实施白名单尚未生效，未授权实施」，而这些文件属 §11.3 候选表第 7、8、12 行（宿主所有者归属），**该表未签认**；② 落点 2 的跨 crate 接口**须列入会签**，仓内未见会签记录；③ 防撞键为「项目 + 任务ID」，PC-19a 认领者为 workbuddy，copilot 在同一分支提交。

本方未触碰这些改动、未代提交、未强 rebase（R5）。**是否追认、是否要求回退、是否需独立终审，须人类裁决；裁决前 E1/E2/E4 申请不因 R2 已实施而自动生效。**

> 提交明细、改动规模、新增符号清单与本方 R5 行为记录见 `handoff/notes/2026-12-11-pCryoxy-PC19a分支现状与边界偏离详证-zhn-tbxg2iah-win.md`。

## 5. 其他待决

- **E5 定义未找到**：现有文档仅见「E4/E5 继续暂停」表述。待确认后另行申请。
- `main.rs` 退出码映射仍须 **PC-10 会签**。
- 虚机凭据与宿主完全隔离，禁止从宿主复制 `config/` 到虚机。
