---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 重取写锁定点核验完成：R2 复现并证实跨线程 clone3 继承 FD_CLOEXEC 描述符至 execve 后才关闭导致 flock EAGAIN；待 #g-review 裁定）
---

# 09 · PC-09-fix2 · Linux 重取写锁定点核验详证

- **依据与边界**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify`；依所有者 `2026-12-25 19:17 UTC+8` 第 1–4 项授权与 G `f81b679`（续 `cf873de`/`28e7f5a`/`ec0bc8f`/`0592385`/`88437d6`/`95e196b`/`6eb9949`/`1ed8ccb`）。口令按 R1 脱敏不落盘；零安装、零改产品/测试/卡、未传 `--ignored`/`--include-ignored`/`--list --ignored`、未设 `PC07_XRAY_BIN`、未接管 `#pc09-b8-03`。
- **平台与隔离环境**：Hyper-V 原生 `ubuntu-24045-server`（Ubuntu 24.04.5 LTS，`Linux 6.8.0-155-generic x86_64`，`glibc 2.39`，`nproc=8`，`zhn-vu`）；离线 `rustc/cargo 1.100.0` + `zig 0.16.0`（`-target x86_64-linux-gnu.2.39`），`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN=UNSET`、`RUST_BACKTRACE=full`，隔离根目录及 `home`/`tmp`/`xdg-*` 均为 `0700`。
- **跟踪工具与最小采集**：使用虚机预装 `/usr/bin/strace`（`strace 6.8`），参数 `-f --seccomp-bpf -tt -T -y -s 96 -e trace=openat,openat2,close,close_range,flock,fcntl,fstat,newfstatat,statx,clone,clone3,fork,vfork,execve,execveat,exit,exit_group,wait4,waitid,unlink,unlinkat -e abbrev=!fstat,newfstatat,statx -e verbose=!execve,execveat`。仅采时序、匿名化进程/线程关系（`P0`/`T1..T4`/`C1..C2`）、`.writer.lock` 的 `dev/ino/mode/nlink`、打开/加锁/关闭/进程创建/`execve`/退出结果与原始 errno；不记录 CLI 参数、环境变量、业务数据或无关进程。

## 一、冻结基准与 7 文件跑前后 SHA-256 核验

在隔离裸仓复算 `250deecfadb2354e54d512e56c542f1e030e65ad`（父 `dd024e900dea8917831ae95d1b3c05e83b1b7ca4`，树 `55a149c91484453a2364a826cbe865c3e6a43d2e`）与主干 `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 得 `913810acdd328babb22c41e23ea30815c41634cc`（`git diff --check` 退出 `0`）。

| 文件 | `6eb9949` / `f81b679` 基线 SHA-256 | VM 跑前 | VM 跑后 |
|---|---|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` | 一致 | 一致 |
| `crates/runtime-host/src/host.rs` | `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7` | 一致 | 一致 |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` | 一致 | 一致 |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` | 一致 | 一致 |
| `crates/daemon-server/src/service.rs` | `72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c` | 一致 | 一致 |
| `crates/daemon-server/src/storage.rs` | `9df231ada6a326a653838805022e526d90eda31d8c958c4c52ca243a78c0abf7` | 一致 | 一致 |
| `crates/daemon-server/tests/lifecycle.rs` | `e3ea8ee0dfa4f18260b8f7b9fb94d967d24cdd978932d0c4f9863190ad58795a` | 一致 | 一致 |

## 二、离线编译与默认并行 `lifecycle` 轮次（首败即停）

- 无跟踪离线编译：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle --no-run`（退出 `0`，`36.28s`）。
- 仅在 `strace` 下执行已编译 `lifecycle` 二进制（默认并行，不设 `--test-threads`）：
  - **R1**：`rc=0`，`4 passed; 0 failed; 0 ignored; 0 filtered out`（`416 ms`）
  - **R2**：**`rc=101`**，**`3 passed; 1 failed; 0 ignored; 0 filtered out`**（`416 ms`，首败即停）
- 失败用例与断言：`writer_guard_and_std_try_lock_are_mutually_exclusive` 于 `crates/daemon-server/tests/lifecycle.rs:250:26` panic：`lock after guard drop: "WouldBlock"`（`lifecycle.rs:234:58`）。

## 三、`R2` 脱敏系统调用时间线与精准因果定界

- **匿名化进程/线程映射**：`P0` 为 `lifecycle` 主测试进程；`T1`～`T4` 为 `P0` 通过 `clone3(CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD|...)` 创建的 4 个并行测试线程（`T1`=`another_process_cannot_take_or_remove_the_writer_lock`、`T2`=`damaged_pointer_and_orphaned_vault_are_never_reinitialized`、`T3`=`recovers_committed_snapshot...`、`T4`=`writer_guard_and_std_try_lock_are_mutually_exclusive`）；`C1`（父 `T2`）、`C2`（父 `T1`）为 `clone3(CLONE_VM|CLONE_VFORK|CLONE_CLEAR_SIGHAND, exit_signal=SIGCHLD)` 派生的 `pcryoxy-daemon` 测试子进程。
- **目标锁文件元数据**：`<TARGET_ROOT>/.writer.lock` 的 `statx` 实测：`stx_dev_major=252, stx_dev_minor=0`（`st_dev=(252,0)`）、`stx_ino=1986713`、`stx_mode=S_IFREG|0600`、`stx_nlink=1`。
- **关键事件序列**（`t=0.000ms` 记为 `T4` 首次 `statx(<TARGET_ROOT>)`）：

| 相对时刻 | 主体 | 脱敏系统调用与返回值 / 错误码 | 关键语义 |
|---:|---|---|---|
| `+1.271..+1.314 ms` | `T4` | `openat(..., "<TARGET_ROOT>/.writer.lock", O_RDWR\|O_CREAT\|O_NONBLOCK\|O_NOFOLLOW\|O_CLOEXEC, 0600) = 9` | 首次打开（带 `O_CLOEXEC`） |
| `+1.337..+1.376 ms` | `T4` | `statx(9, "", AT_EMPTY_PATH) = 0`（`dev=(252,0)`, `ino=1986713`, `0600`, `nlink=1`） | 锁文件身份确认 |
| `+1.408..+1.444 ms` | `T4` | `flock(9, LOCK_EX\|LOCK_NB) = 0` | `WriterGuard` 成功持锁 |
| **`+1.499 ms`** | **`T2`** | `clone3(CLONE_VM\|CLONE_VFORK\|CLONE_CLEAR_SIGHAND, SIGCHLD) <unfinished>` → 创建 `C1` | **`T4` 持锁期内派生 `C1`，继承 `fd 9`** |
| `+1.842..+1.870 ms` | `T4` | `openat(..., "<TARGET_ROOT>/.writer.lock", O_RDWR\|O_CLOEXEC) = 18` | `lifecycle.rs:240` 独立打开句柄 |
| **`+1.863 ms`** | **`T1`** | `clone3(CLONE_VM\|CLONE_VFORK\|CLONE_CLEAR_SIGHAND, SIGCHLD) <unfinished>` → 创建 `C2` | **`T4` 持锁期内派生 `C2`，继承 `fd 9`** |
| `+1.918 ms` | `T4` | `flock(18, LOCK_EX\|LOCK_NB) = -1 EAGAIN (Resource temporarily unavailable)` | 预期互斥失败（`fd 9` 仍持有） |
| `+2.017..+2.042 ms` | `T4` | `fcntl(9, F_GETFD) = 0x1 (FD_CLOEXEC)` | 确认 `fd 9` 带 `FD_CLOEXEC` |
| `+2.071..+2.094 ms` | `T4` | `close(9) = 0` | `lifecycle.rs:248` `drop(guard)` |
| **`+2.133..+2.153 ms`** | **`T4`** | **`flock(18, LOCK_EX\|LOCK_NB) = -1 EAGAIN (Resource temporarily unavailable)`** | **`lifecycle.rs:250` 重取失败（原因为 `C1`/`C2` 尚未 `execve`）** |
| `+2.245..+2.398 ms` | `C2` | `execve("<DAEMON_BIN>", ...) = 0`（`+2.363 ms` `T1` `clone3` 返回 `C2`） | `C2` 于失败后才完成 `execve`（释放 `fd 9` 副本） |
| `+2.521..+2.678 ms` | `C1` | `execve("<DAEMON_BIN>", ...) = 0`（`+2.655 ms` `T2` `clone3` 返回 `C1`） | `C1` 于失败后才完成 `execve`（释放 `fd 9` 副本） |
| `+5.821 ms` / `+15.840 ms` | `C2` / `C1` | `exit_group(1)` | 两子进程退出 |

- **结论与分支排除**：
  1. 失败直接发生在 `flock(18, LOCK_EX|LOCK_NB) = -1 EAGAIN`，**并非** `storage.rs` 第 36–81 / 103–129 / 151–163 行的路径/权限/inode 复核分支拒绝。
  2. `T4` 的 `fd 9` 确已设置 `FD_CLOEXEC` 并于 `+2.094 ms` 关闭，但因 `T2`/`T1` 在 `+1.499 ms`/`+1.863 ms`（`T4` 持锁期）派生 `C1`/`C2`，且 `C1`/`C2` 直到 `+2.678 ms`/`+2.398 ms` 才执行 `execve` 关闭 `FD_CLOEXEC` 描述符，导致 `+2.133 ms` 立即重取 `flock(18)` 时同一 open file description 的锁仍由未 `execve` 的 `C1`/`C2` 持有，内核准确返回 `EAGAIN`。

## 四、纯夹具交叉 vs 生产调用路径区分

只读检索冻结树 `913810a` 源码中的 `Command::new` / `fork(` 调用点：
- **测试夹具交叉（本次实证）**：`crates/daemon-server/tests/lifecycle.rs:33`（`Fixture::run`）在单进程多线程测试器内并发派生 `pcryoxy-daemon` 子进程，与同进程内 `T4` 的 `WriterGuard` 持锁/释放窗口交叠，属测试器进程内文件描述符继承交叉。
- **生产调用路径边界**：`crates/daemon-server/src/` 内**无**任何 `Command::new` 或 `fork(` 调用；`crates/runtime-host/src/` 内除测试态 `cmdkey` 外**无**子进程派生；生产态子进程派生仅位于 `crates/plugin-xray/src/`（`supervisor.rs:148`、`config.rs:2011/2097/2417/2598` 启动 `xray`）。若未来生产路径在 `daemon-server` 持有 `WriterGuard` 期间派生 `xray` 且发生 `drop(guard)` 后在 `xray` `execve` 完成前立即重取（或外部进程立即探测 `.writer.lock`），Linux 内核同样会因描述符继承窗口返回 `EAGAIN`。遵循 G 裁定，**不得**由此直接给 `WriterGuard::drop` 添加 `flock(LOCK_UN)`。

## 五、清理前后对比

- **虚机**：跑前 `~` 基线、`TMP_CLEAN`、`PS_CLEAN`、`SS_CLEAN`；跑后 `rm -rf ~/pc09-linux-verify` 并复核 `ls -la ~`、`/tmp`、`ps -u zhn-vu`、`ss -xl` 均零残留。
- **宿主机**：临时目录（含 `askpass.cmd`、隔离裸仓、`src.tar`）已彻底删除（`HOST_TMP_EXISTS=False`），`~/source/pCryoxy` 零改动。
