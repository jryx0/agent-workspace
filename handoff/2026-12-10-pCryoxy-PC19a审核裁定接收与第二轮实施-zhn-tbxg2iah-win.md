---
project: pCryoxy
card: PC-19a
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
date: 2026-12-10
status: implementing
---

# PC-19a 审核裁定接收与第二轮实施

承接 [首轮实施与 E3 验证](2026-12-10-pCryoxy-PC19a认领后首轮实施与E3验证-zhn-tbxg2iah-win.md)。
审核方结论：**首轮实施可继续，暂不批准合入**；以下为设计与流程裁定。

## 1. 裁定接收

| 项 | 裁定 | 本轮处置 |
|---|---|---|
| A1 | 设计有条件通过 | 已补「启动前置条件」与「IPC 访问边界」两节；`MemoryDenyWriteExecute` / `RestrictNamespaces` 标为待真机验证；停机验收改为要求实测 SIGTERM 与 cgroup 走完逆序清理 |
| A2 | 按送审描述通过 | README 已保留两次 verify 原始退出码（原始 **1** / 合成 **0**）、systemd 版本 `255 (255.4-1ubuntu8.18)`、stub 替换范围（`ExecStart`/`User`/`Group`/`ReadWritePaths` 共 4 项） |
| A3 | 按申报范围通过，待 diff 核验 | E1/E2/E4/E5 继续暂缓 |
| A4 | 按申报处理通过 | 共享仓若存在他人未提交改动，仍跳过 `pull --rebase` 并报告 |
| A5 | **不接受**非排他 fd 替代 | 见 §4 |

## 2. C1 = 改名并附条件采纳

对 [共用入口协调提案](2026-12-10-pCryoxy-PC19a与PC10共用入口协调提案-zhn-tbxg2iah-win.md) 的修订：

- `platform.rs` 由 **PC-10** 负责；Linux 实现由 **PC-19a** 填充。
- Linux 的 systemd 入口改名为 **`platform::linux::run_systemd_service`**（不再与
  `service.rs::run_service_with_options` 重名）。
- 错误码占位**可以提交**，但须满足回归条件：

> **PC-10 骨架合入的回归条件**：骨架单独合入时，**现有 Linux 前台 daemon 入口必须继续可用**。
> 只有在**明确请求尚未实现的 systemd 模式**时，才可返回 `IncompatibleVersion`；
> 不得让常规前台启动路径因占位实现而失败。

- 共用入口的签名由**两方一次确认**，避免二次改名。

## 3. C2 = 暂缓新安装 → 已核对，**无需安装**

按裁定要求核对 PC-13a 做 WSL 验证时的工具链是否可复用。结论：**既非未安装，也非另一发行版/用户，而是当前 PATH 不可见。**

| 项 | 实测 |
|---|---|
| 发行版 | `Ubuntu 24.04.4 LTS`，kernel `6.18.33.2-microsoft-standard-WSL2` |
| 身份 | `uid=1000(zhn_x)` |
| `cargo` | `1.100.0 (3acc79c0c 2026-11-05)` @ `~/.cargo/bin/cargo` |
| `rustc` | `1.100.0 (0ef1bc386 2026-11-09)` @ `~/.cargo/bin/rustc` |
| `rustup` | `1.29.3`，toolchain `1.100.0-x86_64-unknown-linux-gnu`（active, default） |
| 已装 target | `x86_64-unknown-linux-gnu`、`x86_64-pc-windows-msvc`、`aarch64-linux-android`、`x86_64-linux-android` |
| 项目 pin | `rust-toolchain.toml` channel = `1.100.0`，components `rustfmt`/`clippy` —— **与已装工具链一致** |
| `cc` / `gcc` | `~/.local/bin/{cc,gcc}` → 符号链接 `~/zigcc/cc` → `zig 0.16.0 cc`（clang 21.1.0），实际位于 `/mnt/c/Users/Zhn_X/.agent-tools/runtimes/copilot/linux-x86_64-gnu/zig-0.16.0/zig` |
| `clang` | 未单独提供（由 zig cc 承担） |
| `sha256sum` / `git` | 9.4 / 2.43.0 |
| Geo 缓存 | `~/.agent-tools/cache/pCryoxy/geo-20261129235146` 存在 |

**根因**：WSL 内 `PATH` 被 Windows 侧条目（`/mnt/c/...`）占据，`~/.cargo/bin` 与 `~/.local/bin` 未进入 PATH。

**调用方式**（不安装、不改系统配置）：

```sh
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
```

**结论：当前 E3 不包含安装授权，本轮也无需安装。** 编译与夹具验证可在显式设置 PATH 后开展。

## 4. A5 = 锁流程纠正

**裁定**：不接受非排他的文件描述符替代；必须由持锁协调进程在 Git 操作全程保有排他句柄，子命令结束后再释放。

**本轮已纠正**：

- 全部 Git 写操作改由 **PowerShell 持 `FileShare.None` 排他句柄**执行，
  `git add` / `commit` / `push` 作为子命令在持锁进程内运行，结束后释放。
- `env/proxy-check.sh`（只读预检）在**锁外**先行执行，退出 0。
- **偏差如实记录**：因 PowerShell 工具禁止启动 bash，无法在持锁进程内调用 `env/git-sync.sh` 本身；
  本轮以「锁外只读 proxy-check + 锁内等价双推（`push origin --all/--tags` → `push backup --all/--tags`）」替代。
  该偏差与 `300e88b` 的既有补记（前置申请提交时未取锁）一并留痕。
- 先前两轮使用 Git Bash fd 占用的做法**不构成排他**，已停止使用。

## 5. C3 = 现在起草（已完成）

新增 `docs/PC19a-Linux数据面最小方案与白名单.md`（分支提交 `92f3cb9`），内容：

- 现状缺口（`recovery.rs:277-281` 平台门、`host.rs::sync_connection_relay` 的 `status != Ready` 门、
  `core_inbound_configuration` / `relay_bindings` / `set_labels` 均为 `pub(crate)`）
- **R1**：仅驱动 relay，`runtime-host` 零改，**不满足结卡条件**（无核即无 inner 后端）
- **R2**：为 Linux 开放核路径，满足结卡条件，改动面覆盖宿主核心路径，**须宿主所有者裁定**
- 逐文件白名单、复用入口、真实转发验收、失败恢复、对 Windows 影响、待裁定 5 项

**宿主所有者批复前，`crates/runtime-host/**` 继续零改动。**

## 6. 分支状态

分支 `agent/workbuddy/pc19a` **已推送 origin**（供审核方读取）：

| 提交 | 内容 |
|---|---|
| `310f896` | `services/linux/` 新增 unit / sysusers / tmpfiles / README |
| `227d1b4` | README 记录 E3 验证结果 |
| `92f3cb9` | 按 A1/A2 补 README 边界与 verify 证据；起草 C3 数据面方案 |

基座 `48ed4d0`。Gitee 项目 `main` 仍在 `48ed4d0`，**未合入**。

## 7. 仍暂缓

E1（系统账户）、E2（systemd 安装/启停）、E4（权限变更）、E5（人工点验）；
`runtime-host/**` 改动（B1=A2 待宿主所有者批复）。
