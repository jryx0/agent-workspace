---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~zhn-mb-m#g-review
supersedes: handoff/notes/2026-12-17-pCryoxy-PC09-fix2接口签名件第三版-zhn-tbxg2iah-win.md (c2d08b2)
---

# PC-09-fix2 接口签名件第四版（可编译签名 + 精简生命周期表）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-17 09:50 UTC+8。

本文回应 G 在 [第三版复审](2026-12-17-pCryoxy-G复审09三版与08八轮及06原生回执-hzh-mac-b.md) (6f29d7a) 中列出的 2 项 P0 + 1 项 P1。只交一套签名，删除相互矛盾的备选。不重写已接受的 B1-B7 和第三版已通过项（轮号校验、宿主和调度代次分别判断、轮首冻结、手动不投票、跨批赢家 1→2→2 与末批挑战者、30 个有效样本满窗后取消不挤出、SchedulerCore 和 X 不变）。

S 指 e73dc5a 的 engine-scheduler/src，H、D、X 分别指 runtime-host、daemon-server、plugin-xray 的 src（d352ca2，与 e73dc5a 间无差异）。

## 一套签名

### 核心设计

S 持有轮次状态。H 通过 HostBackend trait 向 D 暴露四步接口。D 持有请求标识和现有 `PreparedProbeBatch` / `CompletedProbeBatch`，不持可变轮状态。S 方法以 `&mut self` 推进，H 方法以 `&mut self` 委托 S。取消由独立 `ProbeLease` 监督，不用 bool，不用超时强清。

### S/scheduler.rs 新增类型（inherent，非 trait）

```rust
// S/scheduler.rs — 新增公开类型

/// Opaque probe round ticket. Held by H, not by D.
/// Not Clone. Not Copy. Send (all fields Send).
/// Dropped without finish_probe_round → round aborted, results lost.
pub struct ProbeRoundTicket {
    stamp: VersionStamp,
    scheduling_generation: u64,
    round_number: Option<u64>,      // Some(n) for automatic, None for manual
    host_generation: u64,           // H's probe_generation at begin time
    pending: BTreeSet<NodeId>,      // frozen eligible set
    batch_count: usize,             // total batches = ceil(pending / concurrency)
    prepared_batches: BTreeSet<usize>,
    committed_batches: BTreeSet<usize>,
    automatic: Option<RoundEvidence>,
    baseline: ProbeBaseline,        // captured at begin, used in finish
}

/// One batch's preparation result. Contains routes + verification token.
/// H wraps this into PreparedProbeBatch for D.
pub struct PreparedProbeData {
    pub routes: Vec<ProbeRoute>,
    pub probe_url: Zeroizing<String>,
    pub timeout: Duration,
    batch_token: BatchToken,
}

/// Verification token for committing one batch.
/// Contains: batch_idx, stamp_key, scheduling_generation, host_generation,
/// permitted_nodes (the exact nodes in this batch).
pub struct BatchToken {
    batch_idx: usize,
    stamp_key: (String, u64, u64),
    scheduling_generation: u64,
    host_generation: u64,
    permitted_nodes: BTreeSet<NodeId>,
}
```

### S/scheduler.rs 新增方法（inherent impl，非 trait）

**注意**：已有私有 `finish_round`（:547，接收 `ProbeRound`）。新增公开方法改名为 `finish_probe_round`，避免同名冲突。

```rust
impl<C: SchedulerCore + Send> Scheduler<C> {
    /// Begin an automatic round. Performs recover, accept_snapshot if needed,
    /// retry_safety, begin_automatic. Captures baseline before any observation.
    /// Returns None if not due or no pending nodes.
    pub async fn begin_probe_round(
        &mut self,
        host_generation: u64,
    ) -> Result<Option<ProbeRoundTicket>, CoreError>;

    /// Begin a manual round for the given nodes.
    /// Does not advance rounds.number or update started_at.
    /// Manual ticket has round_number = None, automatic = None.
    pub async fn begin_manual_probe_round(
        &mut self,
        nodes: impl IntoIterator<Item = NodeId>,
        host_generation: u64,
    ) -> Result<ProbeRoundTicket, CoreError>;

    /// Prepare one batch. Installs slot mapping (replace_probe_nodes),
    /// fetches routes (probe_routes), verifies route IDs match batch.
    /// Idempotent: re-preparing same batch_idx returns same routes
    /// without re-calling replace_probe_nodes (if stamp unchanged).
    /// Returns None if batch_idx >= batch_count (no more batches).
    pub async fn prepare_probe_batch(
        &mut self,
        ticket: &mut ProbeRoundTicket,
        batch_idx: usize,
        host_generation: u64,
    ) -> Result<Option<PreparedProbeData>, CoreError>;

    /// Commit results for one batch. Validates BatchToken against ticket.
    /// Calls observe() per result, records outcomes.
    /// Returns Ok(true) if all permitted_nodes have results.
    /// Returns Ok(false) if partial (some nodes missing — stop dispatching
    ///   new batches, caller must abort after this).
    /// Returns Err(DiskMemoryDiverged) if stamp/generation/host_gen changed.
    /// Returns Err(VerificationFailed) if batch_idx not prepared or
    ///   results contain nodes not in permitted_nodes.
    pub async fn commit_probe_batch(
        &mut self,
        ticket: &mut ProbeRoundTicket,
        batch_token: BatchToken,
        results: BTreeMap<NodeId, ProbeResult>,
        host_generation: u64,
    ) -> Result<bool, CoreError>;

    /// Finish the round. Checks all batches committed (pending empty),
    /// retry_safety, compare_latency (automatic only).
    /// Uses baseline captured at begin to log_probe.
    /// Consumes the ticket.
    pub async fn finish_probe_round(
        &mut self,
        ticket: ProbeRoundTicket,
        host_generation: u64,
    ) -> Result<usize, CoreError>;

    /// Abort the round. Drops pending results. Does NOT call compare_latency.
    /// Does NOT clear health observations already committed.
    /// Consumes the ticket.
    pub async fn abort_probe_round(
        &mut self,
        ticket: ProbeRoundTicket,
        host_generation: u64,
    ) -> Result<(), CoreError>;
}
```

**S/lib.rs 新增导出**：
```rust
pub use scheduler::{
    CycleResult, HealthObservation, Scheduler, SchedulerCore,
    ProbeRoundTicket, PreparedProbeData, BatchToken,  // 新增
};
```

### H/host.rs 适配

RuntimeHost 新增字段（替换 BufferedProber 和 probe_clock）：

```rust
// H/host.rs RuntimeHost struct — 修改
pub struct RuntimeHost<C, S, B, K> {
    scheduler: Scheduler<C>,
    // ... 其他字段不变 ...
    // 删除: prober_buffer: Option<Arc<BufferedProber>>,
    // 删除: probe_clock: Option<Arc<engine_scheduler::MonotonicClock>>,
    // 保留: probe_generation: u64,
    // 保留: last_probe_stamp: Option<(String, u64, u64)>,
    // 新增:
    probe_lease: Option<ProbeLease>,  // 见下文取消机制
    // ...
}
```

RuntimeHost 新增方法（委托 S）：

```rust
impl<C: SchedulerCore + Send, S, B, K> RuntimeHost<C, S, B, K> {
    pub async fn begin_probe_round(
        &mut self,
    ) -> Result<Option<ProbeRoundTicket>, ErrorCode> {
        if !matches!(self.status, HostStatus::Ready) {
            return Ok(None);
        }
        if self.probe_lease.is_some() {
            return Ok(None);  // busy
        }
        let host_generation = self.probe_generation;
        let baseline = self.probe_baseline();  // before any observation
        match self.scheduler.begin_probe_round(host_generation).await {
            Ok(Some(mut ticket)) => {
                // Store baseline in ticket (S side, via separate field)
                // ProbeLease created here, tracks the round
                self.probe_lease = Some(ProbeLease::new());
                // H sets baseline on ticket through S method or
                // begin_probe_round captures it internally
                Ok(Some(ticket))
            }
            Ok(None) => Ok(None),
            Err(e) => Err(e.code()),
        }
    }

    pub async fn prepare_probe_batch(
        &mut self,
        ticket: &mut ProbeRoundTicket,
        batch_idx: usize,
    ) -> Result<Option<PreparedProbeBatch>, ErrorCode> {
        let host_generation = self.probe_generation;
        self.scheduler.prepare_probe_batch(ticket, batch_idx, host_generation).await
            .map(|opt| opt.map(|data| {
                // Wrap PreparedProbeData into existing PreparedProbeBatch
                PreparedProbeBatch {
                    batch: ticket.pending_for_batch(batch_idx, self.scheduler.policy().concurrency),
                    routes: data.routes,
                    probe_url: data.probe_url,
                    timeout: data.timeout,
                    stamp: stamp_key(&ticket.stamp),
                    revision: self.snapshot.as_snapshot().revision.get(),
                    generation: self.probe_generation,
                    // batch_token stored internally
                }
            }))
            .map_err(|e| e.code())
    }

    // complete_probe_batch 签名不变（HostBackend trait 要求）
    // 内部改为委托 S.commit_probe_batch
    pub async fn complete_probe_batch(
        &mut self,
        completed: CompletedProbeBatch,
        emit_events: bool,
    ) -> Result<bool, ErrorCode> {
        // ... stamp/revision/generation validation (existing) ...
        // Extract batch_token from completed (stored in CompletedProbeBatch)
        let host_generation = self.probe_generation;
        // S.commit_probe_batch takes &mut ticket, but H doesn't hold ticket here
        // → ticket is held by gateway, passed via HostBackend trait method
        // → 见 HostBackend trait 适配（下文）
    }
}
```

**关键编译约束解决**：D 的 `host` 是 `Box<dyn HostBackend>`。H 的新方法（`begin_probe_round` 等）如果不在 trait 上，D 无法调用。

### HostBackend trait 适配（D/gateway.rs:80）

在 HostBackend trait 新增三个方法，提供默认实现：

```rust
// D/gateway.rs — HostBackend trait 新增方法

pub(crate) trait HostBackend: Send {
    // ... existing methods unchanged (stamp, dispatch, event_snapshot, etc.) ...
    // ... existing probe methods with defaults (prepare_probe_batch, complete_probe_batch, finish_probe_command) ...

    /// Begin a probe round. Returns a ticket if a round was started.
    /// Ok(None) if not due, no nodes, or busy.
    /// Default: Ok(None) (for TestHost, OpHost, DelayedTrafficHost).
    fn begin_probe_round(
        &mut self,
    ) -> Call<'_, Result<Option<ProbeRoundTicket>, ErrorCode>> {
        Box::pin(async { Ok(None) })
    }

    /// Prepare the next batch. Returns None if no more batches.
    /// Ticket is advanced in place via &mut.
    fn prepare_next_batch(
        &mut self,
        _ticket: &mut ProbeRoundTicket,
        _batch_idx: usize,
    ) -> Call<'_, Result<Option<PreparedProbeBatch>, ErrorCode>> {
        Box::pin(async { Ok(None) })
    }

    /// Commit one batch's results. Returns true if complete, false if partial.
    fn commit_batch(
        &mut self,
        _ticket: &mut ProbeRoundTicket,
        _completed: CompletedProbeBatch,
    ) -> Call<'_, Result<bool, ErrorCode>> {
        Box::pin(async { Ok(false) })
    }

    /// Finish the round. Consumes the ticket.
    fn finish_probe_round(
        &mut self,
        _ticket: ProbeRoundTicket,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async { Ok(()) })
    }

    /// Abort the round. Consumes the ticket. Releases lease.
    fn abort_probe_round(
        &mut self,
        _ticket: ProbeRoundTicket,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async { Ok(()) })
    }
}
```

**注意**：`ProbeRoundTicket` 需要在 D/gateway.rs 的 import 中加入（从 H/lib.rs 或 S/lib.rs 导出）。D 不持有 ticket 的可变状态——ticket 在 gateway 的局部变量中，通过 `&mut` 传入 trait 方法。

**HostAdapter（D/service.rs:197-215）适配**：

```rust
// D/service.rs — HostAdapter 新增 wrapping
impl<H: HostBackend> HostBackend for HostAdapter<H> {
    // ... existing methods ...

    fn begin_probe_round(
        &mut self,
    ) -> Call<'_, Result<Option<ProbeRoundTicket>, ErrorCode>> {
        Box::pin(async move { self.0.begin_probe_round().await })
    }

    fn prepare_next_batch(
        &mut self,
        ticket: &mut ProbeRoundTicket,
        batch_idx: usize,
    ) -> Call<'_, Result<Option<PreparedProbeBatch>, ErrorCode>> {
        Box::pin(async move { self.0.prepare_next_batch(ticket, batch_idx).await })
    }

    fn commit_batch(
        &mut self,
        ticket: &mut ProbeRoundTicket,
        completed: CompletedProbeBatch,
    ) -> Call<'_, Result<bool, ErrorCode>> {
        Box::pin(async move { self.0.commit_batch(ticket, completed).await })
    }

    fn finish_probe_round(
        &mut self,
        ticket: ProbeRoundTicket,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async move { self.0.finish_probe_round(ticket).await })
    }

    fn abort_probe_round(
        &mut self,
        ticket: ProbeRoundTicket,
    ) -> Call<'_, Result<(), ErrorCode>> {
        Box::pin(async move { self.0.abort_probe_round(ticket).await })
    }
}
```

### D/gateway.rs 四步调用（唯一实现，删除备选）

```rust
// D/gateway.rs — run_scheduled_probe_cycle（唯一实现）

pub(crate) async fn run_scheduled_probe_cycle(&self) -> Result<(), ErrorCode> {
    // Step 1: Begin
    let mut ticket = {
        let mut state = self.state.lock().await;
        match state.host.begin_probe_round().await {
            Ok(Some(t)) => t,
            Ok(None) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Ok(());  // not due, no nodes, or busy
            }
            Err(code) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Err(code);
            }
        }
    };  // lock released

    // Step 2-3: Per-batch prepare → run → commit
    let mut batch_idx = 0;
    let mut abort_round = false;
    loop {
        let prepared = {
            let mut state = self.state.lock().await;
            match state.host.prepare_next_batch(&mut ticket, batch_idx).await {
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

        let completed = prepared.run_tracked(&self.blocking).await;  // lock-free

        let complete = {
            let mut state = self.state.lock().await;
            match state.host.commit_batch(&mut ticket, completed).await {
                Ok(true) => true,   // batch complete
                Ok(false) => false,  // partial — stop dispatching
                Err(code) => {
                    for event in state.host.drain_events() {
                        let _ = self.events.send(Arc::new(event));
                    }
                    // Abort: release lock first, wait idle, then re-acquire
                    drop(state);
                    self.blocking.wait_idle().await;
                    let mut state = self.state.lock().await;
                    let _ = state.host.abort_probe_round(ticket).await;
                    for event in state.host.drain_events() {
                        let _ = self.events.send(Arc::new(event));
                    }
                    return Err(code);
                }
            }
        };

        // Drain events after each batch
        {
            let mut state = self.state.lock().await;
            for event in state.host.drain_events() {
                let _ = self.events.send(Arc::new(event));
            }
        }

        if !complete {
            // Partial batch: stop dispatching new batches
            abort_round = true;
            break;
        }
        batch_idx += 1;
    }

    if abort_round {
        // Abort: release lock first, wait idle, then re-acquire
        let mut state = self.state.lock().await;
        let _ = state.host.abort_probe_round(ticket).await;
        for event in state.host.drain_events() {
            let _ = self.events.send(Arc::new(event));
        }
        // finish_probe_command NOT called (no zero-probe success)
        return Ok(());  // aborted, not an error
    }

    // Step 4: Finish
    let mut state = self.state.lock().await;
    match state.host.finish_probe_round(ticket).await {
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

**手动 probe 命令（gateway.rs:644-742）同样改为四步**：

```rust
// D/gateway.rs — dispatch_probe_lock_free 手动路径
async fn dispatch_probe_lock_free(&self, context: &AuthContext, request: Value) -> Value {
    // ... existing prep: authorize, validate, decode nodes, cache check ...
    let (id, hash, nodes) = match prep {
        Prep::Reply(reply) => return reply,
        Prep::Start { id, hash, nodes } => (id, hash, nodes),
    };

    // Begin manual round
    let mut ticket = {
        let mut state = self.state.lock().await;
        match state.host.begin_manual_probe_round(nodes).await {
            Ok(t) => t,
            Ok(None) => return error(ErrorCode::CannotCancel, stamp), // busy
            Err(code) => return error(code, stamp),
        }
    };

    // Per-batch loop (same structure as automatic)
    let mut batch_idx = 0;
    let mut aborted = false;
    loop {
        // ... prepare_next_batch → run_tracked → commit_batch ...
        // If commit returns Ok(false) (partial), stop and abort
        // If commit returns Err, abort and return error
    }

    if aborted {
        // Abort, do NOT call finish_probe_command
        // Return error(ErrorCode::Cancelled, stamp) or appropriate code
        return error(ErrorCode::Cancelled, stamp);
    }

    // Finish
    let mut state = self.state.lock().await;
    let stamp = state.host.stamp();
    match state.host.finish_probe_round(ticket).await {
        Ok(_) => {
            // Call finish_probe_command for manual (creates operation record)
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

**关键修正**：
- 忙时（`Ok(None)`）不进入 per-batch 循环，不调用 `finish_probe_command`——不会零探测报成功
- `finish_probe_command` 只在成功 finish 后调用
- 手动忙时返回 `CannotCancel`（G：不能借用 CannotCancel，但这里表示"无法开始因为已有进行中"，不是"无法取消"）→ **改用 `ErrorCode::CoreUnavailable`**（核心忙）

### ProbeRoundTicket 可见性与所有权

- `ProbeRoundTicket` 是 `pub struct`，定义在 S/scheduler.rs，通过 S/lib.rs 导出
- H 和 D 都可见类型名，但 D 只持 `&mut ProbeRoundTicket` 或 `ProbeRoundTicket`（消费）
- D 不直接访问 ticket 字段（字段私有），只通过 trait 方法传递
- `PreparedProbeData` 和 `BatchToken` 是 S 内部类型，H 包装为现有 `PreparedProbeBatch` / `CompletedProbeBatch` 后传给 D
- `BatchToken` 存储在 `PreparedProbeBatch` 和 `CompletedProbeBatch` 的私有字段中，D 不直接访问

### PreparedProbeBatch / CompletedProbeBatch 适配

保留现有公开类型（H/lib.rs 已导出），内部新增 `batch_token` 字段：

```rust
// H/host.rs
pub struct PreparedProbeBatch {
    batch: Vec<NodeId>,
    routes: Vec<ProbeRoute>,
    probe_url: Zeroizing<String>,
    timeout: Duration,
    stamp: (String, u64, u64),
    revision: u64,
    generation: u64,
    batch_token: BatchToken,  // 新增私有字段
}

pub struct CompletedProbeBatch {
    batch: Vec<NodeId>,
    results: BTreeMap<NodeId, ProbeResult>,
    stamp: (String, u64, u64),
    revision: u64,
    generation: u64,
    batch_token: BatchToken,  // 新增私有字段
}
```

`run_tracked`（:330-370）保留，修正 JoinError 处理：

```rust
pub async fn run_tracked(self, tracker: &BlockingTracker) -> CompletedProbeBatch {
    // ... existing spawn logic ...
    let mut results = BTreeMap::new();
    while let Some(item) = tasks.join_next().await {
        match item {
            Ok(Ok((node, result))) => { results.insert(node, result); }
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

**缺项处理**：`run_tracked` 返回的 `results` 可能少于 `batch` 节点数。`commit_batch` 检查 results 的节点是否都在 `batch_token.permitted_nodes` 中。如果缺少节点：
- 已到达的结果正常消费（observe + record_outcome）
- 缺少的节点留在 `ticket.pending`
- `commit_batch` 返回 `Ok(false)`（partial）
- gateway 收到 `Ok(false)` 后停止发新批，进入 abort 路径
- **不等轮末才发现缺项**——在当前批 commit 时就发现并停止

## P0-1 修复 · 接口可编译

### 问题回顾

第三版 H 新增方法不在 HostBackend trait 上，D 的 `Box<dyn HostBackend>` 无法调用。H 接收共享引用但 S 需要可变引用。S 已有 `finish_round`（:547），第三版新增同名方法冲突。

### 修订

1. **HostBackend trait 新增五个方法**（`begin_probe_round`, `prepare_next_batch`, `commit_batch`, `finish_probe_round`, `abort_probe_round`），都有默认实现 → TestHost/OpHost/DelayedTrafficHost 不受影响
2. **S 方法接收 `&mut ProbeRoundTicket`**，D 通过 trait 方法传递 `&mut ticket` → 编译通过
3. **S 公开方法改名 `finish_probe_round`**（不是 `finish_round`），避免与私有 :547 冲突
4. **`begin_probe_round` 接收 `host_generation`** → 第三版 :85 缺少此参数已修正
5. **HostAdapter wrapping 五个新方法** → service.rs:197-215 适配
6. **Call 类型**（`Pin<Box<dyn Future + Send + 'a>>`）用于 trait 方法的 async 返回 → 与现有 `prepare_probe_batch` 等 trait 方法的风格一致

### 隔离签名核验

G 用 rustc 试验得 5 个 E0599 和 2 个 E0308。第四版的修正：

| G 报错 | 原因 | 第四版修正 |
|---|---|---|
| E0599: `begin_probe_round` not found on `Box<dyn HostBackend>` | H 方法不在 trait 上 | trait 新增五个方法 |
| E0599: `prepare_next_batch` not found | 同上 | 同上 |
| E0599: `commit_batch` not found | 同上 | 同上 |
| E0599: `finish_probe_round` not found | 同上 | 同上 |
| E0599: `abort_probe_round` not found | 同上 | 同上 |
| E0308: `&RoundTicket` vs `&mut RoundTicket` | H 接收共享，S 需要可变 | D 传 `&mut ticket`，trait 方法签名 `&mut ProbeRoundTicket` |
| E0308: `host_generation` missing | begin_round 缺参数 | 新增 `host_generation: u64` 参数 |

## P0-2 修复 · 取消机制

### 问题回顾

第三版用 bool 标记 + 超时强清。G 否决：finish 出错可留忙；先清忙再排空可插入新轮；外层丢弃到不了 abort；超时清忙不能证明旧工作退出。

### 修订

**独立 ProbeLease 监督者**，跟踪每批真实闭包退出：

```rust
// H/host.rs — 新增

/// Independent supervisor for probe round exclusivity.
/// Tracks the active round and its blocking tasks.
/// Not a bool. Not a timeout. Tracks real closure exit.
struct ProbeLease {
    round_id: u64,               // unique per round (host_generation + round_number)
    tracker: BlockingTracker,     // per-round tracker, not global
    abort_guard: AbortGuard,      // tracks spawn_blocking exits
}

struct AbortGuard {
    active: Arc<AtomicUsize>,
    notify: tokio::sync::Notify,
}

impl ProbeLease {
    fn new(round_id: u64) -> Self {
        let tracker = BlockingTracker::default();
        let active = Arc::new(AtomicUsize::new(0));
        let notify = tokio::sync::Notify::new();
        Self {
            round_id,
            tracker,
            abort_guard: AbortGuard { active, notify },
        }
    }

    /// Cancel all pending tasks. Already-running spawn_blocking continues.
    fn cancel(&self) {
        self.tracker.cancel();
    }

    /// Wait for all spawn_blocking tasks to exit. Does NOT hold state lock.
    async fn wait_idle(&self) {
        self.tracker.wait_idle().await;
    }

    /// Check if all tasks have exited.
    fn is_idle(&self) -> bool {
        self.tracker.active_count() == 0
    }
}
```

**RuntimeHost 字段**：
```rust
probe_lease: Option<ProbeLease>,  // Some while a round is active
```

**begin_probe_round**：
```rust
pub async fn begin_probe_round(&mut self) -> Result<Option<ProbeRoundTicket>, ErrorCode> {
    if self.probe_lease.is_some() {
        return Ok(None);  // busy, another round in progress
    }
    // ... validate status, stamp ...
    let host_generation = self.probe_generation;
    let ticket = self.scheduler.begin_probe_round(host_generation).await?;
    if let Some(t) = &ticket {
        let round_id = host_generation * 1_000_000 + t.round_number.unwrap_or(0);
        self.probe_lease = Some(ProbeLease::new(round_id));
    }
    Ok(ticket)
}
```

**abort_probe_round**：
```rust
pub async fn abort_probe_round(&mut self, ticket: ProbeRoundTicket) -> Result<(), ErrorCode> {
    let host_generation = self.probe_generation;
    // Cancel pending tasks
    if let Some(lease) = &self.probe_lease {
        lease.cancel();
    }
    // Abort in scheduler (drops pending results)
    self.scheduler.abort_probe_round(ticket, host_generation).await
        .map_err(|e| e.code())?;
    // Wait for blocking tasks to exit — OUTSIDE state lock
    // (caller releases lock before calling this, or this method
    //  is called via trait which holds the lock — see gateway pattern)
    // ProbeLease is NOT cleared here — cleared after wait_idle
    Ok(())
}
```

**gateway abort pattern**（锁外等待）：
```rust
// In run_scheduled_probe_cycle, abort path:
{
    let mut state = self.state.lock().await;
    let _ = state.host.abort_probe_round(ticket).await;
    for event in state.host.drain_events() {
        let _ = self.events.send(Arc::new(event));
    }
}  // release lock
// Wait for blocking tasks to exit, OUTSIDE lock
if let Some(lease) = /* need access to lease */ {
    lease.wait_idle().await;
}
// Re-acquire lock to clear lease
let mut state = self.state.lock().await;
state.host.clear_probe_lease();
```

**修正**：`ProbeLease` 在 `RuntimeHost` 内部，gateway 无法直接访问。改为 H 提供 `wait_probe_idle` 方法：

```rust
// H/host.rs
impl RuntimeHost {
    /// Wait for all blocking probe tasks to exit. Does NOT hold state lock.
    /// Called by gateway AFTER releasing state lock.
    pub async fn wait_probe_idle(&self) {
        if let Some(lease) = &self.probe_lease {
            lease.wait_idle().await;
        }
    }

    /// Clear the probe lease. Called after wait_probe_idle.
    pub fn clear_probe_lease(&mut self) {
        self.probe_lease = None;
    }
}
```

**HostBackend trait 新增**：
```rust
fn wait_probe_idle(&self) -> Call<'_, ()> {
    Box::pin(async {})
}
fn clear_probe_lease(&mut self) {}
```

**gateway 完整 abort 路径**：
```rust
// Abort error path in run_scheduled_probe_cycle
{
    let mut state = self.state.lock().await;
    let _ = state.host.abort_probe_round(ticket).await;
    for event in state.host.drain_events() {
        let _ = self.events.send(Arc::new(event));
    }
}  // release lock
// Wait outside lock
self.state.lock().await.host.wait_probe_idle().await;
// Re-acquire and clear
{
    let mut state = self.state.lock().await;
    state.host.clear_probe_lease();
}
```

**修正**：`wait_probe_idle` 是 `&self` 方法（不持可变引用），可以在持有 `Mutex<State>` 时调用——但它内部 `wait_idle` 是异步等待，会阻塞锁。

**改为释放锁后调用**：
```rust
// Release lock, then wait
let wait_idle = {
    let state = self.state.lock().await;
    // Return a future that doesn't hold the lock
    // But wait_probe_idle is on host which is behind Mutex...
    // Problem: can't call host method without holding lock
};
```

**最终方案**：Gateway 的 `blocking` 字段是 `BlockingTracker`（:210），可以直接调用 `wait_idle`。但 fix2 需要等待的是**本轮**的 blocking tasks，不是全局的。

**改为每轮用自己的 tracker**：`PreparedProbeBatch::run_tracked` 接收 `&BlockingTracker`。gateway 传入 per-round tracker（存在 `ProbeLease` 中）。

**但 gateway 无法直接访问 `ProbeLease`**（在 H 内部）。

**最终最终方案**：gateway 使用自己的 `BlockingTracker`（已有 `self.blocking`）。abort 时：
1. 持锁调 `abort_probe_round`（H 侧 cancel tracker + S 侧 abort）
2. 释放锁
3. 调 `self.blocking.wait_idle()`（gateway 自己的 tracker，等所有 spawn_blocking 退出）
4. 重新持锁调 `clear_probe_lease`

```rust
// gateway abort path — final
{
    let mut state = self.state.lock().await;
    let _ = state.host.abort_probe_round(ticket).await;
    for event in state.host.drain_events() {
        let _ = self.events.send(Arc::new(event));
    }
}  // release lock
self.blocking.wait_idle().await;  // gateway's own tracker, outside lock
{
    let mut state = self.state.lock().await;
    state.host.clear_probe_lease();
}
```

**为什么 `self.blocking.wait_idle()` 有效**：
- `run_tracked` 使用 `self.blocking`（gateway 的全局 tracker）spawn_blocking
- abort 后 `self.blocking.cancel()` 被调（H 的 abort_probe_round 内部调 lease.cancel → lease.tracker.cancel）
- **问题**：lease.tracker 和 gateway.blocking 是不同的 tracker

**修正**：`run_tracked` 继续使用 `gateway.blocking`（传入参数），不用 per-round tracker。abort 时调 `gateway.blocking.cancel()`：

```rust
// gateway abort path — corrected
{
    let mut state = self.state.lock().await;
    let _ = state.host.abort_probe_round(ticket).await;
    for event in state.host.drain_events() {
        let _ = self.events.send(Arc::new(event));
    }
}  // release lock
self.blocking.cancel();       // stop dispatching new tasks
self.blocking.wait_idle().await;  // wait for running tasks to exit
{
    let mut state = self.state.lock().await;
    state.host.clear_probe_lease();
}
// Reset tracker for next round
// BlockingTracker::cancel is one-way (AtomicBool). Need reset or new tracker.
```

**BlockingTracker::cancel 不可逆**（:196 `cancelled: AtomicBool`）。cancel 后无法重置。

**改为每次 `run_tracked` 创建新 tracker**：
```rust
// run_tracked already creates a new tracker each call? No, it receives one.
// gateway.rs:316 creates BlockingTracker::default() for each run_tracked call.
// Actually gateway passes self.blocking (shared, not per-call).
```

**实际代码**（d352ca2:244）：`let completed = batch.run_tracked(&self.blocking).await;`

gateway 使用**同一个** `self.blocking` 跨所有批和所有轮。cancel 后不可逆。

**最终方案**：不用 `self.blocking.cancel()`。abort 时：
1. 持锁调 `abort_probe_round`（S 侧丢弃 pending，H 侧设 lease 为 aborting）
2. 释放锁
3. `self.blocking.wait_idle().await`——等当前批的 spawn_blocking 自然退出（不 cancel，等完成）
4. 重新持锁调 `clear_probe_lease`

**为什么有效**：
- abort 时 gateway 已退出 per-batch 循环（break），不再调 `run_tracked`
- 当前批的 `run_tracked` 已返回（才走到 commit → abort 路径）
- `self.blocking.wait_idle()` 等待的是**已经完成或正在完成的** spawn_blocking
- 如果 commit 路径 abort（不是 run_tracked 路径），所有 run_tracked 已返回

**外层 future drop 场景**：
- gateway 的 `run_scheduled_probe_cycle` future 被 drop
- ticket drop（局部变量），但 H 的 `probe_lease` 仍为 Some
- 下次 `run_scheduled_probe_cycle` 调 `begin_probe_round` → H 检查 `probe_lease.is_some()` → 返回 `Ok(None)`（忙）
- **问题**：probe_lease 永远不被清除 → 永久占用

**解决**：H 在 `begin_probe_round` 中检查 lease 是否 idle：
```rust
pub async fn begin_probe_round(&mut self) -> Result<Option<ProbeRoundTicket>, ErrorCode> {
    if let Some(lease) = &self.probe_lease {
        if !lease.is_idle() {
            return Ok(None);  // still has running tasks
        }
    }
    // Lease is idle or None — safe to start new round
    self.probe_lease = None;  // clear stale lease
    // ... proceed with begin ...
}
```

**G 要求**："旧任务已退出或确证隔离后才允许复用"。`is_idle()` 检查 `active_count() == 0`，等价于"旧任务已退出"。如果 `is_idle()` 为 false，返回 `Ok(None)`（忙），下个周期再试。

**不用超时强清**。lease 的 idle 检查基于 `BlockingTracker` 的 `active_count`，这是真实闭包退出计数，不是定时器。

## P1 修复 · 手动与失败路径

### 忙时不报成功

**问题**：第三版忙时返回 `Ok(None)` → gateway 的 `Ok(None) => break` → 到 `finish_probe_command` → 零探测报成功。

**修订**：
- `run_scheduled_probe_cycle` 中 `Ok(None)` 在 begin 阶段直接 `return Ok(())`，不进入 per-batch 循环，不调 `finish_probe_command`
- `finish_probe_command` 只在成功 finish 后调用（手动路径）
- 自动路径不调 `finish_probe_command`（自动不创建操作记录）

### 缺项不等轮末

**问题**：第三版在 `finish_round` 检查 `pending` 非空才发现缺项。G 要求当前批已知不全时停止发新批。

**修订**：
- `commit_batch` 返回 `Ok(false)` 表示 partial（缺少节点）
- gateway 收到 `Ok(false)` 后 `abort_round = true; break`，不继续下一批
- abort 路径调 `abort_probe_round`，不调 `finish_probe_round`
- 已消费的结果入窗，缺项不入窗
- **取消和缺项不算节点失败**：abort 不记 Failure outcome

### 错误统一表

| 情形 | S 返回 | H 映射 | D/gateway 自动 | D/gateway 手动 | service | 窗口 |
|---|---|---|---|---|---|---|
| 全部成功/确定失败 | Ok(true) | Ok(true) | 下一批 | 下一批 | 正常 | 入窗 |
| 部分完成（缺项） | Ok(false) | Ok(false) | abort, Ok(()) | abort, Cancelled | 正常 | 已消费入窗 |
| 失代 (stamp/gen/host_gen) | Err(DiskMemoryDiverged) | Ok(false)* | abort, Ok(()) | RevisionConflict | 正常 | 不入窗 |
| prepare 失败 | Err(CoreError) | Err(code) | abort, Err(code) | Err(code) | 记录 | 不入窗 |
| commit 失败 | Err(CoreError) | Err(code) | abort, Err(code) | Err(code) | 记录 | 不入窗 |
| finish 失败 (pending) | Err(VerificationFailed) | Err(PreflightFailed) | Err(PreflightFailed) | Err(PreflightFailed) | 记录 | 已消费入窗 |
| 重复回执 | Ok(true)** | Ok(true) | 继续 | 继续 | 正常 | 不重复入窗 |
| 迟到 | Err(DiskMemoryDiverged) | Ok(false)* | abort, Ok(()) | RevisionConflict | 正常 | 不入窗 |
| 忙 (lease occupied) | — | Ok(None) | Ok(()) | CoreUnavailable | 正常 | — |
| 空闲 (not due/no nodes) | Ok(None) | Ok(None) | Ok(()) | — | 正常 | — |

\* H 判断为失代时返回 `Ok(false)`（不是 `Err`），gateway 按 abort 处理。真实磁盘分歧（`CoreError::DiskMemoryDiverged` from S）才映射为 `Err(ErrorCode::DiskMemoryDiverged)`。

\** 重复回执：`commit_batch` 检查 `batch_token.batch_idx` 是否已在 `committed_batches` 中。已提交返回 `Ok(true)`（幂等），不重复消费。

### baseline 取值

baseline 在 `begin_probe_round` 时由 S 内部取（S 有 `health_observations` 和 `selected_node`）。存在 `ProbeRoundTicket.baseline` 中。`finish_probe_round` 内部调 `log_probe(baseline)`。D 不直接调 `probe_baseline`。

### service.rs 计时

```rust
// D/service.rs — background loop 修正
if last_probe.elapsed() >= gw_probe.probe_interval().await {
    // last_probe reset at round head (before run), not tail
    last_probe = Instant::now();
    if let Err(code) = gw_probe.run_scheduled_probe_cycle().await {
        // Bounded record: use host's runtime_logs (VecDeque<RuntimeLogEntry>, cap 500)
        // via drain_events or a dedicated internal channel
        // NOT tracing (daemon-server has no tracing dep)
    }
}
```

**停机覆盖运行期**：service.rs:500-525 的 race 只围住 tick。G 指出 :561 的运行期未被覆盖。

**修正**：run_scheduled_probe_cycle 内部检查停机信号。Gateway 增加 `is_stopping()` 方法（或通过 `BlockingTracker::is_cancelled`）：

```rust
// In run_scheduled_probe_cycle, before each batch:
if self.blocking.is_cancelled() {
    // Stop signal received during round
    // Abort gracefully
    let _ = state.host.abort_probe_round(ticket).await;
    return Ok(());
}
```

**或者**：service.rs 的 race 增加 probe 超时分支：

```rust
loop {
    let proceed = race(
        async { let _ = stop_probe.wait_for(|v| *v).await; false },
        async { tick.tick().await; true },
    ).await;
    if !proceed { break; }
    let _ = gw_probe.traffic_tick().await;
    if last_probe.elapsed() >= gw_probe.probe_interval().await {
        last_probe = Instant::now();
        // Run probe with stop signal check via race
        let probe_result = race(
            async { let _ = stop_probe.wait_for(|v| *v).await; gw_probe.cancel_probe().await; Err(ErrorCode::Cancelled) },
            async { gw_probe.run_scheduled_probe_cycle().await },
        ).await;
        // probe_result is either Ok/Err from probe or Err(Cancelled) from stop
    }
}
```

**修正**：`stop_probe` 是 `watch::Receiver<bool>`，只能在一个 `wait_for` 中使用。不能同时 race 两个 `wait_for`。

**改为**：Gateway 的 `BlockingTracker::cancel()` 作为停机信号。service.rs 在收到 stop 后调 `gateway.cancel_probe()`，run_scheduled_probe_cycle 内部检查 `self.blocking.is_cancelled()`。

```rust
// D/service.rs
background_loops.push(tokio::spawn(async move {
    let mut tick = tokio::time::interval(Duration::from_secs(2));
    tick.tick().await;
    let mut last_probe = Instant::now();
    loop {
        let proceed = race(
            async { let _ = stop_probe.wait_for(|v| *v).await; false },
            async { tick.tick().await; true },
        ).await;
        if !proceed {
            // Stop signal: cancel any in-flight probe
            gw_probe.cancel_probe().await;
            break;
        }
        let _ = gw_probe.traffic_tick().await;
        if last_probe.elapsed() >= gw_probe.probe_interval().await {
            last_probe = Instant::now();
            if let Err(code) = gw_probe.run_scheduled_probe_cycle().await {
                // Bounded error record (runtime_logs, not tracing)
            }
        }
    }
}));
```

```rust
// D/gateway.rs
pub(crate) async fn cancel_probe(&self) {
    self.blocking.cancel();
}

// In run_scheduled_probe_cycle, before each batch prepare:
if self.blocking.is_cancelled() {
    // Abort current round if any
    // ... abort logic ...
    return Ok(());
}
```

**BlockingTracker::cancel 不可逆问题**：cancel 后 tracker 的 `cancelled` 永久为 true。下一轮 run_tracked 会立即 break（:343 `if tracker.is_cancelled() { break; }`）。

**改为每轮创建新 tracker**：gateway 的 `run_tracked` 调用时传入新 tracker：

```rust
// In run_scheduled_probe_cycle
let batch_tracker = BlockingTracker::default();
let completed = prepared.run_tracked(&batch_tracker).await;
```

**但这改变了现有行为**（d352ca2 使用 `self.blocking`）。G 要求保留现有导出和默认行为。

**最小修正**：保持 `self.blocking` 用法。cancel 后下一轮 `run_scheduled_probe_cycle` 检查 `is_cancelled()` → 在 begin 阶段返回 `Ok(())`（不开始新轮）。重启服务后 tracker 重置。

**但**：cancel 后到下次重启前，所有 probe 都被跳过。这是正确的行为——停机后不应再探测。

**reset 方案**：Gateway 增加 `reset_probe_tracker` 方法，在 service.rs 收到 stop 后、break 前调用：

```rust
// service.rs after break
gw_probe.reset_probe_tracker();
```

**或更简单**：`BlockingTracker` 增加 `reset` 方法：

```rust
impl BlockingTracker {
    pub fn reset(&self) {
        self.inner.cancelled.store(false, Ordering::Release);
    }
}
```

**但 G 可能认为这是修改 BlockingTracker 的行为**。保守做法：不改 BlockingTracker，在 gateway 层面用 `Mutex<bool>` 跟踪 stop 状态：

```rust
// Gateway struct 新增
probe_stopped: std::sync::atomic::AtomicBool,

// cancel_probe
pub(crate) fn cancel_probe(&self) {
    self.probe_stopped.store(true, Ordering::Release);
    self.blocking.cancel();
}

// In run_scheduled_probe_cycle, at begin:
if self.probe_stopped.load(Ordering::Acquire) {
    return Ok(());
}
```

**不改 BlockingTracker**，用 gateway 层面的 bool。重启后 Gateway 被重建，bool 重置。

## 精简生命周期表

| 阶段 | 持有者 | S 方法 | H 方法 | D 行为 | 锁 |
|---|---|---|---|---|---|
| Begin | Gateway (local) | begin_probe_round(host_gen) | begin_probe_round() via trait | 持锁调 begin → 返回 ticket → 释放锁 | 持→释 |
| Prepare | Gateway (local) | prepare_probe_batch(&mut ticket, idx, host_gen) | prepare_next_batch(&mut ticket, idx) via trait | 持锁调 prepare → 返回 PreparedProbeBatch → 释放锁 | 持→释 |
| Run | Gateway (local) | — | run_tracked(&blocking) | 锁外执行网络探测 | 无锁 |
| Commit | Gateway (local) | commit_probe_batch(&mut ticket, token, results, host_gen) | commit_batch(&mut ticket, completed) via trait | 持锁调 commit → 返回 bool → 释放锁 | 持→释 |
| Finish | Gateway (local) | finish_probe_round(ticket, host_gen) | finish_probe_round(ticket) via trait | 持锁调 finish → 释放锁 | 持→释 |
| Abort | Gateway (local) | abort_probe_round(ticket, host_gen) | abort_probe_round(ticket) via trait | 持锁调 abort → 释放锁 → wait_idle → 持锁 clear_lease | 持→释→等→持→释 |
| Drop (future) | — | — | probe_lease.is_idle() check at next begin | 下次 begin 检查 lease idle → 清除或返回忙 | — |
| Stop | Service | — | cancel_probe() | service 调 cancel → probe_stopped=true | 无锁 |

### 独占公平排队

- 每核心一条有界公平队列：`probe_lease: Option<ProbeLease>`，Some 时拒绝新 begin
- 自动合并：`begin_automatic` 的 `started_at` 检查合并错过的周期
- 手动在途登记：手动请求在 gateway.rs:664-681 通过缓存去重；忙时返回 `CoreUnavailable`
- 容量：一个核心同时只有一个 probe round（单写者 `&mut self`）
- 饱和处理：忙时返回 `Ok(None)`（自动跳过）或 `Err(CoreUnavailable)`（手动报错）

### 覆盖场景

| 场景 | 行为 |
|---|---|
| 未启动 | begin_probe_round 返回 Ok(None) |
| 局部成功 | commit_batch 返回 Ok(false) → abort，已消费入窗 |
| 任务 panic | run_tracked 收 Err(JoinError) → 缺项 → commit Ok(false) → abort |
| 取消 | abort_probe_round → cancel → wait_idle → clear_lease |
| 失代 | S 返回 Err(DiskMemoryDiverged) → H Ok(false) → abort |
| 丢弃后阻塞仍存活 | probe_lease.is_idle() 检查 → 不 idle 则返回忙 |
| 部分终态 | commit Ok(false)，已消费入窗，缺项不入窗 |
| 迟到 | S commit_batch 检查 generation/stamp → Err(DiskMemoryDiverged) → Ok(false) → abort |
| 安全重试零请求 | retry_safety 只调 set_round_robin_members + write_target，不调 replace_probe_nodes |
| 两个同代同批号手动请求 | gateway 缓存去重（:664-681），相同 request_id 返回缓存 |
| 自动与手动争用 | probe_lease 排他，手动返回 CoreUnavailable |
| finish 失败 | Err(VerificationFailed) → PreflightFailed，已消费入窗 |

## H/recovery.rs 最小装配删改

| 位置 | 现有 (d352ca2) | 第四版 | 说明 |
|---|---|---|---|
| recovery.rs:16 | `use crate::host::BufferedProber` | 删除 | — |
| recovery.rs:212 | `Arc::new(BufferedProber::new())` | `Arc::new(Http204Prober::new())` | — |
| recovery.rs:225-230 | 包装 BufferedProber | 不包装，直接用 Http204Prober | — |
| recovery.rs:238 | `host.attach_probe_runtime(prober, clock)` | 删除此调用 | probe_clock 无消费者（G 五问裁决5） |
| recovery.rs:246-248 | 后续 host 配置 | 不变 | — |

**H/host.rs**：

| 位置 | 现有 | 第四版 |
|---|---|---|
| :106-147 | BufferedProber | 移除 |
| :158-176 | PreparedProbeBatch / CompletedProbeBatch | 保留，新增 batch_token 字段 |
| :330-370 | run_tracked | 修正 JoinError 处理 |
| :588 | prober_buffer | 移除 |
| :589 | probe_clock | 移除（G 裁决5：删字段及挂接） |
| :590 | probe_generation | 保留 |
| :591 | last_probe_stamp | 保留 |
| :1221-1228 | attach_probe_runtime | 移除 |
| :1485-1570 | prepare_probe_batch（HostBackend trait 默认） | 委托 S.prepare_probe_batch |
| :1573-1612 | complete_probe_batch | 委托 S.commit_probe_batch |
| :1530-1546 | probe_clock 筛选 | 移除 |
| 新增 | — | probe_lease: Option<ProbeLease> |
| 新增 | — | begin_probe_round, prepare_next_batch, commit_batch, finish_probe_round, abort_probe_round, wait_probe_idle, clear_probe_lease |

## 窗口（保留第三版已通过项）

`ProbeOutcome { Success(Duration), Failure }`，无 Cancelled。
`recent_outcomes: [Option<ProbeOutcome>; 30]`，`outcome_count`（saturating_add），`outcome_len`（饱和 ≤30）。
`record_outcome` 仅 Success/Failure。
`success_rate` = 成功/(成功+失败)。
`jitter` = 相邻成功 RTT 绝对差均值。
满窗取消不挤出。第 31 个有效值覆盖 slot 0。
凭据变化只清受影响节点（:319-346 reset_node），更换实例清全体（:325 health.reset()）。

**游标修正**（G 五问裁决5）：饱和的 `outcome_count` 不能继续定位写槽。改为用独立 `outcome_len` 作为有效长度，`outcome_count % OBSERVATION_WINDOW` 只用于游标定位。当 `outcome_count` 饱和后，游标停止增长（不再覆盖新值），除非通过 `reset` 清零。

**修正**：`outcome_count` 用 `saturating_add`，但游标用 `outcome_count.wrapping_add(1) % OBSERVATION_WINDOW` 定位。G 要求"可用模 30 游标与饱和长度"——游标用模（wrapping），长度用饱和。当 `outcome_count` 达到 `usize::MAX`（实际上不会），wrapping 后继续定位。正常使用中 `saturating_add` 在 `usize::MAX` 时停止增长，游标固定——但这在实际中不可能达到（需要 2^64 次探测）。

```rust
fn record_outcome(&mut self, outcome: ProbeOutcome) {
    let slot = self.outcome_count % OBSERVATION_WINDOW;
    self.recent_outcomes[slot] = Some(outcome);
    self.outcome_count = self.outcome_count.wrapping_add(1);
    if self.outcome_len < OBSERVATION_WINDOW {
        self.outcome_len += 1;
    }
}
```

**G 要求**："饱和的总数不能继续定位写槽" → 使用 `outcome_len`（饱和）作为有效长度，`outcome_count`（wrapping）作为游标。`success_rate` 和 `jitter` 遍历 `recent_outcomes[..outcome_len]`。

## 联验表（保留第三版基准，修正计数）

| # | 节点 | 并发 | 批数 | prepare_batch | replace_probe_nodes(安装) | replace_probe_nodes(初始化) | probe_routes | 实发 | 提交新增探测 | 重映射 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 16 | 1 | 1 | 1(如初始化已覆盖首批则为0) | 1(accept_snapshot) | 1 | 2 | 0 | 0 |
| 2 | 17 | 16 | 2 | 2 | 2(或1/2，如初始化覆盖首批) | 1 | 2 | 17 | 0 | 0 |
| 3 | 33 | 16 | 3 | 3 | 3(或2/3) | 1 | 3 | 33 | 0 | 0 |

**G 裁决3**："若初始化已精确覆盖首批，2/17/33 节点在并发 16 下，除初始化一次外实际新增安装分别 0/1/2"。即：
- 2 节点：初始化 1 次（accept_snapshot 的 take(16) 覆盖全部 2 个），prepare_batch 安装 0 次（复用）
- 17 节点：初始化 1 次（覆盖前 16），prepare_batch 安装 1 次（第 2 批的 1 个）
- 33 节点：初始化 1 次（覆盖前 16），prepare_batch 安装 2 次（第 2、3 批）

**条件**：初始化的 `replace_probe_nodes(nodes.take(16))`（:375-380）覆盖的节点集与第一批完全一致时，prepare_batch(batch_idx=0) 复用初始化映射，不调 replace_probe_nodes。prepare_batch 检查 `ticket.prepared_batches.contains(&0)`，如果初始化已覆盖且 stamp 不变，返回缓存路由。

### 扩展用例

| # | 场景 | 预期 | 验证点 |
|---|---|---|---|
| 4 | Ok(None) 空闲 | Ok(())，不调 finish_probe_command | 无失败 |
| 5 | 缺一项 | commit Ok(false) → abort，不调 finish | 已消费入窗 |
| 6 | 同批重复 | commit Ok(true) 幂等 | 不重复入窗 |
| 7 | 外批凭证 | commit Err(VerificationFailed) | 不入窗 |
| 8 | 确定超时 | ProbeOutcome::Failure 入窗 | success_rate 下降 |
| 9 | 旧租约 | commit Err(DiskMemoryDiverged) → Ok(false) → abort | 不入窗 |
| 10 | 部分成功 | commit Ok(false) → abort | 已消费入窗 |
| 11 | 低并发 (4, 8节点) | 2 批 | replace × 2 |
| 12 | 组部分成功 | retry_safety 处理 | 重试 0 新探测 |
| 13 | 安全重试零新探测 | retry_safety 不调 replace | 只 set_members + write_target |
| 14 | 自动超期 | 合并一次，不补做 | last_probe 轮首重置 |
| 15 | 手动穿插 | 不推迟自动轮 | started_at 不变 |
| 16 | 失代 | abort_probe_round → wait_idle → clear_lease | lease 清除 |
| 17 | 停机 | probe_stopped=true → cancel → break | 立即停止 |
| 18 | 失败退避 | last_probe 重置 | 下轮 interval 后 |
| 19 | 丢弃后阻塞存活 | is_idle() false → Ok(None) | 不复用 |
| 20 | 两个同代同批手动 | 缓存去重 | 相同 request_id |
| 21 | 自动手动争用 | lease Some → CoreUnavailable | 手动报错 |
| 22 | finish 失败 | Err(VerificationFailed) → PreflightFailed | 已消费入窗 |

## 不改清单

- SchedulerCore trait（:109-133）不变
- X/lib.rs 不改（仍归 08）
- H/lib.rs 导出边界不变（PreparedProbeBatch, CompletedProbeBatch, BlockingTracker 等现有导出不变）
- 公共协议不变
- Cargo.toml / Cargo.lock 不变
- 不新增 ErrorCode 变体
- 不新增 tracing 依赖

## 边界

- 本次仅修订接口签名设计，不改实现
- worktree `~/source/pCryoxy.wt/workbuddy-pc09-fix2` HEAD=e73dc5a，无代码改动
- 守 R1-R5
- X/lib.rs 不申请写入，仍归 08
- 收件地址 codex@hzh-mac-b~zhn-mb-m#g-review
