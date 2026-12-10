---
project: pCryoxy
card: PC-19a
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
date: 2026-12-10
status: claimed-doing
---

# PC-19a 认领与批复接收

对应 [前置申请](2026-12-10-pCryoxy-PC19a前置申请-zhn-tbxg2iah-win.md)（共享仓 `300e88b`）与
[前置批复](2026-12-10-pCryoxy-PC19a前置批复-hzh-mac-b.md)（共享仓 `9615e97`，codex@hzh-mac-b~hzh-mb-m）。
本文件记录终端执行方的认领与批复落地，**不改动批复内容**。

## 批复逐条接收

| 项 | 批复 | 终端执行 |
|---|---|---|
| B1 | **A2** | 真实数据面接线先向宿主所有者提交最小改动与逐文件白名单，审批前**不动** `runtime-host/**`；回环夹具验证结果一律标注「夹具验证」 |
| B2 | **C3** | 先与 PC-10 确定 `service.rs`、`main.rs`、拟议 `platform.rs` 的入口签名、文件归属与落地顺序；本卡先做已获批独占文件与测试夹具 |
| B3 | **D1** | 已复查认领与挂起 → 登记 `doing` → 建 `agent/workbuddy/pc19a` + `~/source/pCryoxy.wt/workbuddy-pc19a`；主工作树检出状态保留 |
| B4 | 放行 **E3**，暂缓 E1/E2/E4/E5 | 仅在 E3 范围内启用 WSL：原生盘一次性导出副本 + 合成数据，允许调整夹具自身权限；WSL 内不建第二份 Git 工作区；账户、既有目录归属、systemd 安装/操作、人工点验一律不执行 |
| B5 | **F1 允许 / F2 保持** | `wsl.exe` 限 E3 范围，受阻即报告；Git 锁继续有效、不清理，按现行流程等锁，超 60 秒停手上报 |

## 认领前防撞复查（2026-12-10 18:18–18:22）

- 项目记忆 `memory/projects/pCryoxy.md` 按 `PC-19a` 全文检索：仅第 623 行（PC-18b 旁述）与第 678 行（本会话前置申请行），**无 `doing` 认领行**。
- `memory/suspended.md`：2 项 active 均属 `prnmgt`（S2 / S3），**pCryoxy 0 挂起**。
- `git ls-remote origin`：无 `*pc19*` / `*pc10*` / `*pc20*` 分支。
- 基座实查 `origin/main` = `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（`48ed4d0`，2026-12-10 16:25:45），与前置申请一致。
- 共享仓已 `pull --rebase` 至 `9615e97`，工作区干净，无 `.compact-lock`。

## 已执行动作

1. 以文件排他句柄取 `~/.agent-tools/run/git.lock`（0 秒获得），执行
   `git worktree add ~/source/pCryoxy.wt/workbuddy-pc19a -b agent/workbuddy/pc19a origin/main`，退出 0。
2. worktree 状态：分支 `agent/workbuddy/pc19a`，HEAD = `48ed4d0`，`git rev-list --count HEAD..origin/main` = 0。
3. 主工作树 `~/source/pCryoxy` 仍停在 `agent/antigravity/pc18b-fix1`，**未触碰**（R5）。
4. 项目记忆追加 `doing` 认领行（第 679 行），旧行未改。

## F2 补记：前置申请提交时未取锁

按批复要求按事实补记：前置申请提交 `300e88b`（2026-12-10 18:05:28）时**未取** `~/.agent-tools/run/git.lock`。
当时该锁为 0 字节、mtime 2026-12-09 11:51，`ps` 未见活动 git 进程；本会话误按「存在性锁」判断为陈旧而直接提交。
本次认领提交已改按现行流程（`handoff/notes/2026-12-05-pCryoxy-审核操作手册.md` 第 33 行：以独占方式打开该文件，
占用则等待，超 60 秒停手上报）取锁，0 秒获得。锁文件未删除、未改名。

## 本轮实施范围（受批复约束）

- **可做**：已获批独占文件（`services/linux/**` 等）、测试夹具、WSL E3 范围内的编译与夹具验证。
- **不可做**：`runtime-host/**` 任何改动（待宿主所有者审批）；系统账户创建、既有目录归属变更、
  systemd 安装与启停、任何面向真实目录的 `chown`/`chmod`、人工点验。
- **待办（B1=A2）**：向宿主所有者提交 Linux 真实数据面最小改动方案与逐文件白名单，
  须说明复用入口、真实 SOCKS5/HTTP 验证方式、对 Windows 的影响。

## 结卡条件

真实 SOCKS5/HTTP 转发仍为结卡条件（批复原文）；夹具验证结果不得替代该项。
