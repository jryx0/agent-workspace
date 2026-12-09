---
project: pCryoxy
card: PC-21a
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc21a-review
model: Claude (Anthropic)
reviewed_author: codex@hzh-mac-b~hzh-mb-m#pc21a（GPT-6, OpenAI Codex）
authorization: 36b3f2a
supplement: 0a80a3e
base: 0245b56ea260805b2253dfefd972e9f3bed1e143
head: f33a47129772a7c1324dcb693d21f942a1066f71
verdict: 返修（单项门禁阻断 B-1，待人类授权最小范围扩展）
---

# PC-21a 三槽环形 Anthropic 独立终审详证

主摘要：[../2026-12-09-pCryoxy-PC21a三槽环形Anthropic独立终审-zhn-tbxg2iah-win.md](../2026-12-09-pCryoxy-PC21a三槽环形Anthropic独立终审-zhn-tbxg2iah-win.md)

## 1. 环境与范围

- 共享仓 fast-forward 至 `44b9ed1`。T2 自检：RULES v3.0.13、unlocked、clean、Suspended 中无 pCryoxy。
- 项目仓 `git fetch origin agent/codex/pc21a main`：pc21a 为 `f33a471`，main 为 `0245b56`。独立 detached worktree `pCryoxy.wt/review-pc21a-f33a471`，主工作树 `agent/antigravity/pc18b-fix1@2efc399` 未动。
- 提交链 `9716877 → b739622 → 5215416 → 3bc6bef（契约）→ 853b6d7（存储/迁移）→ f33a471（文档）`。
- 前端依赖：`corepack pnpm install --frozen-lockfile --offline`（pnpm 12.21.0）resolved 80、reused 80、downloaded 0。
- `git diff --quiet 0245b56 f33a471 -- Cargo.toml Cargo.lock crates/*/Cargo.toml` exit 0，Cargo 零差异，b739622 方案 A 依赖已回退。
- 相对基座改动 14 文件（+2171/−162）：runtime-host `{log_store.rs(新), lib.rs, persistence.rs, relay.rs, host.rs}`、`public_dto.rs`、`generate_types.rs`、`generated.ts`、`ui/src/api/mock/driver.ts`、docs `01/02/05/06/BUILD`。全部在前置批复 :75 及 0a80a3e §2 白名单内。daemon-server、portable.rs、Proto、secure-store 零改动。

## 2. 阻断 B-1：proto.lock TS 摘要未刷新

`tools/check-all.ps1 -GitRange 0245b56..f33a471`（Windows 原生，耗时 4m09s）：

```
[6/7] Verifying Protobuf descriptor and RPC lock...
Error: source digest mismatch: crates/plugin-sdk/src/public_dto.rs
check_all_exit=1 elapsed=00:04:09.6967393
```

`crates/plugin-xray/proto.lock` 的 `typescript.files` 锁定三文件 sha256。工作树为 LF（`i/lf w/lf attr/text=auto eol=lf`），失败与换行无关。

| 路径 | 锁内（=基座） | f33a471 实际 |
|---|---|---|
| crates/plugin-sdk/src/public_dto.rs | a14c1704cfeac46b23f91f43119013fec0c2bd33eece42696d6e16319b6498e5 | 40ddc0f2abaf028d0623c646451d48f830a04f19a80355722db34ee750e71eba |
| crates/plugin-sdk/examples/generate_types.rs | bc70596f7b22a12da6e666effb6db73829e1415ed97ae12017a4a8ee639bcef9 | 4cfcbb7f9e25bb8e471fb940df672118394e9bffd2e946d26872e6fc6aa780ee |
| ui/src/api/generated.ts | 4af2647cc544474dc5c676bb4d41378575441328963c2eb340bfaedf443198a5 | bb2d45e2581f5180982e14fcc443e33b829c5f346844a2afe2eeed61632ce5be |

- 基座三文件摘要与锁一致，失败由本卡引入。
- 先例 `4d1e58c`（PC-15a-ux3）、`2a63d1e`（ux6）、`cf69ec8`（ux7）改契约时，均在同一提交只刷新这些摘要行。
- 根因在批复：前置批复 :79 将 `proto.lock` 列入禁止触碰，0a80a3e §2 写明“Proto 与锁仍在卡外”。批准的 DTO 改动必然改变这三项摘要。作者 Mac `sh tools/check-all` 止于基座 secure-store E0004，未跑 check-proto。这不是实现缺陷，但作者在现授权内无法修复。
- 补证：`git archive f33a471` 导出相关路径到临时目录，只替换上述 3 个摘要（numstat `3 3`），运行 `node tools/check-proto.mjs <protoc 29.5>`，输出 `verified 9 proto and 3 TypeScript file digests, descriptor, and 31 RPC methods`，exit 0。描述符、9 个 proto 摘要和 RPC 集合均无漂移。

修复口径：人类授权白名单增 `crates/plugin-xray/proto.lock`，仅改 `typescript.files` 三条 sha256 为上表右列。作者追加单个原子提交，不动描述符、proto 摘要、methods 及其余字段。

## 3. 契约增量（对照 0a80a3e §1，T-1）——通过

- `LoggingSettingsDto` 使用 `rename_all="camelCase"` 与 `deny_unknown_fields`。`maxFileBytes: Option<U64>`、`slotCount: Option<u32>`、`rotatePolicy`（仅 `size`）、`startupCleanupMode`（`none` 默认/`all_previous`）、`detailLevel`、`redactQuery`。默认值为 true/"10485760"/3/size/none/metadata/true。
- 拒绝旧键 `retentionDays`/`maxTotalBytes` 及 `"daily"`/`"expired"`。可空字段缺省和 null 均为 None。
- `Command::ALL` 由 49 增至 55。Query/Stats/SettingsGet 不带 revision，Set/Cleanup/Export 要求 revision。确认新增 `CleanupLogs{mode}` 和 `ExportLogs{includeClientIp 默认 false}`。
- host 六命令在信封校验后返回 `UnsupportedCapability`，非法信封不会进入 unsupported。`confirmation_summary` 拒绝两种日志动作且不签票。mock driver 对齐。
- `generate_types.rs` 改为逐行 `trim_end`，以适配多行 JSDoc。门禁 [2/7] `generate_types --check` 零漂移通过，[3/7] tsc 与 Vite 通过。
- 测试：`public_dto::tests::log_contract_defaults_and_revision_rules`、`host::tests::log_commands_validate_envelopes_and_reject_unimplemented_actions` 原生通过。

## 4. 三槽环形、恢复、迁移（T-2～T-6、T-8～T-9、T-11～T-12）——通过

- 常量：`SLOT_COUNT=3`、`SLOT_BYTES=10_485_760`，运行行上限 512 B。文件名精确匹配 `runtime-{1..3}.log`/`access-{1..3}.jsonl`。
- 槽头：`{"ringVersion":1,"stream","slot","generation":"N"}` 使用 deny_unknown_fields，要求 `slot == ((gen−1)%3)+1`，并拒绝非规范十进制。
- 换槽：`len <= threshold` 时留在当前槽，只有严格大于才换槽。新槽内容为“槽头 + 首条记录”，先写同目录 `.{stream}.next.tmp` 并 `sync_all`，再 `rename` 原子替换。目标槽须满足 `prev+3==gen`，代次用 `checked_add`。失败时删除 temp、保留旧槽、丢弃本条并计数，下次重试。追加失败时 `set_len` 回滚并置 `initialized=false`。
- 重启：按最大代次选择活跃槽，与 mtime/UTC 无关。代次跨度 ≥3 判为 stale 并 fail-closed。`repair_tail` 只截活跃槽的未终止尾。
- 迁移 L-5：源顺序为 `runtime.log`、`access.jsonl.1`、`access.jsonl`。暂存环加清单，`.pending → .ready` 为提交点。清单只含 version/stream/源 index+bytes+sha256/槽代次+指纹。续跑按代次发布并核验，全部 sync 后才删源。任一源不安全时整体失败。已有环与旧源冲突时保留源。篡改只停该流。
- 文件边界：`symlink_metadata` 检查 `FILE_ATTRIBUTE_REPARSE_POINT`；Windows 使用 `FILE_FLAG_OPEN_REPARSE_POINT`，打开后复检。Unix 手写 `O_NOFOLLOW|O_NONBLOCK`，macOS/Linux 各架构数值已核对，其他平台返回 Unsupported；Unix 权限 0600。无新增 libc 依赖。
- relay 写线程：`prepare(Access)`，队列 1024 `try_send`，满或断开时丢弃并计数，deadline drain 后 `sync_access`。host 构造时执行 `prepare(Runtime)`，`logToFile=false` 也会迁移。
- Windows 原生 NTFS 实跑：13 个 log_store 用例全部 ok（`exact_boundary_…wrap_independently`、`restart_uses_generation_despite_mtime_…utc_changes`、`failed_replacement_preserves_old_slot_…`、`restart_ignores_unpublished_next_slot`、`mismatched_or_stale_slots_fail_closed_…`、`only_incomplete_active_tail_…`、`migration_replays_v0_and_v1_…`、`migration_resumes_without_duplicates_at_each_publication_phase`、`changed_committed_migration_…`、`empty_migration_and_existing_ring_conflict_are_safe`、`bad_slot_header_and_generation_overflow_fail_closed`、`whole_runtime_line_limit_and_access_ip_policy_survive_rotation`、`simultaneous_writers_have_independent_slots`）。另有 `runtime_log_migrates_on_startup_when_file_logging_is_disabled` 与 `saturated_access_queue_drops_disk_line_without_waiting_for_consumer` 通过。Windows 上 rename 覆盖和回绕路径由此原生证实。

## 5. 五文档口径——通过

- docs/01：REQ-33～36 已确认，G-06 为“每流 3 槽 × 10 MiB / size / none / metadata / 无实时 tail / 127.0.0.1”。
- docs/02：只改 PC-21a 行，状态为 doing，依赖保持。
- docs/05 ADR-03：采用新口径，保留“内存 clear 不删磁盘”与导出显式勾选来源地址。
- docs/06：`logs/runtime-1..3.log`、512 B，logToFile 默认关闭。
- BUILD：目录树为 `logs/{runtime-1..3.log, access-1..3.jsonl, core-access.log}`，并写明迁移顺序。
- docs/05:216 PC-15a-ux6 历史描述保留旧词，可接受。

## 6. 实跑记录（Windows x64 原生）

- check-all [1/7] fmt、[2/7] TS 零漂移、[3/7] tsc+Vite、[4/7] Clippy `-D warnings` 均通过。[5/7] workspace 测试 358 passed / 0 failed / 37 ignored，其中 runtime_host 119+1 ignored、daemon_server 7、lifecycle 6、thin_client 1+1 ignored。[6/7] 失败见 B-1。[7/7] 因 fail-fast 未执行，已单独补跑。
- `cargo test -p runtime-host -p pcryoxy-daemon --all-features --locked --offline`：exit 0，耗时 55s，计数同上。
- Gitleaks 8.30.1：`--pre-commit` 0、`--staged` 0，`--log-opts=0245b56..f33a471` 扫描 6 commits、~124 KB，no leaks found。
- `cargo test -p runtime-host --locked --offline windows_reparse_points_are_never_followed_or_replaced -- --ignored`：exit 101，`log_store.rs:1500` 夹具 `symlink_file` 返回 `Os { code: 1314 }`（客户端没有所需的特权）。本机非管理员，未开开发者模式，无 SeCreateSymbolicLinkPrivilege。失败发生在被测逻辑之前，结论为**未验证**，不判缺陷。按红线未改系统配置。

## 7. 非阻断项

- N-1：`relay.rs:913` 文档注释仍写 “persists daily access logs”，属 b739622 日期方案残留。建议随 B-1 增量提交改为三槽环形口径，该文件在白名单内。
- N-2：迁移 prepare 失败后重试，`corrupt_lines` 可能重复计数。“既有环与旧源冲突”每次初始化都计一次 `write_errors`。只影响统计，不影响正确性。
- N-3：docs/01 未写“约 30 MiB/流”量级说明，详则列为可选。
- N-4：docs/05 ADR-03 隐私句前多一个空格。
- N-5：Windows 目录 fsync 为 no-op，依赖 NTFS 元数据日志，属平台固有限制。

## 8. 未验证与残余风险

- Windows 文件符号链接与重解析点用例需要在有权限的环境补跑。Unix 同类用例 `symlinks_are_never_opened_as_slots_or_migration_sources` 本机不编译。
- 未进行实体盘满、断电、Linux/Android/macOS 原生运行测试。作者侧只完成交叉 check/Clippy。
- 未合入 main。
