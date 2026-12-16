---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini 4 Neon (High)
---

# PC-08a-linux1 七轮定点返修详证

## 1. 基座、分支与边界核对

- **认领登记**：`memory/projects/pCryoxy.md` 追加 `【08 接收认领】`（共享仓提交 `d8c864ae73606df4c6b0dcaee1974d0a38d0de89`），已双推同步。
- **独立工作树与分支**：`~/source/pCryoxy.wt/antigravity-pc08a-linux1`，分支 `agent/antigravity/pc08a-linux1`，起点 `33cb8242f11378f5664544383374fbc207de2820`（原 `agent/workbuddy/pc08a-linux1` 保持未动）。
- **产品提交**：`738c148c0da9fc74e3339ec60029f578dd981691`
  - `origin`（Gitee）：`738c148c0da9fc74e3339ec60029f578dd981691`
  - `github`：`738c148c0da9fc74e3339ec60029f578dd981691`
- **4 文件精确差异（`git diff --stat 33cb824..738c148`）**：
  - `crates/plugin-xray/src/capabilities.rs` | `18 +-`
  - `crates/plugin-xray/src/lib.rs` | `51 +-`（仅删 `invalidate_conversion_record()` 及其 5 处调用，保留单趟 `convert_parsed`，未破坏对外签名）
  - `crates/plugin-xray/src/supervisor.rs` | `1978 +-`
  - `crates/plugin-xray/tests/linux_core.rs` | `4 +`
- **禁用项核查**：`Cargo.toml`、`Cargo.lock`、`rpc.rs`、`contracts/core-lock.json` 均 0 改动；未修改系统 `vm.memfd_noexec` 策略；未注入 B1 摘要；Linux `unsafe` 仅 4 处（全部集中在 `mod sealed_memfd`），测试 `unsafe` 为 0。

---

## 2. 修前复现 vs 修后实测（逐项对照）

### 项 1：持续持管回收与职责不丢
- **修前复现（`33cb824`，WSL `repro_a_sustained_3700ms_holder_sticks_in_flight`）**：
  - `call=0 err=true elapsed_ms=100 direct_alive=false holder_alive=true in_flight=1`
  - `call=1 err=true elapsed_ms=100 direct_alive=true holder_alive=true in_flight=3`
  - `call=2 err=true elapsed_ms=100 direct_alive=true holder_alive=true in_flight=4`
  - `summary baseline=0 immediate=4 after_80ms=3`（3 个读线程阻塞在 3.7s 持管进程上直至其自然退出）。
- **修后实现**：
  - 使用已锁 `tokio::net::unix::pipe::{Sender, Receiver}` + `std::future::poll_fn` + `pin!` 实现可取消非阻塞管道读写（零新增 `unsafe`），预留 `cleanup_reserve = min(15ms, remaining/4)` 使退出时 `cancel_io` 唤醒线程并有界 `join`（不延长原截止）。
  - 新增 `PENDING_REAPS` 与 `reap` 故障开关，确保 `kill`/`try_wait`/reaper `spawn`/`wait` 任一失败均将 `Child` 移入 `PENDING_REAPS` 保留回收责任，不假减计数、不丢弃句柄。
- **修后实测（`738c148`，WSL `timeouts_with_live_pipe_holders_still_serve_and_recover`）**：
  - `POSTFIX_HOLDERS call=0 elapsed_ms=102 direct_pid=3616 holder_pid=3617 in_flight=0`
  - `POSTFIX_HOLDERS call=1 elapsed_ms=100 direct_pid=3620 holder_pid=3623 in_flight=0`
  - `POSTFIX_HOLDERS call=2 elapsed_ms=100 direct_pid=3624 holder_pid=3627 in_flight=0`
  - 在 3 个 `3.7 s` 持管者仍存活（`/proc/<holder>/stat` 非 `Z`）时，3 个直接子进程均已退出并从 `/proc` 清除、`pending_reaps_len == 0`、`IN_FLIGHT == baseline (0)` 且新请求立即返回 `Ok(b"x")`，整测试 `0.33s` 完成。
  - `reap_retains_responsibility_across_kill_try_wait_spawn_and_wait_failures` 实测覆盖全部 4 类故障与清收。

### 项 2：能力判据与晚到记录
- **修前复现（`33cb824`，WSL `repro_b_*`）**：
  - `REPRO_B1 stale_late mid_after_invalidate=false after_late_finish=true`
  - `REPRO_B2 unrelated_outbounds=0 router_some=false after_unrelated=true nonzero_err=true after_nonzero=true`
- **修后实现与实测**：
  - 删除未用全局状态 `LINUX_CORE_VERIFIED`、`ConversionIdentity` 及相关读写/失效函数；`convert_parsed` 保持单趟解析；全局 `capabilities()` 在 Linux x86_64 保持关闭。
  - `global_capabilities_stay_closed_across_unrelated_products_nonzero_exits_and_late_completions` 与 `junk_output_on_exit_zero_does_not_open_the_capability_flag` 均实测通过。

### 项 3：真核测试夹具
- `tests/linux_core.rs`：`a_silent_core_is_deadlined_without_blocking_on_read` 的 `Ok` 分支增加 `assert!(elapsed <= budget, ...)`。
- `supervisor.rs`：`sigpipe_after_early_reader_close_leaves_no_residue` 引入 `ChildCleanupGuard`（任意早退/panic 先杀后收再传播）与 `wait_and_classify_broken_pipe` + `assert_expected_broken_pipe`，所有路径先完成回收并核 `/proc/<pid>` 消失，再严格要求 `BrokenPipeExit::Sigpipe`（拒收普通非零退出与 `SIGKILL`）。
- 非 ignore 机制测试 `broken_pipe_fixture_cleans_up_before_assert_and_rejects_generic_exit_or_kill` 实测通过。

### 项 4：B5 证据与测试去 `unsafe`
- 4 处审计 `unsafe` 全部收敛于私有 `mod sealed_memfd`；原测试中 3 处 `libc::{pwrite,ftruncate,fcntl}` `unsafe` 全部改为安全接口（`FileExt::write_at`、`File::set_len`、`sealed_memfd::add_seals`）。
- 新增实测：`sealed_elf_refuses_write_and_truncate_while_executing`（`/bin/sleep` ELF 通过 `/proc/self/fd` 运行中，写入/重开写/截断/扩容/改印全部 `EPERM`，进程仍存活且清理后 `still_matches()` 为真）、`snapshot_refuses_on_seal_failure_without_fallback`、`noexec_memfd_policy_refuses_execution_without_changing_sysctl`（`MFD_NOEXEC_SEAL` 触发 `EACCES`、`spawn_core`/`run_conversion` 均返回 `Unavailable` 且 `IN_FLIGHT` 归零，未改系统 `sysctl`）。

---

## 3. 验证矩阵与分类（实测 / 交叉检查 / 待验项）

### A. 实测（WSL 原生 Linux `x86_64` + Windows 原生 `x86_64-pc-windows-msvc`，`RUSTUP_AUTO_INSTALL=0`）
| 环境 | 命令 | 退出码 | 结果摘要 |
|---|---|---|---|
| WSL Linux | `cargo fmt -p plugin-xray -- --check` | `0` | 无格式差异 |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --lib` | `0` | `100 passed; 0 failed; 7 ignored`（7.51s～7.84s） |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --test linux_core` | `0` | `1 passed; 0 failed; 5 ignored`（0.00s） |
| WSL Linux | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-unknown-linux-gnu -- -D warnings` | `0` | 0 warnings |
| Windows 原生 | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-pc-windows-msvc -- -D warnings` | `0` | 0 warnings |
| Windows 原生 | `cargo test --locked --offline -p plugin-xray --lib` | `0` | `73 passed; 0 failed; 6 ignored`（0.01s） |
| Windows Git | `git diff --check 33cb824` | `0` | UTF-8 无 BOM + LF，无空白缺陷 |
| Windows Git | `gitleaks.exe git --log-opts="33cb824..HEAD" --no-banner -v` | `0` | 1 commit, 45.75 KB, `no leaks found` |
| Windows Git | `gitleaks.exe git --log-opts="60d5e50..HEAD" --no-banner -v` | `0` | 10 commits, 264.97 KB, `no leaks found` |

### B. 交叉检查（WSL 宿主交叉 Clippy）
| 目标 | 命令 | 退出码 | 结果摘要 |
|---|---|---|---|
| `x86_64-pc-windows-msvc` | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-pc-windows-msvc -- -D warnings` | `0` | 0 warnings |
| `aarch64-linux-android` | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target aarch64-linux-android -- -D warnings` | `0` | 0 warnings |

### C. 未测 / 待验项
- **真核 `5+1` 忽略用例**：因 B1（Linux executable pin）尚未批准落锁，`contracts/core-lock.json` 未改，真核用例维持 `ignored`。
- **`aarch64-apple-darwin`**：本机未安装该目标 core 库，未执行编译/Clippy。
- **独立平台复验与 G 终审**：交由独立会话与 G 审核方完成；本会话**未合入主干、未结卡、未部署**。
