---
project: pCryoxy
card: PC-19a
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
date: 2026-12-10
status: implementing
---

# PC-19a 认领后首轮实施与 E3 验证

承接 [认领与批复接收](2026-12-10-pCryoxy-PC19a认领与批复接收-zhn-tbxg2iah-win.md) 与
[与 PC-10 共用入口协调提案](2026-12-10-pCryoxy-PC19a与PC10共用入口协调提案-zhn-tbxg2iah-win.md)。

## 1. 分支状态

- 分支 `agent/workbuddy/pc19a`，worktree `~/source/pCryoxy.wt/workbuddy-pc19a`，基座 `48ed4d0`。
- 提交：
  - `310f896` — `feat(pc19a): add services/linux systemd unit, sysusers, tmpfiles and README`
  - `227d1b4` — `docs(pc19a): record E3 unit verification result in services/linux README`
- **未推送**（等待 E3 完整验证与审核方合入）。
- 未改动 `service.rs` / `main.rs` / `lib.rs` / `runtime-host/**` / `Cargo.toml` / `Cargo.lock`。

## 2. 已落盘产物（PC-19a 独占目录）

| 文件 | 内容 |
|---|---|
| `services/linux/pcryoxy-daemon.service` | `User=pcryoxy`、`KillSignal=SIGTERM`、`TimeoutStopSec=20s`、`Restart=on-failure`、最小权限加固 |
| `services/linux/pcryoxy.sysusers` | 专用非特权账户声明（**未应用**，E1 暂缓） |
| `services/linux/pcryoxy.tmpfiles` | 数据根 `0700` 声明（**未应用**，E1/E4 暂缓） |
| `services/linux/README.md` | 目录布局、权限边界、运行文件生命周期、验证状态 |

全部为产物：**未安装、未启用、未启停**。

## 3. E3 验证结果（授权范围内）

环境：WSL `Ubuntu-24.04`，kernel `6.18.33.2-microsoft-standard-WSL2`，**systemd 255，PID 1 = systemd**，
当前身份 `uid=1000(zhn_x)`。一次性副本位于 WSL 原生盘 `~/pc19a-verify`，**未建第二份 Git 工作区**。

| 项 | 结果 |
|---|---|
| 文件行尾 | 纯 LF；仓库内模式 `100644`（WSL 侧 `0755` 为 `/mnt/c` 9p 挂载映射，非产物问题） |
| `systemd-analyze verify`（原始 unit） | 唯一报错 `Command /usr/local/lib/pcryoxy/pcryoxy-daemon is not executable` —— 预期内，E2 暂缓 |
| `systemd-analyze verify`（合成 stub） | **退出 0** |
| `pcryoxy` 账户 | 不存在（预期，E1 暂缓） |
| `/usr/local/lib/pcryoxy/pcryoxy-daemon` | 不存在（预期，E2 暂缓） |
| 工具链 | `cargo` / `rustc` / `cc` **缺失**；`sha256sum`、`git` 存在 |

合成验证方式：以一次性 stub 替换 `ExecStart`、以当前非特权用户替换 `User`/`Group`、
以一次性目录替换 `ReadWritePaths`，其余指令原样保留。验证通过的指令集包括
`Type`、`KillSignal`、`KillMode`、`TimeoutStopSec`、`Restart`、`RestartSec`、
`NoNewPrivileges`、`PrivateTmp`、`ProtectSystem=strict`、`ProtectHome`、`ReadWritePaths`、
`ProtectKernelTunables`、`ProtectKernelModules`、`ProtectControlGroups`、
`RestrictAddressFamilies`、`RestrictNamespaces`、`LockPersonality`、`MemoryDenyWriteExecute`。

**证据性质：unit 语法与指令集校验，非运行时验证。** 启停、重启、崩溃恢复、权限边界、
真实转发均未验证。

## 4. 阻塞项与申请

### 4.1 工具链缺失（需授权）

WSL 内无 `cargo` / `rustc` / `cc`，导致以下工作**无法开展**：

- `tools/build-linux`（脚本自身即要求 `cc` 与 `sha256sum`）
- `daemon-server` 编译与单测
- 回环夹具验证（服务生命周期、监听范围、重启恢复）

**申请**：授权在 WSL `Ubuntu-24.04` 内安装 Rust 工具链与 `cc`。
按 `R2`，依赖不得装入全局或用户级位置而绕过规范；本项属装依赖，按 T2 流程执行，
请明确允许的落盘位置（例如 WSL 内的一次性工具链目录或 `~/.agent-tools` 对应缓存）。
在获批前**不安装任何依赖**。

### 4.2 B1=A2 待办（下一步）

须向宿主所有者提交 Linux 真实数据面最小改动方案与逐文件白名单，说明：
复用入口、真实 SOCKS5/HTTP 验证方式、对 Windows 的影响。
**审批前 `runtime-host/**` 零改动。**

## 5. 尚未执行（受批复约束）

- 系统账户创建、既有目录归属变更（E1/E4）
- systemd 安装、启用、启停、重启、崩溃注入（E2）
- 桌面 Linux 人工点验（E5）
- 任何 `runtime-host` 改动（B1=A2 待审批）
- `service.rs` / `main.rs` / `lib.rs` 改动（B2=C3 待 PC-10 会话与人类确认）
