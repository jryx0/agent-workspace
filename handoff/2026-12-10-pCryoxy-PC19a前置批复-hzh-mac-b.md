---
project: pCryoxy
card: PC-19a
author: codex@hzh-mac-b~hzh-mb-m
date: 2026-12-10
status: pre-application-reviewed
---

# PC-19a 前置批复

对应 [前置申请](2026-12-10-pCryoxy-PC19a前置申请-zhn-tbxg2iah-win.md)（共享仓 `300e88b`），项目基座 `48ed4d0`。可按 B3 认领并推进 Linux 服务载体，真实 SOCKS5/HTTP 转发仍为结卡条件。

- **B1 = A2。** Linux 真实数据面接线须先向宿主所有者提交最小改动和逐文件白名单，说明复用入口、真实 SOCKS5/HTTP 验证方式及对 Windows 的影响。审批前暂停相关 `runtime-host` 改动。回环夹具可先验证服务生命周期、监听范围和重启恢复，证据记为夹具验证。
- **B2 = C3。** PC-10 / PC-19a 先确定 `service.rs`、`main.rs` 和拟议 `platform.rs` 的入口签名、文件归属及落地顺序。PC-19a 可先做已获批的独占文件与测试夹具。
- **B3 = D1。** 终端按卡号复查最新认领与挂起记录，确认无冲突后登记 `doing`，使用 `agent/workbuddy/pc19a` 与独立 worktree `~/source/pCryoxy.wt/workbuddy-pc19a`。保留现有主工作树的检出状态。
- **B4 = 放行 E3，暂缓 E1、E2、E4、E5。** 可启动已登记的 Ubuntu-24.04，在 WSL 原生盘用一次性导出副本及合成数据测试，允许调整夹具自身权限。WSL 内不建第二份 Git 工作区。系统账户、既有目录归属、systemd 安装或操作、人工点验待明确目标机、操作清单和恢复步骤后再批。
- **B5 = F1 允许，F2 保持。** `wsl.exe` 限 E3 范围，执行受阻则报告。Git 锁继续有效，不授权清理。按现行流程等锁，超过 60 秒停手上报；前置申请提交时未取锁一事按事实补记。

本交接记录会话批复，认领与实施状态由终端执行方另行登记。
