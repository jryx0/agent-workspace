# pCryoxy PC-18b 三轮返修送审详证（R3 重试耗尽与并发取消闭合）

- **card**: `PC-18b`
- **author**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **model**: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen；二轮返修规划 Gemini 4 Neon (High)；二轮返修编码验证 Gemini 4 Hydrogen；三轮返修规划 Gemini 4 Neon (High)；三轮返修编码验证 Gemini 4 Hydrogen
- **branch**: `agent/antigravity/pc18b`
- **base**: `origin/main` (`b754a4e2bec91b550bd09c42720136ab73dcb919`)
- **commits**: 初版 `365d197`；一轮返修 `892281b`；二轮返修 `2a1a46a`；三轮返修 `5a114c772b96f46b5f789e8e8010d42b0cd3ee69`
- **worktree**: `C:\Users\Zhn_X\source\pCryoxy.wt\antigravity-pc18b`
- **status**: `doing`（未合并 `main`，未标 `done`，待 OpenAI 系模型独立复审）

---

## 一、本轮改动范围（`2a1a46a..5a114c7`）

仅修改既批白名单内的 **1 个文件**：`crates/tauri-app/src/client_mode.rs`。未改 `ui/src/api/client.ts`、`Cargo.toml`、`Cargo.lock`、`public_dto.rs`、`.proto`、`relay.rs` 或 `tools/build-linux`。

---

## 二、R3 重试耗尽断点修复与回归证据

### 1. 代码修复要点（`crates/tauri-app/src/client_mode.rs`）
- **移除 20 次重试硬上限**：`resync_pending == true` 时，`EventsOpen` 遇瞬态连接错误（`CoreUnavailable` / `DeadlineUnknown`）不再在 20 次后退出并返回错误导致前端 `detachEvents()` 退订，而是以指数退避（默认 250ms 起步、上限 5s）持续等待直至 daemon 恢复或被显式取消。非瞬态错误或应用层 `ok == false` 回复立即返回，不死循环。
- **可取消与防孤儿机制**：
  - 引入 `open_generation: Arc<AtomicU64>`、`resync_open_in_flight: Arc<AtomicUsize>`（RAII `InFlightGuard`）、`cancel_notify: Arc<tokio::sync::Notify>` 与 `disconnected: Arc<AtomicBool>`。
  - `EventsClose`：若 `resync_open_in_flight > 0`（显式关闭取消正在重连的 `EventsOpen`）则清 `resync_pending = false`；递增 `open_generation` 并唤醒 `cancel_notify` 立即中止等待中的重连休眠，再调用 `stop_event_task()`。
  - 并发/重复 `EventsOpen`：先递增 `open_generation` 并唤醒 `cancel_notify` 淘汰旧等待；成功订阅后二次核对 `open_generation == my_gen && !disconnected`，防止安装孤儿 pump。
  - `disconnect()`：置 `disconnected = true`、`resync_pending = false`、递增 `open_generation` 并唤醒 `cancel_notify`，立即终止一切重连与事件泵。

### 2. 新增回归测试（均在 `5a114c7` 实跑通过）
- `resync_open_survives_more_than_twenty_failed_retries_and_recovers_automatically`：
  - 真实 `ClientState`（`retry_base = 5ms, max_retry_backoff = 10ms`）+ 真实 Windows daemon 1～4：daemon 1 停 → daemon 2 发 `ResyncRequired` → daemon 2 停 → 按 UI 顺序 `EventsClose` + `EventsOpen` → 保持离线直到 `resync_open_attempts() >= 25`（确认跨过原 20 次上限且未失败退订）→ 拉起 daemon 3 自动返回 `ok == true`（`resync_count == 1`）→ 再停 daemon 3 拉起 daemon 4，新泵再次自动触发恢复（`resync_count == 2`）。
- `in_flight_resync_open_cancels_cleanly_on_close_supersede_and_disconnect`：
  - 实测覆盖 `EventsClose` 取消在途重试（`< 500ms` 返回 `core_unavailable` 且 `resync_pending == false`）、并发 `EventsOpen` 抢占旧等待、以及 `disconnect()` 立即取消且 0 条伪造事件。

---

## 三、本轮最新全量实测证据（均在 `5a114c7` / 当前工作树实跑）

| 检查项 | 命令/条件 | 结果 |
| --- | --- | --- |
| `pcryoxy-app` 单测 | `cargo test -p pcryoxy-app`（含 6 个 `client_mode` 测试） | **17 passed, 0 failed** |
| Windows `pcryoxy-daemon` | `cargo test -p pcryoxy-daemon`（unit 7 + lifecycle 6 + thin_client 1） | **14 passed, 0 failed** |
| Windows 真实 Xray + Geo | `PC07_XRAY_BIN=...` 下 `windows_core --ignored` & `thin_client --ignored` | **1/1 + 1/1 通过** |
| WSL `pcryoxy-daemon` | `cargo test -p pcryoxy-daemon -- --test-threads=1` | **7 + 4 + 1 + 1 全通过** |
| WSL 真实离线 ABI v2 + Go gRPC | `PC18B_GO_BIN` / `PC18B_ZIG_BIN` / `PC18B_XRAY_TARBALL` / `GOMODCACHE` 显式注入 `linux_abi_smoke --ignored` | **1/1 通过 (93.92s)** |
| 四目标严格 Clippy (`-D warnings`) | Win (`--workspace --all-targets`)、WSL Linux、Android `aarch64`、Android `x86_64` | **4/4 退出 0** |
| Linux 离线构建与禁入依赖 | `sh tools/build-linux`、`FORBIDDEN_LINUX_DEPS=0`（已清理 WSL `target`/`dist`） | **退出 0** |
| 统一门禁 7/7 + 区间 Gitleaks | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD`（覆盖 4 提交） | **7/7 exit 0，0 泄露** |

---

## 四、隔离人工测试包（已随 `5a114c7` 重建并实测）

- **隔离包路径**：`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`（`data\` 为空、`DATA_DIR_COUNT=0`）
- **源提交 SHA**：`5a114c772b96f46b5f789e8e8010d42b0cd3ee69`
- **产物 SHA-256**：
  - `pcryoxy-daemon.exe` (`7,347,200` B): `b653386c25505cd99cb0d5867b8e0f06a04089c84e14623477a6d35ff5108033`
  - `pcryoxy.exe` (`11,123,712` B): `732416d46582a97ed8d45da1f9f5d59dec166c5b0361dc9f5805176659928b97`
  - `cores\xray\v26.11.9\xray.exe` (`34,864,640` B): `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`
  - `cores\xray\v26.11.9\geoip.dat` (`2,155,495` B): `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`
  - `cores\xray\v26.11.9\geosite.dat` (`7,729,108` B): `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`
- **CLI 启停与互斥**：已实跑并清理临时目录、`cmdkey` 与 worktree `dist/`。

---

## 五、未验证项

1. **GUI 桌面人工窗口/托盘与长时间真实断线交互**。
2. **第二 Windows 账户跨用户锁/管道拒访实测**（已由 ACL 单测覆盖）。
