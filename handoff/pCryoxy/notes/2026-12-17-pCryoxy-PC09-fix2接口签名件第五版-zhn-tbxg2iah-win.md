---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~zhn-mb-m#g-review
supersedes: handoff/pCryoxy/notes/2026-12-17-pCryoxy-PC09-fix2接口签名件第四版-zhn-tbxg2iah-win.md (69d571c)
---

# PC-09-fix2 接口签名件第五版（限签名与生命周期验证）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-17 14:35 UTC+8。

本文严格按 G 在 [第四版终审](2026-12-17-G终审06七项门禁与08九轮及09四版-hzh-mac-b.md) (0cf8908) §09 的五条收口裁定编制。不重写已接受项（B1-B7、轮号校验、轮首冻结、手动不投票、跨批赢家 1→2→2 与末批挑战者、30 满窗取消不挤出、SchedulerCore 和 X 不变、公开 finish_probe_round 避免重名、自动入口传宿主代次、本批发现缺项即停发、轮首计时及初始化精确命中时的安装计数）。

S 指 e73dc5a 的 engine-scheduler/src，H、D、X 分别指 runtime-host、daemon-server、plugin-xray 的 src（d352ca2）。

## 架构（G 收口裁定 §1-3）

```
D/gateway.rs  ──u64 租约号──→  H/host.rs  ──ProbeRound──→  S/scheduler.rs
     │                           │                           │
     │ HostBackend trait          │ 活动票注册表               │ 原 ProbeRound
     │ 方法参数: u64              │ lease_id → ProbeRound     │ AutomaticRounds
     │ 返回: Call<'_, Result>     │ + BatchToken              │ 原 finish_round
     │                           │ + BlockingTracker(本轮)    │
     ↓                           ↓                           ↓
  PreparedProbeBatch         委托 S 方法              replace_probe_nodes
  CompletedProbeBatch        委托 S 方法              probe_routes
                             委托 S 方法              observe
                             委托 S 方法              retry_safety
                             委托 S 方法              compare_latency
```

**D 不持票、不依赖 engine-scheduler、不访问 ProbeRound 内部字段。**

## S/scheduler.rs（用原类型，新增受限方法）

### 不变的类型

- `ProbeRound`（:42-48）：stamp, generation, pending, automatic。私有 struct，不导出。
- `AutomaticRounds`（:34-41）：generation, number, started_at, candidates。私有。
- `RoundEvidence`（:39-41）：number, medians。私有。
- `SchedulerCore` trait（:109-133）：不变。
- `probe_round()`（:397）、`probe_round_for()`（:464）、`probe_nodes()`（:559）、`observe()`（:498）、`finish_round()`（:547，私有）、`check_round()`（:482）、`retry_safety()`（:681）、`compare_latency()`（:780）：不变。

### 新增：受限构造与一次性拆包

S 不导出 `ProbeRound`（保持私有）。H 需要通过 S 的方法操作 ProbeRound。S 新增以下 inherent impl 方法（非 trait）：

```rust
impl<C: SchedulerCore + Send> Scheduler<C> {
    // — 轮次管理（H 调用）—

    /// Begin an automatic round. Internally calls recover, accept_snapshot
    /// if needed, retry_safety, begin_automatic.
    /// Stores the resulting ProbeRound internally, keyed by a monotonic
    /// lease_id. Returns the lease_id, or None if not due / no nodes / busy.
    /// host_generation: H's probe_generation for staleness detection.
    pub async fn lease_automatic_round(
        &mut self,
        host_generation: u64,
    ) -> Result<Option<u64>, CoreError>;

    /// Begin a manual round for the given nodes. Does not advance
    /// rounds.number or update started_at. Returns a lease_id.
    pub async fn lease_manual_round(
        &mut self,
        nodes: impl IntoIterator<Item = NodeId>,
        host_generation: u64,
    ) -> Result<u64, CoreError>;

    /// Prepare one batch for the leased round.
    /// Installs slot mapping (replace_probe_nodes), fetches routes
    /// (probe_routes), verifies route IDs match batch.
    /// batch_idx assigned by S (H passes lease_id, S tracks index internally).
    /// Returns PreparedProbeData (routes + probe_url + timeout + BatchToken).
    /// Returns None if no more batches.
    /// Idempotent: re-preparing the current batch_idx returns same routes
    /// without re-calling replace_probe_nodes (if stamp unchanged).
    pub async fn prepare_leased_batch(
        &mut self,
        lease_id: u64,
        host_generation: u64,
    ) -> Result<Option<PreparedProbeData>, CoreError>;

    /// Commit results for the current batch of the leased round.
    /// Validates BatchToken against internal ProbeRound state.
    /// Calls observe() per result, records outcomes.
    /// Returns Ok(true) if all permitted nodes have results (batch complete).
    /// Returns Ok(false) if partial (missing nodes — caller must stop
    ///   dispatching and abort).
    /// Err(DiskMemoryDiverged) if stamp/generation/host_gen changed.
    /// Err(VerificationFailed) if batch not prepared or results mismatch.
    pub async fn commit_leased_batch(
        &mut self,
        lease_id: u64,
        batch_token: BatchToken,
        results: BTreeMap<NodeId, ProbeResult>,
        host_generation: u64,
    ) -> Result<bool, CoreError>;

    /// Finish the leased round. Internally calls the existing private
    /// finish_round (checks pending empty, retry_safety, compare_latency).
    /// Consumes the lease (removes from internal registry).
    pub async fn finish_leased_round(
        &mut self,
        lease_id: u64,
        host_generation: u64,
    ) -> Result<usize, CoreError>;

    /// Abort the leased round. Drops pending results. Does NOT call
    /// compare_latency. Does NOT clear already-committed observations.
    /// Consumes the lease.
    pub async fn abort_leased_round(
        &mut self,
        lease_id: u64,
        host_generation: u64,
    ) -> Result<(), CoreError>;

    // — H 用于 baseline 和日志（G 裁决4: H 取基线并记录）—

    /// Capture baseline before observations. H calls this at round begin.
    pub fn probe_baseline(&self) -> ProbeBaseline;

    /// Log probe results against a baseline. H calls this at round finish.
    /// Returns the health observations for event emission.
    pub fn log_probe_results(&mut self, baseline: &ProbeBaseline);
}
```

**ProbeBaseline 类型**：从 H/host.rs:610 的私有 type 移到 S，或 H 保留定义并自行调用。G 要求"H 取基线并记录"——H 已有 `probe_baseline()`（:1411）和 `log_probe()`（:1428），保留在 H 中。S 不需要这两个方法。**删除上面 S 的 `probe_baseline` 和 `log_probe_results`**。

### S 内部注册表

```rust
// S/scheduler.rs — 新增私有字段
pub struct Scheduler<C> {
    // ... existing fields ...
    leased_rounds: BTreeMap<u64, LeasedRound>,
    next_lease_id: u64,
}

struct LeasedRound {
    round: ProbeRound,           // S 的原类型
    host_generation: u64,
    batch_idx: usize,            // current batch index
    prepared: bool,              // current batch prepared?
    batch_token: Option<BatchToken>,
    committed_batches: BTreeSet<usize>,
}
```

`next_lease_id` 单调递增。`lease_id` 是 u64，D 可见。`LeasedRound` 私有，D 不可见。

### PreparedProbeData / BatchToken

```rust
// S/scheduler.rs or S/probe.rs — 新增公开类型

pub struct PreparedProbeData {
    pub routes: Vec<ProbeRoute>,
    pub probe_url: Zeroizing<String>,
    pub timeout: Duration,
    pub batch_token: BatchToken,
}

pub struct BatchToken {
    lease_id: u64,
    batch_idx: usize,
    stamp_key: (String, u64, u64),
    scheduling_generation: u64,
    host_generation: u64,
    permitted_nodes: BTreeSet<NodeId>,
}
```

**可见性**：`PreparedProbeData` 和 `BatchToken` 是 `pub struct`，通过 S/lib.rs 导出。H 可见（H 依赖 engine-scheduler）。D 不直接依赖 engine-scheduler（G 裁决：D/Cargo.toml 无 S 依赖），D 通过 H 的 `PreparedProbeBatch` / `CompletedProbeBatch`（已有导出）间接接触。

### S/lib.rs 导出

```rust
pub use scheduler::{
    CycleResult, HealthObservation, Scheduler, SchedulerCore,
    PreparedProbeData, BatchToken,  // 新增
};
```

不导出 `ProbeRound`、`LeasedRound`（保持私有）。

## H/host.rs（持票注册表 + 委托 S）

### RuntimeHost 新增字段

```rust
pub struct RuntimeHost<C, S, B, K> {
    scheduler: Scheduler<C>,
    // ... existing fields ...
    // 删除: prober_buffer: Option<Arc<BufferedProber>>,
    // 删除: probe_clock: Option<Arc<engine_scheduler::MonotonicClock>>,
    // 保留: probe_generation: u64,
    // 保留: last_probe_stamp: Option<(String, u64, u64)>,
    // 新增:
    active_lease: Option<u64>,                    // 当前活动租约号
    lease_tracker: Option<BlockingTracker>,       // 本轮的 tracker（per-round）
}
```

**注意**：`lease_tracker` 是 per-round 的 `BlockingTracker`，不是全局的。`run_tracked` 接收这个 tracker。

### H 新增方法（HostBackend trait 调用）

```rust
impl<C: SchedulerCore + Send, S, B, K> RuntimeHost<C, S, B, K> {
    /// Begin a probe round. Option<Vec<u64>> = None for automatic,
    /// Some(nodes) for manual. Returns a lease_id (u64).
    /// Returns None only for automatic with no due nodes.
    /// Returns Err(CoreUnavailable) if busy (active_lease.is_some()).
    pub async fn begin_probe_round(
        &mut self,
        nodes: Option<Vec<u64>>,
        tracker: BlockingTracker,
    ) -> Result<Option<u64>, ErrorCode> {
        if self.active_lease.is_some() {
            return Err(ErrorCode::CoreUnavailable);  // busy
        }
        if !matches!(self.status, HostStatus::Ready) {
            return Ok(None);
        }
        let host_generation = self.probe_generation;
        let baseline = self.probe_baseline();  // before any observation
        let lease_id = if let Some(node_ids) = nodes {
            // Manual
            let node_ids: Vec<NodeId> = node_ids.into_iter().map(NodeId).collect();
            self.scheduler.lease_manual_round(node_ids, host_generation).await
                .map_err(|e| e.code())?
        } else {
            // Automatic
            match self.scheduler.lease_automatic_round(host_generation).await {
                Ok(Some(id)) => id,
                Ok(None) => {
                    // Not due or no nodes — not an error
                    // baseline discarded
                    return Ok(None);
                }
                Err(e) => return Err(e.code()),
            }
        };
        self.active_lease = Some(lease_id);
        self.lease_tracker = Some(tracker);
        // Store baseline for later log_probe
        // (H's own field or stored alongside lease)
        Ok(Some(lease_id))
    }

    /// Prepare the next batch. Returns None if no more batches.
    pub async fn prepare_next_batch(
        &mut self,
        lease_id: u64,
    ) -> Result<Option<PreparedProbeBatch>, ErrorCode> {
        let host_generation = self.probe_generation;
        let data = self.scheduler.prepare_leased_batch(lease_id, host_generation).await
            .map_err(|e| e.code())?;
        // Wrap PreparedProbeData into existing PreparedProbeBatch
        Ok(data.map(|d| PreparedProbeBatch {
            batch: d.batch_token.permitted_nodes.iter().copied().collect(),
            routes: d.routes,
            probe_url: d.probe_url,
            timeout: d.timeout,
            stamp: /* from scheduler */,
            revision: self.snapshot.as_snapshot().revision.get(),
            generation: self.probe_generation,
            batch_token: d.batch_token,  // 私有字段
        }))
    }

    /// Commit one batch. Returns true if complete, false if partial.
    pub async fn commit_batch(
        &mut self,
        lease_id: u64,
        completed: CompletedProbeBatch,
    ) -> Result<bool, ErrorCode> {
        let host_generation = self.probe_generation;
        let batch_token = completed.batch_token;  // 私有字段提取
        self.scheduler.commit_leased_batch(
            lease_id, batch_token, completed.results, host_generation,
        ).await.map_err(|e| e.code())
    }

    /// Finish the round. Consumes the lease.
    pub async fn finish_probe_round(
        &mut self,
        lease_id: u64,
    ) -> Result<(), ErrorCode> {
        let host_generation = self.probe_generation;
        self.scheduler.finish_leased_round(lease_id, host_generation).await
            .map_err(|e| e.code())?;
        // log_probe with baseline captured at begin
        // emit_health_batch
        self.active_lease = None;
        // lease_tracker dropped naturally
        Ok(())
    }

    /// Abort the round. Consumes the lease.
    pub async fn abort_probe_round(
        &mut self,
        lease_id: u64,
    ) -> Result<(), ErrorCode> {
        let host_generation = self.probe_generation;
        // Verify lease_id matches active_lease
        if self.active_lease != Some(lease_id) {
            return Ok(());  // not our lease, ignore
        }
        self.scheduler.abort_leased_round(lease_id, host_generation).await
            .map_err(|e| e.code())?;
        self.active_lease = None;
        Ok(())
    }

    /// Check if the active lease's tracker is idle.
    pub fn is_lease_idle(&self) -> bool {
        self.lease_tracker.as_ref()
            .map(|t| t.active_count() == 0)
            .unwrap_or(true)
    }

    /// Wait for the active lease's tracker to become idle.
    /// Does NOT hold state lock. Called by gateway outside lock.
    pub async fn wait_lease_idle(&self) {
        if let Some(tracker) = &self.lease_tracker {
            tracker.wait_idle().await;
        }
    }

    /// Clear the active lease. Called after wait_lease_idle.
    pub fn clear_lease(&mut self) {
        self.active_lease = None;
        self.lease_tracker = None;
    }
}
```

**baseline 存储修正**：H 在 `begin_probe_round` 时取 baseline。但 baseline 是 H 的私有类型 `ProbeBaseline`（:610），需要存储到 H 的字段中：

```rust
// 新增字段
active_baseline: Option<ProbeBaseline>,
```

`begin_probe_round` 时 `self.active_baseline = Some(self.probe_baseline())`。`finish_probe_round` 时 `self.log_probe(self.active_baseline.take().unwrap())`。

## HostBackend trait（D/gateway.rs:80）

### 新增方法（参数为 u64，返回 Call）

```rust
pub(crate) trait HostBackend: Send {
    // ... existing methods unchanged ...

    /// Begin a probe round. None input = automatic, Some = manual.
    /// Returns lease_id (u64) or None (automatic no due nodes).
    /// Err(CoreUnavailable) if busy.
    /// tracker: per-round BlockingTracker, created by caller (gateway).
    fn begin_probe_round(
        &mut self,
        _nodes: Option<Vec<u64>>,
        _tracker: BlockingTracker,
    ) -> Call<'_, Result<Option<u64>, ErrorCode>> {
        Box::pin(async { Ok(None) })
    }

    /// Prepare next batch. Returns None if no more batches.
    fn prepare_next_batch(
        &mut self,
        _lease_id: u64,
    ) -> Call<'_, Result<Option<PreparedProbeBatch>, ErrorCode>> {
        Box::pin(async { Ok(None) })
    }

    /// Commit one batch. true = complete, false = partial (stop dispatching).
    fn commit_batch(
        &mut self,
        _lease_id: u64,
        _completed: CompletedProbeBatch,
    ) -> Call<'_, Result<bool, ErrorCode>> {
        Box::pin(async { Ok(false) })
    }

    /// Finish the round. Consumes the lease.
    fn finish_probe_round(
        &mut self,
        _lease_id: u64,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async { Ok(()) })
    }

    /// Abort the round. Consumes the lease.
    fn abort_probe_round(
        &mut self,
        _lease_id: u64,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async { Ok(()) })
    }

    /// Check if active lease tracker is idle.
    fn is_lease_idle(&self) -> bool { true }

    /// Wait for active lease tracker. Does NOT hold state lock.
    fn wait_lease_idle(&self) -> Call<'_, ()> {
        Box::pin(async {})
    }

    /// Clear active lease after wait.
    fn clear_lease(&mut self) {}
}
```

**保留原方法**（`prepare_probe_batch`, `complete_probe_batch`, `finish_probe_command`）不变，作为兼容默认。生产路径使用新方法。

### HostAdapter 双泛型适配（D/service.rs:108-110）

```rust
struct HostAdapter<B, K>(HeadlessHost<B, K>);

impl<B: SystemProxyBackend, K: ConfirmationBackend> HostBackend for HostAdapter<B, K> {
    // ... existing methods ...

    fn begin_probe_round(
        &mut self,
        nodes: Option<Vec<u64>>,
        tracker: BlockingTracker,
    ) -> Call<'_, Result<Option<u64>, ErrorCode>> {
        Box::pin(async move { self.0.begin_probe_round(nodes, tracker).await })
    }

    fn prepare_next_batch(
        &mut self,
        lease_id: u64,
    ) -> Call<'_, Result<Option<PreparedProbeBatch>, ErrorCode>> {
        Box::pin(async move { self.0.prepare_next_batch(lease_id).await })
    }

    fn commit_batch(
        &mut self,
        lease_id: u64,
        completed: CompletedProbeBatch,
    ) -> Call<'_, Result<bool, ErrorCode>> {
        Box::pin(async move { self.0.commit_batch(lease_id, completed).await })
    }

    fn finish_probe_round(
        &mut self,
        lease_id: u64,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async move { self.0.finish_probe_round(lease_id).await })
    }

    fn abort_probe_round(
        &mut self,
        lease_id: u64,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async move { self.0.abort_probe_round(lease_id).await })
    }

    fn is_lease_idle(&self) -> bool {
        self.0.is_lease_idle()
    }

    fn wait_lease_idle(&self) -> Call<'_, ()> {
        Box::pin(async move { self.0.wait_lease_idle().await })
    }

    fn clear_lease(&mut self) {
        self.0.clear_lease();
    }
}
```

**生命周期约束**：`Box::pin(async move { ... })` 捕获 `self.0` 的 `&mut`，future 的生命周期绑定到 `&mut self`。`Call<'_, T>` = `Pin<Box<dyn Future<Output = T> + Send + '_>>`，`'_` 绑定到 `&mut self` 的生命周期。与现有方法（如 `prepare_probe_batch` 在 :198-200）风格一致。

**G 报告的 E0107（泛型数不匹配）已修正**：使用真实双泛型 `<B, K>`。
**G 报告的 lifetime may not live long enough 已修正**：`async move` 捕获 `self.0`（不是 `self`），future 在 `&mut self` 存活期间有效。
**G 报告的 E0599（Box<dyn HostBackend> 调手动入口）已修正**：手动入口通过 trait 方法 `begin_probe_round(Some(nodes), tracker)` 调用。

## D/gateway.rs（唯一调用路径）

### run_scheduled_probe_cycle

```rust
pub(crate) async fn run_scheduled_probe_cycle(&self) -> Result<(), ErrorCode> {
    // Step 1: Begin
    let lease_id = {
        let mut state = self.state.lock().await;
        let tracker = BlockingTracker::default();  // per-round tracker
        match state.host.begin_probe_round(None, tracker).await {
            Ok(Some(id)) => id,
            Ok(None) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Ok(());  // not due or no nodes
            }
            Err(ErrorCode::CoreUnavailable) => {
                // Busy — don't enter per-batch loop, don't call finish_probe_command
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Ok(());  // skip this cycle
            }
            Err(code) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Err(code);
            }
        }
    };  // lock released

    // Step 2-3: Per-batch
    let mut abort_round = false;
    loop {
        // Check stop signal (G 裁决3: 停机从外层独立信号源触发)
        // service.rs:574 cancel_background_work 已发全局 cancel
        // 但 per-round tracker 独立，需检查
        // → 用 self.blocking.is_cancelled() 检查全局停机
        if self.blocking.is_cancelled() {
            abort_round = true;
            break;
        }

        let prepared = {
            let mut state = self.state.lock().await;
            match state.host.prepare_next_batch(lease_id).await {
                Ok(Some(p)) => p,
                Ok(None) => break,  // no more batches
                Err(code) => {
                    for event in state.host.drain_events() {
                        let _ = self.events.send(Arc::new(event));
                    }
                    abort_round = true;
                    break;
                }
            }
        };  // lock released

        // Run network probes outside lock, using per-round tracker
        // But run_tracked needs the tracker... prepared has it?
        // No — tracker is in H's lease_tracker field.
        // Problem: run_tracked takes &BlockingTracker parameter.
        // Solution: H stores tracker, run_tracked uses H's tracker.
        // But run_tracked is on PreparedProbeBatch (not on H).
        //
        // 修正: PreparedProbeBatch::run_tracked still takes &BlockingTracker.
        // Gateway needs access to the per-round tracker.
        // → H exposes the tracker via a method, or
        // → run_tracked is called by H (not by gateway).
        //
        // G 裁决1: "执行者创建本租约 tracker，传入克隆并保留同源等待端"
        // → Gateway creates tracker, passes clone to H (begin_probe_round),
        //   keeps another clone for run_tracked.
        //
        // BlockingTracker is Clone (host.rs:176 #[derive(Clone, Default)])

        let completed = {
            // Need the tracker for run_tracked
            // H has it in lease_tracker, but gateway can't access H's private field
            // → Gateway keeps its own clone
            let tracker_ref = /* gateway's clone of the per-round tracker */;
            prepared.run_tracked(tracker_ref).await
        };

        // ... commit ...
    }
    // ... finish or abort ...
}
```

**修正**：Gateway 在 `begin_probe_round` 时创建 tracker，传一个 clone 给 H，自己保留一个 clone：

```rust
pub(crate) async fn run_scheduled_probe_cycle(&self) -> Result<(), ErrorCode> {
    // Step 1: Begin
    let (lease_id, round_tracker) = {
        let mut state = self.state.lock().await;
        let tracker = BlockingTracker::default();
        let tracker_clone = tracker.clone();  // BlockingTracker is Clone
        match state.host.begin_probe_round(None, tracker).await {
            Ok(Some(id)) => (id, tracker_clone),
            Ok(None) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Ok(());
            }
            Err(ErrorCode::CoreUnavailable) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Ok(());  // busy, skip
            }
            Err(code) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Err(code);
            }
        }
    };  // lock released

    // Step 2-3: Per-batch
    let mut abort_round = false;
    loop {
        if self.blocking.is_cancelled() {
            abort_round = true;
            break;
        }

        let prepared = {
            let mut state = self.state.lock().await;
            match state.host.prepare_next_batch(lease_id).await {
                Ok(Some(p)) => p,
                Ok(None) => break,
                Err(code) => {
                    for event in state.host.drain_events() {
                        let _ = self.events.send(Arc::new(event));
                    }
                    abort_round = true;
                    break;
                }
            }
        };

        // Run outside lock, using per-round tracker clone
        let completed = prepared.run_tracked(&round_tracker).await;

        // Commit
        let batch_complete = {
            let mut state = self.state.lock().await;
            match state.host.commit_batch(lease_id, completed).await {
                Ok(true) => true,
                Ok(false) => false,  // partial — stop dispatching
                Err(code) => {
                    for event in state.host.drain_events() {
                        let _ = self.events.send(Arc::new(event));
                    }
                    abort_round = true;
                    break;
                }
            }
        };

        {
            let mut state = self.state.lock().await;
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
        }

        if !batch_complete {
            abort_round = true;
            break;
        }
    }

    if abort_round {
        // Abort: release lock, wait idle, then clear
        {
            let mut state = self.state.lock().await;
            let _ = state.host.abort_probe_round(lease_id).await;
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
        }  // lock released
        // Wait for per-round blocking tasks to exit, OUTSIDE lock
        round_tracker.wait_idle().await;
        // Clear lease in H
        let mut state = self.state.lock().await;
        state.host.clear_lease();
        return Ok(());  // aborted, not an error
    }

    // Step 4: Finish
    let mut state = self.state.lock().await;
    match state.host.finish_probe_round(lease_id).await {
        Ok(_) => {
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
            Ok(())
        }
        Err(code) => {
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
            Err(code)
        }
    }
}
```

**关键**：
- `round_tracker` 是 per-round 的 `BlockingTracker` clone，gateway 保留一个，H 保留一个
- `run_tracked` 使用 `round_tracker`（不是 `self.blocking`）
- abort 后 `round_tracker.wait_idle()` 等本轮阻塞任务退出
- 全局 `self.blocking` 只用于停机检查（`is_cancelled()`），不用于 per-round 等待
- **G 报告的"批间空闲不代表轮次结束"已修正**：abort 路径使用 per-round tracker 的 `wait_idle`，不是全局 tracker

### 手动 probe 命令

```rust
async fn dispatch_probe_lock_free(&self, context: &AuthContext, request: Value) -> Value {
    // ... existing prep: authorize, validate, decode nodes, cache check ...

    let (lease_id, round_tracker) = {
        let mut state = self.state.lock().await;
        let stamp = state.host.stamp();
        let tracker = BlockingTracker::default();
        match state.host.begin_probe_round(Some(nodes), tracker.clone()).await {
            Ok(Some(id)) => (id, tracker),
            Ok(None) => return error(ErrorCode::CoreUnavailable, stamp),  // shouldn't happen for manual
            Err(code) => return error(code, stamp),  // busy → CoreUnavailable
        }
    };

    // Per-batch loop (same as automatic)
    let mut aborted = false;
    loop {
        // ... prepare_next_batch → run_tracked(&round_tracker) → commit_batch ...
    }

    if aborted {
        // Abort, do NOT call finish_probe_command
        {
            let mut state = self.state.lock().await;
            let _ = state.host.abort_probe_round(lease_id).await;
        }
        round_tracker.wait_idle().await;
        let mut state = self.state.lock().await;
        state.host.clear_lease();
        return error(ErrorCode::Cancelled, state.host.stamp());
    }

    // Finish + finish_probe_command
    let mut state = self.state.lock().await;
    let stamp = state.host.stamp();
    match state.host.finish_probe_round(lease_id).await {
        Ok(_) => {
            let reply = match state.host.finish_probe_command() {
                Ok(reply) => reply,
                Err(code) => error(code, stamp),
            };
            record_operation_owner(&mut state, &reply, &context.peer);
            let _ = store_cache_entry(&mut state, context.id, id, hash, &reply, Instant::now());
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
            reply
        }
        Err(code) => {
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
            error(code, stamp)
        }
    }
}
```

**G 报告的"Ok(t) 先匹配 Ok(None)"已修正**：`begin_probe_round` 返回 `Result<Option<u64>>`，手动路径 `Ok(None)` 返回 `CoreUnavailable`（不是直接匹配到 `Ok(None)` 然后 break）。实际代码用 `match` 区分 `Ok(Some(id))` / `Ok(None)` / `Err(code)`，不会误匹配。

**G 报告的"忙时返回 None 经 break 到 finish_probe_command 零探测报成功"已修正**：忙时返回 `Err(CoreUnavailable)`（不是 `Ok(None)`），gateway 返回 error，不进入 per-batch 循环。

## H 直接入口（host.rs:1474, 4894, 4939）

现有三个直接入口也改为四步接口：

| 入口 | 现有 (d352ca2) | 第五版 |
|---|---|---|
| probe_tick (:1474) | `scheduler.probe_round()` | 不走四步（保留原 probe_round 内部调用，probe_tick 是 H 内部方法不走 gateway） |
| 手动直接 (:4894) | `scheduler.probe_round_for(nodes)` | 不走四步（H 内部直接调 S 的 lease 方法） |
| 重启后 (:4939) | `scheduler.probe_round_for(nodes)` | 同上 |

**修正**：G 裁决5 要求"覆盖 H/host.rs 1474、4894、4939 的直接入口"。这些是 H 内部方法，不走 D/gateway 的 HostBackend trait。H 内部直接调 S 的 lease 方法：

```rust
// H/host.rs probe_tick (替代 :1474-1480)
pub async fn probe_tick(&mut self) -> Result<(), ErrorCode> {
    let tracker = BlockingTracker::default();
    let baseline = self.probe_baseline();
    let host_gen = self.probe_generation;
    match self.scheduler.lease_automatic_round(host_gen).await {
        Ok(Some(lease_id)) => {
            // Internal per-batch loop (simplified, no gateway involved)
            loop {
                let prepared = self.scheduler.prepare_leased_batch(lease_id, host_gen).await?;
                let Some(data) = prepared else { break };
                // Run probes with tracker
                let mut tasks = JoinSet::new();
                for route in data.routes {
                    let prober = Arc::clone(&self.prober);
                    let target = data.probe_url.clone();
                    let timeout = data.timeout;
                    let node_id = route.node_id();
                    let tracker_clone = tracker.clone();
                    tasks.spawn(async move {
                        tracker_clone.spawn_blocking(move || {
                            (node_id, prober.probe(&route, target.as_str(), timeout))
                        }).await
                    });
                }
                let mut results = BTreeMap::new();
                while let Some(item) = tasks.join_next().await {
                    match item {
                        Ok(Ok((node, result))) => { results.insert(node, result); }
                        _ => {}  // missing node
                    }
                }
                let complete = self.scheduler.commit_leased_batch(
                    lease_id, data.batch_token, results, host_gen,
                ).await?;
                if !complete { break; }  // partial, stop
            }
            self.scheduler.finish_leased_round(lease_id, host_gen).await?;
            self.log_probe(baseline);
            self.emit_health_batch();
        }
        Ok(None) => {}  // not due
        Err(e) => return Err(e.code()),
    }
    Ok(())
}
```

**但**：probe_tick 在 d352ca2 中是否被 gateway 调用？检查：

gateway.rs 的 `run_scheduled_probe_cycle`（:310-329）调 `prepare_probe_batch` / `complete_probe_batch`（HostBackend trait）。probe_tick（:1474）是 RuntimeHost 自身的方法，gateway 不直接调用。但 gateway 的 `run_scheduled_probe_cycle` 内部通过 HostBackend trait 的 `prepare_probe_batch` 间接走 H 的方法。

**实际**：D/gateway.rs 的 `run_scheduled_probe_cycle` 使用 HostBackend trait 方法。H 的 `probe_tick` 只在 H 内部使用（可能被某些路径调用）。

**G 裁决5**："覆盖 H/host.rs 1474、4894、4939 的直接入口"——这些是 H 内部直接调 `scheduler.probe_round()` / `probe_round_for()` 的路径。第五版将它们改为调 S 的 lease 方法。但这些路径不走 D/gateway 的 HostBackend trait，是 H 自身的 async 方法。

**简化**：H 的 `probe_tick` 和手动直接路径在 fix2 中也改为四步（使用 S 的 lease 方法），但内部循环不需要走 D/gateway 的锁结构（H 已持 `&mut self`）。

## run_tracked 修正（JoinError + 同节点覆盖）

```rust
// H/host.rs PreparedProbeBatch::run_tracked
pub async fn run_tracked(self, tracker: &BlockingTracker) -> CompletedProbeBatch {
    let prober = Arc::new(Http204Prober::new());
    let mut tasks = tokio::task::JoinSet::new();
    let timeout = self.timeout;
    for route in self.routes {
        if tracker.is_cancelled() { break; }
        let prober = Arc::clone(&prober);
        let target = self.probe_url.clone();
        let node_id = route.node_id();
        let tracker_clone = tracker.clone();
        tasks.spawn(async move {
            tracker_clone.spawn_blocking(move || {
                (node_id, prober.probe(&route, target.as_str(), timeout))
            }).await
        });
    }
    let mut results = BTreeMap::new();
    while let Some(item) = tasks.join_next().await {
        match item {
            Ok(Ok((node, result))) => {
                // G 报告: insert 覆盖同节点结果
                // → 同节点不应出现两次（batch 中每节点一条路由）
                // → 如果出现，后到覆盖先到（保持原行为，但记录）
                results.insert(node, result);
            }
            Ok(Err(_)) => { /* spawn_blocking panicked: node missing */ }
            Err(_) => { /* task aborted: node missing */ }
        }
    }
    CompletedProbeBatch {
        batch: self.batch,
        results,
        stamp: self.stamp,
        revision: self.revision,
        generation: self.generation,
        batch_token: self.batch_token,
    }
}
```

## 停机信号（G 裁决3）

service.rs:574-577 已在停传输后发全局取消（`gateway.cancel_background_work()` → `self.blocking.cancel()`）。

第五版补充：`run_scheduled_probe_cycle` 在每批 prepare 前检查 `self.blocking.is_cancelled()`。如果 true，进入 abort 路径。

**G 要求**："停机从外层独立信号源触发，不能等正在运行的同一循环先返回"——service.rs:574 的 `cancel_background_work()` 是外层信号（stop 路径），不等 probe 循环返回。`self.blocking.cancel()` 设置 AtomicBool，probe 循环在下次检查时发现并 abort。

**无须再设可复位停机位**（G 裁决）：`BlockingTracker::cancel` 不可逆，但 service.rs 在 stop 后 break 循环，Gateway 被销毁。下次启动创建新 Gateway，新 tracker。

**per-round tracker vs 全局 tracker**：per-round tracker 不被 `cancel_background_work` 取消。gateway 在 abort 检查中用 `self.blocking.is_cancelled()` 检查全局停机，然后 abort per-round。

## 错误路径统一（G 裁决4）

| 情形 | S 返回 | H 映射 | D 自动 | D 手动 | 窗口 |
|---|---|---|---|---|---|
| 全部成功/确定失败 | Ok(true) | Ok(true) | 下一批 | 下一批 | 入窗 |
| 部分完成（缺项） | Ok(false) | Ok(false) | abort Ok(()) | abort Cancelled | 已消费入窗 |
| 已知失代 | Err(DiskMemoryDiverged) | Err(RevisionConflict) | abort Ok(()) | RevisionConflict | 不入窗 |
| 真实磁盘分歧 | Err(DiskMemoryDiverged) | Err(DiskMemoryDiverged) | Err(DiskMemoryDiverged) | Err(DiskMemoryDiverged) | 不入窗 |
| prepare 失败 | Err(CoreError) | Err(code) | abort Err(code) | Err(code) | 不入窗 |
| commit 失败 | Err(CoreError) | Err(code) | abort Err(code) | Err(code) | 不入窗 |
| finish 失败 | Err(VerificationFailed) | Err(PreflightFailed) | Err(PreflightFailed) | Err(PreflightFailed) | 已消费入窗 |
| 任务异常/无解释缺项 | — (commit Ok(false)) | Ok(false) | abort Ok(()) | InternalError | 已消费入窗 |
| 明确取消 | — | — | Ok(()) | Cancelled | 不入窗 |
| 队列满（忙） | — | Err(CoreUnavailable) | Ok(()) 跳过 | CoreUnavailable | — |
| 空闲 | Ok(None) | Ok(None) | Ok(()) | — | — |

**区分失代与缺项**：不再用 bool 区分。`Ok(false)` 仅表示缺项（partial），`Err(RevisionConflict)` 表示失代。G 报告的"布尔值区分不了失代与缺项"已修正：失代走 `Err` 路径，缺项走 `Ok(false)` 路径。

**事件排出**：每个出口（Ok/Err）都 `drain_events` → `send`。H 取基线（`probe_baseline`）并在 finish 时 `log_probe`。D 只留阶段、固定码和数量的有界计数（`runtime_logs` VecDeque cap 500）。

## jitter 物理槽序修正（G 裁决4）

**问题**：第四版 1165-1181 的物理槽序错误。依次输入成功 RTT 1…31 ms，环中物理顺序为 31、2…30，物理相邻差均值为 57/29 ms，真实时间顺序 2…31 的结果应为 1 ms。

**根因**：写游标每次加一取模 30，slot 顺序为 0,1,2,...,29,0,1,...。但物理存储位置不是时间顺序——第 31 个值写入 slot 0，覆盖了第 1 个值。遍历 slot 0..29 得到的物理顺序是 31, 2, 3, ..., 30，不是 1, 2, ..., 30。

**修正**：jitter 按**写入时间顺序**遍历，不是按物理 slot 顺序。用游标起点定位最旧值，从最旧到最新遍历：

```rust
pub fn jitter(&self) -> Option<Duration> {
    let len = self.outcome_len;
    if len < 2 { return None; }

    // 收集成功 RTT，按写入时间顺序
    // 起点 = 最旧值的 slot（如果已满，是 outcome_count % 30；否则是 0）
    let start = if len >= OBSERVATION_WINDOW {
        self.outcome_count % OBSERVATION_WINDOW  // 最旧值的 slot
    } else {
        0
    };

    let mut rtts: Vec<Duration> = Vec::new();
    for i in 0..len {
        let idx = (start + i) % OBSERVATION_WINDOW;
        if let Some(ProbeOutcome::Success(rtt)) = self.recent_outcomes[idx] {
            rtts.push(rtt);
        }
    }
    if rtts.len() < 2 { return None; }

    let sum: Duration = rtts.windows(2)
        .map(|w| if w[0] > w[1] { w[0] - w[1] } else { w[1] - w[0] })
        .sum();
    Some(sum / (rtts.len() - 1) as u32)
}
```

**验证**：依次输入成功 RTT 1…31 ms（全部成功，无失败/取消）。
- 前 30 个：slot 0=1ms, slot 1=2ms, ..., slot 29=30ms。outcome_count=30, outcome_len=30。
- 第 31 个：slot 0=31ms（覆盖 1ms）。outcome_count=31, outcome_len=30。
- start = 31 % 30 = 1。
- 遍历从 slot 1 开始：2, 3, ..., 30, 31。
- 时间顺序 RTT：2, 3, ..., 30, 31。
- 相邻差：1, 1, ..., 1（29 个 1ms）。
- 均值：1 ms。✓

**G 报告的"物理相邻差均值 57/29 ms"** 是按物理 slot 0..29 遍历的错误结果（31, 2, 3, ..., 30 → 差 29, 1, 1, ..., 1 → 均值 (29+28×1)/29 = 57/29）。修正后从 slot 1 开始遍历，得到正确的 1 ms。

## 联验表

### 基准

| # | 节点 | 并发 | 批数 | prepare | replace(安装) | replace(初始化) | probe_routes | 实发 | 新增探测 | 重映射 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 16 | 1 | 1 | 0(初始化覆盖) | 1 | 1 | 2 | 0 | 0 |
| 2 | 17 | 16 | 2 | 2 | 1(第2批) | 1 | 2 | 17 | 0 | 0 |
| 3 | 33 | 16 | 3 | 3 | 2(第2,3批) | 1 | 3 | 33 | 0 | 0 |

### 扩展

| # | 场景 | 预期 |
|---|---|---|
| 4 | 空闲 Ok(None) | Ok(())，不调 finish_probe_command |
| 5 | 忙 Err(CoreUnavailable) 自动 | Ok(()) 跳过 |
| 6 | 忙 Err(CoreUnavailable) 手动 | error(CoreUnavailable) |
| 7 | 缺项 commit Ok(false) | abort，已消费入窗 |
| 8 | 失代 Err(RevisionConflict) | abort |
| 9 | 真实分歧 Err(DiskMemoryDiverged) | Err |
| 10 | finish 失败 | Err(PreflightFailed) |
| 11 | 取消 | abort Cancelled(手动) / Ok(())(自动) |
| 12 | 停机 | self.blocking.is_cancelled() → abort |
| 13 | 丢弃后阻塞存活 | is_lease_idle() false → CoreUnavailable |
| 14 | 两个同代同批手动 | 缓存去重 (gateway.rs:664-681) |
| 15 | 自动手动争用 | lease busy → CoreUnavailable |
| 16 | 跨批赢家 1→2→2 | 三个完整自动轮，末批后比较一次 |
| 17 | 33 节点 1→33→33 | 末批挑战者，整轮比较一次 |
| 18 | 满窗取消 | 30 次取消 → 空窗 → success_rate None |
| 19 | 第 31 个有效值 | 覆盖 slot 0，jitter 1ms |
| 20 | 安全重试零新探测 | retry_safety 不调 replace_probe_nodes |
| 21 | run_tracked JoinError | 缺项 → commit Ok(false) → abort |
| 22 | run_tracked 同节点覆盖 | insert 后到覆盖先到（每节点一条路由，不应出现） |

## 不改清单

- SchedulerCore trait（:109-133）不变
- X/lib.rs 不改（仍归 08）
- H/lib.rs 导出边界不变
- D/Cargo.toml 不加 engine-scheduler 依赖
- 公共协议、Cargo.toml/lock、Tauri、SDK 不变
- 不新增 ErrorCode 变体
- BlockingTracker 不改（不改 cancel/reset）
- service.rs:574-577 cancel_background_work 不变

## 文件范围

签署后实施限：S/{health,scheduler,probe,lib}.rs、D/{gateway,service}.rs、H/host.rs、H/recovery.rs(:16,:212-228 清旧装配, :246-248 attach_probe_runtime)。

## 边界

- 本次仅修订接口签名设计，不改实现
- worktree HEAD=e73dc5a，无代码改动
- 守 R1-R5
- X/lib.rs 不申请写入，仍归 08
- 收件地址 codex@hzh-mac-b~zhn-mb-m#g-review
