---
project: pCryOxy
card: PC-19a / R2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: deepseek-v4.1-flash-1017
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
project_head: b732f26e18e05c770262e95bb26a10e2a8a0a0f0
shared: bdaaf1a7fda549fab1d60c7ae3d68dcd56c15702
status: code-submitted-pending-host-owner-signoff（宿主侧已实现并自测，待逐文件签认）
---

# PC-19a R2 宿主侧代码送审 · 提示词

> 本件**是代码送审**，与前七轮不同：有提交、有差异、有实测输出。
> 送审对象＝宿主侧「映射单源 + 版本化门控」这一块。范围**由 S-2 签认直接授权**，未越界。

---

## 一、正文（可直接粘贴送审）

PC-19a R2 宿主侧代码送审，请逐文件确认并放行下一批。

**基线**：项目 `origin/main` 仍 `48ed4d0`（未动）。任务分支 `agent/workbuddy/pc19a` 从第八轮送审 `434554b` 前进到 **`b732f26`**，已推 Gitee，`ls-remote` 核验远端 SHA 一致。共享仓本件提交 **`bdaaf1a`**，双远端 `origin` = `backup` = `bdaaf1a`。

**本轮做了什么**：按你在 S-2 的签认原话「技术方案同意，按落点 2。宿主用 `rewrite_inbounds()` 准备绑定配置版本的映射，跨 crate 结果不暴露 `InboundSpec`」，以及 S-2 附带的指令「宿主所有者确认实际文件和函数后，该范围即可开工」，以及你后来明确的两句：

> 「宿主侧签认完成后，先用替身验证「inner 占用、桥启动失败、探测失败」均不进入绑定，并验证陈旧配置版本会被拒绝。这些测试证明门控行为。」

> 「下一次送审交代码和测试。」

我据此**只做了这一块**：inner 映射单源化 + 配置版本门控 + 6 条替身测试。**没有**顺手改 `main.rs`、`service.rs`、`recovery.rs`、`linux_runtime.rs`——那四项还在等「宿主所有者确认实际文件和函数」。

**改动面**：3 文件，+492 / −2。

| 文件 | 变更 | 内容 |
|---|---|---|
| `crates/runtime-host/src/relay.rs` | +470 | `PreparedInnerBindings`、`prepared_revision` 字段、`prepare_inner_bindings()`、`bind_prepared()`、6 条测试 |
| `crates/runtime-host/src/host.rs` | +21 −1 | `sync_connection_relay` 改两段式，补 doc 注释 |
| `crates/runtime-host/src/lib.rs` | +1 −1 | 导出行补 `PreparedInnerBindings` |

**实测**（WSL Ubuntu-24.04，cargo 1.100.0，全程 `--offline`）：

```
relay 定向           18 passed   RELAY_EXIT=0
runtime-host 全量   124 passed   RH_TEST_EXIT=0
daemon-server   7 + 4 + 1(+1 ignored) + 1   DS_TEST_EXIT=0
Clippy --all-targets -D warnings            CLIPPY_EXIT=0
```

`runtime-host` 从基线 123 增至 124，增加的就是新增的跨 API 一致性测试。

**六条测试对应你的四条要求**：

| 你的要求 | 测试 | 断言方式 |
|---|---|---|
| inner 占用不进绑定 | `occupied_inner_port_fails_before_binding` | 用 squatter 占住 inner 并固定进缓存，断言桥 bind 必失败、`relay.listeners` 为空、外部端口可再绑 |
| 桥启动失败 | `bridge_and_probe_failures_leave_external_listeners_closed`（bridge 分支） | 替身闭包返回 `Err`，断言宿主不调 `bind_prepared`、`listeners` 为空 |
| 探测失败 | 同上（probe 分支） | 同上 |
| 陈旧配置版本被拒绝 | `stale_config_revision_is_refused_without_binding` | prepare 4 → prepare 9 → `bind_prepared(&4)` 返 `false`、`listeners` 为空 |
| （正向对照） | `current_config_revision_binds_the_prepared_mapping` | 当前 revision 绑定成功、`listeners` 恰 1、外部可连、绑定 inner 与 `targets()[0].1` 一致 |
| （映射单源本身） | `prepare_inner_bindings_never_opens_an_external_listener` | 准备后 `listeners` 为空 + 外部端口可再绑 |
| （落点 2 核心不变量，本轮补） | `bridge_configuration_and_host_mapping_share_one_mapping` | `rewrite_inbounds` 与 `prepare_inner_bindings` 在「先桥后宿主」「先宿主后桥」**两向**给出同一 inner 端口 |

最后一条是我自认必须补的：落点 2 的前提是「桥配置用的端口 = 宿主探测/绑定用的端口」，此前只有单侧断言，等于没证明。补上后才算闭环。

**过程中修掉两个自己的缺陷**，一并报告：

1. 前两条测试初稿写成了 `if let Ok(prepared) = prepared { ... }` 和 `let bridge_failed = true;` 这类**空转断言**，拿不到任何证据。已改为对 `relay.listeners` 为空、外部端口可再绑的确定性断言。
2. `ErrorCode` 未实现 `Debug`，`.expect()` / `panic!` 编译失败（E0277 ×2）。改用 `match` / `if is_err()`，**未给 `ErrorCode` 加 `Debug` 派生**，避免动公开契约。

**未改（逐项确认）**：`daemon-server/src/main.rs`、`service.rs`、`runtime-host/src/recovery.rs`、`daemon-server/src/linux_runtime.rs`、公开 DTO、IPC 契约、`ErrorCode` 枚举、`Cargo.toml`/`Cargo.lock`、`native/**`、`services/linux/**`。**未合 main、未结卡**。

---

## 二、请确认的六项（逐项回「同意」或给出修改）

### C-1　本轮 3 文件是否放行

请确认这三处改动：`relay.rs`（新增类型与两个方法 + 6 测试）、`host.rs`（`sync_connection_relay` 两段式）、`lib.rs`（导出行）。

一个你可能要挑的点：**我把 `prepared_revision` 放在 `ConnectionRelay` 上，而不是让调用方自己持有 revision 比对**。理由是调用方（`host.rs`）只管传入当前 `config_revision`，门控在 relay 内部收口，避免将来多一个调用方就多一处比对逻辑。如果你要求把比对留在调用方，我改。

### C-2　`sync_connection_relay` 失败路径的处理是否接受

映射准备失败时我选择：**先 `relay.stop()`（摘除全部现有监听），再按既有去重逻辑记一次 `CoreStartFailed`**。

即「配置变更后若新映射准备不出来，宁可全断也不保留旧监听」。这是偏保守的选择。反向做法是保留旧监听继续服务、只在日志告警。我选了前者，理由是配置已变更而新映射不可用时，旧监听对应的 inner 端口已不再被桥占用，留着只会连接必败。若你要后者，我改。

### C-3　`bind_prepared` 的公开签名

```rust
pub async fn bind_prepared(&self, prepared: &PreparedInnerBindings) -> bool
```

返回 `bool` 而非 `Result`。理由是：内部三条失败（closing / 陈旧 revision / 无 runtime）在调用方看来都是「没绑成」，不需要区分；`bind_listener` 部分失败也只置 `healthy = false` 继续绑其余地址。若你要求区分「陈旧拒绝」与「绑定失败」以便上层做不同处理，我改 `Result`。

### C-4　剩余四项是否现在确认文件与函数

这四项**本轮未动**，等你确认具体位置：

| 项 | 我实查到的位置 | 我打算怎么改 |
|---|---|---|
| Linux 退出码 0–9 | `main.rs:128-136`，现为 `Err(code) => { report(code); ExitCode::FAILURE }` | 新增 `#[cfg(target_os="linux")]` 分支做 `ErrorCode → 0..9` 分类；**Windows 分支原样保留**。另需 PC-10 一次会签 |
| 非回环拒绝 | `service.rs:271-273`，`resolve_core_path` 内 `if !cfg!(windows) { return Err(IncompatibleVersion); }` | 收敛为「仅当配置为非回环地址时拒绝」，回环放行 |
| 门控收敛 | `recovery.rs:279-281`（`open_daemon` 内 `if !cfg!(windows)`） | 收敛到 Linux 桥启动分支，**不是简单删平台门**（第六轮 Q5 已明确） |
| 可选符号装载 + 启桥/探测 | `linux_runtime.rs`，`AbiV2Symbols` 需增字段 | 装载 `PC04ABI_v2_config_from_json` 为可选；按 `prepared.inner_addresses()` 做有界探测 |

**请逐项给出「确认文件与函数」或「改为 X」。** 未确认的我一行不动。

### C-5　PC-10 会签的时点

S-3/S-4 的结论是「PC-10 先落共用骨架，R2 后接共用入口」。`platform.rs`、`platform/linux.rs`、`run_service_with_options` 我实查**至今均不存在**，PC-10 仍 `todo`、未认领。

**问题**：C-4 的退出码一项依赖 `main.rs`，而 `main.rs` 又依赖 PC-10 的骨架。是继续等 PC-10，还是先把退出码分类写成不依赖 `platform.rs` 的独立函数（放 `service.rs` 或新文件）先落地？

我的倾向：**等 PC-10**。理由是退出码分类一旦先落在临时位置，PC-10 落骨架后必然要搬一次，而搬动会触碰共用入口，等于把「一次会签」变成「两次会签」。但如果你希望路线图上前进一格，我可以先写不接线的纯函数 + 单测。

### C-6　桥产物是否到位

**当前仍缺，四项缺项责任在桥所有者**，本轮状态未变：

1. `xray-676eaf66.tar.gz`（1,318,088 B，sha256 `3932cefe…ef033`）全盘不存在
2. 打补丁后的 xray 源码（`pc04b-gomodcache` 内仅 `.lock` 无实体；探测 zip 解出仅 11 个 `.go`，`infra/`、`app/router/` 缺失，`RouteView` 命中 0 → 未打补丁）
3. 桥 `.so`（全盘无 `libpc04_abi.so`）
4. WSL 内 Go（Windows 侧 `go1.27.4` 非 Linux 目标平台）

**影响**：真实 SOCKS5/HTTP CONNECT 转发、三条**真实**失败路径（真实桥启动失败、真实探测超时、真实端口竞争）都跑不了。本轮六条测试全是替身，证明的是**门控逻辑**，不是**真实转发**。

请不要把本轮证据当作转发验证。转发与三条真实路径，等桥产物到位后我再交一轮。

---

## 三、压缩版（一段话，可粘贴）

> PC-19a R2 宿主侧代码送审。分支 `agent/workbuddy/pc19a` 从 `434554b` 前进到 **`b732f26`**，已推 Gitee 并核验远端一致；共享仓本件 `bdaaf1a`，双远端一致。按 S-2 签认的落点 2，只做「映射单源 + 版本化门控」：新增 `PreparedInnerBindings`（携带 `config_revision` 与 `(外部地址, inner 端口)` 对，**不含 `InboundSpec`**，`daemon-server` 无需依赖 `plugin-xray`）、`ConnectionRelay.prepared_revision: AtomicU64`、`prepare_inner_bindings()`（**全程不绑监听**，复用 `inner_port()` 缓存保证桥配置/探测/绑定同一映射）、`bind_prepared()`（closing / 陈旧 revision / 无 runtime 三重门控，命中即返 `false` 且不碰 listener）；`host.rs` 的 `sync_connection_relay` 改「先 prepare（失败即 `relay.stop()` + 去重记 `CoreStartFailed`）→ 再 bind_prepared」。改动 3 文件 +492/−2。**六条替身测试**覆盖你要求的四条：inner 占用、桥启动失败、探测失败三者均不进绑定，陈旧 revision 被拒；另加正向对照，以及本轮自补的**跨 API 一致性**测试（`rewrite_inbounds` 与 `prepare_inner_bindings` 双向给出同一 inner 端口，这是落点 2 成立的前提，此前只有单侧断言等于没证明）。门禁：relay 18 / runtime-host 124 / daemon-server 7+4+1(+1 ignored)+1 / Clippy `-D warnings` 全绿。过程中修掉自己两个缺陷：初稿两条测试是空转断言（已改确定性断言）、`ErrorCode` 无 `Debug` 致编译失败（改 `match`，未加派生以免动契约）。**未改** `main.rs`、`service.rs`、`recovery.rs`、`linux_runtime.rs`、公开 DTO、IPC、`ErrorCode`、`Cargo.toml|lock`、`native/**`、`services/linux/**`；未合 main、未结卡。**请确认六项**：C-1 三文件放行；C-2 映射失败时「全断不留旧监听」是否接受；C-3 `bind_prepared` 返 `bool` 是否够；C-4 剩余四项（`main.rs:128-136` 退出码、`service.rs:271-273` 非回环、`recovery.rs:279-281` 门控收敛、`linux_runtime.rs` 符号装载）逐项确认文件与函数；C-5 退出码是否等 PC-10 骨架（`platform.rs` 实查至今不存在，我倾向等）；C-6 桥四项产物仍未到位，**本轮六条测试是替身，不构成真实转发证据**。

---

## 四、边界声明

- 未合 main、未结卡；PC-19a 保持 `doing`，本轮仅带 R2 子范围。
- 未改公开 DTO、IPC 契约、`ErrorCode` 枚举。
- 未改 `Cargo.toml` / `Cargo.lock`（无新增依赖）。
- 未改 `native/**`（桥侧零改动，等桥所有者签认）、`services/linux/**`（等 E1/E2 放行）。
- Windows 前台与现有脚本退出码行为**未受影响**：`main.rs`、`service.rs` 一行未动。
- R1 密钥未入 Git；R2 未向全局或用户级位置安装任何依赖；WSL 内构建全程 `--offline`，无网络拉取。
