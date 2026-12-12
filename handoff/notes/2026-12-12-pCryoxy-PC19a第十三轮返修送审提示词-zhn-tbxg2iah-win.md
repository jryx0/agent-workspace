# PC-19a 第十三轮返修送审提示词

送审对象：`be6e0ac` 的**返修交付**（分支 `agent/workbuddy/pc19a`，当前远端仍 `7de7397`，**本轮尚无新提交**）
裁定依据：第十三轮裁定（人类 2026-12-12 07:44 UTC+8 转达），四项返修要求
配套回执：`handoff/2026-12-12-pCryoxy-PC19a第十三轮裁定接收回执-zhn-tbxg2iah-win.md`
详证：`handoff/notes/2026-12-12-pCryoxy-PC19a第十三轮裁定详证-zhn-tbxg2iah-win.md`

---

## 一、返修范围（四项，逐条对应裁定）

| # | 裁定项 | 改动落点 | 必带测试 |
|---|---|---|---|
| ① | READY 双点检查 | `daemon-server/src/linux_runtime.rs:737`（`probe`） | 「桥正在关闭但端口仍可连接」必须拒绝绑定 |
| ② | 探测整轮 2 s 绝对截止 | 同上 `probe` + `:686`/`:704` | 多端口共享同一预算 |
| ③ | 配置顺序前置 + 映射对账 | 同上 `:718`（`start`） | 对账失败时旧桥未关闭、旧服务仍可用 |
| ④ | `BindError` 拆 `SupersededBeforeRetire`/`SupersededAfterRetire` | `runtime-host/src/relay.rs:993`、`:1038`、`:1339`/`:1342`/`:1420` | 两变体各自 `recovery()` 断言 |

**不改动**：`map_status_health` 对 CLOSING 的通用状态投影**保留**（裁定明示），但不得继续作为 `probe` 的放行依据。`service.rs:26` 的 `STOP_TIMEOUT = 8s` **不动**，与探测预算不得合并为同一常量。

---

## 二、待裁定事项（八项，未代签，请逐条拍板）

### A. `RebuildListeners` 是否改名 `RebuildService`

**现状**：`relay.rs:1057-1062` 文档写「A listener that used to serve is now closed and could not be restored」，只讲监听。

**问题**：裁定第 3 条明确「后一类须覆盖桥和监听」。返修后 `BridgeStart`、`Probe`、`SupersededAfterRetire` 都要归入这一类，但这些场景里**监听可能完好、坏的是桥**。留旧名会让调用方以为只需重建监听。

**本方建议**：改名 `RebuildService`。这是 `runtime-host` 内部枚举，未进公开 DTO/IPC/`ErrorCode`，改名成本为零。**是否批准，请裁。**

### B. `SupersededBeforeRetire` 的「桥状态核对」用哪个投影

裁定要求「前者仍须核对桥状态才可判 `RetrySafe`」，但**没指定用什么核对**。三个候选：

| 候选 | 做法 | 代价 |
|---|---|---|
| B1 | 复用 `LinuxAbiRuntime::status()` 的 `phase`/`ready`，但**不经** `map_status_health` | 无新增 API；但 `BridgeGate` trait 须扩一个返回原始 phase 的方法 |
| B2 | 新增 `BridgeGate::is_serving() -> bool` | 语义最干净，替身易实现；trait 加一个方法，`StubGate`/`OccupiedGate` 都要补 |
| B3 | 沿用 `map_status_health` | **不可行** —— 它放行 CLOSING，恰是要拒绝的状态 |

**本方建议**：B2。理由：`RetrySafe` 的判据应是「桥在服务」这一个布尔，而不是让 `runtime-host` 去理解 ABI 相位常量（那是平台层知识）。**请裁。**

### C. 探测超时诊断的载体

裁定要求「到期返回 `ErrorCode::CoreUnavailable` 并**保留超时诊断**」，但 `ErrorCode` 是无负载枚举，装不下诊断。

| 候选 | 做法 |
|---|---|
| C1 | 内部另立 `ProbeError { Unreachable{addr}, Deadline{elapsed, ports_done, ports_total} }`，由 `arm_gated` 映射为 `ArmError::Probe(ProbeError)`；`ErrorCode` 仍只出 `CoreUnavailable` |
| C2 | 只记日志，`ErrorCode` 不变，诊断不入错误值 |
| C3 | 扩 `ErrorCode` 带负载 | **不建议** —— 触碰公开 DTO，须另行会签 |

**本方建议**：C1。不改公开契约，诊断可断言。**请裁。**

### D.（新）映射对账需要 protobuf 解码能力，当前依赖链拿不到

裁定第 3 条要求「比较**实际生成配置**中的 inner 回环地址与端口和票据中的预期映射」。要比较就得先解码，实查结果：

```
crates/daemon-server/Cargo.toml      无 prost 直接依赖
crates/runtime-host/Cargo.toml       有 plugin-xray（传递依赖 prost），但 lib.rs 未导出解码函数
crates/plugin-xray/src/protocols.rs  只有 TypedMessage / OutboundHandlerConfig / SenderConfig /
                                     BlackholeConfig / FreedomConfig
                                     —— 无顶层 core::Config，无 Inbound 定义
```

即：**仓内没有可用于解码完整 `core.Config` 的 Rust 类型**，`Inbound` 一侧完全没有 prost 定义（`plugin-xray/src/config.rs:202` 的 `InboundSpec` 是纯 Rust 结构，不是 protobuf 消息）。

三个出路：

| 候选 | 做法 | 代价 |
|---|---|---|
| D1 | 在 `daemon-server` 为对账**最小内联**一份只含 `inbound` 的 prost 定义（只用不导出） | 新增 `prost` 直接依赖；与 `plugin-xray` 的 protobuf 定义可能漂移 |
| D2 | `runtime-host` 导出一个 `decode_generated_config(bytes) -> Result<Vec<(IpAddr, u16)>, _>`，由 `plugin-xray` 实现 | 不新增依赖；但要先在 `plugin-xray` 补顶层 `Config`/`Inbound` 的 prost 定义，属桥/ABI 侧范围 |
| D3 | 对账不做解码，改为**构造侧自证**：`config_builder` 返回 `(bytes, Vec<(IpAddr,u16)>)`，由 builder 声明它写了哪些端口，与 `targets` 比对 | 不依赖解码；但「builder 自报」不是「实际生成的配置」，**弱于裁定要求**，可能不被接受 |

**本方建议**：D2（正解），但需桥所有者先补 `Config`/`Inbound` 的 prost 定义，属**外部依赖**。若时间紧，D3 可作过渡，但须明确标注为弱对账。**请裁：走 D2 等外部依赖，还是先上 D3 过渡。**

### E.（新）`probe` 在 `current_thread` runtime 上是阻塞的

实查 `crates/daemon-server/src/main.rs:117`：

```rust
let runtime = tokio::runtime::Builder::new_current_thread()
    .enable_all()
    .build()
```

`probe` 用的 `connect_with_timeout`（`linux_runtime.rs:761`）是 **`std::net::TcpStream::connect_timeout`** —— 同步阻塞调用，不在 `spawn_blocking` 里。

**后果**：探测期间整个调度器停摆。裁定要求「连接等待应**响应退出**」，但只把 deadline 算法改对、不换调用方式，**仍然无法响应退出** —— 2 秒内 shutdown 信号、IPC、心跳全部推不动。

两个出路：

| 候选 | 做法 |
|---|---|
| E1 | 改用 `tokio::net::TcpStream::connect` + `tokio::time::timeout`（异步，`net`/`time` feature 已在，无需改 `Cargo.toml`） |
| E2 | 保留同步 connect，包进 `spawn_blocking` | 需要 `rt-multi-thread` 或至少 blocking pool；`new_current_thread` 有 blocking pool，可行但多一层 |

**本方建议**：E1。用 `tokio::time::timeout(remaining, TcpStream::connect(addr))` 天然支持绝对截止 + 抢占，`BridgeGate::probe` 已是 `async fn`，签名不变。**请裁是否接受改异步。**

### F.（新）2 s 探测预算与 8 s 停机预算的关系

两者是不同常量（裁定已明确不得合并），但**运行时会叠加**：若 `arm_gated` 正在探测时收到 shutdown，探测最多再占 2 s，随后 `shutdown` 自己还有 8 s 预算 —— 最坏 10 s。

三种口径：

| 候选 | 做法 |
|---|---|
| F1 | 各自独立，最坏 10 s，接受 |
| F2 | `probe` 的 deadline 取 `min(now+2s, shutdown_deadline)` —— 但 `BridgeGate` 拿不到 shutdown deadline |
| F3 | `shutdown` 置位 `closing` 后，`probe` 每轮检查 `closing` 提前退出（与 `bind_prepared` 的早退一致） |

**本方建议**：F3 + F1 组合 —— `probe` 不感知时间预算，但每轮连接前检查一次 `closing`（需 `BridgeGate` 能读到，或由 `arm_gated` 在探测前查），置位即早退；时间上接受最坏 10 s。**请裁。**

### G.（新）`raw_fd_is_open` 死桩是否随本轮一并删除

第十二轮裁定 P4-(e) 已明令删除，实查 `be6e0ac` 中仍在：

```rust
// crates/daemon-server/src/linux_runtime.rs:769
pub fn raw_fd_is_open(fd: i32) -> bool {
    let _ = fd;
    false
}
```

**问题**：它恒返回 `false` 且全仓无调用点，属于会误导后续维护的死代码。但删除它**不属于本轮四项返修的任何一项**。

**本方建议**：随本轮一并删除，并在交付说明里单列一行「附 P4-(e) 遗留清理」。**若你要求严格只做四项、清理另开提交，请明确。**

### H.（新）E2 阶段一产物已过 08:30 截止仍未交付，窗口怎么算

实查（2026-12-12 09:10 UTC+8）：

- 远端 `agent/workbuddy/pc19a` 仍 `7de7397`（2026-12-11 17:34）
- 无产物分支、无新 tag
- `~/source` 下无 Linux amd64 二进制、无 `.so`、无校验清单
- `Downloads` 无相关文件

四前置：① 产物与清单一律未交付 ② 虚机内摘要无从计算 ③ 只读复查须当天重做 ④ `pc19a-pre-e2` 未创建。

**请裁**：09:00–11:30 窗口是否**自动作废**、顺延到备用 14:00–16:30，还是等产物到位后另约。**本方不擅自判定窗口有效。**

---

## 三、判别用例设计（本轮随返修一并落地）

| 用例 | 构造 | 断言 |
|---|---|---|
| **A** 旧桥关闭后候选启动失败 | `BridgeGate::start` 先 `close()` 再返 `Err` | `recovery()` **不得**为 `RetrySafe` |
| **B** 监听恢复完整但旧桥不可用 | `restore_retired` 全成功、`listener_count` 回原值，桥已 close 未重建 | 监听完整**不足以**判 `RetrySafe` |
| **C** 退休后 Superseded | 走 `:1420` 路径（`await_retire_hook` 置 `closing`） | 返 `SupersededAfterRetire`；`recovery()` 为 `RebuildService`；`restore_retired` 未被调用 |
| **D** 退休前 Superseded 但桥 FAILED | 走 `:1339`/`:1342` 路径 + 桥 `phase == PHASE_FAILED` | 不得判 `RetrySafe` |

**已有可用观测点**：`relay.rs:3253` 的 `listener_count`（测试辅助）、`relay.rs:1405-1414` 的 `await_retire_hook`（仅 `#[cfg(test)]`，正好卡在 `retired_tasks` await 之后、第二次票据检查之前，是构造 C 的现成入口）。

**缺口**：`restore_retired` 本身无钩子，用例 C 要断言「未被调用」，需靠 `listener_count` 与 `closing` 间接证，或补一个 `restore_hook`。**这一项请并入 B 的裁定一起给口径**（若选 B2，`is_serving()` 也能顺带覆盖）。

---

## 四、交付前自查（本轮必过）

- 四项返修 + 四个用例，全部只动 `linux_runtime.rs` 与 `relay.rs`，不新增跨 crate 依赖（除 D 项裁定结果）
- `cargo clippy -D warnings` exit 0（WSL Ubuntu-24.04 / rustc 1.100.0 / 离线）
- relay 定向 + runtime-host 全量 + daemon-server 四组全绿，relay 连跑 5 次
- 变异：至少验证「READY 双点检查拆掉」「探测时限拆掉」「配置顺序还原」「Superseded 不拆」四个方向各有红
- **不代签**：桥 `.so`、protobuf 夹具、生产接线入口（裁定仍待返修复审）

---

## 五、压缩版（可直接粘贴）

> **`be6e0ac` 返修送审**（四项 + 八项待裁定）。当前远端仍 `7de7397`，本轮**尚无新提交**，以下是返修口径与卡点，请先裁 A–H 再实施。
>
> **四项返修落点**：① `probe`（`linux_runtime.rs:737`）加双点 `phase == PHASE_READY && ready` 检查，`map_status_health` 的 CLOSING 投影保留但不再作放行依据；② 探测改整轮 2 s 绝对截止，`service.rs:26` 的 8 s 停机截止不动、不合并常量；③ `start`（`:718`）把构造→解析→对账→返错全部前置到 `self.close()` 之前，对账比解析后的实际配置；④ `BindError` 按「本次调用是否实际退休旧监听」拆 `SupersededBeforeRetire`（`:1339`/`:1342`）/ `SupersededAfterRetire`（`:1420`），后者不得 `RetrySafe`、由 `shutdown` 清理。
>
> **八项待裁定**：
> **A** `RebuildListeners` 是否改名 `RebuildService`（建议改，名实不符会误导；纯内部枚举零成本）。
> **B** `SupersededBeforeRetire` 的桥状态核对用哪个投影 —— 建议新增 `BridgeGate::is_serving() -> bool`（B2），次选复用 `status()` 原始 phase/ready 但**不经 `map_status_health`**（B1，它会放行 CLOSING，恰是要拒的）。
> **C** 探测超时诊断载体 —— 建议内部 `ProbeError` 枚举（`Deadline{elapsed, ports_done, ports_total}` / `Unreachable{addr}`），`ErrorCode` 仍只出 `CoreUnavailable`，不动公开 DTO。
> **D** **对账拿不到解码能力**：`daemon-server` 无 `prost` 直接依赖；`plugin-xray` 只有 `TypedMessage`/`OutboundHandlerConfig` 等，**无顶层 `core::Config`、无 `Inbound` 的 prost 定义**（`config.rs:202` 的 `InboundSpec` 是纯 Rust 结构）。出路：D2 由 `plugin-xray` 补 `Config`/`Inbound` 定义并导出解码器（正解，但属桥/ABI 侧外部依赖）；D3 让 `config_builder` 返回 `(bytes, 端口集合)` 自证（不依赖解码，但弱于裁定的「实际生成的配置」）。请裁走 D2 等外部依赖还是先上 D3 过渡。
> **E** **`probe` 在 `current_thread` 上阻塞**：`main.rs:117` 是 `new_current_thread`，`connect_with_timeout`（`:761`）用的是 `std::net::TcpStream::connect_timeout` 同步阻塞 —— 探测期间整个调度器停摆，**只改 deadline 仍无法「响应退出」**。建议改 `tokio::net::TcpStream::connect` + `tokio::time::timeout`（`net`/`time` feature 已有，签名不变）。是否接受改异步？
> **F** 2 s 与 8 s 运行时会叠加（最坏 10 s）。建议：`probe` 不感知时间预算，但每轮连接前检查 `closing` 置位即早退，时间上接受最坏 10 s。是否接受？
> **G** `raw_fd_is_open` 死桩（`linux_runtime.rs:769`）第十二轮 P4-(e) 已令删除，`be6e0ac` 仍在。建议随本轮一并删并单列一行说明；若要求严格只做四项、另开提交，请明确。
> **H** **E2 阶段一产物已过 08:30 仍未交付**（09:10 实查：远端仍 `7de7397`、无产物分支/tag、`~/source` 无 Linux amd64 二进制与 `.so`、无校验清单、`pc19a-pre-e2` 未创建）。09:00–11:30 窗口是否自动作废顺延到 14:00–16:30，还是等产物到位另约？本方不擅自判定窗口有效。
>
> **四个用例**：A 旧桥关闭后候选启动失败→不得 `RetrySafe`；B 监听恢复完整但旧桥不可用→监听完整不足以判 `RetrySafe`；C 退休后 Superseded→`SupersededAfterRetire` + `RebuildService` + `restore_retired` 未调用；D 退休前 Superseded 但桥 FAILED→不得 `RetrySafe`。现成观测点：`listener_count`（`relay.rs:3253`）、`await_retire_hook`（`relay.rs:1405-1414`，仅 `#[cfg(test)]`，正好卡在 retired await 之后、二次票据检查之前）；`restore_retired` 无钩子，用例 C 的「未调用」需间接证或补 `restore_hook` —— 请并入 B 一起给口径。
>
> **交付前必过**：仅动 `linux_runtime.rs` 与 `relay.rs`、无新增跨 crate 依赖（除 D 裁定）；clippy `-D warnings` exit 0；relay/runtime-host/daemon-server 全绿且 relay 连跑 5 次；四个方向的变异各自变红。**不代签**桥 `.so`、protobuf 夹具、生产接线入口。
