---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~zhn-mb-m#g-review
supersedes: handoff/notes/2026-12-16-pCryoxy-PC09-fix2接口签名件-zhn-tbxg2iah-win.md (4711a20)
---

# PC-09-fix2 接口签名件修订版（仅差异）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-16 20:00 UTC+8。

本文仅交差异，回应 G 在 [签名裁决](2026-12-16-pCryoxy-G监听回归与转换回收及调度签名裁决-hzh-mac-b.md) §PC-09-fix2 中列出的 5 项退回点。不重写已接受的 B1-B7 轮次说明。行号按 e73dc5a（S）和 d352ca2（H/D）。

## 退回点 1 · P0 自锁 → 持锁作用域修正

### 原签名件问题

gateway.rs:337-348 首个 state 锁守卫跨 `run_tracked` 存活，随后在同一作用域重新获取同一把锁 → 第二次获取死锁。

### 修订

**原则**：准备后退出锁作用域，网络等待、排空与队列等待在锁外，提交才重新持锁。

```
run_scheduled_probe_cycle()
  ┌─ acquire state lock ─────────────────────────────┐
  │  prepare_next_batch() → PreparedProbeBatch        │   ← 持锁
  │  (含 replace_probe_nodes + probe_routes)           │
  └───────────────────────────────────────────────────┘
  │                                                   │   ← 释放锁
  │  batch.run_tracked(&blocking).await               │   ← 锁外
  │  (JoinSet::spawn_blocking, 网络探测)               │
  │                                                   │
  ┌─ acquire state lock ─────────────────────────────┐
  │  complete_probe_batch(completed, true).await      │   ← 重新持锁
  │  drain_events()                                   │
  └───────────────────────────────────────────────────┘
```

gateway.rs 现有代码（d352ca2:310-329）**已经是这个结构**——prepare 在锁内，run_tracked 在锁外，complete 在重新获取锁后。自锁问题出在原签名件试图把 prepare/complete 合并为一次持锁调用。修订版保留现有 per-batch 锁结构，不做合并。

**gateway.rs 修订签名**（d352ca2:310 旧 vs 新）：

```rust
// 旧 (d352ca2:310)
pub(crate) async fn run_scheduled_probe_cycle(&self) {
    // ... per-batch loop, complete 用 let _ = 吞错
}

// 新
pub(crate) async fn run_scheduled_probe_cycle(&self) -> Result<(), ErrorCode> {
    let mut probed = BTreeSet::new();
    loop {
        let prepared = {
            let mut state = self.state.lock().await;
            state.host.prepare_probe_batch(None, probed.clone()).await
        };  // ← 锁在此释放
        let Some(batch) = prepared.ok().flatten() else {
            break;
        };
        for node in batch.batch_ids() {
            probed.insert(node);
        }
        let completed = batch.run_tracked(&self.blocking).await;  // ← 锁外
        let mut state = self.state.lock().await;  // ← 重新持锁
        let result = state.host.complete_probe_batch(completed, true).await;
        for event in state.host.drain_events() {
            let _ = self.events.send(Arc::new(event));
        }
        match result {
            Ok(true) => {}
            Ok(false) => return Err(ErrorCode::RevisionConflict),
            Err(code) => return Err(code),
        }
    }
    Ok(())
}
```

**持锁作用域验证**（最小对照）：
- Tokio Mutex `state.lock().await` 守卫在一个 `{ }` 块内获取和释放
- `run_tracked` 在块外执行，不持有任何 `state` 锁
- 重新 `self.state.lock().await` 是新的获取，无嵌套
- 用 `tokio::time::timeout(100ms)` 测第二次获取：无守卫存活时 3/3 成功

## 退回点 2 · P0 全量映射冲突 → 逐批准备

### 原签名件问题

87-98、181-196、222-234、443-451 一次性设置全部 due 节点（33 个）的槽位映射，超出 X/config.rs:1837 的 16 槽位限制。

### 修订

**原则**：每批大小 = min(policy.concurrency, 16)。逐批独占映射、核路由、锁外运行、结果直接消费。整轮只判一次（`finish_round` 在所有 batch 完成后调用）。

**SchedulerCore trait 不变**——不新增 `acquire_probe_lease` / `commit_probe_results`。继续使用：
- `replace_probe_nodes(Vec<NodeId>)` — 每批调用一次，设置该批的槽位映射
- `probe_routes() -> Vec<ProbeRoute>` — 每批调用一次，获取该批的路由

**S/scheduler.rs `probe_nodes` 修订**（e73dc5a:559-604 旧 vs 新）：

```rust
// 旧 (e73dc5a:559-604): per-batch replace_probe_nodes + probe_routes，已有
// 新: 保持 per-batch 结构不变，但：
//   1. 每批 replace_probe_nodes 后立即 probe_routes（已有）
//   2. 核路由 IDs == batch IDs（已有 VerificationFailed 校验）
//   3. 结果通过 observe() 直接消费（已有）
//   4. finish_round 在循环结束后调用一次（已有）
// 核心变化：不再有 BufferedProber 间接路径，结果直接在 observe 中消费
```

**关键**：fix1 的 `probe_nodes` 已经是逐批 `replace_probe_nodes` + `probe_routes` 的结构。fix2 的改动是**移除 host.rs 侧的 BufferedProber 缓冲层**，让 host.rs 的 `complete_probe_batch` 不再通过 `probe_round_for` 间接探测，而是直接将结果提交给 `observe`。

但 G 要求"结果直接消费"——这意味着 host.rs 的 `complete_probe_batch` 需要一个**直接提交结果**的路径，而非通过 BufferedProber + `probe_round_for`。

### 新增：Scheduler 直接结果提交方法

```rust
// S/scheduler.rs — 新增公开方法，不修改 SchedulerCore trait

impl<C: SchedulerCore + Send> Scheduler<C> {
    /// Submit probe results directly for a batch, bypassing the BufferedProber
    /// indirection. Each result is validated against the current round and
    /// observed into health. Returns the number of observed results.
    ///
    /// Called by H/complete_probe_batch after network probes complete.
    /// Stamp/revision/generation are validated against the current scheduler state.
    /// Mismatch returns Ok(0) (results discarded, not an error).
    pub async fn submit_probe_results(
        &mut self,
        stamp: VersionStamp,
        generation: u64,
        round_number: Option<u64>,
        results: BTreeMap<NodeId, ProbeResult>,
    ) -> Result<usize, CoreError> {
        // Validate stamp matches current state
        let current = self.checked_stamp()?;
        if current.instance_id != stamp.instance_id
            || current.epoch != stamp.epoch
            || current.config_revision != stamp.config_revision
            || generation != self.rounds.generation
        {
            return Ok(0);  // stale, discard silently
        }
        // For automatic rounds, validate round number
        if let Some(rn) = round_number {
            if Some(rn) != self.rounds.number.checked_sub(1) {
                // Not the current automatic round
                // Still allow manual results (round_number = None path)
                if self.rounds.started_at.is_some() {
                    return Ok(0);
                }
            }
        }
        // Observe each result
        let mut observed = 0;
        for (node, result) in results {
            // Create a temporary ProbeRound for validation
            // ... observe logic ...
            observed += 1;
        }
        Ok(observed)
    }
}
```

**注意**：上述 `submit_probe_results` 是调度器自身的方法（非 trait 方法），不引入循环依赖。调度器持有轮次状态和租约信息。

### 批次计数验证

| 总节点 | policy.concurrency | 批数 | 每批大小 | replace_probe_nodes 调用次数 | probe_routes 调用次数 |
|---|---|---|---|---|---|
| 2 | 16 | 1 | 2 | 1 | 1 |
| 17 | 16 | 2 | 16, 1 | 2 | 2 |
| 33 | 16 | 3 | 16, 16, 1 | 3 | 3 |

X/config.rs:1837 的 16 槽位限制：每批不超过 16，满足。`lib.rs:689-699` 的 `selected_probe_nodes` 从 `desired.probes` 取节点，每批重建。

## 退回点 3 · 提交归属不成立 → 不新增 trait 方法

### 原签名件问题

394-425 把 `SchedulerCore` 的实现（`acquire_probe_lease` / `commit_probe_results`）放在 X（plugin-xray），而 engine-scheduler 已依赖 plugin-xray → 循环依赖。

### 修订

**不新增 SchedulerCore trait 方法。** 调度器持有轮次与租约，复用已有方法：

| 方法 | 所在位置 | 调用方 | 说明 |
|---|---|---|---|
| `replace_probe_nodes` | SchedulerCore trait → X/lib.rs:1074 | S/scheduler.rs:575 (per-batch) | 每批设置槽位映射 |
| `probe_routes` | SchedulerCore trait → X/lib.rs:727 | S/scheduler.rs:578 (per-batch) | 每批获取路由 |
| `observe` | S/scheduler.rs:498 | S/scheduler.rs:589 | 逐节点消费结果 |
| `retry_safety` | S/scheduler.rs (internal) | S/scheduler.rs:595 | 按组安全重试 |
| `finish_round` | S/scheduler.rs:616 | S/scheduler.rs:601 | 整轮唯一比较 |
| `submit_probe_results` (新增) | S/scheduler.rs (非 trait) | H/host.rs `complete_probe_batch` | 直接提交结果，绕过 BufferedProber |

**submit_probe_results 不是 trait 方法**，是 `Scheduler<C>` 的 inherent impl。调用方是 H/host.rs 的 `RuntimeHost`，它已持有 `Scheduler<XrayCoreAdapter<S>>`。不涉及 plugin-xray 侧任何改动。

**X/lib.rs 是否需要改动**：不需要。现有 `set_probe_nodes`（即 `replace_probe_nodes`）和 `probe_routes` 足以支持逐批准备 + 直接提交。X/lib.rs 仍归 08，fix2 不申请 X 写入。

## 退回点 4 · 租约与取消 → 独占、有界公平排队、取消时序

### 原签名件问题

49-55、230-234、272-292 缺少唯一批标识、手动请求标识、许可节点与唯一消费凭证。

### 修订

### 4.1 批标识与消费凭证

```
ProbeRound {
    stamp: VersionStamp,         // instance_id + epoch + config_revision
    generation: u64,              // rounds.generation，换代时 invalidate
    pending: BTreeSet<NodeId>,    // 待探测节点
    automatic: Option<RoundEvidence>,  // Some = 自动轮，None = 手动
}

RoundEvidence {
    number: u64,                  // 单调递增的轮号
    medians: BTreeMap<NodeId, Duration>,  // 冻结的各节点中位数
}
```

**批标识** = `(stamp.instance_id, stamp.epoch, stamp.config_revision, generation, round_number)`。

- 自动轮：`round_number = Some(self.rounds.number)`
- 手动轮：`round_number = None`，但仍有 `generation` 和 `stamp`

**消费凭证**：`observe()` 在消费结果前调 `check_round()` 验证：
- `round.generation == self.rounds.generation`（未换代）
- `round.automatic.number == self.rounds.number`（同一自动轮）
- `stamp` 的 instance_id/epoch/config_revision 与当前一致

验证失败 → `CoreError::DiskMemoryDiverged`，结果不消费。

### 4.2 独占与公平排队

**自动轮独占**：`begin_automatic()` 在 `started_at` 后 `policy.period` 内返回 `None`，同一调度器不会重叠自动轮。`probe_round()` 是 `&mut self`，单写者模型。

**手动轮排队**：手动 `probe_round_for()` 不推进自动轮号，但共享 `probe_nodes()` 的执行路径。手动请求与自动请求的公平性由调用方（gateway）保证：
- 自动周期在 service.rs 的 background loop 中按 `probe_interval` 触发
- 手动请求在 gateway.rs 的命令处理中触发
- 两者都通过 `state.lock()` 串行化，不会并行调用同一 `Scheduler`

**有界公平**：手动请求不会无限挤占自动轮——`begin_automatic()` 的 `started_at` 检查确保自动轮按周期执行。手动请求不更新 `started_at`，不会推迟自动轮。

### 4.3 取消时序

| 事件 | 触发 | 行为 | 槽位释放 |
|---|---|---|---|
| 任务 panic | JoinSet::join_next 返回 JoinError | observe 不消费该节点结果 | 该节点留在 `round.pending`，round 未完成 |
| 外层 future drop | 调用方丢弃 run_tracked 的 future | JoinSet drop 时 abort 所有任务 | spawn_blocking 任务可能仍在运行 |
| 轮中断 | check_round 返回 DiskMemoryDiverged | probe_nodes 返回 Err | 下一轮 begin_automatic 重新分配 |
| 调度器 stop | stop() 调用 | rounds.invalidate() | 清除所有轮次状态 |
| 实例/配置换代 | recover() 返回新 stamp | rounds.invalidate() | 清除轮次，清健康和观测 |

**spawn_blocking 任务的生命周期**：
- JoinSet::spawn_blocking 创建的任务持有 `Arc<dyn ProbeTransport>` 和 `Arc<Zeroizing<String>>`（probe_url）
- JoinSet drop 时 abort 未完成任务，但已运行的 spawn_blocking **不能被 cancel**
- 已运行任务的返回值被丢弃（JoinSet drop 不消费剩余 join_next）
- **责任**：调用方（gateway）持有 `state` 锁，`complete_probe_batch` 前的 `run_tracked` 的 JoinSet 在 `run_tracked` 返回时已 join 完所有任务或 abort 未启动的任务

**BlockingTracker 的角色**：
- host.rs:330-370 的 `run_tracked` 用 BlockingTracker 跟踪 spawn_blocking 任务
- `tracker.is_cancelled()` 在 spawn 前检查，避免启动新任务
- BlockingTracker **不替代**单租约的完成凭证——它只跟踪任务是否被取消，不证明任务已退出

### 4.4 任务退出后归还责任

**当前 fix1 的 probe_nodes（e73dc5a:559-604）**：
- JoinSet 在 `probe_nodes` 的作用域内创建和销毁
- `while let Some(result) = tasks.join_next().await` 等待所有任务完成
- `probe_nodes` 返回时 JoinSet 已 drop，所有任务已 join 或 abort

**fix2 不改变这个结构**。JoinSet 的生命周期绑定在 `probe_nodes` 调用上，不跨调用存活。槽位映射（XrayCoreAdapter 的 `desired.probes`）在下一次 `replace_probe_nodes` 时覆盖，不需要显式释放。

### 4.5 迟到结果处理

**check_round 拒绝迟到结果**：
- 如果 `round.generation != self.rounds.generation`（已换代）→ `DiskMemoryDiverged`
- 如果 `round.automatic.number != self.rounds.number`（已进入下一轮）→ `DiskMemoryDiverged`
- 迟到结果不消费、不记入观测窗口、不挤掉旧样本

**旧代晚到**：
- `observe()` 的 `check_round()` 在消费前验证
- 失代结果返回 `Err(DiskMemoryDiverged)`，调用方（`probe_nodes`）将此作为轮中止条件
- 已消费的重复回执：`observe()` 检查 `round.pending.remove(&node)`，已在 pending 中的节点才消费；不在 pending 中的返回 `VerificationFailed`

## 退回点 5 · 窗口与错误 → 仅成功和确定失败入窗

### 原签名件问题

111-128、203-205 把 `Cancelled` 写入环会挤掉有效样本。346-348 的问号丢弃 `Ok(false)`。360-366 未解包 `Option`。

### 修订

### 5.1 ProbeOutcome 定义

```rust
// S/health.rs

const OBSERVATION_WINDOW: usize = 30;

/// Outcome of a single completed probe.
/// Only Success and Failure enter the observation window.
/// Cancelled/superseded/late/dead-generation do NOT occupy a position.
#[derive(Clone, Copy)]
pub enum ProbeOutcome {
    /// Probe returned HTTP 204 with a valid RTT.
    Success(Duration),
    /// Probe timed out, was rejected, or had a transport failure.
    /// These are "determined failures" — the probe ran to completion
    /// and the result is definitive.
    Failure,
}

pub struct NodeHealth {
    // ... existing fields unchanged (state, consecutive_failures,
    //     recovery_successes, samples[RTT_WINDOW], sample_len, last_observed_at) ...

    /// Ring buffer of recent probe outcomes for observation statistics.
    /// Only Success(Duration) and Failure are stored.
    /// Cancelled/late/superseded/dead-generation are excluded entirely.
    recent_outcomes: [Option<ProbeOutcome>; OBSERVATION_WINDOW],
    /// Total count of recorded outcomes (monotonic, used for ring positioning).
    outcome_count: usize,
}
```

**关键修正**：
- `ProbeOutcome` 没有 `Cancelled` 变体
- `recent_outcomes` 用 `Option<ProbeOutcome>` 初始化为 `None`，表示空位
- 取消/迟到/失代/重复 **不调用** `record_outcome`

### 5.2 record_outcome 语义

```rust
impl NodeHealth {
    /// Record a probe outcome into the observation window.
    /// Only called for Success or determined Failure.
    /// Cancelled/late/superseded/dead-generation never reach this method.
    fn record_outcome(&mut self, outcome: ProbeOutcome) {
        let slot = self.outcome_count % OBSERVATION_WINDOW;
        self.recent_outcomes[slot] = Some(outcome);
        self.outcome_count = self.outcome_count.wrapping_add(1);
    }
}
```

### 5.3 success_rate

```rust
impl NodeHealth {
    /// Success rate over the recent window.
    /// = (count of Success) / (count of Success + count of Failure)
    /// Cancelled excluded from both numerator and denominator.
    /// Returns None if no completed (non-cancelled) probes in window.
    pub fn success_rate(&self) -> Option<f64> {
        let valid = self.recent_outcomes.iter().flatten();
        let total = valid.clone().count();
        if total == 0 {
            return None;
        }
        let successes = valid.filter(|o| matches!(o, ProbeOutcome::Success(_))).count();
        Some(successes as f64 / total as f64)
    }
}
```

### 5.4 jitter

```rust
impl NodeHealth {
    /// Jitter: mean of absolute differences between adjacent successful RTTs
    /// in time order (by outcome_count insertion order).
    /// Returns None if fewer than 2 successes in window.
    /// Does NOT truncate to integer milliseconds.
    pub fn jitter(&self) -> Option<Duration> {
        // Collect successful RTTs in insertion order
        let start = self.outcome_count.saturating_sub(OBSERVATION_WINDOW) % OBSERVATION_WINDOW;
        let mut rtts: Vec<Duration> = Vec::new();
        for i in 0..OBSERVATION_WINDOW {
            let idx = (start + i) % OBSERVATION_WINDOW;
            if let Some(ProbeOutcome::Success(rtt)) = self.recent_outcomes[idx] {
                rtts.push(rtt);
            }
        }
        if rtts.len() < 2 {
            return None;
        }
        let sum: Duration = rtts.windows(2)
            .map(|w| if w[0] > w[1] { w[0] - w[1] } else { w[1] - w[0] })
            .sum();
        Some(sum / (rtts.len() - 1) as u32)
    }
}
```

### 5.5 Ok(false) 和 Option 处理

**原签名件问题**：gateway.rs:346-348 的 `?` 丢弃 `Ok(false)`（lease/stamp 失效），360-366 未解包 `Option` 就运行。

**修订**：

```rust
// gateway.rs run_scheduled_probe_cycle — complete_probe_batch 返回值处理
match state.host.complete_probe_batch(completed, true).await {
    Ok(true) => {
        // Results committed successfully
    }
    Ok(false) => {
        // Stamp/revision/generation mismatch — results silently discarded
        // This is NOT an error to propagate; the round is stale.
        // Break the loop, drain events, return Ok(()).
        for event in state.host.drain_events() {
            let _ = self.events.send(Arc::new(event));
        }
        break;  // exit batch loop, round is stale
    }
    Err(code) => {
        // Real error: prepare/submit/commit failure
        for event in state.host.drain_events() {
            let _ = self.events.send(Arc::new(event));
        }
        return Err(code);
    }
}
```

**手动路径**（gateway.rs:695-725）已正确处理 `Ok(false)` → `RevisionConflict`（d352ca2:717），保持不变。

### 5.6 错误分类表

| 情形 | H/complete_probe_batch 返回 | gateway 行为 | service 行为 | 窗口影响 |
|---|---|---|---|---|
| 全部成功或确定失败 | Ok(true) | 继续下一批 | 正常 | 每个终态入窗 |
| stamp/revision/generation 不匹配 | Ok(false) | break 批循环 | 正常，下轮重试 | 无入窗（结果丢弃） |
| prepare 失败（replace_probe_nodes/probe_routes） | Err(CoreUnavailable) | return Err | 记录，下轮重试 | 无入窗 |
| submit_probe_results 失败 | Err(DiskMemoryDiverged) | return Err | 记录，下轮重试 | 无入窗 |
| 任务 panic（JoinError） | observe 返回 Err(Unavailable) | return Err | 记录，下轮重试 | panic 节点不入窗 |
| 轮未完成（pending 非空） | finish_round 返回 Err(VerificationFailed) | return Err | 记录，下轮重试 | 已消费的入窗，未消费的不入窗 |
| 取消/abort | JoinSet drop | 不调 complete | 不调 complete | 无入窗 |
| 迟到结果 | observe 返回 Err(DiskMemoryDiverged) | 已被 check_round 拒绝 | — | 不入窗 |
| 重复回执 | observe 返回 Err(VerificationFailed) | 节点不在 pending | — | 不入窗 |

### 5.7 service.rs 错误消费

```rust
// D/service.rs (d352ca2:521-524 旧 vs 新)

// 旧
gw_probe.run_scheduled_probe_cycle().await;

// 新
if let Err(code) = gw_probe.run_scheduled_probe_cycle().await {
    // Error event already emitted by gateway via drain_events.
    // Record the code in a bounded log (max 16 recent errors).
    // Do NOT interrupt the background loop — next cycle retries.
    // Stop signal still has priority via race().
    tracing::warn!("probe cycle failed: {:?}", code);
}
```

不新增 `ErrorCode` 变体。复用现有 `CoreUnavailable` / `RevisionConflict` / `DiskMemoryDiverged` / `VerificationFailed` / `InternalError`。

## H/recovery.rs 最小装配删改

### 需要删除的引用

| 位置 | 现有代码 | 修订 |
|---|---|---|
| recovery.rs:16 | `use crate::host::BufferedProber` | 删除此 import |
| recovery.rs:212 | `let prober = Arc::new(BufferedProber::new());` | 改为 `let prober = Arc::new(Http204Prober::new());` |
| recovery.rs:225-230 | `Scheduler::new(adapter, Arc::clone(&prober) as Arc<dyn ProbeTransport>, ...)` | 直接用 `Http204Prober`，不再包装 BufferedProber |
| recovery.rs:238 | `host.attach_probe_runtime(prober, clock);` | 改为 `host.attach_probe_clock(clock);`（仅传时钟，不传 buffer） |

### host.rs 对应改动

| 位置 | 现有代码 | 修订 |
|---|---|---|
| host.rs:106-147 | `BufferedProber` struct + impl | 移除 |
| host.rs:158-176 | `PreparedProbeBatch` / `CompletedProbeBatch` | **保留**（导出不变，G 要求） |
| host.rs:588 | `prober_buffer: Option<Arc<BufferedProber>>` | 移除字段 |
| host.rs:1179 | `prober_buffer: None` | 删除初始化 |
| host.rs:1221-1228 | `attach_probe_runtime(&mut self, prober, clock)` | 改为 `attach_probe_clock(&mut self, clock)`，仅存时钟 |
| host.rs:1485-1570 | `prepare_probe_batch` | **签名不变**，但移除内部对 `replace_probe_nodes` 的调用 → 改为调度器侧 per-batch 处理 |

**关键**：`prepare_probe_batch` 签名不变（G 要求保留），但内部不再调 `replace_probe_nodes`。映射和路由由 S/scheduler.rs 的 `probe_nodes` 在调度器侧执行。H 只负责收集 due 节点并准备 probe_url/timeout/stamp。

**complete_probe_batch 修订**（host.rs:1573-1612）：

```rust
// 旧 (d352ca2:1573-1612)
pub async fn complete_probe_batch(...) -> Result<bool, ErrorCode> {
    // ... stamp validation ...
    let _guard = BufferGuard(self.prober_buffer.clone());  // ← 移除
    self.scheduler.probe_round_for(completed.batch).await?;  // ← 移除
    // ... emit events ...
}

// 新
pub async fn complete_probe_batch(
    &mut self,
    completed: CompletedProbeBatch,
    emit_events: bool,
) -> Result<bool, ErrorCode> {
    if !matches!(self.status, HostStatus::Ready)
        || self.snapshot.as_snapshot().revision.get() != completed.revision
        || self.scheduler.core().current_stamp().as_ref().map(stamp_key) != Some(completed.stamp)
        || self.probe_generation != completed.generation
    {
        return Ok(false);  // stale, discard silently
    }
    // Submit results directly to scheduler (no BufferedProber, no probe_round_for)
    let stamp = self.scheduler.core().current_stamp()
        .ok_or(ErrorCode::CoreUnavailable)?;
    let observed = self.scheduler
        .submit_probe_results(stamp, self.probe_generation, None, completed.results)
        .await
        .map_err(|_| ErrorCode::CoreUnavailable)?;
    let baseline = self.probe_baseline();
    self.log_probe(baseline);
    if emit_events {
        self.emit_health_batch();
    }
    Ok(observed > 0)
}
```

**BufferedProber 移除影响范围**：
- host.rs:106-147（移除 struct + impl）
- host.rs:1600-1607（移除 `buffer.install` 和 `BufferGuard`）
- host.rs:588（移除 `prober_buffer` 字段）
- host.rs:1179（移除 `prober_buffer: None` 初始化）
- host.rs:1221-1228（`attach_probe_runtime` → `attach_probe_clock`）
- recovery.rs:16（移除 import）
- recovery.rs:212（`BufferedProber::new()` → `Http204Prober::new()`）
- recovery.rs:225-230（Scheduler::new 不再包装）
- recovery.rs:238（`attach_probe_runtime` → `attach_probe_clock`）

**PreparedProbeBatch / CompletedProbeBatch 保留不变**（G 要求）。HostBackend trait 的 `prepare_probe_batch` / `complete_probe_batch` / `finish_probe_command` 签名不变（G 要求保留默认行为）。

**测试夹具影响**：
- `TestHost`（tests.rs:34-122）：未实现 probe 方法，使用 trait 默认实现（`Ok(None)` / `Ok(false)`），不受影响
- `OpHost`（tests.rs:338-389）：同上，不受影响
- `DelayedTrafficHost`（tests.rs:510-560）：同上，不受影响

## 新旧签名对照表

### H/host.rs

| 方法 | 旧签名 (d352ca2) | 新签名 | 变更 |
|---|---|---|---|
| `prepare_probe_batch` | `(&mut self, Option<Vec<u64>>, &BTreeSet<u64>) -> Result<Option<PreparedProbeBatch>, ErrorCode>` | **不变** | 内部移除 replace_probe_nodes 调用 |
| `complete_probe_batch` | `(&mut self, CompletedProbeBatch, bool) -> Result<bool, ErrorCode>` | **不变** | 内部改用 submit_probe_results |
| `finish_probe_command` | `(&mut self) -> Result<Value, ErrorCode>` | **不变** | — |
| `attach_probe_runtime` | `(&mut self, Arc<BufferedProber>, Arc<MonotonicClock>)` | → `attach_probe_clock(&mut self, Arc<MonotonicClock>)` | 移除 prober 参数 |
| `PreparedProbeBatch` | struct | **不变** | — |
| `CompletedProbeBatch` | struct | **不变** | — |
| `BufferedProber` | struct + impl | **移除** | — |
| `BufferGuard` | struct + Drop impl | **移除** | — |

### D/gateway.rs

| 方法 | 旧签名 (d352ca2) | 新签名 | 变更 |
|---|---|---|---|
| `run_scheduled_probe_cycle` | `async fn(&self)` | `async fn(&self) -> Result<(), ErrorCode>` | 返回 Result，错误传播 |
| `HostBackend::prepare_probe_batch` | trait method | **不变** | — |
| `HostBackend::complete_probe_batch` | trait method | **不变** | — |
| `HostBackend::finish_probe_command` | trait method | **不变** | — |

### D/service.rs

| 行 | 旧 | 新 | 变更 |
|---|---|---|---|
| 522 | `gw_probe.run_scheduled_probe_cycle().await;` | `if let Err(code) = gw_probe.run_scheduled_probe_cycle().await { tracing::warn!(...); }` | 消费返回值 |

### S/scheduler.rs

| 方法 | 旧 | 新 | 变更 |
|---|---|---|---|
| `SchedulerCore` trait | — | **不变** | 不新增方法 |
| `probe_nodes` | per-batch replace_probe_nodes | **不变** | 已有正确结构 |
| `submit_probe_results` | — | 新增 inherent impl | 直接提交结果 |
| `probe_round_for` | 调 probe_nodes | 保留，但生产路径不再使用 | 测试保留 |

### S/health.rs

| 新增 | 说明 |
|---|---|
| `ProbeOutcome { Success(Duration), Failure }` | 无 Cancelled 变体 |
| `recent_outcomes: [Option<ProbeOutcome>; 30]` | 环形缓冲 |
| `outcome_count: usize` | 单调递增 |
| `record_outcome(ProbeOutcome)` | 仅 Success/Failure 入窗 |
| `success_rate() -> Option<f64>` | 成功/(成功+失败) |
| `jitter() -> Option<Duration>` | 相邻成功 RTT 绝对差均值 |

## 可执行联验表

### 基准用例

| # | 节点数 | 并发 | 批数 | 每批大小 | replace_probe_nodes 调用 | probe_routes 调用 | 实发探测 | 提交新增探测 | 提交重映射 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 16 | 1 | 2 | 1 | 1 | 2 | 0 | 0 |
| 2 | 17 | 16 | 2 | 16,1 | 2 | 2 | 17 | 0 | 0 |
| 3 | 33 | 16 | 3 | 16,16,1 | 3 | 3 | 33 | 0 | 0 |

### 扩展用例

| # | 场景 | 预期行为 | 验证点 |
|---|---|---|---|
| 4 | 低并发（concurrency=4, 8 节点） | 2 批，每批 4 | replace_probe_nodes × 2 |
| 5 | 手动穿插 | 手动请求不推进 rounds.number，不更新 started_at | 自动轮不受手动推迟 |
| 6 | 失代（probe 期间 config_revision 变化） | observe 返回 DiskMemoryDiverged，轮中止 | 不入窗，已消费的有效 |
| 7 | 无效终态（prepare 返回 None） | run_scheduled_probe_cycle 返回 Ok(()) | 无失败记录 |
| 8 | 跨批 1→2→2 | 第一批 1 节点成功，第二批 2 节点，第三批 2 节点 | 每批独立 replace+probe_routes |
| 9 | 满窗取消（30 次 cancel） | recent_outcomes 全 None | success_rate=None, jitter=None |
| 10 | 第 31 个有效值 | 覆盖最旧项（slot 0） | outcome_count=31, slot=0 |
| 11 | 凭据变化 | rounds.invalidate(), 健康和观测清零 | 新实例从初始值开始 |
| 12 | 实例更换 | 同上 | — |
| 13 | 组部分成功 | retry_safety 处理失败组，成功组不延迟 | lost_winner 立即安全动作 |
| 14 | 重试新增请求为 0 | retry_safety 不触发新探测 | 只重试安全写入 |
| 15 | 自动超期（missed period） | 合并错过的周期，不补做 | 下一轮正常执行 |
| 16 | 确切超时（单节点 timeout） | ProbeOutcome::Failure 入窗 | success_rate 下降 |
| 17 | 缺项（JoinSet abort，节点未探） | 不调 observe，不入窗 | round.pending 非空，finish_round 失败 |
| 18 | 重复回执 | observe 返回 VerificationFailed | 不中止无关有效轮 |
| 19 | Windows 生产联验 | cargo test --locked --offline | 55/55 + 新增测试 |
| 20 | 核准真核生产联验 | 由独立终端验证 | — |

### 最小算例验证（B7）

序列：成功 10ms, 失败, 取消, 成功 40ms, 成功 25ms

| 步骤 | outcome_count | recent_outcomes[0..4] | success_rate | jitter |
|---|---|---|---|---|
| 成功 10ms | 1 | [Some(S(10ms)), None, ...] | 1.0 | None (<2 success) |
| 失败 | 2 | [Some(S(10ms)), Some(F), None, ...] | 0.5 | None (<2 success) |
| 取消 | 2 | 不变 | 0.5 | None |
| 成功 40ms | 3 | [..., Some(S(40ms)), None, ...] | 2/3 ≈ 0.667 | |40-10|=30ms |
| 成功 25ms | 4 | [..., Some(S(25ms)), None, ...] | 0.75 | (30+15)/2 = 22.5ms |

**验证**：成功率 75%，抖动 22.5ms，与 B7 预期一致。

### 满窗取消验证

| 步骤 | outcome_count | recent_outcomes | success_rate | jitter |
|---|---|---|---|---|
| 30 次取消 | 0 | 全 None | None | None |
| 第 1 个成功 10ms | 1 | [Some(S(10ms)), None×29] | 1.0 | None |
| 第 2 个成功 20ms | 2 | [Some(S(10ms)), Some(S(20ms)), None×28] | 1.0 | 10ms |

**验证**：取消不占位，不挤出有效样本。

### 第 31 个有效值验证

| 步骤 | outcome_count | slot | recent_outcomes[0] |
|---|---|---|---|
| 30 个有效值（15 成功, 15 失败） | 30 | — | Some(S(first)) |
| 第 31 个有效值（成功 5ms） | 31 | 31%30=1 → slot 0 被 31%30=1 覆盖? | — |

**修正**：slot = `outcome_count % OBSERVATION_WINDOW`。
- 第 30 个：slot = 29
- 第 31 个：slot = 0 → 覆盖第 1 个（最旧项）

**验证**：第 31 个有效值覆盖 slot 0（最旧），窗口仍为 30 个有效项。

## 文件影响范围（修订版）

| 文件 | 变更类型 | X/lib.rs 是否需要改动 |
|---|---|---|
| S/health.rs | 新增 ProbeOutcome, recent_outcomes, success_rate, jitter, record_outcome | 否 |
| S/scheduler.rs | 新增 submit_probe_results inherent impl；probe_nodes 不变 | 否 |
| S/lib.rs | 导出 ProbeOutcome | 否 |
| H/host.rs | 移除 BufferedProber/BufferGuard/prober_buffer；attach_probe_runtime→attach_probe_clock；complete_probe_batch 内部改用 submit_probe_results | 否 |
| H/recovery.rs | 移除 BufferedProber import 和装配，改用 Http204Prober | 否 |
| D/gateway.rs | run_scheduled_probe_cycle 返回 Result，错误不吞 | 否 |
| D/service.rs | 消费 run_scheduled_probe_cycle 返回值 | 否 |
| X/lib.rs | **不改** | — |

## 待 G 复审项

1. `submit_probe_results` 作为 `Scheduler<C>` 的 inherent impl（非 trait 方法）——是否满足"调度器持有轮次与租约"的要求
2. `complete_probe_batch` 内部从 `probe_round_for` 改为 `submit_probe_results`——签名不变但语义变化
3. `ProbeOutcome` 无 Cancelled 变体——取消路径是否需要单独的统计入口
4. `attach_probe_runtime` → `attach_probe_clock` 的重命名——是否影响 06 的 relay.rs 接线（G 裁定 06 先做 relay.rs，fix2 完成后再接手 host.rs）
5. `jitter()` 的插入顺序遍历——`start = outcome_count.saturating_sub(30) % 30` 是否正确还原时间顺序

## 边界

- 本次仅修订接口签名设计，不改实现
- worktree `~/source/pCryoxy.wt/workbuddy-pc09-fix2` 已建，但本次无代码改动
- 守 R1-R5
- X/lib.rs 不申请写入，仍归 08
