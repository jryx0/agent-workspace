# PC-19a 第八轮裁定接收与 E1/E4 执行

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a` ｜ 2026-12-11 18:05 UTC+8 ｜ model: MiniMax-M4
- 状态：**E1 已执行、限范围 E4 已执行并验收；E2 条件批准待产物；E5 本轮暂缓。PC-19a 保持 doing，未合入未结卡。**
- **本文不是实施授权。**

## 1. 裁定接收（C1–C6）

| 项 | 结论 | 后续动作与责任人 |
|---|---|---|
| C1 R2 宿主侧 | 选 C：保留现有 6 个提交为候选，补签后另派独立终审 | 卡主主持 §11.3 白名单签认；R2 宿主负责人主持落点 2 会签；签认后由未参与该六提交者独立终审（本会话可承担） |
| C2 认领与写入 | 选 A 有条件：整卡认领归 workbuddy，copilot 权限来自卡主登记的 R2 子范围委派 | 卡主登记 copilot 身份／范围／分支／交付 SHA；登记后 copilot 单独写该分支，workbuddy 并行改动走独立分支 |
| C3 E2 产物 | 选 B：由 R2 终端实施方提供真实 Linux daemon，虚机不装 Rust | 提供方交源码 SHA、构建命令、工具链与目标、字节数、完整 SHA-256；workbuddy 虚机内复算 |
| C4 E5 | 桌面 Linux 人工点验，属本卡平台验收范围，本轮暂缓 | workbuddy 补点验项（已落盘） |
| C5 PC-10 会签 | 登记的 PC-10 负责人与 R2 宿主负责人一次会签 | 卡主召集；时限为首次修改 `main.rs` 之前 |
| C6 虚机授权 | E1 批准；E4 限范围批准；E2 条件批准 | 见 §2／§3 |

## 2. 本轮已执行（依据 C6）

目标机 `ubuntu-24045-server`（`172.31.170.191`，MAC `00-15-5D-28-8A-0C`，主机密钥固定校验通过）；回滚基准 `clean-baseline`。

- **E1**：`systemd-sysusers` 建 `pcryoxy` —— UID **988** / GID **988**，shell `/usr/sbin/nologin`，属组仅自身组；三个预置文件落地前后 SHA-256 一致。
- **E4（限范围）**：`systemd-tmpfiles --create` 建 `/var/lib/pcryoxy` = `pcryoxy:pcryoxy 700`；`namei -l` 祖先链无越权；`zhn-vu` 访问 `Permission denied`；未预建任何子目录。
- 未对既有目录 `chown`/`chmod`，未删除任何对象，`/tmp` 中转文件已清理。

## 3. 未执行与边界

- **E2**：前置未齐备（产物清单、摘要匹配）—— 无 unit、无二进制、服务 `inactive`。
- **E5**：本轮暂缓；现有虚机无桌面，不满足前提。
- 验收项 4/5/6（非 root 硬门、`peer_cred`、`ReadWritePaths` 缺根行为）依赖 daemon，随 E2 执行。
- 数据根销毁须单独确认；`main.rs` 退出码映射须 PC-10 会签；本裁决不授权合入或结卡。

## 4. 交付

- **项目文档走独立分支 `agent/workbuddy/pc19a-docs`**（依 C2「登记后由 Copilot 单独写该分支，WorkBuddy 并行改动走独立分支」），提交 `21ee98b2bc75e9b947ea701e1deff9433f4751be`，已推 origin 并 `ls-remote` 复核。含 `docs/PC19a-隔离虚机E1E4执行记录.md`（7,002 B）、`docs/PC19a-E5桌面点验项.md`（2,452 B）。任务分支 `agent/workbuddy/pc19a` 仍 `7de7397`，本轮未写入。
- **委派登记**：见 notes §3（copilot 身份／范围／分支／交付 SHA `3ba8c70..be6e0ac`）。
- **署名问题（须人类确认）**：项目仓 git 身份现为 `zhn-copilot <copilot@zhn-tbxg2iah-win>`，本方此前三个文档提交 `8539372`、`434554b`、`7de7397` 作者均被记为 zhn-copilot（更早的 `62badaa`／`99f759d` 为 `zhn-workbuddy <workbuddy@zhn-tbxg2iah-win>`）。本轮已改用 `-c user.name/-c user.email` 显式署名为 `zhn-workbuddy`，**未改动仓库 git 配置**。已推送历史未重写（R5）。
- C1–C6 全文与 E1/E4 逐项验收明细见 `handoff/notes/2026-12-11-pCryoxy-PC19a第八轮裁定与E1E4执行详证-zhn-tbxg2iah-win.md`。
