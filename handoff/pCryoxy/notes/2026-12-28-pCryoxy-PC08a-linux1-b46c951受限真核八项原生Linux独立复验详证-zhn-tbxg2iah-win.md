---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
---

# 08 · PC-08a-linux1 · b46c951 受限真核八项原生 Linux 独立复验详证

依据 [G 复审 `595263e`](../2026-12-28-G复审08无核心通过与09清场通过待分批实测-hzh-mac-b.md) 及所有者 2026-12-28 10:25 UTC+8 显式批准（`批准`）执行，沿用原独立验证会话 `#pc08a-linux1-verify`（不写产品、不改 `#pc08a-linux1` 认领、不改锁/测试/`#[ignore]`）。按所有者常设提交/推送授权直接持锁提交并双推脱敏验证记录至共享仓。

## 1. T2 自检、对象核对与 10+2 文件 SHA-256

- **T2 与共享仓**：`startup-check.sh --project pCryoxy` 退出 `0`（`RULES v4.0.2`、`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3`、`PROJECT_HOOK(pCryoxy): OK`）；拉取共享仓至 `595263e`。
- **原提交与组合树**：候选 `agent/antigravity/pc08a-linux1` @ `a5e6b6a093097eac4d48793c1c198f09d3d7a663`（唯一父 `dc877025ecf567a94cfdcd68a70e3fc3eca67814`，树 `04bbc51742637c36761ac935593140fda1dd5550`，`origin` 与 `github` `ls-remote` 一致），主仓与工作树均干净；与 Gitee `main d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树为 `b46c951c9e80ff6d493a63da23adb4753342059c`（仅经 `git archive` 传至隔离验证机独占 `0700` 临时根 `~/pc08a-linux1-verify`，未建合并提交）。
- **锁与实物**：核对组合树 `contracts/core-lock.json` 中唯一 `linux`/`x86_64`（`abi="unknown"`）资产为 `Xray-linux-64.zip`（`16754078` 字节）及 `executable` `xray`（`35434620` 字节）。从本机离线缓存传递归档后提取唯一成员 `xray`（设 `0700` 供自建副本测试），全程未执行 `xray version`。

| 逻辑路径 | 字节 | 跑前 SHA-256 | 跑后 SHA-256 |
|---|---:|---|---|
| `Cargo.toml` | — | `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701` | 一致 |
| `Cargo.lock` | — | `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd` | 一致 |
| `contracts/core-lock.json` | — | `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6` | 一致 |
| `crates/core-updater/src/core_version/tests.rs` | — | `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23` | 一致 |
| `crates/plugin-xray/Cargo.toml` | — | `9d25e80d22469b1d5945867306bc2e14ecde234a84b4ffc77d4b7f407d04a27d` | 一致 |
| `crates/plugin-xray/src/capabilities.rs` | — | `6d8b9ac74f414809e47c842886e5a6b1525fd36eb51be74d42062216e04e625a` | 一致 |
| `crates/plugin-xray/src/lib.rs` | — | `33a32815039beecc62437f6c82d6585342f4b6e4f560d2e12e877701586a4620` | 一致 |
| `crates/plugin-xray/src/rpc.rs` | — | `e5b39110d42fc51a77473ee258f9e0122ef78b54519c99c306bfbd115fa81b5f` | 一致 |
| `crates/plugin-xray/src/supervisor.rs` | — | `6c041808bde7206e695200a63c164024ea971c2d792b9b8640834cafc5738809` | 一致 |
| `crates/plugin-xray/tests/linux_core.rs` | — | `536484851aaa6957d36a935b223920b563c53893c79b3707e0bbd36f3da0d279` | 一致 |
| `$BASE/core/Xray-linux-64.zip` (`mode 600`) | 16754078 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | 一致 |
| `$BASE/core/xray` (`mode 700`) | 35434620 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | 一致 |

## 2. 隔离前置与构建清单验证

- **原生环境**：已登记 Hyper-V 原生 Ubuntu 24.04.5 x86_64 GNU 隔离验证机（内核 `6.8.0-155-generic`、glibc `2.39`、`vm.memfd_noexec = 0`），离线 `rustc 1.100.0`、`cargo 1.100.0`、`zig 0.16.0`（`-target x86_64-linux-gnu.2.39`）与 Cargo 离线缓存；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 跑前未设。
- **控制组与外连隔离实证**：
  - 嵌套组：`systemd-run --user --scope --unit=pc08a-iso-probe --property=RuntimeMaxSec=3s --property=TimeoutStopSec=2s --property=KillMode=control-group` 同时覆盖 `setsid`、哨兵、子壳后代与持管读者（`sleep | cat`），3s 超时（`RC_ISO=143`）后核实 `ZERO_LEFTOVER`。
  - 外连拦截：非 root 用户态下 `systemd` `IPAddressDeny=any` 仅记日志警告不生效、`unshare -r -n` 受 AppArmor `uid_map` 限制（`Operation not permitted`）；故离线以 `zig cc` 编译 `$BASE/bin/no-net-exec`（`PR_SET_NO_NEW_PRIVS` + `SECCOMP_MODE_FILTER`，对 `SYS_socket(AF_INET|AF_INET6|AF_PACKET)` 返回 `EPERM`），在 `pc08a-seccomp-probe.scope` 内实证 `NoNewPrivs: 1`、`Seccomp: 2`、`AF_INET`/`AF_INET6` 均返 `EPERM`、`AF_UNIX` 正常。
- **仅编译目标二进制与核对清单**：仅运行 `cargo test --locked --offline -p plugin-xray --test linux_core --no-run`（`rc=0`，10s）与 `--lib --no-run`（`rc=0`，4s），未重跑默认库、更新器或静态检查；8 项 `-- --list --ignored --exact <名>` 均精确返回 `1 test, 0 benchmarks`。

## 3. 受限真核八项执行记录（单次运行，未自动重试）

每项均在独立 `systemd-run --user --scope`（`RuntimeMaxSec=180s`、`TimeoutStopSec=5s`、`KillMode=control-group`）内经 `$BASE/bin/no-net-exec` 内联传入 `PC07_XRAY_BIN="$BASE/core/xray"` 执行。说明：T1 后因外层脚本 `cgroup.procs` 目录竞态报 `No such file` 修正外层校验行续跑 T2；T2 后因外层脚本 `grep pc08a` 误命中 `$BASE/tmp` 目录名修正后续跑 T3–T6；八个测试本身均无重试。

| 序号 | 目标与精确用例 | 退出码 | 耗时 | 结果（pass/fail/ignore/filtered） | 外层清理 |
|---:|---|---:|---:|---|---|
| T1 | `linux_core::a_silent_core_is_deadlined_without_blocking_on_read` | 0 | 2s（测试 1.49s） | `1 / 0 / 0 / 5` | scope 已销毁 |
| T2 | `linux_core::conversion_semantics_for_the_four_request_classes` | 0 | 2s（测试 1.85s） | `1 / 0 / 0 / 5` | `scope_gone=TRUE` |
| T3 | `linux_core::conversions_refusing_bad_inputs` | 0 | 1s（测试 1.26s） | `1 / 0 / 0 / 5` | `scope_gone=TRUE` |
| T4 | `linux_core::concurrent_conversions_stay_intact` | 0 | 1s（测试 1.01s） | `1 / 0 / 0 / 5` | `scope_gone=TRUE` |
| T5 | `linux_core::sealed_snapshot_execution_survives_replacement_and_refuses_rewrites` | 0 | 2s（测试 1.93s） | `1 / 0 / 0 / 5` | `scope_gone=TRUE` |
| T6 | `lib::supervisor::tests::real_core_s3_parent_death_during_output_write_kills_verified_child` | 255（断连） | — | 中途远端 SSH 断开，未完结（未重试） | 重连核零残留 |
| T7 | `lib::supervisor::tests::real_core_phase_trace_matches_deadline_or_beats_zero_tolerance` | — | — | **未执行** | — |
| T8 | `lib::supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue` | — | — | **未执行** | — |

### 关键观测摘录（脱敏）

- **T1（`a_silent_core_is_deadlined_without_blocking_on_read`）**：
  ```text
  real-core phases: pre-check 333.859231ms, natural 4000-node run 338.775521ms
  real-core phase report: pre-check 333.859231ms, natural 338.775521ms, budget 169.38776ms, deadlined return 169.605458ms, overshoot 217.698µs
  test a_silent_core_is_deadlined_without_blocking_on_read ... ok
  ```
  注：本轮走超时截断返回分支，`4000 标签集合`属快速成功分支、本轮未观测。
- **T6（`real_core_s3_parent_death_during_output_write_kills_verified_child`）**：
  ```text
  === TEST[6]: --lib :: supervisor::tests::real_core_s3_parent_death_during_output_write_kills_verified_child ===
  running 1 test
  running 1 test
  Connection closed by remote host.
  ```
  目标身份、首段与容量、亲缘与存活、信号 9、回收与后续请求均未观测；重连后检查 `user@1000.service` 日志显示新建启动且无任何遗留进程或临时文件。依「无隔离或清场保证即停、余项标未执行、不得自动重试」立即停跑，T7（阶段跟踪）与 T8（原断管 5 秒 `SIGPIPE 13`）均未执行。

## 4. 清场与分列边界

- **零残留**：T6 断连重连后即核 12 文件跑后 `sha256sum` 全一致、`vm.memfd_noexec=0`、`/tmp` 与 `$BASE/tmp` 无 `pc08a*`、无 `xray`/孤儿/僵尸进程；彻底删除 VM `~/pc08a-linux1-verify` 与本机临时目录，产品主仓与工作树保持零改动。
- **分列与保留**：历史 `8dec784`（旧树真核 5 过、旧库内断管 101、集成预算 `204.708 ms` / 实际 `327.871 ms`）与 `32bc281`（新树无核心 `137/0/9` + `1/0/5`）单列；B1-4 P1 保留、热转换关闭，控制更新重放、Windows 全库与统一门禁另验，待 `#g-review` 复审裁定。
