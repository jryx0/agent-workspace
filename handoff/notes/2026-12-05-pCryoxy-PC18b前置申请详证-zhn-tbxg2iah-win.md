---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b
model: 取证阶段 Gemini 4 Carbon (High)；成文阶段 Claude Opus 5.5 (Medium)（会话中途由人类切换）
date: 2026-12-05
status: pre-application-awaiting-dispatch-review
base: origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# PC-18b 前置申请详证

摘要见 [PC-18b 前置申请](../2026-12-05-pCryoxy-PC18b前置申请-zhn-tbxg2iah-win.md)。本轮只读：未建分支/worktree、未编码、未跑构建或测试、未装依赖、主工作树只读（`main` = `origin/main` = `53bda7d`，干净）。下文行号均对应 `53bda7d`。

## 0. 现状核对（申请依据）

| 位置 | 事实 |
|---|---|
| `daemon-server/src/service.rs:165-208` | `run_local` 固定 `NoPlatformProxy`、`NoConfirmation`，`HostConfig::windows(paths, PathBuf::new(), …)`，核心路径为空；`run_assembly:256-262` 只有 25ms 事件泵，**没有** traffic/probe/订阅定时循环。 |
| `runtime-host/src/recovery.rs:132-237` | `open_headless` 清空 `core_path`、`proxy_enabled=false`、`BuildContext.inbounds` 为空、不建 relay 的入站改写与 `core-access.log`；最后 `enable_headless_mode()`。 |
| `runtime-host/src/host.rs:1302-1323` | headless 只放行 11 个查询命令，其余返回 `UnsupportedCapability`；`:1324` headless 不进宿主幂等缓存；`:1464` headless 不报 `core_version`。 |
| `runtime-host/src/windows.rs:21-99` | `open_windows` 才有完整装配（probe 端口、入站、relay 改写、access log、geo labels、调度器）。ADR §5 禁止复制它。 |
| `daemon-server/src/gateway.rs:157-174` | 网关对凭据类、订阅、备份、导入、operation 命令一律 `UnsupportedCapability`；`:140-142` 网关 state 锁跨越 `host.dispatch` 全程。 |
| `tauri-app/src/lib.rs:537-566` | 桌面进程直接 `open_windows` 持有宿主；**未取任何数据根文件锁**；`:568-578` 关窗=隐藏；`:635-639` `RunEvent::Exit` 调 `stop_public`；`:467-535` 两个后台循环在桌面进程内。 |
| `daemon-server/src/storage.rs:21-79` | `WriterGuard` = `<root>/.writer.lock` 上的 `File::try_lock`，Windows 另要求根目录 owner=当前 SID 且 DACL 只含本人/SYSTEM/Administrators（`storage/windows.rs:83-162`）。 |
| `plugin-xray/src/supervisor.rs:60-71,136-139` + `contracts/core-lock.json:19-27` | 直连核心校验要求 `executable` 钉；Linux x86_64 资产只有 zip、`abi: unknown`、**无 executable 钉** → Linux 上 `VerifiedCore::verify` 必返回 `IncompatibleVersion`。 |
| `native/xray-bridge/abi/*` | Runtime ABI v2 已实现（`pc04_runtime_v2.h`、`runtime_v2_linux_amd64.go`、C shim），仅 linux/amd64；`bridge.status=baseline-declared`，无锁定的桥产物；受限 profile 拒绝全部业务节点出站（G6）。 |

## 1. 拟改文件白名单

| 文件 | 改动 | 必要性 |
|---|---|---|
| `crates/daemon-server/src/service.rs` | 平台后端按 cfg 选择（Windows 用户会话 daemon 用 `WindowsRegistryProxy`；Linux 保持 `NoPlatformProxy`，仅 LocalProxy）；新增 `--core-dir` 解析后的核心路径注入；把 traffic/probe/订阅三个后台循环从桌面迁入 daemon（不持网关锁做网络等待）；Linux 分支装配 ABI v2 运行时并纳入逆序停机栈。 | 必改 |
| `crates/daemon-server/src/main.rs`、`src/usage.txt` | 新增可选参数 `--core-dir <dir>`；无此参数时行为=现状（stopped/planned）。 | 必改 |
| `crates/daemon-server/src/gateway.rs` | 放开 `:157-174` 中可在本机已认证 IPC 上安全执行的命令（见 §4.3）；订阅类命令改用宿主已有 `prepare_subscription_download → 释放锁下载 → complete_*`；新增网关内确认分段（`prepare_confirmation` / `complete_confirmation`）供 IPC 客户端回传原生弹窗结果。`HostBackend` 是 `pub(crate)`，扩展不触及 §3 冻结签名。 | 必改 |
| `crates/daemon-server/src/ipc.rs` | 新增内部帧 `confirm_prompt` / `confirm_result`（仅本机 IPC，非公开 DTO）；新增 `pub mod client`（帧编解码与连接，供 tauri-app 复用，单一线格式来源）。`serve`/accept 主循环不改。 | 必改 |
| `crates/daemon-server/src/ipc/client.rs`（新） | Windows：`ClientOptions` + `SECURITY_IDENTIFICATION`；Linux：`UnixStream`。只做连接与 4 字节长度帧。 | 新增 |
| `crates/daemon-server/src/linux_runtime.rs`（新，`cfg(all(target_os="linux", target_arch="x86_64"))`） | ABI v2 绑定：`libc::dlopen` 加载经 SHA-256 校验的桥 `.so`、取 3 个符号、`create_start/status/close` 安全封装；父目录 0700 创建/删除；ticket 生成与 verifier。 | 新增 |
| `crates/daemon-server/src/lib.rs` | 各加 1 行 `mod`。 | 必改 |
| `crates/daemon-server/src/tests.rs`、`tests/lifecycle.rs`、`tests/thin_client.rs`（新） | 见 §6。 | 测试 |
| `crates/daemon-server/Cargo.toml` | 见 §1.1。 | 必改 |
| `crates/runtime-host/src/recovery.rs`、`windows.rs`、`host.rs`、`lib.rs` | 见 §5 逐文件表。 | 必改 |
| `crates/tauri-app/src/lib.rs` | 启动模式选择、IPC 客户端驱动、事件订阅转发、退出语义（§4）。 | 必改 |
| `crates/tauri-app/src/client_mode.rs`（新） | 客户端模式的命令转发、事件泵、确认弹窗回传。 | 新增 |
| `crates/tauri-app/Cargo.toml` | 新增 path 依赖 `pcryoxy-daemon`（lib `daemon_server`）。 | 必改 |
| `tools/build-linux` | 仅当 §3 选项 L1 获批：增加对已锁定桥 `.so` 的校验与 staging，不构建、不下载。 | 条件 |
| `docs/BUILD.md` | daemon 运行方式、客户端模式、Linux ABI 边界说明。 | 必改 |

不改：`ui/src/**`（含 `generated.ts`）、`public_dto.rs`、任何 `.proto`/`proto.lock`/`descriptor.pb`、`contracts/**`、`native/xray-bridge/**`、`crates/plugin-xray/**`、`crates/runtime-host/src/relay.rs`、`persistence.rs`、`confirmation.rs`、`system_proxy.rs`、根 `Cargo.toml`。

### 1.1 Cargo.toml / Cargo.lock

- 外部包新增：**0**。
- `crates/daemon-server/Cargo.toml`：加 `getrandom = "=0.4.3"`（已在锁内，`runtime-host` 已用，用于 256-bit ticket）。tokio 现有 features 够用。
- `crates/tauri-app/Cargo.toml`：加 `pcryoxy-daemon = { path = "../daemon-server" }`。该包已在锁内，传递依赖（`windows-sys 0.61.2` 等）均已锁定。
- 预期 `Cargo.lock` 仅改 `pcryoxy-daemon` 与 `pcryoxy-app` 两个本地包的 `dependencies` 列表行，外部包条目与 checksum 零变化。实施首步用 `cargo metadata --locked --offline` 与 `cargo tree -p pcryoxy-app -p pcryoxy-daemon --locked --offline` 前后对比；出现任何新包或版本变化即停手重新申请。
- 依赖方向只允许 `tauri-app → daemon-server`，daemon 不得反向依赖 tauri；Linux 禁入依赖靠 `cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu` 复核（§3.4）。
- 不选方案：把 `WriterGuard` 挪进 `runtime-host`（会跨 daemon/runtime-host 两方所有权，且 Windows 严格 DACL 会让便携 `data/` 失败，见 §4.2）。

## 2. public_dto.rs / .proto

**不改。** 依据：
- 运行态展示复用现有 `RuntimeDto`（`platform/libc/supportStatus/coreVersion/bridgeVersion/geoVersion`）；客户端模式对 UI 透明，连不上 daemon 时以既有 `ApiResult::Err{CoreUnavailable}` 返回。
- 确认回传、文件分块、客户端模式均是 daemon 本机 IPC 内部帧，不进 SDK `Command` 注册表、不生成 TS。
- ADR §3 冻结的 `Authenticator`/`CommandGateway`/`DaemonModule`/`RunningModule`/`HostFactory`/`PlatformExtension`/`WebConfirmationAuthority` 签名不改；新增能力只落在 `pub(crate)` 的 `HostBackend` 与 `Gateway` 固有方法上。

若审核认为确认回传帧应进入公开契约，则另提 ADR 修订，本卡不越权。

## 3. Linux：Runtime ABI v2 绑定与 UID/ticket

### 3.1 先决阻塞（需人类/审核裁定）

1. **Linux 直连核心无法校验**：`core-lock.json` Linux 资产无 `executable` 钉（§0）。补钉属跨模块契约（PC-13a 批复 C1-2 已认定），本卡不改。
2. **ABI v2 只能跑受限 profile**：桥拒绝全部业务节点出站（G6/ADR-01），所以 Linux 走 ABI v2 时不能转发代理流量，只能证明「绑定、UID/ticket、生命周期、逆序停机」。
3. **桥产物未锁定**：`bridge.status = baseline-declared`，没有已锁定的 `.so` 大小/哈希。

选项：

| 选项 | 内容 | 影响 |
|---|---|---|
| **L1（建议）** | 本卡交付 ABI v2 绑定代码 + UID/ticket + 生命周期 + 错误映射；测试用 WSL 内由 `native/xray-bridge` 离线构建的夹具 `.so`（路径与 SHA-256 由测试环境变量注入，`#[ignore]`，与 `PC07_XRAY_BIN` 同模式）；生产路径在无锁定桥产物时返回 `UnsupportedCapability`，`supportStatus` 保持 `planned`。另立契约卡补 Linux 核心 executable 钉与桥产物锁。 | 卡面「绑定与校验」可在 L-CI 证明；Linux 数据面可用性推迟，不伪报 ready。前提：WSL 的 Go 模块缓存能离线构建，**未验证**，不行则改 L2。 |
| L2 | 只交付绑定代码与 Rust 侧纯单元测试（伪造 ABI 函数表），不做真实 `.so` smoke | 证据弱；ABI v2 设计 §5 第 16 条「Rust FFI smoke」仍未完成。 |
| L3 | 本卡内同时补 `core-lock.json` Linux 钉 + 桥产物锁 | 扩大到 contracts 与 build 清单，需 PC-02/契约所有者批准，不建议并入。 |

### 3.2 接入点

- 位置：`daemon-server/src/linux_runtime.rs`，作为 `service.rs` 资源栈中「宿主/核心」层的一项；`WriterGuard` 获取后、模块启动前 create，停机时在 relay/宿主之后、释放 `WriterGuard` 之前 close。
- 加载：`libc::dlopen(RTLD_NOW|RTLD_LOCAL)`，加载前打开文件、校验大小+SHA-256、`O_NOFOLLOW`、owner=euid、非组/他人可写；不在 build.rs 链接，所以 Windows/Android/无桥的 Linux 构建不受影响。符号：`PC04ABI_v2_version`、`…_runtime_create_start`、`…_runtime_status`、`…_runtime_close`；先比版本=2。
- socket：`<data-root>/bridge/<random>/control.sock`；父目录由 daemon 以 0700 创建并在失败或 close 后删除（ABI 设计 §2 所有权）。
- UID：`allowed_client_uid = geteuid()`（daemon 自身是唯一 RPC 客户端；`storage.rs:101-103` 已拒绝 root）。
- ticket：`getrandom` 32 字节 → base64url 无 padding 43 字节（手写编码，不加包）→ SHA-256 → 传 verifier；原始 ticket 放 `Zeroizing`，不落盘、不进日志/错误/事件。
- 认证 RPC 证明：ABI 本身只做 create/status/close，ticket 校验发生在 gRPC 层。证明方式二选一，**待审**：(a) 复用已锁 `h2 0.4.21` 在 `UnixStream` 上发一次 `QueryState`（需在 daemon 加 `h2`/`http` 依赖行，均已锁，Cargo.lock 只增边）；(b) 不在 daemon 加 gRPC 客户端，只在 `#[ignore]` 集成测试里用 Go 侧现成测试客户端。建议 (a)，否则「ticket 被实际校验」只能靠 Go 测试旁证。

### 3.3 拒绝语义与错误码映射（全部用既有 `ErrorCode`，不带原文）

| 来源 | 情形 | 映射 | 行为 |
|---|---|---|---|
| daemon IPC | 对端 UID/SID/会话不符 | `PermissionDenied` | 现有 `LocalAuth`，不改 |
| `dlopen`/符号/文件校验 | 文件缺失、哈希或大小不符、属主/权限不符 | `IntegrityFailed` | 不 create，不重试 |
| ABI | `ABI_VERSION_MISMATCH` | `IncompatibleVersion` | 同上 |
| ABI | `INVALID_ARGUMENT` | `InternalError` | 参数由 daemon 构造，出现即内部缺陷 |
| ABI | `PROFILE_REJECTED` / `GEO_PREFLIGHT_FAILED` | `PreflightFailed` | 零 handle，删父目录 |
| ABI | `CORE_CREATE_FAILED` / `CORE_START_FAILED` / `INITIAL_PUBLISH_FAILED` / `TRANSPORT_FAILED` | `CoreUnavailable` | 同上 |
| ABI | `SERVICE_REGISTER_FAILED` / `INTERNAL_ERROR` / `INVALID_HANDLE` | `InternalError` | 同上；运行中出现转 Failed |
| ABI | `BUSY` | `CoreUnavailable`（retryable） | 不并发 create |
| ABI | `ALREADY_CLOSED`（close） | 视为成功 | 幂等 |
| ABI status | `FAILED` 相 / `ready=0` | `RuntimeDto.phase=Failed` + `CoreUnavailable` | 走逆序 close，删父目录 |
| gRPC | ticket 缺失/重复/格式错/错票、UID 不符 → `PermissionDenied` | `PermissionDenied` | 不重试，记一次固定 `CoreStartFailed` 运行日志 |
| gRPC | 非 READY → `Unavailable` | `CoreUnavailable` | |

### 3.4 Linux 禁入依赖保持 0

daemon 不链接 Go；dlopen 只用已依赖的 `libc`。验收命令：`cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu --locked --offline -e normal` 对 tauri/wry/webkit2gtk/gtk/gdk/javascriptcore/soup/openssl-sys 八类命中 0（沿用 PC-18a 复审口径）。`tauri-app → daemon-server` 的新边不影响该树。

## 4. tauri-app 连接常驻 daemon

### 4.1 模式选择（复用 PC-18a 鉴权 IPC，不另开通道）

1. 解析数据根（现有 `portable::resolve_data_dir`，不改）。
2. 打开 `<root>/.writer.lock` 并 `try_lock`：
   - **成功** → 便携模式，**行为与现状相同**（`open_windows`），并在进程生命周期内持有该锁。
   - **WouldBlock** → 数据根被 daemon（或另一桌面实例）占用 → 用 `daemon_server::ipc::client` 连接该根对应的管道/socket。管道名算法与 `ipc/windows.rs:29-33` 一致（daemon 侧 `paths.root` 是规范化路径，客户端同样用 `fs::canonicalize` 后去 `\\?\` 前缀再算，实施时补一条对齐测试）。连接被拒或超时 → 原生错误框提示「数据目录正被其他 pCryoxy 进程使用」后退出，**不**打开宿主、不写数据目录。
3. 客户端模式下 Tauri 命令全部转发到 IPC `dispatch` 帧；事件经第二条连接 `subscribe` 帧接收后 `emit(EVENT_NAME)`；遇 `ResyncRequired` 重新 `events_open`。

### 4.2 不同时写同一数据目录

- 互斥依据：daemon 的 `WriterGuard` 与桌面便携模式锁的是**同一个文件同一种 OS 排他锁**（`File::try_lock`）。谁先拿到谁写，另一方要么转客户端，要么拒启。这兑现 ADR §3.3 第 1 步「桌面独立宿主与 daemon 共用锁协议」。
- 桌面侧只取锁，**不**套用 daemon 的严格 DACL 检查：便携 `data/` 常继承上级 ACL，套用会让现有便携版启动失败，违背「行为不变」。代价：daemon 仍要求严格 DACL，所以「daemon 指向便携 `data/`」在继承 ACL 宽松的目录下会被 daemon 拒绝（`PermissionDenied`），这是既有 PC-18a 行为，写进 BUILD.md。
- 客户端模式下桌面进程不调用任何 `persistence`/`open_windows`/日志写入，不打开 `data/` 内文件（`app_open_data_dir` 只打开资源管理器）。
- 桌面后台循环（`lib.rs:467-535`）只在便携模式启动；客户端模式由 daemon 负责（§1 service.rs）。

### 4.3 客户端模式命令覆盖

- 直接转发：除下两项外的全部公开命令。gateway 放开凭据类命令的理由：IPC 对端已核验为同一用户 SID+同一 logon 会话（`ipc/windows.rs:77-98`、`Listener::bind:162-178`），与桌面进程内调用同一信任域。
- 确认：`confirmation_open` → daemon `prepare` → `confirm_prompt` 帧 → 桌面 `spawn_blocking(MessageBoxW)` → `confirm_result` 帧 → daemon 重取锁核 revision 后 `complete`。绑定到同一 `AuthContext`、同一连接、一次性；超时 60s 视为取消。对应 ADR §3.4 第 5 条。
- 文件导入/备份字节（`__pcryoxy_import_stage_file`、`__pcryoxy_backup_*`）：IPC 请求上限 64 KiB，而导入上限 1 MiB、备份 4 MiB。**待审选项**：B1 本卡客户端模式下这三项返回 `UnsupportedCapability`，UI 照常显示错误（不改 `ui/src`），分块传输另卡；B2 本卡加 64 KiB 分块 stage 帧。建议 B1，控制范围。

### 4.4 退出语义与「关窗不断流」

- 关窗=隐藏（现状不变）。客户端模式下托盘「彻底退出」与 `RunEvent::Exit` 只关闭 IPC 连接，**不**发送任何停止命令（ADR §3.4 PC-18b 条）。托盘「启动/停止代理」仍走 `RuntimeSet`，是用户显式操作。
- 验收方法：
  1. L-CI（受控集成，`#[ignore]` 真实 Xray，同 `windows_core` 模式）`tests/thin_client.rs`：起 daemon（`--core-dir` 指向 `PC07_XRAY_BIN` 目录）→ 客户端 `RuntimeSet start LocalProxy` → 经 SOCKS5 建立到本地回显服务器的长连接并持续收发 → **丢弃全部 IPC 连接**（模拟桌面退出）→ 断言长连接 5 秒内持续收发、新建连接仍可经代理、新客户端重连后 `app_snapshot.runtime.phase=ready` 且 `configRevision` 不变。
  2. L-CI 单元：tauri 模式选择（锁可得→便携；锁被占+有端点→客户端；锁被占+无端点→拒启且不写目录）；客户端模式 Exit 不产生任何 dispatch 帧。
  3. 人工点验（非 L-CI，归 PC-10/人类）：真实窗口关闭/托盘退出后浏览器下载不中断。

## 5. 与 PC-21a 的 runtime-host 文件分界

| 文件 | 改动段 | 目的 | 能否不改 | 申请 |
|---|---|---|---|---|
| `host.rs` | `:295-302,896-899`（`headless` 字段与 `enable_headless_mode`）、`:1302-1337`（headless 命令闸门与缓存豁免）、`:1428-1473`（`runtime_dto` 的 platform/libc/coreVersion） | 引入「daemon 运行模式」：有核心时放开写命令，无核心时保持现状；Linux 平台字段正确 | 不能 | **独占** |
| `recovery.rs` | `open_headless:132-237` | 接受核心路径/平台代理，装配 relay 入站改写与 access log，与 `open_windows` 共用装配函数 | 不能 | **独占** |
| `windows.rs` | `open_windows:21-99` | 抽出共享装配函数给 `recovery.rs` 用（ADR §5 禁止复制），行为不变 | 可不改但会复制代码，违反 ADR | **独占** |
| `lib.rs` | `:23-24` 导出行 | 导出新装配入口 | 1 行 | 共享（≤2 行） |
| `relay.rs` | 无 | 只调用既有 `new/rewrite_inbounds/core_access_log/sync/stop/shutdown`（`:940,976,1014,1056,1141,1154`） | 是 | **0 行**，归 PC-21a |
| `persistence.rs`、`confirmation.rs`、`system_proxy.rs`、`events.rs`、`backup.rs`、`secret_store.rs` | 无 | — | 是 | 不改 |

与调度预案一致：PC-18b 独占 `host.rs`、`recovery.rs`、`windows.rs`；PC-21a 独占 `relay.rs` 日志段与新日志模块；`lib.rs` 各 ≤2 行。`host.rs` 中 `ConnectionLogsSnapshot/Clear` 的处理函数本卡不碰。PC-18b 先合入，重叠由 PC-21a rebase。`persistence.rs` 本卡不碰；若 PC-21a 需要改 `HostPaths::logs_dir`，不冲突。

## 6. 验收与测试

### 6.1 L-CI（作者送审前实跑并附命令与退出码）

| 验收 | 测试 |
|---|---|
| daemon 接入核心编排（Windows） | `daemon-server` 新单测：`--core-dir` 缺省时 phase=stopped/planned（回归 PC-18a）；有核心时写命令可执行。`tests/thin_client.rs`（`#[ignore]`，真实 `xray.exe v26.11.9`）：启动→切节点→停止→重启恢复。 |
| 后台循环迁入 daemon | 单测：traffic/probe/订阅 tick 在无客户端时仍运行；订阅下载期间网关可处理其他命令（下载期不持锁）。 |
| Linux ABI v2 绑定 | WSL 单测（伪函数表）：版本不符、哈希不符、各 ABI 码 → §3.3 映射全覆盖；create 失败删父目录；close 幂等（`ALREADY_CLOSED` 视为成功）；ticket 编码为 43 字节规范 base64url，verifier 与 Go `runtimeTicketMatches` 算法一致（固定向量）。WSL `#[ignore]` FFI smoke（L1 获批时）：真实 `.so` create/status/close 两次、socket 0600/父目录 0700、错票与错 UID 被拒、close 后父目录消失。 |
| UID/ticket 拒绝语义 | 同上；daemon IPC 侧错 UID 沿用 PC-18a `native_ipc_denies_unverified_peer_before_dispatch_and_rebinds`。 |
| tauri 客户端模式 | `tauri-app` 单测：模式选择三分支；管道名与 daemon 一致；客户端 Exit 不发 dispatch；确认回传超时=取消。 |
| 关窗不断流 | §4.4 第 1、2 项。 |
| 单写者 | 新增：桌面便携锁占用时 daemon 启动返回 `PermissionDenied`；daemon 占用时桌面不打开宿主。 |
| 停机 | 回归 PC-18a 逆序停机测试；新增：Linux ABI handle 在 relay/宿主之后、`WriterGuard` 之前关闭（trace 断言）。 |
| 统一门禁 | Win+WSL `cargo test -p pcryoxy-daemon -p runtime-host -p pcryoxy-app --locked --offline`；四目标严格 Clippy；WSL `sh tools/build-linux`；`cargo tree` 禁入依赖 0；`tools/check-all.ps1 -GitRange 53bda7d..HEAD` 7/7 exit 0；Gitleaks 0；串行执行。 |

### 6.2 只能在真机/特权环境验证（移交）

- **PC-10**：Session 0 SCM 服务下 daemon 运行与 SCM stop 映射；服务 SID ACL 数据根；Session Agent 代写登录用户 HKCU（本卡 Windows daemon 只在用户会话前台运行，直接写本人 HKCU）；真实桌面关窗/托盘退出人工点验；跨用户、跨 logon 会话的 IPC 拒绝实测。
- **PC-19a**：systemd 低权限账户下 daemon+ABI v2、`0700/0600` 目录在服务账户下的实测、启动通知/重启恢复；Linux 真实代理数据面（依赖 Linux 核心钉与桥产物锁的契约卡）。
- **PC-19b**：TUN/策略路由，与本卡无关。

## 7. PC-18a 的 os error 232 重建路径

- 本卡**不修改** `ipc/windows.rs::Listener::accept`（`:180-197`）。但客户端模式让桌面成为常驻 IPC 客户端，反复连接/断开会更频繁地经过该路径，所以算「触及使用面」。
- 已知事实：复审记录指出锁定的 mio 1.2.5 把同步 `ERROR_NO_DATA` 视为连接成功，经 Tokio 的 `connect().await` 很可能根本拿不到 232，因此真实 OS 时序难以稳定复现。
- 补可复现测试（申请小幅改动 `ipc/windows.rs`，仅抽出纯函数，不改行为；若审核不同意改该文件，则只做第 2、3 项）：
  1. 把 `:187-191` 的判断抽成 `fn rebuild_on(error: &io::Error) -> bool`，单测覆盖 `from_raw_os_error(232)`、`BrokenPipe` 为 true，`ERROR_ACCESS_DENIED`、`ERROR_PIPE_BUSY` 为 false。变异检查：删掉任一条件后测试变红。
  2. 压力测试：用 `windows-sys` 的 `CreateFileW`+`CloseHandle`（非 overlapped，不经 Tokio 客户端）在 daemon 未轮询 accept 前后各打开关闭 1000 次，断言 daemon 不退出且随后正常请求成功。只证明「不崩」，不声称复现了 232。
  3. 客户端模式集成测试中让桌面客户端连接后立即断开 100 次再正常连接。
- 交付说明里照实写：232 分支的逻辑由单测证明，OS 层是否会经 Tokio 返回 232 仍无实证。

## 8. 待审核/人类裁定清单

1. §3.1 选 L1/L2/L3；L1 下 WSL 能否离线构建桥 `.so`（未验证）。
2. §3.2 认证 RPC 证明选 (a) 在 daemon 加已锁 `h2`/`http` 依赖行，或 (b) 只用 Go 测试旁证。
3. §4.3 文件导入/备份字节在客户端模式选 B1 或 B2。
4. §7 是否允许在 `ipc/windows.rs` 抽出纯函数（不改行为）。
5. 新增 daemon 参数 `--core-dir` 的命名。
6. 模型厂商：调度审核会话为 Claude（Anthropic），本申请成文阶段也是 Claude Opus 5.5（取证阶段为 Gemini 4 Carbon）。若要求申请/实施作者与审核方厂商不同，请指定实施阶段模型（建议 Gemini 或 OpenAI 系）或更换审核方。
