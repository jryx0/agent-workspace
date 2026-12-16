---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~hzh-mb-m#g-review
---

# PC-09-fix2 认领前置与待裁定决策点（B1~B8）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-16 14:05 UTC+8。

## 前置核验

| 项 | 结果 |
|---|---|
| Gitee origin/main | `d352ca2`（含 PC-00c-audit 2cd9dbb + PC-00b-mac1 d352ca2 合入） |
| PC-09-fix1 内核交付 | Gitee `agent/codex/pc09-fix1` = `e73dc5a`，远端核实一致；G 签署冻结（344b5da/8970b64） |
| G 放行 fix2 | 8970b64 §104：「PC-09-fix2 的内核交付前置已满足，建议从冻结内核登记第二层」 |
| 防撞三查 | `git branch -a --list '*09-fix2*'` = 0；`git worktree list \| grep 09-fix2` = 0；`git log --all --grep=09-fix2` = 0 |
| 挂起表 | pCryoxy 零挂起（仅 prnmgt S2/S3） |
| fix2 目标文件（60d5e50→d352ca2） | 零变化（diff --stat 空） |

## G 矩阵定义

- **卡号**：PC-09-fix2
- **描述**：探测槽位防撞和结果直接提交
- **前置**：09-fix1
- **文件范围**：`S/{health,scheduler,probe,lib}.rs`、`H/host.rs`、`D/{gateway,service}.rs`、`X/lib.rs`
- **验收要点**：全链租约、统计与直接提交

## G 设计裁定关键要求（§38-43, §52, §104）

1. 自动周期冻结实例/配置/代次/轮号/应探节点集合；手动不挪动自动周期
2. 连续两次完整自动轮 + 同一挑战者中位数+容差严格小于当前 → 切换；Degraded 用保留窗口
3. **09-fix2 负责生产提交路径**；禁止用 success_count 模拟轮号
4. 同一核心一份探测槽映射；代次租约；取消后排空；迟到直接丢弃
5. host.rs:1600 缓冲回绕、scheduler.rs:375 重新映射、gateway.rs:325 吞错 → **改成一次准备、锁外运行、一次提交**
6. 提交不得二次探测或重建配置
7. 统计最近 30 次探测成功率（取消排除）、抖动（成功 RTT 相邻绝对差均值）
8. 跨 crate 接口先提交最小签名、错误和生命周期评审
9. 验收含生产自动轮、2/17/33 节点、完整轮次与分批、取消重试、Windows 和真核联验

## 串行占用现状

| 共享资源 | 排队顺序 | 当前写者 | 本卡位置 |
|---|---|---|---|
| H/host.rs | 14a-ready → **09-fix2** → 18b-lock → 19a-R2 → ... | 14a-ready doing（仅提案未开工，G 未放行实施，无实施 worktree） | 紧随 14a-ready，G 已建议「已就绪非依赖项先用 host.rs」 |
| X/lib.rs | 08a-linux1 ↔ **09-fix2** 串行 | 08a-linux1 worktree `workbuddy-pc08a-linux1`（HEAD `4a1e923`，工作树干净，G 五轮退修待复审，无活跃写入） | 08a 已停写，X/lib.rs 无活跃写者 |
| D/gateway.rs, D/service.rs | **09-fix2**、18b-lock、19a-R2、10、19a... 排队 | 无活跃写者 | 首位 |

## 待裁定决策点（B1~B8）

### B1：分支基座与起步路径

**建议**：从 `e73dc5a`（fix1 冻结内核）起步建 `agent/workbuddy/pc09-fix2`，独立 worktree `~/source/pCryoxy.wt/workbuddy-pc09-fix2`。不从 `d352ca2`（main）起步，因为 fix1 尚未合入 main，fix2 的 scheduler.rs 改动必须在 fix1 已有的 health.rs/scheduler.rs 基础上继续。fix2 完成后与 fix1 一起合入 main。

**理由**：G 说"从冻结内核开第二层联验分支"。fix1 分支 `agent/codex/pc09-fix1` 的 `e73dc5a` 是冻结基点，包含全部 fix1 改动（health.rs 环形缓冲 + scheduler.rs 按组重试）。从 main 起步再 cherry-pick 会引入 rebase 复杂度且 fix1 尚未合入。

**需裁定**：是否同意从 e73dc5a 起步。若 G 要求先合入 fix1 再开 fix2，则需先办理 fix1 合入。

### B2：串行占用声明

**建议**：声明 host.rs、D/gateway.rs、D/service.rs、X/lib.rs 写者身份。

- **host.rs**：14a-ready 仅提案未开工，G 五卡复核（344b5da §104）明确"可按矩阵让已就绪的非依赖项先用 host.rs"。本卡先行使用，14a-ready 获准实施时交还。
- **X/lib.rs**：08a-linux1 工作树干净（`4a1e923`），G 五轮退修待复审，无活跃写入。本卡需改 `set_probe_nodes`/`probe_routes` 相关路径。若 08a 需要恢复写入，按 G 要求串行交接。
- **D/gateway.rs, D/service.rs**：无其他 doing 卡占用，可直接使用。

**需裁定**：G 是否确认 08a-linux1 已退出 X/lib.rs 写状态，允许 09-fix2 接入。

### B3：显式轮次标识（round_id）

**建议**：在 `Scheduler` 中新增 `current_round: u64`，每次 `probe_round()`（自动周期）开始时递增。`LowestHysteresis` 从 `success_count: usize` 改为 `round_id: u64`，只有同一 round_id 的完整自动轮终态才推进滞回。手动 `probe_round_for` 不分配 round_id（标记为 `None`），不推进自动轮滞回，仅更新健康和可见值、可触发隔离安全动作。

**理由**：G §42「禁止用 success_count 模拟轮号」。G §41「手动可更新健康和可见值，可触发隔离安全动作，不推进或冒充自动轮」。

**需裁定**：round_id 生命周期——是否在换实例/配置换代时重置为 0。建议换实例重置（与 health.reset() 同步），配置换代不重置（仅清 lowest_candidate）。

### B4：一次准备、锁外运行、一次提交

**当前问题**：
- `scheduler.rs:375`：`probe_nodes` 内每个 batch 都调 `replace_probe_nodes`（重建核心配置）
- `host.rs:1600`：`complete_probe_batch` 用 `BufferGuard` 缓冲结果，drop 时清理
- `gateway.rs:325`：`let _ = state.host.complete_probe_batch(completed, true).await;` 吞掉错误

**建议方案**：
1. **轮首一次准备**：`probe_round()` 开始时一次性确定所有 due 节点，一次性 `replace_probe_nodes(all_due)`。超过 MAX_CONCURRENCY 时分批准备但共享同一代次租约（同一 `stamp`/`round_id`），不再每 batch 重建。
2. **锁外运行**：所有 batch 的探测任务在 `JoinSet` 中锁外执行（已有实现），结果收集不持锁。
3. **一次提交**：所有 batch 完成后一次性 `reconcile()` + `record()`，不二次探测或重建配置。`complete_probe_batch` 直接调 `probe_round_for` 并传播错误，移除 `BufferGuard`。

**需裁定**：
- (a) 超过 16 节点时，一次性 `replace_probe_nodes(all_due)` 是否超出核心限制？当前 `set_probe_nodes` 写入 `desired.probes` 后 `apply()` 重建配置——如果 33 节点一次性写入，核心侧是否支持？需核 `selected_probe_nodes()` 和 `build()` 的容量约束。
- (b) `BufferedProber` 是否保留？它用于在探测执行期间缓冲结果以避免并发写入。如果改为一次提交，缓冲是否还需要？

### B5：gateway.rs 错误传播

**建议**：`run_scheduled_probe_cycle` 中 `complete_probe_batch` 返回 `Result<bool, ErrorCode>`，当前 `let _ =` 吞错。改为：单 batch 失败时记录错误并中断当前 cycle，错误通过 `events` 通道传播（`AppEvent`/`EventPayload`），不静默丢弃。

**需裁定**：单 batch 失败是否中断整个 cycle，还是记录错误继续后续 batch。建议中断（G 要求"失败或取消中止"），因为后续 batch 可能依赖同一租约。

### B6：service.rs:522 错误处理

**当前**：`service.rs:522` 在 `run_background` 中调用 `gw_probe.run_scheduled_probe_cycle().await;` 无错误处理。

**建议**：`run_scheduled_probe_cycle` 改为返回 `Result<(), ErrorCode>`，失败时通过 events 通道报告，不中断后台循环（下一个 cycle 自动恢复）。

**需裁定**：是否需要新增 `ErrorCode` 变体（如 `ProbeCycleFailed`），还是复用 `CoreUnavailable`。

### B7：观测统计（30 次窗口）

**G §52 要求**：统计最近 30 次已完成探测的成功占比（取消排除）、抖动（成功 RTT 相邻绝对差均值）。空分母或不足两次成功显示未知。

**建议**：在 `NodeHealth` 中新增：
```rust
const OBSERVATION_WINDOW: usize = 30;
recent_outcomes: [ProbeOutcome; OBSERVATION_WINDOW],  // 环形缓冲
outcome_count: usize,  // 总计数（用于环回定位）
```
其中 `ProbeOutcome = Success(Duration) | Failure | Cancelled`。

- **成功率**：窗口内 `Success` 占比，`Cancelled` 排除（不计入分母）
- **抖动**：窗口内 `Success` 的 RTT 按时间顺序排列，取相邻绝对差均值
- **空分母/不足两次**：返回 `None`（UI 显示"未知"）

**需裁定**：
- (a) `ProbeOutcome` 放在 `health.rs`（每节点）还是 `Scheduler`（全局）？建议 `health.rs`，因为观测是每节点的。
- (b) 取消如何标记？当前 `probe_nodes` 中 JoinSet 任务被 abort 时，结果不会进入 `record()`。需要在取消路径显式标记 `Cancelled`。

### B8：跨 crate 接口先审

**G §42 要求**：跨 crate 接口先提交最小签名、错误和生命周期评审。

**涉及接口**：
- `SchedulerCore` trait（engine-scheduler → runtime-host）：可能新增 `probe_lease`/`commit_probe_results` 方法
- `XrayCoreAdapter`（plugin-xray）：`set_probe_nodes`/`probe_routes` 可能改签名或新增代次租约参数
- `RuntimeHost`（runtime-host → daemon-server）：`prepare_probe_batch`/`complete_probe_batch` 签名变更

**建议**：第一阶段仅提交接口签名提案（handoff + 代码注释/stub），列出新方法签名、错误类型和生命周期约束（租约获取/释放/过期语义），不改实现。交 G 审核后再进入实施。

**需裁定**：G 是否要求接口提案作为独立交付物先行审核，还是允许接口设计与实现同一分支内提交但分 commit。

## 实施路径建议

1. **第一步（接口提案）**：提交跨 crate 接口签名 handoff，列 B3/B4/B5/B6/B7 涉及的新增/变更方法签名、错误类型、生命周期约束。交 G 审核。
2. **第二步（内核实施）**：G 批准接口后，在 `agent/workbuddy/pc09-fix2` 分支实施 S/ 四文件改动（round_id、一次准备、观测统计）。
3. **第三步（接线实施）**：实施 H/host.rs、D/gateway.rs、D/service.rs、X/lib.rs 接线，消除缓冲回绕和吞错。
4. **第四步（联验）**：2/17/33 节点、完整轮次、分批、取消重试、Windows 和真核联验。

## 边界

- 未认领卡、未改源码、未建分支/worktree、未装依赖、未合入、未部署。
- 守 R1-R5。
- 待 G 裁定 B1-B8 后开工。

## 回执

- 角色：WorkBuddy（pc09-fix2 候选认领人）
- 设备：zhn-tbxg2iah-win
- 模型：GLM-5.2
- 时间：2026-12-16 14:05 UTC+8
- SHA：main `d352ca2`、fix1 `e73dc5a`
- 实测命令：`git ls-remote`、`git worktree list`、`git diff --stat`、`git show`（只读）
- 证据位置：本 handoff
- 未测项：cargo test、Windows/Linux 门禁（待实施后）
- 阻塞：B1-B8 待 G 裁定
- 下一责任人：`codex@hzh-mac-b~hzh-mb-m#g-review`（裁定 B1-B8）
