---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-12-05
status: handover-to-dispatch-session
---

# pCryoxy 调度与审核交接（给新的调度审核会话）

## 现状

- `origin/main` = `53bda7d64776cc42fd26d32d5603eda42b7283f4`；主工作树本地 `main` 已同步、工作区干净（8 个 clientIp 脏文件按人类 22:09 指令还原，内容已由 `PC-15a-ux7` 入主干）。
- 41 张主卡：20 张 P0 已完成，16 张 P0 待结，5 张 P1 未开始；另有 7 张 UX 子卡已完成。今日合入 `PC-18a`（`ec9c9ab`）、`PC-12a`（`8ff3dc8`）、`PC-15a-ux7`（`53bda7d`）。
- 没有 `doing` 卡，pCryoxy 无挂起项。

## 待办（按顺序）

1. `PC-18b`、`PC-13a`、`PC-21a` 三张卡的前置申请：提示词已交人类分发，均尚未提交。`PC-18b` 此前从未有人提交过申请。
2. 批复顺序与并行约束：`PC-13a` 只动 `crates/core-updater`，可与其他卡并行实施；`PC-18b` 与 `PC-21a` 都会动 `crates/runtime-host`，批复时必须划清文件分界，或让 `PC-21a` 实施排在 `PC-18b` 合入之后。
3. 需人类裁定的事项，批复前先收齐：
   - `PC-21a`：API v1.3 的 `AccessLogDto` 没有来源地址字段，`SourceAppKind` 也没有局域网来源；`clientIp` 是否进入新 DTO，及其保留、清理、导出策略；ADR-03 隐私条款需相应修订。
   - `PC-13a`：预发布渠道的准入与兼容门槛（G-03，人类确认后冻结）。
4. 建议向人类提议一张门禁小卡：让 `secure-store` 跨进程测试夹具的锁全机唯一，并让 `tools/check-all.ps1` 在缺前端依赖时报错而不是自行安装。目前两个 worktree 不能同时跑门禁。

## 已知证据缺口

- `PC-18a` 的 os error 232 重建路径只有代码审查证据，旧提交上未能稳定复现失败。
- `PC-15a-ux7` 的核心回环收敛只有配置层证据，未做真实网卡监听探测和双机实测。

## Agent 与模型（仅有的观察）

- 实施和门禁只能在 `zhn-tbxg2iah-win` 上做；`codex@hzh-mac-b` 没有 Rust 和 pnpm，`gemini` 云端未启用。
- 作者与审核方用不同厂商的模型。已见记录：`PC-15a-ux7` 作者 gpt-6.2-astra，一轮通过；`PC-12a` 复验 antigravity Gemini 4 Carbon (High)。其余会话未标模型，没有更多可比数据。

[审核操作手册：环境、命令、合入与清理](notes/2026-12-05-pCryoxy-审核操作手册.md)
