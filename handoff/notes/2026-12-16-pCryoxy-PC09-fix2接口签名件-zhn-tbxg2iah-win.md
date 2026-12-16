---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~hzh-mb-m#g-review
---

# PC-09-fix2 跨 crate 接口签名件（G 裁定 B1-B8 后第一步）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-16 15:25 UTC+8。

## 基座

- 分支：`agent/workbuddy/pc09-fix2`，从 `e73dc5a`（fix1 冻结内核）起步
- Worktree：`~/source/pCryoxy.wt/workbuddy-pc09-fix2`
- origin/main：`d352ca2`

## 现状盘点（fix1 冻结内核已有）

fix1 已实现：
- `AutomaticRounds { generation, number, started_at, candidates }` — 显式轮次标识
- `RoundEvidence { number, medians }` — 轮次证据
- `ProbeRound { stamp, generation, pending, automatic }` — 探测轮上下文
- `probe_round()` — 自动周期入口，分配 round number
- `probe_round_for()` — 手动入口，`automatic: None`，不推进滞回
- `observe()` — 校验 round generation/number，迟到丢弃
- `finish_round()` — 轮末唯一比较（`compare_latency`）
- `check_round()` — 代次/轮号/实例校验
- `retry_safety()` — 按组重试，隔离安全动作

fix1 未实现（fix2 范围）：
- `probe_nodes` 仍每 batch 调 `replace_probe_nodes`（scheduler.rs:575）
- host.rs 仍用 `BufferedProber` + `BufferGuard`（host.rs:1600）
- gateway.rs 仍 `let _ =` 吞错（gateway.rs:325）
- service.rs 无错误处理（service.rs:522）
- 无观测统计（30 次窗口）
- 跨 crate 接口无租约/直接提交语义

## 接口签名变更

### 1. SchedulerCore trait（engine-scheduler/src/scheduler.rs）

#### 1.1 新增：探测租约

```rust
/// A lease granting exclusive write access to the probe slot mapping for
/// one round. The holder must not be interrupted by another probe dispatch.
/// Dropping the lease without committing discards all pending results.
pub struct ProbeLease {
    /// Stamp captured at lease acquisition. Used to reject stale results.
    stamp: VersionStamp,
    /// Round number for automatic rounds; None for manual.
    round: Option<u64>,
    /// Generation at acquisition; invalidated on instance/config change.
    generation: u64,
}

pub trait SchedulerCore: ProxyCorePlugin {
    // ... existing methods unchanged ...

    /// Acquire exclusive probe slot ownership for the given nodes.
    /// Replaces `replace_probe_nodes` for the production path.
    /// Returns a lease that must be held for the duration of all batches
    /// in one round. The core must not accept another `acquire_probe_lease`
    /// until the previous lease is committed or dropped.
    ///
    /// Error if: instance changed, config revision mismatch, or a lease
    /// is already held (CoreError::Unavailable).
    fn acquire_probe_lease(
        &mut self,
        nodes: Vec<NodeId>,
    ) -> impl Future<Output = Result<ProbeLease, CoreError>> + Send;

    /// Commit probe results directly without re-probing or rebuilding config.
    /// The lease is consumed; the core's probe slot mapping is preserved
    /// until the next `acquire_probe_lease` or `stop`.
    ///
    /// Error if: lease stamp/generation mismatch, or nodes not in lease.
    fn commit_probe_results(
        &mut self,
        lease: ProbeLease,
        results: BTreeMap<NodeId, ProbeResult>,
    ) -> impl Future<Output = Result<(), CoreError>> + Send;
}
```

**与现有 `replace_probe_nodes`/`probe_routes` 的关系**：
- `acquire_probe_lease` 一次性设置全部 due 节点的槽位映射（一次准备）
- `probe_routes` 仍用于获取路由，但在租约存续期内只调一次
- `commit_probe_results` 直接提交结果（一次提交），不再走 `probe_round_for` → `observe` → `finish_round` 的间接路径
- `replace_probe_nodes` 保留为 trait 默认方法（向后兼容测试）

**生命周期**：
- 获取：`probe_round()` 开始时一次性 `acquire_probe_lease(all_due_nodes)`
- 运行：锁外执行所有 batch 的探测任务，收集结果
- 提交：所有 batch 完成后一次性 `commit_probe_results(lease, all_results)`
- 丢弃：round 中断（取消/失代）时 drop lease，结果不提交
- 过期：实例/配置变化使 lease 失效，`commit_probe_results` 返回 `DiskMemoryDiverged`

#### 1.2 变更：probe_routes 签名不变

`probe_routes(&self) -> Result<Vec<ProbeRoute>, CoreError>` 保持不变。在租约存续期内调用，返回当前租约绑定的路由。

### 2. NodeHealth（engine-scheduler/src/health.rs）

#### 2.1 新增：观测统计窗口

```rust
const OBSERVATION_WINDOW: usize = 30;

/// Outcome of a single completed probe (cancelled excluded from success rate).
#[derive(Clone, Copy)]
pub enum ProbeOutcome {
    Success(Duration),
    Failure,
    /// Probe was cancelled, superseded, or arrived after a round ended.
    /// Excluded from success rate denominator.
    Cancelled,
}

pub struct NodeHealth {
    // ... existing fields unchanged ...

    /// Ring buffer of recent probe outcomes for observation statistics.
    /// Indexed by `outcome_count % OBSERVATION_WINDOW`.
    recent_outcomes: [ProbeOutcome; OBSERVATION_WINDOW],
    /// Total count of recorded outcomes (monotonic, used for ring positioning).
    outcome_count: usize,
}
```

**新增公开方法**：

```rust
impl NodeHealth {
    /// Success rate over the recent window. Cancelled probes are excluded
    /// from both numerator and denominator. Returns None if no completed
    /// (non-cancelled) probes in the window.
    pub fn success_rate(&self) -> Option<f64>;

    /// Jitter: mean of absolute differences between adjacent successful RTTs
    /// in time order. Returns None if fewer than 2 successes in the window.
    pub fn jitter(&self) -> Option<Duration>;
}
```

**语义**：
- 成功率 = 窗口内 Success 数 / (Success + Failure 数)，Cancelled 排除
- 抖动 = 窗口内 Success 的 RTT 按记录顺序排列，取相邻绝对差的均值
- 空分母或不足两次成功 → `None`（UI 显示"未知"）
- 恢复/换代边界：`reset()` 清零 `outcome_count` 和 `recent_outcomes`

#### 2.2 record_outcome 内部方法

```rust
impl NodeHealth {
    /// Record a probe outcome into the observation window.
    /// Called by Scheduler after probe results are committed.
    fn record_outcome(&mut self, outcome: ProbeOutcome);
}
```

### 3. Scheduler（engine-scheduler/src/scheduler.rs）

#### 3.1 probe_nodes 重构

**当前**（fix1）：
```rust
async fn probe_nodes(&mut self, mut round: ProbeRound, ...) {
    for batch in due.chunks(self.policy.concurrency) {
        self.core.replace_probe_nodes(batch.to_vec()).await?;  // 每批重建
        let routes = self.core.probe_routes()?;
        // ... probe and observe ...
    }
    self.finish_round(round).await?;
}
```

**fix2 目标**：
```rust
async fn probe_nodes(&mut self, mut round: ProbeRound, ...) {
    // One-time lease acquisition for ALL due nodes.
    let lease = self.core.acquire_probe_lease(due.clone()).await?;
    let routes = self.core.probe_routes()?;  // one-time route fetch

    // Run all batches outside the lock.
    let mut results: BTreeMap<NodeId, ProbeResult> = BTreeMap::new();
    for batch in due.chunks(self.policy.concurrency) {
        // spawn_blocking tasks, collect results
        // no replace_probe_nodes per batch
    }

    // One-time commit.
    self.core.commit_probe_results(lease, results).await?;
    // observe + finish_round unchanged
}
```

**注意**：`acquire_probe_lease` 和 `commit_probe_results` 是新增 trait 方法。`replace_probe_nodes` 保留但不在生产路径使用。

#### 3.2 新增：观测统计提交

在 `observe()` 或 `finish_round()` 中，成功/失败/取消的 outcome 被记录到 `NodeHealth.recent_outcomes`。取消的 outcome 来自：
- JoinSet 任务被 abort（round 中断）
- 迟到结果被 `check_round` 拒绝

### 4. RuntimeHost（runtime-host/src/host.rs）

#### 4.1 prepare_probe_batch → prepare_probe_round

**当前**：
```rust
pub async fn prepare_probe_batch(
    &mut self,
    explicit: Option<Vec<u64>>,
    already_probed: &BTreeSet<u64>,
) -> Result<Option<PreparedProbeBatch>, ErrorCode>;
```

**fix2 目标**：
```rust
/// Prepare an entire probe round (all due nodes), acquiring a lease.
/// Replaces the per-batch prepare/complete cycle.
pub async fn prepare_probe_round(
    &mut self,
    explicit: Option<Vec<u64>>,
) -> Result<Option<PreparedProbeRound>, ErrorCode>;
```

`PreparedProbeRound` 包含：
- 全部 due 节点（不分批）
- 全部路由（一次性获取）
- lease 句柄
- probe_url, timeout, stamp, revision, generation

#### 4.2 complete_probe_batch → complete_probe_round

**当前**：
```rust
pub async fn complete_probe_batch(
    &mut self,
    completed: CompletedProbeBatch,
    emit_events: bool,
) -> Result<bool, ErrorCode>;
```

**fix2 目标**：
```rust
/// Commit all probe results for a round directly to the scheduler.
/// No BufferedProber, no BufferGuard. Results are committed atomically.
pub async fn complete_probe_round(
    &mut self,
    completed: CompletedProbeRound,
    emit_events: bool,
) -> Result<bool, ErrorCode>;
```

返回值语义不变：`Ok(true)` = 已提交，`Ok(false)` = 代次/lease 失效（结果丢弃），`Err` = 错误。

#### 4.3 BufferedProber 处置

`BufferedProber` 在 fix2 中**移除**。原因：
- 一次提交模式下，探测结果直接收集到 `BTreeMap` 后原子提交
- 不需要在探测执行期间缓冲结果供 `probe_round_for` 读取
- `BufferGuard` 的 clear-on-drop 语义不再需要

`RuntimeHost::set_prober` 改为直接存储 `Arc<dyn ProbeTransport>`，不再包装 `BufferedProber`。

#### 4.4 PreparedProbeBatch/CompletedProbeBatch → PreparedProbeRound/CompletedProbeRound

```rust
pub struct PreparedProbeRound {
    nodes: Vec<NodeId>,           // all due nodes, not just one batch
    routes: Vec<ProbeRoute>,
    probe_url: Zeroizing<String>,
    timeout: Duration,
    stamp: (String, u64, u64),
    revision: u64,
    generation: u64,
    // lease handle held internally by RuntimeHost
}

pub struct CompletedProbeRound {
    nodes: Vec<NodeId>,
    results: BTreeMap<NodeId, ProbeResult>,
    stamp: (String, u64, u64),
    revision: u64,
    generation: u64,
}
```

`PreparedProbeRound::run_tracked` 仍分批执行（遵守 MAX_CONCURRENCY），但所有批次的结果收集到同一个 `CompletedProbeRound`。

### 5. HostBackend trait（daemon-server/src/gateway.rs）

#### 5.1 prepare_probe_batch/complete_probe_batch → prepare_probe_round/complete_probe_round

```rust
pub(crate) trait HostBackend: Send {
    // ... existing methods unchanged ...

    fn prepare_probe_round(
        &mut self,
        explicit: Option<Vec<u64>>,
    ) -> Call<'_, Result<Option<PreparedProbeRound>, ErrorCode>>;

    fn complete_probe_round(
        &mut self,
        completed: CompletedProbeRound,
        emit_events: bool,
    ) -> Call<'_, Result<bool, ErrorCode>>;

    fn finish_probe_command(&mut self) -> Result<Value, ErrorCode>;
}
```

默认实现（Mock/Cached）返回 `Ok(None)` / `Ok(false)`，与现有默认一致。

### 6. Gateway（daemon-server/src/gateway.rs）

#### 6.1 run_scheduled_probe_cycle 重构

**当前**：
```rust
pub(crate) async fn run_scheduled_probe_cycle(&self) {
    let mut probed = BTreeSet::new();
    loop {
        let prepared = state.host.prepare_probe_batch(None, probed.clone()).await;
        // ... per-batch loop ...
        let _ = state.host.complete_probe_batch(completed, true).await;  // 吞错
    }
}
```

**fix2 目标**：
```rust
pub(crate) async fn run_scheduled_probe_cycle(&self) -> Result<(), ErrorCode> {
    let mut state = self.state.lock().await;
    let prepared = state.host.prepare_probe_round(None).await
        .map_err(|code| { /* emit error event */ code })?;
    let Some(round) = prepared else { return Ok(()) };

    let completed = round.run_tracked(&self.blocking).await;

    let mut state = self.state.lock().await;
    state.host.complete_probe_round(completed, true).await
        .map_err(|code| { /* emit error event */ code })?;
    Ok(())
}
```

- 不再有 per-batch 循环（一轮一次 prepare+complete）
- 错误传播：`complete_probe_round` 失败时返回 `Err(ErrorCode)`，不吞错
- 错误事件通过 `drain_events()` + `events.send()` 传播

#### 6.2 手动 probe 命令路径

gateway.rs:695-725 的手动 probe 命令同样从 per-batch 改为一次 prepare+complete：
```rust
let prepared = state.host.prepare_probe_round(Some(nodes)).await?;
let completed = prepared.run_tracked(&self.blocking).await;
match state.host.complete_probe_round(completed, true).await {
    Ok(true) => {}
    Ok(false) => return error(ErrorCode::RevisionConflict, stamp),
    Err(code) => return error(code, stamp),
}
```

### 7. Service（daemon-server/src/service.rs）

#### 7.1 run_scheduled_probe_cycle 错误处理

**当前**（service.rs:522）：
```rust
gw_probe.run_scheduled_probe_cycle().await;  // 无错误处理
```

**fix2 目标**：
```rust
if let Err(code) = gw_probe.run_scheduled_probe_cycle().await {
    // Error event already emitted by gateway.
    // Log the code, do not interrupt the background loop.
    // Next cycle will retry automatically.
}
```

不新增 `ErrorCode` 变体；复用现有 `CoreUnavailable`/`RevisionConflict`/`InternalError`。

### 8. XrayCoreAdapter（plugin-xray/src/lib.rs）

#### 8.1 acquire_probe_lease 实现

```rust
impl<S: SecretStore + Send> SchedulerCore for XrayCoreAdapter<S> {
    async fn acquire_probe_lease(
        &mut self,
        nodes: Vec<NodeId>,
    ) -> Result<ProbeLease, CoreError> {
        // Set probe nodes once. Replaces per-batch replace_probe_nodes.
        self.set_probe_nodes(nodes).await?;
        let stamp = self.stamp().ok_or(CoreError::Unavailable)?;
        Ok(ProbeLease {
            stamp,
            round: None,  // filled by caller
            generation: self.generation(),
        })
    }

    async fn commit_probe_results(
        &mut self,
        lease: ProbeLease,
        _results: BTreeMap<NodeId, ProbeResult>,
    ) -> Result<(), CoreError> {
        // Verify lease is still valid.
        let current = self.stamp().ok_or(CoreError::Unavailable)?;
        if !self.is_current(&lease.stamp) || current.config_revision != lease.stamp.config_revision {
            return Err(CoreError::DiskMemoryDiverged);
        }
        // No re-probe, no config rebuild. Probe slot mapping preserved.
        Ok(())
    }
}
```

**关键**：`commit_probe_results` 不做任何核心操作——仅校验 lease 有效性。探测结果由 `Scheduler::observe()` 处理（已有 fix1 实现）。核心侧的探测槽位映射在 `acquire_probe_lease` 时一次性设置，在下一个 lease 或 `stop` 前不变。

#### 8.2 probe_routes 不变

`probe_routes(&self) -> Result<Vec<ProbeRoute>, CoreError>` 签名不变。在租约存续期内调用一次，返回当前槽位映射的路由。

## 错误类型

不新增 `CoreError` 变体。使用现有：
- `CoreError::Unavailable` — lease 已被持有或核心不可用
- `CoreError::DiskMemoryDiverged` — lease 失效（实例/配置变化）
- `CoreError::VerificationFailed` — 结果节点不在 lease 范围内

不新增 `ErrorCode` 变体。gateway/service 层复用现有错误码。

## 生命周期总结

```
probe_round()
  ├── begin_automatic() → allocates round number
  ├── acquire_probe_lease(all_due_nodes) → one-time slot mapping
  ├── probe_routes() → one-time route fetch
  ├── run all batches (JoinSet, lock-free)
  │     └── collect results into BTreeMap
  ├── commit_probe_results(lease, results) → verify + commit
  ├── observe() per result → update health, record_outcome()
  └── finish_round() → compare_latency() (one comparison per round)
```

手动路径：
```
probe_round_for(nodes)
  ├── acquire_probe_lease(nodes) → lease with round=None
  ├── probe_routes()
  ├── run batches
  ├── commit_probe_results(lease, results)
  ├── observe() per result → update health, record_outcome()
  └── NO finish_round/compare_latency (automatic=None)
```

## 文件影响范围

| 文件 | 变更类型 |
|---|---|
| S/health.rs | 新增 `ProbeOutcome`、`recent_outcomes`、`success_rate()`、`jitter()`、`record_outcome()` |
| S/scheduler.rs | `probe_nodes` 重构（lease+commit）、`SchedulerCore` trait 新增两方法 |
| S/probe.rs | 无签名变更（`ProbeResult`/`ProbeTransport` 不变） |
| S/lib.rs | 导出 `ProbeLease`、`ProbeOutcome` |
| H/host.rs | `prepare_probe_round`/`complete_probe_round`、移除 `BufferedProber` |
| D/gateway.rs | `run_scheduled_probe_cycle` 重构、`HostBackend` trait 变更 |
| D/service.rs | 错误处理（非签名变更） |
| X/lib.rs | `acquire_probe_lease`/`commit_probe_results` 实现 |

## 待 G 审核项

1. `ProbeLease` 作为 trait 方法返回值——是否需要 `impl Future` 还是 `async fn`（trait 限制）
2. `acquire_probe_lease` 一次性设置全部 due 节点——33 节点时核心侧 `desired.probes` 容量是否有上限
3. `BufferedProber` 移除是否影响测试夹具（现有测试是否依赖它）
4. `HostBackend` trait 方法签名变更是否影响 Mock/Cached 实现
5. 观测窗口 `ProbeOutcome::Cancelled` 的标记路径——JoinSet abort 如何记录

## 边界

- 本次仅提交接口签名设计，不改实现
- 未建代码分支上的提交（worktree 已建，但本次无代码改动）
- 守 R1-R5
