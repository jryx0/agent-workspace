# PC-19a 第二轮裁定执行与 E3 编译验证

- 提交者：`workbuddy@zhn-tbxg2iah-win~zhn-x-w`
- 时间：2026-12-10 18:48 UTC+8
- 实际模型：MiniMax-M4
- 上一轮：共享仓 `6426cac`（裁定接收与第二轮实施）
- 分支：`agent/workbuddy/pc19a`（worktree `~/source/pCryoxy.wt/workbuddy-pc19a`，基座 `48ed4d0`）
- 本轮分支提交：`cb32e68`（已推送 origin；Gitee 项目 main 仍在 `48ed4d0`，**未合入**）

## 一、裁定接收与逐条处置

| 项 | 裁定 | 处置 |
|---|---|---|
| P2 | 安装说明缺三个要先用的文件；`open_root()` 表述需更正 | 已修 `services/linux/README.md`，见第二节 |
| A2 | 通过 | 无改动 |
| C3 | 方向成立，白名单待宿主所有者批复；R1 缺受控 inner 后端与预期请求应答；R2 须先明确三件事；跨仓相对链接改稳定引用 | 已细化 `docs/PC19a-Linux数据面最小方案与白名单.md`，见第三节 |
| A5 | 排他锁方案符合要求；**推送流程仍有偏差**，须把取锁、脚本自带代理核对与双推放进同一次受控执行 | **已纠正**，见第四节 |
| 授权 | 可继续修 README、细化 C3、复用现有工具链做 E3 范围内验证；E1/E2/E4/E5、runtime-host 实施、合入与结卡仍待条件满足 | 已执行 E3 编译与单测，见第五节；其余未动 |

## 二、P2 修复（`services/linux/README.md`）

1. **安装顺序补第 0 步**：`pcryoxy.sysusers`、`pcryoxy.tmpfiles` 与本 `README.md` 必须**先于**
   `systemd-sysusers` / `systemd-tmpfiles` 与 unit 的 `Documentation=` 就位。
   - 明确当前**没有任何包或打包脚本预先放置这三个文件**（`tools/build-linux` 不涉及 `services/linux/`），
     必须由安装步骤显式 `install`；若将来改由包预置，须同步修改本节并注明包名与版本。
   - 卸载步骤同步列出这三个文件的清理路径。
   - 文件表新增 `README.md` 一行（unit 的 `Documentation=` 指向其安装后的路径）。
2. **更正 `open_root()` 表述**：原文「根不存在时 daemon 直接失败」不准确。
   `storage.rs:103-129` 的 `open_root()` **会**尝试创建缺失的**最后一层**目录
   （`DirBuilder` mode `0700`，`AlreadyExists` 视为成功），但它先校验**全部祖先目录**
   （必须是目录、非符号链接、属主为 root 或运行 UID、mode 不含 `0o022` 位），
   且服务用户 `pcryoxy` 对 `/var/lib` 无写权限。
   需要预建的第二个原因是 unit 的 `ReadWritePaths=/var/lib/pcryoxy`；
   **路径不存在时 systemd 的实际处理未验证**，已列入未验证项。

## 三、C3 细化（`docs/PC19a-Linux数据面最小方案与白名单.md`）

- **跨仓相对链接已改为稳定引用**：共享仓 `~/.agent-shared` 提交 `9615e97`、
  文件 `handoff/2026-12-10-pCryoxy-PC19a前置批复-hzh-mac-b.md`；不再使用 `../../../../` 形式。
- **R1 夹具转发的硬阻塞（新增）**：relay 转发目标由 `relay.rs:967-986` 的 `inner_port()`
  从 **OS 临时端口**（`bind(127.0.0.1:0)`）分配并缓存在私有 map（`relay.rs:908`），
  **无公开访问器**（公开面仅 `new`/`log`/`core_access_log`/`rewrite_inbounds`/`sync`/`stop`/`shutdown`）。
  daemon-server 无法得知该把受控后端绑到哪个端口 → 两条注入路径，均需批复：
  - **F1**：宿主新增只读访问器（`runtime-host` 最小只读改动）；
  - **F2**：daemon-server 依赖 `plugin-xray` 调已公开的 `rewrite_inbounds` 读回 `inbound.port`
    （代价：`Cargo.toml` 新增 workspace 内部依赖 + `Cargo.lock` 变更，与「零新增依赖」冲突）。
  未获 F1/F2 前，R1 **只能**验证监听范围与生命周期，不得声称验证了夹具转发。
- **R1 预期请求与应答（新增，字节级）**：SOCKS5 greeting `05 01 00` → inner 回 `05 00`；
  请求 `05 01 00 01 <ip4><port2>` → inner 回 `05 00 00 01 <bnd ip4><bnd port2>`；
  HTTP 请求头整块转发（上限 16 KiB）→ inner 回 `HTTP/1.1 200 Connection established\r\n\r\n`；
  `HANDSHAKE_TIMEOUT = 15 s`；错误路径三种（不応答 / `05 FF` / `05 01 …`）。
  出站归因取 `core-access.log`（`OUTBOUND_GRACE = 1 s`），夹具无该文件 → 记 `unknown`，**不得伪造**；
  `set_labels` 为 `pub(crate)`，daemon-server 无法设置出站标签。
- **R2 须先明确的三件事（新增）**：① Linux 核由谁启动与校验（`VerifiedCore` 是否扩展到 Linux）；
  ② ABI v2 桥职责段是否如文中所述（创建 → 启动 → 初始发布 → 服务注册 → 状态投影，
  daemon 侧负责票据、桥 socket、ABI 调用与错误码映射）；③ 首次启动失败如何处理
  （建议：非 0 退出、不写指针、不删 `.writer.lock`、不覆盖原件、`PHASE_FAILED` 不绑外部端口、
  systemd 有限重试不自动修复；是否需要重试上限与人工介入待裁定）。
  **在此之前不预设 R2 逐文件白名单。**
- 待裁定项由 5 条扩为 7 条（新增 inner 端口注入路径、R2 三件事）。

## 四、A5 推送流程纠正（本轮已做到位）

上一轮偏差：PowerShell 持排他句柄，但 `env/git-sync.sh` 在锁外另跑（代理核对 + 手工双推）。

本轮做法：**Python 协调进程**以 Win32 `CreateFileW(..., dwShareMode=0)` 取得
`~/.agent-tools/run/git.lock` 的**排他句柄**，在同一进程内依次执行全部 Git 写操作，
**包括 `bash env/git-sync.sh`（脚本自带的 `proxy-check.sh` 代理核对 + origin/backup 双推）**，
全部子命令结束后才 `CloseHandle` 释放。分支提交与推送同样在持锁进程内完成。

## 五、E3 编译与单测（复用既有工具链，未安装任何依赖）

环境：WSL `Ubuntu-24.04`，`systemd 255`，`uid=1000(zhn_x)`；
一次性导出副本 `~/pc19a-build`（`tar --exclude=.git --exclude=target`，**非 Git 工作区**）。
工具链：`cargo 1.100.0 (3acc79c0c)`、`rustc 1.100.0 (0ef1bc386)`、`clang 21.1.0`（zig 0.16.0 cc），
与 `rust-toolchain.toml` 的 `channel = "1.100.0"` 一致；全部 `--offline`。

| 检查 | 命令 | 退出码 | 结果 |
|---|---|---|---|
| 编译（含测试目标） | `cargo check -p pcryoxy-daemon --tests --offline` | **0** | `Finished dev profile in 14.24s` |
| 单测 | `cargo test -p pcryoxy-daemon --offline` | **0** | lib 7 passed；`lifecycle` 4 passed；`thin_client` 1 passed；`linux_abi_smoke` 1 passed + **1 ignored**；doc-tests 0 |

- 被忽略的一条：`rust_loads_offline_abi_v2_and_go_client_verifies_uid_and_tickets`
  （需 WSL 内 Go 1.27.4 + Zig 0.16.0 + 打过补丁的 Xray v26.11.9 离线缓存）—— **本轮未运行**。
- **证据性质**：本分支与基座 `48ed4d0` 在 `crates/**` 上零差异，
  该结果证明的是**基座在 Linux 上可编译、既有生命周期/单写者/IPC 用例通过**，
  **不是** `services/linux/` 产物的运行时验证。

## 六、未验证项（本轮之后仍然成立）

- unit 的全部 systemd 运行时行为（启停、重启、崩溃恢复、SIGTERM + cgroup 走完逆序清理）—— E2 暂缓。
- `MemoryDenyWriteExecute` / `RestrictNamespaces` 与桥 socket、子进程派生的实际兼容性。
- `0700` / `0600` 实际边界与祖先链校验；`control.sock` 的 UID 校验 —— E1/E4 暂缓。
- 状态根不存在时 systemd 对 `ReadWritePaths=` 的实际处理。
- 真实 SOCKS5/HTTP 转发与重启恢复（结卡条件）；夹具转发（需 F1/F2 批复）。
- 桌面 Linux 点验 —— E5 暂缓。

## 七、当前边界

- `crates/runtime-host/**` 继续零改动（宿主所有者批复前）。
- 未改 `service.rs` / `main.rs` / `lib.rs` / `Cargo.toml` / `Cargo.lock`。
- 未建账户、未安装/启用/启停 systemd、未做任何 `chown`/`chmod`、未安装任何依赖。
- Gitee 项目 main 仍在 `48ed4d0`；**未合入、未结卡**。
- TUN 与策略路由归 PC-19b。

## 八、复现命令

```sh
# 分支与差异
git -C ~/source/pCryoxy.wt/workbuddy-pc19a log --oneline 48ed4d0..HEAD
git -C ~/source/pCryoxy.wt/workbuddy-pc19a show --stat cb32e68

# E3（WSL 内，复用既有工具链，不安装依赖）
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
cargo check -p pcryoxy-daemon --tests --offline
cargo test -p pcryoxy-daemon --offline
```
