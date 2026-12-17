---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
---

# 08 · PC-08a-linux1 第九轮原生 Linux 独立复验详证

依据 [G 终审](../2026-12-17-G终审06七项门禁与08九轮及09四版-hzh-mac-b.md) 及 [G 终审详证](2026-12-17-G终审06七项门禁与08九轮及09四版-hzh-mac-b.md)，在独立原生 Linux x86_64 环境完成对 `agent/antigravity/pc08a-linux1` 冻结候选的离线只读复验。

## 1. 候选冻结对象与双端核验

- **分支与提交**：`agent/antigravity/pc08a-linux1` @ `144764339b94685a41084f77d4f1480bc012fd1f`
- **父提交 / 树摘要**：`d3ea1963ee25e5a30dd4cd7550bd2f8d9da91709` / `101142db2928fc2e0adadf1cedcf36472d728752`
- **双远端一致**：`origin`（Gitee）与 `github` `git ls-remote` 均为 `144764339b94685a41084f77d4f1480bc012fd1f`
- **关键文件 SHA-256（宿主与虚机复验前后完全一致）**：
  - `crates/plugin-xray/src/supervisor.rs`：`1debad6021cfe614c94942e08d7ffa98eb7e1d1c4d074ea771e584d9f65715d9`
  - `Cargo.lock`：`2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd`
  - `contracts/core-lock.json`：`ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`
- **宿主差异与密钥扫描**：
  - `git diff --stat d3ea196..1447643`：仅 `crates/plugin-xray/src/supervisor.rs | 889 +++++++++++++++----`（`+810/-79`）
  - `git diff --check d3ea196..1447643` / `60d5e50..1447643`：均退出 `0`
  - `gitleaks git --log-opts="d3ea196..1447643"`（1 提交 32.91 KB）与 `60d5e50..1447643`（12 提交 327.96 KB）：均 `no leaks found`
  - `unsafe` 统计：Linux 仅 `mod sealed_memfd` 4 处（L271/L278/L285/L295），测试 0 `unsafe`

## 2. 原生 Linux 虚机环境与零安装离线暂存

- **虚机系统**：Hyper-V Ubuntu 24.04.5 LTS（`ubuntu-24045-server`），`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec 2 12:32:28 UTC 2026 x86_64`
- **CPU / glibc / 策略**：8 vCPU（`Intel(R) Core(TM) Ultra 9 285H`，`Hypervisor vendor: Microsoft`）、`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`、`vm.memfd_noexec = 0`
- **隔离边界**：虚机内未安装系统包（无 `apt` / `rustup` / 联网下载），未克隆 `~/.agent-shared`，未复制 `config/`；仅从本机 `~/.agent-tools` 将离线 Linux `rustc 1.100.0 (0ef1bc386 2026-11-09)`、`cargo 1.100.0`、`rustfmt 1.11.0-stable`、`clippy 0.1.100`、`zig 0.16.0`（`cc`/`ar` 临时包装映射到 `x86_64-linux-gnu.2.39`）与 Cargo 离线 `registry/{index,cache}` 流式暂存至虚机 `0700` 目录 `~/pc08a-linux1-verify/`，全程 `RUSTUP_AUTO_INSTALL=0`、`--locked --offline`、未设 `PC07_XRAY_BIN`。

## 3. 原样 `repo/` 门禁与专项实测结果

| 门禁 / 用例 | 命令与范围 | 实测结果 | 退出码 |
|---|---|---|---:|
| 离线编译检查 | `cargo check --locked --offline -p plugin-xray --all-targets --all-features` | 通过（31.40s） | 0 |
| 格式门禁 | `cargo fmt -p plugin-xray -- --check` | 通过 | 0 |
| 严格 Clippy | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 通过（0 告警） | 0 |
| 单元测试全量 | `cargo test --locked --offline -p plugin-xray --lib` | `107 passed; 1 failed; 7 ignored`（11.99s，失败项见第 5 节） | 101 |
| `linux_core` 集成 | `cargo test --locked --offline -p plugin-xray --test linux_core` | `1 passed; 0 failed; 5 ignored`（`field_rule_wire_numbers_match_the_locked_upstream_definition` ok） | 0 |
| 6 项 `sealed_memfd` | `sealed_snapshot_is_executable_via_fd`、`sealed_memfd_refuses_every_mutation_path`、`sealed_elf_refuses_write_and_truncate_while_executing`、`snapshot_refuses_on_seal_failure_without_fallback`、`noexec_memfd_policy_refuses_execution_without_changing_sysctl`、`snapshot_refusal_creates_no_child` | 6/6 全过；`sysctl vm.memfd_noexec = 0` 未被修改 | 0 |
| 第九轮 3 项屏障（5 轮连跑） | `reaper_startup_failure_blocks_concurrent_conversion_and_leaves_no_orphan`、`reaper_delayed_child_does_not_block_peer_child_or_worker_join_and_recovers_without_new_traffic`、`reaper_capacity_reserves_admitted_and_in_flight_entries_strictly_at_cap` | **15/15 连续通过**；每轮均输出 `pending=0 joins=0 outstanding=0 active=0 in_flight=0 stopped=true`，退避 `[10, 20, 40, 80, 160, 160]`，cap=`64` | 0 |
| 前序 6 项回收/超时 | `a_reap_past_deadline_takes_over_and_collects_the_child`、`reap_retains_responsibility_across_kill_try_wait_spawn_and_wait_failures`、`a_silent_child_is_deadlined_killed_and_reaped`、`reaper_exit_race_does_not_strand_new_child_without_new_traffic`、`reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers`、`reaper_spawn_fault_refuses_before_spawn_and_pending_cap_blocks_admission` | 5/6 单跑通过；`reaper_recovers_after_wait_and_kill_faults_...` 全量跑通过、单跑在 `L4345` 失败（见第 5 节） | 0 / 101 |

### 保持 `ignored` 的真核 / 门控清单（未执行）

- `--lib`（7 项）：`config::tests::pinned_core_accepts_default_fingerprint_and_user_agent`、`config::tests::pinned_core_accepts_redacted_node_route_as_blackhole`、`config::tests::pinned_core_accepts_structured_dns_and_reject_route`、`config::tests::pinned_dns_never_falls_back_to_direct_when_proxy_rejects`、`supervisor::tests::concurrent_conversions_never_lose_their_output`、`supervisor::tests::converter_returns_official_protobuf_without_touching_disk`、`supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`
- `--test linux_core`（5 项）：`a_silent_core_is_deadlined_without_blocking_on_read`、`concurrent_conversions_stay_intact`、`conversion_semantics_for_the_four_request_classes`、`conversions_refusing_bad_inputs`、`sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`

## 4. 原生 Linux 6.8 时延实测与空白 `Condvar` 对照（隔离副本）

针对 G 在 Mac 上观察到的 `80 ms` 等待实际耗时 `136–229 ms`（空白 Condvar `93–229 ms`），在原生 Linux 6.8 上进行 10 次/组独立采样（独立 `condvar_ctrl.rs` 与隔离副本 `probe-repo/`）：

| 测量对象 | 预算 | 样本数 | 最小 (ms) | 中位 (ms) | 最大 (ms) | 结论 |
|---|---:|---:|---:|---:|---:|---|
| 空白 `Condvar::wait_timeout` | 50 ms | 10 | 50.082 | 50.180 | 50.336 | 内核定时抖动 < 0.4 ms |
| 空白 `Condvar::wait_timeout` | 80 ms | 10 | 80.083 | 80.111 | 80.251 | 内核定时抖动 < 0.3 ms |
| `run_conversion` (`Starting` 阻塞等待 B) | 50 ms | 10 | 50.119 | 50.151 | 50.214 | 10/10 `Err(Unavailable)`、`marker_exists=false`、全零归位 |
| `run_conversion` (`Starting` 阻塞等待 B) | 80 ms | 10 | 80.127 | 80.174 | 80.550 | 10/10 `Err(Unavailable)`、`marker_exists=false`、全零归位 |

- **原始采样（ms）**：
  - 空白 Condvar 50 ms：`50.082, 50.278, 50.237, 50.137, 50.136, 50.237, 50.336, 50.103, 50.122, 50.224`
  - 空白 Condvar 80 ms：`80.147, 80.115, 80.103, 80.083, 80.121, 80.107, 80.101, 80.251, 80.216, 80.097`
  - `run_conversion` 50 ms：`50.196, 50.119, 50.144, 50.150, 50.156, 50.127, 50.214, 50.140, 50.152, 50.155`
  - `run_conversion` 80 ms：`80.289, 80.419, 80.168, 80.160, 80.181, 80.161, 80.550, 80.147, 80.127, 80.189`
- **63/64 并发 80 ms 容量上限（5 样本 `TIMING_CAP63_80MS`）**：
  - 样本 1–5 均满足 `created=1`、`outstanding=64->63->0`；被拒线程耗时 `0.014–0.070 ms`，准入线程（`io_deadline = 80 ms - min(15 ms, 80/4) = 65 ms`）耗时 `66.739–66.961 ms`（`t1/t2`：`0.017/66.836`、`0.014/66.959`、`66.739/0.015`、`0.055/66.961`、`0.070/66.898` ms）。
- **结论**：原生 Linux 6.8 上 `run_conversion` 的 `Starting` 超时精度与内核空白 `Condvar` 完全一致（差值 < 0.5 ms），Mac 上的 136–229 ms 确系宿主机调度抖动，非第九轮代码引入额外阻塞。

## 5. 两项原样失败的隔离诊断（供 G 裁决）

1. **`supervisor::tests::a_sustained_holder_still_admits_and_recovers_later`**：
   - 全量 `--lib` 跑在 `L4111` 失败（`a fresh call must succeed after full recovery`）；单独复跑（`0.01s`）在 `L4082` 失败（`a fresh call must be admitted and served during the sustained hold`）。
   - **源码定位**：`L4080` 与 `L4109` 使用 `controlled("printf 'x' >&2; exit 0")`，未像第九轮新增用例（`L4638`、`L4952`）那样加 `cat >/dev/null;` 排空 stdin。在 4 MiB 写者并发或全量并发负载下，`/bin/sh` 极快退出关闭 stdin 读端，导致 `write_pipe_bounded` 在创建 Tokio `current_thread` runtime 后写入 `b"{}"` 遇到 `BrokenPipe`（`L1952` 返回 `Err(CoreError::InvalidConfig)`）。
   - **隔离对照实测**（`probe_sustained_holder_failure_variant`）：无并发负载单调 `no_drain` 10/10 `Ok`、`with_drain` 10/10 `Ok`；在完整 `a_sustained_holder` 流程中仅给 `quick`/`again` 加上 `cat >/dev/null;` 后，**5/5 连续通过**。同型未排空 stdin 的前序旧用例尚有 `L3517/L3593/L3794/L3917/L4495`。
2. **`supervisor::tests::reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers`**：
   - 全量 `--lib` 跑通过，单独跑在 `L4345`（`assert!(pending_reaps_len() >= 1)`) 失败。
   - **源码定位**：第九轮在 `reaper_loop` 中将轮询项先从 `state.pending` 弹出并计入 `in_flight_reaps`，锁外非阻塞 `try_wait` 后再回入队列；当 `L4338` 观察到 `pb` 退出跳出循环时，若 `ca` 恰好处于 `in_flight_reaps == 1` 窗口，`pending_reaps_len()`（只读 `state.pending.len()`）瞬时为 `0`，而 `outstanding_children_count()` 为 `1`。

## 6. 残留与清理核验

- 复验前、复验后、`probe` 后与清理后分别执行 `ps -u zhn-vu -o pid,ppid,stat,comm` 与 `ls -la /tmp | grep pc08a`：仅存在 `systemd`/`sshd`/`bash`/`ps`，0 僵尸进程、0 遗留子进程、0 `/tmp/pc08a*` 残留。
- 虚机内已执行 `rm -rf ~/pc08a-linux1-verify` 并确认 `~/` 恢复基线；Windows `~/source/pCryoxy` 与 `~/source/pCryoxy.wt/antigravity-pc08a-linux1` `git status --porcelain` 均为空。
