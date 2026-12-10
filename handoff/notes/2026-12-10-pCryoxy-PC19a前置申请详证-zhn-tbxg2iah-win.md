---
project: pCryoxy
card: PC-19a
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: MiniMax-M4
date: 2026-12-10
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
---

# PC-19a 前置申请详证（只读取证，零编码）

> 全部结论来自对 `origin/main` `48ed4d0` 的只读核验。凡引用工作树文件处，已确认 `crates/daemon-server/` 在工作树与 `origin/main` 之间零差异（`git diff --stat HEAD origin/main -- crates/daemon-server/` 为空）；`runtime-host` 相关结论改用 `git show origin/main:<path>` 复核。

## A. 基座与防撞核验

| 项 | 命令 | 结果 |
|---|---|---|
| 远端 main | `git ls-remote origin refs/heads/main` | `48ed4d081bc85d4fad689adf0be4d3f709cb5d55` |
| 本地 main | `git rev-parse main origin/main` | 两者均 `48ed4d0`，无落后 |
| 树 | `git rev-parse 'origin/main^{tree}'` | `02569fa60624376885e57ec0b5f0ace56f431ec5` |
| 远端分支 | `git ls-remote origin` | 无 `pc19*`/`pc20*`/`pc10*`；仅 `agent/workbuddy/pc13a-fix1` 等既有分支 |
| 项目记忆 | `grep -n "PC-19a" memory/projects/pCryoxy.md` | 仅 623、675 两行，均为「前置已满足」「尚未完成」旁述，无认领行 |
| 挂起表 | `cat memory/suspended.md` | 2 项 active，均 `prnmgt`（`S2`、`S3`），pCryoxy 0 项 |
| 卡面 | `git show origin/main:docs/02-任务卡总表.md` 行 99 | `PC-19a` 依赖 `PC-18b`、状态 **todo** |
| 依赖 | 同上 行 97 | `PC-18b` **done**（`659839e` 已入 main），前置满足 |
| 主工作树 | `git rev-parse --abbrev-ref HEAD` / `git status --porcelain` | `agent/antigravity/pc18b-fix1`，工作区 0 改动（不碰） |
| 共享仓 | `startup-check.sh` + `git pull --rebase origin main` | `clean` / `Already up to date`（`692529b`），无 `.compact-lock` |

## B. 账户与目录边界（逐条对应实现）

1. **非 root 硬门**：`crates/daemon-server/src/storage.rs:103-108` `open_root` 首行 `if uid == 0 { return Err(PermissionDenied) }`；`crates/secure-store/src/linux.rs:44-52` `check_directory` 对 private 目录要求 `uid == 运行 UID && mode & 0o777 == 0o700`，非 private 要求 `(uid != 0 && uid != self) → 拒` 且 `mode & 0o022 != 0 → 拒`；`linux_runtime.rs:264-268` `ensure_private_dir` 同样 `uid == 0 → PermissionDenied`。
2. **数据根祖先链**：`storage.rs:109-118` 逐级 `symlink_metadata`，要求 `is_dir && !is_link && (uid==0 || uid==self) && mode & 0o022 == 0`，否则 `PermissionDenied`；根自身 `storage.rs:124-127` 要求 `is_dir && !is_link && uid == self && mode & 0o777 == 0o700`，随后 `canonicalize`。
3. **锁文件**：`storage.rs:37-65` 先 `symlink_metadata` 拒绝链接与非普通文件，再以 `create(true).truncate(false).read(true).write(true).mode(0o600).custom_flags(O_NOFOLLOW|O_NONBLOCK)` 打开，复核 `is_link || !is_file || !private_file`（`uid==self && mode&0o777==0o600 && nlink==1`）；`try_lock` 后 `verify_linux_lock_identity`（`storage.rs:150-164`）复核 `(st_dev, st_ino, nlink==1)`。
4. **Linux 锁边界（人类裁定方案 A）**：`storage.rs:143-149` 注释已写明 POSIX `unlink` 受父目录写权限控制，同 UID 持锁期主动删除 `.writer.lock` 不在抵御范围；实现自身永不删除锁文件、不按 PID 抢占。
5. **凭据库**：`secure-store/src/linux.rs:125-150` `file()` 以 `openat(O_NOFOLLOW|O_CLOEXEC, 0o600)` 打开，复核 `is_file && uid==self && mode&0o777==0o600 && nlink==1`；`initialize` 走 private 目录（`0700`），`open` 走非 private 校验。
6. **IPC**：`ipc/unix.rs:31-70` `Listener::bind` 要求父目录 `is_dir && uid==self && mode&0o777==0o700`；对已存在路径，仅当「是 socket 且 `uid == self`」且 `connect` 返回 `ConnectionRefused` 时才 `remove_file` 重建，其余一律 `PermissionDenied`；绑定后 `set_permissions(0o600)`，失败即 `release()` 并报错。`release()`（`ipc/unix.rs:83-95`）先 `drop(listener)`，再复核 `is_socket && (dev,ino) == 记录值` 才 `remove_file`。
7. **对端身份**：`ipc/unix.rs:19-25` `evidence()` 取 `stream.peer_cred()` 的 UID 构造 `TransportEvidence(Peer::Unix(uid))`；`gateway.rs:55-75` `LocalAuth::authenticate` 要求 `evidence.0 == self.peer`，`authorize` 再次比对并 `context.validate()`（TTL + 撤销位）。
8. **桥 socket**：`linux_runtime.rs:505-530` 在 `<data_root>/b` 下 `ensure_private_dir`，再随机 4 字节 hex 建 `<b>/<8hex>`（同样 `0700`），socket 路径 `<b>/<8hex>/s`，长度 >104 或含 NUL 即失败并回滚；`start` 失败与 `close_inner` 均 `remove_dir(socket_parent)` + `remove_dir(bridge_base)`。票据 `generate_ticket`（`linux_runtime.rs:243-252`）为 32 字节随机 → base64url（43 字符），向 ABI 只传 SHA-256 verifier。
9. **状态目录布局**（`persistence.rs` `HostPaths`）：`root`、`root/vault`、`root/snapshots/<revision:020>.snapshot`、`root/import-tickets`、`root/logs`；指针 `state.pointer.json` + 临时 `state.pointer.pending`（`write_pointer` 写临时 → `sync_all` → `rename` → `sync_directory`）。`open_daemon`（`recovery.rs:291-302`）对 `state.pointer.json`、`state.pointer.pending`、`vault`、`snapshots`、`logs`、`import-tickets` 逐个 `check_storage_entry`，拒绝符号链接与非普通文件，Linux 下文件 `nlink != 1` 亦拒。

## C. 启动参数与入口

- `main.rs:56-109` `parse_args`：仅识别 `--help`、`--data-dir`（必填，重复或空值即 `InvalidInput`）、`--core-dir`；未知参数一律 `InvalidInput`；构造 `DaemonOptions { paths, core_dir, socks_port: None, probe_port: None, proxy_enabled: None }`。
- `main.rs:111-126` `run`：解析参数 → `install_signal_handler` → `tokio::runtime::Builder::new_current_thread().enable_all()` → `run_local_with_options(options, async { while !STOP { sleep(25ms) } })`。
- `main.rs:14-33` Linux 信号：`sigaction` 注册 `SIGINT`/`SIGTERM`，handler 仅 `STOP.store(true, Relaxed)`（无分配、无锁）。
- `service.rs:331-337` `run_local_with_options` → `LocalAuth::new(local_peer()?)` → `run_local_with_options_and_auth`。
- `service.rs:344-358`：`resolve_core_path` 在 `!cfg!(windows)` 且给了 `--core-dir` 时返回 `IncompatibleVersion`；`HostConfig::windows(...)` 构造（`connection_relay: true`），`proxy_enabled = options.proxy_enabled.unwrap_or(has_core)`；非 Windows 分支固定用 `NoPlatformProxy` + `NoConfirmation`（`service.rs:391-399`）。
- `usage.txt` 现有声明：「Linux requires a non-root identity and a 0700 data root」「Without `--core-dir` (or on Linux), the data plane remains stopped/planned」「Linux: `<data-root>/control.sock` (0600, same effective UID)」。

## D. 逆序停机与对账

`service.rs:444-600` `run_assembly_with_options` 的实际顺序：

1. `HostAssembly { host, writer, relay }` 解构；`gateway = Arc::new(host)` 并写入 `gateway_slot`。
2. `started`：`platform.start` → `session.recover_owned` → `registry.start(...)`（模块按注册顺序启动，失败即返回）。
3. `result.is_ok()` 时：若有核，起两个后台循环（2 s 流量/探测节拍、2 s 订阅节拍）；再 `race(shutdown, race(failed, pump))`。
4. `deadline = Instant::now() + STOP_TIMEOUT`（`STOP_TIMEOUT = 8 s`，`service.rs:26`）——**单一绝对 deadline，全程不重置**。
5. `stop_transports(&mut active, deadline, &mut result)`（`service.rs:246-257`）：先对所有模块**逆序** `quiesce`，再 `while let Some(module) = active.pop()` 逐个 `stop`（即逆序停止）。
6. `loop_stop_tx.send_replace(true)` → `gateway.cancel_background_work()` → 逐个 `timeout_at(deadline, &mut handle)` join 后台循环，超时则 `abort()` + `record(DeadlineUnknown)`。
7. `gateway.drain_blocking_work(deadline)` → `gateway.stop_host()`（`HostAdapter::stop` → `HeadlessHost::stop_public`）→ `relay.shutdown(deadline)` → `platform_session.stop(deadline)` → `check_deadline(deadline)` → `drop(gateway)` → `drop(writer)`。
8. `record()`（`service.rs:237-244`）只保留**第一个**错误码但继续尝试剩余清理，聚合后非零退出。

`relay.shutdown`（`origin/main` `relay.rs:1129-1156`）：`closing.send_replace(true)` → 取 `lifecycle` 锁 → `stop_listeners` → `take` 连接 `JoinSet` 逐个 `join_next` → `tail_stop` + join 归因线程 → `context.log.shutdown(deadline)`（drain/flush 唯一写线程）；连接或线程失败返回 `InternalError`，日志 OK 但超期返回 `DeadlineUnknown`。`Drop for ConnectionRelay` 只做 `closing` + `abort_all_listeners` + `tail_stop`，不 join。

崩溃/异常退出后的对账（`recovery.rs:304-336`）：

- `load_pointer` 有值 → 校验 snapshot 名与 `check_storage_entry`，`Backend::open(vault)`，再 `restore_state`；任何不一致 `DiskMemoryDiverged`。
- `load_pointer` 为 `None` → 读根目录，**只要存在非 `.writer.lock` 的条目即 `RepairRequired`**（不重新初始化、不覆盖原件）；仅空根（或只含锁文件）才 `initialize_paths` + `Backend::initialize`。
- `check_storage_entry`（`recovery.rs:358-381`）：拒绝符号链接与非「目录/普通文件」，Linux 下普通文件 `nlink != 1` 亦 `DiskMemoryDiverged`。

## E. Linux 数据面缺口（本卡最大风险）

- `recovery.rs:277-281`：`if with_core { if !cfg!(windows) { return Err(IncompatibleVersion) } ... }` —— Linux 上只要 `core_path` 非空即失败。
- `service.rs:271-273`：`resolve_core_path` 对 `!cfg!(windows)` 返回 `IncompatibleVersion`。
- `recovery.rs:180-190`（无核分支）：`config.proxy_enabled = false`、`config.core_path.clear()`、`inbounds = Vec::new()`，但仍 `ConnectionRelay::new(Some(logs_dir))`。
- `host.rs:1205-1208` `enable_headless_mode` → `HostMode::DaemonNoCore` + `SupportStatus::Planned`。
- `origin/main` `host.rs:1264-1271` `sync_connection_relay`：`status != Ready` 时**只** `relay.stop()` 并清 `relay_failed`，不调用 `relay.sync`。
- 结论：Linux daemon 当前**不绑定任何用户可见监听**，本地 SOCKS5/HTTP 无现成数据面。`relay_bindings`（`relay.rs:1167-1212`）在 `allow_lan=false` 时只给 `127.0.0.1:primary_port`，`secondary_enabled` 加 `127.0.0.1:secondary_port`，`lan_port_enabled` 才加 `0.0.0.0:lan_port`；`relay.sync`（`relay.rs:1031-1115`）会先 abort 并 `await` 退役监听再重绑，`bind_listener` 重试 5 次（间隔 20 ms）。
- 因此本卡验证方案采用**受控夹具核**（loopback 受控进程充当 inner 端口后端），不接真核、不装服务；如需真实数据面，须先裁定来源（`linux_runtime` ABI v2 路径当前只被 `tests/linux_abi_smoke.rs` 引用，`service.rs` 未接线）并另走宿主所有者审批。

## F. 门禁与打包现状

- `tools/build-linux`：`--locked --offline --release --target x86_64-unknown-linux-gnu`，构建 `core-ir/plugin-sdk/secure-store/protocol-parser/plugin-xray/engine-scheduler/core-updater/runtime-host/pcryoxy-daemon`，逐个校验产物存在，生成并 `sha256sum -c` `SHA256SUMS-pcryoxy-libraries`，再拷入 `dist/linux-<target>` 并暂存 Geo。缺工具/target 退出 10，编译失败 20，产物校验失败 30。脚本要求 `uname -s = Linux && uname -m = x86_64`。
- `tools/check-all`（POSIX）：前端依赖缺失即非零退出且不自行安装；`cargo fmt --check` → `clippy --workspace --exclude pcryoxy-app --all-targets --all-features --locked --offline -D warnings` → `protocol-parser` 边界 + `cargo test` → 生成物零漂移 → 前端构建 → `check-proto`（有 `PROTOC` 时）→ gitleaks → Linux x86_64 下追加 `tools/build-linux`。
- `tools/check-all.ps1`：Windows 侧 7 项，Rust 工具链取 `~/.agent-tools/runtimes/rust/{cargo,rustup}`，`RUSTUP_AUTO_INSTALL=0`。
- `Cargo.toml` workspace 成员已含 `crates/daemon-server`；`crates/daemon-server/Cargo.toml` 依赖全部为精确锁定版本（`getrandom =0.4.3`、`serde =1.0.229`、`serde_json =1.0.154`、`sha2 =0.10.9`、`tokio =1.54.1`、`zeroize =1.8.2`，Linux 额外 `libc =0.2.191`），**本卡申请零新增外部包**。
- `origin/main` 已含 PC-21a 三槽日志（`crates/runtime-host/src/log_store.rs`，`pub(crate)`，`LogStore::for_directory / prepare / append_runtime / append_access / sync_access`），`relay.rs` 已改用 `LogStore`；`daemon-server` 未直接引用 `log_store`（保持 crate 内私有）。服务形态日志目录注入归 PC-10/19a（ADR-03）。

## G. 与 PC-10 / PC-20 的共享面

| 文件 | PC-19a 拟动 | PC-10 | PC-20 |
|---|---|---|---|
| `crates/daemon-server/src/service.rs` | 仅 Linux `cfg` 块装配/端口注入 | SCM stop/shutdown 映射统一停机流程 | 注册可选 HTTP+WS 模块 |
| `crates/daemon-server/src/main.rs` | 扩端口/监听参数 | 服务入口 | Web 监听参数 |
| `crates/daemon-server/src/usage.txt` | 同步 CLI | 同步 | 同步 |
| `crates/daemon-server/src/gateway.rs` | **不动** | 会话代理 IPC | 鉴权/确认归属 |
| `crates/daemon-server/src/contract.rs` | **不动** | — | `WebConfirmationAuthority` 等 |
| `crates/daemon-server/src/storage/windows.rs`、`ipc/windows.rs` | **不动** | 服务 SID ACL、主密钥迁移 | — |
| `crates/runtime-host/src/windows.rs`、`system_proxy.rs` | **不动** | Session Agent / HKCU | — |
| `crates/runtime-host/**`（其余） | **申请零改** | — | 真实命令处理器对接 |
| `services/linux/**` | 新建 | 另建 `services/windows`（目录级不冲突） | — |
| `tools/build-linux`、`tools/check-all*` | 增 Linux 服务产物校验 | Windows 侧 | — |
| `docs/BUILD.md`、`docs/02`、`docs/03` | 分段 | 分段 | 分段 |

处理顺序建议：PC-19a 先落 Linux 最小增量并把改动限定在 `cfg(target_os = "linux")` 块内，不改 `run_assembly_with_options` 的停机顺序与 `STOP_TIMEOUT`；PC-10/PC-20 在其上 rebase。共享文档按段分写，禁止整文件重排（`S7.2d` 最小改动）。

## H. 环境实查

- `wsl.exe -l -v`：`Ubuntu-24.04`，`Stopped`，WSL2。**未启动、未在 WSL 内执行任何命令**。
- `~/.wslconfig`：`[wsl2] networkingMode=bridged`、`vmSwitch=Default Switch`（无 `systemd=true` 段，未确认发行版内 `/etc/wsl.conf`）。
- 设备档案 `memory/devices/zhn-tbxg2iah-win.md:5` 记「当前 WorkBuddy 会话沙箱把 `wsl.exe` 列入程序黑名单（2026-11-12 实测被拦截）」，与本次 `wsl.exe -l -v` 成功返回不符；以本次实查为准，冲突留待人类确认。
- 设备端口段：`workbuddy = 9300-9399`（`trae 9200-9299`、`antigravity 9400-9499`）；`9101/9102` 保留给 MCP。
- 本机无原生 Linux 主机；systemd 行为与 L-HW 全部未验证。
- 历史环境坑（PC-13a 记录）：`/mnt/c` 9p 挂载目录恒 `0o777`，`chmod` 无效，`secure-store` 的 `check_directory`（要求祖先 `mode & 0o022 == 0`）必失败；WSL 实测须在原生盘副本跑，且 `rsync -a` 会带 `0o777` 需先 `find chmod` 规范化，同时须按 `git ls-files -s` 还原 `tools/build-linux` 的 `100755` 可执行位。

## I. 本轮未执行清单

未编码、未建分支/worktree、未跑任何编译/单测/Clippy/门禁、未安装或启停任何服务、未创建账户、未改权限、未启动 WSL、未写项目仓任何文件。仅在 `~/.agent-shared` 新增本详证与主交接，并追加项目记忆认领行。
