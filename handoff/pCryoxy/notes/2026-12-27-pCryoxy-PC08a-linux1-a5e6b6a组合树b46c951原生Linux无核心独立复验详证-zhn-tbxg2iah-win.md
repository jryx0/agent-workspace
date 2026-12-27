---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
---

# 08 · PC-08a-linux1 · a5e6b6a 组合树 b46c951 原生 Linux 无核心独立复验详证

依据 [G 复审 `94d438c`](../2026-12-27-G复审08期限通过与09初始化失败清场退修-hzh-mac-b.md) 及所有者 2026-12-27 22:45 UTC+8 显式批准（`批准`）执行，沿用原独立验证会话 `#pc08a-linux1-verify`（不写产品、不改 `#pc08a-linux1` 认领、不改锁/测试/`#[ignore]`）。按所有者常设提交/推送授权直接持锁提交并双推脱敏验证记录至共享仓。

## 1. T2 自检、对象区分与 10 文件 SHA-256

- **T2 与共享仓**：`startup-check.sh --project pCryoxy` 退出 `0`（`RULES v4.0.2`、`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3`、`PROJECT_HOOK(pCryoxy): OK`）；拉取共享仓至 `94d438c`。
- **原提交与组合树分列**：
  - 候选提交：`agent/antigravity/pc08a-linux1` @ `a5e6b6a093097eac4d48793c1c198f09d3d7a663`（唯一父 `dc877025ecf567a94cfdcd68a70e3fc3eca67814`，树 `04bbc51742637c36761ac935593140fda1dd5550`；`origin` 与 `github` `ls-remote` 均为 `a5e6b6a093097eac4d48793c1c198f09d3d7a663`）。`pCryoxy` 主仓与 `antigravity-pc08a-linux1` 工作树均干净；`git diff --check 0324ba3..a5e6b6a` 退出 `0`；`gitleaks`（`0324ba3..a5e6b6a` 2 提交、`60d5e50..a5e6b6a` 22 提交）均为 `0` 泄漏。
  - 只读组合树：`git merge-tree --write-tree a5e6b6a d352ca2` 得 **`b46c951c9e80ff6d493a63da23adb4753342059c`**（与 G `94d438c` 逐位一致；未建合并提交，经 `git archive` 原样送入 VM）。

| 文件 | `a5e6b6a` / `b46c951` SHA-256 | VM 跑前 | VM 跑后 |
|---|---|---|---|
| `Cargo.toml` | `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701` | 一致 | 一致 |
| `Cargo.lock` | `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd` | 一致 | 一致 |
| `contracts/core-lock.json` | `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6` | 一致 | 一致 |
| `crates/core-updater/src/core_version/tests.rs` | `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23` | 一致 | 一致 |
| `crates/plugin-xray/Cargo.toml` | `9d25e80d22469b1d5945867306bc2e14ecde234a84b4ffc77d4b7f407d04a27d` | 一致 | 一致 |
| `crates/plugin-xray/src/capabilities.rs` | `6d8b9ac74f414809e47c842886e5a6b1525fd36eb51be74d42062216e04e625a` | 一致 | 一致 |
| `crates/plugin-xray/src/lib.rs` | `33a32815039beecc62437f6c82d6585342f4b6e4f560d2e12e877701586a4620` | 一致 | 一致 |
| `crates/plugin-xray/src/rpc.rs` | `e5b39110d42fc51a77473ee258f9e0122ef78b54519c99c306bfbd115fa81b5f` | 一致 | 一致 |
| `crates/plugin-xray/src/supervisor.rs` | `6c041808bde7206e695200a63c164024ea971c2d792b9b8640834cafc5738809` | 一致 | 一致 |
| `crates/plugin-xray/tests/linux_core.rs` | `536484851aaa6957d36a935b223920b563c53893c79b3707e0bbd36f3da0d279` | 一致 | 一致 |

## 2. 原生环境与外层嵌套组隔离实证

- **VM 基线**：Hyper-V `ubuntu-24045-server.mshome.net`（`172.18.34.183`，MAC `00-15-5d-28-8a-0c`），`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux`，`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`，`vm.memfd_noexec = 0`（前后未改）。离线 `rustc 1.100.0`、`cargo 1.100.0`、`zig 0.16.0`（`-target x86_64-linux-gnu.2.39`）与 Cargo 缓存；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN=UNSET`，未转运或运行真核。
- **外层嵌套组隔离前置与跑后核验**：
  - 前置探针 `systemd-run --user --scope --unit=pc08a-nested-probe --property=RuntimeMaxSec=3s --property=TimeoutStopSec=2s --property=KillMode=control-group` 派生 `setsid sleep 60`（`NESTED_PID=93243`），3s 超时（`RC_A=143`）后确认 `OPTION_A_NESTED_ALIVE=FALSE`、`NO_SLEEP_LEFTOVER`。
  - 整批复验在 `pc08a-verify-93617.scope`（`0::/user.slice/user-1000.slice/user@1000.service/app.slice/pc08a-verify-93617.scope`，`RuntimeMaxSec=600s`、`TimeoutStopSec=5s`、`KillMode=control-group`）内完成，退出 `rc=0` 后核实 `CGROUP_PROCS_REMAINING=0` 且 unit 已销毁。

## 3. 完整离线无核心复验矩阵（均 `rc=0`，相对 `0324ba3` 新增 11 项全通过）

| 序号 | 命令（均在 `pc08a-verify-93617.scope` 内、`PC07_XRAY_BIN=UNSET`） | 退出码 | 结果（passed / failed / ignored） | 耗时 |
|---:|---|---:|---|---:|
| 1 | `cargo fmt --all -- --check` | 0 | 通过 | 1s |
| 2 | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 0 | 通过 | 15s |
| 3 | `cargo test --locked --offline -p core-updater --lib` | 0 | `49 / 0 / 0` | 15s（测试 0.78s） |
| 4 | `cargo test --locked --offline -p plugin-xray --lib` | 0 | `137 / 0 / 9`（总计 146，含新增 11 例） | 44s（测试 38.45s） |
| 5 | `cargo test --locked --offline -p plugin-xray --test linux_core` | 0 | `1 / 0 / 5`（`field_rule_wire_numbers_...`） | 0s |
| 6 | `cargo test --locked --offline -p plugin-xray --lib supervisor::tests::parent_death_pdeathsig_isolated_topology_s1_to_s6 -- --exact --nocapture` | 0 | `1 / 0 / 0`（145 filtered out） | 20s（测试 19.72s） |
| 7 | `cargo test --locked --offline -p plugin-xray --lib supervisor::tests::b1_gate_matches_the_lock_state_not_a_hardcoded_one -- --exact --nocapture` | 0 | `1 / 0 / 0`（145 filtered out） | 0s |
| 8 | `cargo test --locked --offline -p plugin-xray --lib supervisor::tests::sealed_memfd_refuses_every_mutation_path -- --exact --nocapture` | 0 | `1 / 0 / 0`（145 filtered out） | 0s（0.01s） |
| 9 | `cargo test --locked --offline -p core-updater --lib -- --list --ignored` | 0 | `0 tests` | 0s |
| 10 | `cargo test --locked --offline -p plugin-xray --lib -- --list --ignored` | 0 | `9 tests` | 0s |
| 11 | `cargo test --locked --offline -p plugin-xray --test linux_core -- --list --ignored` | 0 | `5 tests` | 0s |

## 4. 完整默认忽略清单（`0 + 9 + 5`，均保留 `#[ignore]` 未运行）

- **`core-updater --lib`（0 项）**。
- **`plugin-xray --lib`（9 项）**：
  1. `config::tests::pinned_core_accepts_default_fingerprint_and_user_agent`
  2. `config::tests::pinned_core_accepts_redacted_node_route_as_blackhole`
  3. `config::tests::pinned_core_accepts_structured_dns_and_reject_route`
  4. `config::tests::pinned_dns_never_falls_back_to_direct_when_proxy_rejects`
  5. `supervisor::tests::concurrent_conversions_never_lose_their_output`
  6. `supervisor::tests::converter_returns_official_protobuf_without_touching_disk`
  7. `supervisor::tests::real_core_phase_trace_matches_deadline_or_beats_zero_tolerance`
  8. `supervisor::tests::real_core_s3_parent_death_during_output_write_kills_verified_child`
  9. `supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`
- **`plugin-xray --test linux_core`（5 项）**：
  1. `a_silent_core_is_deadlined_without_blocking_on_read`
  2. `concurrent_conversions_stay_intact`
  3. `conversion_semantics_for_the_four_request_classes`
  4. `conversions_refusing_bad_inputs`
  5. `sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`

## 5. 清理与分列保留边界

- **零残留**：VM 跑后 10 文件 `sha256sum` 全一致、`CGROUP_PROCS_REMAINING=0`、`vm.memfd_noexec=0`、`/tmp` `TMP_CLEAN`、`ps -u zhn-vu` 无残留；`rm -rf ~/pc08a-linux1-verify` 后 `~` 恢复基线；Win 临时目录已删（`tmp_exists=False`），`pCryoxy` 与工作树零改动。
- **分列与保留**：历史 [`f95a99a`](2026-12-27-pCryoxy-PC08a-linux1-0324ba3组合树b2080cf原生Linux无核心独立复验-zhn-tbxg2iah-win.md)（`0324ba3`/`b2080cf` `125/1/9`、`linux_core` 未达）及 [`8dec784`](2026-12-21-pCryoxy-PC08a-linux1-B1-4真核5加1原生Linux独立复验-zhn-tbxg2iah-win.md)（真核 5 过、旧库内断管退出 `101`、另项集成预算 `204.708 ms` 与实际 `327.871 ms`）均单独列示；B1-4 真核、控制更新与重放、Windows 全库、最新组合树统一门禁（含 `pnpm`）及 G 终审仍待后段，热转换全局关闭。
