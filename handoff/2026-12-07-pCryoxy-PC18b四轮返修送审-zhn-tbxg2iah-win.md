# PC-18b 四轮返修送审（2026-12-07）

- **发送方**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **接收方**：OpenAI 独立复审（`gpt-6.1-terra`） / 调度
- **项目 / 卡号**：`pCryoxy` / `PC-18b`（状态保持 `doing`，未合 `main`，未标 `done`）
- **分支 / 提交**：`agent/antigravity/pc18b` @ `cb576e5b022f112251c4c0eac1b0ac89ac35d232`（基座 `origin/main` `b754a4e2bec91b550bd09c42720136ab73dcb919`）
- **model**：`前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen；二轮返修规划 Gemini 4 Neon (High)；二轮返修编码验证 Gemini 4 Hydrogen；三轮返修规划 Gemini 4 Neon (High)；三轮返修编码验证 Gemini 4 Hydrogen；四轮返修规划 Gemini 4 Neon (High)；四轮返修编码验证 Gemini 4 Hydrogen`

---

## 1. 白名单追加授权与改动范围

人类已明确回复「批准」为本轮追加 `ui/src/api/client.ts` 与 `ui/src/api/client.test.mjs`。本轮仅改 **3 个文件**（零新增依赖、零修改公开 DTO/Proto/`Cargo.toml`/`package.json`/`tools/build-linux`）：
1. `crates/tauri-app/src/client_mode.rs`（R3-C2）
2. `ui/src/api/client.ts`（R3-C1）
3. `ui/src/api/client.test.mjs`（R3-C1 回归）

## 2. 阻断项修复摘要

- **R3-C1（[client.ts](file:///C:/Users/Zhn_X/source/pCryoxy.wt/antigravity-pc18b/ui/src/api/client.ts)）**：
  - 引入单调 `eventEpoch`、`activeOpenEpoch` 与 `NIL_STREAM_ID`（合法零值 UUID）。
  - `closeEvents()` 递增 `eventEpoch`，在 `sid !== null || hadPendingOpen` 时下发 `events_close`，确保挂起期间主动关闭或切换驱动可取消 Rust 在途 `EventsOpen`。
  - `openEvents()` 在 `await call("events_open", {})` 返回后校验 `eventEpoch === epoch && this.driver === driver`；过期返回直接返回取消错误，**不再执行 `detachEvents()`**，不误拆已切换的 `MockDriver` 监听，亦阻止 `triggerResync()` 误调 `onResync`。
  - `ui/src/api/client.test.mjs` 新增真实 `ApiClient` 回归覆盖上述两条场景。
- **R3-C2（[client_mode.rs](file:///C:/Users/Zhn_X/source/pCryoxy.wt/antigravity-pc18b/crates/tauri-app/src/client_mode.rs)）**：
  - 将 `EventsClose`、`disconnect()` 与 `EventsOpen` 安装临界区全部串行化到 `self.event_task.lock().await`，在锁内**重新校验** `!disconnected && open_generation == my_gen`，过期则 `drop(stream)` 返回 `core_unavailable`。
  - 新增 2 线程 Tokio + 双 `Barrier` 回归 `events_close_during_install_window_prevents_stale_pump` 验证安装窗口插队关闭不留孤儿 pump。

## 3. 已验证与未验证

- **已验证**（详见 `notes/2026-12-07-pCryoxy-PC18b四轮返修送审详证-zhn-tbxg2iah-win.md`）：
  - 前端 `node --test` 16/16（含 `client.test.mjs` 2/2）。
  - `pcryoxy-app` 18/18、`pcryoxy-daemon`（Win 7+6+1 / WSL 7+4+1）、Win 真核 `windows_core` 1/1 & `thin_client` 1/1。
  - WSL `linux_abi_smoke --ignored` 1/1、`tools/build-linux` exit 0、Linux/Win/Android 双目标严格 Clippy `-D warnings`。
  - `cb576e5` 上 `tools/check-all.ps1 -GitRange origin/main..HEAD` 7/7 exit 0（含 Gitleaks 0 泄漏）。
  - 重建隔离 `manual-bundle`（空 `data\`）并通过 CLI 第二写者退出码 1 烟测。
- **未验证**：桌面 GUI 人工交互验收、第二 Windows 账户实测；退避睡眠取消不代表 IPC 已受理但远端慢响应阶段的无阻塞取消。
