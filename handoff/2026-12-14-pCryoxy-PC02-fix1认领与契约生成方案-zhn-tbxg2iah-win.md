---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc02-fix1
model: Gemini 4 Neon (High)（设计）/ Gemini 4 Flash（执行）
---

# PC-02-fix1 认领与契约生成方案（仅提案阶段·摘要）

> 完整 55 命令逐项对照表、运行时缺陷证据、生成代码设计与验证矩阵详证见：
> `notes/2026-12-14-pCryoxy-PC02-fix1契约生成方案详证-zhn-tbxg2iah-win.md`。

## 1. 认领与前置核验

- **认领提交**：共享仓 `79a30f77cb12b9fd140fb630fa7fe6b52885938c`（`PC-02-fix1 | todo → doing`，仅提案阶段）。
- **前置核验**：`PC-02`（`78cf16612b97d0026ea73da429a1b8b51adf0d4c` / `90aa591`）经 `git merge-base --is-ancestor` 退出 `0` 确认在 `origin/main` `60d5e50afa838354b187359e3d148775a651b08e` 内；三路防撞（分支/worktree/提交 grep）全 0；`memory/suspended.md` 中 `pCryoxy` 零挂起。
- **基座对照**：`48ed4d0..60d5e50` 仅含 `PC-15a-perf1` 三 UI 索引文件，`plugin-sdk` / `proto.lock` / `contract.ts` / `generated.ts` 零变化。主工作树 `2efc399`（`pc18b-fix1`）未触碰，未建实施 worktree。

## 2. 55 命令精确差集（`public_dto.rs` vs `contract.ts`）

- **Rust `Command::ALL`**：55 项唯一命令；`requires_revision` = **24**、`is_query` = **20**、互斥重叠 = **0**、两者均否 = **11**。
- **TS `ui/src/api/contract.ts`**：`REVISIONED_COMMANDS` = **21**、`QUERY_COMMANDS` = **17**、多余项 = **0**、前缀顺序 100% 一致。
- **精确 6 处漏项**：
  - `REVISIONED_COMMANDS` 缺 3 项：`logging_settings_set`、`logs_cleanup`、`logs_export`（导致 `client.ts:104` 误发 `expectedRevision: null` 被后端拒为 `InvalidInput`，且 Mock 漏检版本冲突与写冻结）。
  - `QUERY_COMMANDS` 缺 3 项：`logs_query`、`logs_stats`、`logging_settings_get`（导致 Mock 漏检非 null `expectedRevision` 拒绝）。

## 3. 单一来源生成与锁更新边界

- **`public_dto.rs` 零改动**：`Command::ALL`、`name()`、`requires_revision()`、`is_query()` 均已是 `pub const`，无需修改 Rust 契约或 wire 协议。
- **生成路径**：扩展 `crates/plugin-sdk/examples/generate_types.rs`，遍历 `Command::ALL` 在 `ui/src/api/generated.ts` 导出 `CommandMetadata`、`COMMANDS`、`COMMAND_METADATA`（附不变量断言）。
- **TS 派生**：`ui/src/api/contract.ts` 改为从 `"./generated.ts"` 派生 `REVISIONED_COMMANDS` 与 `QUERY_COMMANDS`，保持导出类型与下游调用点零改动。
- **锁更新边界**：新增零外部依赖脚本 `tools/update-ts-lock.mjs`（支持 `--check`），仅刷新 `crates/plugin-xray/proto.lock` 中 `typescript.files` 已有 3 条记录的 `sha256`（`public_dto.rs` 摘要保持 `40ddc0f2…` 不变，仅更新 `generate_types.rs` 与 `generated.ts`）；`files` / `descriptor` / `goBindings` / `methods` 零字节改动。

## 4. 待核准事项（D1–D4）与未测项

- **D1**：确认实施基座取 `origin/main` `60d5e50afa838354b187359e3d148775a651b08e`。
- **D2**：核准 `generated.ts` 新增 `CommandMetadata` / `COMMANDS` / `COMMAND_METADATA` 及 `contract.ts` 使用 `"./generated.ts"` 导入。
- **D3**：核准 `tools/update-ts-lock.mjs` 仅更新 `typescript.files` 3 项摘要；并预先授权实施树 `~/source/pCryoxy.wt/antigravity-pc02-fix1` 执行离线 `corepack pnpm install --frozen-lockfile --offline`。
- **D4**：`contract.ts:77` `decimal()` 未限制 `u64::MAX`，默认保持不动，请确认是否维持。
- **未测项**：本轮为纯只读提案阶段，`generate_types`、`update-ts-lock.mjs`、`check-proto.mjs`、`command-flags.test.mjs` 与 `tools/check-all.ps1` 均尚未执行。
- **下一责任人**：请契约与锁负责人 / G / 人类核准 D1–D4 后放行实施；实施完成后将交不同会话独立复验。