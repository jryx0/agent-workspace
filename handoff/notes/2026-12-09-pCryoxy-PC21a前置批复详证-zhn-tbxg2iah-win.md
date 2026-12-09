---
project: pCryoxy
card: PC-21a
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: Anthropic Claude（会话内读不到具体版本号，请人类按模型选择器补记）
date: 2026-12-09 16:10 UTC+8
base: origin/main 0245b56ea260805b2253dfefd972e9f3bed1e143（共享仓 384da65）
parent: handoff/2026-12-09-pCryoxy-PC21a前置批复-zhn-tbxg2iah-win.md
status: 详证（审核证据），不含项目代码提交
---

# PC-21a 前置批复详证

## 0. 环境与隔离

- T2 自检：执行 `bash ~/.agent-shared/env/startup-check.sh --project pCryoxy`，通过（rules v3.0.13，pCryoxy 无挂起）。`git -C ~/.agent-shared pull --rebase origin main` 结果为 Already up to date，位于 384da65。
- 审核 worktree：`git -C ~/source/pCryoxy worktree add --detach ~/source/pCryoxy.wt/review-pc21a-pre-90937 0245b56`。所有试改均在此 worktree 内进行、不提交，审核完毕后整体删除。
- Rust 环境：`CARGO_HOME=~/.agent-tools/runtimes/rust/cargo`、`RUSTUP_HOME=~/.agent-tools/runtimes/rust/rustup`、`RUSTUP_AUTO_INSTALL=0`，所有命令带 `--locked --offline`。
- Node 环境：`~/.workbuddy/binaries/node/versions/22.23.4-6`。worktree 的 `node_modules` 以 junction 只读借用 `pCryoxy.wt/copilot-pc18a/node_modules`，两边 lockfile 与 0245b56 一致；审核结束后先删 junction，再删 worktree。
- 本机已装 Rust target：x86_64-pc-windows-msvc、x86_64-linux-android、aarch64-linux-android。**未装 linux-gnu。**
- 契约步试改的 5 个文件（`git diff --stat`）：

```text
 crates/plugin-sdk/examples/generate_types.rs |  18 ++
 crates/plugin-sdk/src/public_dto.rs          | 283 ++++++++++++++++++++++++++-
 crates/runtime-host/src/host.rs              |   8 +
 ui/src/api/generated.ts                      |  36 +++-
 ui/src/api/mock/driver.ts                    |  10 +
 5 files changed, 352 insertions(+), 3 deletions(-)
```

## 1. 申请 §1.2 DTO 原文编译失败

把申请 §1.2 原文落入 public_dto.rs（`True`、`Platform` 保持 0245b56 原状，不加 derive），执行 `cargo check -p plugin-sdk --all-features --locked --offline`，输出如下（经 `Select-String '^(error|warning: unused)|-->'` 过滤）：

```text
error[E0277]: the trait bound `Platform: Clone` is not satisfied
    --> crates\plugin-sdk\src\public_dto.rs:1156:9
error[E0369]: binary operation `==` cannot be applied to type `Platform`
    --> crates\plugin-sdk\src\public_dto.rs:1156:9
    --> crates\plugin-sdk\src\public_dto.rs:85:5
error[E0277]: the trait bound `True: Clone` is not satisfied
    --> crates\plugin-sdk\src\public_dto.rs:1229:9
error[E0369]: binary operation `==` cannot be applied to type `True`
    --> crates\plugin-sdk\src\public_dto.rs:1229:9
    --> crates\plugin-sdk\src\public_dto.rs:27:1
error[E0277]: the trait bound `True: Eq` is not satisfied
    --> crates\plugin-sdk\src\public_dto.rs:1229:9
    --> /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/core\src\cmp.rs:395:0
error: could not compile `plugin-sdk` (lib) due to 5 previous errors
```

原因：§1.2 给 `AccessLogDto` 派生了 `Clone, PartialEq`，它含 `platform: Platform`；给 `LoggingSettingsDto` 派生了 `Clone, PartialEq, Eq`，它含 `redact_query: True`。而 0245b56 中 `pub struct True;`（:27）与 `dto!{ pub enum Platform {...} }`（:85）都没有派生这些 trait。申请详证 §1.1 第 1 条称"编译修复（Eq + f64）"，只处理了 f64 问题。

**修正（C21a-1）**：在这两处加 `#[derive(Clone, Copy, PartialEq, Eq)]`。这两个类型的 TS 形态不变（`True` 以 `ts(type = "true")` 输出，`Platform` 为字符串联合）。

## 2. 契约步须同提交的仓内适配（C21a-10）

### 2.1 缺 host.rs 占位臂

先 `git checkout -- crates/runtime-host/src/host.rs`，再执行 `cargo check -p runtime-host --all-features --locked --offline`：

```text
error[E0004]: non-exhaustive patterns: `plugin_sdk::public_dto::Command::LogsQuery`, `plugin_sdk::public_dto::Command::LogsStats`, `plugin_sdk::public_dto::Command::LoggingSettingsGet` and 3 more not covered
    --> crates\runtime-host\src\host.rs:1898:28
    --> crates\plugin-sdk\src\public_dto.rs:116:5
error[E0004]: non-exhaustive patterns: `&ConfirmationRequest::CleanupLogs { .. }` and `&ConfirmationRequest::ExportLogs { .. }` not covered
    --> crates\runtime-host\src\host.rs:5200:47
    --> crates\plugin-sdk\src\public_dto.rs:942:5
error: could not compile `runtime-host` (lib) due to 2 previous errors
```

参考占位实现（审核试改，实施时须过 rustfmt）：

```diff
@@ -1947,2 +1947,8 @@ where
             Command::EventsClose => self.events_close(request).await,
+            Command::LogsQuery => self.unsupported(Command::LogsQuery, request).await,
+            Command::LogsStats => self.unsupported(Command::LogsStats, request).await,
+            Command::LoggingSettingsGet => self.unsupported(Command::LoggingSettingsGet, request).await,
+            Command::LoggingSettingsSet => self.unsupported(Command::LoggingSettingsSet, request).await,
+            Command::LogsCleanup => self.unsupported(Command::LogsCleanup, request).await,
+            Command::LogsExport => self.unsupported(Command::LogsExport, request).await,
@@ confirmation_summary
+            ConfirmationRequest::CleanupLogs { .. } | ConfirmationRequest::ExportLogs { .. } => {
+                return Err(ErrorCode::UnsupportedCapability);
+            }
```

- `unsupported`（host.rs:1966-1973）先执行 `decode_request::<Request<serde_json::Value>>` 校验信封，再返回 `Err(ErrorCode::UnsupportedCapability)`。
- `prepare_confirmation`（host.rs:5118-5122）在构造 `ConfirmationPrompt` 前调用 `confirmation_summary`，后者出错即返回 `api_err`，不会调用 `backend.confirm`，也不会签票。

### 2.2 缺 driver.ts 适配

先 `git checkout -- ui/src/api/mock/driver.ts`，再在仓根执行 `node ./node_modules/typescript/bin/tsc --noEmit`：

```text
tsc(no driver cases) exit=1
ui/src/api/mock/driver.ts(153,53): error TS2366: Function lacks ending return statement and return type does not include 'undefined'.
ui/src/api/mock/driver.ts(965,73): error TS2366: Function lacks ending return statement and return type does not include 'undefined'.
```

放回以下最小适配后输出 `tsc(with driver cases) exit=0`；0245b56 基线（未改 generated.ts）tsc 也是 exit 0。

```diff
@@ -168,2 +168,6 @@ function confirmationKey(req: ConfirmationRequest): string {
       return "import_backup";
+    case "cleanup_logs":
+      return `cleanup_logs:${req.mode}`;
+    case "export_logs":
+      return `export_logs:${req.includeClientIp}`;
   }
@@ -1161,2 +1165,8 @@ export class MockDriver implements Driver {
       case "app_open_data_dir":
+      case "logs_query":
+      case "logs_stats":
+      case "logging_settings_get":
+      case "logging_settings_set":
+      case "logs_cleanup":
+      case "logs_export":
         return this.err("unsupported_capability");
```

### 2.3 仓外消费点（PC-21a 不改，已核）

- `crates/daemon-server/src/gateway.rs` 的 `guarded_action`（约 :1163-1196）带 `_ => return None`，新增命令不会导致编译失败。PC-21b 须为 `LogsCleanup`/`LogsExport` 补确认与 revision 绑定。
- `crates/tauri-app/src/lib.rs` 的 `public_command!`（:285、:741）为显式白名单，新命令不暴露给 IPC，归 PC-21b。
- ErrorCode 的穷举消费点：`crates/secure-store/src/redact.rs:41-64`、`ui/src/api/errors.ts:3`（`Record<ErrorCode, string>`）、public_dto.rs 内 `ApiError::new`/`http_status`。这是延后 (c) 的依据。
- `Command::ALL` 的唯一迭代点在 public_dto.rs:2022（契约测试）。

## 3. 修正后整体验证

| 命令 | 结果 |
|---|---|
| `cargo clippy --workspace --all-targets --all-features --locked --offline -- -D warnings` | exit 0。需在 worktree 放占位 `ui/dist/index.html`，否则 tauri `generate_context!` 在 tauri-app/src/lib.rs:787 panic；check-all 在 :95 先构建 ui/dist |
| `rustfmt --check` 检查试改后的 public_dto.rs 与 generate_types.rs | 0 行差异 |
| `cargo test -p plugin-sdk --all-features --locked --offline` | 9 passed |
| `cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --write ui/src/api/generated.ts` 后 `--check` | exit 0；generated.ts +36 行；新增 18 个类型。另有 3 条 ts-rs "failed to parse serde attribute" warning，基线已存在 |
| `cargo test -p runtime-host -p pcryoxy-daemon --locked --offline` | exit 0，见下 |
| `tsc --noEmit` | exit 0（§2.2） |

`hosttests` 原样输出（节选 `test result` 行与末行）：

```text
daemon pkg=pcryoxy-daemon

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.23s
test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
Successfully processed 1 files; Failed processing 0 files
test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.92s
test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.25s
test result: ok. 103 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 9.22s
test result: ok. 0 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s
test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
test exit=0 elapsed=00:01:14.3853612
```

## 4. serde 探针 P1～P15

做法：在 worktree 内临时新建 `crates/plugin-sdk/tests/review_probe.rs`，执行 `cargo test -p plugin-sdk --all-features --test review_probe`；用后已删除。

| # | 输入 | 结果 | 结论 |
|---|---|---|---|
| P1 | `rotatePolicy:"size"` | 反序列化拒绝 | (b) 收窄生效 |
| P2 | `rotatePolicy:"daily"` | 成功 | — |
| P3 | `{"action":"export_logs"}` 无 `includeClientIp` | 原文：拒绝。加 `#[serde(default)]` 后：成功且为 false；generated.ts 零漂移 | C21a-2 |
| P4 | `{"action":"cleanup_logs","mode":"none"}` | 接受 | C21a-9：PC-21b 须拒绝 |
| P5 | `redactQuery:false` | 拒绝 | `True` 标记生效 |
| P6 | settings 的 `retentionDays:null`/`maxTotalBytes:null` | 解析为 None | C21a-7 |
| P7 | settings 缺这两个字段 | 成功，缺省等同 null | C21a-7 |
| P8 | `retentionDays:0`、`maxTotalBytes:"abc"` | 接受 | C21a-7：处理器须校验 |
| P9 | `LogsExportRequest` 缺 `includeClientIp` | 解析为 false | 与 P3 修正后一致 |
| P10 | `LogsQueryRequest` 缺 `limit` | 拒绝 | C21a-8 |
| P11 | `pid:4294967296`、`pid:"123"` | 均拒绝 | (a) fail-closed |
| P12 | `AccessLogDto` 的 `kind:"runtime"`、`platform:"android"` | 接受 | C21a-6：产出端约束 |
| P13 | `clientIp` 为 None 时序列化 | 字段不出现 | 与 `ConnectionLogEntry` 一致 |
| P14 | `errorCode` 为不在 `ErrorCode` 枚举中的字符串 | 拒绝 | C21a-17：磁盘 v1 不内嵌强类型 errorCode |
| P15 | `LoggingSettingsDto::default()` 序列化 | `{"enabled":true,"retentionDays":3,"maxTotalBytes":"1073741824","rotatePolicy":"daily","startupCleanupMode":"expired","detailLevel":"metadata","redactQuery":true}` | 默认值与 L-1/L-3 一致 |

## 5. 方案 A（本地时区）锁增量重放

改动 `crates/runtime-host/Cargo.toml`：windows-sys features 增加 `"Win32_System_Time"`，新增 `[target.'cfg(unix)'.dependencies] libc = "=0.2.191"`。执行结果：

```text
--- locked before lock update ---
error: cannot update the lock file C:\Users\Zhn_X\source\pCryoxy.wt\review-pc21a-pre-90937\Cargo.lock because --locked was passed to prevent this
help: to generate the lock file without accessing the network, remove the --locked flag and use --offline instead.
--- update lock offline ---
metadata exit=0
 Cargo.lock                     | 1 +
 crates/runtime-host/Cargo.toml | 5 ++++-
 2 files changed, 5 insertions(+), 1 deletion(-)
diff --git a/Cargo.lock b/Cargo.lock
index bce6285..0ca2037 100644
--- a/Cargo.lock
+++ b/Cargo.lock
@@ -2940,4 +2940,5 @@ dependencies = [
  "engine-scheduler",
  "getrandom 0.4.3",
+ "libc",
  "plugin-sdk",
  "plugin-xray",
--- check windows locked ---
    Checking runtime-host v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\review-pc21a-pre-90937\crates\runtime-host)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 4.13s
exit=0
--- check android locked ---
    Checking runtime-host v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\review-pc21a-pre-90937\crates\runtime-host)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 2.67s
exit=0
```

- 第一段说明：方案 A 的 Cargo.toml 改动必然连带 Cargo.lock 改动，因此申请"零 Cargo.toml/Cargo.lock"与 L-1"本地时区"不可兼得。
- windows-sys 0.61.2 的 `Win32_System_Time` 提供 `GetTimeZoneInformation`、`GetDynamicTimeZoneInformation`、`SystemTimeToTzSpecificLocalTime`。libc 0.2.191 已在锁内，并且是 secure-store、daemon-server 的直接依赖。
- 锁内另有 chrono 0.4.45、time 0.3.55、jiff 0.2.46、iana-time-zone 0.1.65，但 runtime-host 不依赖它们。若改用它们，需新增依赖边并经人类审批，本批复不采纳。
- 0245b56 的 runtime-host 无任何本地时区能力：`iso_utc`/`civil_from_days` 位于 host.rs:945-979，只做 UTC；Cargo.toml 中 windows-sys 已有 `Win32_System_Registry`，但 C21a-12 禁止用它读时区 bias。
- 先例：memory L433（PC-08a 同版本加 windows-sys feature）、L477（PC-14c 增边或改 feature 须逐项报批）、L580（PC-18b 调度批锁内边）。
- 重放后已执行 `git checkout -- Cargo.lock crates/runtime-host/Cargo.toml` 还原。

## 6. 实码与文档行号核验（0245b56）

- relay.rs：
  - :40-41 `ACCESS_LOG_NAME`/`ACCESS_LOG_ROTATED`
  - :42 `ACCESS_LOG_MAX_BYTES = 8 MiB`
  - :47-49 core-access 64 KiB / 1 MiB / 64 KiB 常量
  - :59 `WRITER_QUEUE = 1024`
  - :286-307 写线程 shutdown（取 sender、join、超时映射为 `DeadlineUnknown`）
  - :332-389 `write_access_log`（`symlink_metadata` 检查，超限 rename 为 `.1`）
  - :1262-1265 `non_loopback_ip`（`to_canonical()` 后判 `is_loopback`）
- recovery.rs:158、:183：`ConnectionRelay::new(Some(config.paths.logs_dir()))`。`HostConfig.connection_relay` 默认 true（host.rs:93）。
- host.rs:1383-1396：仅当 `core_settings.log_to_file` 时调用 `append_runtime_log`；首次失败推送一次 `LogStorageFailed`。`log_to_file` 默认 false（public_dto.rs:500）。
- persistence.rs:24-96：`append_runtime_log`/`open_log_file`（512 B、1 MiB 清空、拒绝链接）。
- public_dto.rs:1072-1088：`ConnectionLogEntry` 的 13 个线字段为 id、startedAt、endedAt、durationMs、clientIp?、processName、pid、target、network、outbound、uplinkBytes、downlinkBytes、status；其中 `pid: Option<u32>` 在 :1081。
- docs/05-架构决策记录-PC00c.md：
  - :222 PC-21a 条写有"7 天与 1 GiB 双保留上限、按日期/大小滚动……可查询的丢弃/磁盘满/权限失败状态"
  - :225 写有"旧 access.jsonl/.1 显式按旧版读取或受控迁移，未知版本拒绝并报告"
  - :226 隐私与平台条，含"Android 不提供日志页"，**无来源地址隐私句**
  - :227 写有"现有 8 MiB+单备份并非 7 天/1 GiB 保留策略"
  - 申请称应改 :222、:226，实际"7 天"表述在 :222、:227。
- docs/06-M2.5桌面体验与Xray配置规范.md：
  - :47 写有"只将非回环对端 IP 写入本地 `access.jsonl` 的 `clientIp`"，文件名将改变
  - :116 写有"`runtime.log`，单条最多 512 字节、文件最多 1 MiB，达到上限时清空后继续写入"，已被 L-2 取代
  - 这两行都不在申请白名单内。
- docs/BUILD.md:112、:117，docs/01-需求总表.md:49-52（REQ-33～36）与 :76（G-06），docs/02-任务卡总表.md:107（PC-21a 行）：与申请一致。

## 7. L-3 状态追溯

- memory:318（11-23）：人类确认 G-06 为"7 天与 1 GiB 双上限"。
- 12-07 handoff §4：人类 L-1 把保留期改为 3 天；L-3"1 GiB 总护栏及超限行为"标为"调度默认，待人类确认"。
- memory:625/626 仍为待确认；检索到 memory 末行 :639，其间无人类确认记录。
- 结论：L-3 仍须人类确认。允许附条件开工，但合入 main 前须有确认记录（批复 §3）。

## 8. 事件记录（R5 披露）

- 15:53:31（UTC+8，按 mtime）：一次性 PowerShell 用 `[IO.File]::ReadAllText/WriteAllText` 读写相对路径 `crates/plugin-sdk/src/public_dto.rs`。.NET 按进程 CWD 解析，而 CWD 是主工作树 `C:\Users\Zhn_X\source\pCryoxy`（antigravity 分支 `agent/antigravity/pc18b-fix1` @ 2efc399），并非审核 worktree。写入内容与原文件逐字节相同，git 无差异，仅 mtime 变化。
- 15:55:26：同类脚本把方案 A 的 2 处改动写入主工作树的 `crates/runtime-host/Cargo.toml`。
- 约 15:57：发现后执行 `git -C C:\Users\Zhn_X\source\pCryoxy restore -- crates/runtime-host/Cargo.toml`。
- 复核（16:04；16:09 审核 worktree 删除后再次复核）：`git status --short --branch` 只输出 `## agent/antigravity/pc18b-fix1`，HEAD 为 2efc399。
- 本调度未在主工作树执行 cargo、构建、git 写操作或任何提交；Cargo.lock 未被触及。
- 改进：此后只使用 edit 工具或带 `-LiteralPath` 的绝对路径，并在需要时显式设置 `[Environment]::CurrentDirectory`。
- 无法验证：在约 2 分钟窗口内，antigravity 的 IDE、rust-analyzer 或构建是否读到了临时改动。建议 antigravity 下次构建前自查 `git status`。

## 9. 未验证清单

- 完整 `tools/check-all.ps1` 7/7：未跑 vite build（node_modules 为只读借用），也未跑 gitleaks（本轮无项目提交）。
- linux-gnu target 编译与测试：本机未装。aarch64-linux-android 本轮未 check。
- PC-21a 运行时行为（log_store、跨日、DST、L-5 迁移、1 GiB 护栏、并发、性能）：尚未实现，只能在实施终审时验证。
- 真实 Linux、Android 设备。
- 云端 gemini 是否能读到本批复：须人类按 S5.4e 加入 `env/view-allowlist/agent-workspace.txt`，本调度未改该文件。
