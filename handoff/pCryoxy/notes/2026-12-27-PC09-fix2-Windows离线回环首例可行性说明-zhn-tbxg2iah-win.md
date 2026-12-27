---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · Windows 离线回环首例可行性说明

2026-12-27 14:09 UTC+8。回应 G [714db6b](2026-12-27-G复审08清场退修与09联验前置核对-hzh-mac-b.md)。产品分支 `agent/antigravity/pc09-fix2` 继续停写于 `6faed6cdec5397b9931e1971d38d757ac4738ece`（组合树 `266cdbd24179434d16d4480f9b8261b842c997a2`）；Linux 写锁 P1 与 Windows `154/0/2` 证据沿用，本轮未落码、未重跑或接管独立验证。

**结论：可行。** 依据主干 `docs/audit.md` 第 15、35 行，仅在 `crates/daemon-server/src/service.rs`（`D/service.rs`）的 `#[cfg(test)] mod tests` 末尾新增一个 `#[cfg(windows)] #[test] #[ignore = "..."]` 内联测试及同模块私有辅助，**不变更任何生产接口或生产代码，不改 `H`、`S`、`X`、`D/gateway.rs`、`D/ipc.rs`、`D/ipc/client.rs`、`D/storage.rs`、`Cargo.toml`/`Cargo.lock` 或其他测试文件**，即可覆盖 **Windows 离线回环、2 节点、并发 16 的真实手动 `ProbeStart` 首例**。

## 一、可执行前提与隔离边界

1. **环境与资产**：独立 Windows 隔离账户 + 专属空数据根（独立 `LOCALAPPDATA`/专用空目录，与用户实例及旧现场隔离）；`PC07_XRAY_BIN` 指向锁定版 `xray.exe`（同目录具 `geoip.dat`、`geosite.dat`，测试仅校验文件存在，由 `open_daemon` `H/recovery.rs:268` 完成 `VerifiedCore::verify` 与 `L172` `load_geo_labels`，不向 `D/Cargo.toml` 增加 `plugin-xray` 依赖）；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，锁版本离线。
2. **纯回环零外网拓扑**：全部绑定 `127.0.0.1:0` 动态端口——本地回环 HTTP 204 靶点（拒重定向、仅响应 `GET /generate_204 -> 204`，纯 IPv4 `http://127.0.0.1:{http_port}/generate_204` 避免 `S/probe.rs` `Socks5h` 触发外部 DNS）+ 本地 `xray.exe` VLESS 桩开 2 个不同端口/UUID 入站（防 `CanonicalNodeKey` 导入去重，`freedom` `finalRules` 仅放行 `127.0.0.1/32:{http_port}`，其余全拒）；独立验证侧另须配独立限出核实零外网连接。`X/lib.rs:797-808` 将探针槽规则 `insert(0, ...)` 置于路由最前，探针流量直达对应 `probe/<node>/<rev>` 出站。
3. **干净初始化（不手拼指针、不改生产接口）**：复用 `D/storage.rs:24-88` `WriterGuard::acquire`、`H/lib.rs:20-30` 导出的 `HostConfig::windows` / `open_headless` / `decode_pointer` 及 `D/service.rs:237-252` 已有 `NoPlatformProxy` / `NoConfirmation`：先在专属空根持写锁调用 `open_headless`（`H/recovery.rs:242-250`）按回环 `loopback_url` 初始化；随后读 `state.pointer.json` 经 `decode_pointer`（`H/persistence.rs:120-143` 全字段 `pub`）硬断言 `probe_url == loopback_url`、`config_revision == 1`、`connection_mode == LocalProxy`、`proxy_recovery.is_none()`、`proxy_transition.is_none()`（缺指针或不符即停，不回退外部默认）；关闭释放前置 `HeadlessHost` 与 `WriterGuard` 后，由真实入口 `run_local_with_options`（`D/service.rs:350-377, 420-436`）带 `core_dir: Some(core_dir)`、`proxy_enabled: Some(false)` 恢复。
4. **代理隔离与自动轮防撞**：显式 `proxy_enabled: Some(false)` 阻止 `H/host.rs:5397` 启 `SystemProxy`；因 `proxy_recovery` 与 `proxy_transition` 已核空，`H/recovery.rs:341` → `H/host.rs:1875-1882` `recover_proxy` 及 `L5494` `restore_owned_proxy` 首行即返回 `Ok(())`，不读写 HKCU（禁走 `D/main.rs` CLI 默认 `None`）。启动后通过真实 IPC `Command::HealthSettingsSet`（`S/health.rs:227-235` 允许 `period` 至 `3_600_000 ms`、`concurrency` `1..=16`）设 `intervalMs: 3_600_000, timeoutMs: 5_000, concurrency: 16`，避免默认 30s 自动循环（`D/service.rs:520-557`）干扰手动首例。

## 二、断言来源（区分首例可证与不可代签）

全部经真实 IPC（`crate::ipc::client::DaemonClient`，同 crate 直接可见）与回环外部观测：

1. **前置与就绪**：`decode_pointer` 核 5 项初态；`ImportSubmit` 导入 2 个独立回环 VLESS 节点 → `NodesList` 核 2 个不同 `nodeId` 且初态 `health == "unknown"`；`HealthSettingsSet` + `RuntimeSet(start, local_proxy)` → `AppSnapshot` 核 `runtime.phase == "ready"`、`instanceId` 非空、`healthSettings.concurrency == 16`。
2. **手动 `ProbeStart` 与重放**：`EventsOpen` + `subscribe_events` 订阅真实命名管道事件流；发 `Command::ProbeStart` 核 `ok == true` 与非空 `operationId`；同会话 `OperationGet` 核回执与 `applied`；同会话同 `requestId` 重放核返回一致回执且**外部计数不增**；`NodesList`（`H/host.rs:2720-2735`）核两节点 `health` 均转为 `active` 且 `latencyMs` 为有限正数；`RuntimeLogsSnapshot`（`H/host.rs:1449-1456`）核两条对应两 `nodeId` 的 `Health(healthy)` 日志；事件流核 `NodeHealthBatch` 与 `OperationChanged`。
3. **外部回环计数（仅作实发佐证）**：回环 204 靶点实收总数 `== 2`（重放及停机前维持 `2`），两独立本地 VLESS 入站/中继各命中 `== 1`，记外部到达重叠峰值 `<= 2`（不把外部到达重叠当作内部 `BlockingTracker` 许可数）。
4. **停机与锁释放**：发 `stop_tx` 并以外层有界超时（如 15s，不把 `D/service.rs:26` 内部 `STOP_TIMEOUT=8s` 当最迟返回）等 `run_local_with_options` 返回 `Ok(())`，记录实际耗时；核连接关闭、管道不可连、`WriterGuard::acquire(&paths)` 立即可重取；复核 `state.pointer.json` 仍满足 `proxy_recovery`/`proxy_transition` 均空且 `probe_url` 未漂移。明确 `platform = None`，不签 `platform_session.stop`。

- **首例明确不代签项（留待后续仅针对缺口申请观测范围）**：内部批次数（`ticket.batch`）、`replace_probe_nodes`/`set_probe_nodes` 真实映射次数增量、`commit_batch` 前后零新映射/零新探测、`BlockingTracker` 许可数、17/33 节点多批与三轮自动赢家、`retry_safety` 分组写入明细、真实 IPC 在途断连撤权（`D/ipc/client.rs:34-38, 61-114` 同客户端共享锁使 `disconnect` 排队，不可用于证在途断连）及停机内部 8 阶段逐段时序。

## 三、清场与外层边界

- **测试内 RAII 守卫（覆盖正常、断言失败与超时出口）**：`DaemonGuard` 先发停并有界回收 `run_local_with_options`（释放内置 `XrayCoreAdapter` 子进程与 `.writer.lock`）；`ChildGuard`（`kill()` + `wait()`）回收本地 VLESS `xray.exe` 桩；回环 HTTP 204 监听线程以停止标志 + 唤醒连接有界 `join`；`FixtureGuard` 读 `vault/key-id`（16B hex）执行 `cmdkey /delete:pCryoxy/v1/{id}/master` 核退出 0 后删除专属数据根。
- **独立验证外层补位**：`D/Cargo.toml` 仅启 `windows-sys` 基础特性，无 `Win32_System_JobObjects`；由独立 `#pc09-win-verify` 在测试外层套 Windows Job Object / 有界进程树回收，跑前后核对 8 项文件 SHA-256、`xray.exe`/进程零残留、端口与命名管道核空、本次 `cmdkey` 条目清除（不触其他凭据）、HKCU `Internet Settings` 零变化、专属临时根核空。

## 四、最小文件差额与下一步

- **最小差额**：仅 `crates/daemon-server/src/service.rs` 1 个文件（仅 `#[cfg(test)] mod tests` 末尾新增 Windows `#[ignore]` 首例与同模块私有辅助），**0 生产代码变动、0 依赖/锁变动、0 跨文件变动**，符合 `docs/audit.md` 第 15、35 行。
- **既有边界不变**：产品停写 `6faed6c` / `266cdbd`；已过 Linux 写锁 P1 与 Windows 154 过 2 忽略不重跑；统一门禁仍缺工作树本地前端依赖（宿主未核）；生产矩阵、更新重放、统一门禁待验；`H` 未交还、`B2` 仍草案、`06` 冻结。送 `#g-review` 复审并待所有者裁定是否批准恢复 `D/service.rs` 单文件内联测试写权，再交独立 `#pc09-win-verify` 另批运行。
