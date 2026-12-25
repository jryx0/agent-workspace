---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
status: doing（Windows 原生 x64 离线独立验证完成：四条套件 153 过 / 0 败 / 2 忽略 / 1 过滤；含隔离账户偏差披露与 1 项未命中，待 #pc09-b8-03 汇总、#g-review 独立复审）
---

# 09 · PC-09-fix2 · 913810a Windows 原生离线独立验证详证

- **验证人/设备/会话/授权**：`workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify`；设备 `zhn-tbxg2iah-win`（Windows 11 企业版 LTSC 10.0.26100 / AMD64）；会话 `#pc09-win-verify`；授权为所有者下发的《09 · PC-09-fix2 Windows 原生独立验证》任务书本次新授权（不引用 06、08 历史授权）；登记依据 G `95e196b`（2026-12-23 G 复审 08 真核断管与 09 分平台取证）、汇总方 `6eb9949`、G `1ed8ccb`、实施方 `d9f6afe`。独立验证登记，未接管原实施认领 `#pc09-b8-03`，未改任务卡、产品代码、测试或忽略规则，未设置 `PC07_XRAY_BIN` 或 `WindowsRegistryProxy`。
- **身份与环境**：`whoami` = `zhn-tbxg2iah\zhn_x`，TokenUser `S-1-5-21-155457669-4072508151-1813346089-1000`，`IsAdmin=False`（仅拒绝 Administrators、`Mandatory Label\Medium Mandatory Level`、用户组 Users）；本机历史隔离验证账户 `pcx-t2`（SID …-1003）存在且已启用，但当前非提权会话无法以其启动进程（`schtasks` 在本机安全中心黑名单，口令不落盘），见偏差披露。
- **工具链（离线，无联网安装）**：`rustc 1.100.0 (0ef1bc386 2026-11-09)`，LLVM 23.1.5，host `x86_64-pc-windows-msvc`；`cargo 1.100.0 (3acc79c0c 2026-11-05)`；`git version 2.55.0.windows.3`；MSVC 工具链 Visual Studio 18 Community（`MSVC 14.44.35207 / 14.51.36231`，`cl.exe`、`link.exe` 可用），Windows SDK `10.0.26100.0`；`C:\tmp` 上 MSVC 链探针 `hello.exe` 输出 `msvc-ok`。工具区 `~/.agent-tools/runtimes/rust`（`rustup/toolchains/1.100.0-x86_64-pc-windows-msvc`，`cargo/registry` 497 crates 覆盖 `Cargo.lock` 481 包；默认 `~/.cargo` 仅 115 crates 离线不足）。
- **测试进程隔离环境**：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设；`CARGO_HOME=C:\Users\Zhn_X\.agent-tools\runtimes\rust\cargo`；`PATH` 前置该工具链 `bin`；`RUSTC_WRAPPER=`（本进程置空，禁用工具区 `config.toml` 注入了的 `sccache.exe`，未改共享配置；链接器沿用 `rust-lld`）；`CARGO_TARGET_DIR=C:\tmp\pC09-win-verify\target`；`LOCALAPPDATA=C:\Users\Zhn_X\AppData\Local\pc09-win-verify\la`；`TEMP=TMP=C:\Users\Zhn_X\AppData\Local\pc09-win-verify\tmp`。

## 一、冻结基准核验（独立临时区复原，未改任何现有工作树）

- 本地产品仓 `~/source/pCryoxy`（`agent/antigravity/pc18b-fix1` @ `2efc399`）及既有 worktree 未动；临时裸仓 `C:\tmp\pC09-win-verify\gitobj`（`objects/info/alternates` 只读指向产品仓 `.git/objects`）`git fetch --no-tags https://gitee.com/ParvaUltra/pCryoxy.git refs/heads/agent/codex/pc09-fix2` 得 `FETCH_HEAD`，并以 `git ls-remote` 复核远端：
  - 分支 `agent/codex/pc09-fix2`，候选 `250deecfadb2354e54d512e56c542f1e030e65ad`（Gitee 远端一致；GitHub 无该分支）；
  - 唯一父 `dd024e900dea8917831ae95d1b3c05e83b1b7ca4`；候选树 `55a149c91484453a2364a826cbe865c3e6a43d2e`；提交时间 2026-12-20 03:47:58 +0100；
  - 主干 `d352ca21415422e0b6be6e140b9e6acd028a4e4c`；
  - `git merge-tree --write-tree 250deec d352ca2` 退出 0 → 组合树 `913810acdd328babb22c41e23ea30815c41634cc`（与指定一致）；`git rev-list --merges 913810a -1` 0 条（未作合并提交）；`git diff --check d352ca2 913810a` 退出 0；`git diff --numstat 250deec 913810a` 8 文件 `+482/-86`，`crates` 下仅 `secure-store/src/lib.rs`（+27/-8）；
  - `git merge-tree` 后 `git archive 913810a | tar -x` 解至 `C:\tmp\pC09-win-verify\src`（338 文件），与 `git cat-file blob` 逐字节一致。无远端更新或摘要差额。
- 五摘要（实测 SHA-256 与 `6eb9949` 表逐项一致）：

| 文件 | SHA-256 |
|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` |
| `crates/runtime-host/src/host.rs` | `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7` |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` |
| `crates/daemon-server/src/service.rs` | `72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c` |

## 二、实际命令、逐条退出码与分组计数

四条正式命令均经 `cargo test --locked --offline`（`RUSTUP_AUTO_INSTALL=0`，`CARGO_NET_OFFLINE=true`，`RUSTC_WRAPPER=`，隔离环境同上），逐条立即记录 `$LASTEXITCODE` 并保存完整脱敏输出至 `C:\tmp\pC09-win-verify\c{1..4}-*.log`：

| # | 命令 | 退出码 | 通过 | 失败 | 忽略 | 过滤 | 用时 |
|---|---|---|---|---|---|---|---|
| 1 | `cargo test --locked --offline -p runtime-host --lib -- --skip recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references --test-threads=4` | 0 | 131 | 0 | 1 | 1 | 15.41s |
| 2 | `cargo test --locked --offline -p pcryoxy-daemon --lib -- --test-threads=4` | 0 | 15 | 0 | 0 | 0 | 0.75s |
| 3 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- --test-threads=1` | 0 | 6 | 0 | 0 | 0 | 1.63s |
| 4 | `cargo test --locked --offline -p pcryoxy-daemon --test thin_client -- --test-threads=1` | 0 | 1 | 0 | 1 | 0 | 0.32s |

合计：153 passed / 0 failed / 2 ignored / 1 filtered。未用 `--ignored`/`--include-ignored`；未执行 Linux 专属目标；未安装依赖。

- 过滤项（1）：`recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references`（`crates/runtime-host/src/recovery.rs` 内联测试，经 `open_daemon` 无 pointer 分支创建真实凭据 `pCryoxy/v1/<hex>/master` 并以 `cmdkey /delete` 清理；因当前会话非隔离验证账户，按授权“无法满足时，仅跳过受影响项目”跳过，未改测试或忽略属性）。
- 保留忽略项（2）：`log_store::tests::windows_reparse_points_are_never_followed_or_replaced`（`requires permission to create Windows file symlinks`，非提权会话不具备）；`thin_client_survives_ipc_disconnect_with_real_xray_and_geo`（`requires PC07_XRAY_BIN pointing to pinned xray.exe with geoip/geosite`，本轮未批真核、未设变量）。
- 另记录（非正式）：预检试跑 `r1` 18.11s `131/0/1/1`、`r2b` 0.96s `15/0/0/0`、`r3` 1.84s `6/0/0/0`、`r4` 0.33s `1/0/1/0`（`r2-daemon-lib.log` 误配见第四节），正式以 `c1–c4` 为准。

## 三、重点验收逐项映射（实际命中测试名、断言、覆盖层次）

覆盖层次定义：**A** 原生运行的进程内模拟后端（`TestHost`/`OpHost`/`DelayedTrafficHost`/`FakeCore`/`MemoryStore`/`MockSystemProxy`/`MultiPeerAuth` 等，无真实管道/无真核）；**B** Windows 真实无核心 IPC/服务路径（真实命名管道、真实 `pcryoxy-daemon` 子进程、真实 `WriterGuard` 锁与 DACL/硬链接、`DaemonNoCore`/`NoPlatformProxy`）；**C** 带核心生产路径（本轮 0 执行，见第五节）。

### 3.1 Windows 原生服务与 IPC 九项

1. **命名管道身份与访问隔离**
   - B `ipc::tests::native_ipc_denies_unverified_peer_before_dispatch_and_rebinds`（c2）：真实 `LocalIpc::new(&writer, …).start()` 建立命名管道 `\\.\pipe\pcryoxy-daemon-<sha256(lowercase root)>`；`SECURITY_IDENTIFICATION` 客户端写入完整帧 → 放行 `reply["value"]==1`；`SECURITY_ANONYMOUS` 客户端仅写长度帧、不发正文 → 仍收到 `reply["error"]["code"]=="permission_denied"`（证明在 dispatch 前拒绝）。
   - A `tests::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership`（c2）：`Peer::Windows { sid: S-1-5-21-0-0-0-1001, session: 99 }` 对其他会话 `OperationGet`/`OperationCancel` 均 `permission_denied`。
   - 静态核对：`ipc/windows.rs` 通过 `GetNamedPipeClientSessionId`+`ImpersonateNamedPipeClient`+`OpenThreadToken`+`TokenSessionId` 绑定本机同会话；SDDL `D:P(A;;GA;;;<sid>)`、`first_pipe_instance`、`reject_remote_clients(true)`；本次运行管道残留 0。
2. **错误 232 与断线重建**
   - B `rapid_win32_connect_disconnect_stress_recovers_endpoint`（c3）：`CreateFileW` 直连管道快速连接/断开压力后端点仍可服务新连接。
   - B `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`（c3）：3 轮 `run_local` 真实命名管道，空连接/重绑定后读回已提交快照。
   - B `thin_client_forwards_commands_confirmations_and_events`（c4）：客户端断开重连后读回 `configRevision=="1"`，事件订阅 `EventsOpen`/`EventsClose` 与 `ImportSubmit` → `unsupported_capability`（`DaemonNoCore` 拒绝变更）。
   - A `tests::should_rebuild_on_accept_error_handles_232_and_rejects_unrelated_errors`（c2）：`from_raw_os_error(232)` 与 `BrokenPipe` → `true`；`ConnectionReset`、`from_raw_os_error(5)`、`PermissionDenied`、`NotFound` → `false`。
3. **快速/空连接与重绑定**
   - B 同 2：`rapid_win32_connect_disconnect_stress_recovers_endpoint`、`recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`、`thin_client_forwards_commands_confirmations_and_events`；另 `ipc::tests::native_ipc_denies_unverified_peer_before_dispatch_and_rebinds` 两轮 `start/quiesce/stop` 后重绑成功。
4. **写锁互斥 / 锁文件权限 / 硬链接保护**
   - B `another_process_cannot_take_or_remove_the_writer_lock`（c3）：持锁期间 `pcryoxy-daemon` 子进程退出码非 0 且 stderr 含 `permission_denied`，`.writer.lock` 仍在；释放后可再取。
   - B `writer_guard_and_std_try_lock_are_mutually_exclusive`（c3）：`std::fs::try_lock` 双向 `WouldBlock`。
   - B `writer_guard_rejects_untrusted_lock_dacl_hardlink_and_blocks_replace`（c3）：持锁时 rename 锁文件被拒（`icacls` 输出显示处理 `.writer.lock` 成功）；`icacls /grant *S-1-1-0:(M)` 改 DACL 后 `WriterGuard::acquire` 拒绝；`hard_link` 后（`nNumberOfLinks>1`）拒绝。
   - A/B `tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock`（c2）：真实 `WriterGuard::acquire` 后阻塞闭包存活期内再次 `WriterGuard::acquire` → `PermissionDenied`。
5. **损坏指针与孤立保险库拒绝恢复**
   - B `damaged_pointer_and_orphaned_vault_are_never_reinitialized`（c3）：损坏 pointer → daemon 子进程报 `disk_memory_diverged` 且 pointer 字节不变；孤立 vault → 报 `repair_required` 且不创建 pointer。
6. **连接幂等 / 滞后重同步 / 到期断开**
   - A `tests::idempotence_and_single_use_confirmation_are_scoped_to_the_authenticated_connection`（c2）：同连接同 `requestId` 重放返回同一响应（`first==first`）；不同连接同号不共享（`value==2`）；同号异命令 → `request_id_conflict`；单次确认仅对签发连接、原 revision、同一目标集合有效，其余 `confirmation_required`；重放已成功请求返回原响应，同号异目标 `request_id_conflict`；用毕后重放 `confirmation_required`。
   - A `tests::lagging_subscriber_resyncs_and_idle_expired_session_is_disconnected`（c2）：140 条事件超出容量后慢订阅者收到 `ResyncRequired` 后流结束（`next()==None`）；到期会话订阅 `Err(PermissionDenied)`。
7. **服务退出与后台排空及写锁释放顺序**
   - A/B `tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock`（c2）：`traffic_tick` 挂起于采样时 `AppSnapshot` 在 150ms 内返回且不阻塞网关锁（`started.elapsed()<150ms`，`completed_count==1`）；阻塞闭包存活期间 `WriterGuard::acquire` 被拒；`drain_blocking_work` 返回后闭包已退出（`alive==false`），drop writer 后重新 `WriterGuard::acquire` 成功。
   - B `service::tests::startup_failure_quiesces_and_joins_only_started_modules_in_reverse_order`（c2）：真实 `WriterGuard` + 装配失败（`InternalError`）时跟踪序列严格为 `start first/second/fails` → `quiesce second/first` → `stop second/first`（仅已启动模块、逆序），失败后释放 `WriterGuard` 可重新取得。
8. **C18.2 / B1 权限与敏感回执隔离**
   - A `tests::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership`（c2）：`NodeCredentialsReveal`、`NodeCredentialsReplace`、`ImportSubmit(node_credentials)`、`NodeUpdate(credentials)`、`ImportFromFile`、`ConfigExportBackup`、`ConfigImportBackup` 共 7 个命令在无核心/受禁能力下返回 `unsupported_capability`；`NodeDetailGet` 敏感回复不入缓存（两次调用 `value` 不同）；A 会话创建 `op-owned-by-a`，B 会话 `OperationGet`/`OperationCancel` 均为 `permission_denied`，A 自己 `OperationGet` 成功。
   - 静态核对（未执行）：`crates/secure-store/src/redact.rs` 与 `plugin-sdk/src/public_dto.rs` 将 `ErrorCode::CannotCancel` 映射为 `cannot_cancel` 并对敏感错误族做脱敏。

### 3.2 重启与操作归属九项

1. **同会话同号重放**
   - A `gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation`（c2）：大写化 `requestId` 视为同号，在途 `duplicate.await==reply`；完成后第三次重放 `dispatch(10).await==reply`；`reply["value"]["operationId"]=="start/1"`。
   - A `gateway::probe_tests::p1_policy_replay_under_byte_time_and_slot_pressure`（c2）：缓存字节压力与 TTL 过期 prune（`cache.len()==2`）后重放仍 `==first`，`n.generation` 保持 2（重放不产生新代）。
   - A `gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership`（c2）：缓存压力+513 条其他会话记录+过期 prune 后重放 `==first`，手动探测重放 `==manual`。
   - A `host::tests::repair_direct_drop_replay_and_write_after_drain`（c1）：重启工作 drop 后小写化同号重放返回原 `cancelled` 回执及同一 `operationId`；排空后再重放仍 `==cancelled`；`operation_counter==2`、`probe_generation` 不变、`m.sent==3`。
   - A `host::tests::idempotency_and_request_conflicts_are_bounded`（c1）：同请求重放 `first==second`。
2. **同号异内容拒绝**
   - A `gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation`：同号异命令 `ProbeStart` → `request_id_conflict`。
   - A `gateway::probe_tests::p1_policy_replay_under_byte_time_and_slot_pressure`：同号异 payload（并发 1→2）→ `request_id_conflict`。
   - A `gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership`：同号异 `expectedRevision` → `request_id_conflict`；另一会话同号 `r` 独立成操作 `start/2`（不冲突）。
   - A `host::tests::repair_direct_drop_replay_and_write_after_drain`：`expectedRevision`、`apiVersion`、`payload` 任一变化或异命令均 `request_id_conflict`。
   - A `tests::idempotence_and_single_use_confirmation_are_scoped_to_the_authenticated_connection`：同号异命令 `request_id_conflict`。
3. **停机与启动两条实际归属**
   - A `gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation`：操作表归属 `owners == [("before/1", c.id), ("start/1", c.id)]`，`n.starts==1`。
   - A `gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership`：513 次其他会话写入后 `before/1`、`start/1` 仍 `session==c.id`；B `OperationGet` 得 `permission_denied`。
   - A `gateway::probe_tests::p1_policy_replay_under_byte_time_and_slot_pressure`：缓存满 `CACHE_LIMIT` 后第 128 次启动被拒 `core_unavailable` 且重放同号仍 `==first`、`generation==CACHE_LIMIT-1`（未产生未归属效果）。
4. **终态取消 `cannot_cancel`** — **本轮未命中直接断言（覆盖差额）**：实现位于 `runtime-host/src/host.rs:2862-2899`（`Applied | Failed | Cancelled` 及非 `Queued/Running` 状态返回 `ErrorCode::CannotCancel`），冻结树四条套件内无以 `Command::OperationCancel` 对终态操作断言 `cannot_cancel` 的用例（c1–c4 全量用例名与源码检索确认：仅 `tests::c18_2…` 以跨会话取消得 `permission_denied`；`gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation` 覆盖排队中取消/满队列 `core_unavailable`/自动探测保留）。如实列为待 G 裁定是否另批补验，不自行增改测试。
5. **其他会话及撤权后 `permission_denied`**
   - A `gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation`：在途重启 `c.revoke()` 后返回 `permission_denied`，撤权后重放 `dispatch(10)` 亦 `permission_denied`，`n.starts==1`（撤权后无新效果）。
   - A `gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership`：其他会话 `OperationGet` → `permission_denied`；`c.revoke()` 后 `RuntimeRestartCore` → `permission_denied`，而其他会话重放同号返回其独立结果 `==independent`（`starts=2`、`commands=1`、`permits=0`）。
   - A `tests::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership`：跨会话 `OperationGet/OperationCancel` 均 `permission_denied`。
6. **队列溢出重同步不影响归属**
   - A `gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership`：2 条满响应缓存+513 条其他会话记录后 prune 保留 2（`retained=2`），归属与撤权结论不变。
   - A `gateway::probe_tests::retry_gateway_limit_before_effect_and_stop_reserve`：`CACHE_LIMIT-1` 次启动后缓存满，第 `CACHE_LIMIT` 次启动 `core_unavailable`；停止操作不受缓存额度限制（`RuntimeSet stop` `ok==true` 且重放一致）；旧号重放返回 `start/1`；`cache.len()==CACHE_LIMIT`。
   - A `host::tests::event_backlog_overflow_requests_resync`（c1）：容量 2 溢出后仅保留 1 条 `ResyncRequired`。
   - A `tests::lagging_subscriber_resyncs_and_idle_expired_session_is_disconnected`（c2）：队列溢出重同步后不泄露旧归属。
   - A `host::tests::p1_scheduled_download_lifetime_and_user_capacity`（c1）：1024 次取消容量边界，重启请求同号重放 `operation_counter` 不增。
7. **启动失败保留已完成停机记录**
   - A `host::tests::repair_unknown_start_does_not_repeat_stop`（c1）：启动挂起中 drop 工作后重放 → `deadline_unknown`；`operation_counter==1`、`probe_generation==1`、`m.sent==0`（已完成停机记录保留，启动失败后未重复发送停止）。
   - A `gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown`（c2）：重启前代次变更 → `revision_conflict` 且 `starts==0`；模拟失败 → `DeadlineUnknown` 且 `aborted==1`；随后一次探测 `ok`。
   - A `host::tests::wired_partial_missing_stale_panic_and_timeout`（c1）：部分缺失/陈旧/panic/超时路径覆盖。
8. **阻塞工作 / 取消 / 停机排空**
   - A/B `tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock`（c2）：见 3.1-7。
   - A `gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown`：`cancel_background_work()` 后在途等待探测以 `Cancelled` 结束；`drain_blocking_work(now+1s)` 成功；排空后再发起探测仍 `Cancelled`；`blocking.active_count()==0`。
   - A `gateway::probe_tests::repair_busy_write_preserves_validated_grant`：忙碌写（`CoreUnavailable`）保留未消费确认授权（`consumed_by.is_none()`）且不写缓存。
   - A `host::tests::wired_direct_drop_blocks_restart_until_drain`（c1）：直接探测 drop 后重启 `CoreUnavailable` 且代次不变；排空后重启 ok 并恢复探测计数。
   - A `gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation`（c2）：排满 `PROBE_PENDING` 后新请求 `core_unavailable`；取消旧定时探测后新探测可入队；手动探测 `ok==true`、自动探测不越界（`starts==0`、`automatic==1`）。
   - A `host::tests::repair_busy_write_subscription_staging_rollback_and_retry`、`wired_dropped_runner_keeps_both_permits`、`wired_real_batches_votes_and_manual_deadline`、`wired_safety_retry_only_unconfirmed_group`（c1）全部通过。

## 四、失败记录（正式四条 0 失败；预检环境误配 2 项非产品失败）

- 正式 `c1–c4`：`0 failed`，无原始断言失败、无最小产品复现、无产品影响范围。
- 预检 `r2-daemon-lib.log`（2026-12-25 09:19，隔离根误选 `C:\tmp\pC09-win-verify\la`）：`3 failed / 12 passed`，原始断言 `pcryoxy-daemon: errors.permission_denied` → `panicked at crates\daemon-server\src\tests.rs:14:9: unexpected daemon error`，失败项 `ipc::tests::native_ipc_denies_unverified_peer_before_dispatch_and_rebinds`、`service::tests::startup_failure_quiesces_and_joins_only_started_modules_in_reverse_order`、`tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock`。根因：`C:\tmp` 继承 `NT AUTHORITY\Authenticated Users:(I)(M)`，`WriterGuard::acquire` 经 `storage::windows::verify_handle_security` 按设计拒绝非受信主体可变写 ACE；改隔离根至用户 profile `C:\Users\Zhn_X\AppData\Local\pc09-win-verify\{la,tmp}`（`icacls` 仅 SYSTEM/Administrators/Zhn_X `(F)`）后重跑全部通过。属隔离选点错误，非产品缺陷。
- 预检构建：工具区 `cargo/config.toml` 注入 `rustc-wrapper = sccache.exe` 导致首编译 `sccache.exe rustc … (exit code: 5)`；本进程 `RUSTC_WRAPPER=` 置空后编译成功（未改共享配置、未联网）。首轮 `cargo test --no-run -p … --lib --lib` 命令行重复 `--lib` 报错亦为命令语法，拆分为两次 `--no-run` 后成功。

## 五、三类覆盖差额（A / B / C）

- **A 原生运行的进程内模拟后端**：`runtime-host --lib` 除 `recovery` 凭据项与忽略项外 131 项；`daemon-server --lib` 中 `tests::*` 5 项与 `gateway::probe_tests::*` 8 项。全部通过。覆盖重启/归属/撤权/溢出重同步/确认单次使用/排空等控制面语义；但宿主后端为 `TestHost`/`FakeCore`/`MemoryStore`/`MockSystemProxy`，不触真实核心、真实注册表代理、真实密钥库解密链。
- **B Windows 真实无核心 IPC / 服务**：`lifecycle` 6 项、`thin_client` 1 项（1 忽略）、`daemon-server --lib` 的 `ipc::tests::*` 与 `service::tests::*`（真实 `WriterGuard`、真实命名管道、`pcryoxy-daemon` 子进程、`run_local` 无核心 `DaemonNoCore` + `NoPlatformProxy`）。全部通过；覆盖命名管道身份与访问隔离、232/断线重建、快速/空连接重绑定、写锁互斥/DACL/硬链接、损坏 pointer 与孤立 vault 拒绝、损坏恢复失败路径、写锁释放顺序。未覆盖真实核心启动后的 IPC 流量。
- **C 带核心生产路径**：**本轮 0 执行**（未批准真核、未启用 `WindowsRegistryProxy`、未设 `PC07_XRAY_BIN`）。明确待验：`resolve_core_path` Windows 核心路径与 `core_dir` 拒绝规则、`WindowsRegistryProxy` 真实系统代理快照/切换/回滚、真实核心进程启动/停止/崩溃恢复与 `recovery::open_daemon` 已存在 pointer 的真核恢复分支、薄客户端 `thin_client_survives_ipc_disconnect_with_real_xray_and_geo`、C18.2/B1 在带核心时的真实命令放行与敏感回执链、安装包/服务注册与生产 ACL。
- **未执行 / 平台不适用**：Linux 专属测试（`tests/linux_abi_smoke.rs` 等）未执行且平台不适用；`log_store::tests::windows_reparse_points_are_never_followed_or_replaced` 需符号链接权限（非提权会话不适用，保留忽略）；`recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references` 因隔离账户条件无法满足按授权过滤（未执行，非平台不适用）；`thin_client_survives_ipc_disconnect_with_real_xray_and_geo` 需 `PC07_XRAY_BIN` 未执行（属 C 待验）。
- **未覆盖项（另列）**：五.2-4 终态取消 `cannot_cancel` 无执行断言（见 3.2-4）。

## 六、测试前后残留核对与偏差披露

- **偏差 1（隔离验证账户）**：授权要求涉及凭据库的测试在已有隔离验证账户执行；本机 `pcx-t2` 存在且已启用，但当前 `Zhn_X` 会话非提权，无法以其他本地账户启动进程（无可用提权/计划任务路径，`schtasks` 被本机安全中心拦截，未落盘或记录任何口令）。按授权“无法满足时，仅跳过受影响项目”，已跳过 `recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references`（1 filtered）。但 `lifecycle` 的 `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`、`rapid_win32_connect_disconnect_stress_recovers_endpoint` 与 `thin_client` 的 `thin_client_forwards_commands_confirmations_and_events` 在 `run_local → open_daemon → Windows::initialize` 时会在 `Zhn_X` 用户凭据库临时创建 `pCryoxy/v1/<32hex>/master`（`CRED_TYPE_GENERIC`、`CRED_PERSIST_LOCAL_MACHINE`），并由夹具 `Drop` 以 `cmdkey /delete:pCryoxy/v1/{key-id hex}/master` 定向删除且断言成功（`fixture credential cleanup failed` 未触发，测试均通过）。该 3 例实际执行账户为 `Zhn_X` 而非隔离验证账户，属须如实披露的执行偏差，请 G 裁定是否接受或另批隔离账户补验。
- **凭据残留核对**：
  - 测试窗口（2026-12-25 09:15–10:00，覆盖 c2 09:22、c3 09:23、c4 09:30）内 `%LOCALAPPDATA%\Microsoft\Credentials` 与 `%APPDATA%\Microsoft\Credentials` 两目录**无任何文件新增或修改**（`between_0915_and_1000=0`、`roaming=0`）；当日唯一被改写凭据文件时间 09:07:12（早于首次测试执行 09:19，非本轮夹具）。
  - `cmdkey /list` 收尾复核存在 **78 条**既有 `LegacyGeneric:target=pCryoxy/v1/<32hex>/master` 目标（`distinct_ids=78`，无其他 `pCryoxy` 目标）。**自纠**：会话前段曾记录“前后计数均为 0”，经复核系早期筛选/编码口径错误，特此更正；该 78 条非本轮夹具产生（凭据文件无测试窗口写入，且夹具 Drop 断言通过），按授权“不得操作既有凭据”，**未清理、未触碰**，提请 G 知悉并另定归属。
- **进程/管道/目录残留核对（正式四条结束后）**：`\\.\pipe\*` 匹配 `pcryoxy` 0 条；`pcryoxy-daemon` 进程 0 个；`cargo/rustc/rustdoc` 进程 0 个；隔离 `LOCALAPPDATA` 观测根 `.pcryoxy*/.pc18*` 0 个；隔离 `la` 目录 0 条；隔离 `tmp` 目录含 74 个 `pc14a-host-<pid>-*` 测试临时目录（位于本次隔离根内，随隔离根定向清理）；用户真实 `%LOCALAPPDATA%` 下 `.pcryoxy*/.pc18*` 夹具目录 0 个；用户真实 `%TEMP%` 下匹配目录 2 个（`pcryoxy-drive-stage` 2026-12-21、`pcryoxy-relay-shutdown-13600-…` 2026-12-16，均为既有、非本轮产生，未动）；既有 `AppData\Local\{com.pcryoxy.app, com.pcryoxy.app.bak-20261207, pCryoxy-tests, pcryoxy-xacct}` 存在但与本次无关，未动。
- **清理范围**：仅定向删除本次创建并专用的 `C:\tmp\pC09-win-verify`（临时裸仓、归档源树、`target`、探针、日志）与 `C:\Users\Zhn_X\AppData\Local\pc09-win-verify`（隔离 `la`/`tmp`）——于回执双推核验后执行；不触碰产品仓、既有凭据、其他会话资源与上述既有目录。

## 七、结论与状态

- 四条正式套件在冻结组合树 `913810a` 的 Windows 原生 x64 离线下：`153 passed / 0 failed / 2 ignored / 1 filtered`（`$LASTEXITCODE` 均 0），冻结基准与五摘要无差额；未执行任何真核/带核心生产路径。
- 通过项（已覆盖并实测通过）：五.1 第 1、2、3、4、5、6、7、8 项；五.2 第 1、2、3、5、6、7、8 项。
- 未命中/差额：五.2 第 4 项（终态取消 `cannot_cancel`）无执行断言；3 例凭据夹具在非隔离账户执行（披露）；78 条既有 `pCryoxy/v1/*` 凭据目标未清；C 层带核心生产路径全部待验（未批真核）。
- 状态：09 保持 **doing**，H 未交还，06 继续冻结；未合入、未结卡、未部署、未推产品、未代推产品、未自行释放文件占用。交 Mac Codex `#pc09-b8-03` 汇总，`#g-review` 独立复审。
