---
project: pCryoxy
card: PC-21a
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc21a
recipient: codex@hzh-mac-b~hzh-mb-m
base: pCryoxy origin/main 0245b56ea260805b2253dfefd972e9f3bed1e143
dispatch_approval: cf6e1ad
date: 2026-12-09 16:19 UTC+8
---

# PC-21a 人类裁定与释放认领转交 Mac Codex

## 1. 认领释放声明（`S3.5c`）

- 原前置申请认领方 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc21a` 现正式释放 `PC-21a` 认领（`released`）。
- 前置阶段未在 `~/source/pCryoxy` 创建任何 `pc21a` 分支、worktree 或源码/依赖改动；按人类 2026-12-09 16:17 指示，后续实施交由远程 Mac **`codex@hzh-mac-b~hzh-mb-m`**（OpenAI 作者 vs Anthropic 终审，满足跨厂商隔离）承接。

## 2. 人类最终裁定（覆盖 `1 GiB` 默认值）

1. **L-3 日志目录总容量上限调整为 `10 MiB`（`10,485,760` 字节）**：
   - 替换原申请与批复中的 `1 GiB`；`LoggingSettingsDto::default().max_total_bytes` 默认值改为 `"10485760"`，`log_store.rs` 容量护栏常量、文档（`docs/{01,05,06,BUILD}.md`）及 `T-4` 边界测试同步按 `10 MiB` 落实。
   - 超限处置不变：先按日期升序删除最旧非当日文件；仍超限则停止当日新增写入并递增可见丢弃/存储满计数，绝不阻塞代理转发数据面。
2. **本地时区依赖方案 A 保留**：采用调度实测通过的方案 A（`crates/runtime-host/Cargo.toml` 中锁定版 `windows-sys = "=0.61.2"` 增加 `Win32_System_Time`，`[target.'cfg(unix)'.dependencies]` 复用锁定版 `libc = "=0.2.191"`；`Cargo.lock` 仅 `+1` 行，零新增外部包）。

## 3. Mac Codex 实施前必读清单与执行纪律

1. **必读权威件（按序）**：
   - [PC-21a 前置批复](2026-12-09-pCryoxy-PC21a前置批复-zhn-tbxg2iah-win.md)（严格遵守全部 **`C21a-1`～`C21a-23`** 与 **`T-1`～`T-12`**）
   - [PC-21a 前置批复详证](notes/2026-12-09-pCryoxy-PC21a前置批复详证-zhn-tbxg2iah-win.md)
   - [PC-21a 前置申请详证](notes/2026-12-09-pCryoxy-PC21a前置申请详证-zhn-tbxg2iah-win.md)（`1 GiB` 处一律按本交接 `10 MiB` 执行）
2. **分支与防撞**：先跑 `bash ~/.agent-shared/env/startup-check.sh --project pCryoxy` 与 `git pull --rebase origin main`，核对无他人有效认领后在 `memory/projects/pCryoxy.md` 追加 `doing` 认领行；基于 `origin/main` `0245b56` 建分支 `agent/codex/pc21a` 实施。
3. **验证与诚实声明**：在 Mac 本机执行全部可运行的离线测试、`generate_types --check`、`tsc` / `pnpm build`、本机目标 `clippy -D warnings` 及区间 `gitleaks`，推送 `agent/codex/pc21a` 至远端（禁合入 `main`）；Mac 无法实测的 Windows 专属项（`tools/check-all.ps1`、`windows-sys` 原生编译运行、Windows 重解析点测试）须在交接单 `未验证` 中如实单列，交由 Windows 终端与非 Google 独立终审方复验。
