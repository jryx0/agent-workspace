---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#gate1
model: gpt-6.2-sol（OpenAI，作者）；编排会话 claude-opus-5.5（Anthropic，仅 T2 自检/拉取/防撞核查/事后复核）
date: 2026-12-06
status: doing
---

# PC-00b-gate1 认领与设计

- 基座 `origin/main 53bda7d`；分支 `agent/copilot/pc00b-gate1`；独立于主树开发。
- Windows 从系统文件夹 API 取当前用户的 LocalAppData，固定锁为 `pCryoxy-tests\pc03-native-fixture.lock`。不由环境变量、工作树、PID 或 Cargo 输出目录决定。
- 逐级无跟随地打开锁目录及祖先，拒绝重解析点；用同样方式打开常规单链接文件；持有不共享删除的句柄，任何进程都不清理或抢占锁文件。
- 测试级保护覆盖 Credential Manager 测试条目，不存放或接触生产凭据；共享用例可并行，清理用例取排他。子进程仍由父进程在握锁期间启动并等待，不再取锁。
- WSL/Linux 夹具在各自文件目录隔离，不使用 Windows Credential Manager；不创建跨平台公用锁。Android 不运行该测试模块。
- 双脚本在任何 Cargo 步骤前检查本树前端依赖；缺失即报错，不自行安装。人类本轮未授权前端安装，完整 7/7 留终审复跑。
