---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
---

# 08 · PC-08a-linux1 · 0324ba3 组合树 b2080cf 原生 Linux 无核心独立复验详证

依据 [G 复审 `45c6761`](../2026-12-27-G复审08清场静审通过与09首例设计裁定-hzh-mac-b.md) 及所有者 2026-12-27 20:40 UTC+8 显式批准（`批准`）执行，沿用原独立验证会话 `#pc08a-linux1-verify`（不写产品、不改 `#pc08a-linux1` 认领、不改锁/测试/`#[ignore]`）。按所有者常设提交/推送授权直接持锁提交并同步脱敏验证记录至共享仓。

## 1. T2 自检、对象区分与 9 文件 SHA-256

- **T2 与共享仓**：`startup-check.sh --project pCryoxy` 退出 `0`（`RULES v4.0.2`、`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3`、`PROJECT_HOOK(pCryoxy): OK`）。
- **原提交与组合树分列**：
  - 候选提交：`agent/antigravity/pc08a-linux1` @ `0324ba3ce6e47cc16fd7dd39b65972de71ad48da`（唯一父 `f5e0cee74d9dce729cadd8636c82eb5de12c7546`，树 `75969574d8e6f875e1f37875ae96040b8d9794f6`；`origin` `ls-remote` 一致，`github` 因本机代理 `127.0.0.1` 不可达未绕过）。`pCryoxy` 主仓（`2efc399`）与工作树 `antigravity-pc08a-linux1`（`0324ba3`）均干净；`git diff --check 1a5c422..0324ba3` 为 `0`；`gitleaks`（`1a5c422..0324ba3` 5 提交、`60d5e50..0324ba3` 20 提交）均为 `0` 泄漏。
  - 只读组合树：`git merge-tree --write-tree 0324ba3 d352ca2` 得 **`b2080cf670f0156e20ebc2a74e2b2f18057faa73`**（与 G `45c6761` 逐位一致；未建合并提交，经 `git archive` 原样送入 VM）。`0324ba3` 与 `b2080cf` 仅差主干 5 个非重叠文件（`crates/secure-store/src/lib.rs`、`docs/01-需求总表.md`、`docs/02-任务卡总表.md`、`docs/audit.md`、`tools/check-cards.mjs`）。

| 文件 | `0324ba3` / `b2080cf` SHA-256 | VM 跑前 | VM 跑后 |
|---|---|---|---|
| `Cargo.lock` | `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd` | 一致 | 一致 |
| `contracts/core-lock.json` | `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6` | 一致 | 一致 |
| `crates/core-updater/src/core_version/tests.rs` | `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23` | 一致 | 一致 |
| `crates/plugin-xray/Cargo.toml` | `9d25e80d22469b1d5945867306bc2e14ecde234a84b4ffc77d4b7f407d04a27d` | 一致 | 一致 |
| `crates/plugin-xray/src/capabilities.rs` | `6d8b9ac74f414809e47c842886e5a6b1525fd36eb51be74d42062216e04e625a` | 一致 | 一致 |
| `crates/plugin-xray/src/lib.rs` | `33a32815039beecc62437f6c82d6585342f4b6e4f560d2e12e877701586a4620` | 一致 | 一致 |
| `crates/plugin-xray/src/rpc.rs` | `e5b39110d42fc51a77473ee258f9e0122ef78b54519c99c306bfbd115fa81b5f` | 一致 | 一致 |
| `crates/plugin-xray/src/supervisor.rs` | `51b2826b4c77c964d0e36bf0ead2eb627b0c0ad87eebecfeef667ce3923a0638` | 一致 | 一致 |
| `crates/plugin-xray/tests/linux_core.rs` | `536484851aaa6957d36a935b223920b563c53893c79b3707e0bbd36f3da0d279` | 一致 | 一致 |

## 2. 原生环境与外层嵌套组隔离实证

- **VM 基线**：Hyper-V `ubuntu-24045-server.mshome.net`（`172.18.34.183`，MAC `00-15-5d-28-8a-0c`），`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux`，`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`，`vm.memfd_noexec = 0`（前后未改）。离线 `rustc 1.100.0`、`cargo 1.100.0`、`zig 0.16.0`（`-target x86_64-linux-gnu.2.39`）与 Cargo 缓存；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN=UNSET`，未转运或运行任何真核。
- **外层嵌套组隔离前置探测**：
  - 方案 A（`systemd-run --user --scope --unit=pc08a-nested-probe --property=RuntimeMaxSec=3s --property=TimeoutStopSec=2s --property=KillMode=control-group`）：在独立 cgroup v2 scope（`0::/user.slice/user-1000.slice/user@1000.service/app.slice/pc08a-nested-probe.scope`）内派生 `setsid sleep 60`（`NESTED_PID=88283`），3s 超时退出码 `143` 后复核 `OPTION_A_NESTED_ALIVE=FALSE` 且 `NO_SLEEP_LEFTOVER`。
  - 方案 B（`unshare --user --map-root-user --pid --fork --mount-proc --kill-child=SIGKILL`）因 Ubuntu 24.04 限制 `uid_map` 返回 `Operation not permitted`（`RC_B=1`），故采用经实证的方案 A `systemd-run --user --scope` 包裹整批复验（`pc08a-verify-88703.scope`，`RuntimeMaxSec=600s`、`TimeoutStopSec=5s`、`KillMode=control-group`）。

## 3. 实测命令汇总与失败原始输出

| 序号 | 命令（均在 `pc08a-verify-88703.scope` 内、`PC07_XRAY_BIN=UNSET`） | 退出码 | 结果（passed / failed / ignored） | 耗时 |
|---:|---|---:|---|---:|
| 1 | `cargo fmt --all -- --check` | 0 | 通过 | 1s |
| 2 | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 0 | 通过 | 12s |
| 3 | `cargo test --locked --offline -p core-updater --lib` | 0 | `49 / 0 / 0` | 13s（测试 0.60s） |
| 4 | `cargo test --locked --offline -p plugin-xray --lib` | 101 | `125 / 1 / 9` | 29s（测试 25.53s） |

- **库内新增隔离与门禁通过项**：`isolated_group::*` 全部 9 项（`isolated_group_clean_success_passes`、`isolated_group_nonzero_exit_reports_failed_cleanup`、`isolated_group_scan_unavailable_never_passes`、`isolated_group_success_with_residual_is_cleaned_then_fails`、`isolated_group_timeout_cleans_then_reaps_direct_bounded`、`isolated_group_wait_error_still_cleans`、`join_handle_bounded_hands_back_blocked_helper`、`pgrp_scan_distinguishes_unavailable_live_unreaped_and_gone`、`pipe_holding_reader_times_out_then_settles_after_writer_close`）、`b1_gate_matches_the_lock_state_not_a_hardcoded_one` 与 `sealed_memfd_refuses_every_mutation_path` 均 `ok`。
- **唯一失败原始输出（`parent_death_pdeathsig_isolated_topology_s1_to_s6` 场景 `s2b_1`）**：

```text
thread 'supervisor::tests::parent_death_pdeathsig_isolated_topology_s1_to_s6' (92154) panicked at crates/plugin-xray/src/supervisor.rs:9801:17:
s2b_1 must reap >=1 child killed by SIGKILL(9)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
test supervisor::tests::parent_death_pdeathsig_isolated_topology_s1_to_s6 ... FAILED
...
---- supervisor::tests::parent_death_pdeathsig_isolated_topology_s1_to_s6 stdout ----

thread 'supervisor::tests::parent_death_pdeathsig_isolated_topology_s1_to_s6' (92135) panicked at crates/plugin-xray/src/supervisor.rs:9845:13:
isolated parent-death scenario s2b_1 failed: classes=["child_failed"] report=IsolatedRunReport { exit: Exited(ExitStatus(unix_wait_status(25856))), before_cleanup: Empty, cleanup: PgrpCleanup { kill: Exited(Some(0)), direct: None, after: Empty, sentinel: Ok(ExitStatus(unix_wait_status(9))) } }

test result: FAILED. 125 passed; 1 failed; 9 ignored; 0 measured; 0 filtered out; finished in 25.53s
```

- **9 项默认忽略清单（`plugin-xray --lib`，均保留 `#[ignore]` 未运行）**：
  1. `config::tests::pinned_core_accepts_default_fingerprint_and_user_agent`
  2. `config::tests::pinned_core_accepts_redacted_node_route_as_blackhole`
  3. `config::tests::pinned_core_accepts_structured_dns_and_reject_route`
  4. `config::tests::pinned_dns_never_falls_back_to_direct_when_proxy_rejects`
  5. `supervisor::tests::concurrent_conversions_never_lose_their_output`
  6. `supervisor::tests::converter_returns_official_protobuf_without_touching_disk`
  7. `supervisor::tests::real_core_phase_trace_matches_deadline_or_beats_zero_tolerance`
  8. `supervisor::tests::real_core_s3_parent_death_during_output_write_kills_verified_child`
  9. `supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`
- **未达步骤**：因 `plugin-xray --lib` 单次退出 `101` 中止，未继续执行 `--test linux_core`、独立 `isolated_group`/`sealed_memfd` 单跑及 `--list --ignored`（9 项已从 `--lib` 完整输出核实）。

## 4. 清理与分列保留边界

- **零残留**：VM 跑后 9 文件 `sha256sum` 全一致、`vm.memfd_noexec=0`、`/tmp` `TMP_CLEAN`、`ps -u zhn-vu` 无遗留进程；`rm -rf ~/pc08a-linux1-verify` 后 `~` 恢复基线；Win 临时目录已删（`tmp_exists=False`），`pCryoxy` 与工作树零改动。
- **分列与保留**：历史 [`8dec784`](2026-12-21-pCryoxy-PC08a-linux1-B1-4真核5加1原生Linux独立复验-zhn-tbxg2iah-win.md) 真核 5 过、旧库内断管退出 `101`、另项集成预算 `204.708 ms` 与实际 `327.871 ms` 仍单独列示；B1-4 P1 保留、真核另批、热转换全局关闭；本轮 `s2b_1` 失败与 `linux_core` 未达交 G 裁定。
