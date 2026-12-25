---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 原生 x86_64 离线独立验证完成：5 条套件合计 151 过 / 1 败 / 1 忽略；lifecycle 1 例失败退 101，待 #pc09-b8-03 汇总与 #g-review 裁定）
---

# 09 · PC-09-fix2 · 913810a Linux 原生离线独立验证详证

- **验证身份与授权出处**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify`；依据所有者 `2026-12-25 11:24 UTC+8` 对缺件清单第 1–5 项的明确书面授权（独立验证会话、连接已登记原生 Ubuntu x86_64 虚机 `zhn-vu`、隔离取源与离线缓存复用、5 条无真核 `cargo test --locked --offline` 执行、清理与回写同步；凭据口令按 R1 脱敏不落盘；**未引用 06 或 08 历史授权**）。依据 G `95e196b`、汇总 `6eb9949` 与 G `1ed8ccb`。未接管 `#pc09-b8-03`，未改任务卡、产品代码、测试或 `#[ignore]`。
- **原生平台与离线工具链**：
  - 虚机：Hyper-V `ubuntu-24045-server.mshome.net`，`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec 2 12:32:28 UTC 2026 x86_64 GNU/Linux`，`Ubuntu 24.04.5 LTS`，`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`，`uid=1000(zhn-vu)`。
  - 工具链：虚机自带环境无 `rustc`/`cargo`/`cc`/`gcc`/`zig`，依授权离线传输宿主机 `~/.agent-tools/runtimes/copilot/linux-x86_64-gnu/{rust-1.100.0,zig-0.16.0}` 与合并的 Cargo 离线注册表（`cache/copilot/pcryoxy-linux/cargo/registry` + `runtimes/rust/cargo/registry`）至虚机隔离目录 `~/pc09-linux-verify`（不复制 Windows `config.toml`）。实测 `rustc 1.100.0 (0ef1bc386 2026-11-09)`（`x86_64-unknown-linux-gnu`，LLVM 23.1.5）、`cargo 1.100.0 (3acc79c0c 2026-11-05)`、`zig 0.16.0`（`cc/c++` 包装 `-target x86_64-linux-gnu.2.39`）。
- **隔离前提与副作用核查**：
  - 跑前源码审查：`crates/daemon-server/tests/{lifecycle,thin_client}.rs` 在 Unix 侧以 `HOME` 派生 `$HOME/.pcryoxy-pc18-*` 数据根与 `control.sock`，`cmdkey` 仅 `#[cfg(windows)]` 编译；`linux_abi_smoke.rs` 非忽略项仅操作 `TempDir`；`daemon-server/src/service.rs` 在非 Windows 上无 `WindowsRegistryProxy`。
  - 隔离环境变量：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`unset PC07_XRAY_BIN`（实测 `PC07_XRAY_BIN=UNSET`），`HOME="$VM_ROOT/home"`、`TMPDIR="$VM_ROOT/tmp"`、`XDG_RUNTIME_DIR="$VM_ROOT/xdg-runtime"`、`XDG_DATA_HOME="$VM_ROOT/xdg-data"`、`XDG_CONFIG_HOME="$VM_ROOT/xdg-config"`、`XDG_CACHE_HOME="$VM_ROOT/xdg-cache"`、`ZIG_GLOBAL_CACHE_DIR=$VM_ROOT/zig-cache`、`ZIG_LOCAL_CACHE_DIR=$VM_ROOT/zig-cache`、`CARGO_HOME="$VM_ROOT/cargo"`、`CARGO_TARGET_DIR="$VM_ROOT/target"`。未修改系统代理、未安装服务、未执行真核、未发外部请求。

## 一、冻结基准与跑前后五摘要核验

- 宿主机 `~/source/pCryoxy`（`agent/antigravity/pc18b-fix1`）全程零改动（`git status --porcelain` 为 0 行）。于隔离临时裸仓（`alternates` 只读指向产品仓对象库）从 Gitee `fetch` `refs/heads/agent/codex/pc09-fix2`：
  - 候选提交：`250deecfadb2354e54d512e56c542f1e030e65ad`，唯一父 `dd024e900dea8917831ae95d1b3c05e83b1b7ca4`，提交树 `55a149c91484453a2364a826cbe865c3e6a43d2e`。
  - 主干提交：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`（与 `git ls-remote origin refs/heads/main` 一致）。
  - `git merge-tree --write-tree 250deec d352ca2` 得 `913810acdd328babb22c41e23ea30815c41634cc`，`git diff --check d352ca2 913810a` 退出 `0`；以 `git archive` 导出至虚机 `~/pc09-linux-verify/src`。

| 文件 | `6eb9949` 基线 SHA-256 | VM 跑前 | VM 跑后 |
|---|---|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` | 一致 | 一致 |
| `crates/runtime-host/src/host.rs` | `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7` | 一致 | 一致 |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` | 一致 | 一致 |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` | 一致 | 一致 |
| `crates/daemon-server/src/service.rs` | `72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c` | 一致 | 一致 |

## 二、测试命令、退出码与失败原始输出

说明：首轮试跑因虚机默认 `umask 0002` 导致隔离 `$VM_ROOT/home` 为 `0775`（组可写），被 `crates/daemon-server/src/storage.rs:113` 祖先链检查 `meta.mode() & 0o022 != 0` 正确拒绝（`PermissionDenied`）。收紧 `$VM_ROOT/{home,tmp,xdg-*}` 为 `0700` 后，完整复跑 5 条命令（未传 `--ignored` / `--include-ignored`）：

| # | 命令 | 退出码 | 通过 | 失败 | 忽略 | 用时 |
|---:|---|---:|---:|---:|---:|---|
| 1 | `cargo test --locked --offline -p runtime-host --lib` | 0 | 131 | 0 | 0 | 9.34s（总 10s） |
| 2 | `cargo test --locked --offline -p pcryoxy-daemon --lib` | 0 | 15 | 0 | 0 | 0.84s（总 1s） |
| 3 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | **101** | 3 | **1** | 0 | 0.55s（总 0s） |
| 4 | `cargo test --locked --offline -p pcryoxy-daemon --test thin_client` | 0 | 1 | 0 | 0 | 0.12s（总 0s） |
| 5 | `cargo test --locked --offline -p pcryoxy-daemon --test linux_abi_smoke` | 0 | 1 | 0 | 1 | 0.00s（总 1s） |

合计：**151 passed / 1 failed / 1 ignored / 0 filtered**。

### 失败项原始断言与最小复现

- **用例**：`lifecycle` -> `writer_guard_and_std_try_lock_are_mutually_exclusive`
- **原始输出**：
```text
---- writer_guard_and_std_try_lock_are_mutually_exclusive stdout ----

thread 'writer_guard_and_std_try_lock_are_mutually_exclusive' (61722) panicked at crates/daemon-server/tests/lifecycle.rs:250:26:
lock after guard drop: "WouldBlock"
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```
- **最小复现路径**：在 `913810a` 的 Ubuntu 24.04.5 x86_64 隔离环境（`HOME` 与祖先链均满足 `0700` / 无组写）下执行 `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle`；`lifecycle.rs:236-250` 持有 `guard = fixture.lock()` 后以 `OpenOptions::new().read(true).write(true).open(.writer.lock)` 打开同文件，验证 `lock_file.try_lock()` 返回 `WouldBlock`，随后 `drop(guard)`，紧接 `lock_file.try_lock().expect("lock after guard drop")` 在第 250 行第 26 列触发 `WouldBlock` panic。

### 保留忽略清单（未执行，只读 `-- --list --ignored` 核实）

- `runtime-host --lib`：0 项；`pcryoxy-daemon --lib`：0 项；`lifecycle`：0 项；`thin_client`：0 项（注：Windows 真核断线例受 `#[cfg(windows)]` 编译门控）。
- `linux_abi_smoke`（1 项）：`rust_loads_offline_abi_v2_and_go_client_verifies_uid_and_tickets`（`requires WSL Go 1.27.4 + Zig 0.16.0 + patched Xray v26.11.9 offline cache`）。

## 三、分层证据覆盖与缺口说明

- **A 层（原生进程内模拟，通过）**：`runtime-host --lib` 131/0/0 与 `pcryoxy-daemon --lib` 12 项模拟/网关用例全过，覆盖连接幂等、单次确认、滞后重同步、空闲到期断开、撤权 `permission_denied`、停机/启动双归属、队列溢出重同步不影响归属、启动失败保留已停机记录、阻塞工作排空、敏感回执不入缓存（`c18_2_and_b1`）与 `sealed_memfd_blocks_in_place_writes_and_source_replacement`。
- **B 层（Linux 原生无核心 IPC/ABI/服务，3 套件通过、1 例失败）**：
  - 通过：`ipc::tests::native_ipc_denies_unverified_peer_before_dispatch_and_rebinds`、 `service::tests::startup_failure_quiesces_and_joins_only_started_modules_in_reverse_order`、`tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock`、`lifecycle` 中 `another_process_cannot_take_or_remove_the_writer_lock` / `damaged_pointer_and_orphaned_vault_are_never_reinitialized` / `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`、`thin_client_forwards_commands_confirmations_and_events`（`DaemonNoCore` 真实 `control.sock`）、`linux_abi_smoke::load_verified_rejects_sha256_mismatch_and_non_regular_files`。
  - 失败：`lifecycle::writer_guard_and_std_try_lock_are_mutually_exclusive`（`rc=101`，见上）。
- **C 层与既有差额（0 执行，待另批）**：
  - 终态取消 `cannot_cancel` 实现位于 `host.rs:2875/2898`，本冻结树 5 条套件内无对其直接执行断言的用例。
  - 带核心生产调度（`95e196b` / `6eb9949` 并发矩阵）与统一门禁 `sh tools/check-all`（缺 `pnpm`）本轮均未执行。

## 四、清理前后残留对比

- **虚机（`ubuntu-24045-server`）**：跑前 `~` 仅 `.bash_history`/`.bash_logout`/`.bashrc`/`.cache`/`.profile`/`.ssh`/`.sudo_as_admin_successful`，`/tmp` 无 `pc09`/`pcryoxy`，`ss -xl` 无 `pcryoxy`/`control.sock`，`ps -u zhn-vu` 无相关进程。跑后、清理 `rm -rf ~/pc09-linux-verify` 后复核：`~/pc09-linux-verify` 已删除，`ls -la ~` 与跑前基线完全一致，`/tmp`、`ss -xl`、`ps -u zhn-vu` 均零残留。
- **宿主机（`zhn-tbxg2iah-win`）**：`~/.agent-shared/tmp/antigravity/zhn-x-w/pc09-linux-verify`（含临时裸仓、源码归档、`askpass.sh` 与日志）已彻底删除；`~/source/pCryoxy` 工作树保持 `0` 改动。
