---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc02-fix1
model: Gemini 4 Neon (High)（设计）/ Gemini 4 Flash（执行）
---

# PC-02-fix1 契约生成方案详证（仅提案阶段）

> 对应派工单：`handoff/notes/2026-12-14-pCryoxy-G下一批派工单-hzh-mac-b.md` 第 33–35 行（用户派工序号 `07`）。
> 对应矩阵：`handoff/notes/2026-12-14-pCryoxy-G正式任务矩阵-hzh-mac-b.md` 第 64 行与第 79 行（`†`）。
> 本轮仅做只读核验、认领登记（`79a30f77cb12b9fd140fb630fa7fe6b52885938c`）与方案提交；**未修改项目仓库、未创建 worktree、未安装依赖、未修改生成物或锁文件**。

---

## 1. 前置核验与基座对照证据

1. **前置任务 `PC-02` 已合入主干**：
   - `git merge-base --is-ancestor 78cf16612b97d0026ea73da429a1b8b51adf0d4c 60d5e50afa838354b187359e3d148775a651b08e` → 退出码 `0`。
   - `git merge-base --is-ancestor 90aa591 60d5e50afa838354b187359e3d148775a651b08e` → 退出码 `0`。
2. **三路防撞全空**：
   - `git branch -a --list "*02-fix1*"` → 0 匹配。
   - `git worktree list | grep -i 02-fix1` → 0 匹配。
   - `git log --all --grep="02-fix1" --oneline` → 0 匹配。
   - `memory/suspended.md` 中 `pCryoxy` 挂起数：0（全局仅 `prnmgt` S2/S3）。
   - `memory/projects/pCryoxy.md` 写前拉取至 `45476c6573330155a511d7df1a8511d2ed9d9347`，仅存第 738 行 `todo` 历史登记，现已追加认领提交 `79a30f77cb12b9fd140fb630fa7fe6b52885938c`。
3. **基座对比（`48ed4d0` vs `60d5e50`）**：
   - G 正式设计冻结基座：`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`。
   - 当前 `origin/main`：`60d5e50afa838354b187359e3d148775a651b08e`。
   - `git diff --stat 48ed4d0..60d5e50` 仅包含 `PC-15a-perf1` 的 3 个文件（`tests/contracts/health-index.test.mjs`、`ui/src/state/health-index.ts`、`ui/src/state/store.ts`），**`crates/plugin-sdk/`、`crates/plugin-xray/proto.lock`、`ui/src/api/contract.ts`、`ui/src/api/generated.ts`、`tools/` 均零差异**。
4. **主工作树隔离**：
   - `C:\Users\Zhn_X\source\pCryoxy` 当前停留在 `2efc3994e7c1c3763ff5faf938ac55eb4493b0a6`（`agent/antigravity/pc18b-fix1`），本卡不触碰；获批实施时新建独立工作树 `~/source/pCryoxy.wt/antigravity-pc02-fix1`（分支 `agent/antigravity/pc02-fix1`）。
5. **本机工具链基线（已实测存在）**：
   - `cargo 1.100.0 (3acc79c0c 2026-11-05)` / `rustc 1.100.0 (0ef1bc386 2026-11-09)`（`~/.agent-tools/runtimes/rust/`，`RUSTUP_AUTO_INSTALL=0`）
   - `node v22.23.4`（`~/.workbuddy/binaries/node/versions/22.23.4-6/node.exe`）
   - `libprotoc 29.5`（`~/.agent-tools/venvs/copilot/protoc-29.5-win64/bin/protoc.exe`）
   - `gitleaks 8.30.1`（`~/.agent-tools/bin/gitleaks.exe`）

---

## 2. `Command::ALL`（55 项）全量分类与 Rust-vs-TS 逐项差集

### 2.1 汇总统计（基座 `60d5e50` 实算）

- **Rust `Command::ALL`（`crates/plugin-sdk/src/public_dto.rs:1611-1667`）**：声明 55 项，唯一 55 项。
- **`requires_revision`（写操作，必带合法 u64 `expectedRevision`）**：Rust **24** 项 vs TS `REVISIONED_COMMANDS`（`ui/src/api/contract.ts:10-32`）**21** 项。
  - 前 21 项顺序完全一致；TS 多余 **0** 项；TS 漏 **3** 项：
    1. `logging_settings_set`
    2. `logs_cleanup`
    3. `logs_export`
- **`is_query`（查询操作，必须 `expectedRevision: null`）**：Rust **20** 项 vs TS `QUERY_COMMANDS`（`ui/src/api/contract.ts:35-53`）**17** 项。
  - 前 17 项顺序完全一致；TS 多余 **0** 项；TS 漏 **3** 项：
    1. `logs_query`
    2. `logs_stats`
    3. `logging_settings_get`
- **互斥校验**：`requires_revision && is_query` 重叠 **0** 项。
- **两属性均为 `false`（`expectedRevision` 可为 `null` 或合法 u64 字符串）**：**11** 项：
  `app_open_data_dir`, `node_traffic_reset`, `connection_logs_clear`, `probe_start`, `runtime_set`, `update_apply`, `core_rollback`, `operation_cancel`, `confirmation_open`, `events_open`, `events_close`。

### 2.2 漏项导致的真实运行时缺陷

1. **`ui/src/api/client.ts:104`**：`expectedRevision: REVISIONED_COMMANDS.has(command) ? this.stamp.configRevision : null`。由于 `logging_settings_set`、`logs_cleanup`、`logs_export` 缺失，前端调用时发送 `expectedRevision: null`，会被真实后端 `Request::validate_envelope`（`public_dto.rs:1805`）直接以 `InvalidInput` 拒绝。
2. **`ui/src/api/mock/driver.ts:737-747`**：
   - 上述 3 个写命令在 Mock 中绕过 `REVISIONED_COMMANDS`，丢失 `expectedRevision === null` 拒绝、`revision_conflict` 校验及 `writesFrozen -> disk_memory_diverged` 校验。
   - 上述 3 个读命令（`logs_query`、`logs_stats`、`logging_settings_get`）在 Mock 中绕过 `QUERY_COMMANDS`，当携带合法非 null `expectedRevision` 时未被拒绝（真实后端 `public_dto.rs:1806` 会返回 `InvalidInput`）。

### 2.3 全量 55 项对照表

| # | Rust 变体 | Wire 名称 | `requires_revision` | `is_query` | TS `REVISIONED` | TS `QUERY` | 分类 | 差异 |
|---:|---|---|---:|---:|---:|---:|---|---|
| 1 | `AppSnapshot` | `app_snapshot` | False | True | False | True | query | 一致 |
| 2 | `AppOpenDataDir` | `app_open_data_dir` | False | False | False | False | optional | 一致 |
| 3 | `RuntimeLogsSnapshot` | `runtime_logs_snapshot` | False | True | False | True | query | 一致 |
| 4 | `NodesList` | `nodes_list` | False | True | False | True | query | 一致 |
| 5 | `NodeTrafficSnapshot` | `node_traffic_snapshot` | False | True | False | True | query | 一致 |
| 6 | `NodeTrafficReset` | `node_traffic_reset` | False | False | False | False | optional | 一致 |
| 7 | `ConnectionLogsSnapshot` | `connection_logs_snapshot` | False | True | False | True | query | 一致 |
| 8 | `ConnectionLogsClear` | `connection_logs_clear` | False | False | False | False | optional | 一致 |
| 9 | `ImportSubmit` | `import_submit` | True | False | True | False | revisioned | 一致 |
| 10 | `ImportFromFile` | `import_from_file` | True | False | True | False | revisioned | 一致 |
| 11 | `ConflictsList` | `conflicts_list` | False | True | False | True | query | 一致 |
| 12 | `ConflictResolve` | `conflict_resolve` | True | False | True | False | revisioned | 一致 |
| 13 | `NodeCredentialsReplace` | `node_credentials_replace` | True | False | True | False | revisioned | 一致 |
| 14 | `NodeCredentialsReveal` | `node_credentials_reveal` | False | True | False | True | query | 一致 |
| 15 | `NodeDetailGet` | `node_detail_get` | False | True | False | True | query | 一致 |
| 16 | `NodeUpdate` | `node_update` | True | False | True | False | revisioned | 一致 |
| 17 | `NodesRemove` | `nodes_remove` | True | False | True | False | revisioned | 一致 |
| 18 | `SubscriptionsList` | `subscriptions_list` | False | True | False | True | query | 一致 |
| 19 | `SubscriptionUpsert` | `subscription_upsert` | True | False | True | False | revisioned | 一致 |
| 20 | `SubscriptionNodesSet` | `subscription_nodes_set` | True | False | True | False | revisioned | 一致 |
| 21 | `SubscriptionSettingsSet` | `subscription_settings_set` | True | False | True | False | revisioned | 一致 |
| 22 | `SubscriptionRefresh` | `subscription_refresh` | True | False | True | False | revisioned | 一致 |
| 23 | `GroupsList` | `groups_list` | False | True | False | True | query | 一致 |
| 24 | `GroupUpsert` | `group_upsert` | True | False | True | False | revisioned | 一致 |
| 25 | `GroupRemove` | `group_remove` | True | False | True | False | revisioned | 一致 |
| 26 | `RulesGet` | `rules_get` | False | True | False | True | query | 一致 |
| 27 | `RulesReplace` | `rules_replace` | True | False | True | False | revisioned | 一致 |
| 28 | `RoutingRulesetsGet` | `routing_rulesets_get` | False | True | False | True | query | 一致 |
| 29 | `RoutingRulesetsSet` | `routing_rulesets_set` | True | False | True | False | revisioned | 一致 |
| 30 | `ActiveProxyTargetGet` | `active_proxy_target_get` | False | True | False | True | query | 一致 |
| 31 | `ActiveProxyTargetSet` | `active_proxy_target_set` | True | False | True | False | revisioned | 一致 |
| 32 | `HealthSettingsSet` | `health_settings_set` | True | False | True | False | revisioned | 一致 |
| 33 | `CoreSettingsGet` | `core_settings_get` | False | True | False | True | query | 一致 |
| 34 | `CoreSettingsSet` | `core_settings_set` | True | False | True | False | revisioned | 一致 |
| 35 | `TunSettingsGet` | `tun_settings_get` | False | True | False | True | query | 一致 |
| 36 | `TunSettingsSet` | `tun_settings_set` | True | False | True | False | revisioned | 一致 |
| 37 | `ProbeStart` | `probe_start` | False | False | False | False | optional | 一致 |
| 38 | `RuntimeSet` | `runtime_set` | False | False | False | False | optional | 一致 |
| 39 | `RuntimeRestartCore` | `runtime_restart_core` | True | False | True | False | revisioned | 一致 |
| 40 | `ConfigExportBackup` | `config_export_backup` | True | False | True | False | revisioned | 一致 |
| 41 | `ConfigImportBackup` | `config_import_backup` | True | False | True | False | revisioned | 一致 |
| 42 | `UpdatesCheck` | `updates_check` | False | True | False | True | query | 一致 |
| 43 | `UpdateApply` | `update_apply` | False | False | False | False | optional | 一致 |
| 44 | `CoreRollback` | `core_rollback` | False | False | False | False | optional | 一致 |
| 45 | `OperationGet` | `operation_get` | False | True | False | True | query | 一致 |
| 46 | `OperationCancel` | `operation_cancel` | False | False | False | False | optional | 一致 |
| 47 | `ConfirmationOpen` | `confirmation_open` | False | False | False | False | optional | 一致 |
| 48 | `EventsOpen` | `events_open` | False | False | False | False | optional | 一致 |
| 49 | `EventsClose` | `events_close` | False | False | False | False | optional | 一致 |
| 50 | `LogsQuery` | `logs_query` | False | True | False | False | query | **TS QUERY_COMMANDS 漏项** |
| 51 | `LogsStats` | `logs_stats` | False | True | False | False | query | **TS QUERY_COMMANDS 漏项** |
| 52 | `LoggingSettingsGet` | `logging_settings_get` | False | True | False | False | query | **TS QUERY_COMMANDS 漏项** |
| 53 | `LoggingSettingsSet` | `logging_settings_set` | True | False | False | False | revisioned | **TS REVISIONED_COMMANDS 漏项** |
| 54 | `LogsCleanup` | `logs_cleanup` | True | False | False | False | revisioned | **TS REVISIONED_COMMANDS 漏项** |
| 55 | `LogsExport` | `logs_export` | True | False | False | False | revisioned | **TS REVISIONED_COMMANDS 漏项** |

---

## 3. 单一来源生成方案（零 `public_dto.rs` 改动、零 wire 变更）

### 3.1 为何不改动 `crates/plugin-sdk/src/public_dto.rs`

核验 `public_dto.rs:1610-1788` 确认：`Command::ALL: [Self; 55]`、`Command::name(self) -> &'static str`、`Command::requires_revision(self) -> bool`、`Command::is_query(self) -> bool` 已全部为 `pub const`。因此 `generate_types.rs` 可直接调用现有 Rust 公开 API，**`public_dto.rs` 保持零改动（SHA-256 `40ddc0f2abaf028d0623c646451d48f830a04f19a80355722db34ee750e71eba` 不变）**，不改变任何 wire 协议、DTO 字段或 Protobuf 定义。

### 3.2 `crates/plugin-sdk/examples/generate_types.rs` 生成扩展

在现有 `output.push_str(&typescript_command_contracts());` 之后，追加确定性生成的命令元数据函数 `typescript_command_metadata()`，遍历 `Command::ALL`：

1. 编译/生成期不变量断言：
   - 断言每个 `command` 满足 `!(command.requires_revision() && command.is_query())`；
   - 断言遍历数量等于 `Command::ALL.len()` 且无重复 `command.name()`。
2. 输出到 `ui/src/api/generated.ts` 末尾的精确 TypeScript 导出：
   - `export interface CommandMetadata { readonly requiresRevision: boolean; readonly isQuery: boolean; }`
   - `export const COMMANDS: readonly Command[] = [ ... ];`（按 `Command::ALL` 精确顺序输出全部 55 项）
   - `export const COMMAND_METADATA: Readonly<Record<Command, CommandMetadata>> = { ... };`（按 `Command::ALL` 顺序输出全部 55 项 `requiresRevision` / `isQuery` 布尔值）

### 3.3 `ui/src/api/contract.ts` 替换方案

移除手写的 21 项数组与 17 项数组，改为从 `"./generated.ts"` 导入 `COMMANDS` 与 `COMMAND_METADATA` 派生：

``ts
import {
  COMMANDS,
  COMMAND_METADATA,
  type ApiResult,
  type AppEvent,
  type Command,
  type CommandContracts,
  type Request,
} from "./generated.ts";

/** Derived from Command::ALL + Command::requires_revision in plugin-sdk/src/public_dto.rs. */
export const REVISIONED_COMMANDS: ReadonlySet<Command> = new Set<Command>(
  COMMANDS.filter((command) => COMMAND_METADATA[command].requiresRevision),
);

/** Derived from Command::ALL + Command::is_query in plugin-sdk/src/public_dto.rs. */
export const QUERY_COMMANDS: ReadonlySet<Command> = new Set<Command>(
  COMMANDS.filter((command) => COMMAND_METADATA[command].isQuery),
);
``

- **对下游零破坏**：`REVISIONED_COMMANDS`、`QUERY_COMMANDS` 导出名与类型 `ReadonlySet<Command>` 完全不变，`client.ts`、`mock/driver.ts`、`http.ts`、`tauri.ts` 均无需改动。
- **Node 原生测试与 TypeScript/Vite 兼容**：`tsconfig.json` 已启用 `"allowImportingTsExtensions": true` 与 `"noEmit": true`，Vite 原生支持 `.ts` 后缀导入；使用 `"./generated.ts"` 后，`tests/contracts/command-flags.test.mjs` 可直接在 Node v22+ 下导入 `ui/src/api/contract.ts`（若需跑通值导入而不触发类型擦除报错，`generated.ts` 含 `export type` 与 `export const`，Node 22.23.4 strip-types 行为将在实施期实测确认；若 Node 22.23.4 对 `interface`/`type` 需 Vite SSR 或 `--experimental-strip-types`，将按现有 `ui/src/api/client.test.mjs` 或直接 Node 测试规范处理并实测退出码 0）。

---

## 4. `crates/plugin-xray/proto.lock` 与 `tools/update-ts-lock.mjs` 锁更新边界

1. **当前 `proto.lock` 基线摘要（`60d5e50`，6783 B，LF）**：
   - `crates/plugin-sdk/src/public_dto.rs`: `40ddc0f2abaf028d0623c646451d48f830a04f19a80355722db34ee750e71eba`（实施后保持不变）
   - `crates/plugin-sdk/examples/generate_types.rs`: `4cfcbb7f9e25bb8e471fb940df672118394e9bffd2e946d26872e6fc6aa780ee`（实施后自动刷新）
   - `ui/src/api/generated.ts`: `bb2d45e2581f5180982e14fcc443e33b829c5f346844a2afe2eeed61632ce5be`（实施后自动刷新）
2. **`tools/update-ts-lock.mjs` 严格边界设计**：
   - 仅使用 Node 内置模块（`node:crypto`、`node:fs`、`node:path`），零新增依赖。
   - **路径白名单强校验**：`lock.typescript.files` 必须精确包含且仅包含上述 3 个路径，否则非零退出。
   - **最小差异更新**：仅替换 `typescript.files` 中对应条目的 `sha256` 64 位小写十六进制串（保持 `proto.lock` 现有缩进与 LF 行尾），支持 `--check` 只读校验模式。
   - **绝对禁区**：`schemaVersion`、`upstream`、`protoc`、`files`（9 个 proto/LICENSE）、`descriptor`、`goBindings`、`methods`（31 个 RPC）字节级零改动。

---

## 5. 白名单边界与实施后验证矩阵

### 5.1 允许写入白名单（严格按 G 任务矩阵 L64）

- `crates/plugin-sdk/examples/generate_types.rs`
- `ui/src/api/contract.ts`
- `tests/contracts/command-flags.test.mjs`
- `tools/update-ts-lock.mjs`（仅更新 `typescript.files`）
- 生成链自动产物：`ui/src/api/generated.ts`、`crates/plugin-xray/proto.lock`（仅 `typescript.files` 三条摘要）

**明确禁改**：`crates/plugin-sdk/src/public_dto.rs`、所有 `*.proto` / `descriptor.pb` / `*.pb.go`、`Cargo.toml` / `Cargo.lock` / `package.json` / `pnpm-lock.yaml`、`ui/src/api/{client,http,tauri,events}.ts`、`ui/src/state/**`、`docs/**`。

### 5.2 实施阶段验证命令（`RUSTUP_AUTO_INSTALL=0`）

1. **基线记录**：`cargo test --locked --offline -p plugin-sdk`。
2. **二次生成零漂移**：
   - `cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --write ui/src/api/generated.ts`（连续执行两次，对比字节/SHA-256 完全一致）
   - `cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --check ui/src/api/generated.ts`
3. **锁更新与 Proto 锁全量校验**：
   - `node tools/update-ts-lock.mjs` 与 `node tools/update-ts-lock.mjs --check`
   - `node tools/check-proto.mjs "C:/Users/Zhn_X/.agent-tools/venvs/copilot/protoc-29.5-win64/bin/protoc.exe"`
4. **专项契约测试 `tests/contracts/command-flags.test.mjs`**：
   - 从 `crates/plugin-sdk/src/public_dto.rs` 与 `ui/src/api/generated.ts` / `contract.ts` 交叉校验：55 个命令全集相等、`REVISIONED_COMMANDS` 与 `requires_revision` 24/24 全等、`QUERY_COMMANDS` 与 `is_query` 20/20 全等、互斥 0 重叠、剩余 11 项均不在两集合内。
   - **逐命令信封与错误覆盖（全部 55 项）**：
     - 24 个 revisioned 命令：`expectedRevision: null` 拒为 `invalid_input`；合法旧版本拒为 `revision_conflict`；`writesFrozen` 拒为 `disk_memory_diverged`；合法当前版本通过信封校验（注：`app_open_data_dir` 与 6 个日志命令在 MockDriver 业务层返回 `unsupported_capability`，测试将显式断言信封校验通过且未提前触发 `invalid_input` / `revision_conflict`）。
     - 20 个 query 命令：非 null `expectedRevision` 拒为 `invalid_input`；`null` 通过信封校验。
     - 11 个 optional 命令：`null` 与合法 u64 均通过信封校验，非法格式字符串（如 `"abc"` / `"-1"`）拒为 `invalid_input`。
     - 通用信封负测：非法 `apiVersion`（非 `1`）、非法 `requestId`（非 UUIDv4）拒为 `invalid_input`。
5. **Windows 完整统一门禁与区间扫描**：
   - `pwsh -NoProfile -File tools/check-all.ps1 -GitRange 60d5e50afa838354b187359e3d148775a651b08e..HEAD`（覆盖 fmt、DTO 零漂移、tsc + vite build、workspace clippy、parser 解耦 + workspace test、check-proto、working/staged/range gitleaks 7/7）。
6. **独立复验交接**：推送 `agent/antigravity/pc02-fix1` 后，按 G 派工单交不同会话（如 `GLM-5.2` 或其他独立复验会话）独立验证差异与门禁。

---

## 6. 待契约与锁负责人裁定项（D1–D4）

1. **D1（实施基座）**：确认实施分支 `agent/antigravity/pc02-fix1` 基于当前 `origin/main` `60d5e50afa838354b187359e3d148775a651b08e` 切出（相对 G 冻结 `48ed4d0` 仅含已合入的 `PC-15a-perf1` 三文件，契约与锁零差异）。
2. **D2（导出形状）**：核准在 `ui/src/api/generated.ts` 新增导出 `CommandMetadata`、`COMMANDS`、`COMMAND_METADATA`，并在 `ui/src/api/contract.ts` 使用 `from "./generated.ts"` 派生 `REVISIONED_COMMANDS` 与 `QUERY_COMMANDS`。
3. **D3（锁工具与新树前端依赖）**：核准新增 `tools/update-ts-lock.mjs`（仅更新 `proto.lock` 中 `typescript.files` 三项摘要）；并预先授权实施期新建独立工作树 `~/source/pCryoxy.wt/antigravity-pc02-fix1` 后，按 `docs/BUILD.md` 第 23 行执行离线 `corepack pnpm install --frozen-lockfile --offline`（验证下载数为 0）以运行 `tools/check-all.ps1`。
4. **D4（`contract.ts:77` `decimal()` 边界观察）**：`contract.ts:77` 当前使用 `BigInt(value)` 不限制 `u64::MAX`（`18446744073709551615`），而 Rust `decimal_u64` 会拒绝大于 `u64::MAX` 的数字。本方案默认**不改 `decimal()` 语义**，仅按需提示是否纳入本卡或留后续处理。