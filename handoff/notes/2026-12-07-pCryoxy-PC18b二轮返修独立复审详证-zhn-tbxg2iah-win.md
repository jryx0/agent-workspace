---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b `2a1a46a` 二轮返修独立复审详证

使用唯一 detached 审查树，未修改被审源码。被审提交及主干均对照远端；复现夹具是审查树中临时未跟踪文件，门禁前移除。作者树不参与写入。所有 Rust 命令串行；完整门禁前确认 Windows、WSL 无 cargo/rustc 进程。

## R3 断链

真实 UI `ui/src/api/client.ts:216` 接到 `ResyncRequired` 后 close→open；`:168` 的 open 错误会 detach。真实 Rust `client_mode.rs:134` 的 close 停止原 pump；`:17,175,185,225` 对二次断线限 20 次重试后返回错误，之后没有启动新 pump。`:747` 的作者测试二次断线仅延迟 150ms，未覆盖耗尽。

### 独立真实 Rust/daemon 夹具

审查树 `crates/tauri-app/tests/review_retry_exhaustion.rs` 临时通过 path 引用原 `client_mode.rs`，只新增测试，不更改被审代码。依次启动 daemon 1、创建真实 `ClientState` 并打开事件流；停止 daemon 1，启动 daemon 2 等待真实 pump 发 `ResyncRequired`；停止 daemon 2，按 UI 顺序 `EventsClose`、`EventsOpen`，让 daemon 持续离线直到 20 次耗尽；启动 daemon 3 并以独立 `AppSnapshot` 确认就绪，等待自动事件，再手动打开作对照。独立数据根与测试凭据在夹具结束时清理。

命令：`cargo test --locked --offline -p pcryoxy-app --test review_retry_exhaustion review_resync_exhaustion_loses_automatic_recovery -- --nocapture`。

实际输出：`reopen failed after 50.3015729s: "core_unavailable"`；`OBSERVED: automatic recovery absent after retry exhaustion; manual open succeeds`；诊断测试 1 passed、exit 0（它断言了缺陷确实出现，并非修复通过）。使用 5ms 测试基数，5 秒最大间隔不变；生产默认基数 250ms 时，19 次退避总计约 77.75 秒，未计 IPC 耗时，这是代码计算值而非生产实测。daemon 3 就绪后等待 2 秒无自动恢复事件，手动打开成功。

夹具本机副本：`C:\Users\Zhn_X\.copilot\session-state\94818929-e4ef-4059-a227-da4d3c451c5c\files\pc18b-r2-retry-exhaustion.rs`，SHA-256 `d287a685dc9a374d0bb42dc70fbdc10a031c5c1844693cbaca41ea3d6eec7e31`。

### 独立真实前端夹具

Vite 加载真实 `ApiClient` / `TauriDriver`，模拟 Tauri 桥接；首次打开成功，收到 resync 后模拟 open 返回失败，再设 daemon 在线并模拟事件。结果 `{"online":true,"closeCount":1,"openCount":2,"resyncCount":0}`，诊断断言 exit 0：失败后真实前端已退订，不再接收重同步。模拟桥不等于真实 GUI，也不是与上面的真实 daemon 组成一次端到端实测。

夹具本机副本：`C:\Users\Zhn_X\.copilot\session-state\94818929-e4ef-4059-a227-da4d3c451c5c\files\pc18b-r2-frontend-detach.mjs`；需要在有已批准离线依赖的审查树根目录运行。

## 本轮独立结果

| 项目 | 结果 |
|---|---|
| 前端依赖缺失 | 首次 check-all 明确 exit 1；获原授权后 `corepack pnpm install --frozen-lockfile --offline`，80 reused、0 downloaded |
| Windows 统一门禁 | `tools/check-all.ps1 -GitRange b754a4e..HEAD` 7/7 exit 0；Gitleaks 无泄漏；包含 Windows workspace 严格 Clippy |
| Windows 真核 | `runtime-host --test windows_core -- --ignored`、`pcryoxy-daemon --test thin_client -- --ignored` 各 1/1 |
| WSL | `cargo test -p pcryoxy-daemon -- --test-threads=1`：7+4+1+1；真实 ABI ignored，未计入通过 |
| Linux 严格 Clippy | `pcryoxy-daemon`、`runtime-host` 的 `--all-targets` exit 0 |
| Android 严格 Clippy | `core-ir`、`plugin-sdk`、`protocol-parser`、`secure-store`、`plugin-xray`、`engine-scheduler`、`runtime-host`：aarch64、x86_64 各 exit 0 |
| Linux 离线构建 | `sh tools/build-linux` exit 0，9 个 release 产物与 Geo 校验通过；`cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu -e normal` 禁入依赖 0 |
| 范围 | 二轮仅 `client_mode.rs`、`storage.rs` 注释和 `docs/BUILD.md`；公开 DTO、Proto、生成契约未改。四文件扩增已获人类批准 |

Linux 构建有 linker deprecated optimization setting 警告，构建 exit 0。真实 Linux ABI `.so` 与 Go gRPC 未独立复跑：未找到 `xray-676eaf66.tar.gz` 离线包；GUI、第二 Windows 账户亦未实测。
