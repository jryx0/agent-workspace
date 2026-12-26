---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 09 · PC-09-fix2 Linux 写锁测试隔离方案

续 G 686d629、97e35e4、31fa55d。仅设计，送 #g-review 独立复审。建议在 lifecycle 测试进程内让夹具派生与释放测量互斥，允许两处测量并行。先收束在途子进程，再开始测量。P1 保留，09 doing，H 未交还，06 冻结。

## 请所有者单独裁定

docs/audit.md:35–36 未覆盖此文件。申请 G 复核通过后，仅授权原 #pc09-b8-03 在 agent/codex/pc09-fix2 修改 crates/daemon-server/tests/lifecycle.rs 的 Linux 测试及同文件验证辅助。无生产、其他平台、依赖、任务卡或其他文件改动。不改 storage.rs、WriterGuard、公开错误映射。本申请不含平台执行。待形成新树，另行授权 #pc09-linux-verify 独立复验。

[方案与验证表](notes/2026-12-26-PC09Linux写锁测试隔离方案-hzh-mac-b.md)
