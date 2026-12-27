---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · 带核心联验前置差额只读核对详证

2026-12-27 11:16 UTC+8。依据 G [09a3c56](../2026-12-27-G复审08夹具退修与09写锁P1通过-hzh-mac-b.md)、[6eb9949 第 58–72 行](2026-12-21-PC09-fix2原生服务与IPC取证及交还准备-hzh-mac-b.md)、`438f458`、`415ec5f` 及所有者提交授权，在冻结基线 `agent/antigravity/pc09-fix2` `6faed6cdec5397b9931e1971d38d757ac4738ece`（树 `c4602f285d19bcfd659fc9ebf51171d2d7213aa2`）与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树 `266cdbd24179434d16d4480f9b8261b842c997a2` 上完成只读核对。

- **基线一致**：`6faed6c` 与 `266cdbd` 中 7 份核心文件逐字节一致：`service.rs` `72a83ab2...`、`gateway.rs` `bce723a7...`、`host.rs` `6682387b...`、`recovery.rs` `715f5142...`、`src/tests.rs` `11c2139d...`、`tests/thin_client.rs` `341da7e2...`、`tests/lifecycle.rs` `92e0e2d4...`。
- **方法差别保留**：保留 `09a3c56`/`415ec5f`/`eca5089` 既有差别——原 10 轮并行 `lifecycle` 与独立精确双读仅用工具默认超时（无专属进程组），四条 `--exact` 单跑与受控失败清场演练才用专属进程组包装。本轮未补跑写锁组或 Windows，未改产品，不接管独立验证。

## 一、三层路径区分、入口与已有断言定位（对照 `6eb9949` 模拟证据）

### 1. 无核心 IPC（`DaemonNoCore`，`has_core = false`）

- **入口链**：`crates/daemon-server/src/service.rs:313` `run_local` / `L330` `run_local_with_session_ttl` → `L358` `run_local_with_options_and_auth`（`resolve_core_path(None)` 返回空路径、注入 `NoPlatformProxy` + `NoConfirmation`）→ `crates/runtime-host/src/recovery.rs:255` `open_daemon` → `L339` `enable_headless_mode`（`host.rs:1220`）→ `service.rs:464` `run_assembly_with_options(..., has_core = false)`。
- **已有断言**：
  - `crates/daemon-server/tests/lifecycle.rs`（Linux `L230/247/265/641/706/865/1120/1136`、Windows `L1147/1274`，全部走 `run_local`）；
  - `crates/daemon-server/tests/thin_client.rs:104`（快照、`EventsOpen`/`EventsClose`、断连重连、`ImportSubmit` 返 `unsupported_capability`）；
  - `crates/daemon-server/src/tests.rs:117/264/377/478/503`、`service.rs:682`、`ipc.rs:163`、`gateway.rs:1803-2304` `probe_tests`（全为内存 `TestHost`/`OpHost`/`DelayedTrafficHost`/`Backend` 模拟后端）。
- **行为边界**：`service.rs:516` `if has_core` 为假时不启动 `background_loops`（自动探测与定时订阅均不运行）；`host.rs:1493` `check_probe_mode` 对 `DaemonNoCore` 直接拒绝探针与重启并返回 `UnsupportedCapability`。

### 2. 真实带核心路径（`DaemonWithCore` / `Desktop`，`has_core = true`）

- **装配入口**：`crates/daemon-server/src/main.rs:64-110`（`--data-dir`/`--core-dir`）→ `service.rs:350` `run_local_with_options` → `L358` `run_local_with_options_and_auth` → `L286` `resolve_core_path` → `L84` `NativeFactory::recover` → `recovery.rs:255` `open_daemon`（`L268` `VerifiedCore::verify` → `L140` `build_xray_host` 装配 `XrayCoreAdapter` + `Http204Prober` + `MonotonicClock` → `L337` `enable_daemon_core_mode`）→ `service.rs:464` `run_assembly_with_options(..., has_core = true)`。
- **自动循环**：`service.rs:520-557`（2s tick → `gateway.traffic_tick()` → 达到 `probe_interval` 后调用 `gateway.run_scheduled_probe_cycle()` → `record_probe_error` + `automatic_start` 防提前）。
- **手动与重启（网关分批路径）**：`gateway.rs:792` `dispatch_inner` 分流 `ProbeStart | RuntimeRestartCore` → `L979` `dispatch_probe_lock_free` → `L907` `enqueue_probe` → `L1069` `supervise_probes` → `L1132` `check_job` → `L1150` `execute_probe`（经 `HostAdapter` `service.rs:196-233` 调 `host.rs:1503/1570/1597/1634/1655` 租约分批、`L309` `run_tracked`、`L5345` `restart_for_probe_with_receipts` 在同锁登记停/启双操作归属、`L1724` `finish_probe_command`）。
- **宿主 Direct 路径**：`host.rs:1687` `probe_tick` → `L1691` `direct_probe`；`L5291` `probe_start`；`L5300` `runtime_restart_core` → `L5337` `restart_for_probe` + `direct_probe`；`L5357` `restart_for_probe_inner` → `L5382` `runtime_set`（先 `stop` 后 `start`）。`HostAdapter` 不经 `direct_probe`，真实带核心下「网关分批」与「宿主 Direct」分属两条调用链。
- **停机与排空顺序（`service.rs:604-629`）**：① `STOP_TIMEOUT(8s)`（`L26/604`）→ ② `loop_stop_tx`（`L605`）→ ③ `gateway.cancel_background_work()`（`L606`，`gateway.rs:468`）→ ④ `stop_transports`（`L607`，逆序 `quiesce` 再 `stop`，`ipc.rs:126/133` 等客户端退出并释放端点）→ ⑤ `background_loops` join/abort（`L608-618`）→ ⑥ `gateway.drain_blocking_work(deadline)`（`L619`，依次 `probes.wait_idle()` 与 `blocking.wait_idle()`，`gateway.rs:479-493`）→ ⑦ `gateway.stop_host()`（`L620` → `host.rs:1290` `stop_public`：停核心→恢复代理→`invalidate_probe`→`sync_connection_relay`→写指针）→ ⑧ `relay.shutdown(deadline)`（`L621-623`）→ ⑨ `platform_session.stop(deadline)`（`L624-626`）→ ⑩ `check_deadline`（`L627`）→ ⑪ `drop(gateway); drop(writer)`（`L628-629`）。
- **撤权机制**：`ipc.rs:351-356` `Revoke(AuthContext)` 在连接退出 `Drop` 时撤权，`L397-408` 读帧前后核对端身份与有效期；默认 `SESSION_TTL` 30 分钟（`gateway.rs:28`）。
- **现有带核心测试（均 `#[ignore]`，未覆盖 PC-09 矩阵）**：`tests/thin_client.rs:180`（仅 Windows 单节点转发/断连保活/停机/删节点，无探针/重启/撤权）；`crates/runtime-host/tests/windows_core.rs:64`（仅 Windows `open_windows` 2 节点导入/改配/重启，无探针）；`tests/linux_abi_smoke.rs:58`（仅独立测 `linux_runtime.rs` ABI v2 `.so`，未接入 `service.rs`/`recovery.rs`）。

### 3. 本轮新核出的 6 项代码与观测硬缺口

1. **Linux 带核心 daemon 装配未接通**：`service.rs:290-292` `resolve_core_path` 与 `recovery.rs:265-267` `open_daemon` 均硬编码 `if !cfg!(windows) { return Err(ErrorCode::IncompatibleVersion); }`，且 `service.rs:299` 固定寻找 `xray.exe`；`linux_runtime.rs` 未接入 `service.rs`/`open_daemon`/`XrayCoreAdapter`。`266cdbd` 当前无法在 Linux 上装配带核心 daemon。
2. **`service.rs` 硬编码外网 `probe_url`，阻断零外网联验**：`service.rs:366-370` 硬编码 `"https://www.gstatic.com/generate_204"`，`DaemonOptions`（`L278-284`）和 CLI（`main.rs:64-109`）均无 `probe_url` 入口，全仓无修改 `state.probe_url` 的公共命令（`recovery.rs:114` 初始化落盘后只读）。不改冻结代码直接启动 `run_local_with_options` 会经 `Http204Prober`（`engine-scheduler/src/probe.rs:58`）向外网发包，违背离线隔离；须预置隔离 `state.pointer.json` 指向本地 `127.0.0.1` 204 靶点，或经裁定解冻后开放受控注入。
3. **Windows 带核心默认绑定 `WindowsRegistryProxy`（R3 风险）**：`service.rs:390-399` 对 `cfg!(windows) && has_core` 固定注入 `WindowsRegistryProxy`（`system_proxy.rs:82` 读写 `HKCU\...\Internet Settings`），且 `config.proxy_enabled = options.proxy_enabled.unwrap_or(has_core)`（CLI 默认 `true`）。联验必须显式 `proxy_enabled: Some(false)` 且禁测 `SystemProxy`，防止触碰真实用户系统代理。
4. **网关分批与宿主 Direct 路径分离**：IPC 的 `ProbeStart`/`RuntimeRestartCore` 走 `Gateway::execute_probe` 租约分批，不经过 `host.direct_probe`；`direct_probe`/`probe_tick` 仅在宿主直调（`Desktop`）路径触发，两类带核心路径需分别核验。
5. **真实 IPC 在途 `dispatch` 与断连撤权时序未实证**：`ipc.rs:487-490` 在途 `dispatch` 未包裹 `race(wait_stop, ...)`，客户端在探针/重启等待期间断连不会立刻触发 `Revoke::drop`，需待 `dispatch` 返回写回失败才退出撤权，与内存测试直调 `c.revoke()` 存在真实行为差额；真实管道/套接字下的 TTL 到期与断连撤权对照均缺少实证。
6. **缺少生产级逐批/映射/实发/排空可观测面**：现行仅 `host.rs:1428` `log_probe`（健康态与 `GroupSwitch`）、`L1771` `NodeHealthBatch` 与 `OperationChanged` 对外可见；`gateway.rs:539` `record_probe_error` 只写私有 `ProbeQueue::{last_error, failures}` 无日志/读取口；**全链路缺失**轮号、代次（`probe_generation`/`rounds.generation`）、批号（`ticket.batch`）、并发峰值、`set_probe_nodes`/`reconcile` 映射次数增量（`plugin-xray/src/lib.rs:917/1074`）、`Http204Prober` 实发计数（`probe.rs:58`）、`BlockingTracker` 许可数、`retry_safety` 分组写入明细（`scheduler.rs:1007`）及 `service.rs:604-629` 停机 8 阶段逐段时序日志。

## 二、原矩阵待核清单（未实测项全部保持「待验」）

| 节点 | 并发 | 预期每轮批次 | 预期实发 | 预期映射 | 峰值上限 | 生产实测 |
|---|---:|---:|---:|---:|---:|---|
| 2 | 16 | 1 | 2 | 1 | <= 2 | 待验 |
| 17 | 16 | 2 | 17 | 2 | <= 16 | 待验 |
| 33 | 16 | 3 | 33 | 3 | <= 16 | 待验 |
| 17 | 3 | 6 | 17 | 6 | <= 3 | 待验 |
| 2 | 1 | 2 | 2 | 1* | <= 1 | 待验 |

*注：原模拟 `(2, 1)` 映射 1 源于 `host.rs:8833` 预探 `[ids[0]]` 命中 `confirmed_nodes`，冷启动首轮需核真实映射数。*

- **待核行为项（均「待验」）**：
  1. 逐批 `commit_batch` 前后新增映射与新增探测均为 `0`；并发 16 对 2/17/33 节点分别 1/2/3 批、实发 2/17/33 次；
  2. 自动与手动三轮赢家（首节点→最快→最快），插入手动/Direct 后自动截止不提前；
  3. 安全重试仅重发未确认组且零新增探测、零新增映射；
  4. 带核心 `RuntimeRestartCore` 停/启双操作归属与事件溢出（容量 2/5/6/1024）下的重同步、重放与撤权（含真实 IPC 断连/TTL 到期）；
  5. `service.rs:604-629` 真实停机排空先后顺序与各阶段实测耗时（取消后台→停传输→等工作退出→排空阻塞→停宿主→关 relay→停平台→核期限→释写锁，不沿用模拟 7.37–36.23 ms）；
  6. 更新重放（另批）。

## 三、缺件、隔离前提、独立验证身份与需所有者裁定范围

- **缺件**：
  1. Linux 带核心 `service.rs`/`recovery.rs` 装配及与 08 集成缺件；
  2. 离线本地回环 HTTP 204 靶点 + 2/17/33 可控本地上游节点桩与 `probe_url` 注入方式缺件；
  3. 批次/映射/许可/安全重试/停机 8 阶段观测手段缺件；
  4. 受核准真核 `PC07_XRAY_BIN` + `geoip.dat`/`geosite.dat`（及 Linux 真核路线资产）；
  5. 统一门禁工作树本地前端依赖 `node_modules/.bin/{pnpm,tsc,vite}`（沿用「工作树缺本地前端依赖，宿主工具缺失未核」）。
- **隔离前提**：`0700`/专属 ACL 隔离根；Windows `proxy_enabled: Some(false)` 且禁 `SystemProxy`（隔离 `cmdkey` 夹具凭据或隔离 Windows 账户）；全部探针与上游仅限 `127.0.0.1` 零外网；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`；全量运行统一走有界专属进程组（Linux `setsid` `-pgid` / Windows 进程树清理）并核跑前后 7 项 SHA-256 与零残留；严禁跨用 08、06 及旧平台权限。
- **独立验证身份**：实施汇总 `#pc09-ag-impl`（停写 `6faed6c`，不接管独立验证）；Windows 独立验证（独立 `#pc09-win-verify`，不跨用 06 `#pc14a-win-verify`）；Linux 独立验证（原 `#pc09-linux-verify` 或新独立会话，不跨用 08 `#pc08a-linux1-verify`）；独立复审 `#g-review`。
- **确需所有者裁定的 5 项运行范围**：
  1. **平台分期**：先仅在 Windows 核带核心联验，还是待 Linux 带核心装配与 08 集成后再双平台并行；
  2. **`probe_url` 与观测方案**：保持 `6faed6c` 冻结用「预写隔离 `state.pointer.json` + 外部本地 204/上游桩统计」先行覆盖外部可观测项，还是批复解冻最小增量（如测试配置 `probe_url` / 只读观测钩子 / 专用矩阵集成测试）；
  3. **Windows 真核与隔离账户**：是否授权独立 `#pc09-win-verify` 使用固定版 `PC07_XRAY_BIN` + Geo 资产在零外网回环运行（含隔离 Windows 账户凭据清理范围）；
  4. **统一门禁**：是否授权核查宿主工具链并在离线缓存齐备时于隔离工作树执行 `corepack pnpm install --frozen-lockfile --offline`；
  5. **更新重放时机与 `B2`/`H` 交还顺序**：当前 `H` 未交还、`B2` 仍草案、`06` 冻结。
