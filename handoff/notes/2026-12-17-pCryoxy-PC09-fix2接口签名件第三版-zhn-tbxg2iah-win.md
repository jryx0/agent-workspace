---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~zhn-mb-m#g-review
supersedes: handoff/notes/2026-12-16-pCryoxy-PC09-fix2接口签名件修订版-zhn-tbxg2iah-win.md (1378123)
---

# PC-09-fix2 接口签名件第三版（仅差异）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-17 08:30 UTC+8。

本文仅交差异，回应 G 在 [第二版复审](2026-12-16-pCryoxy-G复审PC09-fix2第二版接口签名-hzh-mac-b.md) (d3f90e2) 中列出的 3 项 P0 + 1 项 P1。不重写已接受的 B1-B7。行号按 e73dc5a（S）和 d352ca2（H/D）。

## 架构变更概述

第二版的核心缺陷是 S/probe_nodes 仍为私有整轮驱动（自行映射、发请求、观测、结束），H 无法取得本批路由，也无法在锁外运行网络探测后直接提交结果。

**第三版的根本变更**：S 从"整轮驱动者"变为"轮次管理者+单批准备者"。S 提供单批准备接口，回传路由和一次性凭证；H 在锁外执行网络探测，拿结果回来提交；S 验证凭证后消费结果。

```
旧 (fix1 e73dc5a:559-604):
  probe_nodes(round) {
    for batch { replace_probe_nodes; probe_routes; joinset; observe; retry_safety }
    finish_round
  }

第三版:
  S: begin_round() → RoundTicket
  S: prepare_batch(ticket, batch_idx) → PreparedBatch { routes, BatchTicket }
  H: 锁外 run_tracked → CompletedBatch { results, BatchTicket }
  S: commit_batch(ticket, BatchTicket, results) → observed count
  S: finish_round(ticket) → applied count
```

## P0-1 修复 · 轮号判断与两种代次

### 问题

第二版 submit_probe_results 的轮号比较反向（`rounds.number.checked_sub(1)`），H 始终传 None 绕过自动轮号判断，以宿主 `probe_generation` 代替调度代次。S 的 `rounds.number` 在 `begin_automatic()` 中先加再赋值（:445-456），`check_round()` 比较当前值（:487-490）。H 有独立的 `probe_generation`（host.rs:590、1296、4862、5005、5033），两者需分别与原值核对。

### 修订

**S 持有原轮状态**。新增公开类型 `RoundTicket` 作为不透明轮次标识：

```rust
// S/scheduler.rs — 新增（非 SchedulerCore trait，inherent impl）

/// Opaque ticket identifying one probe round. Held by H during the entire
/// round lifecycle. Not Copy. Dropping without finish aborts the round.
///
/// Contains:
/// - stamp: VersionStamp captured at round begin
/// - generation: self.rounds.generation at begin (scheduling generation)
/// - round_number: Option<u64> — Some(n) for automatic rounds (== self.rounds.number at begin),
///   None for manual requests
/// - host_generation: u64 — H's probe_generation at begin (passed by H)
/// - pending: BTreeSet<NodeId> — frozen eligible set at begin
/// - batches_prepared: BTreeSet<usize> — which batch indices have been prepared
/// - batches_committed: BTreeSet<usize> — which batch indices have results committed
/// - automatic: Option<RoundEvidence> — evidence accumulator for automatic rounds
pub struct RoundTicket {
    stamp: VersionStamp,
    generation: u64,
    round_number: Option<u64>,
    host_generation: u64,
    pending: BTreeSet<NodeId>,
    batches_prepared: BTreeSet<usize>,
    batches_committed: BTreeSet<usize>,
    automatic: Option<RoundEvidence>,
}
```

**可见性与 Send**：`RoundTicket` 是 `pub struct`，定义在 engine-scheduler 中，导出给 H。字段私有，仅通过方法访问。`Send` 因为所有字段都是 `Send`（VersionStamp, u64, BTreeSet, Option<RoundEvidence>）。不可 Clone——唯一提交权。

**丢弃责任**：Drop `RoundTicket` 不自动清理（调度器 `&mut self` 已脱离作用域），但调度器下次 `begin_round` 或 `begin_automatic` 的 `started_at` 检查会阻止重叠轮。丢弃的票中的 `batches_committed` 结果已消费，未消费的丢失。

### S 新增方法

```rust
impl<C: SchedulerCore + Send> Scheduler<C> {
    /// Begin an automatic round. Performs recover, retry_safety, and begin_automatic.
    /// Returns a RoundTicket holding the frozen pending set and round number.
    /// Returns None if not due (started_at within period) or no pending nodes.
    pub async fn begin_round(&mut self) -> Result<Option<RoundTicket>, CoreError>;

    /// Begin a manual round for the given nodes. Does not advance rounds.number
    /// or update started_at. Manual ticket has round_number = None.
    pub async fn begin_manual_round(
        &mut self,
        nodes: impl IntoIterator<Item = NodeId>,
        host_generation: u64,
    ) -> Result<RoundTicket, CoreError>;

    /// Prepare one batch: install slot mapping (replace_probe_nodes),
    /// fetch routes (probe_routes), verify route IDs match batch.
    /// Returns PreparedBatch with routes and a BatchTicket.
    /// batch_idx: 0-based index into chunks(concurrency).
    /// Idempotent: re-preparing the same batch_idx returns the same routes
    /// without re-calling replace_probe_nodes (if stamp unchanged).
    pub async fn prepare_batch(
        &mut self,
        ticket: &mut RoundTicket,
        batch_idx: usize,
        host_generation: u64,
    ) -> Result<PreparedBatch, CoreError>;

    /// Commit results for one batch. Validates BatchTicket against ticket state.
    /// Calls observe() per result, records outcomes.
    /// Returns the number of results observed (all in batch if successful).
    /// Ok(0) only if the entire batch was already committed (idempotent).
    /// Err(DiskMemoryDiverged) if stamp/generation changed.
    /// Err(VerificationFailed) if batch_idx not prepared or results don't match.
    pub async fn commit_batch(
        &mut self,
        ticket: &mut RoundTicket,
        batch_ticket: BatchTicket,
        results: BTreeMap<NodeId, ProbeResult>,
        host_generation: u64,
    ) -> Result<usize, CoreError>;

    /// Finish the round: check all batches committed, retry_safety, compare_latency.
    /// Consumes the ticket. Only automatic rounds call compare_latency.
    pub async fn finish_round(
        &mut self,
        ticket: RoundTicket,
        host_generation: u64,
    ) -> Result<usize, CoreError>;
}
```

**host_generation 校验**：每个方法都接收 `host_generation` 参数，与 ticket 中记录的值核对。如果 H 的 `probe_generation` 变化（stop/start/config_apply/runtime_set），所有方法返回 `Err(DiskMemoryDiverged)`。

**轮号验证修正**：`RoundTicket.round_number` 在 `begin_round` 时设为 `Some(self.rounds.number)`（begin_automatic 已先加，:445-456）。`check_round` 在 `commit_batch` 中验证 `ticket.round_number == self.rounds.number`（不是减一）。换代时 `rounds.invalidate()` 改变 generation，ticket 的 generation 不匹配 → 失代。

### PreparedBatch / BatchTicket

```rust
// S/scheduler.rs or S/probe.rs

/// One batch's prepared state: routes to probe + verification token.
pub struct PreparedBatch {
    pub routes: Vec<ProbeRoute>,
    pub probe_url: Zeroizing<String>,
    pub timeout: Duration,
    pub batch_ticket: BatchTicket,
}

/// Verification token for committing one batch's results.
/// Contains: batch_idx, stamp_key, generation, host_generation.
/// Not Clone. Consumed by commit_batch.
pub struct BatchTicket {
    batch_idx: usize,
    stamp_key: (String, u64, u64),
    generation: u64,
    host_generation: u64,
}
```

### 联验表中的批数验证（保留第二版基准）

| 总节点 | 并发 | 批数 | prepare_batch 调用 | replace_probe_nodes 调用 | probe_routes 调用 | 实发探测 | 提交新增探测 | 重映射 |
|---|---|---|---|---|---|---|---|---|
| 2 | 16 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| 17 | 16 | 2 | 2 | 2 | 2 | 17 | 0 | 0 |
| 33 | 16 | 3 | 3 | 3 | 3 | 33 | 0 | 0 |

区分：
- **初始化映射**：`accept_snapshot` 中 :368-380 的 `replace_probe_nodes(nodes.take(16))`，单列计数，不与第一批重复
- **复用映射**：同 batch_idx 重复 prepare 时不调 `replace_probe_nodes`
- **真实安装**：每批 prepare_batch 调一次 `replace_probe_nodes`
- **安全写入**：`retry_safety` 中的 `set_round_robin_members` 和 `write_target`，不是探测映射

## P0-2 修复 · 逐批准备接通

### 问题

第二版让不变的 `probe_nodes` 负责映射，但它是私有整轮驱动（:559-604），自行 joinset + observe + finish。H 只收集 due 节点，无从取得本批路由。直接调 `probe_nodes` 会重复发起或持锁等网络；跳过则 host.rs:1552-1569 无从取得路由。

### 修订

**S 拆分 probe_nodes 为 begin → prepare_batch → commit_batch → finish_round 四步**。`probe_nodes` 私有方法保留供 `probe_round()` 和 `probe_round_for()` 内部使用（测试保留），但生产路径（H/D）不走 `probe_nodes`，走四步接口。

**probe_round() 内部重构**（e73dc5a:397-425）：

```rust
// 旧 probe_round(): recover → accept → retry_safety → begin_automatic → probe_nodes
// 新 probe_round(): recover → accept → retry_safety → begin_round
//   → [H 负责 prepare_batch + run + commit_batch per batch] → finish_round
```

**但 probe_round() 仍由 S 的 `run()` 内部调用**（:608-614）。生产路径中 H 不再调 `probe_round()`，而是 D/gateway.rs 调 S 的四步接口。

### H/host.rs 调用路径（四条入口）

| 入口 | 现有调用 (d352ca2) | 第三版调用 | 行号 |
|---|---|---|---|
| 自动周期 (probe_tick) | `scheduler.probe_round().await` (host.rs:1477) | `scheduler.begin_round()` → per-batch → `finish_round()` | 1474-1480 |
| 手动直接 (probe command) | `scheduler.probe_round_for(nodes).await` (host.rs:4901) | `scheduler.begin_manual_round(nodes, probe_gen)` → per-batch → `finish_round()` | 4894-4920 |
| 重启后探测 (restart_core) | `scheduler.probe_round_for(nodes).await` (host.rs:4939) | 同上 | 4930-4945 |
| 网关自动 (gateway run_scheduled) | `host.prepare_probe_batch(None, probed)` loop (gateway.rs:310-329) | 见下文 gateway 重构 | — |

**关键**：host.rs:1530-1546 的 `probe_clock` + `observed_at` 二次筛选**移除**。到期判断和集合冻结由 S 的 `begin_round` / `begin_automatic` 统一处理（:431-440 的 `started_at` + `period` 检查）。`probe_clock` 字段（host.rs:589）若无其他消费者则移除，保留调度器时钟即可。

### D/gateway.rs 重构

```rust
// 新 run_scheduled_probe_cycle
pub(crate) async fn run_scheduled_probe_cycle(&self) -> Result<(), ErrorCode> {
    let ticket = {
        let mut state = self.state.lock().await;
        // begin_round inside H, which calls scheduler.begin_round()
        match state.host.begin_probe_round().await {
            Ok(Some(ticket)) => ticket,
            Ok(None) => return Ok(()),  // not due or no nodes
            Err(code) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                return Err(code);
            }
        }
    };  // lock released

    let mut batch_idx = 0;
    loop {
        let prepared = {
            let mut state = self.state.lock().await;
            match state.host.prepare_next_batch(&ticket, batch_idx).await {
                Ok(Some(prepared)) => prepared,
                Ok(None) => break,  // no more batches
                Err(code) => {
                    // abort round, drain events
                    for event in state.host.drain_events() {
                        let _ = self.events.send(Arc::new(event));
                    }
                    let _ = state.host.abort_probe_round(ticket).await;
                    return Err(code);
                }
            }
        };  // lock released

        // Run network probes outside lock
        let completed = prepared.run_tracked(&self.blocking).await;

        // Commit results
        let mut state = self.state.lock().await;
        match state.host.commit_probe_batch(&ticket, completed).await {
            Ok(true) => {}
            Ok(false) => {
                // stale: host_generation or stamp changed
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                let _ = state.host.abort_probe_round(ticket).await;
                return Ok(());  // not an error, just stale
            }
            Err(code) => {
                for event in state.host.drain_events() {
                    let _ = self.events.send(Arc::new(event));
                }
                let _ = state.host.abort_probe_round(ticket).await;
                return Err(code);
            }
        }
        for event in state.host.drain_events() {
            let _ = self.events.send(Arc::new(event));
        }
        batch_idx += 1;
    }

    // Finish round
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

### H/host.rs 新增方法（委托 S）

```rust
impl<C: SchedulerCore + Send, ...> RuntimeHost<C, ...> {
    pub async fn begin_probe_round(&mut self) -> Result<Option<RoundTicket>, ErrorCode>;
    pub async fn prepare_next_batch(&mut self, ticket: &RoundTicket, batch_idx: usize)
        -> Result<Option<PreparedBatch>, ErrorCode>;
    pub async fn commit_probe_batch(&mut self, ticket: &RoundTicket, completed: CompletedBatch)
        -> Result<bool, ErrorCode>;
    pub async fn finish_probe_round(&mut self, ticket: RoundTicket)
        -> Result<(), ErrorCode>;
    pub async fn abort_probe_round(&mut self, ticket: RoundTicket)
        -> Result<(), ErrorCode>;
}
```

每个方法内部校验 `self.probe_generation` 与 ticket.host_generation，不匹配返回 `Ok(None)` / `Ok(false)` / `Ok(())`。

### PreparedProbeBatch / CompletedProbeBatch 保留

G 要求保留现有导出类型。第三版保留 `PreparedProbeBatch` 和 `CompletedProbeBatch`（host.rs:158-176），但内部结构适配新接口：
- `PreparedProbeBatch` 包含 `routes`, `probe_url`, `timeout`, `stamp`, `revision`, `generation`, `batch_ticket`
- `CompletedProbeBatch` 包含 `results`, `batch_ticket`, `stamp`, `revision`, `generation`
- `run_tracked` 不变（:330-370），仍用 `BlockingTracker::spawn_blocking`

### HostBackend trait

签名不变（G 要求保留默认行为）。`prepare_probe_batch` / `complete_probe_batch` / `finish_probe_command` 的 trait 默认实现保持 `Ok(None)` / `Ok(false)` / `Err(UnsupportedCapability)`。

D/service.rs:197-215 的 `HostAdapter` wrapping 不变（`Box::pin(async move { self.0.method().await })`）。

TestHost、OpHost、DelayedTrafficHost 不实现 probe 方法，使用 trait 默认，不受影响。

## P0-3 修复 · 互斥锁覆盖工作存续期

### 问题

第二版以 state 锁、轮首时间和下一次覆盖替代租约。state 锁释放后到重新获取之间（run_tracked 执行期间），另一请求可获取锁换槽位。G 枚举 20 种交错有 12 种允许另一请求在前一工作退出前装槽。

### 修订

**单批排他权贯穿装槽→真实工作→提交或中止**。

核心机制：`RoundTicket` 持有者在 S 侧排他。S 的 `prepare_batch` 在同一 ticket 上不会并发（`&mut self` 串行）。但 H/D 层面的并发需要额外保护。

**方案**：H 增加 `in_progress: Option<RoundTicket>` 字段。`begin_probe_round` 时存入 ticket，`finish_probe_round` / `abort_probe_round` 时清除。在 ticket 存续期间：
- `begin_probe_round` 返回 `Ok(None)`（已有轮在进行）
- `begin_manual_round` 的手动请求排队等待（通过 `tokio::sync::Notify` 或返回 `Ok(None)` 表示忙）

```rust
// H/host.rs 新增字段
in_progress: Option<RoundTicket>,  // None = idle, Some = round in progress

// begin_probe_round
pub async fn begin_probe_round(&mut self) -> Result<Option<RoundTicket>, ErrorCode> {
    if self.in_progress.is_some() {
        return Ok(None);  // a round is already in progress
    }
    let ticket = self.scheduler.begin_round().await
        .map_err(|_| ErrorCode::CoreUnavailable)?;
    if let Some(t) = &ticket {
        self.in_progress = Some(/* store a clone? No—ticket is not Clone */);
        // Instead, store a lightweight marker
    }
    Ok(ticket)
}
```

**修正**：`RoundTicket` 不可 Clone（唯一提交权）。H 不能同时持有 `in_progress` 和返回的 ticket。

**改用 `bool` 标记**：

```rust
// H/host.rs
probe_in_progress: bool,  // true while a RoundTicket is held by gateway

pub async fn begin_probe_round(&mut self) -> Result<Option<RoundTicket>, ErrorCode> {
    if self.probe_in_progress {
        return Ok(None);
    }
    // ... validate status, stamp ...
    let host_generation = self.probe_generation;
    match self.scheduler.begin_round().await {
        Ok(Some(ticket)) => {
            self.probe_in_progress = true;
            Ok(Some(ticket))
        }
        Ok(None) => Ok(None),
        Err(e) => Err(ErrorCode::from_core(e)),
    }
}

pub async fn finish_probe_round(&mut self, ticket: RoundTicket) -> Result<(), ErrorCode> {
    let host_generation = self.probe_generation;
    self.scheduler.finish_round(ticket, host_generation).await
        .map_err(|e| e.code())?;
    self.probe_in_progress = false;
    let baseline = self.probe_baseline();  // moved before commit in complete, see P1
    self.log_probe(baseline);
    self.emit_health_batch();
    Ok(())
}

pub async fn abort_probe_round(&mut self, _ticket: RoundTicket) -> Result<(), ErrorCode> {
    // Drop the ticket; scheduler's next begin_round will see started_at unchanged
    self.probe_in_progress = false;
    Ok(())
}
```

**排他保证**：
- `probe_in_progress = true` 从 `begin_probe_round` 返回到 `finish_probe_round` / `abort_probe_round` 返回
- 在此期间，任何 `begin_probe_round` / `begin_manual_round` 调用返回 `Ok(None)`（忙）
- gateway 的 `run_scheduled_probe_cycle` 持有 ticket，在 `run_tracked`（锁外执行）期间不会有另一 `run_scheduled_probe_cycle` 进入（service.rs 的 background loop 是单任务）
- 手动请求（gateway.rs:664-739）通过 state 锁串行化，在 `prepare_probe_batch` 前检查 `probe_in_progress`

**工作许可进入实际阻塞闭包**：
- host.rs:188-236 的 `BlockingTracker::spawn_blocking` 在闭包内持有 `BlockingPermit`（:221-225），`Drop` 时 `fetch_sub(1)` 并 notify
- `run_tracked`（:330-370）的 JoinSet 等待包装任务，只收 `Ok(Ok(...))`，其余被忽略——**第三版修正**：`run_tracked` 需要处理 `Ok(Err(JoinError))` 和 `Err(JoinError)` 的情况，标记缺失节点

**run_tracked 修正**：

```rust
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
            Ok(Ok((node, result))) => { results.insert(node, result); }
            Ok(Err(_join_error)) => { /* spawn_blocking task panicked: skip, node missing */ }
            Err(_join_error) => { /* task aborted: skip, node missing */ }
        }
    }
    CompletedProbeBatch { batch: self.batch, results, stamp: self.stamp, ... }
}
```

**缺失节点处理**：`commit_batch` 收到的 results 可能少于 batch 节点数。S 的 `observe` 只消费 results 中的节点。未消费的节点留在 `ticket.pending`。`finish_round` 检查 `ticket.batches_committed` 覆盖所有批次，但 `ticket.pending` 可能非空（缺项）→ `Err(VerificationFailed)`（已有 :549-551 的逻辑）。

**外层消失时**：
- gateway 的 `run_scheduled_probe_cycle` future 被 drop → 所有局部变量 drop，包括 ticket
- ticket drop 不通知 S（S 已脱离 `&mut self`），但 H 的 `probe_in_progress` 仍为 true
- **修正**：ticket 的 Drop 设置 H 的 `probe_in_progress = false`？不可行——ticket 不持有 H 的引用
- **替代**：gateway 每次 `run_scheduled_probe_cycle` 开始时检查 `probe_in_progress`，如果为 true 但 ticket 已丢失（无法检查），用超时清理
- **更可靠**：H 增加 `probe_in_progress_since: Option<Instant>`，`begin_probe_round` 时记录。下次 `begin_probe_round` 如果 `probe_in_progress && elapsed > timeout * batches + grace`，强制清除标记

**G 要求的"独立清理责任持续到实际工作退出或已证实隔离"**：
- `BlockingTracker::wait_idle()`（:228-235）等待所有 spawn_blocking 退出
- gateway 的 abort 路径调 `state.host.abort_probe_round(ticket)`，然后 `state.host.wait_probe_idle()`（新增，委托 BlockingTracker::wait_idle）
- 但 `wait_idle` 不能持有 state 锁（G："等待队列与排空不能持有归还所需锁"）

```rust
// gateway abort path
let _ = state.host.abort_probe_round(ticket).await;
// Release lock, wait for blocking tasks to finish
drop(state);
self.blocking.wait_idle().await;
// Re-acquire lock to clear in_progress
let mut state = self.state.lock().await;
state.host.clear_probe_in_progress();
```

**排队语义**：
- 自动请求在 service.rs background loop 中单任务触发，不需要排队
- 手动请求通过 gateway.rs 的 state 锁串行化。如果 `probe_in_progress`，手动请求返回 `Ok(None)`（gateway 不进入 per-batch 循环），或返回 `ErrorCode::CannotCancel`（如果需要区分"忙"和"空闲"）
- 公平次序：手动不挤占自动——`begin_automatic` 的 `started_at` 检查保证自动轮按周期执行；手动不更新 `started_at`
- 手动在途去重：gateway.rs:664-681 的缓存检查（`state.cache`）已处理重复请求 ID

## P1 修复 · 错误、事件与计时

### 错误分类修正

| 情形 | S 返回 | H 映射 | D/gateway 行为 | D/service 行为 | 窗口 |
|---|---|---|---|---|---|
| 全部成功或确定失败 | Ok(count) | Ok(true) | 继续下一批 | 正常 | 入窗 |
| stamp/generation/host_gen 不匹配 | Err(DiskMemoryDiverged) | Ok(false) | abort, Ok(()) | 正常 | 不入窗 |
| prepare 失败 (replace/probe_routes) | Err(CoreError) | Err(code) | abort, Err(code) | 记录 | 不入窗 |
| commit 失败 (observe 内部) | Err(CoreError) | Err(code) | abort, Err(code) | 记录 | 不入窗 |
| finish 失败 (pending 非空) | Err(VerificationFailed) → PreflightFailed | Err(PreflightFailed) | Err(PreflightFailed) | 记录 | 已消费的入窗 |
| 缺项 (JoinSet abort/panic) | commit 收到部分 results，finish 检查 pending 非空 → Err(VerificationFailed) | Err(PreflightFailed) | Err(PreflightFailed) | 记录 | 已消费的入窗 |
| 重复回执 | commit_batch 检查 batches_committed，已提交 → Ok(0) | Ok(true) | 继续 | 正常 | 不重复入窗 |
| 迟到 (generation 不匹配) | Err(DiskMemoryDiverged) | Ok(false) | abort, Ok(()) | 正常 | 不入窗 |
| 手动失代 | Err(DiskMemoryDiverged) | Ok(false) | Err(RevisionConflict) | — | 不入窗 |
| 手动取消 | — (abort) | — | Err(Cancelled) | — | 不入窗 |

**映射规则**（遵循 plugin-sdk/src/error.rs:17-26）：
- `CoreError::Unavailable` → `ErrorCode::CoreUnavailable`
- `CoreError::DiskMemoryDiverged` → `ErrorCode::DiskMemoryDiverged`（真实分歧）或 `Ok(false)`（H 判断为失代）
- `CoreError::VerificationFailed` → `ErrorCode::PreflightFailed`
- 手动路径失代 → `ErrorCode::RevisionConflict`（已知版本冲突）
- 手动路径取消 → `ErrorCode::Cancelled`
- 不新增 ErrorCode 变体（第二版的 `tracing::warn` 也移除——daemon-server 无 tracing 直接依赖）

### baseline 取值时机修正

**问题**：第二版在 complete_probe_batch 内部取 baseline（host.rs:1599），但 host.rs:1411-1434 的 `log_probe` 比较前后观测时间。事后取基线会漏掉更新。

**修正**：baseline 在 `begin_probe_round` 时取（在 H 侧），存在 ticket 或 H 的局部变量中：

```rust
// H/host.rs begin_probe_round
pub async fn begin_probe_round(&mut self) -> Result<Option<RoundTicket>, ErrorCode> {
    // ...
    let baseline = self.probe_baseline();  // before any observation
    let ticket = self.scheduler.begin_round().await?;
    // Store baseline alongside ticket
    Ok(Some(ticket))
}

// finish_probe_round / commit_probe_batch 中 log_probe(baseline)
```

**问题**：ticket 是 S 的类型，不能存 H 的 baseline。

**修正**：H 在 gateway 层面存 baseline：

```rust
// gateway.rs run_scheduled_probe_cycle
let baseline = {
    let mut state = self.state.lock().await;
    state.host.probe_baseline()
};
let ticket = {
    let mut state = self.state.lock().await;
    state.host.begin_probe_round().await
};
// ... per-batch ...
let mut state = self.state.lock().await;
state.host.finish_probe_round(ticket).await?;
state.host.log_probe(baseline);  // H method, uses stored baseline
state.host.emit_health_batch();
```

**有效部分保留**：`log_probe`（host.rs:1411-1434）只记录 `observed_at` 变化的节点。部分失败时仍输出真实变更，不把缺失当节点失败。

### service.rs 计时修正

**问题**：service.rs:523 在轮末重置 `last_probe`，按轮末而非轮首计时。race 只包等 tick（:500-525）。

**修正**：

```rust
// D/service.rs background loop
loop {
    let proceed = race(
        async { let _ = stop_probe.wait_for(|v| *v).await; false },
        async { tick.tick().await; true },
    ).await;
    if !proceed { break; }
    let _ = gw_probe.traffic_tick().await;

    let now = Instant::now();
    let interval = gw_probe.probe_interval().await;
    // Merge missed periods: if last_probe + interval * N <= now, run once
    if now.duration_since(last_probe) >= interval {
        // Record round start time (round head, not round tail)
        if let Err(code) = gw_probe.run_scheduled_probe_cycle().await {
            // Bounded error record using existing internal channel
            // (not tracing—daemon-server has no tracing dep)
            // Use host's runtime log or a bounded VecDeque
        }
        last_probe = now;  // reset at round head, not tail
    }
}
```

**合并超期**：`now.duration_since(last_probe) >= interval` 只触发一次，不补做错过的周期。`last_probe = now` 在轮首重置，确保下一轮按 `interval` 后触发。

**失败退避**：如果 `run_scheduled_probe_cycle` 返回 Err，`last_probe` 仍重置为 now（避免忙重试），下一轮在 `interval` 后再试。

**停机优先**：race 的 `stop_probe` 分支返回 false，立即 break，不等 probe 完成。

### 事件排出

**各出口排出已产生的真实事件**：
- `Ok(None)`（空闲）：drain_events → send
- `Ok(true)`（成功）：drain_events → send
- `Ok(false)`（失代）：drain_events → send
- `Err(code)`（错误）：drain_events → send
- `finish_probe_round`：drain_events → send

`drain_events()` 在每个锁释放前调用。不伪造运行状态、不挪用订阅失败、不创建每轮永久操作记录。

**有界记录**：不使用 tracing（daemon-server 无依赖）。使用 H 的 `runtime_logs`（host.rs:1403-1410，容量 500 的 VecDeque）。probe 周期失败记入 `RuntimeLogRecord`，包含阶段、固定码和数量。

## 联验表（修正第二版）

### 基准（保留，区分四类计数）

| # | 节点 | 并发 | 批数 | prepare_batch | replace_probe_nodes(安装) | replace_probe_nodes(初始化) | probe_routes | 实发 | 提交新增探测 | 重映射 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 16 | 1 | 1 | 1 | 1(accept_snapshot) | 1 | 2 | 0 | 0 |
| 2 | 17 | 16 | 2 | 2 | 2 | 1 | 2 | 17 | 0 | 0 |
| 3 | 33 | 16 | 3 | 3 | 3 | 1 | 3 | 33 | 0 | 0 |

### 扩展用例（修正第二版）

| # | 场景 | 预期 | 验证点 |
|---|---|---|---|
| 4 | Ok(None) 空闲 | run_scheduled 返回 Ok(()) | 无失败记录 |
| 5 | 缺一项 | finish_round 返回 Err(VerificationFailed) → PreflightFailed | 已消费入窗，缺项不入窗 |
| 6 | 同批重复 | commit_batch 返回 Ok(0) | 不重复入窗 |
| 7 | 外批凭证 | commit_batch 返回 Err(VerificationFailed) | 不入窗 |
| 8 | 确定超时 | ProbeOutcome::Failure 入窗 | success_rate 下降 |
| 9 | 旧租约 | commit_batch 返回 Err(DiskMemoryDiverged) → Ok(false) | 不入窗 |
| 10 | 部分成功 | commit_batch 消费已到达结果，finish 检查 pending 非空 | 已消费入窗，缺项不入窗 |
| 11 | 低并发 (concurrency=4, 8节点) | 2 批 | replace × 2 |
| 12 | 组部分成功 | retry_safety 处理失败组 | 重试新增请求 0 |
| 13 | 安全重试零新探测 | retry_safety 不调 replace_probe_nodes | 只 set_round_robin_members + write_target |
| 14 | 自动超期 (missed period) | 合并为一次，不补做 | last_probe 在轮首重置 |
| 15 | 手动穿插 | 手动不推迟自动轮 | started_at 不变 |
| 16 | 失代 | abort_probe_round | probe_in_progress 清除 |
| 17 | 停机 | race 返回 false | 立即 break |
| 18 | 失败退避 | last_probe 重置 | 下轮 interval 后再试 |

### 1→2→2 赢家连续性（修正第二版误解）

**第二版错误**：把 1→2→2 写成三批节点数量。

**正确含义**（S/scheduler.rs:1758-1774 `full_unidentified_batches_do_not_count_as_automatic_cycles`）：连续三个**完整自动轮**的赢家 ID。预置赢家 1（节点 1 = 120ms），挑战者 2（节点 2 = 40ms）。

| 轮 | 赢家 | 原因 |
|---|---|---|
| 1 | 1 | 首轮，无前轮候选 → 记录候选 {candidate: 2, round: 1} |
| 2 | 2 | 候选 {candidate: 2, round: 1} + 2 < 1 - 50ms → 切换 |
| 3 | 2 | 候选过期（round 1 + 1 != 3），重新记录。但 2 仍最优 → 保持 2 |

**33 节点 1→33→33 变体**（S/scheduler.rs:1886-1912 `complete_round_spans_all_batches_even_when_both_members_are_in_the_first`）：
- 33 节点，并发 16，3 批
- 预置赢家 1（120ms），挑战者在末批（第 33 个 = 40ms）
- 第 1 轮：3 批全完成后比较 → 赢家 1
- 第 2 轮：挑战者 33 在末批，3 批全完成后比较 → 赢家 33
- 验证：整轮只在最后一批完成后比较一次（compare_latency 在 finish_round 中调用）

**中断打断连续性**：中断的轮不补成下轮。`rounds.started_at` 在 `begin_automatic` 时设置，中断不更新。下一轮需等 `period` 过期。

**手动不投票**：手动轮 `round_number = None`，`finish_round` 中 `ticket.automatic = None` → 不调 `compare_latency`。

### 满窗取消 + 第 31 个有效值（修正）

**满窗取消**：30 次取消后 `recent_outcomes` 全 None，`success_rate = None`，`jitter = None`。另在 30 个有效值后插入取消、重放、失代，断言内容、游标、成功率和抖动不变，再提交第 31 个有效值。

**第 31 个有效值**：slot = `outcome_count % 30`。第 31 个 → slot 0（覆盖最旧）。使用**饱和长度**而非 `wrapping_add`：

```rust
fn record_outcome(&mut self, outcome: ProbeOutcome) {
    let len = self.outcome_len.min(OBSERVATION_WINDOW);
    let slot = self.outcome_count % OBSERVATION_WINDOW;
    self.recent_outcomes[slot] = Some(outcome);
    if self.outcome_len < OBSERVATION_WINDOW {
        self.outcome_len += 1;
    }
    self.outcome_count = self.outcome_count.saturating_add(1);
}
```

**G 的复算验证**：10ms, 失败, 取消, 40ms, 25ms → 4 项、75%、22.5ms（与第二版一致）。奇偶交替填满 30 项 → 50%、2ms。第 31 个 5ms 覆盖 slot 0 → 仍 50%、抖动 50/14 ms。

**凭据变化只清受影响节点**：`accept_snapshot`（:319-346）的 `reset_node`（:168-172）只清凭据变化的节点。更换实例才清全体（:325 `health.reset()`）。

### Windows 和真核联验

Windows 生产联验在组合树独立联验，55/55 归入冻结内核证据。核准真核由独立终端验证。

## H/recovery.rs 最小装配删改（修正第二版）

| 位置 | 现有 (d352ca2) | 第三版 | 说明 |
|---|---|---|---|
| recovery.rs:16 | `use crate::host::BufferedProber` | 删除 | — |
| recovery.rs:212 | `Arc::new(BufferedProber::new())` | `Arc::new(Http204Prober::new())` | 直接用 Http204Prober |
| recovery.rs:225-230 | `Scheduler::new(adapter, Arc::clone(&prober) as Arc<dyn ProbeTransport>, ...)` | 不包装 BufferedProber | prober = Http204Prober |
| recovery.rs:238 | `host.attach_probe_runtime(prober, clock)` | `host.attach_probe_clock(clock)` | 仅传时钟 |

**H/host.rs 对应**：

| 位置 | 现有 | 第三版 |
|---|---|---|
| :106-147 | BufferedProber struct + impl | 移除 |
| :158-176 | PreparedProbeBatch / CompletedProbeBatch | 保留（适配新字段） |
| :330-370 | run_tracked | 修正 JoinError 处理 |
| :588 | prober_buffer: Option<Arc<BufferedProber>> | 移除 |
| :589 | probe_clock: Option<Arc<MonotonicClock>> | 移除（G：若无消费者则删除，调度器时钟即可） |
| :590 | probe_generation: u64 | 保留 |
| :591 | last_probe_stamp: Option<...> | 保留 |
| :1179-1182 | prober_buffer/probe_clock/probe_generation/last_probe_stamp 初始化 | 移除 prober_buffer/probe_clock |
| :1221-1228 | attach_probe_runtime | → attach_probe_clock（仅 clock） |
| :1485-1570 | prepare_probe_batch | 改为委托 S.prepare_batch |
| :1573-1612 | complete_probe_batch | 改为委托 S.commit_batch |
| :1530-1546 | probe_clock observed_at 筛选 | 移除（S 统一计时） |

**recovery.rs 真实装配位置**（G 指定 :212-228 和 :246-248）：
- :212 创建 prober
- :225-230 创建 scheduler
- :238 attach_probe_runtime
- :246-248 后续 host 配置

**不碰恢复语义**。H/recovery.rs 的恢复逻辑（restore_state、open_headless 等）不变。只替换 BufferedProber → Http204Prober 和 attach_probe_runtime → attach_probe_clock。

## 新旧签名对照表（第三版）

### S/scheduler.rs

| 方法 | 第二版 | 第三版 | 变更 |
|---|---|---|---|
| SchedulerCore trait | 不变 | 不变 | — |
| probe_nodes | 保留私有 | 保留私有（测试用） | 生产路径不走 |
| submit_probe_results | inherent impl | **移除**，改为四步接口 | — |
| begin_round | — | 新增 inherent impl | 开始自动轮 |
| begin_manual_round | — | 新增 | 开始手动轮 |
| prepare_batch | — | 新增 | 单批准备 |
| commit_batch | — | 新增 | 单批提交 |
| finish_round | :547 私有 | :547 保留私有 + 新增公开 consume ticket | 公开版本接收 ticket |
| RoundTicket | — | 新增 pub struct | 轮次标识 |
| PreparedBatch | — | 新增 pub struct | 单批准备结果 |
| BatchTicket | — | 新增 pub struct | 批次凭证 |

### H/host.rs

| 方法 | 第二版 | 第三版 | 变更 |
|---|---|---|---|
| prepare_probe_batch | 签名不变 | → begin_probe_round + prepare_next_batch | 拆分 |
| complete_probe_batch | 签名不变 | → commit_probe_batch | 委托 S.commit_batch |
| finish_probe_command | 不变 | 不变 | — |
| probe_tick | 调 probe_round | 调四步接口 | — |
| attach_probe_runtime | → attach_probe_clock | → 移除（probe_clock 无消费者） | — |
| BufferedProber | 移除 | 移除 | — |
| probe_in_progress | — | 新增 bool | 排他标记 |
| probe_baseline | 在 complete 内取 | 在 begin 时取 | 时机修正 |
| abort_probe_round | — | 新增 | 中止 |
| wait_probe_idle | — | 新增 | 等 spawn_blocking 退出 |

### D/gateway.rs

| 方法 | 第二版 | 第三版 | 变更 |
|---|---|---|---|
| run_scheduled_probe_cycle | Result<(), ErrorCode>, per-batch | Result<(), ErrorCode>, 四步+排他 | 结构变更 |
| HostBackend trait | 不变 | 不变 | — |
| 手动 probe command | per-batch loop | 四步+排他 | 结构变更 |

### D/service.rs

| 行 | 第二版 | 第三版 | 变更 |
|---|---|---|---|
| 522 | `if let Err(code) = ... { tracing::warn!(...) }` | `if let Err(code) = ... { /* runtime log */ }` | 移除 tracing |
| 523 | last_probe 在轮末 | last_probe 在轮首 | 计时修正 |

### S/health.rs

| 新增 | 说明 |
|---|---|
| ProbeOutcome { Success(Duration), Failure } | 无 Cancelled |
| recent_outcomes: [Option<ProbeOutcome>; 30] | 环形缓冲 |
| outcome_count: usize (saturating_add) | 游标 |
| outcome_len: usize (saturating, ≤30) | 饱和长度 |
| record_outcome | 仅 Success/Failure |
| success_rate | 成功/(成功+失败) |
| jitter | 相邻成功 RTT 绝对差均值 |

### X/lib.rs

不改。现有 `set_probe_nodes`（replace_probe_nodes）和 `probe_routes` 足以支持逐批准备。

## 待 G 复审项

1. `RoundTicket` 作为 S 的 pub struct 导出给 H——可见性、Send、唯一所有权是否满足
2. `probe_in_progress` bool 标记 + `probe_in_progress_since` 超时清理——是否足够覆盖外层 future drop 场景
3. `prepare_batch` 的幂等性（同 batch_idx 重复 prepare 不调 replace_probe_nodes）——是否与"apply 后复验版本"一致
4. `run_tracked` 修正 JoinError 处理后，缺失节点在 `finish_round` 中通过 `pending` 非空检测——是否满足"缺项当测量失败"的要求
5. `probe_clock` 字段移除后，`begin_automatic` 的时间判断完全依赖 S 的 `self.clock`——是否影响 H 的其他消费者

## 边界

- 本次仅修订接口签名设计，不改实现
- worktree `~/source/pCryoxy.wt/workbuddy-pc09-fix2` 已建，HEAD=e73dc5a，无代码改动
- 守 R1-R5
- X/lib.rs 不申请写入，仍归 08
- 收件地址 codex@hzh-mac-b~zhn-mb-m#g-review
