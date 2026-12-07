---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b `cb576e5` 四轮返修独立复审详证

审查树：detached `~/source/pCryoxy.wt/review-pc18b-r4-94818929-1140`，HEAD 为 `cb576e5b022f112251c4c0eac1b0ac89ac35d232`。本次只临时加入未跟踪夹具，统一门禁跑完后才放入，用完即删；没有修改被审源码、作者树或主树。Rust 命令串行执行，开跑前确认 Windows 和 WSL 都没有 cargo/rustc 进程。

## 1. 修复机制核读

- `client_mode.rs`：
  - `EventsClose`、`disconnect()` 与 `EventsOpen` 的安装临界区都在 `event_task` 锁内执行；
  - open 先调用 `make_emitter`，然后加锁，在锁内再次检查 `disconnected` 和 generation；检查失败时丢弃订阅并返回 `core_unavailable`；
  - close 在锁内递增 generation 并停止 pump，因此 close 与 install 已线性化。
- open 入口在第一个 await 之前递增 generation；Tauri 命令 `dispatch` 前面没有额外 await。
- `client.ts`：
  - 用 `eventEpoch` 与 driver 双重校验过期回执，过期时不再 detach；
  - 存在 pending open 时，`closeEvents()` 和 `dispose()` 发送 `events_close`，streamId 用 NIL；
  - daemon `gateway.rs:887` 收到不匹配的 streamId 时只返回 `closed=false`，没有副作用；Rust 侧不论 streamId 是什么，都会先取消在途 open；
  - `triggerResync` 和 `switchMockScenario` 只有在 stream 仍是当前 stream 时才回调 onResync。

## 2. 三轮复现夹具复跑（未修改）

| 夹具 | SHA-256 | 三轮（5a114c7） | 四轮（cb576e5） |
|---|---|---|---|
| `pc18b-r3-frontend-cancel.mjs`（真实 ApiClient/TauriDriver/MockDriver + 模拟桥） | `53139ff3…9512` | `closeCount=1, resyncCount=1`；`eventCount=1`，exit 1 | `closeCount=2, resyncCount=0`；`eventCount=2`，exit 0 |
| `pc18b-r3-switch-race-rerun.mjs` | `67b4f33a…de35` | `mockSubAfter=false, cursorAfter=false, closes 1→1` | `mockSubAfter=true, cursorAfter=true, finalStream=mock, closes 1→2`，exit 0 |
| `pc18b-r3-install-race.rs`（真实 ClientState + Windows daemon，屏障设在 `make_emitter`） | `9cf0d5c0…869b` | `late_open_ok=true active_pump_after_close=true`，exit 101 | `late_open_ok=false active_pump_after_close=false`，1/1 exit 0 |

副本保存在本会话 session `files/` 目录。

## 3. 自动化

| 检查 | 结果 |
|---|---|
| 离线前端安装 | 80 reused / 0 downloaded，exit 0 |
| `check-all.ps1 -GitRange b754a4e..HEAD` | 7/7 `ALL CHECKS PASSED (exit 0)`；Gitleaks 扫描 5 个提交，0 泄漏；client_mode 6 项通过 |
| 前端 `node --test`（7 个文件） | 16/16 |
| `runtime-host --test windows_core --ignored` | 1/1 |
| `pcryoxy-daemon --test thin_client --ignored` | 1/1 |

日志：本会话 `files/gate-r4-cb576e5.log`。

## 4. 授权与范围

`5a114c7..cb576e5` 只改了 `client_mode.rs`、`ui/src/api/client.ts` 和 `ui/src/api/client.test.mjs`。后两个文件的扩增授权目前只见于作者自述。本会话已请求人类确认，但人类当时不在，因此暂缓结卡，详见主 handoff。

## 5. 未验证

- WSL、真实 Linux ABI/Go、Linux/Android Clippy 和 `build-linux` 沿用三轮的独立结果，理由是这些部分的源码未变。
- 未测 GUI/托盘、第二个 Windows 账户，以及 IPC 已受理但响应缓慢时的取消时延。
- Tauri 命令启动顺序竞态只做了推理，未实测。
