---
project: pCryoxy
card: PC-21a
author: gemini@gemini-cloud~zhn-g-c（云端初稿） / antigravity@zhn-tbxg2iah-win~zhn-x-w#pc21a（接力核验与修订）
model: 云端初稿 Gemini (gemini@gemini-cloud~zhn-g-c)；接力核验 Gemini 4 Neon (High) / 落盘 Gemini 4 Hydrogen
base: origin/main 0245b56ea260805b2253dfefd972e9f3bed1e143
relay: conversation-direct/pc21a-preflight-20261209
---

# PC-21a 前置申请详证（含 `S5.4d` 接力核验修订）

## 0. `S5.4d` 接力核验对云端初稿的 9 项修正清单

1. **编译修复（`Eq` + `f64`）**：云端初稿给含 `Option<f64>` 的 `AccessLogDto`、`LogsStatsGroupDto`、`LogsStatsResult` 标注了 `#[derive(Clone, PartialEq, Eq)]`；Rust 中 `f64` 未实现 `Eq`，已移除 `Eq`，改为 `#[derive(Clone, PartialEq)]`。
2. **`redact_query` 类型对齐**：`public_dto.rs:27,48` 已有 `pub struct True;` 标记类型且 API Spec v1.3 要求 `redactQuery: true`；将云端初稿的 `bool` 修正为 `#[cfg_attr(feature = "typescript", ts(type = "true"))] pub redact_query: True`。
3. **`None` 语义冻结**：补齐 API Spec v1.3 §2（第 142 行）要求的 `retention_days: None` 与 `max_total_bytes: None` 明确语义（均代表使用系统默认值 3 天 / 1 GiB，拒绝 `0` 与无限值）。
4. **`LogsExportCommand` 返回类型与确认变体**：按 API Spec v1.3 §3（第 155 行）将 `LogsExportCommand` 返回修正为 `Accepted`（删除云端自创的 `LogsExportResponse`）；在 `ConfirmationRequest` 增补 `CleanupLogs` 与 `ExportLogs` 变体。
5. **`SourceAppDto.pid` 与 `ErrorCode` 显式提请裁定**：标出 `SourceAppDto.pid` 在 API v1.3（`string | null`）与现行 `ConnectionLogEntry.pid: Option<u32>` 的差异，以及 `ErrorCode` 5 个候选是否在本卡同步冻结。
6. **`PC-21a` vs `PC-21b` 边界修正**：云端初稿将 `crates/daemon-server/src/logging/*`（查询/统计/清理/导出处理器）放入 `PC-21a`；按 `docs/02-任务卡总表.md:107-108` 与 `docs/05` ADR-03 §4，该部分属 `PC-21b`。本卡改为 `crates/runtime-host/src/log_store.rs` 共享存储引擎 + `host.rs` 对 6 条新命令返回 `ErrorCode::UnsupportedCapability` 占位。
7. **补齐生成物与详尽匹配文件**：补入 `crates/plugin-sdk/examples/generate_types.rs`、`ui/src/api/generated.ts`、`crates/runtime-host/src/host.rs` 与 `crates/runtime-host/src/lib.rs`。
8. **事实更正**：`PC-18b` 已于 `659839e` 合入 `main`（当前基座 `0245b56`），不再阻塞 `PC-21a` 开工。
9. **文档修订文本与 `clientIp` 精确化**：将 `docs/BUILD.md` 修订文本改为与原文件一致的中文并对齐第 112/117 行；明确 `relay.rs:1262-1265` `non_loopback_ip` 基于 `ip.to_canonical()` 覆盖 `127.0.0.0/8`、`::1` 与 IPv4 映射 `::ffff:127.0.0.1`。

---

## 1. 契约步：`crates/plugin-sdk/src/public_dto.rs` 精确增量

### 1.1 命令枚举、数组与契约表

- `Command` 新增 6 个 `snake_case` 变体（`Command::ALL` 由 `[Self; 49]` 扩充为 `[Self; 55]`）：
  - `is_query() == true`（`requires_revision() == false`）：
    - `LogsQuery` -> `"logs_query"`
    - `LogsStats` -> `"logs_stats"`
    - `LoggingSettingsGet` -> `"logging_settings_get"`
  - `requires_revision() == true`（`is_query() == false`）：
    - `LoggingSettingsSet` -> `"logging_settings_set"`
    - `LogsCleanup` -> `"logs_cleanup"`（须携带 `confirmation_id`）
    - `LogsExport` -> `"logs_export"`（须携带 `confirmation_id`）
- `command_contracts!` 新增 6 条：
  - `LogsQueryCommand: LogsQuery => LogsQueryRequest, LogsQueryResult;`
  - `LogsStatsCommand: LogsStats => LogsStatsRequest, LogsStatsResult;`
  - `LoggingSettingsGetCommand: LoggingSettingsGet => Empty, LoggingSettingsDto;`
  - `LoggingSettingsSetCommand: LoggingSettingsSet => LoggingSettingsDto, Accepted;`
  - `LogsCleanupCommand: LogsCleanup => LogsCleanupRequest, Accepted;`
  - `LogsExportCommand: LogsExport => LogsExportRequest, Accepted;`
- `ConfirmationRequest`（`public_dto.rs:939-947`）新增 2 个变体：
  - `CleanupLogs { mode: StartupCleanupMode },`
  - `ExportLogs { include_client_ip: bool },`
- **待裁定项**：
  - `SourceAppDto.pid`：建议 `Option<u32>`（与 `ConnectionLogEntry.pid: Option<u32>` 一致），或按 API v1.3 原文使用 `Option<U64>`。
  - `ErrorCode` 5 个候选（`LogStorageUnavailable`、`LogStorageFull`、`LogQueryInvalid`、`LogCleanupDenied`、`LogExportFailed`）：请调度确认在本步冻结或延后至 `PC-21b`。

### 1.2 修正后 Rust DTO 定义

```rust
dto! {
    #[derive(Clone, Copy, PartialEq, Eq, Default)]
    #[serde(rename_all = "snake_case")]
    pub enum LogKind {
        #[default]
        Access,
        NodeHealth,
        RouteSwitch,
        Runtime,
        Storage,
    }
}

dto! {
    #[derive(Clone, Copy, PartialEq, Eq)]
    #[serde(rename_all = "snake_case")]
    pub enum LogStatus {
        Success,
        Failed,
        Cancelled,
        Unknown,
    }
}

dto! {
    #[derive(Clone, Copy, PartialEq, Eq)]
    #[serde(rename_all = "snake_case")]
    pub enum SourceAppKind {
        WindowsProcess,
        LinuxProcess,
        LinuxUid,
        Unknown,
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct SourceAppDto {
        pub kind: SourceAppKind,
        pub value: String,
        pub label: Option<String>,
        pub pid: Option<u32>, // 待裁定：Option<u32>（建议）或 Option<U64>
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct RouteAttemptDto {
        pub node_id: Option<Id>,
        pub result: LogStatus,
        pub error_code: Option<ErrorCode>,
    }
}

dto! {
    #[derive(Clone, PartialEq)]
    #[serde(rename_all = "camelCase")]
    pub struct AccessLogDto {
        pub id: Id,
        pub kind: LogKind,
        pub time: String,
        pub instance_id: Id,
        pub platform: Platform,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        #[cfg_attr(feature = "typescript", ts(optional))]
        pub client_ip: Option<String>,
        pub source_app: Option<SourceAppDto>,
        pub domain: Option<String>,
        pub sni: Option<String>,
        pub destination_ip: Option<String>,
        pub port: Option<u16>,
        pub protocol: Option<String>,
        pub policy_group_id: Option<Id>,
        pub policy_group_label: Option<String>,
        pub selected_node_id: Option<Id>,
        pub selected_node_label: Option<String>,
        pub route_reason: Option<String>,
        pub attempts: Vec<RouteAttemptDto>,
        pub dns_ms: Option<f64>,
        pub connect_ms: Option<f64>,
        pub handshake_ms: Option<f64>,
        pub ttfb_ms: Option<f64>,
        pub duration_ms: Option<f64>,
        pub upload_bytes: Option<U64>,
        pub download_bytes: Option<U64>,
        pub average_up_kbps: Option<f64>,
        pub average_down_kbps: Option<f64>,
        pub status: LogStatus,
        pub error_code: Option<ErrorCode>,
    }
}

dto! {
    #[derive(Clone, Copy, PartialEq, Eq, Default)]
    #[serde(rename_all = "snake_case")]
    pub enum StartupCleanupMode {
        None,
        #[default]
        Expired,
        AllPrevious,
    }
}

dto! {
    #[derive(Clone, Copy, PartialEq, Eq, Default)]
    #[serde(rename_all = "snake_case")]
    pub enum LogDetailLevel {
        #[default]
        Metadata,
        Diagnostic,
    }
}

dto! {
    #[derive(Clone, Copy, PartialEq, Eq, Default)]
    #[serde(rename_all = "snake_case")]
    pub enum LogRotatePolicy {
        #[default]
        Daily, // 按人类 L-2 裁定收窄，待批复确认
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct LoggingSettingsDto {
        pub enabled: bool,
        /// `None` 表示使用系统默认值 3 天；`Some(0)` 校验拒绝。
        pub retention_days: Option<u32>,
        /// `None` 表示使用系统默认值 1 GiB (1073741824)；`Some("0")` 或非十进制串校验拒绝。
        pub max_total_bytes: Option<U64>,
        pub rotate_policy: LogRotatePolicy,
        pub startup_cleanup_mode: StartupCleanupMode,
        pub detail_level: LogDetailLevel,
        #[cfg_attr(feature = "typescript", ts(type = "true"))]
        pub redact_query: True,
    }
}

impl Default for LoggingSettingsDto {
    fn default() -> Self {
        Self {
            enabled: true,
            retention_days: Some(3),
            max_total_bytes: Some((1024_u64 * 1024 * 1024).to_string()),
            rotate_policy: LogRotatePolicy::Daily,
            startup_cleanup_mode: StartupCleanupMode::Expired,
            detail_level: LogDetailLevel::Metadata,
            redact_query: True,
        }
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsQueryRequest {
        pub from: Option<String>,
        pub to: Option<String>,
        pub cursor: Option<String>,
        pub limit: u32,
        pub kind: Option<LogKind>,
        pub source_app: Option<String>,
        pub domain: Option<String>,
        pub policy_group_id: Option<Id>,
        pub node_id: Option<Id>,
        pub status: Option<LogStatus>,
    }
}

dto! {
    #[derive(Clone, PartialEq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsQueryResult {
        pub items: Vec<AccessLogDto>,
        pub next_cursor: Option<String>,
        pub scanned_records: U64,
        pub dropped_records: U64,
    }
}

dto! {
    #[derive(Clone, Copy, PartialEq, Eq)]
    #[serde(rename_all = "snake_case")]
    pub enum LogsGroupBy {
        App,
        Domain,
        PolicyGroup,
        Node,
        Status,
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsStatsRequest {
        pub from: Option<String>,
        pub to: Option<String>,
        pub group_by: LogsGroupBy,
    }
}

dto! {
    #[derive(Clone, PartialEq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsStatsGroupDto {
        pub key: String,
        pub records: U64,
        pub bytes: U64,
        pub latency_ms: Option<f64>,
        pub average_kbps: Option<f64>,
    }
}

dto! {
    #[derive(Clone, PartialEq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsStatsResult {
        pub total_records: U64,
        pub total_upload_bytes: U64,
        pub total_download_bytes: U64,
        pub average_latency_ms: Option<f64>,
        pub average_down_kbps: Option<f64>,
        pub groups: Vec<LogsStatsGroupDto>,
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsCleanupRequest {
        pub mode: StartupCleanupMode,
        pub confirmation_id: Id,
    }
}

dto! {
    #[derive(Clone, PartialEq, Eq)]
    #[serde(rename_all = "camelCase")]
    pub struct LogsExportRequest {
        pub query: LogsQueryRequest,
        #[serde(default)]
        pub include_client_ip: bool,
        pub confirmation_id: Id,
    }
}
```

### 1.3 生成物重生成与零漂移校验命令

- 重生成：`cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --write ui/src/api/generated.ts`
- 零漂移：`cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --check ui/src/api/generated.ts`
- `contracts/core_control.proto` 与 `proto.lock` 不涉及任何变更，保持零改动。

---

## 2. 两类日志磁盘格式、`clientIp` 规则与 L-1～L-5 迁移方案

### 2.1 两类独立文件流与版本化 JSONL v1 格式

- **系统运行日志**：`<logs_dir>/runtime-YYYY-MM-DD.log`
  - 磁盘格式：版本化 JSONL 行 envelope（`{"schemaVersion":1,"kind":"runtime","timestamp":...,"record":...}\n`），兼容读取旧 `RuntimeLogEntry`（无 `schemaVersion` 视为 v0 旧版）。
  - 单条含换行严格不超过 **512 字节**（`RUNTIME_LOG_ENTRY_MAX_BYTES = 512`），超限拒绝并累加失败计数，不写半条截断 JSON。
- **访问日志**：`<logs_dir>/access-YYYY-MM-DD.jsonl`
  - 磁盘格式：版本化 JSONL 行 envelope（`{"schemaVersion":1,"kind":"access","entry":{...}}\n`），独立于前端 `AccessLogDto`；读端遇未知 `schemaVersion` 安全跳过并递增 `corrupt_or_unknown_lines` 计数，不猜测字段；兼容读取无 `schemaVersion` 的 v0 `ConnectionLogEntry`。
  - 隐私硬红线：严禁写入 `fullUrl`、`urlPath`、`query`、`requestHeaders`、`responseHeaders`、`body`、`cookie`、`authorization`、`subscriptionUrl`、`credential`、`secretRef`、`ticket`、`rawConfig`、`rawError` 及默认 `processPath`。
- **中转文件边界**：`core-access.log` 仍为宿主与核心回环源端口归因中转文件，延续既有 ≥64 KiB 清空及启停清空规则，不作为按日持久化日志保留。
- **`clientIp` 规则（延续 `relay.rs:1262-1265`）**：
  - 使用 `ip.to_canonical()` 规范化：IPv4 `127.0.0.0/8`、IPv6 `::1` 与 IPv4 映射回环 `::ffff:127.0.0.1` 统一判定为回环并返回 `None`；仅非回环对端记录规范化 IP 字符串，随所在日志文件同寿命（默认 3 天）；导出默认 `include_client_ip = false`。

### 2.2 L-1～L-5 裁定执行细则与安全不变量

- **L-1（3 自然日保留与清理时机）**：本地时区保留 `[today - 2d, today - 1d, today]`；启动阶段（创建当日新文件之前）与常驻进程跨本地自然日切换时各执行一次清理，删除日期严格早于 `today - 2d` 的两类按日日志文件。
- **L-2（每日一文件）**：按本地日期 `YYYY-MM-DD` 写入对应文件，取消单文件 1 MiB 清空与 8 MiB `.1` 轮转。
- **L-3（1 GiB 总容量护栏，待人类确认）**：两类按日日志文件合计超过 `1,073,741,824` 字节时，按日期升序删除非当日旧文件；若仅余当日文件仍超限，则停止当日新增写入并递增可见 `dropped_records` / `storage_full` 计数，绝不阻塞代理转发线程。
- **L-4（不变项延续）**：`core-access.log`、`metadata` 默认档位、无实时 tail、`127.0.0.1` 绑定、`connection_logs_clear` 仅清内存不删磁盘历史均保持不变。
- **L-5（历史遗留文件迁移）**：首次启动检测到 `logs/runtime.log`、`logs/access.jsonl`、`logs/access.jsonl.1` 时：
  1. 通过 `symlink_metadata` 拒绝符号链接/重解析点；读取 `modified()` 映射为本地日期 `YYYY-MM-DD`；
  2. 若早于 `today - 2d`，直接安全删除旧文件；
  3. 若在 3 天保留窗口内，逐行解析并跳过损坏/超长行（计入统计），规范化追加至目标 `runtime-YYYY-MM-DD.log` / `access-YYYY-MM-DD.jsonl` 并 `sync_all` 后删除旧文件；任一步失败保留原旧文件、递增可见告警计数，不阻塞启动。
- **清理安全不变量**：清理仅匹配严格正则命名（`^runtime-\d{4}-\d{2}-\d{2}\.log$` / `^access-\d{4}-\d{2}-\d{2}\.jsonl$`），不跟随任何目录或文件软链/重解析点，绝不删除当前已打开的当日文件句柄。

---

## 3. 运行时步文件白名单与逐函数分界

- **契约步**：
  - `crates/plugin-sdk/src/public_dto.rs`
  - `crates/plugin-sdk/examples/generate_types.rs`
  - `ui/src/api/generated.ts`
- **运行时步**：
  - `crates/runtime-host/src/log_store.rs`（新增）：日期计算（支持测试注入时钟 `Clock`）、严格命名解析与安全枚举、`DailyLogStream` 打开/跨日切换/启动及跨日清理/1 GiB 护栏/L-5 迁移、原子写入健康状态快照（`dropped_records`、`write_errors`、`corrupt_lines`、`storage_full`）。
  - `crates/runtime-host/src/lib.rs`：声明 `pub(crate) mod log_store;`。
  - `crates/runtime-host/src/persistence.rs`：重构 `append_runtime_log` 与 `open_log_file` 接入 `log_store`，保留单条 512 B 上限与拒绝软链/重解析点、`0600` 权限检查。
  - `crates/runtime-host/src/relay.rs`：重构 `write_access_log` 接入 `log_store`（启动先清理+迁移再开当日文件、每条写入前检查跨日与 1 GiB 护栏、失败累加可见计数并保持 1024 有界队列与 `PC-18a` shutdown/drain/join 逆序回收）。
  - `crates/runtime-host/src/host.rs`：在 `Command` 详尽 `match` 中为 6 个新命令返回 `ErrorCode::UnsupportedCapability`（命令名与契约测试全覆盖，真实查询/导出处理器留待 `PC-21b`）。
- **文档步**：
  - `docs/05-架构决策记录-PC00c.md`（ADR-03 §4 第 222、226 行：7 天 → 3 个自然日，每日一文件与 L-5 旧文件迁移）。
  - `docs/BUILD.md`（第 112 行目录树 `logs/{runtime-YYYY-MM-DD.log, access-YYYY-MM-DD.jsonl, core-access.log}` 与第 117 行中文段落同步按日轮转、3 天保留、1 GiB 护栏与 `mtime` 迁移）。
  - `docs/01-需求总表.md`（第 49–52 行 REQ-33～36 状态标为 `已确认` 并更新备注，第 76 行 G-06 更新为已裁定状态）。
  - `docs/02-任务卡总表.md`（仅第 107 行 `PC-21a` 状态列）。
- **严禁触碰**：`Cargo.toml`、`Cargo.lock`、`contracts/core_control.proto`、`proto.lock`、`crates/tauri-app/src/portable.rs`、`crates/daemon-server/**`（留待 `PC-21b`）。

---

## 4. 全量测试矩阵（实施阶段验收标准）

| 用例组 | 覆盖场景与硬断言 |
|---|---|
| `T-1` | 55 个 `Command` 枚举、`is_query`/`requires_revision`、`ConfirmationRequest` 与所有新增 DTO 序列化往返；`generate_types --check` 零漂移 |
| `T-2` | 两类日志生成 `runtime-YYYY-MM-DD.log` / `access-YYYY-MM-DD.jsonl` 独立文件流互不混写；系统日志超 512 B 拒绝且不写入半条 |
| `T-3` | 注入时钟验证 3 天边界：`today - 2d` 保留、`today - 3d` 删除；启动清理先于当日文件创建；常驻进程跨本地午夜自动触发一次清理 |
| `T-4` | 1 GiB 护栏下/等于/上边界：超限先删最旧非当日文件；仍超限当日停写并递增可见 `dropped_records`/`storage_full`，不阻塞代理数据面 |
| `T-5` | L-5 历史 `runtime.log`、`access.jsonl`、`access.jsonl.1` 按 `mtime` 归入保留期日期文件或过期清理；符号链接/重解析点拒绝；失败不阻塞启动 |
| `T-6` | 坏尾行、非法 UTF-8、未知 `schemaVersion` 行安全跳过并计数，不 panic；磁盘满/只读权限失败递增可见错误计数且不阻塞转发 |
| `T-7` | `clientIp` 验证：`127.0.0.1`、`::1`、`::ffff:127.0.0.1` 均记 `None`，非回环 LAN IP 记规范化串并随行 3 天清理；`LogsExportRequest` 默认 `include_client_ip == false` |
| `T-8` | 旧 `connection_logs_clear` 仅清内存 500 条缓冲，不删除磁盘历史日志文件；`relay` shutdown/drain/join 逆序回收回归 |
| `T-9` | 非日志隐私黑名单扫描：日志与错误响应不含 `urlPath`/`query`/凭据/`ticket`/绝对路径 |
| `T-10` | `tools/check-all.ps1` 7/7 exit 0、区间 `gitleaks` 0 命中、Windows/Linux/Android 四目标离线 `cargo check` 与严格 `clippy -D warnings` 零警告 |
