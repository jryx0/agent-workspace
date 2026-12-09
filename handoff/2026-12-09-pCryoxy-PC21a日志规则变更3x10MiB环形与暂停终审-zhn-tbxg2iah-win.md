---
project: pCryoxy
card: PC-21a
author: antigravity@zhn-tbxg2iah-win~zhn-x-w
model: Gemini 4 Neon
recipient: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch（调度/代行 PC-02 补充批复） & codex@hzh-mac-b~hzh-mb-m#pc21a（返修实施）
base: pCryoxy origin/main 0245b56ea260805b2253dfefd972e9f3bed1e143
branch: agent/codex/pc21a（当前已推 5215416，暂停终审）
supersedes_ruling: f64b380（仅覆盖 L-1/L-2/L-3 日志滚动与容量规则；PC-21a 认领权不变）
date: 2026-12-09 16:50 UTC+8
---

# PC-21a 日志规则变更（3×10 MiB 环形）与暂停终审

## 1. 现状核对与暂停终审

- 已核对项目仓 Gitee `agent/codex/pc21a` 提交 `521541651af2458845d36731485395cd137a2376`、`main` 仍在 `0245b56ea260805b2253dfefd972e9f3bed1e143`，共享仓送审交接 `b8679ffcf4af85c980451814ce8bb20371b379e6` 已双推；`PC-21a` 保持 `doing`，继续由 `codex@hzh-mac-b~hzh-mb-m#pc21a` 持有。
- 因人类于 2026-12-09 变更日志写入规则，现**暂停对 `5215416` 的 Anthropic 独立终审**：先由调度代行 PC-02 补批契约与实现细则，再交 Mac Codex 在 `agent/codex/pc21a` 原分支返修后重新送 Anthropic 独立终审。

## 2. 人类新裁定（覆盖 12-07 L-1/L-2/L-3 与 12-09 10 MiB 共享硬停）

1. **双流独立 3 槽位**：系统运行日志（`runtime-1.log`～`runtime-3.log`，写入仍受 `core_settings.logToFile` 开关控制）与结构化访问日志（`access-1.jsonl`～`access-3.jsonl`）各自独立维护 3 个日志文件，保持隐私边界与开关隔离；中转文件 `core-access.log` 规则不变。
2. **取消按日切分与 3 天过期**：完全取代按本地自然日分文件与 3 自然日过期清理，改为纯按大小 3 槽位环形循环，不再依赖本地时区换算与跨日清理。
3. **单文件 `10 MiB` 软阈值与循环覆盖**：单文件阈值 `10 MiB`（`10,485,760` 字节，测试可注入）；写完当前完整行不截断，当活跃槽位文件大小 `> 10 MiB`（允许略超 10 MiB）时切至下一槽位：写槽 1 满 → 写槽 2 满 → 写槽 3 满 → **删除槽 1 并写入新槽 1** → 槽 1 满 → **删除槽 2 并写入新槽 2** → 槽 2 满 → **删除槽 3 并写入新槽 3** 依次循环（常态下不因容量上限停写，每流约保留 2 个满旧文件 + 1 个活跃文件）；进程重启后继续写入当前活跃槽位。

## 3. 待调度（代行 PC-02）补充批复项

1. 修订 `cf6e1ad` 冻结的 DTO 契约：`LogRotatePolicy`（原仅 `Daily`，需改为或增补 `Size` 及默认值）、`LoggingSettingsDto`（取消按日后 `retention_days` / `max_total_bytes` 或单文件/槽位字段口径与默认值）、`StartupCleanupMode`（默认不再按日过期后的语义与默认值）。
2. 确认是否回退 `b739622` 中仅为本地时区引入的方案 A 依赖改动（`crates/runtime-host/Cargo.toml` 的 `Win32_System_Time` 与 Unix `libc = "=0.2.191"` 及 `Cargo.lock` +1 行），恢复零 Cargo 改动。
3. 冻结重启恢复当前活跃槽位的确定性规则（在遵守 C21a-18 不落盘状态文件前提下，或若需其他策略）、旧单文件（`runtime.log`、`access.jsonl.1`/`access.jsonl`）向 `1..3` 槽位的 L-5 迁移细则，以及 `docs/{01,02,05,06,BUILD}.md` 修订口径与新测试矩阵。

## 4. 边界说明

- 本次仅在共享仓登记人类裁定并暂停终审，未修改 `~/source/pCryoxy` 任何源码、分支或依赖，不转移 `PC-21a` 认领权。
