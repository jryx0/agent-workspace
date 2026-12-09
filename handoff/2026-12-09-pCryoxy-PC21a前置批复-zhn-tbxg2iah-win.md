---
project: pCryoxy
card: PC-21a
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch（调度；代行本卡 PC-02 精确 DTO 审批）
model: Anthropic Claude（会话内读不到具体版本号，请人类按模型选择器补记）；被审作者为 Google 侧（云端 gemini@gemini-cloud~zhn-g-c 起草 + 本机 antigravity#pc21a 按 S5.4d 核验），跨厂商隔离成立
date: 2026-12-09 16:10 UTC+8
base: origin/main 0245b56ea260805b2253dfefd972e9f3bed1e143（共享仓 384da65）
status: 附条件批准（契约步可开工；运行时步按 C21a-12～19 开工；L-3 结卡前须人类确认）
reviewed: handoff/2026-12-09-pCryoxy-PC21a前置申请-zhn-tbxg2iah-win.md、handoff/notes/2026-12-09-pCryoxy-PC21a前置申请详证-zhn-tbxg2iah-win.md、memory/projects/pCryoxy.md:635,639
---

# PC-21a 前置申请调度批复

> 结论：**附条件批准**。申请方向、PC-21a/21b 卡界、两类 JSONL、clientIp 规则、L-1～L-5 主体与 T-1～T-10 成立。但有 5 处事实偏差，须按本批复约束改正后实施，不必重新申请：
> - §1.2 DTO 原文编译失败（5 个错误）。
> - 契约步 3 文件白名单不足以保持构建通过。
> - "零 Cargo.toml/Cargo.lock 改动"与 L-1"本地时区"不可兼得。
> - 文档白名单漏 `docs/06` 与 ADR-03 来源地址隐私句。
> - ADR-03 行号偏差。
>
> 全部问题均已在一次性审核 worktree 中实测复现，修正方案也已实测通过（命令与原样输出见[详证](notes/2026-12-09-pCryoxy-PC21a前置批复详证-zhn-tbxg2iah-win.md)）。本批复只授权 PC-21a；PC-21b 须另行提交 PC-02 精确审批（12-06 授权仅限"本卡精确 DTO 审批"）。

## 1. 三项代行 PC-02 裁定

| 项 | 裁定 | 依据（实测/实码） |
|---|---|---|
| (a) `SourceAppDto.pid` | **批准 `Option<u32>`**，线格式 `number \| null`。登记为对 API v1.3 `string \| null` 的 PC-02 定版偏离 | 与现行 `ConnectionLogEntry.pid: Option<u32>`（public_dto.rs:1081）一致。Windows PID 为 DWORD，Linux `pid_t` 上限 2^22，均小于 2^53，JS 安全，不需要 U64 字符串约定。探针 P11：`4294967296` 与 `"123"` 均被拒（fail-closed）。`linux_uid` 的 uid 放 `value`，不放 `pid` |
| (b) `LogRotatePolicy` | **批准仅 `Daily`（`"daily"`）**，依据人类 L-2。将来扩展属新增变体，须另行 PC-02 审批 | P1：`"size"` 反序列化被拒；生成 TS 为 `"daily"` |
| (c) ErrorCode 5 候选 | **不在 PC-21a 冻结，延后至 PC-21b**，由 PC-21b 另行提交 PC-02 精确审批（码名、HTTP 状态、retryable、field、UI 文案、脱敏映射） | 有 3 个仓外穷举消费点：`secure-store/src/redact.rs:41-64`、`ui/src/api/errors.ts:3`（`Record<ErrorCode,string>`）、public_dto.rs 内 `ApiError::new`/`http_status`。现在冻结会把白名单扩到 secure-store 与 UI，并提前定死无消费者的 HTTP 语义。PC-21a 中没有任何路径返回这 5 个码：6 条命令一律占位返回 `UnsupportedCapability`，存储失败走进程内计数与既有 `LogStorageFailed` |

另有 3 处 API v1.3 偏离一并定版（均实测），以及 1 处非偏离说明：
- `AccessLogDto.kind: LogKind`（API 为字面量 `"access"`）：类型保留，P0 只产出 `access`。
- `AccessLogDto.platform: Platform`（API 为 `windows|linux`）：复用既有枚举，不产出 `android`（ADR-03:226"Android 不提供日志页"）。
- `RouteAttemptDto.errorCode` 与 `AccessLogDto.errorCode` 为 `ErrorCode | null`（API 为 `string|null`）：属类型收紧。P14 显示未知码串被拒，因此 C21a-17 规定磁盘 v1 不内嵌强类型 errorCode。
- 新增字段 `clientIp?`（12-05 ①A）与 `includeClientIp`（12-05 ③A）：有人类裁定在先，非偏离。

## 2. 约束清单（C21a-1～C21a-23，均为必须）

**契约步（PC-02 冻结内容）**
- **C21a-1 编译修正**：`pub struct True`（public_dto.rs:27）与 `dto!` 内的 `Platform`（:85）增加 `#[derive(Clone, Copy, PartialEq, Eq)]`。§1.2 原文给 `LoggingSettingsDto` 派生了 `Clone/PartialEq/Eq`，给 `AccessLogDto` 派生了 `Clone/PartialEq`，在这两个标记类型上触发 E0277/E0369 共 5 个错误；按上述修正后编译、clippy、生成物零漂移均已实测通过。新增 DTO 一律不派生 `Debug`。
- **C21a-2**：`ConfirmationRequest::ExportLogs` 的 `include_client_ip` 加 `#[serde(default)]`，缺省为 `false`，与 `LogsExportRequest` 一致；已实测生成物零漂移。
- **C21a-3**：(a) 按 §1 冻结。
- **C21a-4**：(b) 按 §1 冻结。
- **C21a-5**：(c) 按 §1 延后。PC-21a 不得新增 `ErrorCode`、`RuntimeLogRecord`、`EventPayload` 变体。
- **C21a-6**：`kind`、`platform`、`errorCode` 三处偏离按 §1 末段的说明冻结。
- **C21a-7 `LoggingSettingsDto` 语义**：
  - `set` 时 `null` 或缺省表示"恢复系统默认"（serde 对缺省 Option 字段按 None 处理，已实测 P7）。
  - `get` 恒返回生效值（非 null），满足 API v1.3:142"不能把未知、无限和关闭混为一谈"。
  - `0`、非十进制、越界值能通过 serde（P8 实测），须由 PC-21b 处理器按 `InvalidInput`（带 field）拒绝；取值范围随 PC-21b 的 PC-02 审批冻结。
  - 字段上的 Rust `///` 注释会作为 JSDoc 进入 generated.ts，须改用契约措辞（写 `null`，不写 `None`/`Some(0)`）。
  - `enabled` 与 `core_settings.logToFile`（默认关）的关系由 PC-21b 冻结；PC-21a 运行日志落盘仍只受 `logToFile` 控制。
- **C21a-8 命令表**：
  - `ALL` 由 49 扩至 55，名称与 API v1.3:150-155 一致。
  - 查询类：`logs_query`、`logs_stats`、`logging_settings_get`。修订类（须 expectedRevision）：`logging_settings_set`、`logs_cleanup`、`logs_export`。
  - set/cleanup/export 均返回 `Accepted`。
  - `LogsQueryRequest.limit` 必填（P10）；上限与 cursor 格式归 PC-21b。
- **C21a-9 占位行为**：
  - 6 条新命令一律经既有 `self.unsupported(Command::X, request)`（保留信封校验）返回 `UnsupportedCapability`。
  - `confirmation_open` 对 `CleanupLogs`/`ExportLogs` 返回 `UnsupportedCapability`，不签发确认票：做法是在 `confirmation_summary` 中返回 `Err(UnsupportedCapability)`。`prepare_confirmation`（host.rs:5118-5122）在构造 prompt 之前就会因此返回错误，不弹窗、不签票。
  - PC-21b 实装时须拒绝 `cleanup_logs` 的 `mode:"none"`（serde 可解析，P4 实测）。
- **C21a-10 契约步原子性**：`public_dto.rs`、`generate_types.rs`、`generated.ts`、`host.rs` 占位臂、`ui/src/api/mock/driver.ts` 最小适配须在同一提交。
  - 缺 host 臂会报 E0004 ×2：host.rs:1898 命令分派、host.rs:5200 `confirmation_summary`。
  - 缺 driver 适配会报 TS2366 ×2：driver.ts:153 `confirmationKey`、driver.ts:965 `dispatch`。
  - 补齐后 tsc exit 0。

**白名单（取代申请 §3）**
- **C21a-11**：
  - **契约步 5 文件**：
    - `crates/plugin-sdk/src/public_dto.rs`
    - `crates/plugin-sdk/examples/generate_types.rs`
    - `ui/src/api/generated.ts`（只能重生成）
    - `crates/runtime-host/src/host.rs`（该提交内仅限占位臂）
    - `ui/src/api/mock/driver.ts`（仅 2 个确认 case + 6 个落到 `unsupported_capability` 的 case）
  - **运行时步**：
    - `crates/runtime-host/src/{log_store.rs(新增), lib.rs, persistence.rs, relay.rs, host.rs}`
    - 按 C21a-12 附条件增加 `crates/runtime-host/Cargo.toml` 与 `Cargo.lock`
    - 仅当需要注入共享协调者时，增加 `crates/runtime-host/src/recovery.rs`，且只改 :158、:183 两处 `ConnectionRelay::new` 调用点
  - **文档步 5 文件**：`docs/05`、`docs/BUILD.md`、`docs/01`、`docs/02`（仅 :107 状态列），以及新增的 `docs/06-M2.5桌面体验与Xray配置规范.md`
  - **禁止触碰**：根/其他 crate 的 `Cargo.toml`、`contracts/*.proto`、`proto.lock`、`descriptor.pb`、`contracts/core-lock.json`、`crates/tauri-app/**`（含 portable.rs）、`crates/daemon-server/**`、`crates/secure-store/**`、`ui/src/**`（上述 2 个文件除外，含 `errors.ts`）
  - 仓外影响已实测：daemon-server `guarded_action` 带 `_ => return None`，可编译；tauri-app `public_command!` 不注册新命令。上述两项连同 REST 路由都归 PC-21b。

**运行时步**
- **C21a-12 本地时区（方案 A，逐项批准）**：
  - 背景：runtime-host 现无任何本地时区能力，只有 UTC `iso_utc`/`civil_from_days`（host.rs:945-979），依赖中也没有 chrono/time/jiff/libc，`Win32_System_Time` 也未开。
  - 依照 L477"增边或改 feature 逐项报批"，以及 L433（同版本加 windows-sys feature）、L580（调度批锁内边）先例，批准以下两项：
    1. windows-sys `=0.61.2` 增加 feature `Win32_System_Time`
    2. `[target.'cfg(unix)'.dependencies] libc = "=0.2.191"`（锁内既有版本，secure-store 与 daemon-server 已直接依赖）
  - 实测结果：`Cargo.lock` 仅增 1 行（runtime-host 条目内 ` "libc",`），零新增包；`--locked --offline` 在 Windows 与 `x86_64-linux-android` 上 check 均 exit 0。
  - 禁止手写 TZif 解析、读注册表 bias、外调 `date`。
  - 文件归属按"写入时刻"的系统本地日期（含 DST）；记录内时间戳仍为 UTC ISO。
  - 测试经注入时钟与注入偏移，覆盖正负偏移，以及本地午夜不等于 UTC 午夜的情形。
  - 人类若否决本项，只能改走 UTC 日期，且须人类修改 L-1。
- **C21a-13 单一协调者与共享预算**：
  - 两个写入者（host 同步 `append_runtime_log`、relay 写线程）共享同一个按日志目录的协调者。
  - 1 GiB 统计用启动扫描初始化的内存计数器累加，禁止逐条扫描目录。
  - 仅当 `total > 1_073_741_824` 时动作，等于时不动作；上限可在测试中注入。
  - 删除遇 `NotFound` 视为成功。
  - 两流当日文件都不删；若只剩当日文件仍超限，则停写并计数，不阻塞转发。
- **C21a-14 文件名与安全边界**：
  - 手写解析（不引入 regex），只认合法公历日期的 `runtime-YYYY-MM-DD.log` 与 `access-YYYY-MM-DD.jsonl`。
  - 非法日期、不匹配名、目录、链接、重解析点：一律不删、不计。
  - 只处理 `logs_dir` 一级，不递归。
  - 未来日期文件不被保留期删除；1 GiB 护栏按日期升序处理，因此它们最后才会被删。
- **C21a-15 启动顺序**：
  - 每个日志域打开当日文件之前，先完成 L-5 迁移与过期清理。
  - runtime 域的清理与旧 `runtime.log` 迁移不依赖 `logToFile`，关闭时同样执行。
  - 跨日清理每个本地自然日最多一次。
- **C21a-16 L-5 细则**：
  - 未来 mtime 视为今天。
  - 先迁 `access.jsonl.1`，后迁 `access.jsonl`，以保持顺序。
  - 超长行（上限沿用 64 KiB）与坏行跳过并计数。
  - 迁移写入：申请 L-5③ 的"规范化追加"按"包装为 v1 再追加"理解，予以批准。若实施时改为 v0 原样保留，须在交付 handoff 写明并补测试。无论哪种，读端都须兼容 v0，即无 `schemaVersion` 的旧 `RuntimeLogEntry`/`ConnectionLogEntry`。
  - 崩溃幂等：在"追加后、删除前"崩溃，不得造成无界重复（用临时文件加 rename 或标记，或证明至多重复一次并测试）。
  - 旧文件为链接或重解析点时，不读、不删、计数。
  - 迁移失败保留旧文件，计数可见，不阻塞启动。
- **C21a-17 磁盘格式 v1 冻结**：
  - runtime 行：`{"schemaVersion":1,"kind":"runtime","timestamp":…,"record":<RuntimeLogRecord>}`。512 B 上限按含换行的完整 v1 行计算，超限拒绝并计数，不截断。须测试现有最长记录（GroupSwitch/Health 带长 id）。
  - access 行：`{"schemaVersion":1,"kind":"access","entry":{…}}`。`entry` 字段须在交付 handoff 逐字段列出，建议等于现行 `ConnectionLogEntry` 线格式的 13 个字段（`clientIp` 仅非回环时出现）。
  - 本卡磁盘 v1 不含 `attempts`/`errorCode`；新增字段另审。
  - 读端遵循 ADR-03:225：未知 `schemaVersion`、缺少必需字段的行跳过并计入 `corrupt_lines`，不猜字段。
- **C21a-18 健康计数**：
  - `dropped_records`、`write_errors`、`corrupt_lines`、`storage_full` 为进程内原子计数，经 `pub(crate)` 读接口留给 PC-21b 投影。不新增磁盘状态文件；申请 §3 的"原子写入健康状态快照"按内存快照理解，不得落盘。
  - runtime 域失败沿用 host.rs:1383-1396 的一次性 `LogStorageFailed`。
  - access 域保持 `try_send` 与队列 1024（relay.rs:59）。
  - 文档不得宣称 PC-21a 已提供"可查询"状态。ADR-03:222 中"可查询的丢弃/磁盘满/权限失败状态"须改为：PC-21a 提供进程内计数，查询投影随 PC-21b 的 `logs_stats` 交付。这是本批复的卡界调整，原因是 PC-21a 不实装任何日志命令处理器。
- **C21a-19 不变项**：
  - relay 唯一写线程与 PC-18a shutdown/drain/join（relay.rs:286-307）。
  - `connection_logs_clear` 仅清内存。
  - `core-access.log` 规则不变。
  - clientIp 规则不变：`non_loopback_ip`，`to_canonical()`，relay.rs:1262-1265。
  - clientIp、域名、SNI 不进运行日志、事件、通用错误响应、AI 上下文。

**文档、测试与流程**
- **C21a-20 文档**：
  - ADR-03 改 :222 与 :227 的"7 天、按日期/大小滚动、8 MiB+单备份"表述（申请写的 :226 有误）。
  - 在 :226「隐私与平台」补入 12-05 ③ 的来源地址隐私句：来源地址属本地敏感数据，不进 AI 上下文、遥测、崩溃报告与通用错误响应；导出默认不含，确认时显式勾选才含。全仓 docs 现无此句，已检索。
  - `docs/06:47`、`:116` 同步；其中 :116 的 `runtime.log` 1 MiB 清空规则已被 L-2 取代。
  - `docs/01:49-52` 标"已确认"（11-23 G-06 已确认，L-1 修订为 3 天）。L-3 未获人类确认前须标"调度默认，待人类确认"。
  - `docs/BUILD.md:112`、`:117` 按申请修改。
- **C21a-21 测试矩阵**：批准 T-1～T-10，并增补：
  - T-1：driver.ts tsc；确认请求缺省 `includeClientIp` 时为 `false`；6 条命令返回 `UnsupportedCapability` 且信封校验不变；`confirmation_open` 新动作拒绝。
  - T-3：正负时区偏移注入。
  - T-4：等于阈值不动作；两流合计；注入小上限，不真写 1 GiB。
  - T-5：未来 mtime、`.1` 先迁、崩溃幂等、链接旧文件。
  - T-6：512 B 按 v1 整行计算。
  - 新增 T-11：非法日期、不匹配名、目录、链接不删不计；未来日期文件。
  - 新增 T-12：`logToFile=false` 时仍做 runtime 域清理与迁移；两个写入者并发清理容忍 NotFound；两流当日文件不删。
  - T-10 中本机未装的目标（如 linux-gnu）须如实标未验证。
- **C21a-22 流程**：
  - 本申请 §1.2 原文无法编译，说明 S5.4d 接力核验未实跑编译。实施提交前作者须实跑 `tools/check-all.ps1` 7/7 与区间 gitleaks。
  - 终审须由非 Google 厂商执行。
  - handoff 头写实际模型。
  - 若需云端 gemini 可读本批复，须由人类将本文件与详证加入 `env/view-allowlist/agent-workspace.txt`（S5.4e：人类批准，本调度未改）。
- **C21a-23 L-3**：见 §3。

## 3. L-3 1 GiB 护栏

**仍需人类最终确认。** 1 GiB 这个数值已由 11-23 G-06 人类确认（memory:318，当时与 7 天组合）。待确认的是两点：12-07 人类把保留期改为 3 天后，是否仍保留它作总护栏；以及超限行为"先删最旧非当日文件，仍超则当日停写计数"（12-07 §4 L-3 原文为"调度默认，待人类确认"）。

**允许附条件开工**：
- 契约步不受影响。
- 运行时步以单一常量（可在测试中注入）实现。
- **结卡与合入 main 前须有人类对 L-3 的确认记录**（保留、改值或取消）。人类若改值或取消，只改常量、文档与对应测试。

## 4. 已验证 / 未验证

**已验证**（审核 worktree `pCryoxy.wt/review-pc21a-pre-90937`，detached 于 0245b56，16:09 已删除；主工作树复核干净；完整命令与原样输出见详证）：
- T2 自检通过：rules v3.0.13，pCryoxy 无挂起。
- §1.2 原文编译失败，5 个错误；按 C21a-1 修正后：
  - `cargo clippy --workspace --all-targets --all-features --locked --offline -- -D warnings` exit 0
  - `rustfmt --check` 零差异
  - `cargo test -p plugin-sdk` 9 passed
  - `cargo test -p runtime-host -p pcryoxy-daemon` exit 0
  - `generate_types --write` 后 `--check` exit 0（generated.ts +36 行）
- 去掉 host 臂报 E0004 ×2；去掉 driver 适配报 TS2366 ×2；补齐后 tsc exit 0；基线 tsc exit 0。
- serde 探针 P1～P15（同 worktree 内一次性测试文件，已删）。
- 方案 A 的 Cargo.lock 增量为 1 行，Windows 与 x86_64-linux-android check exit 0。
- 实码行号：relay.rs:40-59、:286-307、:332-389、:1262-1265；persistence.rs:24-96；host.rs:945-979、:1383-1396、:1898、:1966-1973、:5118-5122、:5200；recovery.rs:158、:183；public_dto.rs:27、:85、:1072-1088；gateway.rs `guarded_action`。
- 文档行号：docs/05:216-227、BUILD.md:112/117、docs/01:49-52/76、docs/02:107、docs/06:47/116。
- API v1.3 §1-§3 逐字段比对完成。

**未验证**：
- 完整 `tools/check-all.ps1`：未跑 vite build，因为 node_modules 是只读借用他人 worktree，不可写；tauri `generate_context` 用占位 `ui/dist`。
- linux-gnu 与 aarch64-linux-android 的编译。
- gitleaks（本轮无项目提交）。
- log_store、L-5、时区换算、DST、性能等运行时行为（尚未实现）。
- 本机以外的平台。

## 5. 事件披露（R5）

2026-12-09 15:53～15:57（UTC+8），一次性脚本误用 `[IO.File]` 相对路径（进程 CWD 为主工作树），把方案 A 的 2 处 Cargo.toml 改动写进了**主工作树** `~/source/pCryoxy`（antigravity 分支 `agent/antigravity/pc18b-fix1` @ 2efc399）的 `crates/runtime-host/Cargo.toml`。约 2 分钟内发现，并用 `git restore` 复原。复原后 `git status` 干净，HEAD 与分支均未变。本调度未在主工作树执行任何 cargo、构建或 git 写操作，Cargo.lock 未被改动。IDE 或他人进程在这约 2 分钟窗口内是否读到改动，无法验证。另外，该工作树的 `public_dto.rs` 被以相同字节重写：内容无变化，仅 mtime 变为 15:53。请 antigravity 知悉，如有疑虑可自查 `git status`。
