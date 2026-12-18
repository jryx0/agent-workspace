---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
---

# 08 · PC-08a-linux1 第十一轮原生 Linux 独立复验详证

依据 [G 复审 §08](../2026-12-18-G复审08十一轮与09接口分段签署-hzh-mac-b.md) 及 [G 复审详证](2026-12-18-G复审08十一轮与09接口分段签署-hzh-mac-b.md)，并对照实施方证据 [`7fc1c31`](2026-12-17-PC08a-linux1十一轮回收测试同步详证-zhn-tbxg2iah-win.md)，在独立原生 Linux x86_64 环境完成对 `agent/antigravity/pc08a-linux1` 第十一轮冻结候选的离线只读复验。

## 1. 候选冻结对象与宿主侧完整性核验

- **分支与提交**：`agent/antigravity/pc08a-linux1` @ `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- **父提交 / 基座 / 树摘要**：`1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b` / `33cb8242f11378f5664544383374fbc207de2820` / `eac3488ae23aa71ff7d527cea8a39a824a8a96a7`
- **双远端一致**：`origin`（Gitee）与 `github` `git ls-remote refs/heads/agent/antigravity/pc08a-linux1` 均为 `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- **关键文件 SHA-256（宿主与虚机复验前后完全一致）**：
  - `crates/plugin-xray/src/supervisor.rs`：`bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0`
  - `Cargo.lock`：`2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd`
  - `contracts/core-lock.json`：`ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`
- **宿主差异与密钥扫描**：
  - `git diff --stat 1ddd5c9..c7e39d1`：仅 `crates/plugin-xray/src/supervisor.rs | 488 ++++++++++++++++++++++++++++++-----`（`+426/-62`）
  - `git diff --check 1ddd5c9..c7e39d1`、`33cb824..c7e39d1`、`60d5e50..c7e39d1`：均退出 `0`
  - `gitleaks git --log-opts="1ddd5c9..c7e39d1"`（1 提交 17.33 KB）、`33cb824..c7e39d1`（5 提交 133.12 KB）、`60d5e50..c7e39d1`（14 提交 352.34 KB）：均 `no leaks found`
  - `unsafe` 统计：Linux 仅 `mod sealed_memfd` 4 处（L271/L278/L285/L295），测试 0 `unsafe`

## 2. 原生 Linux 虚机环境与零安装离线暂存

- **虚机系统**：Hyper-V Ubuntu 24.04.5 LTS（`ubuntu-24045-server`），`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec 2 12:32:28 UTC 2026 x86_64`
- **CPU / glibc / 策略**：8 vCPU（`Intel(R) Core(TM) Ultra 9 285H`，`Hypervisor vendor: Microsoft`）、`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`、`vm.memfd_noexec = 0`
- **隔离边界**：虚机内未安装系统包（无 `apt` / `rustup` / 联网下载），未克隆 `~/.agent-shared`，未复制 `config/`，未写入 `~/.ssh/authorized_keys`；仅从宿主离线工具链将 Linux `rustc 1.100.0 (0ef1bc386 2026-11-09)`、`cargo 1.100.0 (3acc79c0c 2026-11-05)`、`rustfmt 1.11.0-stable`、`clippy 0.1.100`、`zig 0.16.0`（`cc`/`ar` 临时包装映射到 `x86_64-linux-gnu.2.39`）与 Cargo 离线 `registry/{index,cache}` 流式暂存至虚机 `0700` 目录 `~/pc08a-linux1-verify/`，全程 `RUSTUP_AUTO_INSTALL=0`、`--locked --offline`、未设 `PC07_XRAY_BIN`。

## 3. 第十一轮原生实测矩阵（53/53 执行项全过，退出码 0）

| 门禁 / 用例 | 命令与范围 | 实测结果 | 退出码 |
|---|---|---|---:|
| 离线编译检查 | `cargo check --locked --offline -p plugin-xray --all-targets --all-features` | 通过（19.88s） | 0 |
| 格式门禁 | `cargo fmt -p plugin-xray -- --check` | 通过（0.17s） | 0 |
| 严格 Clippy | `cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 通过（3.16s，0 告警） | 0 |
| 单元测试全量（3 轮连跑） | `cargo test --locked --offline -p plugin-xray --lib` × 3 | **3/3 全过**：`109 passed; 0 failed; 7 ignored`（16.49s / 12.73s / 12.96s） | 0 |
| `linux_core` 集成 | `cargo test --locked --offline -p plugin-xray --test linux_core` | `1 passed; 0 failed; 5 ignored`（`field_rule_wire_numbers_match_the_locked_upstream_definition` ok） | 0 |
| 6 项 `sealed_memfd` | `sealed_snapshot_is_executable_via_fd`、`sealed_memfd_refuses_every_mutation_path`、`sealed_elf_refuses_write_and_truncate_while_executing`、`snapshot_refuses_on_seal_failure_without_fallback`、`noexec_memfd_policy_refuses_execution_without_changing_sysctl`、`snapshot_refusal_creates_no_child` | **6/6 全过**；`sysctl vm.memfd_noexec = 0` 未被修改 | 0 |
| 第九轮 3 项屏障（5 轮连跑） | `reaper_startup_failure_blocks_concurrent_conversion_and_leaves_no_orphan`、`reaper_delayed_child_does_not_block_peer_child_or_worker_join_and_recovers_without_new_traffic`、`reaper_capacity_reserves_admitted_and_in_flight_entries_strictly_at_cap` | **15/15 连续通过**；每轮均输出全零归位（`pending=0 joins=0 outstanding=0 in_flight=0 stopped=true`），退避 `[10, 20, 40, 80, 160, 160]`，cap=`64` | 0 |
| 原两失败项 + 十一轮回归 + 有界 join（各 5 轮单跑） | `a_sustained_holder_still_admits_and_recovers_later`、`reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers`、`reaper_sync_waits_for_post_reap_accounting_without_false_failure_or_deadlock`、`join_worker_bounded_tracks_and_joins_unfinished_handle_after_deadline` | **20/20 连续通过**；`reaper_sync_waits_...` 每轮均输出 `ROUND11_REAP_SYNC ok case1_mid=2->1 case2_mid=2->1 timeout_unblocked=true unwind_released=true pending=0 in_flight=0 joins=0 stopped=true` | 0 |
| 前序 5 项回收/超时（单跑） | `a_reap_past_deadline_takes_over_and_collects_the_child`、`reap_retains_responsibility_across_kill_try_wait_spawn_and_wait_failures`、`a_silent_child_is_deadlined_killed_and_reaped`、`reaper_exit_race_does_not_strand_new_child_without_new_traffic`、`reaper_spawn_fault_refuses_before_spawn_and_pending_cap_blocks_admission` | **5/5 全过** | 0 |

## 4. 保持 `ignored` 的真核 / 门控清单（未执行）

- `--lib`（7 项）：`config::tests::pinned_core_accepts_default_fingerprint_and_user_agent`、`config::tests::pinned_core_accepts_redacted_node_route_as_blackhole`、`config::tests::pinned_core_accepts_structured_dns_and_reject_route`、`config::tests::pinned_dns_never_falls_back_to_direct_when_proxy_rejects`、`supervisor::tests::concurrent_conversions_never_lose_their_output`、`supervisor::tests::converter_returns_official_protobuf_without_touching_disk`、`supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`
- `--test linux_core`（5 项）：`a_silent_core_is_deadlined_without_blocking_on_read`、`concurrent_conversions_stay_intact`、`conversion_semantics_for_the_four_request_classes`、`conversions_refusing_bad_inputs`、`sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`

## 5. 残留与清理核验

- 复验前后均核对虚机内三文件 SHA-256 与宿主完全一致、`sysctl vm.memfd_noexec = 0` 未被改动。
- 复验后与清理后分别执行 `ps -u zhn-vu -o pid,ppid,stat,comm` 与 `ls -la /tmp | grep pc08a`：仅存在 `systemd`/`sshd`/`bash`/`ps`，0 僵尸进程、0 遗留子进程、0 `/tmp/pc08a*` 残留。
- 虚机内已执行 `rm -rf ~/pc08a-linux1-verify` 并确认 `~/` 恢复基线；宿主临时鉴权与日志目录已全部删除；Windows `~/source/pCryoxy` 与 `~/source/pCryoxy.wt/antigravity-pc08a-linux1` `git status --porcelain` 均为空。

## 6. 保留边界

- 原实施认领 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1` 保持不变。
- B1 仍未批准；真核测试、生产更新与重放、最新主干组合树门禁及整卡终审保留交 G，本独立复验方未合入、未结卡、未部署。
