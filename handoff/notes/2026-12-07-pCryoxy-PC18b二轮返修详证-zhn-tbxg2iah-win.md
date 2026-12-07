# pCryoxy PC-18b 二轮返修送审详证（R3 前端换流闭环、Linux 写锁边界与全量复验）

- **card**: `PC-18b`
- **author**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b`
- **model**: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；初版实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；初版编码验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen；二轮返修规划 Gemini 4 Neon (High)；二轮返修编码验证 Gemini 4 Hydrogen
- **branch**: `agent/antigravity/pc18b`
- **base**: `origin/main` (`b754a4e2bec91b550bd09c42720136ab73dcb919`)
- **commits**: 初版 `365d1976c699d3763c343be68471878c6216296c`；一轮返修 `892281bbbf687b82bcc29ea75d9f5a25a63e9e51`；二轮返修 `2a1a46aa054701dcc2ca87ee580bb60ea767abb5`
- **worktree**: `C:\Users\Zhn_X\source\pCryoxy.wt\antigravity-pc18b`
- **status**: `doing`（未合并 `main`，未标 `done`，待 OpenAI 系模型独立复审）

---

## 一、可追溯授权与白名单核对

- **四文件扩增与 Linux 写锁方案 A 裁定**：已在共享仓提交 `7f5ac5b`（[2026-12-07-pCryoxy-PC18b人类裁定记录与Linux写锁建议-zhn-tbxg2iah-win.md](../2026-12-07-pCryoxy-PC18b人类裁定记录与Linux写锁建议-zhn-tbxg2iah-win.md)）完成独立登记：批准 `crates/daemon-server/src/storage.rs`、`crates/daemon-server/src/storage/windows.rs`、`crates/plugin-xray/src/lib.rs`、`crates/plugin-xray/src/rpc.rs` 四文件扩增；人类裁定 Linux 同 UID 主动删除锁路径采用方案 A 作为本卡范围例外。
- **本轮改动范围**：仅修改既批白名单内的 `crates/tauri-app/src/client_mode.rs`、`crates/daemon-server/src/storage.rs`（仅注释）与 `docs/BUILD.md`；未修改 `ui/src/api/client.ts`、`Cargo.toml`、`Cargo.lock`、`public_dto.rs`、`.proto`、`relay.rs` 或 `tools/build-linux`。
- **编码与路径核对**：全部 29 个改动文件均为 UTF-8（无 BOM）+ LF；`git diff origin/main` 中无任何本机绝对路径（`Zhn_X` / `/mnt/c/Users`）。

---

## 二、二轮返修修复详情

### 1. R3 真实前端换流断点闭合（`crates/tauri-app/src/client_mode.rs`）
- **问题根因**：`ui/src/api/client.ts:168-228` 与 `ui/src/api/tauri.ts:96-99` 在收到 `ResyncRequired` 后立即执行 `closeEvents() -> openEvents()`，且一旦 `openEvents()` 返回 `{ ok: false }` 会立刻调用 `detachEvents() -> unsubDriver()` 退订监听；此前 `client_mode.rs` 在 daemon 离线时提前发出 `ResyncRequired` 且 `EventsClose` 中止了后台探活任务，导致换流失败后双方均不再恢复。
- **纯 Rust 闭环修复**：
  1. `run_event_pump` 遇到 EOF、流错误或服务端 `EventPayload::ResyncRequired` 时，**先探活确认 daemon 可达**（`AppSnapshot` 返回 `ok == true`）后，再置 `resync_pending = true` 并发出 `EventPayload::ResyncRequired`，期间前端订阅保持不退订；若 daemon 离线，则按指数退避循环探活直至恢复。
  2. 为 `ClientState` 新增 `disconnected`、`resync_pending` 状态位与可测试入口 `dispatch_with_emitter`：当 `resync_pending == true` 时，`EventsClose` 保持 `resync_pending`，随后 `EventsOpen` 若遇 `CoreUnavailable` / `DeadlineUnknown` 瞬态错误则做有界退避重试直至成功并清除 `resync_pending`；`disconnect()` 立即置 `disconnected = true` 并停止探活。
- **真实前端时序回归测试**（`client_state_and_real_frontend_resync_order_survive_offline_delay_and_double_disconnect`）：
  - 以与 `ui/src/api/client.ts:168-228` 逐行等价的状态机（`openEvents()` 失败必清 `subscribed = false`、`ResyncRequired` 必执行 `EventsClose -> EventsOpen`）驱动真实 `ClientState` 与多轮 `daemon_server::service::run_local`：
    1. daemon 1 停机并离线 250ms：期间不提前发 `ResyncRequired`，`subscribed == true`、`resync_count == 0`；
    2. daemon 2 启动后：`ResyncRequired` 发出，`EventsClose -> EventsOpen` 成功、`resync_count == 1`、`subscribed == true`、`open_count == 2`、`close_count == 1`；
    3. 双断竞态（`resync_pending = true` 下先 `EventsClose`，daemon 3 延迟 150ms 启动，期间立即 `EventsOpen`）：`EventsOpen` 重试成功、`resync_count == 2`、`subscribed == true`；
    4. `disconnect()` 后 0 伪造 `ResyncRequired`。

### 2. Linux 写锁边界陈述更正（`storage.rs` & `docs/BUILD.md`）
- 更正此前的泛化陈述，明确区分平台边界：
  - **Windows**：目录与 `.writer.lock` 句柄均省略 `FILE_SHARE_DELETE`，持锁期间阻止重命名/删除替换；
  - **Linux**：通过 `0700`/`0600` 归属权限与取锁期 `(st_dev, st_ino, nlink)` 校验防范跨用户干扰与链接替换；POSIX `unlink` 受父目录写权限控制，同 UID 外部进程在持锁期间主动删除锁路径按人类裁定方案 A（`7f5ac5b`）记为平台边界与 PC-18b 范围例外（实现本身永不删除锁文件或按 PID 抢占，后续需同步至 `docs/05`；不声称未经实测的 SQLite 并发防损兜底）。

---

## 三、本轮最新全量实测证据（均在 `2a1a46a` / 当前工作树实跑）

| 检查项 | 命令/条件 | 结果 |
| --- | --- | --- |
| `pcryoxy-app` 单测 | `cargo test -p pcryoxy-app`（含 4 个 R3 测试及 8 个 R1 `portable` 测试） | **15 passed, 0 failed** |
| Windows `pcryoxy-daemon` | `cargo test -p pcryoxy-daemon`（unit 7 + lifecycle 6 + thin_client 1） | **14 passed, 0 failed** |
| Windows 真实 Xray + Geo | `PC07_XRAY_BIN=...` 下 `windows_core --ignored` & `thin_client --ignored` | **1/1 + 1/1 通过** |
| WSL `pcryoxy-daemon` | `cargo test -p pcryoxy-daemon -- --test-threads=1`（注：WSL 下并行跑 `lifecycle` 时 `another_process` 的 `fork..exec` 窗口会短暂持有一份 `flock` fd 引用；串行 `--test-threads=1` 稳定通过） | **7 + 4 + 1 + 1 全通过** |
| WSL 真实离线 ABI v2 + Go gRPC | `PC18B_GO_BIN` / `PC18B_ZIG_BIN` / `PC18B_XRAY_TARBALL` / `GOMODCACHE` 显式注入 `linux_abi_smoke --ignored`（含真实 `.so` `memfd` 密封钩子） | **1/1 通过 (66.52s)** |
| 四目标严格 Clippy (`-D warnings`) | Windows (`--workspace --all-targets`)、WSL Linux、Android `aarch64`、Android `x86_64` | **4/4 退出 0** |
| Linux 离线构建与禁入依赖审计 | `sh tools/build-linux`、`FORBIDDEN_LINUX_DEPS=0`（已清理 WSL `target`/`dist`） | **退出 0** |
| 统一门禁 7/7 + 区间 Gitleaks | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD`（覆盖 3 提交） | **7/7 exit 0，0 泄露** |

---

## 四、隔离人工测试包（已随 `2a1a46a` 重建并实测）

- **隔离包路径**：`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`（`data\` 为空、`DATA_DIR_COUNT=0`）
- **源提交 SHA**：`2a1a46aa054701dcc2ca87ee580bb60ea767abb5`
- **产物 SHA-256**：
  - `pcryoxy-daemon.exe` (`7,347,200` B): `b653386c25505cd99cb0d5867b8e0f06a04089c84e14623477a6d35ff5108033`
  - `pcryoxy.exe` (`11,122,176` B): `e1f8d2ce76a9120973ac078933f39cef62bc5e2153cfb6ec743b9731a0b72c6b`
  - `cores\xray\v26.11.9\xray.exe` (`34,864,640` B): `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`
  - `cores\xray\v26.11.9\geoip.dat` (`2,155,495` B): `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`
  - `cores\xray\v26.11.9\geosite.dat` (`7,729,108` B): `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`
- **已实跑 CLI 启停与互斥**：`pcryoxy-daemon.exe --data-dir <temp> --core-dir <bundle>\cores\xray\v26.11.9` 正常存活；第二写者同目录启动返回 `exit 1`；`Stop-Process` 正常停止并已清理临时目录、`cmdkey` 与 worktree `dist/`。

---

## 五、未验证项

1. **GUI 桌面人工窗口/托盘实测**（含真实 WebView2 长时间断线重启交互）。
2. **第二 Windows 账户跨用户锁/管道拒访实测**（已由 `icacls *S-1-1-0:(M)` 与句柄 DACL/Owner 单测覆盖）。
