---
project: pCryoxy
card: PC-19a
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
date: 2026-12-10
status: coordination-proposal
---

# PC-19a / PC-10 共用入口协调提案（B2=C3）

对应 [PC-19a 前置批复](2026-12-10-pCryoxy-PC19a前置批复-hzh-mac-b.md) B2=C3 与
[PC-10 前置批复](2026-12-10-pCryoxy-PC10前置批复-hzh-mac-b.md) B-5 / B-6。

**本文件是提案，不是裁定。** 入口签名、文件归属与落地顺序须经 PC-10 会话与人类确认后方可实施；
在此之前 PC-19a **不改** `service.rs`、`main.rs`、`lib.rs`。

## 1. 现状（基座 `48ed4d0` 实查）

- `crates/daemon-server/src/lib.rs` 现有模块：`contract`、`gateway`、`ipc`、`linux_runtime`（`cfg(all(target_os="linux", target_arch="x86_64"))`）、`service`、`storage`；**无 `platform` 模块**。
- `service.rs` 公开面：`Registry`、`DaemonOptions`、`run_local`、`run_local_with_session_ttl`、`run_local_with_options`、`report`；内部 `run_local_with_options_and_auth`、`run_assembly_with_options`。**无 `run_service_with_options`**。
- `DaemonOptions` 已有 `socks_port: Option<u16>`、`probe_port: Option<u16>`、`proxy_enabled: Option<bool>`，但 `main.rs` 的 `parse_args` 只认 `--data-dir` / `--core-dir`，三者恒填 `None`。
- `usage.txt` 明确写着：`There is no Web listener, platform service registration, or core launch.`

## 2. 拟议入口签名

### 2.1 `platform.rs`（**PC-10 独占**）

```rust
// crates/daemon-server/src/platform.rs
#[cfg(windows)]
pub mod windows;
#[cfg(target_os = "linux")]
pub mod linux;
```

`lib.rs` 增加 `pub mod platform;` —— 已由 PC-10 批复 B-5 批准，**由 PC-10 落地**。

### 2.2 `platform/linux.rs`（PC-10 建占位 → **PC-19a 填充**）

```rust
use crate::service::DaemonOptions;
use plugin_sdk::public_dto::ErrorCode;
use std::ffi::OsString;

/// Linux CLI 解析：在既有 --data-dir / --core-dir 之外扩展端口参数，
/// 并保留「未知参数 → InvalidInput」「--help → None」的既有语义。
pub fn parse_args<I, S>(args: I) -> Result<Option<DaemonOptions>, ErrorCode>
where
    I: IntoIterator<Item = S>,
    S: Into<OsString>;

/// systemd 常驻入口。shutdown 由 main.rs 已安装的 SIGINT/SIGTERM 处理器提供，
/// 内部直接复用 service::run_local_with_options，不新增停机路径。
pub async fn run_service_with_options(
    options: DaemonOptions,
    shutdown: impl std::future::Future<Output = ()>,
) -> Result<(), ErrorCode>;
```

**PC-10 建占位时的实现要求**：两个函数均返回 `Err(ErrorCode::IncompatibleVersion)`，
与基座 `resolve_core_path` 在非 Windows 上拒绝 `--core-dir` 的既有语义一致；
不引入 `todo!()` / `unimplemented!()`（避免 panic 路径进入生产）。

### 2.3 `main.rs`（三方共享，**PC-19a 只加一处 cfg 委托**）

```rust
#[cfg(target_os = "linux")]
let options = daemon_server::platform::linux::parse_args(std::env::args_os().skip(1))?;
#[cfg(windows)]
let options = parse_args(std::env::args_os().skip(1))?;
```

PC-19a 对 `main.rs` 的改动面因此收敛为 **1 个 `cfg(target_os = "linux")` 块**，
不触碰既有 Windows 解析分支、信号处理器与 `run()` 结构。

### 2.4 命名冲突规避

PC-10 批复 B-5 批准的是 `service.rs` 上的 `run_service_with_options`（Windows SCM）。
PC-19a 的同名函数位于 `platform::linux` 模块内，**路径不同即不冲突**；
若审核方倾向零重名，可将 Linux 侧改名为 `platform::linux::run_systemd_service`，请 PC-10 会话一并确认。

## 3. 文件归属

| 路径 | 归属 | 说明 |
|---|---|---|
| `crates/daemon-server/src/platform.rs` | **PC-10** | 骨架 + 模块声明 |
| `crates/daemon-server/src/platform/windows.rs` | **PC-10** | SCM / CredMan / 计划任务 |
| `crates/daemon-server/src/platform/linux.rs` | PC-10 建占位 → **PC-19a 填充** | 按 §2.2 签名 |
| `crates/daemon-server/src/lib.rs` | **PC-10** | 仅加 `pub mod platform;` |
| `crates/daemon-server/src/service.rs` | **PC-10** | 加 `run_service_with_options`；PC-19a 在其落地后仅在 `cfg(target_os="linux")` 块内接线，**不改停机顺序与 8 s deadline** |
| `crates/daemon-server/src/main.rs` | 共享 | PC-19a 仅 §2.3 的一处 cfg 委托 |
| `crates/daemon-server/src/linux_runtime.rs` | **PC-19a** | 只读接线，不改 ABI 常量与结构体布局 |
| `services/linux/**` | **PC-19a** | 本轮已落盘，见 §5 |
| `services/windows/**` | **PC-10** | 目录级不冲突 |
| `crates/runtime-host/**` | **本轮零改** | B1=A2：真实数据面须先报宿主所有者审批 |

## 4. 落地顺序

1. **PC-10** 落 `platform.rs` + `platform/windows.rs` + `platform/linux.rs` 占位、`lib.rs` 的 `pub mod platform;`、`service.rs` 的 `run_service_with_options`。
2. **PC-19a** 按 §2.2 填充 `platform/linux.rs`，并在 `main.rs` 加 §2.3 的一处 cfg 委托。
3. **PC-19a** 的 `services/linux/**` **不依赖第 1、2 步**，可独立合入。
4. **PC-20** 在第 1、2 步之后 rebase。

## 5. PC-19a 本轮已落盘（不依赖 PC-10）

分支 `agent/workbuddy/pc19a`，worktree `~/source/pCryoxy.wt/workbuddy-pc19a`，基座 `48ed4d0`：

- `services/linux/pcryoxy-daemon.service` — systemd unit 模板（`User=pcryoxy`、`TimeoutStopSec=20s` > 停机 deadline 8 s）
- `services/linux/pcryoxy.sysusers` — 专用非特权账户声明
- `services/linux/pcryoxy.tmpfiles` — 数据根 `0700` 声明
- `services/linux/README.md` — 目录布局、权限边界、运行文件生命周期、未验证项

**全部为产物，未安装、未启用、未启停**（E1/E2/E4 暂缓）。

## 6. 待确认

- §2.2 的签名是否被 PC-10 采纳（尤其占位实现用 `IncompatibleVersion` 而非 `unimplemented!()`）。
- §2.4 是否需要把 Linux 侧改名以彻底避开重名。
- `main.rs` 的 cfg 委托是否由 PC-19a 落地，还是并入 PC-10 的骨架提交一次落地。
