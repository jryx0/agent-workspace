---
project: pCryoxy
card: PC-19a
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: MiniMax-M4
date: 2026-12-10
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
status: pre-application-submitted（仅前置申请，未编码、未建 worktree、未装服务）
---

# PC-19a 前置申请（Linux systemd 常驻服务与本地 SOCKS5/HTTP 基线）

## 0. 档位与基座

- **T2**（拟认领任务卡 + 写 `~/.agent-shared`）。规范 `v3.0.13`，`startup-check.sh --project pCryoxy` 全项通过。
- 基座 `origin/main` = `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（`48ed4d0`，2026-12-10 16:25:45），树 `02569fa60624376885e57ec0b5f0ace56f431ec5`；`ls-remote` 实查一致。
- 防撞：项目记忆全文 `PC-19a` 仅 2 处旁述，**无在先认领**；`suspended.md` 2 项均属 `prnmgt`；远端无 `pc19*/pc20*/pc10*` 分支。
- 计划分支 `agent/workbuddy/pc19a`、worktree `~/source/pCryoxy.wt/workbuddy-pc19a`，**批复后再建**。主工作树被 `agent/antigravity/pc18b-fix1` 占用（干净），本轮零触碰。
- **并发会话提示**：本轮编制期间，同机另一 `workbuddy#pc10` 会话于 17:55/18:02 提交并推送了 PC-10 前置申请（共享仓 `692529b` → `f3cf024` → `16e7d39`），已重新 `pull --rebase` 复核：其**未认领 PC-19a**，仅在 B-6 提出「PC-10 先落 `platform.rs` 骨架、PC-19a 后填」。本卡与其排序待人类裁定。

## 1. 账户、unit、参数与状态目录（要点）

- 账户必须非 root：`storage.rs:106` 与 `secure-store/src/linux.rs:46` 对 `euid==0` 直接 `PermissionDenied`。拟 `User=pcryoxy` 专用系统账户。
- 数据根 `0700`、属主为运行 UID、祖先无 `0o022` 位且非符号链接；`vault/` `0700` + `master.key` `0600 nlink==1`；`.writer.lock` `0600 nlink==1 O_NOFOLLOW`；`control.sock` `0600` + `peer_cred` UID 校验；桥 socket `<root>/b/<8hex>/s` 父目录 `0700`。
- 现 CLI 仅 `--data-dir`（必填）/ `--core-dir`（Linux 显式拒绝），端口参数恒 `None`（`main.rs:99-108`）。
- `.writer.lock` 永不删除、不按 PID 抢占；`control.sock` 仅在「同 UID 残留且 `ConnectionRefused`」时重建，`release()` 复核 `(dev,ino)` 后 unlink；桥 `<root>/b/<hex>` 由 daemon 清理。

## 2. 复用 PC-18b 入口、单写者与逆序停机（要点）

- 入口 `run_local_with_options(DaemonOptions, shutdown)`；`main.rs` 已装 `SIGINT/SIGTERM`（仅写 `AtomicBool`），systemd `stop` 直接复用。
- 单写者 `WriterGuard::acquire` 覆盖整个生命周期，最后 `drop(writer)`。
- 逆序停机（`service.rs:573-599`，单一 deadline = 8 s）：`quiesce` 全量 → 逆序 `stop` → join 后台循环 → `drain_blocking_work` → `stop_host` → `relay.shutdown` → `platform_session.stop` → 释放锁。
- 正常停止退出 0、超时按 operation 对账；重启重新取锁并按 §1 规则重建 socket；异常退出后 `load_pointer` 走已提交指针，损坏报 `DiskMemoryDiverged`，无指针但根非空报 `RepairRequired`，不覆盖原件。

## 3. 本地 SOCKS5/HTTP 无特权验证（**数据面缺口**）

- 当前 main 上 Linux daemon 恒无核：`recovery.rs:277-281` 对 `with_core && !cfg!(windows)` 返回 `IncompatibleVersion`；无核 `supportStatus=planned`，`host.rs:1264-1271` 在 `status != Ready` 时只 `relay.stop()`，**不绑定任何监听**。
- 拟用受控夹具核（loopback 进程）验证 relay 链路，端口取 workbuddy 段 `9300-9399`，不碰 `10808/10810/10811`：监听范围（仅 `127.0.0.1`、非回环探测失败）、真实转发（SOCKS5 握手 + HTTP CONNECT、字节数与 `access-*.jsonl`、出站取 `core-access.log` 缺失记 `unknown`）、重启恢复（端口立即可重绑、无残留写线程、inner 端口映射复用）。
- TUN 与策略路由归 PC-19b。
- 无桌面 Linux 取证 systemd 启停/重启/崩溃恢复、`0700/0600`、非 root 拒绝、socket UID 校验、日志目录 ACL、依赖树无 Tauri/WebKitGTK；桌面 Linux 另取证与登录会话共存、瘦客户端连同一数据根、关窗不断流、无 GUI 确认后端行为。

## 4. 逐文件拟改白名单

| 路径 | 拟改 | 冲突卡 |
|---|---|---|
| `services/linux/**`（新建） | unit、账户/目录安装脚本、只读说明 | PC-10 另建 `services/windows` |
| `crates/daemon-server/src/main.rs` | 扩端口/监听参数，保留既有拒绝语义 | PC-10、PC-20 |
| `crates/daemon-server/src/usage.txt` | 同步 CLI 与 Linux 边界 | PC-10 |
| `crates/daemon-server/src/service.rs` | 仅 Linux `cfg` 块装配与端口注入，不改停机顺序与 deadline | **PC-10、PC-20 三方共享** |
| `crates/daemon-server/src/linux_runtime.rs` | 必要时补只读接线，不改 ABI 常量与结构体布局 | 无并行 |
| `crates/daemon-server/src/storage.rs` | 只读复用，**默认零改** | PC-10（另文件） |
| `crates/runtime-host/**` | **申请零改**；如需 Linux 数据面开口另走宿主所有者审批 | PC-20、PC-21b |
| `tools/build-linux` | 打包/校验 `services/linux` 产物与 daemon 二进制 | PC-17/18b 遗留 |
| `tools/check-all`、`tools/check-all.ps1` | 增 Linux 服务产物离线校验 | PC-00b-gate1、PC-10 |
| `docs/BUILD.md`、`docs/02`（仅状态列）、`docs/03` | 口径与状态同步 | PC-10、PC-20 分段 |
| `Cargo.toml` / `Cargo.lock` | **申请零新增外部包** | PC-20（HTTP/WS 选型） |

- 复用入口：`run_local_with_options`、`WriterGuard::acquire`、`open_daemon`、`ConnectionRelay::{new,sync,stop,shutdown}`、`HostPaths`、`LocalIpc`/`Listener`、`generate_ticket`、`load_verified_bridge`；不复制 `open_windows`。
- 顺序：PC-19a 先落 Linux 最小增量并限定 `cfg(target_os="linux")`，PC-10/PC-20 在其上 rebase；共享文档按段分写、禁整文件重排。PC-19a 不碰 `gateway.rs`、`contract.rs`、`storage/windows.rs`、`ipc/windows.rs`、`runtime-host/src/windows.rs`。

## 5. 验收矩阵与本轮环境

- **WSL 可做**：编译/单测/`build-linux`/`daemon-server` 生命周期与锁/IPC 用例；`/mnt/c` 9p 下 `secure-store` 权限用例必失败，须在 WSL 原生盘副本跑。
- **原生 Linux 才可验**：systemd 启停/重启/崩溃恢复、账户与 `0700/0600` 实际边界、socket UID 校验、真实 SOCKS5/HTTP 转发与重启恢复、日志目录 ACL。
- **需人类签收/授权**：建 `pcryoxy` 账户、安装/启用/启停 unit、任何 `chown/chmod`、WSL 发行版启动与 systemd 启用、桌面 Linux 人工点验。
- **本轮实际环境**：Windows + Git Bash。`wsl.exe -l -v` 实查存在 `Ubuntu-24.04`（**Stopped**，WSL2），未启动、未在 WSL 内执行任何命令；设备档案 2026-11-12 记「沙箱把 `wsl.exe` 列入黑名单」与本次实查不符，以本次为准待人类确认。**本机无原生 Linux**，systemd 与 L-HW 全部未验证。

## 6. 依赖与权限申请

1. 授权创建专用非特权系统账户与数据根（含 `0700/0600` 归属）。
2. 授权安装、启用、启停、重启 systemd unit 及崩溃注入实测。
3. 授权启动 WSL 发行版并在 WSL 原生盘建测试副本（不建工作区第二份副本）。
4. 若需 Linux 真实数据面而非夹具，须先裁定数据面来源并另走宿主所有者审批。
5. 确认本会话可否使用 `wsl.exe`（与设备档案冲突）。

## 7. 复现命令

```sh
bash ~/.agent-shared/env/startup-check.sh --project pCryoxy
git -C ~/source/pCryoxy ls-remote origin refs/heads/main
git -C ~/source/pCryoxy rev-parse 'origin/main^{tree}'
grep -n "PC-19a" ~/.agent-shared/memory/projects/pCryoxy.md
cat ~/.agent-shared/memory/suspended.md
git -C ~/source/pCryoxy show origin/main:docs/02-任务卡总表.md | sed -n '98,101p'
```

## 8. 未验证项

任何 Rust 编译/单测/Clippy/`build-linux`/`check-all`（本轮零编码零构建）；systemd 全部行为与权限实际边界；真实 SOCKS5/HTTP 转发与重启恢复；WSL 内可执行性与 systemd 可用性；Linux 真实数据面可行性；`wsl.exe` 沙箱策略现状。

逐条取证见 [PC-19a 前置申请详证](notes/2026-12-10-pCryoxy-PC19a前置申请详证-zhn-tbxg2iah-win.md)。
