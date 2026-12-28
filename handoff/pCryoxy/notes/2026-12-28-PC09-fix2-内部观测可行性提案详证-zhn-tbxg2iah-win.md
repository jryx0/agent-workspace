---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
status: doing（80949b3 外部闭环已签；交内部观测可行性提案，待 #g-review 裁定）
---

# 09 · PC-09-fix2 · 内部观测可行性提案详证（回应 G 887ae3f1）

2026-12-28 19:50 UTC+8。由原认领会话 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl` 按 [G 887ae3f1](2026-12-28-G复审08隔离路线书面裁定与09双路收尾补验通过-hzh-mac-b.md) 第 84–98 行提交**只读内部观测可行性提案**。本轮**产品停写**：未修改任何源码、依赖、锁文件或 `H`，未新建分支或 worktree，未运行 `cargo test`/服务/核心/验证机，未操作凭据，未重跑已签用例，未代签、合入、结卡或部署。

## 一、核对基线与参照矩阵

- 共享仓 `HEAD`：`887ae3f1181eb8ca99c31e4605752b460e87ae56`
- Gitee `agent/antigravity/pc09-fix2`：`80949b36fd68e6b2f0d449fd13b9d832350cbca0`（唯一父 `0ed479add748f6d1cc5b15222d45bb888e4cec21`，树 `d87e2b49d36024f1d222c2eb43ff417aa4176202`）
- 与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树：`cbf9d00365bf5fa150d2d51e4482791558ee39ae`
- 实码核验：`crates/daemon-server/src/service.rs` 共 `7315` 行、`308343` 字节、blob `d311aa7a11d92e354fca15b51e0eccdf8043243a`、SHA-256 `6b3e31516dbb4b1aac9d710af640d2c1ffacbd15468533b84a5f0271e6e5ee41`
- 已对照全部 5 份既有记录：`887ae3f1`（第 65–102 行）、`e0f9917`（Windows 双路补验详证）、`2026-12-21` 原矩阵（第 58–72 行）、`2026-12-27` 首例裁定（第 71 行）、`2026-12-27` 生产差额详证（第 45–70 行）。

| 节点 | 并发配置 | 预期批次 | 应实发 | 原模拟映射参照 | 内部峰值上限 | 当前状态 |
|---:|---:|---:|---:|---:|---:|---|
| 2 | 16 | 1 | 2 | 1 | 2 | 本提案最小样本（纸面设计） |
| 17 | 16 | 2 | 17 | 2 | 16 | 待验（保留） |
| 33 | 16 | 3 | 33 | 3 | 16 | 待验（保留） |
| 17 | 3 | 6 | 17 | 6 | 3 | 待验（保留） |
| 2 | 1 | 2 | 2 | 1 | 1 | 待验（保留） |

## 二、真实带核心装配路径与最小样本（`2 节点、并发 16`）可观测性拆解

### 1. 真实带核心装配调用链（`DaemonWithCore`）

1. 入口与工厂：`crates/daemon-server/src/service.rs:L350-L437`（`run_local_with_options` → `run_local_with_options_and_auth`）调用 `NativeFactory::recover`（`crates/daemon-server/src/service.rs:L84-L105`），后者调用 `open_daemon`（`crates/runtime-host/src/recovery.rs:L253-L343`）→ `build_xray_host`（`crates/runtime-host/src/recovery.rs:L139-L239`）。
2. 核心与探测装配：`build_xray_host` 内部实例化 `XrayCoreAdapter::new`（`crates/runtime-host/src/recovery.rs:L211`）、`Scheduler::new(adapter, Arc::new(Http204Prober::new()), Arc::new(MonotonicClock::default()), Zeroizing::new(probe_url))`（`crates/runtime-host/src/recovery.rs:L212-L217`）、`RuntimeHost::new`（`crates/runtime-host/src/recovery.rs:L226-L234`，其内部在 `crates/runtime-host/src/host.rs:L1188` 硬编码 `transport: Arc::new(Http204Prober::new())`），并启用 `enable_daemon_core_mode()`（`crates/runtime-host/src/recovery.rs:L336-L337`）。
3. 网关分批执行：`NativeFactory::recover` 将 `HeadlessHost<B, K>` 包装为 `HostAdapter(host)`（`crates/daemon-server/src/service.rs:L97,L108`）注入 `Gateway::with_ipc_confirmation`（`crates/daemon-server/src/service.rs:L96-L100`），进入 `run_assembly_with_options(..., has_core = true)`（`crates/daemon-server/src/service.rs:L464-L557`）。IPC 手动 `ProbeStart` 与自动轮均经 `Gateway::supervise_probes`（`crates/daemon-server/src/gateway.rs:L1069-L1130`）→ `Gateway::execute_probe`（`crates/daemon-server/src/gateway.rs:L1150-L1228`）循环执行：
   - `begin_probe_round`（`crates/daemon-server/src/gateway.rs:L1185-L1188` → `crates/runtime-host/src/host.rs:L1503-L1549` → `crates/engine-scheduler/src/scheduler.rs:L485-L530`）
   - `prepare_next_batch`（`crates/daemon-server/src/gateway.rs:L1203` → `crates/runtime-host/src/host.rs:L1570-L1595` → `crates/engine-scheduler/src/scheduler.rs:L571-L636`）
   - 锁外执行 `batch.run_tracked(&self.blocking).await`（`crates/daemon-server/src/gateway.rs:L1207-L1208` → `crates/runtime-host/src/host.rs:L309-L352` → `crates/engine-scheduler/src/probe.rs:L61-L78`）
   - `commit_batch`（`crates/daemon-server/src/gateway.rs:L1211` → `crates/runtime-host/src/host.rs:L1597-L1624` → `crates/engine-scheduler/src/scheduler.rs:L640-L692`）
   - `finish_probe_round`（`crates/daemon-server/src/gateway.rs:L1220` → `crates/runtime-host/src/host.rs:L1634-L1653` → `crates/engine-scheduler/src/scheduler.rs:L694-L706`）或异常回退 `abort_probe_round`（`crates/daemon-server/src/gateway.rs:L1095-L1099` → `crates/runtime-host/src/host.rs:L1655-L1673`）。

### 2. 真实装配下已有字段 vs 不可见字段与 4 项最小阻断证据

**结论：不能仅改 `crates/daemon-server/src/service.rs` 测试完成全部内部观测。** 即使测试侧用私有 `ObservingHostAdapter` 包装真实 `HostAdapter(host)` 并走 `run_assembly_with_options(..., has_core = true)`，仍仅能观测到 `lease id`、`host.probe_generation()`（`crates/runtime-host/src/host.rs:L1489-L1491`）、`batch.batch_ids()`（`crates/runtime-host/src/host.rs:L300-L302`）及外部回环流量；其余核心内部指标被 4 处跨认领代码边界硬阻断：

1. **阻断 B1（跨 `H` / `S` / `X`：映射计数与 `confirmed_nodes` 不可见）**：`RuntimeHost.scheduler`（`crates/runtime-host/src/host.rs:L583`）私有，`Scheduler.core` 与 `Scheduler.confirmed_nodes`（`crates/engine-scheduler/src/scheduler.rs:L280,L294`）私有；`XrayCoreAdapter::set_probe_nodes`（`crates/plugin-xray/src/lib.rs:L1074-L1084`）与 `reconcile`（`crates/plugin-xray/src/lib.rs:L917-L995`）均无映射计数或只读查询接口。因此 `service.rs` 无法获知 `prepare_leased_batch`（`crates/engine-scheduler/src/scheduler.rs:L592-L597`）是命中 `confirmed_nodes` 跳过还是实际触发 `replace_probe_nodes`，更无法在 `commit_batch` 前后证明内部映射增量为 `0`。
2. **阻断 B2（跨 `H`：内部许可取得/释放与在途峰值不可见）**：`BlockingTracker`（`crates/runtime-host/src/host.rs:L140-L216`）仅公开瞬时 `active_count(&self) -> usize`（`L191-L193`），`permit()`（`L176-L181`）与 `BlockingPermit::drop`（`L158-L170`）未维护 `acquired_total`、`released_total`、`peak_active`；且 `PreparedProbeBatch::run_tracked`（`L309-L352`）是具体类型方法，由 `Gateway::execute_probe`（`crates/daemon-server/src/gateway.rs:L1208`）直接调用，测试无法拦截。外部轮询 `active_count()` 存在采样竞态，既不能证明精确取得/释放次数，也不能保证捕获真实内部峰值。
3. **阻断 B3（跨 `H` / `S`：内部实际发送计数与传输层在途峰值不可见）**：`build_xray_host`（`crates/runtime-host/src/recovery.rs:L214`）与 `RuntimeHost::new`（`crates/runtime-host/src/host.rs:L1188`）硬编码 `Http204Prober::new()` 且 `RuntimeHost.transport`（`L594`）私有；`Http204Prober::probe`（`crates/engine-scheduler/src/probe.rs:L61-L78`）无任何发送/在途计数器。外部 `Loopback204Server`（`crates/daemon-server/src/service.rs:L1177-L1299`）与 `CountingForwarder`（`crates/daemon-server/src/service.rs:L2658-L2924`）仅观测抵达下游桩的成功/接受请求，无法覆盖未抵达上游即超时/传输失败的内部实发，也无法直接证明 `commit_batch` 前后内部 `ProbeTransport::probe` 增量为 `0`。
4. **阻断 B4（跨 `S` / `H`：调度器代次/轮号/批号与 `CompletedProbeBatch` 私有不可读）**：`AutomaticRounds::{generation, number}`（`crates/engine-scheduler/src/scheduler.rs:L39-L44`）、`ProbeTicket::{round, lease, host_generation, batch, phase}`（`L74-L81`）、`BatchIdentity`（`L91-L99`）、`ProbeReceipt`（`L102`）及 `CompletedProbeBatch::{receipt, results, failed, cancelled}`（`crates/runtime-host/src/host.rs:L132-L137`）均无公开只读访问器。单靠 `service.rs` 无法拿到调度器权威 `round_generation`、`automatic_round`、`ticket.batch` 及 `commit_batch` 传入的结果条数。

### 3. 为何外部靶点峰值（如 `peak=1`）不能推导内部许可或实际并发量

1. **观测窗口与位置不同**：`Loopback204Server`（`crates/daemon-server/src/service.rs:L1187-L1258`）的 `peak_overlap` 仅在靶点 `accept()` 派生工作线程内（`L1222-L1253`）统计 HTTP 头读取到写回 `204` 的极短微秒/亚毫秒重叠，且监听循环在 `WouldBlock` 时休眠 `10 ms`（`L1257`）。而内部 `PreparedProbeBatch::run_tracked`（`crates/runtime-host/src/host.rs:L312-L337`）对批内每个 `ProbeRoute` 立即获取双许可 `(tracker.permit(), self.local.permit())`（`L320`）并持有贯穿整个 `spawn_blocking`（SOCKS5h 握手 `crates/engine-scheduler/src/probe.rs:L41-L56` → Xray 路由与出站转发 → 上游 `fwd_1`/`fwd_2` → 204 靶点 → 响应读完与连接关闭）。
2. **时序错峰与排队失真**：本机回环响应极快，即使内部同时持有 2 个 `BlockingPermit` 且并发执行 2 个 `Http204Prober::probe`，两路请求经 Xray 与两路 `CountingForwarder` 抵达靶点时只要错开不足 1 ms，靶点重叠峰值即为 `peak=1`（如 `80949b3` 实测）；反之，若靶点或核心侧出现排队积压，靶点重叠也无法反推内部 `BlockingTracker` 许可获取/释放是否严格守恒。因此外部 `peak=1` 仅作 `scope=external_only` 靶点记录，**严禁**用于推导内部许可数或实际并发度。

### 4. `2 节点、并发 16` 最小样本取证方法（依赖下节拟议只读观测口）

在获批最小只读观测口后，`2 节点、并发 16` 样本在真实带核心路径下按以下方式逐项取证（所有观测在 `ObservingHostAdapter` 边界读取无锁快照并记录单调序，不阻塞执行）：

- **每轮每批代次**：`begin_probe_round` 返回 `Some(lease_id)` 时记录 `(lease_id, host_generation, round_generation, automatic_round, stamp)`；每次 `prepare_next_batch(lease_id)` 返回 `Some(batch)` 时记录 `batch.batch_meta()` 中的 `(lease, batch_no, host_generation, round_generation, automatic_round, stamp)`，校验全程代次一致且 `batch_no` 从 `1` 严格单调递增（`2/16` 仅 `batch_no=1`，第 2 次 `prepare_next_batch` 返回 `Ok(None)`）。
- **节点顺序**：每次 `prepare_next_batch` 读取 `batch.batch_ids()`（`crates/runtime-host/src/host.rs:L300-L302`），与 `batch_meta().nodes` 及预期排序/请求顺序逐项比对（验证 2 节点无缺失、无重复、无乱序）。
- **许可取得与释放、在途峰值**：在 `begin_probe_round` 传入的 `job.tracker`（本地许可）及 `Gateway.blocking`（全局许可）上，分别在 `prepare_next_batch` 之后、`run_tracked` 之后（即进入 `commit_batch` 前）与 `finish_probe_round` 前读取 `BlockingTracker::stats()`，核对单批增量：`Δacquired == batch.len() == 2`、`Δreleased == 2`、提交前 `active == 0`、`1 <= batch_peak <= min(batch.len(), concurrency) == 2`。
- **映射与实际发送**：在 `begin_probe_round` 前、`prepare_next_batch` 前/后、`commit_batch` 前/后、`finish_probe_round` 前/后分别抓取只读快照 `(mapping_calls, transport_sent, transport_in_flight, transport_peak, confirmed_nodes)`，并与外部 `(t_acc, t_204, p1_rt, p2_rt)` 对照：
  - `prepare_next_batch` 阶段：按口径核对 `Δmapping`（同序已确认首批为 `0`，变序/子集切换为 `1`），`Δtransport_sent == 0`；
  - `run_tracked` 阶段：`Δmapping == 0`，`Δtransport_sent == 2`，`1 <= transport_peak <= 2`，`transport_in_flight` 结束归 `0`，且外部 `Δt_204 == 2, Δp1_rt == 1, Δp2_rt == 1`；
  - **`commit_batch` 前后增量**：严查 `commit_after.mapping_calls - commit_before.mapping_calls == 0` 且 `commit_after.transport_sent - commit_before.transport_sent == 0`（同时外部 `Δt_204 == 0, Δp1_rt == 0, Δp2_rt == 0`），确保**每次 `commit_batch` 自身新增映射、探测均为 `0`**。

## 三、口径单列、时序无扰动保证与判败规则

### 1. 五类口径单列（互不混用）

| 口径分类 | 实码触发位置 | 映射/实发预期（`2 节点、并发 16`） | 说明与边界 |
|---|---|---|---|
| **冷启动** | `Scheduler::start` → `accept_snapshot`（`crates/engine-scheduler/src/scheduler.rs:L385-L462`） | 启动阶段 `replace_probe_nodes` 1 次（`confirmed_nodes=[n1,n2]`），实发 `0` | 首次上电或核心新实例重建后的初始基线，无历史健康态 |
| **初始化已确认首批** | `accept_snapshot` 写 `confirmed_nodes`（`L457-L460`）→ 手动 `ProbeStart` 调 `prepare_leased_batch`（`L592-L597`） | 若手动节点与 `confirmed_nodes` 同序且未失效，**新增映射可以是 `0`**，实发 `2` | 命中 `self.confirmed_nodes == nodes` 跳过 `replace_probe_nodes`；若显式反序 `[n2,n1]` 或子集 `[n1]` 则新增映射为 `1` |
| **原模拟预探** | `wired_real_batches_votes_and_manual_deadline`（`crates/runtime-host/src/host.rs:L8834,L8871`） | 模拟每轮前均执行 `direct_probe([ids[0]])` 预探，使 `confirmed_nodes` 落为 `[ids[0]]` | 对 `(2,16)` 导致后续轮必映射 `1` 次；对 **`(2,1)` 导致批次 1 命中 `[ids[0]]` 仅映射 `1` 次（含预探影响），不可套为冷启动门槛**（冷启动跨轮应核 `1` 或 `2`） |
| **每轮基线** | 每轮 `begin_probe_round` 前抓取 `(mapping_calls, transport_sent, confirmed_nodes, active_permits)` | 以轮前快照为 0 点计算本轮 `Δmapping`、`Δsent`、`Δacquired/Δreleased` | 禁止拿跨轮累计总数代替单轮/单批增量；每批 `commit_batch` 前后另设批内前后基线 |
| **重放口径** | `Gateway::supervise_probes` 写缓存（`crates/daemon-server/src/gateway.rs:L1105-L1122`）→ 同会话同 `requestId` 重放命中缓存 | 缓存命中不入 `ProbeQueue`，`Δlease == 0`、`Δbatches == 0`、`Δmapping == 0`、`Δtransport_sent == 0`、`Δpermits == 0`、外部流量 `Δ == 0` | 回执须与首次 `ProbeStart` 字节级一致（`replay_eq=true`），不可用重发新请求补漏 |

### 2. 是否改变原路径或时序？如何做到零改变？

- **不改变生产路径与时序判据**：拟议观测严格采用**被动只读记录**（无锁 `AtomicUsize`/`AtomicU64` 递增与 `fetch_max`，无额外 `Mutex`/channel 等待、无人工 `sleep`/`Barrier` 注入生产代码、不替换 `Http204Prober`、不改 `Scheduler::prepare_leased_batch`/`commit_leased_batch`/`finish_leased_round` 分支条件与 `Gateway::execute_probe` 锁释放/重取顺序，也不放宽任何超时阈值或 `STOP_TIMEOUT`）。
- **与外部验证隔离**：观测对象不通过 IPC 暴露给客户端，不改动 `crates/plugin-sdk/src/public_dto.rs` 公共契约与 `EventPayload`。

### 3. 异常判败规则（Fail-Closed）

| 异常类别 | 具体判定条件（任一命中即判败，不得忽略或补猜） |
|---|---|
| **缺数据** | 任一必采节点（`begin`/`prepare`/`commit_before`/`commit_after`/`finish`）快照缺失、事件/健康日志缺预期 `nodeId`、`CompletedProbeBatch` 返回条数 `< batch.len()` 或外部两路 `fwd_1`/`fwd_2` 任一未收满 `1` 次回传 |
| **重复** | 同轮内同一 `node_id` 跨批或批内重复出现；同 `lease_id` 出现重复 `batch_no`；重放请求触发了新的 `begin_probe_round` / 映射 / 实发 / 许可增量（任一 `> 0`） |
| **串批** | `commit_batch` 携带的 `batch_no`/`lease_id`/`host_generation`/`round_generation` 与最近一次 `prepare_next_batch` 不一致；未等上批 `commit_batch` 完成即出现下一次 `prepare_next_batch`；自动轮与手动轮重叠污染本轮窗口 |
| **超限** | 单批 `batch_ids().len() > min(concurrency, 16)`；内部 `permit_peak > min(batch.len(), concurrency)` 或 `transport_peak > min(batch.len(), concurrency)`；`commit_batch` 自身 `Δmapping != 0` 或 `Δtransport_sent != 0`；批次完成或轮次结束时 `active_permits != 0` 或 `transport_in_flight != 0`；总批次数 `!= nodes.len().div_ceil(concurrency)` |

## 四、逐项对照表（`2 节点、并发 16` 最小可观测样本）

| 观测项 | 已存在的证据 | 具体文件与函数 | 缺口 | 拟增测试范围 | 是否跨认领 | 通过条件 | 拒绝条件 |
|---|---|---|---|---|---|---|---|
| 轮次租约与宿主代次（`lease` / `host_generation`） | `HostAdapter` 透传 `begin_probe_round` 返回 `Option<u64>` 与 `probe_generation()`；外部仅有 `OperationChanged` | `crates/daemon-server/src/service.rs:L197-L206`；`crates/runtime-host/src/host.rs:L1489-L1491,L1503-L1549`；`crates/daemon-server/src/gateway.rs:L1185-L1221` | `service.rs` 现有首例直调 `run_local_with_options`，未包装 `HostAdapter` 记录 `lease`/`host_generation` | 在 `service.rs` `#[cfg(test)]` 增 `ObservingHostAdapter` 记录每次 `begin`/`prepare`/`commit`/`finish`/`abort` 的 `lease` 与 `host_generation` | 否（仅 `service.rs` 测试） | 手动首轮返回唯一 `Some(lease)`，`host_generation` 全程不变；重放无新 `lease` | 返回 `None`/错码；轮内 `host_generation` 漂移；重放分配新 `lease` |
| 调度器代次、自动轮号与批号（`round_generation` / `automatic_round` / `ticket.batch`） | `ProbeTicket` 与 `BatchIdentity` 内部维护全部字段 | `crates/engine-scheduler/src/scheduler.rs:L39-L44,L74-L99,L580-L635`；`crates/runtime-host/src/host.rs:L1570-L1595` | `ProbeTicket`/`BatchIdentity`/`ProbeReceipt` 全私有，`PreparedProbeBatch` 无元数据只读 getter | 在 `S`/`H` 暴露只读 `BatchMeta`（`PreparedProbeBatch::batch_meta()`），由 `service.rs` 测试记录 | **是**（跨 `H`、`S`，`H` 未交还） | `2/16` 首轮仅 `batch=1`（`automatic_round=None`），第 2 次 `prepare` 返 `None`，`round_generation` 稳定 | 缺 `batch_meta`、`batch` 跳号/重复、总批数 `!= 1`、串批或代次不一致 |
| 批内节点顺序（`batch_ids`） | `PreparedProbeBatch::batch_ids()` 已公开 | `crates/runtime-host/src/host.rs:L300-L302`；`crates/engine-scheduler/src/scheduler.rs:L580-L615` | 现有首例未包装 `prepare_next_batch`，未采 `batch_ids()` | `ObservingHostAdapter::prepare_next_batch` 采集 `batch.batch_ids()` 并与节点列表比对 | 否（仅 `service.rs` 测试） | `batch_ids()` 长度 `== 2`，含两目标节点且与预期序一致、无重复 | 缺节点、重复节点、顺序与预期不符或长度 `> 2` |
| 许可取得、释放与在途峰值（`BlockingTracker`） | `BlockingTracker::active_count()` 仅瞬时值；`run_tracked` 获取双许可 `(global, local)` | `crates/runtime-host/src/host.rs:L140-L216,L309-L352`；`crates/daemon-server/src/gateway.rs:L1208` | 无 `acquired`/`released`/`peak` 原子累计与只读 `stats()`；`run_tracked` 不可在 `service.rs` 包装拦截 | 在 `H` `BlockingTrackerInner` 增无锁 `acquired`/`released`/`peak` 与 `stats()`，于 `service.rs` 测试在 `prepare`/`commit`/`finish` 边界采样 | **是**（跨 `H`，`H` 未交还） | 单批 `Δacquired == 2`、`Δreleased == 2`、`1 <= peak <= 2`；`commit` 前与 `finish` 前 `active == 0` | `Δacquired != 2`、`Δreleased != Δacquired`、`peak == 0` 或 `peak > 2`、结束时 `active != 0` |
| 映射次数与 `confirmed_nodes`（含同序 `0` 映射与变序 `1` 映射） | 模拟路径有 `FakeCore.mappings`；真实路径无任何计数 | `crates/engine-scheduler/src/scheduler.rs:L457-L460,L592-L615`；`crates/plugin-xray/src/lib.rs:L1074-L1084,L917-L995` | `Scheduler.confirmed_nodes`/`core` 私有，`XrayCoreAdapter` 无映射计数 | 在 `S` 统计 `replace_probe_nodes` 真实调用次数 `mapping_calls` 并经 `H` 暴露只读快照；测试分测同序首批（`Δ=0`）与变序对照（`Δ=1`） | **是**（跨 `H`、`S`，`H` 未交还） | 初始化后 `confirmed_nodes=[n1,n2]`；同序手动首批 `Δmapping == 0`；变序 `[n2,n1]` 对照 `Δmapping == 1` | 无法区分命中/重映射；同序首批误增映射或变序对照未触发映射 |
| 内部实发计数与传输峰值（`Http204Prober`） | 外部有 `Loopback204Server`（`t_204=2, peak=1`）与两路 `fwd_1`/`fwd_2`（`rt=1,1`） | `crates/engine-scheduler/src/probe.rs:L60-L79`；`crates/runtime-host/src/recovery.rs:L214`；`crates/runtime-host/src/host.rs:L1188`；`crates/daemon-server/src/service.rs:L1177-L1299,L2658-L2924` | `Http204Prober` 硬编码无计数；外部 `peak=1` 不能推导内部并发，且漏记未达上游的内部实发 | 在 `H` 以薄原子计数包装 `CountingProbeTransport<Http204Prober>` 记录 `sent`/`in_flight`/`peak` 并暴露只读快照，与外部双路计数交叉核验 | **是**（跨 `H`，`H` 未交还） | 单轮内部 `Δsent == 2`、`1 <= transport_peak <= 2`、结束后 `in_flight == 0` 且与外部 `t_204=2, p1_rt=1, p2_rt=1` 一致 | 内部 `Δsent != 2`、`transport_peak > 2`、`in_flight != 0` 或与外部两路不自洽 |
| `commit_batch` 前后增量（映射与实发均为 `0`） | 模拟路径 `host.rs:L8849-L8854` 有前后断言；真实路径无观测口 | `crates/daemon-server/src/gateway.rs:L1211`；`crates/runtime-host/src/host.rs:L1597-L1624`；`crates/engine-scheduler/src/scheduler.rs:L640-L692` | 缺 `mapping_calls` 与 `transport_sent` 读口，且 `CompletedProbeBatch.results` 私有 | `ObservingHostAdapter::commit_batch` 前/后双采 `H` 只读快照及外部计数，同时由 `H` 暴露 `CompletedProbeBatch::result_len()` | **是**（跨 `H`、`S`，`H` 未交还） | `commit_batch` 返回 `Ok(true)`，`result_len == 2`，前后内部 `Δmapping == 0`、`Δsent == 0` 且外部 `Δ == 0` | `commit_batch` 期间内部或外部新增映射/探测 `> 0`，或返回 `Ok(false)`/`Err` |
| 重放零增量与健康/操作闭环 | `80949b3` 外部闭环已签（`replay_eq=true, final_eq=true`, `OperationChanged`, `NodeHealthBatch`） | `crates/daemon-server/src/gateway.rs:L1105-L1122`；`crates/runtime-host/src/host.rs:L1428-L1468,L1726-L1789`；`crates/daemon-server/src/service.rs:L4022-L4234` | 未在重放前后同时核对内部 `lease`/`mapping`/`sent`/`permits` 增量 | 重放前后复用同一内部只读快照断言全项 `Δ == 0` | 依赖上述 `H`/`S` 只读口（跨认领） | 重放回执一致，内部 `Δlease/Δmapping/Δsent/Δpermits` 与外部流量增量全为 `0` | 重放触发新轮、映射、发包、许可或回执不一致 |

## 五、四项关键问题直接回答

1. **是否只改测试即可完成？**
   **不能。** 如第二节第 2 项所述，存在 B1（映射计数与 `confirmed_nodes`）、B2（`BlockingTracker` 累计/峰值许可）、B3（`Http204Prober` 内部实发/在途峰值）、B4（调度器轮次/批号与 `CompletedProbeBatch` 元数据）四项跨 `H`/`S` 硬阻断。仅改 `crates/daemon-server/src/service.rs` 测试无法对核心内部指标取证，强行用轮询或外部靶点峰值替代会失真并违背 Fail-Closed。
2. **真实路径与模拟路径如何区分？**
   - **模拟路径**（如 `crates/runtime-host/src/host.rs:L8762-L8876` `wired_host` / `wired_real_batches_votes_and_manual_deadline`、`crates/daemon-server/src/gateway.rs:L1788-L2304` `probe_tests`）：使用 `FakeCore`、`ProbeMeter`（内存 `sleep(4ms)` 模拟耗时与时钟）、占位 `WriterGuard`/内存后端，不启动真实 `xray.exe`、不走真实 SOCKS5h/HTTP204 与命名管道 IPC。
   - **真实路径**（`DaemonWithCore`）：经 `open_daemon` → `build_xray_host` 装配真实 `XrayCoreAdapter` + 固定校验 `xray.exe`/Geo + `Http204Prober` + `MonotonicClock` + 真实 `WriterGuard` + 真实命名管道 `LocalIpc` + `Gateway::with_ipc_confirmation` + `run_assembly_with_options(..., has_core = true)`，探针流量真实穿过 Xray 固定 16 槽 SOCKS5h 入站与两路回环转发桩抵达本机 204 靶点。提案中所有观测均挂在真实装配外围与只读计数器上，**严禁**在带核心样本中替换 `XrayCoreAdapter` 或 `Http204Prober`。
3. **如何做到不改变生产逻辑或时序判据？**
   - 仅增加只读元数据结构体与无锁 `AtomicUsize`/`AtomicU64` 计数器（`Relaxed`/`AcqRel`），不在生产热路径引入新锁、条件变量、异步 `await` 或人工延迟；
   - 不改动 `Scheduler` 分批切分（`take(concurrency.min(MAX_CONCURRENCY))`）、`confirmed_nodes` 缓存判断、`commit_leased_batch` 消费顺序、`Gateway::execute_probe` 锁粒度及 `STOP_TIMEOUT`/内部预算；
   - 测试侧仅通过 `ObservingHostAdapter` 在已有 `HostBackend` 方法边界做内存快照，不干预 `run_tracked` 并发调度与收尾时序。
4. **单一最小下一批（供 G 裁定，未经另批不实施）**：
   - **前提依赖**：需先由 G 裁定并由所有者明确放行对 `H`（`crates/runtime-host/src/host.rs`、`crates/runtime-host/src/recovery.rs`）与 `S`（`crates/engine-scheduler/src/scheduler.rs`）的极薄只读观测增量（或待 `H` 交还 / `B2` 落地后顺次实施）；**在获另批前严格停在纸面，不写任何产品或测试代码**。
   - **最小批次范围（单一目标：`2 节点、并发 16` 内部观测闭环）**：
     1. `S`（`crates/engine-scheduler/src/scheduler.rs`）：新增 `mapping_calls: u64`（仅在真实调用 `replace_probe_nodes` 时递增）与只读 `BatchMeta` / `probe_meta()`；
     2. `H`（`crates/runtime-host/src/host.rs`、`crates/runtime-host/src/recovery.rs`）：`BlockingTrackerInner` 增无锁 `acquired`/`released`/`peak` 与 `stats()`；`RuntimeHost` 以 `CountingProbeTransport<Http204Prober>` 包装真实 `Http204Prober` 并公开 `probe_telemetry_snapshot()`、`PreparedProbeBatch::batch_meta()`、`CompletedProbeBatch::result_len()`；不改 `X`（`plugin-xray`）、不改 `public_dto.rs`、不改 `gateway.rs` 生产逻辑；
     3. `D`（`crates/daemon-server/src/service.rs` 仅 `#[cfg(test)]`）：新增 1 项 Windows 默认忽略 `2 节点、并发 16` 内部观测样本（复用 `80949b3` 隔离资产校验与双路自然收尾基建），完整核验：① 初始化 `confirmed_nodes=[n1,n2]` 后同序手动首批 `Δmapping=0, Δsent=2, batches=1, Δpermits=2/2, permit_peak<=2, transport_peak<=2, commit_Δmapping=0, commit_Δsent=0`；② 变序 `[n2,n1]` 触发 `Δmapping=1` 对照；③ 原样重放全项 `Δ=0`。

## 六、保留与冻结口径

- **保留待验项**：矩阵其余四行（`17/16`、`33/16`、`17/3`、`2/1`）及自动/手动/Direct 赢家与期限、安全重试、带核心停启和事件溢出重同步、在途断连撤权、停机逐段、更新重放及统一门禁分别待验，不因 `2/16` 提案或 `80949b3` 外部闭环通过而外推。
- **既有签署与冻结状态**：沿用 Linux 写锁 P1 通过、Windows `154` 过 `2` 忽略原口径，不回填整库总数；`80949b3` 双路收尾新矩阵与双节点手动回环首例外部闭环已签不重跑；`H` 未交还，`B2` 草案，`06` 冻结。
