# PC-19a R2 宿主侧代码送审（第一版）

- 送审人：zhn-tbxg2iah-win（PC-19a R2 宿主负责人）
- 日期：2026-12-11
- 项目：`pCryoxy`（Gitee `ParvaUltra/pCryoxy`）
- 工作树：`~/source/pCryoxy.wt/workbuddy-pc19a`（与 PC-10 分开）
- 分支：`agent/workbuddy/pc19a`
- 基线提交：`434554b81de9adf74d7f239849eb29d3e179d22e`（第八轮送审）
- **送审提交：`b732f26e18e05c770262e95bb26a10e2a8a0a0f0`**
- 远端已推送：`git ls-remote origin agent/workbuddy/pc19a` → `b732f26e18e05c770262e95bb26a10e2a8a0a0f0`（`3ba8c70..b732f26`）
- 工作树状态：干净（`git status --porcelain` 输出 0 行）

---

## 1. 本轮范围（严格限定在已签认的宿主侧）

S-2 签认原文：「技术方案同意，按落点 2。宿主用 `rewrite_inbounds()` 准备绑定配置版本的映射，跨 crate 结果不暴露 `InboundSpec`；`linux_runtime.rs` 负责启桥与探测，宿主消费原映射绑定。配置变化时拒绝提交。」

S-3/S-4 与人类后续指令：「宿主侧签认完成后，先用替身验证『inner 占用、桥启动失败、探测失败』均不进入绑定，并验证陈旧配置版本会被拒绝。这些测试证明门控行为。」

**本轮只交「映射单源 + 版本化门控 + 替身测试」这一块，共 3 个文件、492 插入 2 删除。**

未触碰（逐项确认）：

| 文件 / 对象 | 状态 |
|---|---|
| `crates/daemon-server/src/main.rs` | 未改（退出码 0–9 待 PC-10 会签） |
| `crates/daemon-server/src/service.rs` | 未改（非回环拒绝待宿主所有者确认） |
| `crates/runtime-host/src/recovery.rs` | 未改（`:279-281` 收敛待确认） |
| `crates/daemon-server/src/linux_runtime.rs` | 未改（可选符号装载 + 启桥/探测编排待确认） |
| 公开 DTO / IPC 契约 | 未改 |
| `ErrorCode` 枚举 | 未改（仅使用既有 `CoreUnavailable`） |
| `Cargo.toml` / `Cargo.lock` | 未改 |
| `native/**` | 未改 |
| `services/linux/**` | 未改 |

---

## 2. 精确 SHA 与提交结构

```
b732f26e18e05c770262e95bb26a10e2a8a0a0f0
```

两个提交，父提交链完整：

```
b732f26  test(pc19a): 固化桥配置与宿主映射共用同一 inner 端口
3ba8c70  feat(pc19a): 宿主侧 inner 映射单源与版本化绑定门控
434554b  docs(pc19a): 落第七轮裁定 C1-C5 与落点2，合并白名单行并移出 sysusers   ← 基线
```

`git rev-parse 3ba8c70^` = `434554b81de9adf74d7f239849eb29d3e179d22e`。

---

## 3. 实际文件差异

```
$ git diff --stat 434554b..b732f26
 crates/runtime-host/src/host.rs  |  22 +-
 crates/runtime-host/src/lib.rs   |   2 +-
 crates/runtime-host/src/relay.rs | 470 +++++++++++++++++++++++++++++++++++++++
 3 files changed, 492 insertions(+), 2 deletions(-)

$ git diff --numstat 434554b..b732f26
21      1       crates/runtime-host/src/host.rs
1       1       crates/runtime-host/src/lib.rs
470     0       crates/runtime-host/src/relay.rs
```

完整差异导出：`git diff 434554b..b732f26`，569 行，sha256 `20ba9eae9d7d5ddae2b082e4ec0a899d1022e8a7e646af21a8870a47e02a7450`。

### 3.1 `relay.rs`：`PreparedInnerBindings`（+48 行，新增于 `ActiveListener` 之后）

```rust
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct PreparedInnerBindings {
    config_revision: u64,
    targets: Vec<(SocketAddr, u16)>,
}
```

对外只暴露：`config_revision()`、`targets()`、`inner_port(external)`、`inner_addresses()`、`len()`、`is_empty()`。

- `targets` 是 `(外部绑定地址, inner 回环端口)` 顺序对，**不含 `InboundSpec`**，`daemon-server` 无需依赖 `plugin-xray`。
- `inner_addresses()` 直接产出探测要连的 `127.0.0.1:<inner>` 序列，`linux_runtime.rs` 的探测循环不需要再自行拼装地址。

### 3.2 `relay.rs`：`ConnectionRelay` 新字段与两个方法（+112 行）

```rust
pub struct ConnectionRelay {
    ...
    /// Revision of the newest prepared mapping; binding an older mapping is
    /// refused so a superseded configuration can never open a listener.
    prepared_revision: AtomicU64,
}
```

```rust
pub fn prepare_inner_bindings(
    &self,
    settings: &CoreSettingsDto,
    config_revision: u64,
) -> Result<PreparedInnerBindings, plugin_sdk::public_dto::ErrorCode>
```

- 遍历 `relay_bindings(settings)`，对每个外部端口调既有私有 `inner_port(external, &avoid)`。
- `inner_port` 走 `std::net::TcpListener::bind((127.0.0.1, 0))` 取端口后**立即析构释放**，不占用 inner 端口；结果缓存在 `inner_ports: HashMap<u16, u16>`，这正是「桥配置、探测、绑定消费同一映射」的物理依据。
- 分配失败（32 次尝试耗尽）返 `ErrorCode::CoreUnavailable`。
- 末尾 `prepared_revision.fetch_max(config_revision, Ordering::Relaxed)` 抬高门槛。
- **全程不调用 `bind_listener`，不触碰 `listeners`。**

```rust
pub async fn bind_prepared(&self, prepared: &PreparedInnerBindings) -> bool
```

门控顺序（任一命中即 `return false`，且**不绑任何监听**）：

1. `*self.closing.borrow()` → relay 正在关闭
2. `prepared.config_revision < self.prepared_revision.load(Relaxed)` → **陈旧配置版本拒绝**
3. `tokio::runtime::Handle::try_current()` 失败 → 无 runtime

通过后：先摘除不再需要的监听并 `await` 其任务（保证 OS socket 关闭），再对 `desired` 中尚未存在的地址 `bind_listener` + `runtime.spawn(accept_loop(...))`。`bind_listener` 失败的地址置 `healthy = false` 并 `continue`，不阻断其余地址。

### 3.3 `relay.rs`：6 条测试（+310 行）

| 测试 | 对应签认要求 |
|---|---|
| `prepare_inner_bindings_never_opens_an_external_listener` | 映射准备本身不开监听（`listeners` 为空 + 外部端口可再绑） |
| `occupied_inner_port_fails_before_binding` | **inner 端口占用**：用 squatter 占住 inner，先固定进 `inner_ports` 缓存使碰撞确定，再断言桥启动时 `bind` 必然失败、`listeners` 为空、外部端口可再绑 |
| `bridge_and_probe_failures_leave_external_listeners_closed` | **桥启动失败 / 探测失败**两条路径，用 `start_bridge`/`probe_inner` 替身闭包驱动，各自断言 `listeners` 为空、外部端口可再绑 |
| `stale_config_revision_is_refused_without_binding` | **陈旧配置版本被拒绝**：revision 4 之后 prepare 9，`bind_prepared(&4)` 返 `false` 且 `listeners` 为空 |
| `current_config_revision_binds_the_prepared_mapping` | 正向对照：当前 revision 确实绑定，`listeners` 恰为 1，外部可连，且绑定用的 inner 与 `targets()[0].1` 一致 |
| `bridge_configuration_and_host_mapping_share_one_mapping` | **落点 2 的核心不变量**：`rewrite_inbounds` 交给桥的端口与 `prepare_inner_bindings` 交给宿主的端口，在「先桥后宿主」和「先宿主后桥」两个方向上都相同 |

> 说明：前两条初稿曾写成「若失败则…」和 `let bridge_failed = true;` 的空转断言，已在本轮改为对 `relay.listeners` 与端口可再绑的确定性断言，否则不构成门控证据。

### 3.4 `host.rs`：`sync_connection_relay` 改为两段式（+21 −1）

```rust
relay.set_labels(OutboundLabels::build(self.snapshot.as_snapshot()));
let prepared = match relay.prepare_inner_bindings(
    &self.state.core_settings,
    self.state.config_revision,
) {
    Ok(prepared) => prepared,
    Err(_) => {
        relay.stop().await;
        if !self.relay_failed {
            self.log(RuntimeLogRecord::CoreStartFailed);
        }
        self.relay_failed = true;
        return;
    }
};
let healthy = relay.bind_prepared(&prepared).await;
```

- 映射准备失败时**先 `relay.stop()`**（摘除全部监听），再按既有「只记一次 `CoreStartFailed`」的去重逻辑记录。
- 原来的一句 `relay.sync(&settings)` 被替换；`sync()` 方法本身**保留未动**，仍被 `relay_sync_and_stop_release_ports_before_returning` 测试使用，未删除公开方法。
- doc 注释补充了「准备与绑定分离」的理由与失败路径语义。

### 3.5 `lib.rs`：导出行（+1 −1）

```diff
-pub use relay::{CONNECTION_LOG_CAPACITY, ConnectionLog, ConnectionRelay};
+pub use relay::{CONNECTION_LOG_CAPACITY, ConnectionLog, ConnectionRelay, PreparedInnerBindings};
```

---

## 4. 复现命令

环境：WSL2 `Ubuntu-24.04`，`rustc/cargo 1.100.0`，离线（`CARGO_NET_OFFLINE=true`、`--offline`），`cc` 指向 `zig cc 0.16.0`（`/home/zhn_x/.local/bin/cc`）。

```bash
cd ~/source/pCryoxy.wt/workbuddy-pc19a
git fetch origin && git checkout b732f26e18e05c770262e95bb26a10e2a8a0a0f0

export PATH="/home/zhn_x/.local/bin:$HOME/.cargo/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
export CARGO_NET_OFFLINE=true
unset RUSTUP_TOOLCHAIN

# 1. relay 定向（新增 6 项 + 既有 12 项）
cargo test --offline -p runtime-host --lib relay::

# 2. runtime-host 全量
cargo test --offline -p runtime-host

# 3. daemon-server 全量
cargo test --offline -p pcryoxy-daemon

# 4. Clippy 严格
cargo clippy --offline -p runtime-host -p pcryoxy-daemon --all-targets -- -D warnings
```

Git Bash 下调用 WSL 需规避路径转换：`MSYS2_ARG_CONV_EXCL='*' MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash -c '<上面的命令>'`。

---

## 5. 实测输出

### 5.1 relay 定向测试

```
test relay::tests::stale_config_revision_is_refused_without_binding ... ok
test relay::tests::bridge_configuration_and_host_mapping_share_one_mapping ... ok
test relay::tests::relay_sync_and_stop_release_ports_before_returning ... ok
test relay::tests::bridge_and_probe_failures_leave_external_listeners_closed ... ok
test relay::tests::http_targets_are_extracted_from_connect_uri_and_host_header ... ok
test relay::tests::current_config_revision_binds_the_prepared_mapping ... ok
test relay::tests::core_access_tail_attributes_complete_lines_and_truncates_once_drained ... ok
test relay::tests::occupied_inner_port_fails_before_binding ... ok
test relay::tests::prepare_inner_bindings_never_opens_an_external_listener ... ok
test relay::tests::access_lines_yield_loopback_source_and_outbound_tag ... ok
test relay::tests::outbound_labels_translate_tags_without_guessing ... ok
test relay::tests::source_ip_omits_loopback_and_canonicalizes_mapped_ipv4 ... ok
test relay::tests::capacity_evicts_finished_entries_first_and_clear_empties_memory ... ok
test relay::tests::aborted_upstream_is_recorded_as_error_with_partial_bytes ... ok
test relay::tests::saturated_access_queue_drops_disk_line_without_waiting_for_consumer ... ok
test relay::tests::tcp_and_udp_records_persist_the_non_loopback_peer ... ok
test relay::tests::socks5_lifecycle_counts_exact_bytes_and_never_logs_credentials ... ok
test relay::tests::udp_association_logs_each_destination_with_payload_bytes_and_core_outbound ... ok
test result: ok. 18 passed; 0 failed; 0 ignored; 0 measured; 106 filtered out; finished in 0.11s
RELAY_EXIT=0
```

### 5.2 runtime-host 全量

```
running 124 tests
...
test result: ok. 124 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.37s
RH_TEST_EXIT=0
```

（较上一版 123 增加 1，即新增的跨 API 一致性测试。）

### 5.3 daemon-server 全量

```
# --lib
test tests::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership ... ok
test service::tests::startup_failure_quiesces_and_joins_only_started_modules_in_reverse_order ... ok
test tests::idempotence_and_single_use_confirmation_are_scoped_to_the_authenticated_connection ... ok
test ipc::tests::native_ipc_denies_unverified_peer_before_dispatch_and_rebinds ... ok
test linux_runtime::tests::sealed_memfd_blocks_in_place_writes_and_source_replacement ... ok
test tests::lagging_subscriber_resyncs_and_idle_expired_session_is_disconnected ... ok
test tests::traffic_tick_runs_outside_gateway_lock_and_blocking_drain_gates_writer_unlock ... ok
test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out

# tests/lifecycle.rs
test writer_guard_and_std_try_lock_are_mutually_exclusive ... ok
test another_process_cannot_take_or_remove_the_writer_lock ... ok
test damaged_pointer_and_orphaned_vault_are_never_reinitialized ... ok
test recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind ... ok
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

> 上一版此处误记为 `tests/ipc_contract.rs`。实查该文件不存在（`crates/daemon-server/tests/` 仅 `lifecycle.rs`、`linux_abi_smoke.rs`、`thin_client.rs`）；上面的 `service::tests::startup_failure_*` 与 `ipc::tests::native_ipc_*` 均在 **`src/lib.rs` 的 7 项单元测试**内，不属独立集成测试文件。

```
# tests/linux_abi_smoke.rs
test rust_loads_offline_abi_v2_and_go_client_verifies_uid_and_tickets ... ignored,
     requires WSL Go 1.27.4 + Zig 0.16.0 + patched Xray v26.11.9 offline cache
test load_verified_rejects_sha256_mismatch_and_non_regular_files ... ok
test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured

# tests/thin_client.rs
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured

DS_TEST_EXIT=0
```

`linux_abi_smoke` 的 `ignored` 项在本机属**预期**，原因见第 6 节。

### 5.4 Clippy 严格

```
    Checking runtime-host v0.1.0 (.../crates/runtime-host)
    Checking pcryoxy-daemon v0.1.0 (.../crates/daemon-server)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 7.52s
CLIPPY_EXIT=0
```

---

## 6. 本轮实测能证明什么、不能证明什么

### 能证明（替身层面，不依赖真桥）

1. `prepare_inner_bindings` 自身**不产生任何外部监听**（`relay.listeners` 为空 + 外部端口可被再次 bind）。
2. inner 端口被他人占用时，桥启动在 bind 阶段必然失败，宿主**不进入绑定**，外部端口保持关闭。
3. 桥启动失败、inner 探测失败两种情形，宿主都**不调用 `bind_prepared`**，外部端口保持关闭。
4. 陈旧 `config_revision` 的映射被 `bind_prepared` 拒绝，且拒绝发生在**任何 listener 操作之前**（`listeners` 为空）。
5. 当前 `config_revision` 正常绑定，绑定用的 inner 端口与映射中的一致。
6. `rewrite_inbounds`（桥侧）与 `prepare_inner_bindings`（宿主侧）在双向调用顺序下给出**同一 inner 端口**——这是落点 2 得以成立的前提。

### 不能证明（需真桥产物 / 需 Hyper-V）

- 真实 SOCKS5 与 HTTP CONNECT 转发；三条真实失败路径（真实桥启动失败、真实探测超时、真实端口占用竞争）的端到端表现。
- `main.rs` 退出码 0–9（未改，等 PC-10 会签）。
- `service.rs` 非回环拒绝（未改，等宿主所有者确认文件与函数）。
- `recovery.rs:279-281` 收敛到 Linux 桥启动分支（未改）。
- `linux_runtime.rs` 可选符号 `PC04ABI_v2_config_from_json` 装载与启桥/探测编排（未改）。
- `linux_abi_smoke::rust_loads_offline_abi_v2_and_go_client_verifies_uid_and_tickets` 仍 `ignored`：本机缺 Go 1.27.4 与打过补丁的 Xray 离线缓存，属 S-5 桥交付缺项，责任在桥所有者。

---

## 7. 待签认 / 待补齐

| 项 | 负责方 | 状态 |
|---|---|---|
| 本轮 3 文件逐文件范围确认 | 宿主所有者 | 待确认 |
| `main.rs` 退出码 0–9 限定 Linux systemd 入口 | 宿主所有者 + PC-10 一次会签 | 未开工 |
| `service.rs` 非回环拒绝 | 宿主所有者指定文件与函数 | 未开工 |
| `recovery.rs:279-281` 收敛 | 宿主所有者确认 | 未开工 |
| `linux_runtime.rs` 可选符号装载 + 启桥/探测编排 | 宿主所有者确认 | 未开工 |
| 桥 6 行 + C1–C5 会签（S-1） | 桥 / ABI 所有者 | 待签 |
| 校验过的 Linux amd64 `.so` + 源码/补丁/工具链/离线构建证据（S-5 四项缺项） | 桥所有者 | 待交 |
| E1/E2 三行（`pcryoxy-daemon.service`、`pcryoxy.tmpfiles`、`README.md`） | 人类放行 | 暂缓 |
| Hyper-V 验收机回填 + unit 联调 | MiniMax-M4 | 待机器就绪 |

---

## 8. 边界复核（供审核直接核）

- 未合 main：任务分支 `agent/workbuddy/pc19a`，主干未动。
- 未结卡：PC-19a 仍为 `doing`，本次仅带 R2 子范围。
- 未改公开 DTO / IPC / `ErrorCode` / `Cargo.toml|lock` / `native/**` / `services/linux/**`。
- Windows 前台与现有脚本退出码行为未受影响：`main.rs`、`service.rs` 一行未动。
- 密钥未入 Git（R1）；未安装任何依赖到全局或用户级位置（R2）。
