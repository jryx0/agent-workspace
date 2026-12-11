# PC-19a R2 宿主侧第九轮返修送审（票据同步 + 监听回滚）

- 项目仓：`C:\Users\Zhn_X\source\pCryoxy.wt\workbuddy-pc19a`
- 分支：`agent/workbuddy/pc19a`
- 送审提交：`2d0d8c3`（父 `f8628a3`，基线 `434554b`）
- 环境：WSL Ubuntu-24.04 / rustc 1.100.0 / 全程 `--offline`
- 时间：2026-12-11

## 1. 范围

相对 `434554b` 仍只动三文件，`git diff --check` 通过：

```
 crates/runtime-host/src/host.rs  |    6 +
 crates/runtime-host/src/lib.rs   |    5 +-
 crates/runtime-host/src/relay.rs | 1287 ++++++++++++++++++++++++++++++++++++++
 3 files changed, 1297 insertions(+), 1 deletion(-)
```

- `host.rs`：仅 6 行注释，`sync_connection_relay` 仍是 `relay.sync(&self.state.core_settings).await`，Windows 行为零改动。
- `lib.rs`：导出行补 `PrepareError`。
- `relay.rs`：本轮全部实质改动。

本轮相对 `f8628a3` 的增量集中在两处：`prepare_inner_bindings` / `ticket_is_current`（P1-1）与 `bind_prepared` 尾段 + `restore_retired` / `release_spawned`（P1-3）。

## 2. P1-1｜票据与最终绑定并入同一同步约束

### 2.1 铸票阶段拒绝旧版本

`prepare_inner_bindings` 现在先取 `lifecycle` 锁，再判版本，最后铸票：

```rust
pub async fn prepare_inner_bindings(
    &self, settings: &CoreSettingsDto, config_revision: u64,
) -> Result<PreparedInnerBindings, PrepareError> {
    let _lifecycle = self.lifecycle.lock().await;
    if config_revision < self.prepared_revision.load(Ordering::Acquire) {
        return Err(PrepareError::StaleRevision);
    }
    // …分配 inner 端口…
    self.prepared_revision.fetch_max(config_revision, Ordering::AcqRel);
    let ticket = self.prepared_ticket.fetch_add(1, Ordering::AcqRel).wrapping_add(1);
    Ok(PreparedInnerBindings { relay_id: self.relay_id, start_generation: …, ticket, config_revision, targets })
}
```

复审指出「先准备 9、再用旧设置准备 4，后者仍拿到最新票据」的路径，被这里的 `StaleRevision` 直接掐断：revision 4 拿不到票据，也就无从通过后续校验。

### 2.2 校验维度

```rust
fn ticket_is_current(&self, prepared: &PreparedInnerBindings) -> bool {
    prepared.relay_id == self.relay_id
        && prepared.start_generation == self.start_generation.load(Ordering::Acquire)
        && prepared.ticket == self.prepared_ticket.load(Ordering::Acquire)
        && prepared.config_revision >= self.prepared_revision.load(Ordering::Acquire)
}
```

四维：实例、启动代次、票据序、配置版本。`stop()` 在同一把锁内递增 `start_generation`，因此 stop 之后的旧票据必然失效；`relay_id` 使另一个实例无法采纳它未铸的映射。

### 2.3 「最终校验后并发准备」的证据

新增 `prepare_stays_out_while_a_bind_holds_the_lifecycle_lock`：绑定线程在 retire 窗口的钩子里阻塞并保持持锁，另一线程用独立 runtime 真实调用 `prepare_inner_bindings`，断言 300ms 内无法完成；放行后绑定成功、随后准备才完成。

该测试与既有 `prepare_cannot_interleave_with_a_bind` 在 M3（`prepare` 不取锁）下**双双变红**，见 §5。

### 2.4 一处如实说明

`ticket_is_current` 中的 `config_revision` 比对在铸票门存在时**不单独决定结果**：能铸出的票必然满足 `config_revision >= prepared_revision`，删掉这一维（变异 M1）没有任何测试变红。保留它的理由是纵深——它校验的是票据自带的版本维度，与铸票门职责不同，且万一将来铸票路径变化仍能兜住。这一点不包装成「已被测试覆盖」。

## 3. P1-3｜监听回滚

### 3.1 顺序

`bind_prepared` 现在是：

1. 持锁 → 首检票据 → 分类 `fresh` / `replace` / `retire`
2. **预取全部 `fresh` socket**，任一失败立即返回，此时未动任何现有监听
3. 退休 `retire ∪ replace` 的旧监听并 `await` 任务退出
4. `#[cfg(test)]` 钩子（确定性覆盖 await 窗口）
5. 二次校验票据
6. 逐个绑定 `replace`；失败 → `drop(acquired)` → `restore_retired`
7. `spawn_listener` 全部成功后才发布到 `self.listeners`

第 2 步对应复审建议「先取得全部所需新 socket，成功后再启动监听任务」；第 6 步的 `drop(acquired)` 是本轮新发现的必需动作——若不先释放本次已绑成功的 socket，它们正占着要恢复的地址，恢复必然失败。

### 3.2 `roll_back` → `restore_retired`

原 `roll_back(installed, retired)` 的 `installed` 参数在两个调用点**恒为空**（发布只发生在最后），已删除该参数并改名为 `restore_retired(retired)`，成为唯一回滚路径。新增 `release_spawned`，对已 spawn 但未发布的监听任务 `abort()` 后 **await**，对应复审「新任务只调 abort()，未等待释放端口」。

### 3.3 测试重写

`failed_rebind_restores_the_retired_listener` 旧写法是假阳性：`blocked_port` 属于 `fresh`，在预取阶段就失败返回，`roll_back` 从未执行。重写为两端口场景：

- 装两个端口，候选保留两个外部地址但把两个 inner 都换掉 → 两个都进 `replace`
- 钩子在 retire 窗口内占住**第二个**地址
- 断言绑定返回 `BindFailed`；**第一个**端口以原 inner 恢复且可 `connect`
- 释放 squatter 后断言第二端口未被发布、且端口可绑

为什么必须两个端口：若只有一个 `replace` 且它自己被占住，恢复也绑不上该地址，就观察不到任何恢复行为（这正是旧测试 `listener_count == 0` 那种自相矛盾的断言来源）。

## 4. 门禁

WSL Ubuntu-24.04，rustc 1.100.0，`CARGO_NET_OFFLINE=true`：

| 段 | 命令 | 结果 |
|---|---|---|
| 1 | `cargo test -p runtime-host --lib relay::` | **28 passed**, 0 failed |
| 2 | `cargo test -p runtime-host` | **134 passed**, 0 failed |
| 3 | `cargo test -p pcryoxy-daemon` | 7 + 4 + 1 + 1(+1 ignored) 全 passed |
| 4 | `cargo clippy -p runtime-host -p pcryoxy-daemon --all-targets -- -D warnings` | **exit 0** |

relay 定向连续 5 次复跑，均 28 passed / 0 failed（0.30s 上下），排除偶发。

过程中曾出现一次 `prepare_cannot_interleave_with_a_bind` 失败，已定位为**该测试自身握手顺序错误**（worker 在取锁前就发「已启动」信号，可能抢在主线程前拿锁），与产品实现无关。已改为「主线程先持锁、再发 go 信号」，修复后不再复现。

## 5. 变异验证

逐条施加、跑定向、恢复源码。`grep -c MUTATION` 收尾为 0。

| # | 变异 | 结果 |
|---|---|---|
| M1 | `ticket_is_current` 删 revision 比对 | **未变红**（见 §2.4，如实记录） |
| M2 | 删铸票阶段版本门 | `lower_revision_prepared_after_higher_is_refused_at_mint` **红** |
| M3 | `prepare_inner_bindings` 不取 lifecycle 锁 | `prepare_cannot_interleave_with_a_bind`、`prepare_stays_out_while_a_bind_holds_the_lifecycle_lock` **双红** |
| M4 | `replace` 失败不恢复被退休监听 | `failed_rebind_restores_the_retired_listener` **红** |
| M5 | 恢复前不 `drop(acquired)` | `failed_rebind_restores_the_retired_listener` **红** |
| M6 | `stop()` 不递增 `start_generation` | `stopped_relay_refuses_to_reopen_with_an_old_ticket` **红** |
| M7 | await 后删除二次校验 | `ticket_superseded_while_retiring_listeners_never_binds`、`stop_inside_the_retire_window_invalidates_the_pending_ticket` **双红** |
| M8 | 删除首检（保留后检） | **未变红**：首检是早退优化，正确性由后检覆盖 |

`spawn_listener` 失败分支（`release_spawned` 的唯一调用点）当前**不可达**：`bind_listener` 产出的是已绑定且非阻塞的 socket，`TcpListener::from_std` 对它不会失败。删除 await 的变异（仅 abort）不变红，属预期。已在代码注释中写明，不声称该分支有覆盖。

## 6. 未做的事

- `linux_runtime.rs` 仍未接 `BridgeGate`；C-4/C-5 的接入等 PC-10 骨架。
- 真实 SOCKS5 / HTTP CONNECT 与三条真实失败路径仍待桥产物（C-6）。
- PC-19a 保持 `doing`，未合 main，未结卡。

## 7. 需要复审确认

1. §2.4 M1 未变红的处理方式是否可接受（保留校验维度 + 明确声明其不单独决定结果），还是要求删掉该维度以免留下无测试覆盖的代码。
2. §3.3 两端口测试形态是否满足「第二个端口绑定失败时的最终端口状态」——当前断言的是第二端口未被发布且可绑定，第一端口以原 inner 恢复。
3. §5 M8 与 `spawn_listener` 分支两处「未变红」是否需要额外手段（例如引入可注入的 spawn 失败点），还是接受现状并在注释中保留说明。
