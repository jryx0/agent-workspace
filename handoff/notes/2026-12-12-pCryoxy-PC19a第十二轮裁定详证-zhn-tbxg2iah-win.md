# PC-19a 第十二轮裁定接收 · 详证（T0 只读）

> 配套主 handoff：`handoff/2026-12-12-pCryoxy-PC19a第十二轮裁定接收回执-zhn-tbxg2iah-win.md`
> 裁定来源：人类 2026-12-12 07:19 UTC+8 直接转达。**共享仓无对应裁定提交号。**
> 本轮性质：**T0 只读裁决**，沿用上一轮对 `be6e0ac` 的源码复核，未新开复核、未改代码。

## 1. 基线

| 项 | 值 |
|---|---|
| 共享仓 HEAD | `7077c5c`（origin 同值；**backup 落后 1 个提交**，见 §6） |
| 项目 `main` | `48ed4d0` |
| 任务分支 `agent/workbuddy/pc19a` | `7de7397` |
| 文档分支 `agent/workbuddy/pc19a-docs` | `83d5559` → 本轮新增 |
| R2 候选 SHA | `be6e0ac`（六个实施提交末位） |

## 2. 第 1 条 · 接线落点与生产入口

### 2.1 落点（与裁定一致）

```
crates/daemon-server/src/linux_runtime.rs:676   pub struct LinuxBridgeGate
crates/runtime-host/src/relay.rs:1089           pub async fn arm_gated<G: BridgeGate + ?Sized>
crates/daemon-server/src/linux_runtime.rs:17    use runtime_host::{BridgeGate, PreparedInnerBindings};
```

落点 2 成立：编排留在 `daemon-server`，`runtime-host` 只交付不暴露 `InboundSpec` 的最小结果。

### 2.2 生产入口缺失（实查命令与结果）

```
$ grep -rn "arm_gated" --include=*.rs .
./crates/daemon-server/src/linux_runtime.rs:671   (doc comment only)
./crates/runtime-host/src/host.rs:1270            (doc comment only)
./crates/runtime-host/src/lib.rs:33               (pub use)
./crates/runtime-host/src/relay.rs:1014,1050,1067,3176,3471  (doc)
./crates/runtime-host/src/relay.rs:3512,3540,3563,3619        ( #[cfg(test)] )

$ grep -rn "LinuxBridgeGate::new\|LinuxBridgeGate {" --include=*.rs .
(零命中 —— 仅 struct 定义与 impl 块)
```

结论：**生产路径零调用**。`host.rs:1274-1287`：

```rust
async fn sync_connection_relay(&mut self) {
    let Some(relay) = self.connection_relay.clone() else { return; };
    if !matches!(self.status, HostStatus::Ready) { relay.stop().await; ... return; }
    relay.set_labels(...);
    let healthy = relay.sync(&self.state.core_settings).await;   // ← 仍是单次 sync，不是 arm_gated
    ...
}
```

### 2.3 probe 的 READY 检查（新发现，裁定未列）

```rust
// linux_runtime.rs:214-222  map_status_health
match status.phase {
    PHASE_READY  if status.ready != 0 => Ok(projection),
    PHASE_CLOSING if status.ready == 0 => Ok(projection),   // ← 放行正在关闭的桥
    PHASE_FAILED => Err(...),
    _ => Err(ErrorCode::InternalError),
}
```

`probe`（`:737-755`）第一句 `runtime.status()?` 即走此函数。故 `PHASE_CLOSING && ready == 0` 的桥被放行，随后 `arm_gated` 继续 `bind_prepared` 打开外部监听，**违反裁定「显式检查 `PHASE_READY && ready`」**。

### 2.4 整轮探测无总时限（新发现，裁定未列）

```
$ grep -n "probe_timeout\|deadline\|Instant::now\|elapsed" crates/daemon-server/src/linux_runtime.rs
686:    probe_timeout: Duration,
704:            probe_timeout: Duration::from_secs(2),
749:            if !connect_with_timeout(&address, self.probe_timeout) {
```

三处，全部指向**单次连接**。`probe` 体内：

```rust
for address in prepared.inner_addresses() {
    if !connect_with_timeout(&address, self.probe_timeout) {   // 每端口独立 2 s
        return Err(ErrorCode::CoreUnavailable);
    }
}
```

无 `Instant`、无累计、无 deadline。N 个 inner 端口最坏 `N × 2 s`。与 `service.rs` 单一 8 s 停机 deadline 的既有假设冲突（`PC19a-R2调用链与逐文件申请.md:106`）。

### 2.5 TCP 连通证据边界（接受裁定）

`connect_with_timeout` 仅 `TcpStream::connect_timeout`。只能证明「有进程在 accept」。
`occupied_inner_port_fails_before_binding`（`:3471-3530`）虽覆盖端口竞争，但 `OccupiedGate::start` 是**替身**（自行 `bind` 后返回 `Err`），**不是真桥**。

## 3. 第 2 条 · `config_builder` 注入

### 3.1 注入形态（与裁定一致）

```rust
// linux_runtime.rs:666-667
type ConfigBuilder =
    Box<dyn Fn(&PreparedInnerBindings) -> Result<Vec<u8>, ErrorCode> + Send>;

// :690-706
pub fn new(symbols, data_root, geo, allowed_uid, config_builder: ConfigBuilder) -> Self
```

### 3.2 同源已成立

`config_builder(prepared)`、`probe` 的 `prepared.inner_addresses()`、`bind_prepared(&prepared)` 消费**同一个** `PreparedInnerBindings` 值。类型系统保证不漂移。

### 3.3 但对账未实现

全仓无任何断言校验「桥配置内的 inner 端口集合 == `prepared.targets` 内端口集合」。
`inner_addresses()` 由 `targets` 派生（`relay.rs:957-961`），`probe` 连的是**正确集合**；若 `config_builder` 写错端口，`probe` 仍会通过 —— **探测通过不证明桥在配置的端口上服务**。

### 3.4 构造顺序与裁定相反（须改）

```rust
// linux_runtime.rs:718-735
async fn start(&mut self, prepared: &PreparedInnerBindings) -> Result<(), ErrorCode> {
    self.close();                                     // ① 无条件关旧桥
    let config = (self.config_builder)(prepared)?;     // ② 配置构造在关桥之后
    let runtime = LinuxAbiRuntime::start(*self.symbols, &self.data_root, &config, ...)?;
    self.runtime = Some(runtime);
    Ok(())
}
```

裁定要求「能在关闭旧桥前完成的配置构造与校验先完成」。当前 ①②顺序相反 → 配置错误会**中断现有服务**。

## 4. 第 3 条 · 两档语义不足

### 4.1 现状

```rust
// relay.rs:1038-1047
pub fn recovery(self) -> ArmRecovery {
    match self {
        Self::Bind(BindError::BindFailedRollbackIncomplete) => ArmRecovery::RebuildListeners,
        Self::Prepare(_) | Self::BridgeStart | Self::Probe | Self::Bind(_) => ArmRecovery::RetrySafe,
    }
}
```

### 4.2 四类不满足「服务状态确实保持不变」

| # | 变体 | 代码位置 | 实际状态 |
|---|---|---|---|
| a | `BridgeStart` | `linux_runtime.rs:724` `self.close()` 无条件关旧桥 | 旧桥已关、候选未起 → 判 `RetrySafe` 错误 |
| b | `Probe` | 桥已 `start`（`self.runtime = Some`），失败后无清理 | 桥在跑、监听未开、无可用性判断 |
| c | `Superseded` | `relay.rs:1338`（retire **前**）与 `:1419`（`retired_tasks` 已 abort+await **后**） | **同变体两语义**；`:1419` 时旧监听已关未 restore |
| d | `RebuildListeners` | 文档 `:1057-1060` 只讲监听 | 名称与文档**不覆盖桥** |

裁定所列三条（旧桥已关未恢复 / 候选桥未清理 / 退休后 Superseded）**全部成立**，另加 (d)。

### 4.3 建议（供裁定）

| 现名 | 建议 | 归入 |
|---|---|---|
| `RetrySafe` | 语义收窄为「监听与桥均与调用前一致」 | `Prepare`、`Bind(BindFailed)`、`Superseded`（`:1338` 退休前） |
| `RebuildListeners` | 改名 **`RebuildService`** | `BridgeStart`、`Probe`、`Bind(BindFailedRollbackIncomplete)`、`Superseded`（`:1419` 退休后） |

`Superseded` 单变体两语义：须拆为 `SupersededBeforeRetire` / `SupersededAfterRetire`，或让 `ArmError` 携带「监听是否被触碰」维度，否则判别用例无法表达断言。

### 4.4 两个判别用例（设计，本轮不实施）

**用例 A：旧桥关闭后候选启动失败**

```rust
struct OldBridgeClosedGate { old_handle: Option<LinuxAbiRuntime> }
impl BridgeGate for OldBridgeClosedGate {
    async fn start(&mut self, _p: &PreparedInnerBindings) -> Result<(), ErrorCode> {
        self.old_handle.take().map(|r| r.close());   // 模拟 self.close()
        Err(ErrorCode::CoreUnavailable)              // 候选起不来
    }
}
// 断言：recovery() 不得为 RetrySafe；须能观察到「桥不可用」维度
```

**用例 B：监听恢复完整但旧桥仍不可用**

```rust
// arm 失败 → bind_prepared 内 restore_retired 全部成功 → listener_count 回到原值
// 但桥已 close 且未重建
// 断言：监听完整不足以判 RetrySafe；须判为需重建服务
```

共同前提：`ArmError` 需携带桥侧状态维度。

### 4.5 现有门控与变异证据的效力（接受裁定口径）

`arm_recovery_distinguishes_an_incomplete_rollback`（`:3821-3841`）只做变体→枚举纯映射断言，不构造真实桥/监听状态。
两条变异（P1 不完整回滚也映射 `RetrySafe`；P2 所有 `Bind` 都映射 `RebuildListeners`）确使其变红，**证明映射非空转**，但**只证明监听维度**。
结论：**作为监听回滚分类的证据接受，不作为桥失败恢复的证据。** 与裁定一致。

## 5. 第 4 条 · 最短真桥路径

### 5.1 路径接受

「已核验 `.so` + 预生成 protobuf + 本机回环目标」为当前可达最短路径。生产配置构造、生产接线、systemd 恢复**分别验收**。

### 5.2 现状（全部缺失）

| 项 | 实查 |
|---|---|
| `libpc04_abi.so` | `find . -name "*.so" -not -path "./node_modules/*"` **零命中** |
| `native/xray-bridge/abi/` | 仅 `include/`（2 头文件）、`cmd/`（4 文件）、`fixture/`（1 文件）、`README.md`、`runtime_v2_design.md` |
| `go` | 未安装 |
| `zig` | 未安装 |
| `cargo` | 未安装 |
| WSL | `Ubuntu-24.04` 状态 `Stopped` |
| `replay-linux.sh` 硬校验 | `go1.27.4` + `zig 0.16.0` + `xray-676eaf66.tar.gz`（1,318,088 B，sha256 `3932cefef227439f569eb3988ca206b505467be075967a4397452a3ffe9ef033`） |

### 5.3 夹具环节不成立（本轮新发现，裁定未列）

`native/xray-bridge/abi/fixture/main.go` 生成的 `config.pb`：

```go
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
}
```

**只有 outbound，无 `Inbound` 字段**。没有 inbound 就没有监听端口，`probe` 的 inner 端口无处可连 —— 该夹具**无法跑 SOCKS5 或 HTTP CONNECT**。

裁定第 4 条「已生成的 protobuf 夹具可单独用来验证桥」**在当前仓内不成立**。

**须桥所有者一并交付**：
1. 可核验的 Linux amd64 `libpc04_abi.so`（附字节数与完整 SHA-256）；
2. **带 SOCKS5 与 HTTP CONNECT 入站的 `config.pb` 夹具变体**（扩展 `main.go` 或新增变体）；
3. 离线构建产物与 modfile。

### 5.4 留证要求

目标服务仅监听本机回环；校验响应内容；留存**两端日志**（客户端侧 + 目标服务侧）。

### 5.5 E2 阶段一状态

| 项 | 状态 |
|---|---|
| 基座 `48ed4d0` Linux amd64 daemon | **未交付**（Copilot，截止 12-12 08:30 UTC+8，剩约 1h11m） |
| `pc19a-pre-e2` 检查点 | **未创建**（设备所有者） |
| 只读前置复查 | 上一轮 7 组全通过，E2 当天须重做 |

## 6. 同步异常（本轮未处理，仅记录）

```
$ bash env/proxy-check.sh --quiet
[REMIND][需人类处理] 代理端口 127.0.0.1:10808 不可连 —— v2rayN / xray 很可能未启动。
[REMIND][需人类处理] 远端 backup 不可达 —— 先查代理软件与 git 代理配置。
exit=1
```

- `git config --global http.https://github.com.proxy` = `socks5://127.0.0.1:10808`，该端口无监听。
- 会话级 `HTTP_PROXY`／`HTTPS_PROXY` = `http://127.0.0.1:58692`，同样不可连（curl 返回 000）。
- 当前状态：共享仓本地 HEAD `7077c5c` = origin/main；**backup/main 落后 1 个提交**（`e9c42f8`）。
- **按规范「禁临时代理绕过」**，本轮**未推送共享仓**。待代理恢复后补推 backup，或由人类裁定其他方式。

## 7. 本轮边界

- **零代码改动**：`crates/**`、`Cargo.toml`／`Cargo.lock`、`native/**`、`services/linux/**` 全部未动。
- **未登录虚机**、未安装/启停/创建/修改任何对象、未建检查点。
- **未代签任何签认项**；未代 Copilot 实施；未代桥／ABI 所有者签认。
- 未改 `global/` 规范正文（R4）；未碰他人未提交改动、未代提交、未强 rebase（R5）；密码未写入任何文件、日志或记忆（R1）。
- E5 继续待验；任务分支继续 Gitee 送审、**暂不镜像 GitHub**；PC-19a 仍 `doing`，**本轮不合入、不结卡**。
