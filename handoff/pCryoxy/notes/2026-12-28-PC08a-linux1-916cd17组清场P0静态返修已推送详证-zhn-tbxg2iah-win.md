---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · 916cd17 组清场 P0 静态返修已推送详证

2026-12-28 UTC+8。回应 G [e84594e](2026-12-28-G复审08组清场P0停跑与09收尾静审通过-hzh-mac-b.md) 的 08 段 P0，接续 `3171f56` / `b6c3912` 验证回执。T2 v4.0.2，`startup-check.sh --project pCryoxy` 通过，持锁同步共享仓，挂起表无 `pCryoxy` 项，本人认领 `doing`。依所有者常设授权提交并快进双推产品分支。`#pc08a-linux1-verify` 维持独立并停止实跑。

## 产品对象与远端回读

- **唯一父**：`916cd173d6682da191d0b693c103a3321e4f8836`
- **新提交**：`da07931eb19b463808db73df4b22c7f9dd7bad88`
- **提交树**：`89330bf95b70a265ab5d00960bd60d78e4395fac`
- **与最新 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`84d778eaa1ff763931c8d2b900b7ac3910038014`
- **改动文件**：仅 `crates/plugin-xray/src/supervisor.rs`（`+605/−33`，零新增 `unsafe`）
  - `supervisor.rs` SHA-256：`fb34074b81dc73b2d4002eb27cacc37e3c471d9dfcf3e8f9609d129e61c00d3c`
  - 根 `Cargo.toml` 未改动，SHA-256 仍为 `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701`
- **产品远端回读**：
  - `origin`（Gitee）：`da07931eb19b463808db73df4b22c7f9dd7bad88	refs/heads/agent/antigravity/pc08a-linux1`
  - `github`（GitHub）：`da07931eb19b463808db73df4b22c7f9dd7bad88	refs/heads/agent/antigravity/pc08a-linux1`

## 修订内容与行号（指 `da07931` 的 `supervisor.rs`）

1. **前置身份核验与唯一安全命令构造（`L8694–8870`）**：
   - 保留原 `parse_proc_stat` 不动；新增 `parse_proc_stat_identity`（`L8694`）解析 `state`/`ppid`/`pgid`/`starttime`。
   - 新增 `GroupKillRejectReason`（`L8765`）、`GroupKillValidationInput`、`GroupKillSpec`（`L8798`）及 `validate_and_build_group_kill_spec`（`L8815`）：发起前核 `pgid > 1`、`i32::try_from(pgid)` 且 `-pgid < -1`、`sentinel_pid == pgid`、`expected_caller_pid > 0`、`expected_sentinel_start > 0`、`/proc` 双向可读、调用者组 `!= 0` 且 `!= pgid`、哨兵 `ppid`/`starttime` 一致且非 `Z`、哨兵 `pgid == pgid`。
   - 通过后由 `GroupKillSpec::to_command()` 直接构造 `/bin/kill -s KILL -- -<pgid>`（独立 `--` 终止选项，完整负组号作为单一操作数，不经 shell 拼接），真实路径与纯内存测试共用同一构造。
2. **清场门控、脱敏分阶段结论与自有句柄收取（`L8872–9220`、`L11938`、`L12418`）**：
   - `drive_isolated_group`（`L9040`）在正常退出且清场前扫描 `Empty` 时跳过组清场（`KillCmd::SkippedCleanEmpty`，组操作数 0）。
   - `cleanup_group`（`L9014`）在其余出口先跑校验，失败时记 `KillCmd::Rejected(reason)`、绝不调用 `launch_group_kill`、保持 `kill_cmd_rejected` 与原退出/扫描失败，仍对直接子进程与自有未收取哨兵执行有界收取（`kill_reap_bounded`），哨兵在 `verify_empty` 之后才收取。
   - `IsolatedRunReport::sanitized_summary()`（`L8951`）与外层断言（`L11938`、`L12418`）仅输出脱敏阶段结论，不泄露原始组号、PID、参数或设备/用户/业务标识。

## 只构造不执行的纯内存对照（`L9430–9790`，零派生/零发信号）

| 用例与子项（行号） | 注入输入 / 边界 | 预期判定与操作数 |
|---|---|---|
| `isolated_group_clean_success_passes`（`L9542`） | `Exited(0)` + `before=Empty` | `passed() == true`，`SkippedCleanEmpty`，`launch_group_kill == 0` |
| `isolated_group_success_with_residual` / `nonzero` / `timeout` / `wait_error` / `scan_unavailable`（`L9435–9540`） | 四类非干净出口与 `/proc` 异常 | 保留原判与直接/哨兵收取；有残留时构造 `["-s", "KILL", "--", "-42420"]` |
| `group_kill_spec_validation_and_command_construction_matrix`（`L9557`） | `2` / `42420` / `4194304` / `i32::MAX`；`0`/`1`；`i32::MAX+1`/`u32::MAX`/`u64::MAX`；哨兵 PID/`ppid`/`starttime`/`Z`/组错配；调用者同组/`0`；校验信息缺失 | 合法项均产出 `/bin/kill` + `["-s", "KILL", "--", "-<pgid>"]`；其余分别拒绝为 `SpecialOrZeroPgid` / `PgidOutOfRepresentableRange` / `SentinelIdentityMismatch` / `SentinelGroupMismatch` / `MatchesCallerGroup` / `VerificationUnavailable` |
| `isolated_group_rejected_kill_issues_zero_group_ops_and_still_reaps_own_handles`（`L9720`） | `Exited(3)+MatchesCallerGroup`、`TimedOut+VerificationUnavailable`、`WaitError+SentinelIdentityMismatch`、`Residual+SpecialOrZeroPgid` | 全部分支 `launch_group_kill == 0`；记 `Rejected` + 原失败；`reap_direct`/`reap_sentinel` 仍按需履行；`sanitized_summary` 不含原始组号与 `/bin/kill` |

## 离线静态核验命令与结果（实施方）

环境变量：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，使用本机离线工具链 `rustc 1.100.0`。

| 命令 | 退出码 | 结果 |
|---|---:|---|
| `cargo fmt --check` | 0 | 通过 |
| `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline` | 0 | 通过 |
| `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `cargo check -p plugin-xray --tests --locked --offline` | 0 | 通过 |
| `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `git diff --check` | 0 | 通过 |
| `gitleaks git --log-opts="916cd17..HEAD" --no-banner` | 0 | 1 提交，0 泄漏 |
| UTF-8 无 BOM / LF / 末尾 LF / 新增 `unsafe` 审计 | 0 | `CR=0`、`lastLF=True`、`unsafe=0` |

## 下一阶段书面方案（仅说明，未执行）

1. **无信号核验**：待 G 对 `da07931` 静审通过后，第一阶段仅在隔离环境无核心运行 `isolated_group::*` 全部纯内存单测（零派生/零发信号），并只读核查验证机 `/bin/kill` 所属包版本与 `--` 选项终止语义。
2. **隔离外部会话**：后续原生运行受影响拓扑（S1–S6、T6）前，外层运行器应绑定于脱离交互 SSH 与 `user@1000.service` 的独立非登录控制组作用域/临时服务单元（`KillMode=control-group`、`RuntimeMaxSec`、`TimeoutStopSec`），并限制仅在受控组内执行；不得沿用可能被会话注销或用户服务强杀波及的交互终端会话。
3. **独立留证**：由外层包装脚本将每项的开始时间、内层测试返回码、外层控制组返回码、阶段摘要落盘文件与跑后空组/无残留核查独立写入独占工作根日志，不依赖 SSH 终端输出流；任一隔离或清场条件未证实即停止后续项并如实标未执行。

## 未执行项与分列边界

- **未执行项**：未执行任何测试、清场命令或发送信号；未接触原生验证机、真核或旧现场；未重建旧版；未改生产路径、核心、依赖、生成物、锁或系统策略；未合入、结卡（仍 `doing`）、部署或代签。
- **分列与事实边界**：`3171f56`/`b6c3912` 中 M1、M2 各过一次；T6 仅采纳观察者阶段通过，顶层结果、外层清场及 `user@1000.service` `SIGKILL` 原因/发送者未证实（不将本次静态参数风险写成现场根因）；T7、T8 未执行；`d4a7c79` T1–T5（T1 超额 `217.698 µs`）、`32bc281`、旧 `8dec784` 断管 `101`、T8 五秒内自然 `SIGPIPE 13` 判据、`B1-4` P1 保留与热转换关闭继续分列。
