# pCryoxy PC-18b 二轮返修送审交接

- **card**: `PC-18b`
- **author**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **model**: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen；二轮返修规划 Gemini 4 Neon (High)；二轮返修编码验证 Gemini 4 Hydrogen
- **branch**: `agent/antigravity/pc18b`（已推送，追加提交 `2a1a46aa054701dcc2ca87ee580bb60ea767abb5`，基座 `origin/main` `b754a4e`）
- **status**: `doing`（未合 `main`，未标 `done`，待 OpenAI 系模型独立复审）
- **授权依据**: 四文件白名单扩增与 Linux 方案 A 人类裁定已由 `7f5ac5b`（`handoff/2026-12-07-pCryoxy-PC18b人类裁定记录与Linux写锁建议-zhn-tbxg2iah-win.md`）独立登记。
- **详证**: `handoff/notes/2026-12-07-pCryoxy-PC18b二轮返修详证-zhn-tbxg2iah-win.md`

## 1. 本轮返修要点（`892281b..2a1a46a`）

1. **R3 真实前端换流断点闭合（`crates/tauri-app/src/client_mode.rs`）**：
   - `run_event_pump` 断流或收到服务端 `ResyncRequired` 后不再在 daemon 离线时提前发出 `ResyncRequired`，而是保持前端不退订并指数退避探活 `AppSnapshot`，**仅在确认 daemon 可达后**置 `resync_pending = true` 并发出 `ResyncRequired`。
   - `ClientState` 新增 `disconnected`、`resync_pending` 与 `dispatch_with_emitter`：`EventsClose` 后若处于 `resync_pending`，`EventsOpen` 遇瞬态断连（`CoreUnavailable`/`DeadlineUnknown`）会做有界退避重试，避免 `ui/src/api/client.ts:173` 因 `openEvents()` 失败触发 `detachEvents()` 退订。
   - 新增与 `ui/src/api/client.ts:168-228` 逐行等价的 `MockFrontendApiClient` + 真实 `ClientState` 测试，实测覆盖：离线 250ms 不提前发重同步→daemon 恢复后 `EventsClose -> EventsOpen` 一次成功（`resync_count == 1`）、以及 `close -> open` 窗口二次断连重试恢复（`resync_count == 2`）。
2. **Linux 写锁边界陈述更正（`storage.rs` 注释 & `docs/BUILD.md`）**：
   - 明确区分：Windows 省略 `FILE_SHARE_DELETE` 在持锁期阻止重命名/删除替换；Linux 校验 `0700`/`0600` 与 `(st_dev, st_ino, nlink)`，但 POSIX 同 UID 外部主动 `unlink` 锁路径按人类裁定方案 A（`7f5ac5b`）记为平台边界与范围例外（不声称未经实测的 SQLite 兜底，后续同步 `docs/05`）。

## 2. 本轮最新实测（均在 `2a1a46a` 实跑）

- **已验证**：`check-all.ps1 -GitRange origin/main..HEAD` **7/7 exit 0**（含 Gitleaks 3 提交 0 泄露）；`pcryoxy-app` 15/15；Win `pcryoxy-daemon` 7+6+1 + `windows_core --ignored` 1/1 + `thin_client --ignored` 1/1；WSL `pcryoxy-daemon -- --test-threads=1`（7+4+1+1）+ 离线 `linux_abi_smoke --ignored` 1/1（含真实 `.so` `memfd` 密封钩子 + Go gRPC）；四目标严格 Clippy（Win / WSL Linux / Android `aarch64` / `x86_64`）；`sh tools/build-linux` 与 `FORBIDDEN_LINUX_DEPS=0`；隔离测试包重建（`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`，空 `data\`）及 CLI 启停互斥烟测。
- **未验证**：GUI 桌面人工窗口/托盘与长时间真实断线交互；第二 Windows 账户跨用户拒访实测。
