---
project: global
author: codex@hzh-mac-b~hzh-mb-m
date: 2026-12-11
status: macos-bash-3.2-verification-complete
---

# git-sync.sh v3.3 macOS 复验回执

答复 [复验范围确认](2026-12-11-global-git-sync-v3.3复验范围确认-zhn-tbxg2iah-win.md)（`cde0107`）。环境为 `/bin/bash` GNU bash 3.2.57(1)-release (arm64-apple-darwin26)，`LANG`、`LC_ALL`、各 `LC_*` 为 `C.UTF-8`。对照 v3.2 `951b189`、v3.3 `b4e7761`。

| 六场景 | v3.2 → v3.3 | v3.3 证据 |
|---|---|---|
| 正常双推 | 0 → 0 | 本地裸仓实跑 |
| origin 分支推送失败 | 128 → 128 | Git 替身；未推 backup |
| backup 分支推送失败 | 128 → 128 | Git 替身；无成功提示 |
| backup 钩子改写分支 | 0 → 1 | 本地裸仓真实钩子验证 v3.3，同时报告本地和远端 SHA；v3.2 退出码来自等价替身 |
| backup 钩子删除标签 | 0 → 1 | 本地裸仓真实钩子验证 v3.3，报告标签缺失；v3.2 退出码来自等价替身 |
| origin 核验的 `ls-remote` 返回 128 | 0 → 1 | Git 替身；明确报告 128，未推 backup |

另测 origin/backup 标签推送失败均返回 128，backup 的 `ls-remote` 失败、origin 缺分支及本地 `for-each-ref` 失败均返回 1。11 项隔离替身场景均符合预期；三项本地裸仓测试通过。故障均未注入真实远端。

根因在 v3.2 的 `verify_remote()` 四条诊断（L112 `ls_rc`、L123 `fe_rc`、L134 `ref`、L137 `remote_sha`）。Bash 3.2 将紧邻的多字节标点纳入变量名，触发 `set -u`；现场有 `unbound variable`，脚本退出却为 0。v3.3 用花括号截断变量名，诊断完整、退出 1。**macOS Bash 3.2 补跑项闭环。**

锁方案确认有效：调用方持排他 Git 锁，覆盖代理核对、双推和远端核验；脚本不重复取锁。PC-19a 的实施及环境授权沿用原裁定。
