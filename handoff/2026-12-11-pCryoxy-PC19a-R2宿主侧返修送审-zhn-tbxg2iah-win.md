# PC-19a R2 宿主侧返修送审（b732f26 退回后）

- 送审人：zhn-tbxg2iah-win（PC-19a R2 宿主负责人）
- 日期：2026-12-11
- 分支：`agent/workbuddy/pc19a`
- 被退回提交：`b732f26e18e05c770262e95bb26a10e2a8a0a0f0`
- **返修提交：`f8628a3dcf719efa301b2c0f199050b572fc6812`**
- 已推 Gitee：`b732f26..f8628a3`
- 基线：`434554b`（第八轮送审）

---

## 1. 两项 P1 的处置

### 1.1 [P1] 准备结果不能证明仍可绑定 —— 已改

**我的原实现错在哪**（按你的指摘逐条确认）：

| 你的指摘 | 成立 | 我的原实现 |
|---|---|---|
| `prepared_revision` 记录的是「最近一次成功准备」，不能证明这份映射仍可绑定 | 是 | 只比较 `config_revision` 大小，两份不同映射可同版本，无法分辨 |
| `prepare_inner_bindings()` 不受 lifecycle 锁约束 | 是 | 完全无锁，可在 `bind_prepared` 持有锁的任意时刻插入 |
| `bind_prepared()` 在等待旧任务退出**前**检查一次版本，等待结束后**只检查 closing** | 是 | 正是如此，窗口就在 await 两侧 |
| `stop()` 不作废准备结果 | 是 | `stop()` 只摘监听，不动任何版本状态 |
| 另一个 relay 实例也可接受它未生成的映射 | 是 | `config_revision` 是两个实例都可能出现的数字 |

**改法**：把「配置版本」升级为**票据**，票据记录三项身份，绑定时三要素全等才算有效。

```rust
pub struct PreparedInnerBindings {
    relay_id: u64,          // 铸票的 relay 实例（进程内单调递增）
    start_generation: u64,  // 铸票时的启动代次（每次 stop() 递增）
    ticket: u64,            // 单调票号（每次 prepare 递增，立刻作废旧票）
    config_revision: u64,
    targets: Vec<(SocketAddr, u16)>,
}
```

```rust
fn ticket_is_current(&self, prepared: &PreparedInnerBindings) -> bool {
    prepared.relay_id == self.relay_id
        && prepared.start_generation == self.start_generation.load(Ordering::Acquire)
        && prepared.ticket == self.prepared_ticket.load(Ordering::Acquire)
}
```

`stop()` 现在在同一把 lifecycle 锁内递增代次，因此 stop 之前铸的票永久失效：

```rust
pub async fn stop(&self) {
    let _lifecycle = self.lifecycle.lock().await;
    self.start_generation.fetch_add(1, Ordering::AcqRel);
    self.stop_listeners().await;
}
```

**失效与最终绑定受同一同步约束**：`bind_prepared` 全程持 `lifecycle` 锁，并**在 await 之后重新校验**：

```rust
let _lifecycle = self.lifecycle.lock().await;
if *self.closing.borrow() || !self.ticket_is_current(prepared) {
    return Err(BindError::Superseded);
}
// ... 摘除不再需要的监听 ...
for task in removed { let _ = task.await; }
// 等待结束后再校验一次 —— 这是 b732f26 缺的那一步
if *self.closing.borrow() || !self.ticket_is_current(prepared) {
    return Err(BindError::Superseded);
}
```

### 1.2 [P1] 替身没有驱动产品门控 —— 已改

**我的原实现错在哪**：测试自己写 `let start_bridge = |_| ...; let probe_inner = |_| ...;`，再由测试自己的 `if ready.is_ok() { relay.bind_prepared(...) }` 决定绑不绑。生产代码漏掉探测，这两条测试照样绿。

**改法**：把「启桥 → 探测 → 绑定」提成唯一的生产入口，测试只能通过实现 trait 来驱动它，无从绕过。

```rust
pub trait BridgeGate {
    fn start(&mut self, prepared: &PreparedInnerBindings)
        -> impl Future<Output = Result<(), ErrorCode>>;
    fn probe(&mut self, prepared: &PreparedInnerBindings)
        -> impl Future<Output = Result<(), ErrorCode>>;
}

pub async fn arm_gated<G: BridgeGate + ?Sized>(
    relay: &ConnectionRelay,
    prepared: &PreparedInnerBindings,
    gate: &mut G,
) -> Result<(), ArmError> {
    gate.start(prepared).await.map_err(|_| ArmError::BridgeStart)?;
    gate.probe(prepared).await.map_err(|_| ArmError::Probe)?;
    relay.bind_prepared(prepared).await.map_err(ArmError::Bind)
}
```

`linux_runtime.rs` 后续只需实现 `BridgeGate` 并调用 `arm_gated`，与测试走同一条路径。

### 1.3 三处返修细节与你的 C-2/C-3 对应

- **C-2 按活动配对判断**：陈旧票据被拒时**不触碰任何 listener**。原实现里 `bind_prepared` 会先按新映射摘除旧监听再绑，若票据已过期就等于用陈旧结果关掉了更新的有效监听——这正是你禁止的。现在版本校验放在最前，被拒即返回，监听原封不动（`stale_ticket_is_refused_without_touching_newer_listeners` 断言新监听仍在服务）。
- **C-3 内部 Result**：`BindError{Superseded, BindFailed}` 与 `ArmError{BridgeStart, Probe, Bind(BindError)}` 只在 `runtime-host` 内部，未扩展 `ErrorCode`/IPC。绑定多个端口中途失败会**回滚本次已开的监听**。
- **C-1 恢复 Windows 路径**：`host.rs` 的 `sync_connection_relay` 已完全恢复为 `relay.sync()` 单调用，相对基线只剩 6 行注释说明「Linux 走 `arm_gated`」。新门控只服务 Linux R2。

---

## 2. 变更面

```
$ git diff --stat b732f26..f8628a3
 crates/runtime-host/src/host.rs  |  26 +-
 crates/runtime-host/src/lib.rs   |   5 +-
 crates/runtime-host/src/relay.rs | 711 ++++++++++++++++++++++++++++-----------
 3 files changed, 529 insertions(+), 213 deletions(-)

$ git diff --stat 434554b..f8628a3          # 相对第八轮基线
 crates/runtime-host/src/host.rs  |   6 +
 crates/runtime-host/src/lib.rs   |   5 +-
 crates/runtime-host/src/relay.rs | 797 +++++++++++++++++++++++++++++++++++++++
 3 files changed, 807 insertions(+), 1 deletion(-)
```

`host.rs` 相对基线**只剩 6 行注释**，逻辑零改动，可据此核 C-1 是否落实。

`git diff --check` 通过。

---

## 3. 测试：23 项，且做过变异验证

relay 定向 23 passed（上轮 18 → 本轮 23，净增 5 项；其中 4 项为新增，另因拆分为 `bridge_start_failure_*` 与 `probe_failure_*` 两条）。

| 测试 | 覆盖 |
|---|---|
| `prepare_inner_bindings_never_opens_an_external_listener` | 准备不开监听 |
| `occupied_inner_port_fails_before_binding` | inner 占用 → `ArmError::BridgeStart` |
| `bridge_start_failure_never_reaches_binding` | 启桥失败 → 探测未执行、无监听 |
| `probe_failure_never_reaches_binding` | **启桥成功但探测失败** → 无监听 |
| `stale_ticket_is_refused_without_touching_newer_listeners` | 陈旧票被拒不关新监听 |
| `armed_mapping_installs_the_prepared_inner_port` | 成功时探测地址与**实际安装**的 inner 端口均来自同一映射 |
| `ticket_superseded_while_retiring_listeners_never_binds` | **等待旧监听退出期间**准备新票 → 旧票不绑 |
| `stop_inside_the_retire_window_invalidates_the_pending_ticket` | **等待期间** stop 递增代次 → 待绑票据失效 |
| `stopped_relay_refuses_to_reopen_with_an_old_ticket` | stop 后旧票不能重开端口 |
| `ticket_from_another_relay_is_refused` | 别的 relay 铸的票不认 |
| `bridge_configuration_and_host_mapping_share_one_mapping` | 桥配置与宿主映射双向同端口 |

### 竞态窗口如何确定性命中

「等待旧监听退出时版本变化」这条，如果只靠 `prepare` 抢在 `await` 前后执行，实际很难命中窗口（我第一次的写法就是票在等待**之前**就已作废，根本没进窗口，属于假测试）。因此在 `bind_prepared` 的 await 之后、复检之前加了一个**仅 `#[cfg(test)]` 存在**的钩子，由测试在该窗口内精确插入动作：

```rust
#[cfg(test)]
type RetireHook = Box<dyn Fn(&ConnectionRelay) + Send + Sync>;

// bind_prepared 内，await 之后：
#[cfg(test)]
{
    if let Some(hook) = self.await_retire_hook.lock()....take() {
        hook(self);
    }
}
```

生产构建无此字段（`#[cfg(test)]` 排除）。

### 变异验证（证明测试真的能抓缺陷）

| 变异 | 预期变红 | 实测 |
|---|---|---|
| 删掉 await 之后的复检 | 两条窗口测试 | `ticket_superseded_while_retiring_listeners_never_binds`、`stop_inside_the_retire_window_invalidates_the_pending_ticket` **FAILED**（21 passed / 2 failed） |
| `arm_gated` 中跳过 `probe` | 探测失败用例 | `probe_failure_never_reaches_binding`、`armed_mapping_installs_the_prepared_inner_port` **FAILED**（21 passed / 2 failed） |

两处变异均已还原，`grep -c MUTATION` = 0。

---

## 4. 复现命令与实测输出

```bash
cd ~/source/pCryoxy.wt/workbuddy-pc19a
git fetch origin && git checkout f8628a3dcf719efa301b2c0f199050b572fc6812
export PATH="/home/zhn_x/.local/bin:$HOME/.cargo/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
export CARGO_NET_OFFLINE=true && unset RUSTUP_TOOLCHAIN
cargo test --offline -p runtime-host --lib relay::
cargo test --offline -p runtime-host
cargo test --offline -p pcryoxy-daemon
cargo clippy --offline -p runtime-host -p pcryoxy-daemon --all-targets -- -D warnings
```

```
relay 定向          ok. 23 passed; 0 failed        RELAY_EXIT=0
runtime-host 全量   ok. 129 passed; 0 failed       RH_TEST_EXIT=0
daemon-server       ok. 4 / 1(+1 ignored) / 1 / 7  DS_TEST_EXIT=0
Clippy -D warnings  Finished dev profile           CLIPPY_EXIT=0
```

`runtime-host` 从 124 → 129（+5）。`linux_abi_smoke` 的 1 ignored 仍因缺 Go 1.27.4 与补丁版 Xray 离线缓存（C-6，桥所有者承接）。

---

## 5. 对 C-4 / C-5 / C-6 的回应

- **C-4 `main.rs`**：按 C-5 本轮**不接临时 `main.rs`**，等 PC-10 骨架与一次会签。退出码分类未写。
- **C-4 `service.rs` 的 `resolve_core_path()`**：**接受你的纠正**。我原计划把它改成回环校验是错的——那里是平台门（非 Windows 直接 `IncompatibleVersion`），改成回环校验会破坏其原意。D5「Linux 首版强制 `allow_lan=false` + `lan_port_enabled=false`」应落在 **Linux 服务设置入口**并覆盖后续设置变更。本轮未改该文件。
- **C-4 `recovery.rs`**：按你的裁定等 Linux 桥调用链明确后再接，Windows 独立核校验路径保留。本轮未改。
- **C-4 `linux_runtime.rs`**：本轮交付的 `BridgeGate` + `arm_gated` 就是「隔离的编排替身方案」；正式可选符号装载等 ABI 会签，实际探测将使用同一份 `PreparedInnerBindings`。文件本身未改。
- **C-6 桥产物**：确认由桥所有者承接。本轮**未等产物**，门控与测试已完成。

---

## 6. 关于 macOS 复跑失败

你提到在 macOS 离线复跑时构建在 `secure-store` 平台分支处失败、未执行到 relay 测试。本轮 WSL 通过数仍以本记录为准；我在 WSL 上重跑了一遍完整四段，输出见 §4。若你需要在别的平台复核，建议至少覆盖 `cargo test -p runtime-host --lib relay::` 这一条，因为它不触达 `secure-store` 的平台分支。

---

## 7. 边界

- 未合 main、未结卡；PC-19a 仍 `doing`。
- 未改公开 DTO、IPC 契约、`ErrorCode` 枚举、`Cargo.toml`/`Cargo.lock`、`native/**`、`services/linux/**`。
- `main.rs`、`service.rs`、`recovery.rs`、`linux_runtime.rs` 一行未动。
- Windows 前台与现有脚本退出码行为未受影响（`sync()` 已恢复原调用）。
- 未安装依赖到全局或用户级位置；WSL 构建全程 `--offline`。
