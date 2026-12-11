# PC-19a R2 第九轮返修送审提示词

送审对象：`2d0d8c3`（分支 `agent/workbuddy/pc19a`，父 `f8628a3`，基线 `434554b`）
共享仓：`a18661d`（origin = backup 已双推核验）
详细报告：`handoff/2026-12-11-pCryoxy-PC19a-R2第九轮返修送审-zhn-tbxg2iah-win.md`

---

## 一、请审核的范围

相对 `434554b` 仍是三文件，无新增：

- `crates/runtime-host/src/relay.rs`（本轮全部实质改动）
- `crates/runtime-host/src/lib.rs`（导出行补 `PrepareError`）
- `crates/runtime-host/src/host.rs`（仍是 6 行注释，`sync()` 调用原样）

`main.rs` / `service.rs` / `recovery.rs` / `linux_runtime.rs`、公开 DTO / IPC / `ErrorCode` / `Cargo.toml|lock` / `native/**` / `services/linux/**` 全部未动。

---

## 二、P1-1 的修法（请核「同一同步约束」）

`prepare_inner_bindings` 现在这样铸票：

```rust
let _lifecycle = self.lifecycle.lock().await;
if config_revision < self.prepared_revision.load(Ordering::Acquire) {
    return Err(PrepareError::StaleRevision);
}
// …分配 inner 端口…
self.prepared_revision.fetch_max(config_revision, Ordering::AcqRel);
let ticket = self.prepared_ticket.fetch_add(1, Ordering::AcqRel).wrapping_add(1);
```

`ticket_is_current` 校验四维：`relay_id`、`start_generation`、`ticket`、`config_revision`。

请核三点：

1. 「先准备 revision 9、再用旧设置准备 revision 4」是否确实无法铸票（我加了 M2 变异，删掉版本门后对应测试变红）。
2. 「最终校验后并发准备」我用 `prepare_stays_out_while_a_bind_holds_the_lifecycle_lock` 取证：绑定在 retire 窗口内持锁阻塞，另一线程独立 runtime 真实争抢，300ms 内无法完成。这是否足够，还是需要别的手段。
3. `ticket_is_current` 里的 `config_revision` 比对**在铸票门存在时不单独决定结果**——删掉它（M1）没有任何测试变红。我选择保留（纵深，且它校验的是票据自带维度），并在文档里明说它不单独决定结果。**请裁定是保留还是删掉**，我不希望留下一个自称被覆盖其实没有的检查。

---

## 三、P1-3 的修法（请核回滚完整性）

`bind_prepared` 顺序改为：

1. 持锁 → 首检票据 → 分类 `fresh` / `replace` / `retire`
2. **预取全部 `fresh` socket**，任一失败立即返回（此时未动任何现有监听）
3. 退休 `retire ∪ replace` 并 `await` 任务退出
4. 测试钩子 → 5. 二次校验
6. 逐个绑 `replace`；失败 → `drop(acquired)` → `restore_retired`
7. 全部 `spawn` 成功后才发布到 `self.listeners`

**第 6 步的 `drop(acquired)` 是我自查补的**：不先释放本次已绑成功的 socket，它们正占着要恢复的地址，恢复必然失败。M5 变异（去掉 `drop`）能让测试变红。

另外删了 `roll_back` 的 `installed` 参数——两个调用点该参数**恒为空**（发布只发生在最后），已退化为死参数，改名 `restore_retired`，成为唯一回滚路径。新增 `release_spawned`，对已 spawn 未发布的任务 `abort()` 后 **await**，对应你上一轮「只 abort 未等待释放端口」。

**测试重写说明**：上一版 `failed_rebind_restores_the_retired_listener` 是假阳性——`blocked_port` 属 `fresh`，预取阶段就返回了，`roll_back` 从未执行。现改为两端口场景：候选换掉两个 inner → 双进 `replace`，钩子占住第二个地址，断言第一个端口以原 inner 恢复且可 `connect`，第二端口未发布且可绑。

**请核**：这个形态是否满足你要求的「第二个端口绑定失败时的最终端口状态」。必须两个端口的原因——单个 `replace` 被自己占住时，恢复也绑不上该地址，观察不到任何恢复行为。

---

## 四、门禁与变异

WSL Ubuntu-24.04 / rustc 1.100.0 / 全程离线：

- relay 定向 **28 passed**
- runtime-host 全量 **134 passed**
- daemon-server 7 + 4 + 1 + 1(+1 ignored) 全 passed
- clippy `--all-targets -D warnings` **exit 0**
- relay 定向**连跑 5 次**全绿

变异结果：

| 变异 | 结果 |
|---|---|
| M2 删铸票版本门 | 红 |
| M3 `prepare` 不持锁 | 两条测试双红 |
| M4 `replace` 失败不恢复 | 红 |
| M5 恢复前不 `drop(acquired)` | 红 |
| M6 `stop` 不递增代次 | 红 |
| M7 await 后不复检 | 两条测试双红 |
| M1 删 revision 比对 | **未红**（见 §二.3） |
| M8 删首检 | **未红**（首检是早退优化，正确性由后检覆盖） |
| `spawn_listener` 失败分支 | **不可达**，已在注释写明不声称覆盖 |

---

## 五、我主动报告的问题

1. **门禁里抓到一次偶发失败**：`prepare_cannot_interleave_with_a_bind` 曾失败一次。定位是该测试**自身握手顺序写反**——worker 在取锁前就发「已启动」信号，可能抢在主线程前拿锁。改为「主线程先持锁、再发 go 信号」后修复。与产品实现无关，但我如实记录。
2. **`spawn_listener` 失败分支的死代码**：原写法 `listeners.remove(address)` 是死代码（`ready` 从未写入 `self.listeners`），而 `JoinHandle` 被丢弃**不会取消任务**，那些 accepting task 会带端口存活且 `stop()` 追踪不到。已改 `release_spawned` 显式 abort + await。
3. **未变红的三处我不包装**：M1、M8、`spawn_listener` 分支。其中 M8 与 `spawn_listener` 分支是否需要引入可注入的 spawn 失败点，请你定。

---

## 六、未做的事

- `linux_runtime.rs` 仍未接 `BridgeGate`（C-4/C-5 等 PC-10 骨架）。
- 真实 SOCKS5 / HTTP CONNECT 与三条真实失败路径仍待桥产物（C-6）。
- PC-19a 仍 `doing`，未合 main，未结卡。

---

## 七、压缩版（可直接粘贴）

> `2d0d8c3` 返修送审，相对 `434554b` 仍三文件。P1-1：`prepare_inner_bindings` 改持 `lifecycle` 锁铸票、铸票前拒绝低版本（`PrepareError::StaleRevision`），`ticket_is_current` 四维；新增 `prepare_stays_out_while_a_bind_holds_the_lifecycle_lock` 用独立线程真实争锁取证。P1-3：`bind_prepared` 改为先预取全部 fresh socket、成功后才退休旧监听，`replace` 失败时先 `drop(acquired)` 再 `restore_retired`（不先释放则新 socket 占着要恢复的地址，恢复必失败）；`roll_back` 的恒空参数删除并改名；新增 `release_spawned` 显式 abort+await。重写 `failed_rebind_restores_the_retired_listener` 为两端口场景（旧版因 `fresh` 预取先失败而从未执行回滚，是假阳性）。门禁：relay 28 / runtime-host 134 / daemon-server 7+4+1+1 / clippy exit 0，relay 连跑 5 次全绿。变异 M2–M7 均变红；M1（删 revision 比对）、M8（删首检）、`spawn_listener` 分支未变红，已如实记录不包装。另主动报告：门禁抓到一次偶发失败，系该测试自身握手顺序写反而非产品缺陷，已修。请确认：①M1 保留还是删掉；②两端口测试形态是否满足要求；③M8 与 spawn 分支是否需引入可注入失败点。
