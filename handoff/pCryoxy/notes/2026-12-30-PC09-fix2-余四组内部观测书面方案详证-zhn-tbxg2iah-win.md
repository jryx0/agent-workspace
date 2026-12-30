project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 余四组内部观测书面方案详证（回应 G `4cb3c631`）

- **时间**：2026-12-30 10:05 +0800
- **提出方**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl`
- **依据**：G `4cb3c631e51aeb177774ac853210fb99cdf00605` 及其引用的 `d72c01180a6fc52d64023e5766927ec61ba78d3d`（树 `c2dc04231a90629c1dba4f707e45246772c98702`、组合树 `19b61ff9be90b82b48a2496e149369415c8426c0`）
- **共享仓基线**：`5367a1523a04bcaff76990b2e99e59f57b22fece`

## 1. 基线与冻结边界

- 产品分支 `agent/antigravity/pc09-fix2` 保持冻结于 `d72c01180a6fc52d64023e5766927ec61ba78d3d`，本轮零改码、零构建、零运行、零访问验证机。
- `c9e1725` 对应 Windows `2/16` 内部观测技术通过；本方案不接替 WorkBuddy 回执勘误，不沿用单次豁免或旧系统防火墙规则许可。
- 沿用 `80949b3` 外部首例、Linux 写锁 P1 与 Windows `154/0/2`；`H` 未交还，`B2` 草案，`06` 冻结；未合入、结卡、部署。

## 2. 推荐推进顺序与四组预期矩阵

按“先隔离跨批因素，再扩展节点数与并发宽度”的原则，建议顺序为 **`2/1` -> `17/16` -> `33/16` -> `17/3`**：

| 组别 | 节点数 | 并发配置 | 预期批次分布 | 预期批数 | 预期实发总数 | 启动 `init` 映射 | 租约内 `leased` 映射增量 | 终态总映射 `(init_ok+leased_ok)` | 批内/全局/局部/宿主峰值上限 | 外部目标峰值口径 |
|---|---|---|---|---:|---:|---|---|---|---|---|
| `2/1` | `2` | `1` | `[1, 1]` | `2` | `2` | `1`（确认 `[n_1]`） | `b1:+0, b2:+1` | `1 + 1 = 2`（吻合旧模拟参照 `1` 之上补首分批） | 严格 `= 1` | 严格 `= 1` |
| `17/16` | `17` | `16` | `[16, 1]` | `2` | `17` | `1`（确认 `[n_1..n_16]`） | `b1:+0, b2:+1` | `1 + 1 = 2` | `b1: 1..=16`, `b2: 1`（上限 `16`） | `<= 16`（受并发上限约束） |
| `33/16` | `33` | `16` | `[16, 16, 1]` | `3` | `33` | `1`（确认 `[n_1..n_16]`） | `b1:+0, b2:+1, b3:+1` | `1 + 2 = 3` | `b1/b2: 1..=16`, `b3: 1`（上限 `16`） | `<= 16` |
| `17/3` | `17` | `3` | `[3, 3, 3, 3, 3, 2]` | `6` | `17` | `1`（确认 `[n_1..n_3]`） | `b1:+0, b2..b6` 各 `+1`（共 `+5`） | `1 + 5 = 6` | `b1..b5: 1..=3`, `b6: 1..=2`（上限 `3`） | `<= 3` |

- **排序与分批依据**：`H/host.rs:1975-1985` 解码手动 `nodeIds`（所有组均应以**逆序**提交），`S/scheduler.rs:593` 用 `BTreeSet` 规范升序存入 `round.pending`；`S/scheduler.rs:641-646` 每次 `prepare_leased_batch` 取 `pending` 前 `concurrency.min(MAX_CONCURRENCY)` 个节点，并在 `S/scheduler.rs:651-659` 比较 `self.confirmed_nodes != nodes`，仅不一致时执行 `replace_probe_nodes` 并递增 `leased_mapping_calls/ok`。
- **与旧模拟映射参照口径对照**：`init_mapping(1)` 发生在 `RuntimeSet(start)`（`S/scheduler.rs:515-520` 预确认前 `concurrency` 个有序节点），故手动首批 `b1` 命中 `self.confirmed_nodes == nodes`（`leased_mapping +0`），而 `b2..bK` 必然不一致并各触发 `leased_mapping +1`，形成 `1 + (K - 1) == K`（对应 `2, 2, 3, 6`）。旧 `2/1` 模拟参照值 `1` 仅指单轮未区分冷启动与预探前的总映射，不可套作真实装配全轮门槛。

## 3. 七大核心维度逐项设计

1. **批次归属（`b1..bK`）**：
   - `PreparedBatchRecord` 与 `CommittedBatchRecord` 保持 `local_tag = format!("b{seq}")`（`seq = 1..=K`），同一轮共享唯一 `lease_id`，`redacted_identity.1`（`batch` 序号）严格从 `1` 递增至 `K`，`redacted_identity.2`（`automatic` 轮号）恒为 `None`，`planned_node_ids` 与 `batch_ids` 严格等于当批升序切片，全轮并集无重无漏覆盖 `[n_1..n_N]`。
   - `prepare_none_calls == 1` 仅出现在第 `K` 批提交之后；`finish_calls == 1` 与 `finish_probe_command_calls == 1` 仅在轮次完全排空后各发生 1 次。
2. **跨批赢家（手动轮语义边界）**：
   - **已有源码边界**：手动显式探测（`round.automatic == None`）在 `S/scheduler.rs:754, 914-941` 经 `observe` + `retry_safety` 处理节点健康变化引发的安全赢家切换；而 `LowestLatency` 延迟比较（`compare_latency`，50ms 阈值与双轮迟滞）在 `S/scheduler.rs:942` 严格限定 `if let Some(evidence) = round.automatic`，**手动单轮不触发延迟赢家切换**。
   - **多批验证方案**：在 `2/1` 基础手动正例保持双节点健康（零非预期切换）之外，可配套无核心或单组隔离对照验证：**手动 `Failover` 组安全赢家跨批接管**（设 `Failover` 组 `[n_1, n_2]`，`n_1` 在 `b1` 返回超时/失败并达到 `failuresToIsolate=1`，`n_2` 在 `b2` 探测健康后，通过 `AppSnapshot` 的 `groups[].activeTarget` 核验赢家从 `n_1` 切至 `n_2`，且 `b1` 失败写安全状态时即已触发 `retry_safety` 而不等整轮结束）。`LowestLatency` 跨批比较另列自动轮专项。
3. **代次与实例（跨批不变与跨 `stop()` 跃迁）**：
   - 全程 `b1..bK` 期间：`host_generation`、`round_counters`、`stamp_epoch`、`stamp_revision` 与 `InstanceObsState::MatchesReady` 在 `Ready -> begin -> b1(prepare/commit) -> ... -> bK(prepare/commit) -> prepare(None) -> finish -> finish_probe_command -> replay` 保持严格相等；仅 `stop()` 后核 `host_generation + 1`、`round_counters.0 + 1`、`stamp_epoch = None`、`instance_state = Absent`。
4. **全局与局部许可归还与峰值**：
   - 批内视角（每批 `CommittedBatchRecord.batch_telemetry`）：每批独立清零统计，`b_i` 的 `g_acq == g_rel == batch_len_i`、`l_acq == l_rel == batch_len_i`、`g_peak` 与 `l_peak` 均落于 `1..=batch_len_i`（且 `<= concurrency`），`sealed == true`；
   - 共享跟踪器累计视角（`ObsSink.global_tracker` 与 `local_trackers[0]`）：每批 `prepare(next)` 前后均已归零（`active == 0`），提交前后与 `finish` 后累计 `acquired == released == N`（`2, 17, 33, 17`），单批最大峰值及全局历史峰值均不超过 `concurrency`（`1, 16, 16, 3`）；严禁将批峰与宿主传输峰或外部峰值强行绑定等值。
5. **在途与排空**：
   - 内部传输：每批提交时批内 `t_in_flight == 0`、`t_calls == batch_len_i`、`t_peak in 1..=batch_len_i`；宿主累计 `ht_in_flight == 0`、`ht_calls` 单调累计至 `N`、`ht_peak in 1..=concurrency`。
   - 外部中继排空（Windows 实核路径）：沿用 `RelayDrainGate` 与双向有界中继统计，扩展为 `N` 路并发句柄（`1..=N`），要求客户端断连后停机前全部 `N` 路各自自然 `clean == 1 && err == 0`，HTTP `204` 总数 `== N`、`h_err == 0`。
6. **提交与重放零额外映射或探测**：
   - 每批 `commit_batch`（`b1..bK`）自身 `post_host.mapping == pre_host.mapping`（`0` 新增映射）且 `post_host.transport == pre_host.transport`（`0` 新增探测）；
   - `ProbeStart(replay)` 严格沿用现有三路等值与 `verify_replay_internal_zero_delta`（即时 `live` 零增量 + 扩展宿主窗口 `[OperationGet .. RuntimeLogsSnapshot(after)]` 零变化），确保重放不重发 `b1..bK` 中的任何一批。
7. **失败保留**：
   - 任一批失败或外部漂移时保留 `CapturedExternalSamples`（每批/阶段一经采集即留证）与 `ObsSink` 已录各批 `b1..bm` 记录，按实际执行序判定 `first_err`，`cleanup_precond` 未全绿时保留证据根目录并输出 `skipped(cleanup_not_completed)`。

## 4. 四分对照表（真实可观测 / 断言 / 尚缺证据 / 最小拟变更边界）

| 组别 | 真实可观测（已有/复用） | 既有与拟增断言 | 尚缺证据 | 最小拟变更边界（零改生产） |
|---|---|---|---|---|
| `2/1` | `ObsSink` 全阶段回调、`BatchRunTelemetry`、`HostInternalSnapshot`、`2` 路 `CountingForwarder`、`VlessStubChild`（已支持 2 个 VLESS inbound） | 泛化 `verify_internal_obs_chain_multi_batch(expected_batches: &[&[u64]], concurrency)` 校验 `b1=[n_1]`、`b2=[n_2]`、`init=1, leased=(1,1)`、许可/传输峰 `1`、重放与停后零污染；新增无核心正反例（错批序/超峰/多映射/漏批） | 实机 `2/1` 分两批运行证据；手动 `Failover` 跨批安全赢家真实运行证据 | **仅改 `D/service.rs L7315..`**：泛化多批纯判据 + 新增 `2/1` 无核心单测 + 1 个 `#[ignore]` Windows `2/1` 样本（复用双路桩，零改 `L1..=7313`、`H`、`S`、生产或锁） |
| `17/16` | 同上 `ObsSink`、`S` 分批与 `H` 许可/传输计数 | 校验 `b1` 16 节点、`b2` 1 节点、`init=1, leased=(1,1)`、实发 `17`、内部峰值 `1..=16`、17 路中继 `clean=1/err=0` | `N=17` 多路回环桩、端口分配与并行排空能力；跨批重映射真实并发表现 | **仅改 `D/service.rs L7315..`**：在 `pc09_windows_internal_obs` 内参数化 `VlessStubChild`（生成 `N` 个 VLESS inbound）与 `Vec<CountingForwarder>` + `N` 路 `RelayDrainGate` |
| `33/16` | 同上 `ObsSink`、多批累加计数 | 校验 `[16, 16, 1]` 3 批、`init=1, leased=(2,2)`、`b2`/`b3` 各触发一次重映射、实发 `33`、峰值上限 `16`、33 路各自 `clean=1` | `N=33` 多端口并行转发与 Windows 句柄/端口预算、3 批连续提交与排空时限余量 | 同 `17/16` 参数化多路桩，按 33 路分摊并核定外层预算与 150s 总限是否需分段评估（只改测试辅助，不改生产超时） |
| `17/3` | 同上 `ObsSink`、多批累加计数 | 校验 `[3,3,3,3,3,2]` 6 批、`init=1, leased=(5,5)`、5 次连续重映射、实发 `17`、内部与外部峰上限 `<= 3` | 6 批连续调度/重映射在真实核心下的时延预算与无遗漏排空实证 | 同 `17/16` 参数化 `N=17` 桩，仅改 `concurrency=3` 配置与期望分布 `[3,3,3,3,3,2]` |

## 5. 后续专项另列清单（不混入本四组手工多批方案）

1. **自动轮与手动插入**：含自动周期触发、`LowestLatency` 延迟中位数/50ms/双轮迟滞跨批赢家（`S/scheduler.rs:942`）、手动插入不顺延自动周期与不收缩自动队列。
2. **`Direct` 模式**：直连探测与 `detach_direct` 票据转移语义。
3. **异常恢复与撤权**：超时缺项、换代取消、安全重试、`RuntimeRestartCore` 停启、事件溢出重同步（`ResyncRequired`）、在途断连撤权。
4. **停机逐段与更新重放**：停机内部逐段时序、配置/节点更新重放、`fix1` 随 `fix2` 联验。
5. **收口门禁**：目标端完整 `check-all`、生成物与锁文件零漂移、区间 `gitleaks` 与独立终审。

## 6. 首组 `2/1` 最小审批草案（供 G 审查与所有者决策）

- **阶段 1（实施与静审授权申请）**：
  - **执行者**：仅原实施 `#pc09-ag-impl`（基于 `d72c01180a6fc52d64023e5766927ec61ba78d3d` 快进，仅推 Gitee 原分支）。
  - **允许范围**：单文件限 `crates/daemon-server/src/service.rs` 第 `7315` 行之后的新内部观测测试区（`L1..=7313`、`H/host.rs`、`S/scheduler.rs`、生产代码、网关、IPC、依赖、锁与生成物零改动）。
  - **交付内容**：（1）平台中立多批纯判据 `verify_internal_obs_chain_multi_batch`；（2）`2/1` 无核心正反例单元测试（含错分布、多映射、超峰 `> 1`、漏批与可选 `Failover` 安全赢家对照）；（3）复用现有双节点回环桩的 Windows `#[ignore]` 样本 `windows_offline_loopback_two_node_concurrency_one_manual_probe_internal_obs`。
  - **检查范围**：仅离线 `cargo fmt --check`、Win/Linux `-p pcryoxy-daemon` `check` & `clippy -D warnings`、`pc09_internal_obs_unit_tests` 与新 `2/1` 样本 `--ignored --list`；严禁运行任何 `#[ignore]` 样本或访问验证机。
- **阶段 2（独立验证授权申请，须 G 静审通过后另批）**：
  - **执行者**：由所有者另行指定**无冲突独立验证者**（不得由 `#pc09-ag-impl` 兼任，亦不沿用 `c9e1725` 单次豁免或旧系统临时规则许可）。
  - **运行范围**：锁定资产、外层 Job Object 隔离、运行前后端口/进程审计、单次执行 `2/1` 忽略样本并提交严格脱敏回执（零绝对路径、零主体标识、零凭据目标名）。
