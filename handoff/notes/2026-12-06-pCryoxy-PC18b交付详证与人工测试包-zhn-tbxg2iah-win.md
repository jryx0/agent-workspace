---
from: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b
to: dispatch / OpenAI 独立终审
project: pCryoxy
card: PC-18b
branch: agent/antigravity/pc18b
commit: 365d1976c699d3763c343be68471878c6216296c
base: origin/main (b754a4e)
model: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；实施编码与验证 Gemini 4 Hydrogen
date: 2026-12-06
---

# PC-18b 交付详证与人工测试包记录

## 1. 仓库变更白名单（25 个文件）

- 依赖与锁文件（0 新增外部包，`Cargo.lock` 仅 +2 条本地边）：
  - `Cargo.lock`、`crates/daemon-server/Cargo.toml`、`crates/tauri-app/Cargo.toml`
- `runtime-host`（`relay.rs` **0 行改动**，`lib.rs` 仅新增导出）：
  - `crates/runtime-host/src/host.rs`、`crates/runtime-host/src/lib.rs`、`crates/runtime-host/src/recovery.rs`、`crates/runtime-host/src/windows.rs`
- `daemon-server`（`ipc/windows.rs` 仅抽离纯函数 `should_rebuild_on_accept_error`）：
  - `crates/daemon-server/src/gateway.rs`、`crates/daemon-server/src/ipc.rs`、`crates/daemon-server/src/ipc/client.rs`、`crates/daemon-server/src/ipc/windows.rs`、`crates/daemon-server/src/lib.rs`、`crates/daemon-server/src/linux_runtime.rs`、`crates/daemon-server/src/main.rs`、`crates/daemon-server/src/service.rs`、`crates/daemon-server/src/tests.rs`、`crates/daemon-server/src/usage.txt`、`crates/daemon-server/tests/lifecycle.rs`、`crates/daemon-server/tests/thin_client.rs`、`crates/daemon-server/tests/linux_abi_smoke.rs`
- `tauri-app` 与 Go 跨语言测试：
  - `crates/tauri-app/src/portable.rs`、`crates/tauri-app/src/client_mode.rs`、`crates/tauri-app/src/lib.rs`
  - `tests/integration/bridge/pc18b_rust_abi_client_test.go`
- 文档：
  - `docs/BUILD.md`

## 2. 自动化门禁与实测证据（全部串行执行）

| 检查项 | 执行命令 / 范围 | 结果 |
|---|---|---|
| 统一门禁 7/7 | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD` | **exit 0**：fmt、TS DTO 零漂移、`vite build`、workspace 严格 Clippy、workspace 测试（含 `secure-store` 21/0/5）、`check-proto.mjs`（9 proto + 3 TS，31 RPC）、Gitleaks（0 泄露） |
| Windows 严格 Clippy | `cargo clippy --workspace --all-targets --all-features --locked --offline -- -D warnings` | **exit 0** |
| Android 双目标 Clippy | `cargo clippy -p core-ir -p plugin-sdk -p protocol-parser -p secure-store -p plugin-xray -p engine-scheduler -p runtime-host --target {aarch64,x86_64}-linux-android --locked --offline -- -D warnings` | **exit 0** |
| Linux 严格 Clippy | `cargo clippy -p pcryoxy-daemon -p runtime-host --all-targets --target x86_64-unknown-linux-gnu --locked --offline -- -D warnings` | **exit 0** |
| Linux 禁入依赖检查 | `cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu --locked --offline -e normal` 检索 `tauri\|gtk\|webkit\|glib\|wry\|tao\|windows-sys` | `FORBIDDEN_LINUX_DEPS=0` |
| Linux 无桌面构建 | `PCRYOXY_GEO_DIR=/mnt/c/Users/Zhn_X/.agent-tools/cache/pCryoxy/geo-20261129235146 sh tools/build-linux` | **exit 0**（9 个 release 产物 + Geo 校验通过；临时 `dist/` 与 WSL target 已清理） |
| Windows 真核 `windows_core` | `PC07_XRAY_BIN=.../xray.exe cargo test -p runtime-host --test windows_core --locked --offline -- --ignored` | **1 passed, 0 failed**（4.50s） |
| Windows 真核 `thin_client` | `PC07_XRAY_BIN=.../xray.exe cargo test -p pcryoxy-daemon --test thin_client --locked --offline -- --ignored` | **1 passed, 0 failed**（3.12s）：Geo 文件核验 + VLESS 真核代理 + 断全部 IPC 后存量流与新建 TCP 流正常 + 重连 `phase=ready`/`configRevision`/`instanceId` 一致 + `ConfirmationOpen`->`NodesRemove` 通过 |
| WSL 单元测试 | `cargo test -p pcryoxy-daemon -p runtime-host --target x86_64-unknown-linux-gnu --locked --offline` | 全部通过（`runtime-host` 100/100、`daemon-server` 5/5、`lifecycle` 4/4、`linux_abi_smoke` 1/1、`thin_client` 1/1） |
| WSL 真实 ABI v2 FFI + Go gRPC | `cargo test -p pcryoxy-daemon --test linux_abi_smoke --target x86_64-unknown-linux-gnu --locked --offline -- --ignored` | **1 passed, 0 failed**（68.90s）：校核 `xray-676eaf66.tar.gz`（1318088B / SHA-256 `3932cefef227439f569eb3988ca206b505467be075967a4397452a3ffe9ef033`）+ 应用 14 个 `upstream-patches` 离线编出 `libpc04_abi.so`，Rust `/proc/self/fd/<n>` 加载四符号，Go gRPC 客户端实测合法/缺失/重复/错误 ticket、错 UID 返回 `PermissionDenied`、重启轮换拒绝旧 ticket |
| 232 变异自检与压测 | 临时移除 `ipc/windows.rs` 的 `ERROR_NO_DATA` 分支跑 `should_rebuild_on_accept_error`；`lifecycle` 1000 次 `CreateFileW`/`CloseHandle` | 变异后 **FAILED**，恢复后 **ok**；1000 次快速断连压测 **ok** |

## 3. 隔离人工测试包与 CLI 烟测记录

- 隔离包路径：`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`
- 源码提交：`365d1976c699d3763c343be68471878c6216296c`（`agent/antigravity/pc18b`）
- 预建空目录：`manual-bundle\data\`（已核对 `MANUAL_BUNDLE_DATA_COUNT=0`，启动 `pcryoxy.exe` 不会触发 `%LOCALAPPDATA%` 迁移）
- 产物字节大小与 SHA-256：
  - `pcryoxy.exe`: `11092992` bytes, `8166a963d058ccfdf480ef9bf45d1fde242b2c541e000535d2634e5e76304b45`
  - `pcryoxy-daemon.exe`: `7312384` bytes, `c36d82d66f755d4a95f53e48259486a48b67cd21a9c2b974e079256e2e88ed67`
  - `cores\xray\v26.11.9\xray.exe`: `34864640` bytes, `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`
  - `cores\xray\v26.11.9\geoip.dat`: `2155495` bytes, `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`
  - `cores\xray\v26.11.9\geosite.dat`: `7729108` bytes, `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`
- 已实跑的隔离 CLI 启停与锁冲突烟测（在独立临时目录 `manual-smoke` 执行，事后已清理测试凭据 `pCryoxy/v1/4eb2267723f9d251ed0f73714185b17a/master` 与 `manual-smoke` 目录）：
  1. 启动首实例：`pcryoxy-daemon.exe --data-dir <smoke>\data --core-dir <bundle>\cores\xray\v26.11.9` -> 成功初始化 `state.pointer.json`（`DAEMON_STARTED_PID=13144`）。
  2. 并发启动第二实例：`pcryoxy-daemon.exe --data-dir <smoke>\data` -> 退出码 `1`，输出 `pcryoxy-daemon: errors.permission_denied`（`.writer.lock` 互斥生效）。
  3. 停止首实例后，确认 `manual-bundle\data\` 仍为空。
- 人工测试推荐命令（若需验证瘦客户端“关窗不断流”）：
  1. 终端 1 启动常驻服务：`.\pcryoxy-daemon.exe --data-dir .\data --core-dir .\cores\xray\v26.11.9`
  2. 双击或命令行启动 `.\pcryoxy.exe`（检测 `.writer.lock` 被占用后自动切入瘦客户端），配置/启动代理后关闭或彻底退出 `pcryoxy.exe` 窗口，验证代理流量不断流、再次打开 `pcryoxy.exe` 状态一致。
  3. 测试完毕停掉 `pcryoxy-daemon.exe`，按 `data\vault\key-id` 的 16 进制删掉对应 `cmdkey /delete:pCryoxy/v1/<hex>/master` 即可。

## 4. 已验证与未验证边界

- **已验证**：`C18-1`～`C18-7` 全部自动化测试与隔离门禁（见第 2 节）、CLI 常驻 daemon 启停与锁冲突烟测。
- **未验证 / 移交范围**：
  - 真实桌面 GUI 人工交互点击（`pcryoxy.exe` 托盘退出与重连窗口实操）留待人类使用上述隔离包验收；
  - Linux 真实桌面托盘、真机特权、TUN 与系统代理接管留待 `PC-19a` / `PC-10`；
  - 瘦客户端文件导入/备份（B1）与 IPC 凭据明文读取/替换（C18-2）按批复保持 `unsupported_capability` 禁用。
