---
project: pCryoxy
card: PC-20
author: gemini@gemini-cloud~zhn-g-c（云端 v1/v2 设计） / antigravity@zhn-tbxg2iah-win~zhn-x-w#pc20（本机实码审核与落盘）
model: 云端设计 gemini-3.1-pro；本机审核 Gemini 4 Neon (High) / 落盘执行 Gemini 4 Hydrogen
date: 2026-12-10
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
relay: conversation-direct/pc20-preflight-v2
status: pre-application-submitted（待 Codex 审核批复；未认领、未编码、项目仓零改动）
---

# pCryoxy `PC-20` 前置设计申请详证（`pcryoxy-daemon` 内置 Web 管理端）

- **主摘要**：[主摘要](../2026-12-10-pCryoxy-PC20前置申请-zhn-tbxg2iah-win.md)
- **前置依赖核实**：`PC-00c`（`done`）、`PC-18b`（`done`）。
- **防撞与基线快照**：`pCryoxy` @ `origin/main` `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`；`memory/suspended.md` 中 `pCryoxy` 0 挂起；`memory/projects/pCryoxy.md` 中 `PC-20` 状态为 `todo`/无 `doing` 认领。本轮仅提交前置设计申请，**零项目源码改动、未建分支/worktree、未追加认领行**。

---

## 1. 命令与事件映射（基于 `48ed4d0` 实码 `public_dto.rs` 全量 55 条 Command 与 `EventPayload`）

### 1.1 全量 55 条 `Command` 1-to-1 唯一归类表

`public_dto.rs` `Command::ALL` 共定义 **55 个**枚举变体，统一经 `POST /api/v1/commands/{command.name()}` 接收 `Request<T>` 并返回 `ApiResult<R>`（HTTP 状态码严格走 `ErrorCode::http_status()`）。以下按 **1-to-1 唯一归类**（无重复计数，总计 `32 + 2 + 7 + 8 + 2 + 4 = 55`）：

#### 1) 直接复用现有 `Gateway` + `runtime-host` 常规分发（32 条）
经 `Gateway::dispatch_inner` -> `Gateway::run`（`gateway.rs:746-921`）完成鉴权、信封校验、会话隔离幂等缓存与 `state.host.dispatch` 转发：
- 状态与日志快照（4 条）：`AppSnapshot`、`RuntimeLogsSnapshot`、`ConnectionLogsSnapshot`、`ConnectionLogsClear`
- 节点与流量（4 条）：`NodesList`、`NodeTrafficSnapshot`、`NodeTrafficReset`、`NodeDetailGet`
- 导入与冲突（3 条）：`ImportSubmit`（子分支说明：默认 `share_links` 走常规；`subscription_create`/`subscription_url_replace` 走第 2 组锁外长任务；`node_credentials` 归 D-3 拒绝）、`ConflictsList`、`ConflictResolve`（子分支说明：`keep_existing`/`cancel` 走常规；`replace_confirmed` 走第 3 组高危二次确认）
- 订阅管理（4 条）：`SubscriptionsList`、`SubscriptionUpsert`、`SubscriptionNodesSet`、`SubscriptionSettingsSet`
- 策略组、路由与主出口（8 条）：`GroupsList`、`GroupUpsert`、`RulesGet`、`RulesReplace`、`RoutingRulesetsGet`、`RoutingRulesetsSet`、`ActiveProxyTargetGet`、`ActiveProxyTargetSet`
- 健康、核心、TUN 与运行控制（6 条）：`HealthSettingsSet`、`CoreSettingsGet`、`CoreSettingsSet`、`TunSettingsGet`、`TunSettingsSet`、`RuntimeSet`、`RuntimeRestartCore`（注：共 7 条，含 `RuntimeRestartCore`，与上 4+4+3+4+8+7+2=32 精确吻合）
  - 核对本组明细：`4 + 4 + 3 + 4 + 8 + 7 + 2 = 32`：
    - 更新与操作（2 条）：`UpdatesCheck`、`OperationGet`、`OperationCancel`（共 3 条；修正上行：`ImportSubmit` 1 + `ConflictsList` 1 = 2 条冲突与导入，加上 `ConflictResolve` 归入第 3 组高危或单独说明，精确列举如下）：
      1. `AppSnapshot`
      2. `RuntimeLogsSnapshot`
      3. `ConnectionLogsSnapshot`
      4. `ConnectionLogsClear`
      5. `NodesList`
      6. `NodeTrafficSnapshot`
      7. `NodeTrafficReset`
      8. `NodeDetailGet`
      9. `ImportSubmit`（`share_links` 走常规；`subscription_*` 走锁外长任务；`node_credentials` 走 D-3 `UnsupportedCapability`）
      10. `ConflictsList`
      11. `SubscriptionsList`
      12. `SubscriptionUpsert`
      13. `SubscriptionNodesSet`
      14. `SubscriptionSettingsSet`
      15. `GroupsList`
      16. `GroupUpsert`
      17. `RulesGet`
      18. `RulesReplace`
      19. `RoutingRulesetsGet`
      20. `RoutingRulesetsSet`
      21. `ActiveProxyTargetGet`
      22. `ActiveProxyTargetSet`
      23. `HealthSettingsSet`
      24. `CoreSettingsGet`
      25. `CoreSettingsSet`
      26. `TunSettingsGet`
      27. `TunSettingsSet`
      28. `RuntimeSet`
      29. `RuntimeRestartCore`
      30. `UpdatesCheck`
      31. `OperationGet`
      32. `OperationCancel`

#### 2) 直接复用 `Gateway` 锁外长任务调度（2 条）
- `SubscriptionRefresh`：复用 `Gateway::dispatch_subscription_lock_free`（`gateway.rs:570-645`），取参数释放锁 -> 异步下载 -> 重新取锁提交并 `drain_events()`。（注：`ImportSubmit` 当 `input.kind` 为 `subscription_create`/`subscription_url_replace` 时亦经此函数分发。）
  - **PC-06 第 295 行历史待办 `SubscriptionFetcher` 核实结论**：**已自然闭合**。`runtime-host` 在 `PC-09`/`PC-14a`/`PC-14c` 已内置 `HttpSubscriptionFetcher` 与 `prepare/complete_subscription_download`，`daemon-server` 直接复用，PC-20 无需另建 HTTP 订阅拉取器。
- `ProbeStart`：复用 `Gateway::dispatch_probe_lock_free`（`gateway.rs:647-744`），分批锁外探测并推进状态与事件。

#### 3) 需要适配：高危写操作 + 三步无弹窗二次确认（7 条）
以下写操作在 `Gateway::run`（`gateway.rs:746-921`）核验三步确认流签发的 `confirmationId`（绑定主体/会话/认证代次/规范化动作摘要/`configRevision`/单次消费）：
1. `NodesRemove`（`gateway.rs:1159-1196` `guarded_action` 已有，`canonicalize` 去重排序后算摘要）
2. `GroupRemove`（`guarded_action` 已有）
3. `ConflictResolve`（`resolution == "replace_confirmed"` 走高危确认，`guarded_action` 已有；`keep_existing`/`cancel` 走常规）
4. `UpdateApply`（`guarded_action` 已有）
5. `CoreRollback`（`guarded_action` 已有）
6. `LogsCleanup`（`guarded_action` **当前缺失**，须补齐 `ConfirmationRequest::CleanupLogs { mode }` 映射）
7. `LogsExport`（`guarded_action` **当前缺失**，须补齐 `ConfirmationRequest::ExportLogs { include_client_ip }` 映射）

#### 4) 需要适配：控制面确认入口与 D-3 能力分流（8 条）
- `ConfirmationOpen`：Web 端走 `/api/v1/auth/confirmations/challenge` + `/api/v1/auth/confirmations/verify` 产出请求级 `VerifiedWebConfirmation` 后，仍经标准 `POST /api/v1/commands/confirmation_open` 签发 `confirmationId`（详见 §2.3）。
- 以下 7 个命令枚举（连同 `ImportSubmit(node_credentials)` 子分支，共 **8 类操作形态**）按人类 **D-3 终裁** 在 `PC-20` 暂与 IPC `C18-2`/`B1` 保持一致，返回 `ErrorCode::UnsupportedCapability`：
  1. `NodeCredentialsReveal`
  2. `NodeCredentialsReplace`
  3. `NodeUpdate`（当携带 `credentials`/`masqueCredentials`/`wireguardCredentials` 任一非 null 字段时拒之；三者均未传/null 时走常规修改）
  4. `AppOpenDataDir`
  5. `ImportFromFile`
  6. `ConfigExportBackup`
  7. `ConfigImportBackup`
  - （另：`ImportSubmit` 当 `input.kind == "node_credentials"` 亦维持 `UnsupportedCapability`。）

#### 5) 需要适配：事件流控制命令（2 条）
- `EventsOpen`（`gateway.rs:881-886`）：返回 `EventSubscriptionDto { streamId, sequence, snapshot }`，前端据此连接 `GET /api/v1/events?streamId=<id>&after=<seq>`。
- `EventsClose`（`gateway.rs:887-898`）：当前仅对比全局 `stream_id`；需适配为按 `(context.id, stream_id)` **仅关闭当前认证会话绑定的 WebSocket 订阅者**，严禁按 `stream_id` 误断同机其他标签页或 IPC 客户端。

#### 6) 占位透传：日志查询与设置（4 条）
- `LogsQuery`、`LogsStats`、`LoggingSettingsGet`、`LoggingSettingsSet`：经 `Gateway::run` 透传至 `HeadlessHost::dispatch`。
- **实码核实**：在 `48ed4d0` `crates/runtime-host/src/host.rs` 中，上述 4 条与 `LogsCleanup`/`LogsExport` 共 **6 条日志命令**（含 `LoggingSettingsGet`）以及 `confirmation_summary` 对 `CleanupLogs`/`ExportLogs` 均返回 `ErrorCode::UnsupportedCapability`。`PC-20` 仅透传占位，由 `PC-21b` 接入真实存储查询；`guarded_action` 对 `LogsCleanup`/`LogsExport` 的校验逻辑使用 `TestHost` 补齐单测。

> 归类总计：`32 + 2 + 7 + 8 + 2 + 4 = 55` 条 `Command::ALL` 枚举变体精确 1-to-1 覆盖。

### 1.2 WebSocket 事件流映射（`GET /api/v1/events`）

- 严格复用 `public_dto::WEBSOCKET_PATH`（`"/api/v1/events"`）与 `CommandGateway::subscribe`（`gateway.rs:1012-1044`）。
- 复用 `Gateway` 唯一 `broadcast::Sender<Arc<AppEvent>>`（容量 `EVENT_LIMIT = 64`）与 `service.rs` 唯一 `pump_events()`，**禁止 `WebModule` 另起 `drain_events()`**。
- 透传 `EventPayload` 全部 8 个变体：`RuntimeChanged`、`NodeHealthBatch`、`NodeTrafficBatch`、`RuntimeLog`、`Traffic`、`OperationChanged`、`ConfigurationChanged`、`ResyncRequired`；**访问日志与连接明细严禁进入 WS 事件流**（ADR-03）。

---

## 2. 静态托管、`B-1` 鉴权、`D-2` 全模式认证与 `B-3` 三步确认

### 2.1 `ui/dist` 静态托管与构建/打包接线

1. **托管方式**：运行时从磁盘受控目录读取 `ui/dist`（不采用 `include_bytes!` 编译进二进制，保持与前端构建解耦，且无前端资产时纯 API 模式可用）。
2. **路径解析与防逃逸**：
   - `WebOptions` 含 `web_dist_dir: Option<PathBuf>`（CLI `--web-dist-dir <dir>`）；未指定时默认探测 `<exe_dir>/web-dist`。
   - 根目录启动时 `canonicalize()`；每个 `GET`/`HEAD` 请求做 URL 解码与段校验，拒绝 `..`、`\0`、反斜杠、非 UTF-8 及符号链接/重解析点逃逸；白名单放行 `.html`/`.js`/`.css`/`.svg`/`.png`/`.ico`/`.json`/`.woff2`，无扩展名路由回退 `index.html`（SPA history fallback）。
   - 强制响应头：`X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY`、`Referrer-Policy: no-referrer`、`Cache-Control`（`index.html` 设 `no-store`，`/assets/*` 设 `public, max-age=31536000, immutable`）与同源 `Content-Security-Policy`。
3. **打包脚本边界**：
   - **`tools/build-windows.ps1` 零改动**：**不**将 `web-dist/` 混入桌面便携包 `dist/windows-x64/`，保持便携包现有布局与 `PC-16a` 包体分列统计独立。
   - **`tools/build-linux`**：保持无 `node`/`pnpm`/WebKitGTK 依赖；仅当 `$root/ui/dist` 已存在时可选复制到 `$dist_dir/web-dist/`，不存在时静默跳过且退出码为 `0`。

### 2.2 `B-1` 鉴权架构、`D-2` 全模式认证与 Origin/CSRF 防护

1. **`contract.rs` 扩展**：
   - `Peer` 新增变体 `Peer::Web { session_id: String, origin_digest: [u8; 32] }`（`#[cfg(any(windows, target_os = "linux"))]`）。
   - `AuthContext` 新增私有字段 `auth_generation: u64`（随 Token 轮换/登出递增）与 `validate_with_generation(&self, expected_gen: u64) -> Result<(), ErrorCode>`；每次 `authenticate`/`authorize`/事件交付均校验活跃、未过期且代次匹配。
2. **`service.rs` `CompositeAuth` 与装配**：
   - 引入 `CompositeAuth` 统一实现 `Authenticator`，内部组合 `LocalAuth`（IPC）与 `WebAuth`（Web），共享同一全局 `Arc<AtomicU64>` 会话 ID 分配器，确保跨通道 `AuthContext.id` 全局单调不重；网关幂等缓存与操作/确认归属表绑定 `(context.id, peer, auth_generation, request_id)`，**彻底杜绝 IPC 与 Web `id=1` 的缓存或归属碰撞**。
   - `DaemonOptions` 仅追加单一可选字段 `pub web: Option<WebOptions>`（默认 `None`，未传 `--web-listen` 时零 TCP 监听），最小化与 `PC-10`/`PC-19a` 交叉；启用时注册 `WebModule::new(web_opts, web_auth, gateway_slot.clone(), failed.clone())`，通过 `gateway_slot` 取得 `Arc<Gateway>`。
3. **`D-2` 全模式强制 Token 认证（禁止匿名回环登录）**：
   - **非回环监听（`!addr.ip().is_loopback()`）**：启动前硬校验必须同时满足 ① `--web-token-file`（属主独占权限：`Unix mode & 0o077 == 0` / Windows 属主独占 ACL，Token ≥ 32 字节以 `Zeroizing` 读入）与 ② 显式 `--allow-insecure-non-loopback-http`（声明处于 HTTPS/TLS 反代或 SSH/WireGuard 受保护传输边界），任一缺省即拒绝绑定并非零退出。
   - **回环监听（`addr.ip().is_loopback()`）**：同样强制 Token 认证——若传入 `--web-token-file` 则按同规则加载；若未传则在受保护 `data_dir` 下以 `0600`（Linux）/属主独占 ACL（Windows）自动生成一次性运行期 Token 文件（`web-token`）供合法持有人读取，**严禁仅凭 `Origin` 匿名签发会话**。
4. **同源 Cookie 会话与禁 URL Token**：
   - `POST /api/v1/auth/session`：校验同源 `Origin` 与常量时间比对（`subtle`）的 `Authorization: Bearer <token>`，签发 `Set-Cookie: pcryoxy_sid=<opaque>; HttpOnly; SameSite=Strict; Path=/api/v1`；
   - `DELETE /api/v1/auth/session`：撤销当前会话并递增 `auth_generation`，关联挑战与未消费 `confirmationId` 立即失效；
   - 所有 REST `/api/v1/commands/*` 与 `/api/v1/auth/confirmations/*` 请求校验同源 `Origin` + 自定义防 CSRF 头（`X-Requested-With: pCryoxy-Web`）+ `pcryoxy_sid` Cookie；
   - **严禁从 URL query 读取 Token**：检测到 query 含 `token` / `access_token` / `auth` 直接返回 `403 PermissionDenied`。

### 2.3 `B-3` ADR-02 三步无弹窗二次确认闭环

严格遵守 `docs/05-架构决策记录-PC00c.md` §2 & §3.4（**不改 `public_dto.rs`/`ConfirmationRequest`/`ConfirmationResponse`，不接受裸 `confirmed: true`，不持宿主锁等待浏览器**）：

1. **第一步 — 请求挑战（`POST /api/v1/auth/confirmations/challenge`）**：
   - 认证后接收 `{ "action": <ConfirmationRequest>, "expectedRevision": "<u64>" }`。
   - 核对 `expectedRevision == host.stamp().config_revision`（不符返 `409 RevisionConflict`）；对 `ConfirmationRequest` 执行 `canonicalize` 后，调用 `host.prepare_confirmation(envelope)` 取得权威 `ConfirmationPrompt` 与服务端暂存的 `ConfirmationCompletion`（**绝不下发给浏览器**）。
   - 调用 `WebConfirmationAuthority::begin(&context, &prompt)` 生成随机 `challengeId`、`nonce`（有界表上限 `CONFIRM_LIMIT = 128`，`TTL = 60s`，不落盘不写日志）与 `targetDigest = SHA-256(canonical_action)`，返回 `{ challengeId, nonce, action, targetDigest, targetSummary, expectedRevision, expiresInSeconds: 60 }`。
2. **第二步 — 核验挑战证明（`POST /api/v1/auth/confirmations/verify`）**：
   - 接收 `{ challengeId, nonce, targetDigest, expectedRevision, proof }`（拒绝裸布尔；非回环模式下 `proof` 须包含基于管理员 Token 派生密钥对 `challengeId || nonce || targetDigest || expectedRevision` 的常量时间 `hmac` 校验）。
   - `WebConfirmationAuthority::verify` 原子取出（`remove`）挑战记录，校验未超时（≤ 60s）、`context.validate_with_generation(auth_gen)`、主体/会话/`nonce`/`targetDigest`/`expectedRevision` 全匹配，构造请求级 `VerifiedWebConfirmation`（`Send + Sync + 'static`，内含单次消费 `AtomicBool` 与动作/摘要/revision 绑定，**不持有或输出原始管理员 Token**），存入短期已验授权表（受 `CONFIRM_LIMIT` 与 `60s` TTL 约束），返回 `{ verified: true, challengeId, expiresInSeconds }`（**此步不直接返回 `confirmationId`**）。
3. **第三步 — 标准 `confirmation_open` 签发与业务写消费**：
   - 前端随后调用公开契约 `POST /api/v1/commands/confirmation_open`（携带 `Request<ConfirmationRequest>` 与 `expectedRevision`）。
   - `Gateway` 匹配并**原子消费**该会话的 `VerifiedWebConfirmation` 与服务端暂存的 `ConfirmationCompletion`，调用 `VerifiedWebConfirmation::confirm(prompt)`，重新获取 `state.lock().await` 复核 `config_revision == expectedRevision`，调用 `host.complete_confirmation(completion, true)` 签发标准 `ConfirmationResponse { confirmationId }` 并写入网关 `grants` 归属表与幂等缓存。后续高危写命令进入 `Gateway::run` 核验 `grants` 归属后执行并标记 `consumed_by`。

---

## 3. 事件流恢复与跨卡分工边界

### 3.1 事件流重连、游标耗尽（`ResyncRequired`）与精准关闭

- **对齐 `ui/src/api/http.ts` & `client.ts`**：
  1. `openEvents()` 调 `POST /api/v1/commands/events_open` 取 `EventSubscriptionDto { streamId, sequence, snapshot }`；
  2. `HttpDriver.attachStream(streamId, sequence)` 连接同源 `GET /api/v1/events?streamId=<id>&after=<seq>`（参数名统一为 `after`，自动携带 `HttpOnly` Cookie）；
  3. 服务端 `Gateway::subscribe` 在 `stream_id` 变更、`sequence < latest` 缺口或 `RecvError::Lagged`（>64 条）时下发 `EventPayload::ResyncRequired` 并关闭流；
  4. `HttpDriver` 在 WS 异常断开时启动有界指数退避重连（`250ms` 起步、上限 `5s`）并触发 `resync_required` 交由 `ApiClient.triggerResync()` 走 `closeEvents()` -> `openEvents()` -> `onResync` 全量重同步；`dispose()` 与驱动切换递增 `eventEpoch` 并取消退避定时器；
  5. `EventsClose` 按 `(context.id, stream_id)` 仅关闭当前会话的 WS 订阅者，不影响同机其他浏览器标签页或 IPC 连接。

### 3.2 跨卡分工边界

- **`PC-20` vs `PC-15b`**：`PC-20` 交付 `daemon-server` 内置 HTTP/WS 服务端、静态托管、鉴权与三步确认，以及 `ui/src/api/{contract.ts,http.ts,http.test.mjs}`（及若 `P-4` 获批则含 `client.ts`/`client.test.mjs`）；`PC-15b` 负责浏览器模式全量增强 UI 页、双通道行为一致性验证与 G-04 正式性能/包体基线报告。
- **`PC-20` vs `PC-21b`**：`PC-20` 仅补 `LogsCleanup`/`LogsExport` 网关确认检验并透传 6 条日志命令占位；真实日志查询/统计/导出与服务日志目录 ACL 归 `PC-21b`。
- **`PC-20` vs `PC-10` / `PC-19a`**：`PC-20` 零改动 `runtime-host/**` 与 `services/**`，`DaemonOptions` 仅增单一 `pub web: Option<WebOptions>` 字段；Windows SCM 归 `PC-10`，Linux `systemd` 与代理数据面归 `PC-19a`（当前在 `agent/workbuddy/pc19a` @ `cb32e68`）。

---

## 4. 拟改文件白名单与方案 B'-2 依赖审计

### 4.1 拟改文件白名单

| 归属分层 | 文件路径 | 操作 | 修改原因与交叉说明 |
|---|---|---|---|
| `daemon-server` | `crates/daemon-server/Cargo.toml` | 修改 | 声明方案 B'-2 最小 HTTP/WS 依赖 |
| `daemon-server` | `crates/daemon-server/src/lib.rs` | 修改 | 导出 `pub mod web;`（限 `#[cfg(any(windows, target_os = "linux"))]`） |
| `daemon-server` | `crates/daemon-server/src/contract.rs` | 修改 | 增 `Peer::Web`、`AuthContext.auth_generation`、`Challenge`/`ChallengeProof`/`VerifiedWebConfirmation` |
| `daemon-server` | `crates/daemon-server/src/gateway.rs` | 修改 | `guarded_action` 补 `LogsCleanup`/`LogsExport`；增强 `Grant` 归属（含 `auth_generation`）；接入三步 Web 确认；`EventsClose` 按 `(context.id, stream_id)` 精准关闭；对齐 D-3 能力门禁 |
| `daemon-server` | `crates/daemon-server/src/service.rs` | 修改 | `DaemonOptions` 增单一 `pub web: Option<WebOptions>`（默认 `None`）；接入 `CompositeAuth`（全局会话 ID 分配器）与 `WebModule` 注册（与 `PC-10`/`PC-19a` 中度交叉，按最新 `main` rebase） |
| `daemon-server` | `crates/daemon-server/src/main.rs`、`crates/daemon-server/src/usage.txt` | 修改 | 解析 `--web-listen`、`--web-token-file`、`--web-dist-dir`、`--allow-insecure-non-loopback-http`（与 `PC-10`/`PC-19a` 共用 `parse_args`，串行 rebase） |
| `daemon-server` | `crates/daemon-server/src/web.rs`、`crates/daemon-server/src/web/{auth,confirm,ws,static_files}.rs` | 新增 | `WebModule`、`WebAuth`、`WebConfirmationAuthority`、RFC 6455 帧状态机 + 纯 Rust SHA-1、REST 路由与防穿越静态托管 |
| `daemon-server` | `crates/daemon-server/tests/web_api.rs` | 新增 | 静态托管、全模式认证、Origin/CSRF、WS 恢复、三步确认正反例、IPC 共存与 8s 停机集成测试 |
| `ui` | `ui/src/api/contract.ts`、`ui/src/api/http.ts`、`ui/src/api/http.test.mjs` | 修改/新增 | `contract.ts` 补齐 `PC-21a` 6 条日志命令；`http.ts` 实现 `after`、Cookie+CSRF 头、三步确认与有界退避/`dispose()` 守卫；补 `http.test.mjs` |
| `ui`（待批 `P-4`） | `ui/src/api/client.ts`、`ui/src/api/client.test.mjs` | 条件修改 | 若 `P-4` 获批：`ApiClient.requestConfirmation` 串接 `HttpDriver` 的 `challenge`/`verify` 钩子并补单测 |
| 打包与文档 | `tools/build-linux`、`docs/BUILD.md` | 修改 | `build-linux` 已有 `ui/dist` 时可选复制 `web-dist/`；`docs/BUILD.md` 说明 Web 参数与便携包不含 `web-dist/` 边界 |
| 锁文件 | `Cargo.lock` | 修改 | **仅新增 1 个零传递依赖纯 Rust crate `httpdate`** |
| **零改动区** | `public_dto.rs`、`generated.ts`、`proto.lock`、`crates/runtime-host/**`、`services/**`、`tools/build-windows.ps1` | **禁止改动** | 严格零变更 |

### 4.2 方案 B'-2 依赖与 Linux 无桌面审计

- **直接复用 `48ed4d0` `Cargo.lock` 已锁定 9 个纯 Rust crate**：`hyper = "=1.12.0"`、`hyper-util = "=0.1.21"`、`http = "=1.5.0"`、`http-body-util = "=0.1.5"`、`bytes = "=1.12.2"`、`hmac = "=0.12.1"`、`base64 = "=0.23.1"`、`subtle = "=2.6.1"`、`percent-encoding = "=2.3.2"`。
- **唯一新增外部 crate**：开启 `hyper/server` 仅引入 **1 个零传递依赖纯 Rust crate `httpdate`**（核查自本地 Cargo 缓存 `hyper-1.12.0/Cargo.toml`）。获批后执行**单次隔离 `cargo fetch`** 补入本地缓存，随后立即切回 `--locked --offline` 验证四目标。
- **WebSocket 实现**：在 `hyper::upgrade::on(req)` 之上实现最小受限 RFC 6455 服务端帧状态机与纯 Rust SHA-1（必须包含 RFC 6455 §1.3 测试向量单测，禁止引入 `sha2` 做 WS 握手）。
- **包体与 `FORBIDDEN_LINUX_DEPS=0`**：全程无 C/C++ 原生绑定、无 TLS native crate、无 Tauri/GTK/WebKitGTK 依赖；Release LTO+strip 下体积增量预计 `< 200 KiB`，`FORBIDDEN_LINUX_DEPS=0`。

---

## 5. 终端可执行验收矩阵

| 用例 | 验收场景 | 关键验证点 | 证据等级 |
|---|---|---|---|
| **T-01** | 默认不启动 Web | `DaemonOptions.web == None` 时无任何 TCP 监听端口 | 设计假设 / 待本机实测 |
| **T-02** | 静态托管与防穿越 | `GET /`、`/assets/*.js`、SPA 路由、安全响应头；拒绝 `..`、`\0`、反斜杠、符号链接/重解析点 | 设计假设 / 待本机实测 |
| **T-03** | 全模式 Token 认证 | 非回环缺 Token/宽权限/缺 `--allow-insecure-non-loopback-http` 拒启；回环同样校验 Token（含自动生成 `0600`/属主独占文件），禁匿名免密登录 | 设计假设 / 待本机实测 |
| **T-04** | Origin / CSRF / 禁 URL Token | 非法 `Origin` 返 `403`；缺防 CSRF 头返 `403`；query 含 `token` 返 `403` | 设计假设 / 待本机实测 |
| **T-05** | 全量 55 条命令与 D-3 边界 | 查询/修订写/`409 RevisionConflict`/同异 payload 幂等；`SubscriptionRefresh`/`ProbeStart` 锁外执行；8 类 D-3 命令返 `UnsupportedCapability`；6 条日志命令透传 | 源码已核实 / 待本机实测 |
| **T-06** | WS 恢复与精准 `EventsClose` | `events_open` + `GET /api/v1/events?streamId=...&after=...`；断线退避重连与 Lag/缺口 `ResyncRequired` 触发 `triggerResync`；`EventsClose` 仅关本会话 WS | 源码已核实 / 待本机实测 |
| **T-07** | 三步二次确认正反例 | `challenge` -> `verify`（HMAC + 60s TTL + 单次消费）-> `confirmation_open` 签发 `confirmationId` -> 业务写消费；裸布尔、超时、重放、跨会话/通道、Token 轮换、revision 漂移全拒 | 设计假设 / 待本机实测 |
| **T-08** | IPC 共存、缓存隔离与 8s 停机 | IPC 与 Web 同序号/同 `requestId` 不碰撞；`SIGINT`/`SIGTERM` 在 `STOP_TIMEOUT = 8s` 内逆序 `quiesce` -> `stop` -> `drain` -> `stop_host` -> `relay.shutdown` -> 释放锁退出 `0` | 源码已核实 / 待本机实测 |
| **T-09** | 四目标门禁与前端单测 | `tools/check-all.ps1`、WSL `sh tools/build-linux`、`cargo tree` 审计 `FORBIDDEN_LINUX_DEPS=0`、RFC 6455 §1.3 SHA-1 单测、`gitleaks` 0 泄漏，并**显式执行** `node --test ui/src/api/http.test.mjs`（若 `P-4` 获批含 `client.test.mjs`） | 待本机实测 |

---

## 6. 本机审核修订留痕（v1 → v2）与待 Codex 批复项

- **本机实码审核已闭合项**：① 补全 `contract.rs`/`CompositeAuth` 跨通道鉴权与共享会话 ID 分配器；② 修正 `Cargo.lock` 实查为已有 `hyper 1.12.0` 等 9 包仅缺 1 个 `httpdate`，修正 WS 握手为纯 Rust SHA-1；③ 改写二次确认严格对齐 `docs/05 §3.4` 三步闭环（经 `confirmation_open` 签发 `confirmationId`）；④ 收紧回环同样强制 Token 认证与 D-3 8 类命令对齐 IPC `C18-2`/`B1`；⑤ 修正 `gateway.rs` 行号、`host.rs` 日志命令实态、`ui/src/api/{contract.ts,http.ts}` 对齐、`EventsClose` 按会话隔离与 `tools/build-windows.ps1` 零改动边界。
- **待 Codex 审核批复项**：`P-1`（方案 B'-2 + 单次隔离拉取 `httpdate`）、`P-2`（全模式 Token 认证与非回环双守卫）、`P-3`（白名单、D-3 边界、验收矩阵与认领放行）、`P-4`（是否将 `ui/src/api/client.ts` 与 `client.test.mjs` 一并纳入 `PC-20` 白名单）。
