---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-11-30
status: changes-requested
---

# PC-18a 终审退回修补清单（`0c25a75`｜不合 main，状态保持 doing）

> 人类指定本审查会话代 `antigravity` 独立终审 `origin/agent/copilot/pc18a` @ `0c25a752ac39600e2ebf87575e11dac8dbebbcc8`（基座 `e76d3ff`）。主工作树 8 个他人未提交文件按 R5 全程零触碰。

## 一、已核验通过项（保持不变）

1. **边界、零新依赖与 Linux 无桌面纯净性**：23 个文件均在批准范围（UTF-8 无 BOM + LF）；`Cargo.lock` 仅增 `pcryoxy-daemon` 本地包 15 行（外部包/checksum 零变化）；`public_dto.rs`/`generated.ts`/`.proto`/`proto.lock` 零改动；独立实查 `cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu --locked --offline` 禁入桌面/C-TLS 包命中数为 **`0`**。
2. **`WriterGuard`、`ConnectionRelay::shutdown` 与真核兼容**：Windows 祖先 DACL + 无删除共享句柄守卫、Linux 非 root + `0700/0600` + `O_NOFOLLOW` + 单链接校验、禁止删 `.writer.lock` 均扎实；`ConnectionRelay::shutdown` 完整收束监听、活跃 TCP/UDP、尾随归因线程与唯一 `access.jsonl` 写盘线程（含 `flush + sync_all`）。
3. **独立实跑验证**：审查方复跑 `pcryoxy-daemon`（4 单测 + 2 生命周期测试）、`runtime-host` 98 单测 + 真实 `xray.exe v26.11.9` `windows_core` 集成测试（`1 passed`）、Win+Android 三目标 `-D warnings` 离线 Clippy 及 Gitleaks（`1 commit / 120.59 KB / 0 leaks`）全部通过。

## 二、必须修补的 3 项实质问题（修补后在 `agent/copilot/pc18a` 追加提交复审）

1. **[P0·本地 IPC 可用性/DoS 缺陷] 单次客户端连接瞬态中断即触发整个 `pcryoxy-daemon` 崩溃退出（`crates/daemon-server/src/ipc.rs:236-240`、`src/ipc/windows.rs:177`）**
   - **根因**：`ipc.rs::serve` 将 `listener.accept().await` 的任何 `Err(_)` 一刀切视作致命监听器故障（置 `failed = true; break;` 并通知 `service.rs:265` 以 `InternalError` 终止整个守护进程）。但在 Windows Named Pipe 中，只要任意本地客户端打开管道后在服务端 `ConnectNamedPipe` 完成前关闭句柄，`self.server.connect().await` 即返回 `ERROR_NO_DATA`（`os error 232` / `BrokenPipe`）；Linux `accept` 亦存在连接级瞬态中断（`ConnectionAborted`/`Interrupted` 等）。单个瞬态废连接即可秒杀常驻守护进程。
   - **修补**：① `ipc/windows.rs::Listener::accept` 循环处理客户端握手前断开（`connect().await` 报连接级错误如 `BrokenPipe` / `raw_os_error() == Some(232)` 时，用 `create_pipe(&self.address, &self.sid, false)?` 替换坏管道实例继续等待，仅在 `create_pipe` 失败时向上报错）；② `ipc/unix.rs`（或 `serve`）忽略连接级瞬态 `Interrupted`/`ConnectionAborted`/`ConnectionReset`/`WouldBlock`；③ 将 `tests/lifecycle.rs` 的端到端 `run_local` + IPC + 快照恢复 + 3 轮重绑集成测试扩展至 Windows 与 Linux 双平台执行，并注入客户端连入立即断开场景验证守护进程存活且后续正常请求成功。

2. **[P0·网关高危确认写命令幂等失效] 真实宿主推进 `config_revision` 后，同连接幂等重试恒报 `ConfirmationRequired`（`crates/daemon-server/src/gateway.rs:189-243`）**
   - **根因**：`Gateway::run` 在查询同会话幂等缓存 `state.cache`（第 227 行，键 `(context.id, id)`）**之前**，先在第 201–209 行校验 `grant.revision != revision` 与 `expected_revision != Some(&revision)`。真实 `RuntimeHost` 执行 `NodesRemove` 等写操作成功后 `config_revision` 已从 `"7"` 升至 `"8"`（或 60s `CONFIRM_TTL` 先于 600s `CACHE_TTL` 过期），同一认证连接 `context.id` 重试相同 `requestId` 时在第 203 行被提前拦截报 `ConfirmationRequired`，无法命中缓存。`src/tests.rs:40` 的 `TestHost::stamp` 硬编码固定 `"7"` 掩盖了此缺陷。
   - **修补**：完成 `authorize`、请求信封校验及 `ConfirmationOpen` / `guarded_action` 的 payload 规范化（确保 `hash` 一致）后，**先查当前 `context.id` 专属幂等缓存 `state.cache`**（异会话 `context.id` 不同不会命中）；缓存命中且 `cached.digest == hash` 时（`ConfirmationOpen` 仍核验 `grant` 未过期/未消费且 `grant.revision == revision`）直接返回缓存结果，未命中再校验并消费 `grant`。同步将 `TestHost` 改为写命令后递增 `config_revision`（`"7" -> "8"`），实测同连接重试仍返回原成功回执、异连接或新 `requestId` 被拒。

3. **[P1·无凭据备份恢复缺陷] `open_headless` 引用校验误拒合法的 `SecretRef::Missing` 节点（`crates/runtime-host/src/recovery.rs:56-61`）**
   - **根因**：`PC-14c` 无凭据备份还原（`backup.rs:198, 427`）合法将节点凭据置为 `SecretRef::Missing`（调度器自动隔离待补凭据节点），但 `recovery.rs:57-60` 未判断 `!reference.is_missing()` 即调 `vault.with_secret`，导致含无凭据备份节点的数据根在 `open_headless` 启动时恒报 `DiskMemoryDiverged`（`vault-reference`）。
   - **修补**：`recovery.rs` 节点引用检查对齐 `backup.rs:37` 改为 `if !reference.is_missing() { check(reference)?; }`（`probe_*` 与非空 `lan_*_ref` 仍强制必须存在于 vault），补单测验证含 `SecretRef::Missing` 节点的已提交快照可经 `open_headless` 正常恢复，而悬空非零 `SecretRef` 仍被 `DiskMemoryDiverged` 拒绝。
