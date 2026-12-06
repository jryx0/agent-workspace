# pCryoxy PC-18b 返修送审交接

- **card**: `PC-18b`
- **author**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **model**: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；返修规划 Gemini 4 Neon (High)；返修编码与验证 Gemini 4 Hydrogen
- **branch**: `agent/antigravity/pc18b`（已推送，追加提交 `892281bbbf687b82bcc29ea75d9f5a25a63e9e51`，基座 `origin/main` `b754a4e`）
- **status**: `doing`（未合并 `main`，未标 `done`，待 OpenAI 系模型独立复审）
- **详证**: `handoff/notes/2026-12-07-pCryoxy-PC18b返修复审详证-zhn-tbxg2iah-win.md`

## 1. R1～R5 返修闭合摘要

1. **R1（锁权限/身份/防替换）**：已获批扩增 `storage.rs` / `storage/windows.rs`，与 `portable.rs` 统一实现：`CreateFileW(CREATE_NEW)` 保护 SDDL、目录与锁句柄禁 `FILE_SHARE_DELETE`、`FILE_FLAG_OPEN_REPARSE_POINT`、`FILE_TYPE_DISK` + 非重解析 + `nNumberOfLinks == 1` + 锁文件自身 Owner/DACL 校验、`try_lock()` 后重开复核卷/文件索引（Linux 复核 `dev/ino/nlink`），客户端与拒启路径零写入。`portable::tests`(8/8) 与 `lifecycle`(6/6) 覆盖 `Everyone:(M)` 锁、硬/软链接、持锁重命名拦截及双向互斥。
2. **R2（Linux 不可变加载）**：`linux_runtime.rs` 改用 `memfd_create(MFD_CLOEXEC | MFD_ALLOW_SEALING)` + 四重密封 (`WRITE|SHRINK|GROW|SEAL`) + `F_GET_SEALS` + **密封后**全量 SHA-256 复算 + `dlopen("/proc/self/fd/<fd>")`。WSL 单测与真实 `libpc04_abi.so` 钩子注入实测 `pwrite`/`ftruncate` 返回 `EPERM`、密封后覆写磁盘源文件不影响已加载对象。
3. **R3（事件流失联恢复）**：`client_mode.rs` 增加 `EventTaskHandle` 与 `intentional_close`、`run_event_pump` 在意外 EOF / 30min 会话过期时发 `ResyncRequired` 触发 UI `EventsClose -> EventsOpen -> 全量快照`，并带退避 `AppSnapshot` 探活恢复；主动关闭零误发。已实测 120ms TTL 过期、daemon 重启及 3 轮开关流。
4. **R4（锁外采样与真回收）**：已获批扩增 `plugin-xray/src/{rpc.rs,lib.rs}`（`StatsClient` / `PreparedTrafficQuery`），`runtime-host` 与 `gateway.rs` 将 `traffic_tick` 拆分为锁内 prepare → 锁外 `sample().await` → 锁内 complete（漂移即丢弃）；新增 `BlockingTracker` 追踪探测与订阅阻塞子任务，`service.rs` 停机 `drain_blocking_work` 归零后才放 `.writer.lock`。动态注入证实慢 RPC 不阻塞 `AppSnapshot`、漂移丢弃、阻塞任务未退前写锁不释放。
5. **R5（消除硬编码路径）**：`linux_abi_smoke.rs` 移除本机路径默认值，改用 `PC18B_GO_BIN`、`PC18B_ZIG_BIN`、必填 `PC18B_XRAY_TARBALL` 与 `GOMODCACHE`，并更新 `docs/BUILD.md`。

## 2. 已验证 vs 未验证

- **已验证**：`check-all.ps1 -GitRange origin/main..HEAD` 7/7 退出 0（Gitleaks 0 泄露）；232 变异（破→复→过）；Win 单测 + 真实 `xray.exe` & Geo `windows_core`(1/1)、`thin_client`(1/1)；WSL 单测 + 真实离线 `libpc04_abi.so`（含 `memfd` 密封钩子 + Go gRPC）1/1；四目标严格 Clippy；`tools/build-linux` 与 `FORBIDDEN_LINUX_DEPS=0`；隔离手工包 CLI 启停锁冲突烟测。
- **未验证**：GUI 桌面人工窗口/托盘实测；第二 Windows 账户跨用户实测（已由 ACL 单测覆盖）。

## 3. 隔离人工测试包

- 路径：`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`（`data\` 为空，源提交 `892281b`，SHA-256 见详证 §四）。
