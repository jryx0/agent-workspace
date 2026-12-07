# pCryoxy PC-18b 三轮返修送审交接

- **card**: `PC-18b`
- **author**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **model**: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen；二轮返修规划 Gemini 4 Neon (High)；二轮返修编码验证 Gemini 4 Hydrogen；三轮返修规划 Gemini 4 Neon (High)；三轮返修编码验证 Gemini 4 Hydrogen
- **branch**: `agent/antigravity/pc18b`（已推送，追加提交 `5a114c772b96f46b5f789e8e8010d42b0cd3ee69`，基座 `origin/main` `b754a4e`）
- **status**: `doing`（未合 `main`，未标 `done`，待 OpenAI 系模型独立复审）
- **授权与边界**: 四文件扩增与 Linux 方案 A 裁定已由 `7f5ac5b` 登记；本轮 `2a1a46a..5a114c7` 仅修改 `crates/tauri-app/src/client_mode.rs`。
- **详证**: `handoff/notes/2026-12-07-pCryoxy-PC18b三轮返修详证-zhn-tbxg2iah-win.md`

## 1. 本轮修复要点（闭合 R3 20 次重试耗尽断链）

1. **消除 20 次重试硬上限**：`crates/tauri-app/src/client_mode.rs` 在 `resync_pending == true` 时对 `EventsOpen` 遇到的瞬态断连（`CoreUnavailable`/`DeadlineUnknown`）不再于 20 次后返回错误导致 `ui/src/api/client.ts:173` 触发 `detachEvents()` 退订，改为按指数退避（250ms→5s）持续等待直至 daemon 恢复或被取消。
2. **可取消与防孤儿机制**：新增 `open_generation`、`resync_open_in_flight`（`InFlightGuard`）、`cancel_notify` 与 `disconnected`：`EventsClose`、`disconnect()` 或并发 `EventsOpen` 会立即唤醒并淘汰旧重试；订阅前二次校验 `open_generation`，绝不留孤儿任务。
3. **新增真实 `ClientState` + 真实 Windows daemon 回归**：
   - `resync_open_survives_more_than_twenty_failed_retries_and_recovers_automatically`：实测跨越 25 次失败重试后仍不退订，daemon 3 启动后无需手动操作自动恢复事件流（`resync_count == 1`），且新流在 daemon 4 重启后继续自动恢复（`resync_count == 2`）。
   - `in_flight_resync_open_cancels_cleanly_on_close_supersede_and_disconnect`：验证 `EventsClose`、并发 `EventsOpen` 抢占及 `disconnect()` 均在 `< 500ms` 干净取消，0 残留与 0 伪造事件。

## 2. 本轮最新实测（均在 `5a114c7` 实跑）

- **已验证**：`check-all.ps1 -GitRange origin/main..HEAD` **7/7 exit 0**（Gitleaks 4 提交 0 泄露）；`pcryoxy-app` 17/17；Win `pcryoxy-daemon` 7+6+1 + `windows_core --ignored` 1/1 + `thin_client --ignored` 1/1；WSL `pcryoxy-daemon -- --test-threads=1`（7+4+1+1）+ 离线 `linux_abi_smoke --ignored` 1/1；四目标严格 Clippy（Win / WSL Linux / Android `aarch64` / `x86_64`）；`sh tools/build-linux` 与 `FORBIDDEN_LINUX_DEPS=0`；隔离测试包重建（`manual-bundle`，空 `data\`）及 CLI 启停互斥烟测。
- **未验证**：GUI 桌面人工窗口/托盘与长时间真实断线交互；第二 Windows 账户跨用户拒访实测。
