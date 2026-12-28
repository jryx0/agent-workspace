---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini-3.1-Pro
---

# 08 · PC-08a-linux1 · 916cd17 / 122b22d 内存两项与受限真核 T6–T8 原生 Linux 独立复验详证

- **复验时间**: 2026-12-28 14:11 UTC+8（所有者于 2026-12-28 14:03 UTC+8 明确回复「批准」）
- **复验身份**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify`（与实施方 `#pc08a-linux1`、复审方 `G / #g-review` 严格分离）
- **依据签署**: G [786c718](2026-12-28-G复审08真核S3静审通过与09字节和时序退修-hzh-mac-b.md)

## 1. 输入、组合树与 10+2 项完整性核验

- **双端分支 `agent/antigravity/pc08a-linux1`**: `916cd173d6682da191d0b693c103a3321e4f8836`
- **唯一父**: `a5e6b6a093097eac4d48793c1c198f09d3d7a663`，**树**: `2057da7e45469035e003e64df83fb155a38671b8`
- **Gitee `main`**: `d352ca21415422e0b6be6e140b9e6acd028a4e4c`（GitHub `main`: `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`）
- **只读组合树 (`git merge-tree --write-tree 916cd17 d352ca2`)**: `122b22dcb121142958ca230be7fd2afe24630b85`（以 `git archive` 原样归档传递）
- **`contracts/core-lock.json` 与离线实物核对**:
  - `linux/x86_64` 资产 `Xray-linux-64.zip`: `16754078` 字节，SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`
  - 仅解压包内 `xray`（权限 `0700`，未执行 `version`）: `35434620` 字节，SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`
- **跑前与跑后 10+2 项 SHA-256 逐项一致**:
  - `Cargo.toml`: `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701`
  - `Cargo.lock`: `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd`
  - `contracts/core-lock.json`: `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6`
  - `crates/core-updater/src/core_version/tests.rs`: `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23`
  - `crates/plugin-xray/Cargo.toml`: `9d25e80d22469b1d5945867306bc2e14ecde234a84b4ffc77d4b7f407d04a27d`
  - `crates/plugin-xray/src/capabilities.rs`: `6d8b9ac74f414809e47c842886e5a6b1525fd36eb51be74d42062216e04e625a`
  - `crates/plugin-xray/src/lib.rs`: `33a32815039beecc62437f6c82d6585342f4b6e4f560d2e12e877701586a4620`
  - `crates/plugin-xray/src/rpc.rs`: `e5b39110d42fc51a77473ee258f9e0122ef78b54519c99c306bfbd115fa81b5f`
  - `crates/plugin-xray/src/supervisor.rs`: `0b49248ede508f10091925daab3c700a57bbec5854269e7138425dae55b387b6`
  - `crates/plugin-xray/tests/linux_core.rs`: `536484851aaa6957d36a935b223920b563c53893c79b3707e0bbd36f3da0d279`
  - `core/Xray-linux-64.zip` 与 `core/xray` 同上。

## 2. 隔离前置、本地留证设计与一次性离线构建

- **环境基线**: 原生 Ubuntu 24.04.5 `x86_64` GNU（`Linux 6.8.0-155-generic`，`glibc 2.39`，`vm.memfd_noexec=0` 跑前跑后未变）；独占 `0700` 临时工作根；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，顶层未预设 `PC07_XRAY_BIN`、`PCRY_REAL_S3_ROLE`、`PCRY_REAL_S3_SUMMARY_PATH`。
- **双层非特权隔离实证**:
  - `systemd-run --user --scope`（`KillMode=control-group`，`RuntimeMaxSec=3s`，`TimeoutStopSec=5s`）探针证实可清除 `setsid` 嵌套组、哨兵、子代与持管读者（`SCOPE_RC=143`，`scope_gone=TRUE`，`ZERO_LEFTOVER=TRUE`）。
  - 离线编译 `no-net-exec`（seccomp-bpf）探针证实 `NoNewPrivs: 1`、`Seccomp: 2`、`AF_INET`/`AF_INET6` 返回 `EPERM`、`AF_UNIX=OK`。
- **本地独立留证**: 每项测试输出、内层测试返回码、外层 scope 返回码、耗时、cgroup 终态与后置进程/临时目录检查均在验证机本地落盘，独立于 SSH 回传。
- **一次性构建与目标清单核对**:
  - `cargo test --locked --offline -p plugin-xray --lib --no-run`（`13.57s`，`rc=0`）。
  - 逐项 `--list --exact`（M1、M2）与 `--list --ignored --exact`（T6–T8）均精确命中 `1 test, 0 benchmarks`。

## 3. 分项执行结果

### M1（无核心，`PC07_XRAY_BIN` 未设置）
- **逻辑命令**: `cargo test --locked --offline -p plugin-xray --lib -- --exact supervisor::tests::parent_death_obs::observer_real_core_s3_deadline_and_error_matrix --nocapture`
- **结果**: **通过** | `test_rc=0` | `scope_rc=0` | `elapsed=84 ms` | `1 passed; 0 failed; 0 ignored; 0 measured; 147 filtered out`
- **清场**: `Result=success`、`ActiveState=inactive`、`SubState=dead`、`scope_gone=TRUE`、`PC07_XRAY_BIN_UNSET=TRUE`、无残留进程或临时文件。

### M2（无核心，`PC07_XRAY_BIN` 未设置）
- **逻辑命令**: `cargo test --locked --offline -p plugin-xray --lib -- --exact supervisor::tests::parent_death_obs::observer_real_core_s3_stage_summary_and_cleanup_non_override --nocapture`
- **结果**: **通过** | `test_rc=0` | `scope_rc=0` | `elapsed=84 ms` | `1 passed; 0 failed; 0 ignored; 0 measured; 147 filtered out`
- **清场**: `Result=success`、`ActiveState=inactive`、`SubState=dead`、`scope_gone=TRUE`、`PC07_XRAY_BIN_UNSET=TRUE`、无残留进程或临时文件。

### T6（受限真核，仅该命令内联传入 `PC07_XRAY_BIN`）
- **逻辑命令**: `PC07_XRAY_BIN=<core/xray> cargo test --locked --offline -p plugin-xray --lib -- --ignored --exact supervisor::tests::real_core_s3_parent_death_during_output_write_kills_verified_child --nocapture`
- **结果**: **SSH 连接中断 (`SSH_RC=255`) / 未完成判定（遵循规则不重试）**
- **本地留证与系统日志取证**:
  - 本地 `t6.out` 仅留存两行 `running 1 test`（顶层与观察者）；`t6.test_rc`、`t6.scope_rc`、`t6.elapsed_ms`、`t6.cgroup`、`t6.post` 均未写入。
  - 验证机 `journalctl` 实证：`pc08a-t6-<pid>.scope` 于 `06:09:55 UTC` 启动后约 1 秒，`user@1000.service`（`systemd --user`）即以 `code=killed, status=9/KILL`（`Failed with result 'signal'`）异常终止，所属 `session-1999.scope` 同步注销，导致 `run_one.sh`、`inner_test.sh` 与外层测试进程树被强杀。
  - 临时子目录 `pc08a-real-s3-<id>/s3_observer_summary.txt` 在强杀前已落盘，实测观察者阶段全部通过：`subreaper=observed_ok handshake=observed_ok target_identity=observed_ok parent_kill_reap=observed_ok adopted_reap=observed_ok target_proc_gone=observed_ok observer_verdict=observed_ok parent_final=Reaped(raw=9, decoded=Signaled(9)) loop_end=Echild adopted_count=1 wait_error_count=0 classes=[]`。
  - 外层 `outer_group`、`post_small_conversion` 与顶层 `real_core_s3 summary` 均因 `user@1000.service` 被 `SIGKILL` 而**未到达 / 未观测**；未对任何未打印字段作成功推定。
  - 重连核查：`pc08a-t6-<pid>.scope` 已消失，无残留 `xray`、孤儿或僵尸进程。

### T7 & T8（受限真核）
- **T7** (`supervisor::tests::real_core_phase_trace_matches_deadline_or_beats_zero_tolerance`): **未执行**（T6 断连并确认 `user@1000.service` 被 `SIGKILL` 后按规则立即停派）。
- **T8** (`supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`): **未执行**（同上，原 5 秒自然 `SIGPIPE 13` 判据不变）。

## 4. 清场与历史保留项

- **全量清场**: 验证机工作根、`/tmp`、`systemd --user` 残余与宿主机临时目录均已清除；`vm.memfd_noexec=0`；产品仓与工作树保持零改动。
- **分列历史与保留项**:
  - `8dec784`（`1a5c422`）旧 `sigpipe` `rc=101` 与旧集成预算 `204.708 ms` 对实际 `327.871 ms` 保留。
  - `d4a7c79`（`b46c951`）`T1–T5` 已过保留（`T1` 超额 `217.698 µs` 单列），旧 `T6` 断连 `255` 无终态，旧 `T7–T8` 未执行。
  - `B1-4 P1` 保留，热转换关闭；生产控制更新重放、Windows 全库与统一门禁待验。
  - 本次已送交 `#g-review` 独立复审，未代签、合入、结卡或部署。
