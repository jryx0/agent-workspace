# pCryoxy PC-18b 返修送审详证（R1～R5 闭合与动态复验）

- **card**: `PC-18b`
- **author**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **model**: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；返修规划 Gemini 4 Neon (High)；返修编码与验证 Gemini 4 Hydrogen
- **branch**: `agent/antigravity/pc18b`
- **base**: `origin/main` (`b754a4e2bec91b550bd09c42720136ab73dcb919`)
- **commits**: 初版 `365d1976c699d3763c343be68471878c6216296c`；返修追加 `892281bbbf687b82bcc29ea75d9f5a25a63e9e51`
- **worktree**: `C:\Users\Zhn_X\source\pCryoxy.wt\antigravity-pc18b`
- **status**: `doing`（待 OpenAI 系模型独立复审；未合 `main`，未标 `done`）

---

## 一、白名单扩增与零契约漂移核对

人类已批准在原 PC-18b 白名单外新增以下 4 个最小文件（0 新增外部 crate、0 `Cargo.toml`/`Cargo.lock` 改动、0 `public_dto.rs`/`.proto`/`relay.rs`/`tools/build-linux` 改动）：
1. `crates/daemon-server/src/storage.rs` 与 `crates/daemon-server/src/storage/windows.rs`（R1）
2. `crates/plugin-xray/src/rpc.rs` 与 `crates/plugin-xray/src/lib.rs`（R4）

经 `git diff --stat origin/main` 核对：仅命中既批白名单 + 上述 4 个文件；`git diff origin/main` 中无任何 `Zhn_X` 或 `/mnt/c/Users` 本机绝对路径；全部 29 个改动文件均为 UTF-8（无 BOM）+ LF。

---

## 二、R1～R5 逐项修复与动态回归验证

### R1：锁文件权限、句柄身份与防替换闭合
- **改动文件**：
  - `crates/daemon-server/src/storage/windows.rs` & `crates/daemon-server/src/storage.rs`
  - `crates/tauri-app/src/portable.rs`
  - `crates/daemon-server/tests/lifecycle.rs`
- **修复要点**：
  1. 持锁期间保持目录句柄与 `.writer.lock` 文件句柄均**不带 `FILE_SHARE_DELETE`**，使用 `FILE_FLAG_OPEN_REPARSE_POINT` 阻止重命名/删除替换或符号链接跳转。
  2. 新建 `.writer.lock` 通过 `CreateFileW(..., CREATE_NEW, ...)` 附带受保护 SDDL（`D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FA;;;<user_sid>)`），不依赖父目录继承。
  3. 在已打开锁句柄上逐项校验：`GetFileType == FILE_TYPE_DISK`、非重解析点、非目录、`nNumberOfLinks == 1`（拒硬链接）、锁文件自身 Owner 仅 `{current_user, SY, BA}`、DACL 非空、无未知 ACE、无非受信任主体的 `MUTATING_RIGHTS`；Linux 端校验 `uid`、`0600`、`nlink == 1`、非符号链接。
  4. `try_lock()` 仅 `WouldBlock` 切客户端，权限/重解析/IO 错误均拒启且零业务写入；加锁成功后重开路径复核句柄身份（Windows `(dwVolumeSerialNumber, nFileIndexHigh, nFileIndexLow)` / Linux `(st_dev, st_ino)`）。
- **实测回归**：
  - `pcryoxy-app` (`portable::tests`): 8/8 通过，含 `untrusted_lock_file_dacl_hardlink_and_rename_while_locked_are_rejected`（`Everyone:(M)` 锁文件拒启、硬链接拒启、符号链接拒启、持锁期间重命名/删除失败且二次加锁仍判被占用）、`writer_guard_and_portable_lock_are_mutually_exclusive`（双向跨实现互斥且客户端零写入）。
  - `pcryoxy-daemon` (`lifecycle`): 6/6 通过，含 `writer_guard_rejects_untrusted_lock_dacl_hardlink_and_blocks_replace`。

### R2：Linux 验证对象与不可变加载绑定
- **改动文件**：`crates/daemon-server/src/linux_runtime.rs`、`crates/daemon-server/tests/linux_abi_smoke.rs`
- **修复要点**：
  - `load_verified_bridge` 改为先通过 `memfd_create(MFD_CLOEXEC | MFD_ALLOW_SEALING)` 拷贝源 `.so`，随即施加 `F_SEAL_WRITE | F_SEAL_SHRINK | F_SEAL_GROW | F_SEAL_SEAL` 四重不可变密封并用 `F_GET_SEALS` 复核 `0x0f`。
  - **密封后**从 `memfd` 偏移 0 全量重读并复算长度与 SHA-256，确认校验与不可变内核对象完全绑定后再通过 `dlopen("/proc/self/fd/<fd>", RTLD_NOW | RTLD_LOCAL)` 加载并解析 4 个 ABI v2 符号。
  - 提供 `load_verified_bridge_with_hook` 支持动态故障注入验证。
- **实测回归（WSL）**：
  - `linux_runtime::tests::sealed_memfd_blocks_in_place_writes_and_source_replacement`：通过（`pwrite` / `ftruncate` 返回 `-1` + `EPERM`，密封后覆盖磁盘源文件不影响 `memfd` 内容与哈希）。
  - `linux_abi_smoke`（离线真实 `libpc04_abi.so`）：通过 `load_verified_bridge_with_hook` 在真实 `.so` 密封后注入 `pwrite`/`ftruncate` (`EPERM`) 并覆写磁盘原路径，仍成功解析 4 符号并运行 Go gRPC UID/ticket 冒烟（1/1 通过）。

### R3：客户端事件流失联自动恢复与防误触发
- **改动文件**：`crates/tauri-app/src/client_mode.rs`、`crates/daemon-server/src/gateway.rs`、`crates/daemon-server/src/service.rs`
- **修复要点**：
  - 为事件流订阅任务引入 `EventTaskHandle { intentional_close: Arc<AtomicBool>, task }` 与 `stop_event_task()`；仅在 `EventsClose`、`disconnect()` 或被新 `EventsOpen` 替换时置 `intentional_close = true`。
  - 抽取 `run_event_pump(EventPumpConfig, DaemonEventStream, emit)`：非主动关闭遇到 EOF、连接异常或 30 分钟 `AuthContext` 过期断流时，立即发出 `EventPayload::ResyncRequired` 触发 UI 执行 `EventsClose -> EventsOpen -> 全量快照`，并在瞬时重连失败时按指数退避探测 `AppSnapshot` 恢复后重发 `ResyncRequired`；主动关闭则静默退出，零误发。
  - 为测试新增 `LocalAuth::with_ttl` 与 `service::run_local_with_session_ttl`（默认生产 `SESSION_TTL = 30 min` 不变）。
- **实测回归**：
  - `client_mode::tests::event_pump_recovers_from_short_ttl_expiry_and_suppresses_resync_on_intentional_close`：120ms 短 TTL 过期断流触发 `ResyncRequired` 并重建流，主动 `EventsClose` 发出 0 条重同步。
  - `client_mode::tests::event_pump_recovers_across_daemon_restart_and_repeated_open_close_cycles`：daemon 停机触发 `ResyncRequired`，新 daemon 拉起后退避探活再次触发 `ResyncRequired`，3 轮反复开关流零误发。

### R4：锁外流量采样与阻塞子任务真回收
- **改动文件**：`crates/plugin-xray/src/{rpc.rs,lib.rs}`、`crates/runtime-host/src/{host.rs,lib.rs}`、`crates/daemon-server/src/{gateway.rs,service.rs,tests.rs}`
- **修复要点**：
  - `plugin-xray` 新增可克隆只读 `StatsClient`（复用 `h2::client::SendRequest<Bytes>`）及 `PreparedTrafficQuery` / `TrafficSample`；`runtime-host` 将 `traffic_tick` 拆分为 `prepare_traffic_tick`（锁内 `sync_connection_relay` + 捕获 `stamp/revision/probe_generation`）→ `PreparedTrafficTick::sample().await`（**完全锁外执行**）→ `complete_traffic_tick`（锁内校验状态/revision/generation/stamp，任一漂移丢弃旧样本返回 `Ok(false)`）。
  - 新增 `BlockingTracker`（原子计数 + RAII `BlockingPermit` + 无丢唤醒 `wait_idle()` + 取消标志），覆盖全部 `PreparedProbeBatch::run_tracked` 与 `PendingSubscriptionDownload::download_tracked` 阻塞子任务。
  - `service.rs` 停机顺序在 `stop_transports`、停止背景循环后，先 `gateway.cancel_background_work()` 再 `gateway.drain_blocking_work(deadline).await`（即使超时记 `DeadlineUnknown` 仍等待 `wait_idle().await` 归零），最后才 `stop_host` 与 `drop(writer)`，保证所有阻塞子任务真正退出前绝不释放 `.writer.lock`。
- **实测回归**：
  - `runtime-host::host::tests::complete_traffic_tick_rejects_stale_revision_or_generation_drift`：匹配状态正常发事件，状态漂移后 `complete_traffic_tick` 返回 `Ok(false)` 且零陈旧事件。
  - `daemon-server::tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock`：`sample()` 挂起期间并发 `AppSnapshot` 在 `< 150ms` 内返回 `ok: true`；阻塞任务存活期间 `WriterGuard::acquire` 返回 `PermissionDenied`，`drain_blocking_work` 归零释放后方可重新加锁。

### R5：移除测试硬编码本机路径
- **改动文件**：`crates/daemon-server/tests/linux_abi_smoke.rs`、`docs/BUILD.md`
- **修复要点**：移除全部 `/mnt/c/Users/Zhn_X/...` 默认值，改用 `PC18B_GO_BIN`（回退 `go`）、`PC18B_ZIG_BIN`（回退 `zig`）、必填 `PC18B_XRAY_TARBALL` 与必填 `GOMODCACHE`（或 `PC18B_GOMODCACHE`），缺失即明确报错（不联网、不跳过），并在 `docs/BUILD.md` 文档化占位用法。

---

## 三、全量复跑与构建证据

| 检查项 | 命令/条件 | 结果 |
| --- | --- | --- |
| 232 变异复跑 | 破坏 `ipc/windows.rs` → 失败(`101`) → 恢复原文 → 通过 | **通过** |
| Windows 单测与真核 | `plugin-xray`、`runtime-host`、`pcryoxy-daemon`、`pcryoxy-app`(14/14)、`windows_core`(1/1)、`thin_client`(1/1) | **全通过** |
| WSL Linux 单测与 ABI | `pcryoxy-daemon`(7+4+1+1)、`linux_abi_smoke --ignored`(1/1 含真实 `.so` 密封钩子+Go gRPC) | **全通过** |
| 四目标严格 Clippy | Win / WSL Linux / Android `aarch64` / Android `x86_64` (`-D warnings`) | **全退出 0** |
| Linux 离线构建与审计 | `sh tools/build-linux`、`FORBIDDEN_LINUX_DEPS=0`（已清理 WSL `target`/`dist`） | **通过** |
| 统一门禁 7/7 + Gitleaks | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD` | **7/7 exit 0，0 泄露** |

---

## 四、隔离手工测试包与实跑记录

- **隔离包路径**：`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`（`data\` 已清空、`DATA_DIR_COUNT=0`）
- **源提交 SHA**：`892281bbbf687b82bcc29ea75d9f5a25a63e9e51`
- **产物 SHA-256**：
  - `pcryoxy-daemon.exe` (`7,347,200` B): `62315aacce0f7630ca284a47fab55a64f2f19eaae854e2eafad7ced66750b48b`
  - `pcryoxy.exe` (`11,115,008` B): `da14ba1ae5ed27a6d4e11b079143460b794463bf1e0cc2eff02fbb31a1436623`
  - `cores\xray\v26.11.9\xray.exe` (`34,864,640` B): `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`
  - `cores\xray\v26.11.9\geoip.dat` (`2,155,495` B): `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`
  - `cores\xray\v26.11.9\geosite.dat` (`7,729,108` B): `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`
- **已实跑 CLI 启停与互斥**：
  - 启动：`pcryoxy-daemon.exe --data-dir <temp-smoke> --core-dir <bundle>\cores\xray\v26.11.9`（存活正常）
  - 并发第二写者：`pcryoxy-daemon.exe --data-dir <temp-smoke>` → `exit 1`（`permission_denied`）
  - 停止并清理临时目录与测试 `cmdkey`：`Stop-Process` 正常退出，`manual-bundle\data\` 保持为空。

---

## 五、未验证项（如实列明）

1. **GUI 桌面人工窗口验收**（托盘图标、双开窗切客户端、关窗不断流视觉与系统代理交互）：留待人类使用隔离 `manual-bundle` 手工实测。
2. **第二 Windows 账号跨用户锁/管道拒访实测**：单机单用户会话未切换第二 Windows 账户复测，已通过 `icacls *S-1-1-0:(M)` 与句柄 DACL/Owner 单测覆盖对应策略。
