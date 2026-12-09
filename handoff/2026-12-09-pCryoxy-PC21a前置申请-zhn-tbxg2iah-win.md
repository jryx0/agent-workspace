---
project: pCryoxy
card: PC-21a
author: gemini@gemini-cloud~zhn-g-c（云端初稿） / antigravity@zhn-tbxg2iah-win~zhn-x-w#pc21a（接力核验与修订）
model: 云端初稿 Gemini (gemini@gemini-cloud~zhn-g-c)；接力核验 Gemini 4 Neon (High) / 落盘 Gemini 4 Hydrogen
base: origin/main 0245b56ea260805b2253dfefd972e9f3bed1e143
relay: conversation-direct/pc21a-preflight-20261209
status: pre-application-submitted（待调度代行 PC-02 审批与人类 L-3 确认，未编码）
---

# PC-21a 前置申请摘要（本地结构化日志域与按日滚动存储引擎）

> 本申请由云端 `gemini@gemini-cloud~zhn-g-c` 按 `v3.0.13 S5.4c` 对话直出起草，本机 `antigravity` 按 `S5.4d` 对照 `origin/main`（`0245b56`）实码核验并修正编译、契约、卡界与事实偏差。本轮**零源码/依赖/生成物改动**。`PC-18b` 已合入 `main`（`659839e`），本卡仅待前置批复与人类 L-3 确认。详证见 [PC-21a前置申请详证](notes/2026-12-09-pCryoxy-PC21a前置申请详证-zhn-tbxg2iah-win.md)。

## 1. 契约步摘要与待裁定 4 项

- **命令与 DTO 增量**：`crates/plugin-sdk/src/public_dto.rs` `Command::ALL` 由 49 扩至 55（新增 `logs_query` / `logs_stats` / `logging_settings_get` 查询类与 `logging_settings_set` / `logs_cleanup` / `logs_export` 修订类），新增 `ConfirmationRequest::{CleanupLogs, ExportLogs}` 与对应 DTO。`host.rs` 本卡先对 6 条新命令返回 `ErrorCode::UnsupportedCapability`，由 `PC-21b` 接入真实处理器；`generated.ts` 经 `generate_types --write` 重生成并过 `--check`，`proto.lock` 零改动。
- **待调度（代行 PC-02 所有者）与人类裁定 4 项**：
  1. **`SourceAppDto.pid` 类型**：API v1.3 写 `string | null`，现行 `ConnectionLogEntry.pid` 为 `Option<u32>`（`public_dto.rs:1073`）；建议批复 `Option<u32>`（与既有保持一致）或改 `Option<U64>`。
  2. **`LogRotatePolicy` 收窄**：按人类 L-2「每日一文件」裁定，由 API v1.3 的 `"daily" | "size" | "daily_and_size"` 收窄为仅 `Daily`（`"daily"`）。
  3. **`ErrorCode` 5 个候选**：`LogStorageUnavailable` / `LogStorageFull` / `LogQueryInvalid` / `LogCleanupDenied` / `LogExportFailed`（API v1.3 §4）是在本卡同步冻结，还是延后至 `PC-21b`？
  4. **L-3 1 GiB 容量护栏（人类确认）**：确认默认 `1 GiB`（`1,073,741,824 B`）总容量上限；超限先删最旧非当日文件，仍超限当日停写并递增可见丢弃计数，不阻塞数据面。

## 2. 运行时步白名单与架构边界

- **零新增外部依赖**：`Cargo.toml`、`Cargo.lock`、`*.proto`、`descriptor.pb`、`contracts/core-lock.json` 与 `tauri-app/src/portable.rs` 均不动。
- **拟改动文件白名单（10 个文件，详见详证 §3）**：
  - 契约与生成物：`crates/plugin-sdk/src/public_dto.rs`、`crates/plugin-sdk/examples/generate_types.rs`、`ui/src/api/generated.ts`
  - 运行时共享日志引擎与接线：`crates/runtime-host/src/log_store.rs`（新增）、`crates/runtime-host/src/lib.rs`、`crates/runtime-host/src/persistence.rs`、`crates/runtime-host/src/relay.rs`、`crates/runtime-host/src/host.rs`
  - 文档同步：`docs/05-架构决策记录-PC00c.md`、`docs/BUILD.md`、`docs/01-需求总表.md`、`docs/02-任务卡总表.md`（仅状态列）
- **两流共引擎**：`runtime-YYYY-MM-DD.log`（单条 ≤ 512 B）与 `access-YYYY-MM-DD.jsonl` 共用 `log_store.rs` 按日滚动/3 自然日保留/启动及跨日清理/1 GiB 护栏/L-5 `mtime` 迁移组件，保持两条独立文件流与 `relay.rs` 唯一有界异步队列（1024）及 `PC-18a` shutdown/drain/join 契约；`daemon-server` 查询/导出处理器归 `PC-21b`。

## 3. 已验证 / 未验证

- **已验证**：`origin/main` `0245b56` 上 `public_dto.rs`、`generate_types.rs`、`persistence.rs`、`relay.rs`、`docs/{01,02,05,BUILD}.md` 实码位置与符号；`PC-18b` 已合入 `main`。
- **未验证**：任何 Rust/TS 编译、单测、`generate_types` 重生成、门禁与实机运行（均待批复后实施阶段实测）。
