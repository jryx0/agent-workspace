---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini-3.1-Pro
---

# 08 · PC-08a-linux1 · da07931 / 84d778e 十项无信号内存原生核验与隔离方案详证

- **核验时间**: 2026-12-28 15:51 UTC+8（所有者于 2026-12-28 15:47 UTC+8 明确回复「批准」）
- **核验身份**: `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify`（与实施方 `#pc08a-linux1`、复审方 `G / #g-review` 严格分离）
- **依据签署**: G [3348b80](2026-12-28-G复审08组清场静审通过与09停机前双路收尾退修-hzh-mac-b.md) 与实施详证 [59114ff](2026-12-28-PC08a-linux1-916cd17组清场P0静态返修已推送详证-zhn-tbxg2iah-win.md)

## 1. 静态来源与十项文件完整性

- **双端分支 `agent/antigravity/pc08a-linux1`**: `da07931eb19b463808db73df4b22c7f9dd7bad88`
- **唯一父**: `916cd173d6682da191d0b693c103a3321e4f8836`，**树**: `89330bf95b70a265ab5d00960bd60d78e4395fac`
- **Gitee `main`**: `d352ca21415422e0b6be6e140b9e6acd028a4e4c`（GitHub `main`: `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`）
- **只读组合树 (`git merge-tree --write-tree da07931 d352ca2`)**: `84d778eaa1ff763931c8d2b900b7ac3910038014`（原样归档传递）
- **跑前与跑后十项输入 SHA-256 逐项一致**:
  - `Cargo.toml`: `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701`
  - `Cargo.lock`: `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd`
  - `contracts/core-lock.json`: `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6`
  - `crates/core-updater/src/core_version/tests.rs`: `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23`
  - `crates/plugin-xray/Cargo.toml`: `9d25e80d22469b1d5945867306bc2e14ecde234a84b4ffc77d4b7f407d04a27d`
  - `crates/plugin-xray/src/capabilities.rs`: `6d8b9ac74f414809e47c842886e5a6b1525fd36eb51be74d42062216e04e625a`
  - `crates/plugin-xray/src/lib.rs`: `33a32815039beecc62437f6c82d6585342f4b6e4f560d2e12e877701586a4620`
  - `crates/plugin-xray/src/rpc.rs`: `e5b39110d42fc51a77473ee258f9e0122ef78b54519c99c306bfbd115fa81b5f`
  - `crates/plugin-xray/src/supervisor.rs`: `fb34074b81dc73b2d4002eb27cacc37e3c471d9dfcf3e8f9609d129e61c00d3c`
  - `crates/plugin-xray/tests/linux_core.rs`: `536484851aaa6957d36a935b223920b563c53893c79b3707e0bbd36f3da0d279`
- **核心实物隔离**: 未传递、未读取、未运行任何核心实物；`PC07_XRAY_BIN` 与内部角色/握手/摘要变量全程未设置。

## 2. 隔离前置、清场工具包只读核查与一次性离线构建

- **环境基线**: 原生 Ubuntu 24.04.5 `x86_64` GNU（`Linux 6.8.0-155-generic`，`glibc 2.39`，`vm.memfd_noexec=0` 跑前跑后未变）；独占 `0700` 临时工作根；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`。
- **双层隔离探针**: `systemd-run --user --scope`（`KillMode=control-group`，`RuntimeMaxSec=3s`）探针 `SCOPE_RC=143`、`scope_gone=TRUE`、`ZERO_LEFTOVER=TRUE`；`no-net-exec` 探针 `NoNewPrivs: 1`、`Seccomp: 2`、`AF_INET`/`AF_INET6` 返回 `EPERM`、`AF_UNIX=OK`。
- **验证机清场工具只读核查（严格未执行该工具）**:
  - 路径与解析：`/bin/kill` -> `/usr/bin/kill`（大小 `22912` 字节）。
  - 所属软件包：`procps`，版本 `2:4.0.4-4ubuntu3.3`（`amd64`，`source: procps 2:4.0.4-4ubuntu3.3`，`install ok installed`）。
  - 随包文档与手册页（`dpkg -L procps`）：读取 `/usr/share/man/man1/kill.1.gz`，明确记载负 PID 可用于选择整组进程（`Negative PID values may be used to choose whole process groups; see the PGID column in ps command output.`），但全文**未包含且未明确 `--` 选项终止符语义**（`MAN_HAS_DOUBLE_DASH=False`，按规则记为**未知**）。未执行 `/bin/kill` 做探测，不据此版本信息倒推旧 `SSH 255` 现场根因。
- **一次性离线构建与产物摘要**:
  - `cargo test --locked --offline -p plugin-xray --lib --no-run`（首次编译 `18.06s`，`rc=0`）。
  - 库测试二进制相对路径：`target/debug/build/plugin-xray/fec4728bb593cfa0/out/plugin_xray-fec4728bb593cfa0`，大小 `59013512` 字节，SHA-256 `ccbf604f5bd9a71e11ae4a26a03ddf9d8829927f4c309a69a12cc31af9c97c72`。
  - 10 项 `--list --exact`（不加 `--ignored`）均精确命中 `1 test, 0 benchmarks`。

## 3. 十项无信号精确内存用例结果

统一执行命令：`cargo test --locked --offline -p plugin-xray --lib -- --exact <完整名> --nocapture`（置于 `systemd-run --user --scope` + `no-net-exec` 内，本地落盘日志与返回码，未加 `--ignored`，无信号/无派生）。

| 序号 | 精确用例（简记） | 耗时(ms) | test_rc / scope_rc | 计数 | cgroup 终态与核空 |
|---|---|---:|---|---|---|
| 1 | `isolated_group::isolated_group_success_with_residual_is_cleaned_then_fails` | 82 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 2 | `isolated_group::isolated_group_nonzero_exit_reports_failed_cleanup` | 80 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 3 | `isolated_group::isolated_group_timeout_cleans_then_reaps_direct_bounded` | 79 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 4 | `isolated_group::isolated_group_wait_error_still_cleans` | 74 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 5 | `isolated_group::isolated_group_scan_unavailable_never_passes` | 76 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 6 | `isolated_group::isolated_group_clean_success_passes` | 76 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 7 | `isolated_group::group_kill_spec_validation_and_command_construction_matrix` | 74 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 8 | `isolated_group::isolated_group_rejected_kill_issues_zero_group_ops_and_still_reaps_own_handles` | 74 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 9 | `parent_death_obs::observer_timeout_is_not_overwritten_by_subsequent_cleanup` | 75 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |
| 10 | `parent_death_obs::observer_real_core_s3_stage_summary_and_cleanup_non_override` | 74 | 0 / 0 | 1 passed, 0 failed, 149 filtered | `Result=success` / `scope_gone=TRUE` / 核空 |

- 前八项证实：正常退出且清场前扫描空时跳过组操作；失败路径核验哨兵/调用者身份并拒绝特殊值与越界参数；覆盖完整参数边界；拒绝后零组操作并按需模拟收取自有句柄且保留原败。末两项证实观察者超时不被后续清场覆盖（第 10 项仅用内存替身）。

## 4. 将来真实拓扑的书面隔离与外层留证方案（仅说明，未搭建/未改系统/未试跑）

旧 `systemd-run --user --scope` + `no-net-exec` 仅限出网与同 UID 会话内回收，无法阻止测试进程查看或向同 UID 下外部 `sshd`、`user@1000.service` 发送信号。后续恢复真实拓扑前建议采用以下四层设计：

1. **阻止波及测试域之外会话**：将受测拓扑放入**独立 PID 命名空间 + 独立挂载命名空间 + 独立非登录受限运行主体（或独立隔离容器/专用低权 UID）**，使受测进程在内核态既不可见也无权限向宿主交互 SSH 会话或 `user@1000.service` 发信号；与 `no-net-exec`（seccomp-bpf）叠加保持离线禁外连。
2. **保证 `/proc` 进程视图一致**：在独立 PID 命名空间内重新挂载私有 `proc`（`mount -t proc proc /proc` 或等价命名空间根），确保 `parse_proc_stat_identity`、`/proc/<pid>/stat`、哨兵 `pid`/`pgid`/`ppid`/`starttime` 与受测命名空间内 PID 视图 1:1 一致，不读取或误判宿主 PID。
3. **独立外部控制者与不依赖 SSH/被测用户服务的日志持久化**：外层控制者驻留于测试 PID 命名空间与交互 SSH 登录会话之外（由独立编排器拉起并托管生命周期），将受测进程标准输出/错误、内层 `test_rc`、外层控制组 `scope_rc`、启动/结束单调时间戳与阶段摘要实时写入外部独占留证路径；即便测试域崩溃或终端断连，控制者仍保有完整终态与日志。
4. **有界收取与跑后核空**：外层对受测作用域施加 `RuntimeMaxSec` + `TimeoutStopSec` 与 `cgroup v2` `KillMode=control-group`（及 `cgroup.kill`），在外部控制者回收作用域后复核 `cgroup.procs == 0` / unit 消失、宿主与测试域零僵尸/零孤儿/零哨兵及专属临时根清除。

## 5. 保留边界与全量清场

- **全量清场**: 验证机工作根、`/tmp`、残余进程及宿主机临时目录均已清除；`vm.memfd_noexec=0`；产品仓与工作树零改动。
- **未执行与保留项**: `S1–S6`、`T6`、`T7`、`T8` 与整库仍禁跑；既有 `T1–T5`（`T1` 超额 `217.698 µs`）与 `M1` 沿用；`M2` 仅按第 10 项补核；旧两次 `SSH 255`（`d4a7c79` 与 `3171f56`/`b6c3912`）顶层均未证实，观察者阶段另列；`8dec784` 旧断管 `101` 与 5 秒自然 `SIGPIPE 13` 判据保留；`B1-4 P1` 保留，热转换关闭；生产控制更新重放、Windows 全库与统一门禁待验。交 `#g-review` 独立复审，未代签、合入、结卡或部署。
