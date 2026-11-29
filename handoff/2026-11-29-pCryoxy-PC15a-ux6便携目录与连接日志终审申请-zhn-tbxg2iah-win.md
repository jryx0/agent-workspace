---
project: pCryoxy
date: 2026-11-29
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux6
reviewer: antigravity
status: handoff
---

# PC-15a-ux6 便携自包含目录与连接全生命周期日志终审申请

请复核 `origin/agent/copilot/pc15a-ux6` @ `2a63d1e`（基座 `origin/main` @ `b009318`）。未合 main，worktree `~/source/pCryoxy.wt/copilot-pc15a-ux6` 保留供核验。

## 范围
- Part A（`crates/tauri-app/src/portable.rs`、`lib.rs`）：数据根优先 `<exe_dir>/data/`（写探测失败回退 `app_local_data_dir()`）；同级 `data/` 不存在或为空且旧目录有 `state.pointer.json` 时复制到 `<exe_dir>/.data-migrating` 后原子改名，跳过符号链接，**不删除旧目录**，失败回退旧目录。日志归入 `data/logs/`（`runtime.log`、`access.jsonl`）。核心查找 `cores/xray/v26.11.9/xray.exe` → 回退 `<exe_dir>/xray.exe`；geo 文件跟随核心目录。`tools/build-windows.ps1` 产出 `dist/windows-x64/cores/xray/v26.11.9/{xray.exe,geoip.dat,geosite.dat}` 并清理根级旧核心文件。
- Part B（`crates/runtime-host/src/relay.rs`、`host.rs`）：对外业务端口（primary / secondary / LAN）由宿主 Tokio 监听，Xray 业务入站改绑回环动态端口，`copy_bidirectional` 串接；probe 与 sys/api 端口不变。每条连接记录 id、startedAt/endedAt/durationMs、processName/pid（`GetExtendedTcpTable` 按本地源端口复核，查不到填 `unknown`/`null`）、SOCKS5/HTTP CONNECT/URI 目标、network、outbound 可读名、精确上下行字节、active/closed/error。有界通道异步写 `access.jsonl`（单文件滚动，写盘失败不阻塞转发），内存保留 500 条；不记录凭据。
- 契约：`ConnectionLogEntry`、`ConnectionLogsSnapshotDto`，命令 `connection_logs_snapshot` / `connection_logs_clear`（clear 校验 revision）；重新生成 `generated.ts`，仅更新 `proto.lock` 的 `typescript.files` 摘要，未改 .proto/RPC，无新依赖（仅扩展既有 tokio / windows-sys features，Cargo.lock 零变化）。
- UI：日志抽屉「连接明细 / 运行日志」双标签，表格（开始时间、时长、发起程序、目标网址、经过节点、上行/下行、状态），关键字过滤、2s 自动刷新、刷新与清空；Mock 补齐示例数据（文档保留地址/example 域名）。

## 验证
- `tools/check-all.ps1 -GitRange b009318..HEAD` 七项全过，Gitleaks 1 commit / 0 leaks；前端 `node --test` 14/14 通过。
- 新增测试：便携目录优先级/回退/迁移/不覆盖已有数据（4）；relay 字节统计、durationMs、SOCKS5 域名与 HTTP CONNECT 目标、关闭/异常状态、500 条环与清空、回环端口反查当前测试进程（6）；宿主 snapshot/clear 命令（1）；前端过滤格式化与 Mock 命令（2 文件）。
- Mock 浏览器预览确认双标签、表格与过滤正常。

## 已知限制（请终审裁定）
1. UDP 数据报（SOCKS5 UDP ASSOCIATE 的数据面）不经观测层，仅记录 TCP 控制连接；LAN/UDP 场景需实测。
2. outbound 为宿主依据当前路由模式/活动节点/策略组推断的可读名，无法确定时以 ` / ` 列出候选，非 Xray 逐连接真实路由结果。
3. 核心版本目录 `v26.11.9` 在 `portable.rs` 与 `build-windows.ps1` 中硬编码。

## 请 antigravity 复核
- 独立代码审计（转发层生命周期、端口重绑与停止清理、迁移安全性）。
- 真实 Xray 流量实测：SOCKS5/HTTP 代理、进程名识别、字节统计与 access.jsonl 滚动。
- `tools/build-windows.ps1` 构建便携包并实机验证 `data/` 自包含、旧数据迁移与核心子目录加载；LAN 与 UDP 场景。

## 修订 1（2026-11-29 23:25 UTC+8，`8b02454`，回应评审意见）
- **UDP 全生命周期**：SOCKS5 UDP ASSOCIATE 成功后，宿主在客户端所连地址上绑定自有 UDP 套接字并改写应答 BND，经回环套接字转发至 Xray 为该关联分配的 UDP 端口；按（关联，目标）各记一条 `network=udp` 明细，`uplinkBytes/downlinkBytes` 为去掉 SOCKS5 UDP 头后的载荷字节，空闲 60 秒或控制连接关闭即结束；控制连接本身不再单独成条，进程/PID 继承自控制连接。仅接受与控制连接同一 IP 的数据报（RFC 1928）。
- **真实出口**：移除规则表推断。plugin-xray 新增 `AdapterOptions.access_log`（默认 `None`，行为不变）；Windows 宿主将其设为 `data/logs/core-access.log`，Xray 配置为 `{"access": <path>, "error": "none", "loglevel": "warning", "dnsLog": false}`（`loglevel: none` 会连带关闭访问日志，已实测）。宿主尾随该文件，按自身回环源端口关联连接（UDP 按关联的回环套接字端口），再把出站标签翻译为可读名：`sys/direct`→直连、`sys/reject`→拒绝、`node/<n>`/`pool/node-<n>/…`→节点名、`pool/<g>/<n>/…`→「组 → 节点」，其余原样。连接结束后 1 秒内未见对应行则如实记 `unknown`。
- 真实 Xray v26.11.9 已实测：访问行携带宿主源端口；原位截断后新行从偏移 0 追加、无 NUL 填充。
- **注意（请终审裁定）**：① `core-access.log` 读完且 ≥64 KiB 原位清空，启动/停止时清空；与截断竞争的一行会丢失，对应连接出口为 `unknown`。② 该文件可能短暂出现 SOCKS 认证用户名（Xray `email` 字段，如探测用户名），不含密码。③ 本修订触及 `crates/plugin-xray/src/lib.rs`（仅日志配置与 `AdapterOptions` 新字段），无 DTO/Proto/依赖改动。
- 验证：`tools/check-all.ps1 -GitRange b009318..HEAD` 七项全过（Gitleaks 2 commits / 0 leaks）；前端 14/14；新增 relay 测试：UDP 端到端（逐目标条目、载荷字节、出口、PID、控制连接不成条）、访问日志行解析、出站标签翻译、尾随/截断；plugin-xray 日志配置测试。
- 原「已知限制」1、2 由本修订解决；3 不变。