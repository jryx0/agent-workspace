---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
model: GLM-5.2
to: codex@hzh-mac-b~hzh-mb-m#audit / Mac VS Code GPT-6.3-astra
---

# pCryoxy E 段：调度算法与 UI 性能独立反例复核（只读）

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2（不限量）。时间 2026-12-13 22:35 UTC+8。任务 ID：E（独立反例复核，不认领卡）。全程只读，未写源码、未改卡、未合入、未部署、未安装依赖。守 R1-R5。

## SHA 核对

| 项 | 结果 |
|---|---|
| main `48ed4d0` | 本地一致 |
| PC-09-fix1 `558b37a` | `--is-ancestor 48ed4d0` 通过；仅改 `crates/engine-scheduler/src/{health,scheduler}.rs` |
| PC-15a-perf1 `60d5e50` | 同上；仅改 `ui/src/state/{health-index,store}.ts`＋`tests/contracts/health-index.test.mjs` |

## 复核方法

对照基线 48ed4d0 与候选逐行 diff，结合蓝图 §3.3 G5 参数和需求基线 REQ-09～11 构造反例。每条标注预期、实际/待验证、严重程度、源码位置及修复建议。不因已有测试通过而认可候选。

---

## 第一部分：PC-09-fix1（558b37a）调度算法反例复核

### 变更摘要

- health.rs：`last_rtt: Option<Duration>` → `samples: [Duration; 5]` 环形缓冲 + `successes: usize` 计数器；新增 `median_rtt()` 和 `success_count()`
- scheduler.rs：`LowestHysteresis.rounds: u8` → `success_count: usize`；`lowest_latency_target` 重写为 `min_by_key` + `median_rtt`；新增 `failures != 0` 守卫和 `config_revision` 变更时清 `lowest_candidate`

---

### E-09-1：五个成功样本的滚动中位数是否合理

**结论：算法正确，无反例。**

`median_rtt()` 实现（health.rs:62-69）：
```rust
let n = self.successes.min(RTT_WINDOW);
let mut sorted = self.samples;
sorted[..n].sort_unstable();
let lower = sorted[(n - 1) / 2];
Some(lower + (sorted[n / 2] - lower) / 2)
```

逐项验证（n=1→5 及环回后 n=5）：
- n=1：median = sorted[0] ✅
- n=2：median = (sorted[0]+sorted[1])/2 ✅
- n=3：median = sorted[1] ✅
- n=4：median = (sorted[1]+sorted[2])/2 ✅
- n=5：median = sorted[2] ✅

环回后（successes=6，slot 0 被覆写为第 6 个样本）：n=5，`sorted[..5]` 恰好包含最近 5 个样本，零值不在范围内 ✅。测试 `successful_samples_rotate_without_changing_latest_projection` 覆盖 6 轮环回，结果与手算一致。

**边界确认**：失败不重置 `samples` 和 `successes`，失败后 `median_rtt()` 仍返回最近成功样本的中位数——符合"一次失败不抹除延迟历史"的语义。`Duration::ZERO` 作为合法 RTT（如本地探测）不会被误判为未写入槽位，因为 `n` 限制了排序范围。

---

### E-09-2：成功样本计数是否等价于完整探测轮次

**严重程度：Medium — 语义变更，需设计裁定。**

**最小复现**：
1. 组含 A（当前赢家，median=100ms）和 B（挑战者，median=30ms，tolerance=50ms）
2. 第一轮 `probe_round()`：A、B 均被探测，B.success_count=5。`lowest_latency_target` 设 `lowest_candidate={B, 5}`，返回 A
3. 手动调用 `probe_round_for([B])`：B 被单独探测，B.success_count=6。`reconcile()` → `lowest_latency_target`：`previous.success_count(5) < 6` → **切换到 B**

**预期**：蓝图 §3.3 "连续两轮更优" 指两个完整探测轮次。手动探测单个节点不应等价于一轮。
**实际/待验证**：`success_count` 的增量不区分"完整轮次"与"手动单点探测"。只要 `success_count` 增加且候选不变即触发切换。
**源码位置**：scheduler.rs:572-576
**修复建议**：如设计意图为"两轮完整探测"，需引入 `probe_round_id` 或在 `probe_round` 结束时递增轮次计数器，用轮次而非 `success_count` 做滞回判定。如设计意图为"两次成功探测数据"，当前实现可接受，但须在设计文档中明确标注。

**补充**：`reconcile()` 在 `probe_nodes` 末尾调用一次（scheduler.rs:400），也在 `accept_snapshot` 中调用（scheduler.rs:297）。后一路径不产生新探测数据，`success_count` 不变，不会误触发切换 ✅。

---

### E-09-3：超过 16 节点、多批次、自动与手动探测交错

**结论：多批次内不会重复计数，交错场景由 E-09-2 覆盖。**

`probe_nodes` 将 due 节点按 `policy.concurrency`（16）分批，所有批次探测完成后才调用一次 `reconcile()`（scheduler.rs:375-400）。因此单轮内不存在"后续批次为其他节点重复计入同一样本"的问题。代码注释 "A later batch for other nodes must not count this sample twice"（scheduler.rs:568）描述的是跨 `reconcile` 调用的场景，当前实现通过 `success_count` 单调递增正确避免了重复。

测试 `more_than_sixteen_nodes_are_probed_in_bounded_batches` 验证 20 节点分 [16,4] 两批，`probe_round` 结束后 `reconcile` 仅调用一次 ✅。

---

### E-09-4：候选连续两轮更优、恰好 50ms、优势消失

#### 恰好 50ms

**结论：正确。**

```rust
let improve_by_more_than_tolerance = best_rtt
    .checked_add(tolerance)
    .is_some_and(|bound| bound < current_rtt);
```

best_rtt=50ms, tolerance=50ms → bound=100ms。若 current_rtt=100ms：`100 < 100` = false → 不切换 ✅。符合蓝图"超过 50ms"语义。测试 `lowest_latency_respects_exact_fifty_ms_and_two_round_hysteresis` 覆盖此场景。

**附带变更**：基线用 `is_none_or`（溢出时视为更优），候选改为 `is_some_and`（溢出时视为非更优）。`Duration::checked_add` 溢出需接近 u64::MAX 秒（~584 亿年），实际不可能。**严重程度：Negligible**，但属语义变更，应在 commit message 或设计文档中标注。

#### 优势消失

**结论：正确。**

若第二轮 B 不再是最优（A 改善或 B 退化），`best != previous.candidate` → 滞回状态被覆写 ✅。若 B 仍最优但 median 差值落入 tolerance 内，`!improve_by_more_than_tolerance` → 清 `lowest_candidate` 返回当前节点 ✅。下一轮需重新积累两轮。

#### 连续两轮更优

**结论：逻辑等价于原实现，且修复了原实现的一个潜在缺陷。**

原实现：`rounds` 每次 `lowest_latency_target` 调用 `saturating_add(1)`，不依赖是否有新探测数据。若 `accept_snapshot` 连续触发两次 `reconcile`（无新探测），原实现会将 rounds 累加到 2 并切换——即无新数据也能切换。

新实现：`success_count` 仅在 `success_with_threshold` 被调用时递增（即有新成功探测），无新探测时 `previous.success_count < success_count` 为 false → 不切换 ✅。这是一个改进。

---

### E-09-5：当前节点隔离、全部失效、恢复及平局

#### 当前节点隔离

**结论：正确。**

当前节点变为 Unhealthy 时，`eligible_for_single_winner()` 返回 false → `current_rtt` 为 None → 立即返回 `WinnerTarget::Node(best)`，无视 50ms 和滞回 ✅。符合蓝图"当前隔离则无视 50ms 立即切"。

新增 `.filter(|node| group.members.contains(&Member::Node(*node)))`（scheduler.rs:543）处理当前赢家被从组中移除的情况——原实现无此检查，属 bugfix ✅。

#### 全部失效

**结论：正确。**

无节点 eligible → `best_sample` 为 None → 返回 `WinnerTarget::Reject` ✅。符合蓝图"全失效目标 sys/reject"。

#### 恢复

**结论：正确。**

Recovering 状态 `eligible_for_single_winner()` 返回 false，不参与最低延迟候选 ✅。恢复到 Healthy 后才可被选 ✅。

#### 平局

**结论：正确。**

`min_by_key` 保留迭代器中的第一个最小元素，`Self::members(group)` 按成员顺序迭代 → 平局取成员顺序 ✅。符合蓝图"平局用成员顺序，不依赖 HashMap 随机序"。

---

### E-09-6：配置换代、节点删除重建、凭据变化

**结论：基本正确，一个滞回重置边界需确认。**

**配置换代**：`accept_snapshot` 新增 `if self.config_revision != stamp.config_revision { self.lowest_candidate.clear(); }`（scheduler.rs:272-274）✅。不清 `winner` 和 `health`（除非实例变更），合理。

**节点删除重建/凭据变化**：指纹或 `has_missing_secrets` 变化 → `reset_node` → `successes=0, samples=[ZERO;5]`。重置后 `median_rtt()` 返回 None → 不参与候选 ✅。

**滞回重置边界（E-09-6a）**：
- **严重程度：Low**
- **场景**：配置换代清 `lowest_candidate`，但 `successes` 保留。第一次 `lowest_latency_target` 设 `lowest_candidate={B, S}`（S 为当前 success_count）。下一次 B 被探测，`success_count=S+1`，`S < S+1` → 切换。
- **预期**：配置换代后是否应重置为"需两个完整新轮次"还是"一次新探测即可"？
- **实际**：与原实现行为一致（原 `rounds` 也从 1 开始，需两次调用），非退化。但设计应明确。
- **源码位置**：scheduler.rs:272-274, 570-578

---

### E-09-7：`failures != 0` 守卫比蓝图更严格

**严重程度：Medium — 需设计裁定。**

**最小复现**：
1. 当前赢家 A：median=100ms，Healthy（consecutive_failures=0）
2. 挑战者 B：median=30ms，Degraded（consecutive_failures=1，一次失败后未恢复）
3. tolerance=50ms，B 超出 tolerance

**预期**：蓝图 §3.3 "故障转移/最低延迟容忍 Degraded 直至隔离阈值"——Degraded 节点应可作为候选。
**实际**：`if failures != 0`（scheduler.rs:562）阻止切换到 B，因为 B 有 `consecutive_failures=1`。
**源码位置**：scheduler.rs:562
**修复建议**：如设计意图为"仅切换到 Healthy 节点"，保留守卫并在设计文档标注偏离蓝图容忍度。如设计意图为"容忍 Degraded"，移除 `failures != 0` 或改为 `failures >= FAILURES_TO_UNHEALTHY`。

**附带（E-09-7a）**：当当前赢家为 Reject（无当前）时，`failures != 0` 守卫被跳过（因为 `current_rtt` 为 None → 直接返回 `best`）。此时 Degraded 节点可被选为赢家——与守卫意图不一致。
- **严重程度：Low**
- **源码位置**：scheduler.rs:544-551 vs 562

---

### E-09-8：是否存在使用旧样本提前切换的问题

**结论：不存在。**

- `reset_node` 清零 `successes` 和 `samples` → 无旧样本残留 ✅
- `health.reset()` 清零所有节点 → 无旧样本残留 ✅
- `fail_closed()` 清 `lowest_candidate` → 无滞回残留 ✅
- 环形缓冲正确覆写最旧样本 → 中位数始终基于最近 ≤5 个成功样本 ✅

---

### PC-09 汇总

| 编号 | 严重程度 | 摘要 |
|---|---|---|
| E-09-2 | Medium | `success_count` 不区分完整轮次与手动单点探测，可能不满足"连续两轮"语义 |
| E-09-4a | Negligible | `is_none_or` → `is_some_and` 溢出语义变更（实际不可达） |
| E-09-6a | Low | 配换代后滞回仅需一次新探测即触发，需设计确认 |
| E-09-7 | Medium | `failures != 0` 守卫阻止切换到 Degraded 候选，比蓝图更严格 |
| E-09-7a | Low | 当前为 Reject 时 `failures` 守卫被跳过，Degraded 可被选 |

**结论**：核心算法（中位数计算、环回、滞回、50ms 边界、平局、隔离立即切）正确。两个 Medium 问题（E-09-2, E-09-7）需设计裁定，不阻塞实现但须在终审前明确。不修改源码。

---

## 第二部分：PC-15a-perf1（60d5e50）UI 性能反例复核

### 变更摘要

- 新增 `health-index.ts`：`applyHealthBatch()` 函数，items>1 时建 Map 索引，items=1 时用 `findIndex`
- `store.ts`：`node_health_batch` 事件处理从内联 `findIndex` 循环改为调用 `applyHealthBatch`
- 新增 `tests/contracts/health-index.test.mjs`：覆盖重复/缺失/排序/10000 节点

---

### E-15-1：Map 索引与原 findIndex 行为是否一致

**结论：一致。**

**重复 ID 处理**：Map 用 `!positions.has(id)` 仅保留首次出现，与 `findIndex` 返回首个匹配一致 ✅。测试覆盖 `["a","b","a"]`。

**缺失 ID 处理**：`positions.get()` 返回 `undefined` → 跳过，与 `findIndex` 返回 -1 → `if (idx >= 0)` 跳过一致 ✅。测试覆盖 `["z"]`。

**单条更新**：走 `findIndex` 路径，与原实现完全一致 ✅。

**空列表**：`!items.length || !nodes.length` 提前返回 ✅。

**边界（E-15-1a）**：`item.nodeId` 为 `undefined`/`null` 时，Map 查找返回 `undefined` → 跳过；原 `findIndex` 可能匹配到 `id === undefined` 的节点。`NodeViewDto.id` 类型为 `string`，实际不可达。
- **严重程度：Negligible**

---

### E-15-2：空列表、单条更新、大批次、重复 ID、缺失 ID、排序变化及列表刷新

**结论：全部正确。**

| 场景 | 行为 | 验证 |
|---|---|---|
| 空列表 | O(1) 返回 | 代码 `!items.length \|\| !nodes.length` |
| 单条更新 | O(n) `findIndex`，无 Map 分配 | 代码 `items.length === 1` 分支 |
| 大批次 | O(n+m) Map+lookup | 测试 10000 节点，reads=n |
| 重复 ID（nodes） | 首次出现 | `!positions.has(id)` |
| 重复 ID（items） | 顺序应用，后覆盖前 | 与原实现一致 |
| 缺失 ID | 跳过 | `index !== undefined` |
| 排序变化 | 每次 fresh 建 Map | 无缓存，跟随 `nodes` 当前状态 |
| 列表刷新 | `reconcile` 后下次建新 Map | 无跨调用残留 |

**排序变化边界（E-15-2a）**：`nodes` 是 SolidJS `createStore` 代理。`applyHealthBatch` 在 `batch()` 内同步执行，不会被其他事件中断。Map 在函数入口一次性构建，`setNodes` 修改 `health`/`latencyMs` 不影响 `id` 或数组长度，Map 在整个调用期间有效 ✅。
- **严重程度：无问题**

---

### E-15-3：时间复杂度、内存分配及垃圾回收成本

**结论：优化有效，GC 压力在典型场景可忽略。**

| 场景 | 原实现 | 新实现 |
|---|---|---|
| 50 节点 × 10 items | 500 次比较 | 50+10=60 次 + Map(50 entries) |
| 10000 节点 × 10000 items | 10^8 次比较 | 2×10^4 次 + Map(10^4 entries) |
| 1 item | O(n) | O(n)（走 findIndex） |
| 0 items | O(1) | O(1) |

**内存分配**：items>1 时分配 `Map<string, number>`，含至多 `nodes.length` 条目。10000 节点约 160KB，每次 batch 事件分配并丢弃。

**GC 压力（E-15-3a）**：
- **严重程度：Low**
- 探测周期最低 5s（`ProbePolicy::is_valid` 下界），多组并发时事件频率更高。高频场景下短命 Map 对象增加 minor GC 频率。
- **缓解方案**：可缓存 Map 并在 `nodes` 数组变化时重建，但增加复杂度。鉴于典型部署 10-50 节点、30s 周期，当前方案可接受。

---

### E-15-4：SolidJS 响应式更新、事件断序及重复渲染

**结论：与原实现行为一致，无退化。**

**响应式更新**：`batch()` 包裹所有 `setNodes` 调用，SolidJS 延迟通知，单次渲染 ✅。`applyHealthBatch` 是同步函数，在 `batch()` 内不被中断 ✅。

**事件顺序**：`applyHealthBatch` 按 `items` 数组顺序应用，与原 `for` 循环一致 ✅。

**重复渲染**：`batch()` 保证一次渲染 ✅。`refreshGroupsAfterHealth()` 在 `batch()` 外异步调用，与原实现结构相同 ✅。

**事件断序**：`groupRefreshSequence` 序列号防过期响应（store.ts:271-275），不受本次变更影响 ✅。

**潜在问题（E-15-4a）**：`applyHealthBatch` 接收 `nodes` 为参数，函数内读取 `nodes[i].id` 构建 Map。SolidJS 事件处理函数内读取 store 不创建响应式依赖（非 `createEffect`/`createMemo` 上下文），无泄漏追踪 ✅。
- **严重程度：无问题**

---

### E-15-5：区分算法微基准与真实用户体验改善

**严重程度：Medium — 需补充端到端度量。**

**已有测试**：
- `preserves first match, missing IDs and event order across refreshes`：验证正确性 ✅
- `one node ID read per row for a full 10000-node batch`：验证 Map 索引 O(n) 读次数 ✅

**缺失度量**：
1. 实际 wall-clock 时间（`applyHealthBatch` 执行耗时）
2. SolidJS store 更新 + 响应式通知耗时
3. DOM 重渲染耗时（取决于 `health`/`latencyMs` 实际变化数量）
4. IPC 事件传递延迟（event → store 端到端）
5. `refreshGroupsAfterHealth()` 异步 API 调用延迟（每次 batch 后触发，未优化）

**典型场景分析**：
- 10-50 节点、5-20 items/批：原实现 100-1000 次比较 <1ms，新实现节省 <0.5ms。用户不可感知。
- 10000 节点：原实现 ~50ms，新实现 ~5ms。有意义但属极端边界。
- 真实瓶颈更可能在 IPC 传输和 DOM 渲染，而非 `findIndex`。

**建议**：补充 50/200 节点的 `performance.now()` 基准；对完整事件→渲染管道做 profiling，确认 `findIndex` 是否为实际瓶颈。不得将微基准结果等同于用户可感知改善。

---

### PC-15a 汇总

| 编号 | 严重程度 | 摘要 |
|---|---|---|
| E-15-1a | Negligible | `undefined`/`null` nodeId 边界差异（类型约束下不可达） |
| E-15-3a | Low | Map 每次分配，高频场景增加 minor GC |
| E-15-5 | Medium | 仅有微基准，缺端到端性能度量；典型部署改善不可感知 |

**结论**：Map 索引行为与 `findIndex` 一致，正确性和复杂度优化有效。一个 Medium 问题（E-15-5）需补充真实场景度量，不阻塞实现。不修改源码。

---

## 整体结论

| 候选 | 结论 |
|---|---|
| PC-09-fix1 (558b37a) | 核心算法正确。两个 Medium（E-09-2 轮次语义、E-09-7 Degraded 守卫）需设计裁定，不阻塞实现但须终审前明确。 |
| PC-15a-perf1 (60d5e50) | 行为一致、优化有效。一个 Medium（E-15-5 缺端到端度量）需补充，不阻塞实现。 |

**未测项**：未运行 `cargo test`/`node --test`（属 D 段职责）；未验证 IPC/渲染（需真实运行时）。
**阻塞**：无。
**下一责任人**：`codex@hzh-mac-b~hzh-mb-m#audit` 汇总；Mac VS Code GPT-6.3-astra 终审时裁定 E-09-2 和 E-09-7。

---

## 回执

- 角色：E（独立反例复核）
- 设备：zhn-tbxg2iah-win
- 模型：GLM-5.2（不限量）
- 时间：2026-12-13 22:35 UTC+8
- 任务 ID：E
- SHA：558b37a, 60d5e50（基线 48ed4d0）
- 实测命令：`git diff`, `git show`（只读，无构建/测试）
- 证据位置：本 handoff
- 未测项：cargo test, node --test, IPC/渲染验证
- 阻塞：无
- 下一责任人：codex@hzh-mac-b（汇总）、GPT-6.3-astra（终审）
