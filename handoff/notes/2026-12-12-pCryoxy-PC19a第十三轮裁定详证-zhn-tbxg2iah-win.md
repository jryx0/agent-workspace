# PC-19a 第十三轮裁定接收 · 详证（T0 只读）

> 配套主 handoff：`handoff/2026-12-12-pCryoxy-PC19a第十三轮裁定接收回执-zhn-tbxg2iah-win.md`
> 裁定来源：人类 2026-12-12 07:44 UTC+8 直接转达。**共享仓无对应裁定提交号**（本地/origin/backup 均 `189840b`）。
> 本轮性质：**T0 只读裁决**，沿用第十二轮对 `be6e0ac` 的源码复核，未新开复核、未改代码、未登录虚机。

## 1. 基线

| 项 | 值 |
|---|---|
| 共享仓 HEAD | `189840b`（origin 同值；backup 同值，双端一致） |
| 项目 `main` | `48ed4d0` |
| 任务分支 `agent/workbuddy/pc19a` | `7de7397` |
| 文档分支 `agent/workbuddy/pc19a-docs` | `152259d` → 本轮 `c29d085` |
| R2 候选 SHA | `be6e0ac`（六个实施提交末位） |

## 2. 签认与保留

### 2.1 签认项（本轮人类裁定）

- **签认第十二轮文档回执 `152259d`**（`docs/PC19a-第十二轮裁定接收回执.md`，14,211 B / 222 行）。
- **记录共享仓双端同步至 `189840b`** —— 本地、`origin/main`（Gitee）、`backup/main`（GitHub）三方同值。

### 2.2 保留项

**`be6e0ac` 保留为 Linux 桥适配层候选**，**完整生产接线与恢复契约待返修复审**。

即：适配层代码形态被接受（`LinuxBridgeGate`、`arm_gated`、`PreparedInnerBindings`、`ArmError`/`ArmRecovery` 的类型与落点），但**四类语义缺陷须返修后重审**，不因候选接受而视同签认。

## 3. 四项返修逐条实查

### 3.1 ① READY —— 两处显式检查均不存在

```rust
// crates/daemon-server/src/linux_runtime.rs:737-755
async fn probe(&mut self, prepared: &PreparedInnerBindings) -> Result<(), ErrorCode> {
    let Some(runtime) = self.runtime.as_ref() else {
        return Err(ErrorCode::CoreUnavailable);
    };
    runtime.status()?;                                 // ← 仅一次，且在循环之前
    for address in prepared.inner_addresses() {
        if !connect_with_timeout(&address, self.probe_timeout) {
            return Err(ErrorCode::CoreUnavailable);
        }
    }
    Ok(())
}
```

裁定要求两个检查点：
1. **首次连接前** —— 现有一处 `runtime.status()?`，但走 `map_status_health`；
2. **最后一次探测成功后** —— **不存在**。

而 `map_status_health`（`:214-222`）对 `PHASE_CLOSING && ready == 0` 返回 `Ok`：

```rust
match status.phase {
    PHASE_READY  if status.ready != 0 => Ok(projection),
    PHASE_CLOSING if status.ready == 0 => Ok(projection),   // ← 放行正在关闭的桥
    PHASE_FAILED => Err(...),
    _ => Err(ErrorCode::InternalError),
}
```

**结论**：裁定第 1 条「显式检查 `phase == PHASE_READY && ready`」**未实现**；`map_status_health` 对 CLOSING 的通用状态投影**按裁定保留**，但不得作为 `probe` 的放行依据 —— 两者须分离。

**回归用例缺口**：现有 `probe_failure_never_reaches_binding` 使用 `StubGate` 直返 `Err`，**覆盖不到**「桥正在关闭但端口仍可连接」路径。须补：构造 `phase == PHASE_CLOSING && ready == 0` 且 inner 端口可连的桥状，断言 `probe` 返回 `Err`、`bind_prepared` **未被调用**。

### 3.2 ② 探测时限 —— 每端口独立计时

```
$ grep -n "probe_timeout\|deadline\|Instant::now\|elapsed" crates/daemon-server/src/linux_runtime.rs
686:    probe_timeout: Duration,
704:            probe_timeout: Duration::from_secs(2),
749:            if !connect_with_timeout(&address, self.probe_timeout) {
```

三处全部指向**单次连接**；`Instant`／`deadline` 全文件零命中。`probe` 串行循环 ⇒ N 个 inner 端口最坏 `N × 2 s`。

裁定要求：
1. **整轮共用 2 秒绝对截止** —— 须引入 `Instant::now() + Duration::from_secs(2)` 单点计算，循环内逐次 `deadline.saturating_duration_since(Instant::now())` 取剩余预算；
2. **到期返回 `ErrorCode::CoreUnavailable`** 并**保留超时诊断**（`ErrorCode` 无负载，须另择载体，见 §6.3）；
3. **连接等待应响应退出** —— 剩余预算为 0 时不得再发起新连接；
4. **停机流程继续用独立 8 秒截止** —— `service.rs` 的 shutdown deadline **不动**，两者**禁合并为同一常量**（语义不同：一个是探测预算，一个是停机预算）；
5. **补测多端口共享同一预算** —— 断言 `n` 个不可连端口的总耗时 ≤ 2 s + ε，且 `n` 增大时总耗时不线性增长。

### 3.3 ③ 配置顺序 —— 关桥在构造之前

```rust
// crates/daemon-server/src/linux_runtime.rs:718-735
async fn start(&mut self, prepared: &PreparedInnerBindings) -> Result<(), ErrorCode> {
    self.close();                                     // ① 第一行无条件关旧桥
    let config = (self.config_builder)(prepared)?;     // ② 配置构造在关桥之后
    let runtime = LinuxAbiRuntime::start(
        *self.symbols, &self.data_root, &config, &self.geo, self.allowed_uid,
    )?;
    self.runtime = Some(runtime);
    Ok(())
}
```

裁定要求「**能在关闭旧桥前完成的配置构造与校验先完成**」。当前 ①② 顺序**相反** —— `config_builder` 若返回 `Err`，旧桥已被关闭，**现有服务中断**，而这次失败本可完全前置。

须前置到 `close()` 之前的三件事：
1. **配置构造** —— `(self.config_builder)(prepared)`；
2. **解析** —— 从生成字节解出实际 inner 回环地址与端口集合（不是 builder 的入参）；
3. **对账** —— 与 `prepared.targets` 的预期映射逐项比较，**不一致即返错**。

对账语义（须写清）：比较**解析后的实际配置**中的 inner 回环地址与端口，与票据中的预期映射。`inner_addresses()` 由 `targets` 派生（`relay.rs:957-961`），故对账基准是 `prepared.targets`。

**测试要求**：断言对账失败时（a）旧桥**未关闭**、（b）旧服务**仍可用**。即须能在 `config_builder` 注入一个写错端口的 builder，观察关闭调用次数为 0。

### 3.4 ④ Superseded —— 单变体两语义

`bind_prepared` 三个 `Superseded` 返回点：

| 位置 | 上下文 | 旧监听状态 |
|---|---|---|
| `:1338` | 进入即判（`closing` 或票据失效） | **未触碰** |
| `:1342` | `Handle::try_current()` 失败 | **未 abort 任何任务** |
| `:1419` | `retired_tasks` 已 `abort()` + `await` 完毕 | **已关、未 restore** |

裁定要求拆为 `SupersededBeforeRetire` 与 `SupersededAfterRetire`，**按本次调用是否实际退休旧监听分类**：

- `SupersededBeforeRetire`（`:1338`、`:1342`）—— 旧监听未动，**仍须核对桥状态**才可判 `RetrySafe`。仅凭「监听没动」不够，因为 `arm_gated` 在 `bind_prepared` 之前已 `gate.start()` + `gate.probe()`，桥可能已换。
- `SupersededAfterRetire`（`:1419`）—— 旧监听已关未 restore，**不得判 `RetrySafe`**，须归 `RebuildService` 一类。

**正常 shutdown 已接管时**（`closing == true`）：`:1419` 只早退、**不调 `restore_retired`**。实查 `restore_retired`（`relay.rs:1499-1532`）在 `closing` 为 true 时返回 `false`（不重开）—— 该行为**正确**，避免与 `shutdown` 的 `stop_listeners()`（`:1677-1730`）抢绑定。清理归 `shutdown` 完成。

**回归用例**：见 §5 用例 C、D。

## 4. 现有实现的三处佐证

### 4.1 `stop` / `stop_listeners` / `shutdown` 分工

```rust
// relay.rs:1677-1730
pub async fn stop(&self) {
    let _lifecycle = self.lifecycle.lock().await;
    self.start_generation.fetch_add(1, Ordering::AcqRel);
    self.stop_listeners().await;
}
async fn stop_listeners(&self) {
    for task in self.abort_all_listeners() { let _ = task.await; }
}
pub async fn shutdown(&self, deadline: Instant) -> Result<(), ErrorCode> {
    self.closing.send_replace(true);              // ← 先置 closing
    let _lifecycle = self.lifecycle.lock().await;
    self.stop_listeners().await;                  // ← 再统一停监听
    // ... join connections, tail thread, log.shutdown(deadline)
    if failed { Err(ErrorCode::InternalError) }
    else if logged.is_ok() && Instant::now() >= deadline { Err(ErrorCode::DeadlineUnknown) }
    else { logged }
}
```

`shutdown` 先置 `closing` 再持 lifecycle lock 停监听 ⇒ 与 `bind_prepared` 的 `:1419` 早退互补，**无重复停**风险。这是 §3.4「清理归 shutdown」的代码依据。

### 4.2 `recovery()` 现状

```rust
// relay.rs:1038-1047
pub fn recovery(self) -> ArmRecovery {
    match self {
        Self::Bind(BindError::BindFailedRollbackIncomplete) => ArmRecovery::RebuildListeners,
        Self::Prepare(_) | Self::BridgeStart | Self::Probe | Self::Bind(_) => {
            ArmRecovery::RetrySafe
        }
    }
}
```

只区分一种。`BridgeStart`、`Probe` 均判 `RetrySafe` —— 裁定确认此二类**服务状态并非保持不变**。

### 4.3 生产路径仍未接 `arm_gated`

```rust
// crates/runtime-host/src/host.rs:1274-1287
async fn sync_connection_relay(&mut self) {
    let Some(relay) = self.connection_relay.clone() else { return; };
    if !matches!(self.status, HostStatus::Ready) {
        relay.stop().await;
        self.relay_failed = false;
        return;
    }
    relay.set_labels(OutboundLabels::build(self.snapshot.as_snapshot()));
    let healthy = relay.sync(&self.state.core_settings).await;   // ← 仍是单次 sync
    ...
}
```

`arm_gated` 调用点仅 `relay.rs` 内 5 处 `#[cfg(test)]`；`LinuxBridgeGate::new` 零调用。**生产入口缺失**为第十二轮已确认项，本轮维持。

## 5. 四个判别用例（设计，本轮不实施）

| 用例 | 场景 | 断言 |
|---|---|---|
| **A** | 旧桥关闭后候选启动失败（`start()` 内 `close()` 成功、`LinuxAbiRuntime::start` 返 `Err`） | `recovery()` **不得**为 `RetrySafe` |
| **B** | 监听恢复完整（`restore_retired` 全部成功、`listener_count` 回原值）但旧桥仍不可用（已 close 未重建） | 监听完整**不足以**判 `RetrySafe`，须判需重建服务 |
| **C**（新） | 退休后 `Superseded`（`:1419` 路径） | 返 `SupersededAfterRetire`；`recovery()` 为 `RebuildService`；**`restore_retired` 未被调用**（`closing` 已接管） |
| **D**（新） | 退休前 `Superseded`（`:1338`/`:1342`）但桥状态为 `FAILED` | 不得判 `RetrySafe`（须核对桥状态） |

共同前提：`ArmError` 须携带「**桥侧状态**」与「**监听是否被触碰**」两个维度，否则 A/B/D 无法表达断言。这是 `Superseded` 拆变体的直接动因。

现有门控与两条变异（P1 不完整回滚也映射 `RetrySafe`；P2 所有 `Bind` 都映射 `RebuildListeners`）**仅证明监听维度映射非空转**，**不作桥失败恢复的证据** —— 与裁定口径一致。

## 6. 夹具阻塞确认

### 6.1 现有 `config.pb` 缺 inbound

```go
// native/xray-bridge/abi/fixture/main.go
config := &core.Config{
    App: []*serial.TypedMessage{
        serial.ToTypedMessage(&proxyman.OutboundConfig{}),
        serial.ToTypedMessage(&dispatcher.Config{}),
        serial.ToTypedMessage(&dns.Config{...}),
        serial.ToTypedMessage(&router.Config{}),
    },
    Outbound: []*core.OutboundHandlerConfig{
        {Tag: "sys/reject", ProxySettings: ...blackhole...},
        {Tag: "sys/direct", ProxySettings: ...freedom...},
    },
}   // ← 无 Inbound 字段
```

**只有 outbound，无 `Inbound`**。没有 inbound 就没有监听端口，`probe` 的 inner 端口无处可连 —— 该夹具**无法跑 SOCKS5 或 HTTP CONNECT**。

裁定第 4 条「已生成的 protobuf 夹具可单独用来验证桥」**在当前仓内不成立**。

### 6.2 桥所有者待交付清单

1. 可核验的 **Linux amd64 `libpc04_abi.so`**（附字节数与完整 SHA-256）；
2. **含 SOCKS5 与 HTTP CONNECT 入站的 protobuf 夹具变体**（扩展 `main.go` 或新增变体，须能生成两个 inbound 监听）；
3. **来源提交**及**完整摘要**；
4. **离线构建材料与 modfile**（`replay-linux.sh` 硬校验 go1.27.4 + zig 0.16.0 + `xray-676eaf66.tar.gz` 1,318,088 B / `3932cefe…`，三者当前均缺）。

### 6.3 留证与替代口径

真桥跑通时：目标服务仅监听本机回环；**校验响应内容**；留存**两端日志**（客户端侧 + 目标服务侧）。

**`.so` 未到位期间，现有替身结果继续记为「门控与监听回滚证据」**，**不作真桥转发证据**。此为裁定明确口径，本轮照录。

## 7. E2 阶段一四前置

E2 阶段一与上述四项返修**并行**。进入已定点验窗口须四项全满足：

| # | 前置 | 状态（2026-12-12 07:44 实查） |
|---|---|---|
| 1 | 基座 daemon `48ed4d0` Linux amd64 二进制**与清单**到位 | **未交付**（截止 12-12 08:30 UTC+8，剩约 46 min；`~/source` 仅 Windows PE） |
| 2 | 虚机内摘要匹配 | 未开始（无产物可算） |
| 3 | 只读前置复查通过 | 上一轮 7 组全通过，**E2 当天须重做** |
| 4 | `pc19a-pre-e2` 已记录 | **未创建**（设备所有者） |

四前置任一不满足即**不进窗口**。备用窗口 14:00–16:30 同理。

## 8. 待裁定三项

| # | 事项 | 本方建议 |
|---|---|---|
| 1 | `ArmRecovery::RebuildListeners` 是否改名 `RebuildService` | 建议改名 —— 现名与实现均只覆盖监听，裁定第 3 条已明确「后一类须覆盖桥和监听」，名实不符会误导调用方 |
| 2 | `SupersededBeforeRetire` 的「桥状态核对」用哪个投影 | 建议复用 `LinuxAbiRuntime::status()` 的 `phase`/`ready` 二元组，但**不经 `map_status_health`**（该函数放行 CLOSING，恰是要拒绝的）；或新增 `BridgeGate::is_serving() -> bool` 单一判据 |
| 3 | 探测超时诊断载体 | `ErrorCode` 无负载，建议 `probe` 返 `Result<(), ProbeError>` 内部枚举，由 `arm_gated` 映射为 `ArmError::Probe(ProbeError::Deadline{..})`；不引入公开 DTO 变更 |

三项均**未代签**，等人类裁定。

## 9. 本轮边界

- **零代码改动**：`crates/**`、`Cargo.toml`/`Cargo.lock`、`native/**`、`services/linux/**` 全部未动。
- **未登录虚机**、未安装/启停/创建/修改任何对象、未建检查点。
- **未代签任何签认项**；未代 Copilot 实施；未代桥/ABI 所有者签认。
- 未改 `global/` 规范正文（R4）；未碰他人未提交改动、未代提交、未强 rebase（R5）；密码未写入任何文件、日志或记忆（R1）。
- E5 继续待验；任务分支继续 Gitee 送审、**暂不镜像 GitHub**；PC-19a 仍 `doing`，**本轮不合入、不结卡**。

## 10. 与上一轮的差异

| 项 | 第十二轮 | 第十三轮 |
|---|---|---|
| 裁定性质 | 接受候选 + 四项缺口登记 | **签认回执 + 四项返修要求 + 拆变体指令** |
| 判别用例 | A、B（2 个） | **A、B、C、D（4 个）** |
| `Superseded` 处置 | 建议拆变体 | **裁定拆为 Before/After 两变体，各自判定规则明确** |
| 探测时限 | 发现无 deadline | **裁定整轮 2 s 绝对截止 + 独立 8 s 停机截止** |
| 配置顺序 | 发现顺序相反 | **裁定前置构造/校验/对账，并断言旧桥未关** |
| E2 | 阶段一可独立推进 | **与返修并行，四前置全满足才进窗口** |
| 同步 | backup 落后 1 提交 | **双端一致 `189840b`** |
