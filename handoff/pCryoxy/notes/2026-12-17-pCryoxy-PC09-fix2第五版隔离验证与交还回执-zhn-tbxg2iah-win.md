---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~hzh-mb-m#g-review
---

# PC-09-fix2 第五版隔离验证与交还回执

2026-12-17 23:30 UTC+8。共享仓核至 f0ed605。产品 Gitee fix1 e73dc5a，GitHub main 48ed4d0。本次仅隔离验证，不写产品代码、不建实施工作树、不装依赖、不合入、不部署。

## 隔离验证方法

从 fix1 e73dc5a 只读抽取源码（`git show e73dc5a:<path>`），逐项对照第五版签名件（735c9db）的控制流，验证 G 在 [第五版复审](2026-12-17-G复审08原生回执与09五版-hzh-mac-b.md) (f0ed605) §09 中提出的两个 P0 和六个反例。未运行编译器——反例均可在源码层面确认。

## P0-1 · 模块边界不能通过编译 — 全部确认

### E0616 · BatchToken.permitted_nodes 私有字段

第五版第 167-174 行定义 `BatchToken`：

```rust
pub struct BatchToken {
    lease_id: u64,
    batch_idx: usize,
    stamp_key: (String, u64, u64),
    scheduling_generation: u64,
    host_generation: u64,
    permitted_nodes: BTreeSet<NodeId>,  // 无 pub
}
```

`permitted_nodes` 无 `pub` 标记。第五版第 265 行 H 的 `prepare_next_batch` 直接访问：

```rust
d.batch_token.permitted_nodes.iter().copied().collect(),
```

H 与 S 是不同 crate（runtime-host vs engine-scheduler），跨 crate 访问私有字段触发 E0616 "field `permitted_nodes` of struct `BatchToken` is private"。

**fix1 源码对照**：fix1 的 `ProbeRound`（scheduler.rs:60）也是私有 struct，所有字段无 `pub`。fix1 的 `PreparedProbeBatch`（host.rs:158-166）所有字段也是私有的，H 通过 `batch_ids()` 方法而非直接字段访问。第五版 BatchToken 是新类型，未提供 accessor 方法，直接字段访问必然失败。

### E0499 · stamp 空表达式 + self.prober 不存在

第五版第 269 行：

```rust
stamp: /* from scheduler */,
```

这是占位注释，不是有效表达式，无法编译。

第五版第 800 行（probe_tick 内部路径）：

```rust
let prober = Arc::clone(&self.prober);
```

**fix1 源码对照**：`RuntimeHost`（host.rs:574-591）没有 `prober` 字段。fix1 有 `prober_buffer: Option<Arc<BufferedProber>>`（:586），无 `prober`。第五版在删除 `prober_buffer` 后未提供替代的 prober 字段，probe_tick 引用 `self.prober` 必然 E0499。

### CoreError 与 ErrorCode 的 ? 转换

第五版第 795、820、823 行（H 内部 probe_tick 路径）使用 `?` 传播 S 返回的 `Result<_, CoreError>`，但 H 方法签名为 `Result<_, ErrorCode>`。

**fix1 源码对照**：
- S 的 `SchedulerCore` trait 方法返回 `Result<_, CoreError>`（scheduler.rs:117-134）
- H 的方法返回 `Result<_, ErrorCode>`（gateway.rs HostBackend trait）
- `CoreError::code()` 返回 `ErrorCode`（error.rs:17-26），但这是方法调用，不是 `From` 实现
- Rust 的 `?` 需要 `From<CoreError> for ErrorCode`，fix1 源码中无此 impl

第五版 H 的 `begin_probe_round` 用 `.map_err(|e| e.code())?`（第 235 行）正确转换，但 probe_tick 内部路径（第 795、820、823 行）直接用 `?`，缺少 `.map_err(|e| e.code())`。编译失败。

### S 直接持有 leased_rounds 与唯一轮票归 H 的矛盾

第五版第 139 行在 S 的 `Scheduler<C>` struct 中新增 `leased_rounds: BTreeMap<u64, LeasedRound>`。第 143-150 行 `LeasedRound` 含 `round: ProbeRound`（S 的原类型）。S 持有 ProbeRound 的注册表。

但 G 第四版终审裁定 §1 明确要求"唯一轮票归 H"。第五版让 S 也持有 `leased_rounds` 注册表，H 只存 `active_lease: Option<u64>`——这意味着 S 和 H **各自持有一份注册表**，不是"唯一轮票归 H"。

**确认**：S 直接持有多项 `leased_rounds`，H 只存编号，与裁定不符。

## P0-2 · 失败被吞与租约错放、漏放 — 全部确认

以下逐项验证 G 的六个反例。引用行号指第五版签名件。

### 反例 1 · prepare 返回 InternalError → 自动入口 Ok(())

**第五版控制流**（第 618-630 行）：prepare 返回 `Err(code)` 时，设 `abort_round = true` 并 break。错误码 `code` 在此点被丢弃——只存入 `abort_round` 布尔值。

**abort 路径**（第 665-679 行）：
```rust
if abort_round {
    { state.host.abort_probe_round(lease_id).await; }
    round_tracker.wait_idle().await;
    state.host.clear_lease();
    return Ok(());  // 错误码丢失
}
```

prepare 的 `Err(code)` 和正常的"缺项 Ok(false) → abort"走同一路径，最终返回 `Ok(())`。错误被吞。

### 反例 2 · commit 返回 DiskMemoryDiverged → 自动入口 Ok(())

**第五版控制流**（第 639-648 行）：commit 返回 `Err(code)` 时，同样设 `abort_round = true` 并 break，错误码丢弃。

abort 路径同上，返回 `Ok(())`。表 907 要求 `Err(DiskMemoryDiverged)` 应返回 `Err(DiskMemoryDiverged)`，但实际返回 `Ok(())`。

### 反例 3 · commit 返回 false（非主动取消）→ 自动入口 Ok(())

**第五版控制流**（第 659-662 行）：`Ok(false)` 设 `abort_round = true` 并 break。abort 返回 `Ok(())`。

表 906 要求缺项走 abort `Ok(())`——这本身是设计意图。但问题在于 prepare/commit **错误**也走同一路径，无法区分"缺项 Ok(false)"和"错误 Err(code)"，因为 abort 路径不传播错误码。

### 反例 4 · finish 返回 PreflightFailed → 该轮报错，下一手动 CoreUnavailable

**第五版控制流**（第 290-301 行）：
```rust
pub async fn finish_probe_round(&mut self, lease_id: u64) -> Result<(), ErrorCode> {
    self.scheduler.finish_leased_round(lease_id, host_generation).await
        .map_err(|e| e.code())?;  // Err 时直接 return，不清 active_lease
    self.active_lease = None;
    Ok(())
}
```

Err 路径在第 296 行 `?` 返回，跳过第 299 行 `self.active_lease = None`。`active_lease` 仍为 `Some(lease_id)`。

**gateway Err 路径**（第 691-696 行）：
```rust
Err(code) => {
    for event in state.host.drain_events() { ... }
    Err(code)
}
```

不调 `abort_probe_round` 或 `clear_lease`。下一手动入口 `begin_probe_round` 检查 `self.active_lease.is_some()` → `Err(CoreUnavailable)`。

### 反例 5 · prepare 屏障处取消外层任务 → is_lease_idle=true

**第五版控制流**：第 613 行在取锁准备前检查 `self.blocking.is_cancelled()`。如果检查通过（false），进入 prepare，然后释放锁到 run_tracked 之间取消。

`BlockingTracker` 的 `active_count()` 只在 `spawn_blocking` 实际执行时通过 `BlockingPermit` 增加（fix1 host.rs:196-207）。如果取消发生在 prepare 之后、run_tracked spawn 之前，`lease_tracker.active_count() == 0` → `is_lease_idle()` 返回 true。

下一手动入口 `begin_probe_round` 检查 `active_lease.is_some()` → true → `Err(CoreUnavailable)`，但实际工作已丢失。

### 反例 6 · A.active=1 时 B 获号 2，迟到 clear_lease 清掉 B

**第五版控制流**：

1. A 获号 1，`active_lease = Some(1)`
2. A 的 run_tracked 在锁外执行
3. B 请求到达，`begin_probe_round` 检查 `active_lease.is_some()` → true → `Err(CoreUnavailable)`

但 G 的反例更精确：A 在 wait_idle 后、clear_lease 前，如果有交错：
- 第 316 行 `clear_lease` 清 `active_lease` 和 `lease_tracker`
- 第 336-338 行 `clear_lease` 无条件二次清除

如果 A 的 abort 路径在 clear_lease 后迟到执行（并发交错），可能清掉 B 的 lease。

**确认**：第五版的 abort 路径在锁外 `wait_idle` 后重新取锁调 `clear_lease`（第 677-678 行），但 `clear_lease` 无条件清除，不验证当前 lease_id 是否匹配。如果 B 已在 wait_idle 期间获得新 lease，clear_lease 会清掉 B。

## 附加点确认

### 996 满窗取消不成立

第五版联验表 #18（第 996 行）："30 次取消 → 空窗 → success_rate None"。

**fix1 源码对照**：fix1 的 `NodeHealth`（health.rs:28-34）使用 `samples: [Duration; RTT_WINDOW]`（RTT_WINDOW=5），无 ProbeOutcome 或 recent_outcomes 字段。第五版新增 `ProbeOutcome`（无 Cancelled 变体）和 `recent_outcomes: [Option<ProbeOutcome>; 30]`。

如果窗口已有 30 个成功结果，再做 30 次取消：
- 取消不写入 `recent_outcomes`（ProbeOutcome 无 Cancelled 变体）
- 取消不挤出已有样本
- 窗口仍为 30 个成功结果
- `success_rate()` 返回 100%，`jitter()` 返回有效值

**确认**：G 正确。"满窗取消→空窗"不成立。只有初始空窗（outcome_len=0）时连续取消才仍为空。

### 871 后到覆盖先到

第五版第 871 行 `results.insert(node, result)`。BTreeMap::insert 同 key 后到覆盖先到。

**确认**：每节点一条路由时不应出现同 key，但如果出现，后到覆盖先到而非保留先到。G 建议保留先到（用 `entry().or_insert()`）。

### 286 e.code() 无法区分失代与磁盘分歧

第五版表 906 行：`Err(DiskMemoryDiverged)` 映射到 `Err(RevisionConflict)`（失代）。
第五版表 907 行：`Err(DiskMemoryDiverged)` 映射到 `Err(DiskMemoryDiverged)`（真实分歧）。

**fix1 源码对照**：`CoreError::DiskMemoryDiverged.code()` 返回 `ErrorCode::DiskMemoryDiverged`（error.rs:26）。`CoreError` 没有 `RevisionConflict` 变体，`code()` 不返回 `RevisionConflict`。

第五版 H 第 286 行 `e.code()` 只能拿到 `ErrorCode::DiskMemoryDiverged`，无法区分失代和真实分歧。要实现表 906 的失代映射，需要额外信息（如 S 返回不同变体或附加上下文），第五版未提供。

### 忙时无有界公平排队 + 缓存无法去重

第五版第 593-595 行忙时返回 `Ok(())` 跳过，无排队。gateway.rs:664-681 的缓存逻辑第五版未改，无法去重在途请求。

**确认**：两项均成立。

## 交还声明

PC-09-fix2 认领交还。当前状态：

- 工作树：无 fix2 产品代码改动（五版均为签名件，无实施）
- 共享仓：第五版签名件 735c9db，记忆更新 d2a86e0，三端一致
- 认领状态：交还后释放，不结卡、不合入

### 接手指引（Mac Codex 独立会话）

G 建议由独立 Mac Codex 实施会话接手。需解决的核心问题（按 G 裁定优先序）：

1. **模块边界**：S 一次性拆包交出核验过的批信息（PreparedProbeData 含公开 accessor 或全部 pub 字段），H 先取基线再调日志方法，不依赖 unwrap 或访问 S 私有字段
2. **唯一轮票归 H**：H 独占不可复制的受限票，S 不持有 leased_rounds 注册表；D 仅见 u64 请求号和现有批容器
3. **错误路径**：prepare/commit 错误码在 abort 路径中传播，不被 `Ok(())` 吞没；finish 失败时清 active_lease
4. **同一监督者**：从入队负责到释放，finish/abort 失败与请求消失都要能清理；取消无归属的 `clear_lease`
5. **失代与磁盘分歧区分**：`e.code()` 不够，需 S 返回额外区分信息或不同变体
6. **满窗取消**：联验表 #18 预期修正为"满窗后取消不挤出，success_rate 保持"

### 冻结基座

- fix1 内核：e73dc5a0f3f88e43b1fd29a2527a7f146848d1e1
- 共享仓：f0ed605
- G 复审回执：handoff/pCryoxy/2026-12-17-G复审08原生回执与09五版-hzh-mac-b.md
- B1-B8 裁决：handoff/notes/2026-12-16-pCryoxy-G对PC09-fix2的B1至B8裁决-hzh-mac-b.md
- 五版签名件：handoff/pCryoxy/notes/2026-12-17-pCryoxy-PC09-fix2接口签名件第五版-zhn-tbxg2iah-win.md

守 R1-R5。不代认领、不代部署、不并行修改。
