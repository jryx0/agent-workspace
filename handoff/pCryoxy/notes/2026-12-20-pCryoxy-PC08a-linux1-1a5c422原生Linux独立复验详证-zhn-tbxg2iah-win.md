---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
---

# 08 · PC-08a-linux1 · 1a5c422 原生 Linux 独立复验详证

依据 [G 复审 `71e225d`](../2026-12-20-G复审08落锁与09重启归属-hzh-mac-b.md) 及[其详证](../notes/2026-12-20-G复审08落锁与09重启归属-hzh-mac-b.md)第 08 节指令，由原 Antigravity 独立验证会话 `#pc08a-linux1-verify` 对 `1a5c422fe6392a52bb2c257397b185849b08c9cf` 执行离线原生 Ubuntu x86_64 复验。未修改 `#pc08a-linux1` 认领、产品代码、锁、测试或忽略规则，未合入、结卡或部署。

## 1. T2 自检与宿主完整性审计

- **自检与锁处置**：经所有者明确授权，将 `2026-12-20 08:41:21` 遗留 0 字节 `C:\Users\Zhn_X\.agent-tools\run\git.lock` 归档为 `git.lock.stale-20261220-1042`（确认无活跃 `git`/`ssh`/`bash` 进程）。锁保护拉取共享仓至 `71e225d`（写入前复拉至 `d9f6afe`）。`startup-check.sh --project pCryoxy` 退出 `0`（`RULES v4.0.2`、`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3`、`PROJECT_HOOK(pCryoxy): OK`）。
- **分支与远端一致**：`pCryoxy` 主仓（`agent/antigravity/pc18b-fix1`）与工作树 `antigravity-pc08a-linux1`（`1a5c422`）`git status --porcelain` 均为空。`git rev-parse 1a5c422`、`origin` 与 `github` `ls-remote refs/heads/agent/antigravity/pc08a-linux1` 均为 `1a5c422fe6392a52bb2c257397b185849b08c9cf`。
- **增量与安全扫描**：`git diff --stat c7e39d1..1a5c422` 仅 `contracts/core-lock.json`（`+7/-1`）与 `crates/core-updater/src/core_version/tests.rs`（`+67/-2`，合计 `+71/-3`）；`git diff --check c7e39d1..1a5c422` 退出 `0`。`gitleaks git --no-banner --log-opts="c7e39d1..1a5c422"`（1 提交）与 `--log-opts="60d5e50..1a5c422"`（15 提交）均退出 `0`、0 泄漏。

## 2. 原生环境与前后 SHA-256 核对

- **VM 基线**：Hyper-V `ubuntu-24045-server.mshome.net`（`172.24.15.213`，MAC `00-15-5d-28-8a-0c`），`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux`，`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`，`vm.memfd_noexec = 0`（前后均未修改）。
- **离线工具链**：`rustc 1.100.0 (0ef1bc386 2026-11-09)`、`cargo 1.100.0 (3acc79c0c 2026-11-05)`、`zig 0.16.0`（`-target x86_64-linux-gnu.2.39`）与本地 Cargo `registry/{index,cache}` 经 SSH 管道离线落入 `0700` `~/pc08a-linux1-verify`。全程 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`unset PC07_XRAY_BIN`（实测 `PC07_XRAY_BIN=UNSET`），未下载或执行 `xray`。

| 文件 | 宿主 `1a5c422` SHA-256 | VM 跑前 SHA-256 | VM 跑后 SHA-256 |
|---|---|---|---|
| `contracts/core-lock.json` | `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6` | 一致 | 一致 |
| `crates/core-updater/src/core_version/tests.rs` | `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23` | 一致 | 一致 |
| `crates/plugin-xray/src/supervisor.rs` | `bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0` | 一致 | 一致 |
| `Cargo.lock` | `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd` | 一致 | 一致 |

## 3. 原生复验实测矩阵与 `PinnedUnverified` 命中断言

### 3.1 锁输入与编译期嵌入实证（对齐 `71e225d` §08 第 3 条）

- `python3` 解析 `contracts/core-lock.json` 唯一 `linux`/`x86_64` 资产：`abi = "unknown"`、`filename = "Xray-linux-64.zip"`、`size = 16754078`、`sha256 = "b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82"`、`executable.path = "xray"`、`executable.size = 35434620`、`executable.sha256 = "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"`（64 位合法十六进制，断言 `LOCK_INPUT_PROOF=OK`）。
- 针对编译产物 `target/debug/build/plugin-xray/fec4728bb593cfa0/out/plugin_xray-fec4728bb593cfa0` 执行 `grep -a -c 'e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d'`，返回 `EMBEDDED_SHA256_MATCH_COUNT=1`。结合 `supervisor.rs` L78–89/108–110/2508–2532 与 `capabilities.rs` L136–148，证实 `CORE_LOCK` 已将新 Linux 可执行钉编译进 `plugin-xray`，`linux_executable_pin_present() == true` 确切命中 `PinnedUnverified` 分支且全局 `capabilities()` 仍关闭 `BALANCER_OVERRIDE`。

### 3.2 命令、退出码与计数汇总

| 序号 | 命令（均带 `RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true`，`PC07_XRAY_BIN` 未设） | 退出码 | 结果（passed / failed / ignored） |
|---:|---|---:|---|
| 1 | `cargo fmt --all -- --check` | 0 | 通过（0s） |
| 2 | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 0 | 通过（冷编 13s / 热编 0s） |
| 3 | `cargo test --locked --offline -p core-updater --lib core_version::tests::real_core_lock_baseline_matches_supervisor_and_enforces_target_pins -- --exact --nocapture` | 0 | `1 / 0 / 0`（48 filtered out，冷编 12s / 热编 0s） |
| 4 | `cargo test --locked --offline -p plugin-xray --lib supervisor::tests::b1_gate_matches_the_lock_state_not_a_hardcoded_one -- --exact --nocapture` | 0 | `1 / 0 / 0`（115 filtered out，冷编 3s / 热编 1s） |
| 5 | `cargo test --locked --offline -p plugin-xray --lib supervisor::tests::hot_conversion_gate_three_states_are_exhaustive -- --exact --nocapture` | 0 | `1 / 0 / 0`（115 filtered out，0s） |
| 6 | `cargo test --locked --offline -p core-updater --lib` | 0 | `49 / 0 / 0`（0.63s） |
| 7 | `cargo test --locked --offline -p plugin-xray --lib` | 0 | `109 / 0 / 7`（12.05s） |
| 8 | `cargo test --locked --offline -p plugin-xray --test linux_core` | 0 | `1 / 0 / 5`（2s） |
| 9 | `cargo test --locked --offline -p plugin-xray --lib sealed_memfd -- --nocapture` | 0 | `1 / 0 / 0`（115 filtered out，0s） |

## 4. 完整保留忽略清单（7 + 5，不等同于 B1-4 真核 5 + 1）

- **`plugin-xray --lib -- --list --ignored`（7 项，未设 `PC07_XRAY_BIN`、未运行）**：
  1. `config::tests::pinned_core_accepts_default_fingerprint_and_user_agent`
  2. `config::tests::pinned_core_accepts_redacted_node_route_as_blackhole`
  3. `config::tests::pinned_core_accepts_structured_dns_and_reject_route`
  4. `config::tests::pinned_dns_never_falls_back_to_direct_when_proxy_rejects`
  5. `supervisor::tests::concurrent_conversions_never_lose_their_output`
  6. `supervisor::tests::converter_returns_official_protobuf_without_touching_disk`
  7. `supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`
- **`plugin-xray --test linux_core -- --list --ignored`（5 项，未设 `PC07_XRAY_BIN`、未运行）**：
  1. `a_silent_core_is_deadlined_without_blocking_on_read`
  2. `concurrent_conversions_stay_intact`
  3. `conversion_semantics_for_the_four_request_classes`
  4. `conversions_refusing_bad_inputs`
  5. `sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`

## 5. 清理与未覆盖边界

- **零残留核对**：VM 执行 `rm -rf ~/pc08a-linux1-verify` 后 `ls -la ~` 恢复基线，`/tmp` 无 `pc08a*`，`/usr/sbin/sysctl -n vm.memfd_noexec` 仍为 `0`，`ps -u zhn-vu` 无遗留子进程；Win 侧 `C:\Users\Zhn_X\.agent-tools\run\pc08a-linux1-verify-tmp` 已彻底删除，`pCryoxy` 主仓与 `antigravity-pc08a-linux1` 工作树保持零改动。
- **未覆盖与待批边界**：B1-4 真核 `5+1` 须另批授权；控制更新与重放、Windows 原生全库、最新主干组合树统一门禁（含 `pnpm`）及整卡终审仍待后段。
