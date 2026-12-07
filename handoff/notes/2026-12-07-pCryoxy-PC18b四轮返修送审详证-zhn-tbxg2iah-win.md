# PC-18b 四轮返修送审详证

- **作者身份**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **时间**：2026-12-07 11:30 UTC+8
- **分支 / 基座 / 提交**：`agent/antigravity/pc18b`（基于 `origin/main` `b754a4e2bec91b550bd09c42720136ab73dcb919`），四轮返修提交 `cb576e5b022f112251c4c0eac1b0ac89ac35d232`（前序 `5a114c772b96f46b5f789e8e8010d42b0cd3ee69`）
- **状态**：`doing`（待 OpenAI 独立复审；未合入 `main`、未标 `done`）
- **model**：`前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen；二轮返修规划 Gemini 4 Neon (High)；二轮返修编码验证 Gemini 4 Hydrogen；三轮返修规划 Gemini 4 Neon (High)；三轮返修编码验证 Gemini 4 Hydrogen；四轮返修规划 Gemini 4 Neon (High)；四轮返修编码验证 Gemini 4 Hydrogen`

---

## 1. 人类白名单追加授权

针对三轮退回单关于 UI 扩增须先申请范围的要求，人类于本轮启动时明确回复「批准」，授权追加以下 **2 个文件**（零新增依赖、零修改 `generated.ts` / `public_dto.rs` / `core_control.proto` / `package.json` / `Cargo.toml` / `Cargo.lock` / `tools/build-linux`）：
1. `ui/src/api/client.ts`
2. `ui/src/api/client.test.mjs`

---

## 2. 阻断项修复说明

### R3-C1：`ui/src/api/client.ts` 在途 `openEvents` 取消与旧返回隔离
- **根因**：`openEvents()` 先 `detachEvents()` 置 `streamId = null` 再 `await call("events_open", {})`。挂起期间：
  1. `closeEvents()` 因 `this.streamId === null` 未下发 `events_close`，Rust 侧在途 `EventsOpen` 未被取消；
  2. 旧 `openEvents()` 在 `closeEvents()` 或 `switchDriver("mock")` 之后返回时，若 `call()` 返回失败分支还会执行 `this.detachEvents()`，误拆新 `MockDriver` 监听，或导致 `triggerResync()` 误调 `onResync`。
- **修复**：
  - 引入单调 `eventEpoch` 与 `activeOpenEpoch`，以及合法零值 UUID `NIL_STREAM_ID = "00000000-0000-4000-8000-000000000000"`（匹配 `EventsCloseRequest { streamId: Id }`，不扩公开契约）。
  - `openEvents()` 捕获 `(epoch, driver)`，订阅回调守卫 `this.eventEpoch === epoch && this.driver === driver`；`await` 返回后若已过期或已切换驱动，**直接返回取消错误，不调用 `this.detachEvents()`，不改写当前 `stamp`/`streamId`/`cursor`/`unsubDriver`**。
  - `closeEvents()` 递增 `eventEpoch`、记录 `hadPendingOpen = this.activeOpenEpoch !== null`、清理并 `detachEvents()`；只要 `sid !== null || hadPendingOpen` 即发送 `events_close`（在途无 `streamId` 时传 `NIL_STREAM_ID`）。
  - `triggerResync()`、`switchMockScenario()` 与 `dispose()` 均校验 `eventEpoch` 与当前 `driver`，阻止过期返回触发 `onResync` 或遗漏取消。
- **回归**：`ui/src/api/client.test.mjs` 新增真实 `ApiClient` + `TauriDriver` 桩 + `MockDriver` 用例：
  1. `closeEvents during pending resync open sends cancel and suppresses stale onResync`
  2. `switchDriver during pending resync open preserves new MockDriver listener`

### R3-C2：`crates/tauri-app/src/client_mode.rs` pump 安装临界区线性化
- **根因**：`EventsOpen` 在第 250 行检查 `open_generation == my_gen && !disconnected` 后，在锁外执行 `stop_event_task()`、`make_emitter()`、`tokio::spawn(run_event_pump)`，最后获取 `self.event_task.lock().await` 时未重新校验代数与断开标志。
- **修复**：
  - 将 `stop_event_task` 重构为锁定辅助 `Self::stop_event_task_locked(&mut guard)`。
  - `Command::EventsClose`、`disconnect()` 与 `Command::EventsOpen` 的最终安装阶段统一串行化到同一把 `self.event_task.lock().await` 内。
  - `EventsOpen` 在锁外构造 `emitter` 后获取 `self.event_task.lock().await`，在锁内**重新校验** `!disconnected && open_generation == my_gen`；若已过期则立即 `drop(stream)` 并返回 `core_unavailable`，否则在释放锁前原子写入新 `EventTaskHandle`。
- **回归**：`client_mode::tests::events_close_during_install_window_prevents_stale_pump`（2 线程 Tokio 运行时 + 双 `std::sync::Barrier` 精确卡在 `make_emitter()` 后插队完成 `EventsClose`，断言迟到 `EventsOpen` 返回 `core_unavailable`、`event_task` 为 `None`、停止 daemon 后零孤儿事件）。

---

## 3. 全量实测结果（全部在 `cb576e5` 之前/之上实际执行）

1. **前端全量单测（`node --test`，16/16 通过）**：
   - `ui/src/api/client.test.mjs`（2/2）+ `backupDriver.test.mjs` + `backupEnvelope.test.mjs` + `connectionLogs.test.mjs` + `connectionLog.test.mjs` + `qrcode.test.mjs` + `shareLink.test.mjs` 共 16 用例全部通过。
2. **Windows `pcryoxy-app` & `pcryoxy-daemon`（含真实 Xray/Geo）**：
   - `cargo test -p pcryoxy-app --locked --offline`：18/18 passed（含新增 `events_close_during_install_window_prevents_stale_pump`）。
   - `cargo test -p pcryoxy-daemon --locked --offline`：unit 7/7 + `lifecycle` 6/6 + `thin_client` 1/1（1 ignored）。
   - `cargo test -p runtime-host --test windows_core --locked --offline -- --ignored --nocapture`：1/1 passed（4.14s，真实 `xray.exe v26.11.9` + Geo）。
   - `cargo test -p pcryoxy-daemon --test thin_client --locked --offline -- --ignored --nocapture`：1/1 passed（3.04s）。
3. **WSL Linux 实测、真实 ABI + Go gRPC、Linux Clippy 与构建**：
   - `cargo test -p pcryoxy-daemon --locked --offline -- --test-threads=1`：unit 7/7 + `lifecycle` 4/4 + `linux_abi_smoke` 1 ignored + `thin_client` 1/1（1 ignored）。
   - `cargo test -p pcryoxy-daemon --test linux_abi_smoke --locked --offline -- --ignored --nocapture`：1/1 passed（59.94s，真实 `.so` `memfd` 密封钩子 + Go gRPC）。
   - `cargo clippy -p pcryoxy-daemon --all-targets --all-features --locked --offline -- -D warnings`：0 warnings。
   - `sh tools/build-linux`：exit 0，干净产出并清理 WSL `dist/` 与 `target/x86_64-unknown-linux-gnu`。
4. **Android 双目标严格 Clippy（`-D warnings`）**：
   - `aarch64-linux-android` & `x86_64-linux-android` 均 0 warnings 通过。
5. **提交 `cb576e5` 后统一门禁 7/7（`pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD`）**：
   - `[1/7]` `cargo fmt --all -- --check`：通过
   - `[2/7]` TypeScript DTO 零漂移校验：通过
   - `[3/7]` `tsc --noEmit && vite build`：通过
   - `[4/7]` Workspace 全目标全特性 Clippy `-D warnings`：通过
   - `[5/7]` `protocol-parser` 解耦 + Workspace 全量测试：全部通过
   - `[6/7]` Protobuf 描述符与 31 个 RPC 锁校验：通过
   - `[7/7]` Gitleaks 密钥扫描（工作区 + 暂存区 + 5 commits）：0 leaks；`ALL CHECKS PASSED (exit 0)`。

---

## 4. 重建隔离 `manual-bundle`（`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`）

- 已基于 `cb576e5` 重建，保持 `data\` 为空目录（`0` 项），已清理工作树 `dist\` 与临时冒烟目录。
- 隔离 CLI 启停 + 第二写者互斥实测：`Second-writer exit code: 1`，`Isolated CLI smoke: PASS`。
- 文件 SHA-256：
  - `pcryoxy.exe`：`f42c23d90f068ea4a2713907e1784e239488e425815fdca5c171c11618180e02`
  - `pcryoxy-daemon.exe`：`b653386c25505cd99cb0d5867b8e0f06a04089c84e14623477a6d35ff5108033`
  - `cores\xray\v26.11.9\xray.exe`：`1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`
  - `cores\xray\v26.11.9\geoip.dat`：`0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`
  - `cores\xray\v26.11.9\geosite.dat`：`808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`
  - `README.txt`：`8e805c5bd82a40be9da8ae212af80a302e3c4a1b424e5e1f77a3db781e7cb9bb`

---

## 5. 未验证项（诚实声明）
- 桌面 GUI 窗口实际人工交互验收未执行。
- 第二 Windows 账户隔离锁实测未执行。
- 退避睡眠阶段的即时取消不代表 IPC 已受理但远端服务慢响应阶段的无阻塞取消。
