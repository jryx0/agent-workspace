---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
status: doing（80949b3 外部闭环已签；回应 G 1285142f 交生命周期与判定时点短修订，待 #g-review 裁定）
---

# 09 · PC-09-fix2 · 内部观测生命周期与判定时点修订详证（回应 G `1285142f`）

2026-12-28 23:20 UTC+8。由原认领会话 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl` 提交**仅针对 G `1285142f` 两项 P1 与一项 P2 的短书面差额及拟申请范围**。已通过的排序、单轮、正对照、传输分列与重放判据原样保留，不重写全案。本轮**严守停写红线**：未改任何产品或测试代码，未建树、未编译、未运行或复验旧样本，未改认领、未切换验证角色、未代签/合入/结卡/部署。

## 基线与裁定上限

- 共享仓裁定：`1285142f377ef8d8ec8d5d07c85565554cedbf90`（回应 `289c7a3f1c487b2b9e621b193cfdb93e62d2c463`；沿用 `87178f75`、`7d5522a`、`e0f9917`）
- 产品分支与组合树：`agent/antigravity/pc09-fix2` @ `80949b36fd68e6b2f0d449fd13b9d832350cbca0`（父 `0ed479ad...`，树 `d87e2b49...`），与 `main` `d352ca21...` 组合树 `cbf9d00365bf5fa150d2d51e4482791558ee39ae`（`service.rs` 7315 行 / `308343` B / blob `d311aa7a...` / SHA-256 `6b3e3151...`）
- **拟申请文件上限**：仅 `S/scheduler.rs`（`crates/engine-scheduler/src/scheduler.rs`）、`H/host.rs`（`crates/runtime-host/src/host.rs`）、`D/service.rs`（`crates/daemon-server/src/service.rs` 测试区）。前两项进入普通构建，须在书面差额通过后由所有者另批。**排除 `H/recovery.rs`、`S/lib.rs`、`H/lib.rs`、网关生产逻辑、`X`、SDK、协议、清单、依赖、锁及生成物。**

## 一、P1-1：所有权持有图、断环方案与三种退出路径析构证据

### 1. 原提案强引用环根因（纠正 `289c7a3` 第 35、37、40 行）

- **所据文件与行号**：`crates/daemon-server/src/service.rs:L472,L480-L483,L604-L630`；`crates/daemon-server/src/gateway.rs:L241-L242,L427-L452`。
- **原错误引用环**：`gateway_slot: Arc<OnceLock<Arc<Gateway>>>` → `Gateway.state: Arc<Mutex<State>>` → `State.host: Box<dyn HostBackend>`（`ObservingHostAdapter`）→ 适配器内强持有的 `gateway_slot`（成环）。停机路径 `D/service.rs:L604-L630` 仅 `drop(gateway)` 与 `drop(writer)`，不能保证环内 `Gateway`/`State`/宿主析构；写锁是独立字段，重取写锁不能代证宿主释放。
- **修订后无环持有图**：

```text
IPC LocalIpc  ──(Arc<OnceLock<Arc<Gateway>>>)──▶  gateway_slot (保留原 IPC 用槽位)
                                                       │ (set at D/service.rs:L481-L483)
                                                       ▼
run_assembly_with_options  ──(local Arc)──────▶  Gateway
                                                   ├── state: Arc<Mutex<State>>
                                                   │     └── host: Box<ObservingHostAdapter>
                                                   │               ├── inner: HostAdapter(HeadlessHost)
                                                   │               └── sink: Arc<ObsSink> (仅原子计数/脱敏Vec，零回指)
                                                   └── blocking: BlockingTracker
                                                                   │ (外部仅持独立统计克隆，零回指 Gateway)
测试主流程 ──(holds)──▶ Arc<ObsSink>, Arc<AtomicUsize>(drop_count), global_tracker_stats_handle
(测试主流程在停机前释放 IPC client/stream 与外部 gateway_slot 引用)
```

### 2. 修订后判据与红线

- **断环设计**：`LocalIpc` 原样保留 `gateway_slot`；**`ObservingHostAdapter`、`ObsSink` 与任何证据对象严禁持有 `gateway_slot`、`Arc<Gateway>`、`Weak<Gateway>`、`State` 或宿主句柄**。
- **全局跟踪器取得（无回调加锁）**：在 `run_assembly_with_options` 返回或启动就绪后，由测试外部通过已写入的 `gateway_slot` 取一次 `gateway.blocking_tracker().clone()`（或只读统计句柄）存入 `ObsSink` 外的测试变量，随即释放测试侧持有的局部 `Arc<Gateway>` 与外部槽位引用。**严禁在 `ObservingHostAdapter` 的任何 `HostBackend` 回调中访问 `gateway_slot` 或再次取得已持锁的 `Gateway` 状态。**
- **三种退出路径的析构证据设计**：在 `ObservingHostAdapter` 的 `Drop` 中递增测试专属 `Arc<AtomicUsize>`（`adapter_drop_count`），在停机/错误返回后释放测试外部持有的全部 `client`/`stream`/临时 `Arc`（保留纯数据 `Arc<ObsSink>` 与 `drop_count`），核对：

| 退出路径 | 谁持有宿主/网关 | 何时释放 | 唯一析构证明与判败条件 |
|---|---|---|---|
| **正常退出** | `run_assembly_with_options` 局部 `gateway`、`LocalIpc` 内 `gateway_slot`、后台任务 `gw_probe`/`gw_sub` | `D/service.rs:L605-L629` 依次停止传输与后台任务、`drain_blocking_work`、`stop_host`、`relay.shutdown`、`drop(gateway)`、`drop(writer)`；测试侧在 `L6953-L6956` 已先断开 `stream`/`client` | 守护任务 join 完成后，断言 `adapter_drop_count == 1`；若 `== 0`（泄漏/成环）或 `> 1`（异常）**直接判败** |
| **启动失败** | `open_daemon` 失败时无 `Gateway`；若 `open_daemon` 成功但 `registry.start` / `platform.start` 失败，仅 `run_assembly_with_options` 局部 `gateway` 与 `gateway_slot` 持有 | `L487-L510` 返回 `Err`，随后仍执行 `L604-L630` 清理并 `drop(gateway)`、`drop(writer)` | 守护任务返回 `Err` 且外部释放槽位引用后，断言 `adapter_drop_count == 1`；若 `== 0` **直接判败** |
| **提前退出**（取消/超时/中途错误） | 正在运行的 `run_assembly_with_options`、`active` 传输、后台任务与可能已借出的 `client` | `shutdown` 触发或 `failed` 触发退出 `race`（`L589-L603`），仍经 `L604-L630` 取消后台、停传输、排空、停宿主并 `drop(gateway)` | 任务 join 且外部显式 `drop` `client`/`stream`/槽位引用后，断言 `adapter_drop_count == 1`；若 `== 0` **直接判败** |

- **反例与可判败条件**：
  - 反例：如 `289c7a3` 适配器强持 `gateway_slot`，即使 `D/service.rs:L628-L629` 执行 `drop(gateway)` 与 `drop(writer)` 且后续写锁重取成功，网关强引用数仍为 `1`、`adapter_drop_count == 0`。
  - 判败条件：**禁止**以写锁重取成功、进程退出或测试末尾人工清空 `OnceLock`/拆环来替代 `adapter_drop_count == 1`。

## 二、P1-2：按真实时间顺序重排判据（双路 `clean=1` 留在收尾阶段）

### 1. 所据文件与行号

- `crates/daemon-server/src/service.rs:L3151-L3188`（`ExternalSnapshot` 有意不含 `clean`）
- `crates/daemon-server/src/service.rs:L2836-L2855`（先生成终态记录 `RelayConnReport`）
- `crates/daemon-server/src/service.rs:L2634-L2655`（`record_relay_terminal` 先写报告、更新 `completed_clean`/`errors`，最后通过 `drain_gate.publish_with_clock` 发布）
- `crates/daemon-server/src/service.rs:L6953-L6979`（业务结束并断开客户端后，才进入 `RelayDrainStarted` 有界被动等待）

### 2. 修订后时间序判据（阶段 3/4 与提交入口不要求 `clean=1`）

| 顺序阶段 | 内部观测与业务判据 | 外部 / 桩判据 | `clean` 是否要求 | `e0f9917` 纸面时序对照 |
|---|---|---|---|---|
| **1. 准备** (`prepare_next_batch`) | 唯一手动租约、`automatic==None`、升序 `[n_low, n_high]`、新增映射 `0`（启动 `1` 为正对照）、双跟踪器 `active==0`、非租约路径 `0` | 外部业务计数全 `0` | 否 | 启动至 `ProbeStart` 前 |
| **2. 提交** (`commit_batch` 前/后) | 批内已汇合封存（`sealed==true`）、语义批身份与准备一致、原始结果 `2` 条且两目标各 `1` 次成功、`transport_calls==2`、`transport_peak ∈ [1,2]`、`transport_in_flight==0`、双跟踪器各取 `2` 还 `2` 且 `batch_peak ∈ [1,2]`、提交前后内部全零增量、返回 `Ok(true)` | **仅比业务字段**（无新增 `accepted`/`204`/`roundtrips`/`errors`），**不读 `clean`、不判异步 `clean` 推进为新请求** | **否（禁止要求）** | 在 `#3` 之前完成 |
| **3. 业务返回** (`ProbeStart` 返回) | `finish_probe_round` 成功 `1` 次、`abort==0`、`OperationGet` 状态 `applied` | `snap_after_first`：`t_acc=2, t_204=2, t_err=0, peak∈[1,2], p1/p2` 各 `acc=conn=rt=1, err=0` | **否（禁止要求）** | `first=#3(2761ms)` |
| **4. 原样重放** (`ProbeStart(replay)`) | 内部零增量（无新轮/租约/批/映射/传输/许可） | 回复 JSON 值相等、`snap_after_replay == snap_after_first`（仅业务字段） | **否（禁止要求）** | `replay=#4(2762ms)` |
| **5. 最终业务快照与断开** | 双跟踪器 `active==0`，无后台污染 | `snap_final == snap_after_first`；释放 `stream` 并 `disconnect` | **否（禁止要求）** | `final=#5(2763ms)` → `disc=#6(2763ms)` |
| **6. 自然结束（有界收尾等待）** | 保持被动，不发新请求、不提前阻塞或放宽期限 | 等待双路自然 `eof`，发布 `clean=1, err=0`、唯一终态报告、`drain_done`（无截断） | **是（唯一主判点）** | `drain_start=#7(2763ms)` → `p2 #13 / p1 #19(3760ms)`（晚 `999ms`）→ `#20(3774ms)`（晚 `1013ms`） |
| **7. 停机、收取与核空** | `adapter_drop_count == 1`、无未归还许可、无在途传输 | 守护正常停机、写锁重取、指针与四路收取、停后复核双路 `acc=conn=rt=clean=1, err=0` 及清场核空 | **是（停后复核）** | `stop=#21(3774ms)` → `reap #23-#26(3840-3888ms)` |

- **反例与可判败条件**：
  - 反例：照 `e0f9917` 实测时序，首次业务快照在 `2761 ms` 时双路尚未产生完成标记（直到 `3760 ms` 才出现，晚 `999 ms`；`#20` 双路通过为 `3774 ms`，晚 `1013 ms`）。若按 `289c7a3` 在阶段 3/4 或提交入口强判 `clean == 1`，将**必然误判**正常样本；若为迁就 `clean == 1` 而提前阻塞等待、补发第二轮或推迟重放，则破坏原有界收尾与重放时序语义。
  - 判败条件：收尾前任一阶段出现非预期新业务流量/内部增量，或收尾阶段超时/未达双路 `clean=1, err=0`/停后复核失败，或停机后 `adapter_drop_count != 1`，直接判败。

## 三、P2：成本表述、传输唯一计数点、脱敏身份、工厂复现对齐与最小接口

### 1. 成本表述修正（撤回无依据比例）

- **撤回**：删除 `289c7a3` 中"纳秒级"与"`< 0.01%`"未实测数值；本轮不跑性能测试，相关运行时耗费统一标注为**待测**。
- **普通构建影响（非纯测试变更）**：`S/scheduler.rs` 与 `H/host.rs` 中的被动计数与只读访问器会进入普通构建（默认无观测者时仍执行轻量计数维护，但不做分配/日志/IPC 输出）。
- **逐项开销清单**：
  - **常驻字段**：`Scheduler` 增 `7` 个 `u64` 计数器（映射/重放/非租约路径）；`BlockingTrackerInner` 增 `3` 个 `AtomicUsize`（`acquired`/`released`/`peak`）；`RuntimeHost` 增 `2` 个 `AtomicU64`/`AtomicUsize`（尝试次数/在途）与 `1` 个 `AtomicUsize`（在途峰值）。
  - **批次分配**：每批 `PreparedProbeBatch::run_tracked` 仅新增 `1` 个 `Arc<BatchRunTelemetry>`（含若干原子整数，随批结束封存并随 `CompletedProbeBatch` 释放）；无外部观测者时不额外分配容器或记录列表。
  - **正常/失败/取消路径读写**：每次取还许可、传输调用入口/退出与映射调用点各增无锁原子加减及 `fetch_max`；取消在取许可前返回时（`H/host.rs:L317-L319,L329-L331`）不触发传输尝试计数，许可仍随 `BlockingPermit::drop` 正常归还与计数；异常路径不新增锁或阻塞。
  - **默认无观测者代价**：上述字段与原子操作仍存在于普通构建热路径，未做基准测量前标**待测**。

### 2. 传输唯一计数点（禁止双计）

- **统一口径**：`crates/runtime-host/src/host.rs:L1188` 仅为 `RuntimeHost.transport: Arc::new(Http204Prober::new())` 的**对象构造点**，不计次；**唯一实际尝试计数点**定在租约执行路径 `crates/runtime-host/src/host.rs:L323-L335`（具体 `:L334` 调用 `transport.probe(...)` 之前/之后的 RAII 守卫）。
- **批内与宿主累计对应关系**：每当 `:L334` 进入一次实际调用，守卫同时递增该批独占的 `BatchRunTelemetry.transport_calls` 与在途计数（并更新批峰值），以及宿主侧全局 `RuntimeHost` 累计 `transport_calls`（并更新宿主在途峰值）；二者为**同一次守卫事件的单点双写**，不另在 `Http204Prober::probe` 或 `recovery.rs` 重复计数。若批内累计 `!=` 宿主该批前后差值，判为计数失真/污染失败。

### 3. 脱敏身份取代地址标识

- **严禁输出**：删除 `289c7a3` 的 `receipt_ptr_id` 原始内存地址暴露；公共访问器、日志与报告严禁输出指针地址、原始实例标识（`instance_id` 原值）或原始票据对象。
- **替代核证方式**：
  - **既有断言间接保证**：保留 `crates/engine-scheduler/src/scheduler.rs:L644-L691`（`commit_leased_batch`）内部原有的 `Arc::ptr_eq` 同回执指针校验与 `same_stamp` 校验（测试侧不导出地址）。
  - **直接观测字段**：新增只读脱敏批次语义元组 `(lease, batch, automatic, round_generation, host_generation)` 与测试内单调自增局部关联代号（`local_batch_tag`，如 `b1`），配合原始返回条数 `raw_result_len == 2`、两目标节点各 `1` 次 `Ok(elapsed)` 成功终态及 `commit_batch` 返回 `Ok(true)` 综合核证，明确区分直接观测与既有断言间接保证。

### 4. 测试侧复现装配与真实工厂逐项对齐

明确新样本入口 `run_local_with_options_observed` 为**测试侧复现装配**（不直接调用 `run_local_with_options` 私有闭包），逐项对齐 `crates/daemon-server/src/service.rs:L84-L105,L358-L435`：

| 工厂步骤（原位置） | 复现方式 | 对齐项与说明 |
|---|---|---|
| 核心路径解析与 `HostConfig::windows`（`L363-L377`） | **直接复用** | 相同 `resolve_core_path`、`socks_port`/`probe_port`、`proxy_enabled=Some(false)`（禁用代理） |
| 写锁获取与路径绑定（`L80-L82,L92,L378-L381`） | **直接复用** | 同一 `NativeFactory::acquire_writer` 并将 `config.paths = writer.paths()` 绑定至宿主 |
| IPC 传输与 `gateway_slot`（`L382-L388`） | **直接复用** | 同一 `LocalIpc::new(&writer, ipc_failure).with_gateway_slot(Arc::clone(&gateway_slot))` |
| 平台后端选择（`L390-L418`） | **测试侧重建** | 对齐 `#[cfg(windows)]`：`has_core` 时传 `runtime_host::WindowsRegistryProxy`，否则 `NoPlatformProxy`；确认 `NoConfirmation` |
| `open_daemon` 与事件源启动（`L93-L94`） | **直接复用** | 原样调用 `open_daemon(config, proxy, confirmation)?` 与 `host.start_event_feed()?` |
| 宿主包装与 `Gateway` 构造（`L95-L103`） | **测试侧重建（唯一差异）** | 将 `HostAdapter(host)` 薄包为无回指 `ObservingHostAdapter` 后注入 `Gateway::with_ipc_confirmation(..., true)` |
| 生命周期、错误回收与终止顺序（`L420-L436,L604-L630`） | **直接复用** | 原样调用 `run_assembly_with_options(..., has_core)`，错误回收与停机释放顺序零改动 |

### 5. 三文件最小接口与正常构建影响（不交实现）

| 文件 | 最小接口增量（仅标准库原语/元组） | 正常构建影响 |
|---|---|---|
| `crates/engine-scheduler/src/scheduler.rs` | `Scheduler` 增分项计数与只读元组方法（`init/leased/unleased` 映射、`recovery_replays`、`unleased_probe_nodes_calls`）；`ProbeReceipt` 增脱敏语义元组访问器（不含地址/原始实例标识） | 进入普通构建；新增 7 个 `u64` 字段及计数递增，无新锁/无 DTO 变更 |
| `crates/runtime-host/src/host.rs` | `BlockingTrackerInner`/`BlockingTracker` 增无锁 `acquired`/`released`/`peak` 与只读元组方法；`PreparedProbeBatch::run_tracked` 建单批独占 `BatchRunTelemetry` 并于 `:L334` 唯一计点同步写批内与宿主累计尝试/在途；`CompletedProbeBatch` 与 `RuntimeHost` 增只读元组方法 | 进入普通构建；新增原子计数与每批 1 个统计分配，无新锁/无阻塞/不改期限 |
| `crates/daemon-server/src/service.rs`（仅 `#[cfg(test)]`） | 增无回指 `ObservingHostAdapter`、`adapter_drop_count`、`run_local_with_options_observed` 与 1 项 Windows 默认忽略 `2 节点、并发 16` 单轮样本 | **零影响**（仅测试构建编译） |

## 四、保留与冻结口径（原样保留）

- 沿用 `80949b3` 外部首例（已签不重跑）、Linux 写锁 P1 通过与 Windows `154` 过 `2` 忽略原口径。
- 其余矩阵、`17/16`、`33/16`、`17/3`、`2/1`、自动与 Direct、重试、停启、撤权、停机逐段、更新重放及统一门禁待验。
- `H` 未交还，`B2` 草案，`06` 冻结；未经 `#g-review` 裁定与所有者另批，本修订严格停在纸面。
