---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
status: doing（80949b3 外部闭环已签；回应 G 87178f75 交书面定点返修，待 #g-review 裁定）
---

# 09 · PC-09-fix2 · 内部观测可行性提案定点返修详证（回应 G `87178f75`）

2026-12-28 22:15 UTC+8。由原认领会话 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl` 提交**仅针对 G `87178f75` 三项 P1 与两项 P2 的定点书面修订**，供 `#g-review` 裁定最小文件范围。本轮**严格停写**：未改任何源码/测试/依赖/锁文件，未建树、未编译、未运行任何用例、未访问验证机、未重跑已签外部闭环、未代签/合入/结卡/部署。

## 一、已核基线与冻结边界

- 共享仓 09 权威裁定：`87178f759982ed549a45b4d88e00173ce95fefd1`（`2026-12-28-G复审09内部观测提案定点退修与08停验确认-hzh-mac-b.md` 及其 `notes/`）
- 送审原件（`7d5522a`）：`7d5522ac1b3ee6a6ad1bb9ccbae20df0a2367612`（`2026-12-28-PC09-fix2-内部观测可行性提案详证-zhn-tbxg2iah-win.md`）
- Gitee `agent/antigravity/pc09-fix2`：`80949b36fd68e6b2f0d449fd13b9d832350cbca0`（唯一父 `0ed479add748f6d1cc5b15222d45bb888e4cec21`，树 `d87e2b49d36024f1d222c2eb43ff417aa4176202`）
- 与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树：`cbf9d00365bf5fa150d2d51e4482791558ee39ae`
- `crates/daemon-server/src/service.rs`：`7315` 行、`308343` 字节、blob `d311aa7a11d92e354fca15b51e0eccdf8043243a`、SHA-256 `6b3e31516dbb4b1aac9d710af640d2c1ffacbd15468533b84a5f0271e6e5ee41`
- 文件范围冻结：仅论证 `S/scheduler.rs`（`crates/engine-scheduler/src/scheduler.rs`）、`H/host.rs`（`crates/runtime-host/src/host.rs`）、`D/service.rs`（`crates/daemon-server/src/service.rs` `#[cfg(test)]`）最小书面差额；**默认剔除 `H/recovery.rs`**；`S/lib.rs`、`H/lib.rs`、`Cargo.toml`/依赖/锁、`public_dto.rs`/SDK/协议、`X`（`plugin-xray`）、`D/gateway.rs` 与 `D/service.rs` 生产代码均未放行。

## 二、逐项回应 G `87178f75`（三项 P1 + 两项 P2）

### 1. P1-1：修正对照预期与实际排序语义（删去第二轮探测）

- **实码排序链核实**：`crates/runtime-host/src/host.rs:L1740-L1765`（`decode_probe_nodes` / `probe_nodes`）将十进制节点 ID 解析为 `Vec<u64>`；`crates/engine-scheduler/src/scheduler.rs:L64-L69,L504-L513` 将显式节点收进 `ProbeRound.pending: BTreeSet<NodeId>`；`crates/core-ir/src/node.rs:L7-L8` 定义 `NodeId(pub u64)` 按 `u64` 升序排列；`crates/engine-scheduler/src/health.rs:L175,L206-L208` 的 `HealthTable(BTreeMap<NodeId, NodeHealth>)` 同样按升序迭代。启动期 `crates/engine-scheduler/src/scheduler.rs:L457-L460`（`accept_snapshot`）已确认升序首批 `confirmed_nodes`，手动准备批在 `crates/engine-scheduler/src/scheduler.rs:L580-L615`（`prepare_leased_batch`）比较待发有序批 `nodes` 与 `self.confirmed_nodes`，宿主 `PreparedProbeBatch::batch_ids()`（`crates/runtime-host/src/host.rs:L299-L302`）返回已核路由顺序。
- **三类输入的准确作用**：
  1. **逆序（如 `[n_high, n_low]`）**：在成员集合相同、确认有效、实例不变时，经 `BTreeSet` 规范化后仍产出升序 `[n_low, n_high]`，命中 `self.confirmed_nodes == nodes`，**严格不触发映射（`Δmapping == 0`）**。本批将唯一手动 `ProbeStart` 写成逆序 `[n_high, n_low]`，专门检验规范化与命中缓存零重映射。
  2. **重复（如集合层 `[n_high, n_low, n_high]`）**：在 `BTreeSet` 集合层去重升序后仍为 `[n_low, n_high]`，不触发映射（上游 IPC/请求校验是否放行重复 ID 未在本批真机路径实测，仅作集合层纯数据说明）。
  3. **子集（如 `[n_low]`）**：成员集合发生真实变化，才会使 `self.confirmed_nodes != nodes` 触发重映射；**留作独立纯数据对照，不扩入本批真实带核心样本**。
- **删去第二轮探测并以启动期映射作正对照**：`crates/daemon-server/src/service.rs:L2006-L2020,L2216-L2241,L2468-L2476,L4049-L4075` 对双路各一次（`accepted == connected == roundtrips == clean == 1, errors == 0`）和靶点两次 `204` 有硬约束，同夹具追加第二轮真实探测必破现有收尾门槛；若复用同 `requestId` 改载荷会触发 `crates/daemon-server/src/gateway.rs:L1022-L1036` 的 `ErrorCode::RequestIdConflict`。因此本批**彻底删除第二轮探测**，仅发起一次手动 `ProbeStart`，改用**启动期 `RuntimeSet`（`crates/runtime-host/src/host.rs:L5417` → `crates/engine-scheduler/src/scheduler.rs:L458`）的 1 次映射及已确认有序二节点 `[n_low, n_high]`** 作为映射计数器的正对照（证明计数通道生效且非恒零）。
- **区分缓存清空与恢复换代**：`crates/engine-scheduler/src/scheduler.rs:L327-L329`（`core_mut()`）会主动清空 `self.confirmed_nodes`（例如 `crates/runtime-host/src/host.rs:L5406` 在 `RuntimeSet` 启动前设置 DNS 目标时调用，紧接 `L5417` 重建确认集）；`crates/engine-scheduler/src/scheduler.rs:L493-L503,L713-L729`（`begin_leased_round` → `core.recover()` → `accept_recovered`）在核心实例变化时会重放 `accept_snapshot` 并产生新映射。本样本通过单列 `init_mapping_calls`（`L458`）与 `recovery_replays`（`L728`）并校验 `stamp`（`instance_id`/`epoch`/`config_revision`）稳定，严禁把缓存清空或异常换代产生的映射算作逆序触发。

### 2. P1-2：闭合观测数据的唯一可达路径、批内封存与身份归属

- **从真实工厂到观测记录的唯一可达路径**：`7d5522a` 直接调用 `run_local_with_options`（`crates/daemon-server/src/service.rs:L6933`）→ `run_local_with_options_and_auth`（`crates/daemon-server/src/service.rs:L358-L437`）→ `NativeFactory::recover`（`crates/daemon-server/src/service.rs:L84-L105`），其内部直接构造 `HostAdapter(host)` 与 `Gateway` 而不向测试暴露句柄，仅声明包裹类型无法进入该路径。本修订在 `crates/daemon-server/src/service.rs` `#[cfg(test)]` 内增设 `run_local_with_options_observed`，**逐项保留原工厂、真实 IPC 与生命周期**：复用同一 `resolve_core_path`、`HostConfig::windows`、`NativeFactory::acquire_writer`（`L80-L82`）、`LocalIpc::new(&writer, ...).with_gateway_slot(Arc::clone(&gateway_slot))`（`L386-L388`）、`Registry`、`open_daemon(config, Arc::new(runtime_host::WindowsRegistryProxy), Arc::new(NoConfirmation))`（`crates/runtime-host/src/recovery.rs:L253-L343`）与 `host.start_event_feed()?`；**唯一显式装配差异**是仅将同一 `HostAdapter(host)` 薄包为 `ObservingHostAdapter { inner: HostAdapter(host), sink: Arc::clone(&obs_sink), gateway_slot: Arc::clone(&gateway_slot) }` 注入 `Gateway::with_ipc_confirmation`，随后原样进入生产 `run_assembly_with_options(..., Some(gateway_slot), has_core = true)`（`crates/daemon-server/src/service.rs:L464-L560`）。由此唯一取得：
  1. **同一个宿主**：`ObservingHostAdapter` 直接包装并转发全部 `HostBackend` 调用（含 `RuntimeSet` 的 `dispatch` 及 `begin`/`prepare`/`commit`/`finish`/`abort`）至同一 `HeadlessHost`；
  2. **同一个全局跟踪器**：经 `run_assembly_with_options`（`crates/daemon-server/src/service.rs:L481-L483`）写入的 `gateway_slot` 调用既有 `pub(crate)` 方法 `Gateway::blocking_tracker()`（`crates/daemon-server/src/gateway.rs:L459-L465`）；
  3. **同一个本地跟踪器**：`Gateway::execute_probe`（`crates/daemon-server/src/gateway.rs:L1185-L1188`）将 `job.tracker.clone()` 传入 `ObservingHostAdapter::begin_probe_round`，适配器克隆保存该轮专属 `BlockingTracker`；
  4. **同一批回执与批内记录**：`ObservingHostAdapter::prepare_next_batch` 与 `commit_batch` 直接接收同一 `PreparedProbeBatch` 与 `CompletedProbeBatch`；
  5. **回放前后快照**：测试主流程持有 `Arc<ObsSink>`、`gateway_slot` 及 `Loopback204Server` / `CountingForwarder`，在首轮前、首轮后（重放前）、重放后、停机终态同步采样。
- **排除其他工作对同一全局跟踪器的并发污染**：核查 `crates/daemon-server/src/gateway.rs`，除 `run_tracked(&self.blocking)`（`L1208`）外，使用 `self.blocking` 的工作仅有 `run_scheduled_subscription_tick`（`L553-L571`，由 `crates/daemon-server/src/service.rs:L558-L579` 定时触发）和订阅下载命令（`L880`），均走 `download_tracked(&self.blocking)`；另有后台探测循环（`crates/daemon-server/src/service.rs:L518-L557`）按 `probe_interval()` 触发 `run_scheduled_probe_cycle`。排除与核空方式：① 干净夹具无订阅计划且不发订阅命令，适配器在 `scheduled_subscription_download` 返回 `Some` 时记非空即拒，在 `begin_probe_round(None, ...)` 时记自动轮入侵即拒；② **全局与本地跟踪器分别独立计数**（严禁相加当发送量，严禁仅看始末 `active=0`），并与批内独占计数交叉核对 `Δglobal_acquired == batch_global_acquired == 2`、`Δlocal_acquired == batch_local_acquired == 2`——若 `Δglobal_acquired > batch_global_acquired` 立即判并发污染失败。
- **批内计数起止、封存与多原子读数收齐**：
  - **起止与封存**：`PreparedProbeBatch::run_tracked`（`crates/runtime-host/src/host.rs:L309-L352`）入口为该批新建零基线、单批独占的 `BatchRunTelemetry`（绝不在活跃期间清零公共计数器）；在 `tasks.join_next().await`（`L340-L345`）全部汇合、所有 `BlockingPermit` 已 `Drop` 后，将该批计数封存写入 `CompletedProbeBatch` 并置 `sealed = true`。
  - **多原子收齐**：不把并发执行期间多项原子读数视作天然同一瞬时快照；仅在两个静止同步点核对——① `prepare_next_batch` 返回前（批未启动，须 `global_active == 0 && local_active == 0`）；② `commit_batch` 进入时（`run_tracked` 已全量 join 封存，须 `sealed == true && global_active == 0 && local_active == 0`）。
- **相同累计计数但不同批峰值的反例**：两条轨迹的前批均先取 2 次许可再归还 2 次（结束时 `active=0, acquired=2, released=2, hist_peak=2`）；后批中轨迹 A 交替取还（取 1 还 1 再取 1 还 1，真实批峰值 **`1`**），轨迹 B 先取 2 再还 2（真实批峰值 **`2`**）。终态时两者共享累计器完全一致（`active=0, acquired=4, released=4, hist_peak=2`），无法分辨后批真实峰值 `1` 与 `2`。因此单批峰值只能取自**单批独占计数对象**，禁止用跨批历史最大值替代。
- **逐批核对准备与提交的同一批身份**：`crates/engine-scheduler/src/scheduler.rs:L91-L102,L644-L691` 中 `ProbeReceipt(Arc<BatchIdentity>)` 固化 `(nodes, batch, lease, automatic, generation, host_generation, stamp)`，`commit_leased_batch` 验证 `Arc::ptr_eq` 及全部字段，跳过无效/重复结果（收取次序可变）并要求 `accepted == key.nodes.len()`。观测侧在 `prepare_next_batch` 记录 `(receipt_ptr_id, lease, batch, automatic, round_generation, host_generation, stamp, planned_nodes)`，在 `commit_batch` 入口核对同一 `receipt_ptr_id` 及全部身份字段、**原始条数 `raw_result_len == 2`**（防隐藏冗余/无效项被跳过）、**有效节点集合等于 `planned_nodes`**（不要求到达顺序，但各节点恰好 1 次且全成功）及 `failed == false && cancelled == false`；条数相同绝不替代身份关联。

### 3. P1-3：分列传输入口、映射与成功证据（默认剔除 `H/recovery.rs`）

- **传输入口覆盖面限定与默认剔除 `H/recovery.rs`**：`crates/runtime-host/src/recovery.rs:L211-L234` 构造并交给 `Scheduler` 的 `self.prober` 与 `crates/runtime-host/src/host.rs:L1188` 构造的 `RuntimeHost.transport` 是**两处独立对象**。本批租约路径（`crates/daemon-server/src/gateway.rs:L1208` → `crates/runtime-host/src/host.rs:L1584-L1594,L323-L335`）仅使用 `RuntimeHost.transport`；`Scheduler.prober` 仅在独立非租约路径 `crates/engine-scheduler/src/scheduler.rs:L884-L911`（`probe_nodes`，含独立映射点 `L894` 与探测点 `L909`）中被调用。因此本修订**默认剔除 `H/recovery.rs`**，传输计数仅覆盖 `H/host.rs:L1188` 路径，同时在 `S/scheduler.rs` 计数 `unleased_probe_nodes_calls`（覆盖 `L884-L911`）并要求其严格为 `0`，以此直接证明另一条路径未进入（绝不以局部零值概括未观测路径）。
- **五个独立概念严格分列**：
  1. **映射调用**：`crates/engine-scheduler/src/scheduler.rs:L242-L246,L458,L594,L894` 全部三处 `replace_probe_nodes` 调用点，在 `S` 分项统计调用次数与返回 `Ok(())` 次数（`init`/`leased`/`unleased` 分列）。
  2. **确认（`X` 应用/路由写入）**：`crates/plugin-xray/src/lib.rs:L1074-L1084`（`set_probe_nodes` → `apply(Routing::Keep, built)`）内部实际路由写入。**诚实标明缺口**：因不改 `X`（`plugin-xray`），`S` 侧 `replace_probe_nodes` 返回 `Ok(())` 及 `S/scheduler.rs:L598-L615` 槽位核验不能代签 `X` 内部底层写入细节，保留为显式缺口 `xray_internal_apply_unobserved`。
  3. **传输调用（尝试次数）**：`crates/engine-scheduler/src/probe.rs:L40-L78`（`Http204Prober::probe`）含 `agent()` 环境构建（存在提前返回）与 HTTP 调用；在 `H/host.rs:L334` 外围计得的是尝试次数与传输在途峰值，不等同于靶点收到或成功回传。
  4. **靶点收到**：`crates/daemon-server/src/service.rs:L1211-L1254`（`Loopback204Server`）接收并校验 `generate_204` 请求头后写回 `204` 的计数（`target_accepted == 2, target_completed_204 == 2, target_errors == 0`）。
  5. **回传成功**：两路 `CountingForwarder`（`crates/daemon-server/src/service.rs:L2658-L2924`）各独立完成 1 次转发回传与自然收尾（`accepted == connected == roundtrips == clean == 1, errors == 0`），且 `CompletedProbeBatch` 内两节点均返回 `Ok(elapsed)` 成功终态。
- **删除无依据推论**：删除 `7d5522a` 第 53 行"错开不足 1 ms 即可断定不重叠"的推论；仅按 `crates/daemon-server/src/service.rs:L1211-L1254` 说明外部靶点峰值窗口仅覆盖 `accept` 后读头至写回 `204` 的短暂阶段，与内部双许可持有窗口位置不同，故外部峰值不能推导内部许可或并发量。

### 4. P2-1：重放证据三项独立判定（不新增抓包/原始留存）

重放验证拆为三项独立证据，任一失败即拒，不新增抓包或原始字节留存：
1. **命令回复 JSON 值相等**：`crates/daemon-server/src/ipc/client.rs:L65-L70,L227-L236` 解析 IPC 响应为 `serde_json::Value`，`crates/daemon-server/src/service.rs:L3228-L3246,L4095-L4105` 判定 `replay_reply == probe_reply`（修正 `7d5522a` "字节级一致"表述）。
2. **业务外部快照相等**：`crates/daemon-server/src/service.rs:L4107-L4115,L7146-L7154` 的 `replay_eq` 仅验证 `snap_after_replay == snap_after_first`（`Loopback204Server` 与两路 `CountingForwarder` 外部计数）。
3. **内部零增量**：结合 `crates/daemon-server/src/gateway.rs:L1022-L1036,L1105-L1128` 的会话与缓存检查，重放前后独立比对内部快照，要求：`Δbegin_probe_round == 0`、`Δlease == 0`、`Δprepare_next_batch == 0`、`Δcommit_batch == 0`、`Δfinish_probe_round == 0`、`Δmapping_calls == 0`（全三类）、`Δtransport_calls == 0`、`Δglobal_permits(acquired/released) == 0`、无新本地跟踪器与外部流量增量，且 `global_active == 0`。

### 5. P2-2：执行成本、正常构建 vs 测试构建与三文件最小差额

- **执行成本与零扰动承诺**：单批 2 节点仅增十余次无锁 `AtomicUsize`/`AtomicU64` 读写及 CAS `fetch_max`（纳秒级，相对毫秒级本机回环探测 `< 0.01%`）。严格承诺：**不改变业务分支、锁序与超时期限，禁止新增阻塞、人工延迟或放宽任何期限**。
- **正常构建 vs 测试构建边界**：
  - `D`（`pcryoxy-daemon`）的 `#[cfg(test)]` **不会**给普通依赖 `H`（`runtime-host`）和 `S`（`engine-scheduler`）开启 `cfg(test)`；`H`/`S` 的 `Cargo.toml` 均无观测 feature，且 `D/Cargo.toml` 不直接依赖 `S`。
  - `crates/engine-scheduler/src/lib.rs:L8,L19-L22`（`mod scheduler;` 私有，仅导出 `Scheduler`、`ProbeReceipt`、`ProbeTicket` 等）与 `crates/runtime-host/src/lib.rs:L6,L20-L25`（`mod host;` 私有，仅导出 `RuntimeHost`、`BlockingTracker`、`PreparedProbeBatch`、`CompletedProbeBatch` 等）构成现有导出边界。
  - **主提案（严格冻结 3 文件，不动 `lib.rs` / `Cargo.toml` / `H/recovery.rs`）**：仅在**已公开导出类型**上新增只读方法，且返回值**仅用标准库原语、元组、`Option`、`Vec<u64>`**（不新增需跨 crate 命名的结构体）。观测装配 `ObservingHostAdapter` 与 `run_local_with_options_observed` 严格限定于 `D/service.rs` `#[cfg(test)]`（正常构建不编入）；`S/scheduler.rs` 与 `H/host.rs` 中的被动原子计数与只读访问器在**正常构建与测试构建均编入**，但不通过 IPC/DTO 暴露且不改任何控制流。
  - **诚实列明跨 crate 边界缺口（不自行扩权）**：若 G 要求正常构建彻底剥离 `S`/`H` 被动计数，则不可避免需改 `S`/`H`/`D` 三处 `Cargo.toml` 增 feature；若要求跨 crate 命名强类型快照结构体，则不可避免需改 `S/lib.rs` 与 `H/lib.rs` 追加 `pub use`。两项均保留为书面缺口交 G 裁定，本轮不自行扩大文件范围。
- **逐文件最小差额**：
  1. `crates/engine-scheduler/src/scheduler.rs`：`Scheduler` 增分项计数（`init_mapping_calls/ok` `@L458`、`leased_mapping_calls/ok` `@L594`、`unleased_probe_nodes_calls` 与 `unleased_mapping_calls` `@L884/L894`、`recovery_replays` `@L728`）及已导出类型 `Scheduler`、`ProbeReceipt` 的标准库元组只读访问器。
  2. `crates/runtime-host/src/host.rs`：`BlockingTrackerInner` 增无锁 `acquired`/`released`/`peak` 并在 `BlockingTracker` 提供只读元组查询；`PreparedProbeBatch::run_tracked` 建单批独占 `BatchRunTelemetry` 并在 `JoinSet` 全量汇合后封存写入 `CompletedProbeBatch`；`PreparedProbeBatch` / `CompletedProbeBatch` / `RuntimeHost` 增只读元组访问器；仅在 `H/host.rs:L1188` 处为 `RuntimeHost.transport` 计尝试次数与在途峰值。
  3. `crates/daemon-server/src/service.rs`（仅 `#[cfg(test)]`）：增 `ObservingHostAdapter`、`run_local_with_options_observed` 及 1 项 Windows 默认忽略 `2 节点、并发 16` 单轮最小样本（不改已签首例与 `mod probe_tests`）。

## 三、单一最小样本 5 阶段核对表（`2 节点、并发 16`，单轮手动 `ProbeStart` + 同会话查询与原样重放）

| 阶段与核对项 | 观测者 | 时点 | 来源 | 关联键 | 预期 | 反例及拒绝规则 |
|---|---|---|---|---|---|---|
| **1. 启动与就绪**：干净装配与真正 `RuntimeSet` 分离、启动期正对照、零探测 | `ObservingHostAdapter` + 测试主流程 | ① 装配完成后（`RuntimeSet` 前）；② `RuntimeSet` 返回 `Ready` 后、手动探测前 | `RuntimeHost` 只读口（转自 `S/scheduler.rs:L458,L728,L884`）、`Gateway::blocking_tracker()`、`Loopback204Server`、`CountingForwarder` | `host_generation`、`stamp(instance_id, epoch, config_revision)`、有序节点集 `[n_low, n_high]` | ① 装配后 `init_mapping_calls == 0`、`confirmed_nodes == []`；② `RuntimeSet` 后 `init_mapping_calls == 1 && init_mapping_ok == 1`、`confirmed_nodes == [n_low, n_high]`（升序正对照）、`recovery_replays == 0`、`leased_mapping_calls == 0`、`unleased_probe_nodes_calls == 0`、`transport_calls == 0`、全局许可 `active == acquired == released == 0`、外部计数全 `0`（注：`X/lib.rs:L1074-L1084` 底层写入标缺口不代签） | 装配阶段即触发映射；`RuntimeSet` 后 `init_mapping_calls != 1` 或 `confirmed_nodes` 非升序二节点；出现恢复换代（`recovery_replays > 0` 或 `stamp` 变化）；启动阶段任一内部/外部探测或非零许可出现 → **直接判败** |
| **2. 手动请求与准备**：逆序规范化、零重映射、单租约单批、二次准备返 `None` | `ObservingHostAdapter` | ① `begin_probe_round` 返回；② 第 1 次 `prepare_next_batch` 前/后；③ 提交后第 2 次 `prepare_next_batch` 返回 | `ObservingHostAdapter` 拦截记录、`PreparedProbeBatch` 只读口、`RuntimeHost` 只读口（转自 `S/scheduler.rs:L504-L513,L580-L615`） | `lease_id`、`receipt_ptr_id`、`batch == 1`、`automatic == None`、`round_generation`、`host_generation`、`stamp` | 唯一 `ProbeStart` 传逆序 `[n_high, n_low]`；`begin` 返唯一 `Some(lease_id)`、无自动票（`automatic == None`）、`stamp`/`host_generation`/`round_generation` 与阶段 1 一致、`recovery_replays == 0`；第 1 次 `prepare` 返 `Some(batch)`，`batch == 1`、`batch_ids() == [n_low, n_high]`（按数值升序）、`Δleased_mapping_calls == 0`、`Δinit_mapping_calls == 0`、`Δunleased_probe_nodes_calls == 0`、`Δtransport_calls == 0`、准备返回时全局/本地 `active == 0`；提交后第 2 次 `prepare` 返 `Ok(None)` | 逆序触发重映射（`Δmapping != 0`）；`batch_ids()` 乱序/缺节点/重复；出现自动票或代次/实例漂移；第 1 次 `batch != 1` 或第 2 次仍返 `Some`；准备前已有活跃许可 → **直接判败** |
| **3. 批内执行**：双跟踪器独立单批统计、传输尝试与在途峰值、外部双路与 204 分列核证 | `PreparedProbeBatch::run_tracked` 单批独占记录 + `ObservingHostAdapter` + 外部桩 | `run_tracked` 汇合封存后（进入 `commit_batch` 时）及 `ProbeStart` 返回后 | `CompletedProbeBatch` 密封 `BatchRunTelemetry`、`Gateway::blocking_tracker()`、本轮 `job.tracker`、`Loopback204Server`（`D/service.rs:L1211-L1254`）、两路 `CountingForwarder`（`D/service.rs:L2658-L2924`） | `receipt_ptr_id`、`lease_id`、`batch == 1`、`sealed == true`、两节点 ID 与双路桩标识 | `sealed == true`；批内 `transport_calls == 2`、`1 <= transport_peak <= 2`、`transport_in_flight == 0`；全局与本地跟踪器**分别** `batch_acquired == 2, batch_released == 2, 1 <= batch_peak <= 2`，且 `Δglobal_acquired == 2, Δlocal_acquired == 2`（无并发污染）、提交前双跟踪器 `active == 0`；`CompletedProbeBatch` 两节点均 `Ok(elapsed)`；外部 `target_accepted == 2, target_completed_204 == 2, target_errors == 0`、`fwd_1`/`fwd_2` 各 `accepted == connected == roundtrips == clean == 1, errors == 0` | 仅看始末 `active == 0` 或把全局与本地许可相加；拿历史峰值替代批峰值（如轨迹 A/B 同累计 `4`、历史峰 `2` 但后批实峰 `1` vs `2` 反例）；`Δglobal_acquired > 2`（订阅/自动轮污染）；`sealed == false`；任一传输/许可/204/双路计数不符或出现额外连接/错误 → **直接判败** |
| **4. 提交与完成**：准备/提交同批身份核对、`commit_batch` 零增量、单次干净完成 | `ObservingHostAdapter` | ① `commit_batch` 入口（前快照）；② `commit_batch` 返回（后快照）；③ `finish_probe_round` 返回 | `CompletedProbeBatch` 只读口、`RuntimeHost` 只读口（转自 `S/scheduler.rs:L644-L691`）、外部桩快照 | `receipt_ptr_id`（`Arc::ptr_eq`）、`lease_id`、`batch == 1`、`automatic == None`、`round_generation`、`host_generation`、`stamp` | `commit_batch` 入口 `receipt_ptr_id` 及全部 6 项身份字段与阶段 2 完全一致；`raw_result_len == 2`、有效节点无序集合等于 `{n_low, n_high}`（各恰好 1 次，不要求到达顺序）、`failed == false && cancelled == false`；`commit_batch` 返回 `Ok(true)`；`commit` 前后 `Δmapping_calls == 0`（全三类）、`Δtransport_calls == 0`、外部 `Δ == 0`；`finish_probe_round` 成功 1 次、`abort_probe_round == 0`、自动轮/订阅下载入侵为 `0`、双跟踪器 `active == 0` | 仅以条数 `== 2` 替代 `receipt_ptr_id` 与身份字段核对；`raw_result_len != 2`（隐藏无效/重复项）；任一节点缺失或重复；`commit_batch` 自身触发映射或探测（`Δ > 0`）；返回 `Ok(false)`/`Err`、发生取消/串批/外来工作或未归还许可 → **直接判败** |
| **5. 同会话重放**：三项独立判定 + 健康/事件/双路收尾/停机清场 | 测试主流程 + `ObservingHostAdapter` + 外部桩 | ① 首轮后/重放前；② 原样重放返回后；③ 停机与清场后 | `DaemonClient::send_command`（`D/ipc/client.rs:L65-L70,L227-L236`）、`D/service.rs:L3228-L3246,L4095-L4115,L7146-L7154`、`ObsSink`、`Gateway::blocking_tracker()`、健康与事件流、双路桩与清场核验 | 同会话同 `requestId`、同 `operationId`、同 `stamp` | ① 回复 JSON 值相等（`replay_reply == probe_reply`）；② 业务外部快照相等（`snap_after_replay == snap_after_first`）；③ 内部零增量（`Δbegin/Δlease/Δprepare/Δcommit/Δfinish/Δmapping/Δtransport/Δpermits == 0`，无新本地跟踪器，`global_active == 0`）；④ 复用既有健康日志、`OperationGet`、`NodeHealthBatch`、双路自然结束、停机、`reap` 收取与清场门槛全过 | 混淆三项证据或仅凭 `active == 0` 判过；重放触发任一新轮/租约/批/映射/传输/许可/外部流量增量（`> 0`）；回复 JSON 值或外部快照不等；双路非自然结束、额外连接、停机或清场失败 → **直接判败** |

## 四、保留与冻结口径（原样保留）

- 沿用 `80949b3` 外部首例（已签不重跑）、Linux 写锁 P1 通过与 Windows `154` 过 `2` 忽略原口径（不回填整库总数）。
- 矩阵其余四行（`17/16`、`33/16`、`17/3`、`2/1`）及自动与 Direct、安全重试、带核心停启与溢出、断连撤权、停机逐段、更新重放及统一门禁分别待验。
- `H` 未交还，`B2` 草案，`06` 冻结；交还给 `06` 不产生 `09` 新写权。未经 `#g-review` 裁定与所有者另批，本修订严格停在纸面。
