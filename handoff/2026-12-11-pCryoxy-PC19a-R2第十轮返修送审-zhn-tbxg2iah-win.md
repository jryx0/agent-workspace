# PC-19a R2 宿主侧第十轮返修送审（回滚结果区分 + 候选 socket 释放顺序）

- 项目仓：`C:\Users\Zhn_X\source\pCryoxy.wt\workbuddy-pc19a`
- 分支：`agent/workbuddy/pc19a`
- 送审提交：`c531184`（父 `2d0d8c3`，基线 `434554b`）
- 环境：WSL Ubuntu-24.04 / rustc 1.100.0 / 全程 `--offline`
- 时间：2026-12-11

## 1. 范围

相对 `434554b` 仍只三文件，`git diff --check` 通过。本轮增量**只改 `relay.rs`**（+176/−50）；`lib.rs` 与 `host.rs` 未再动，`host.rs` 仍是 6 行注释、`sync()` 调用原样。

```
 crates/runtime-host/src/host.rs  |    6 +
 crates/runtime-host/src/lib.rs   |    5 +-
 crates/runtime-host/src/relay.rs | 1421 ++++++++++++++++++++++++++++++++++++++
 3 files changed, 1431 insertions(+), 1 deletion(-)
```

票据同步（§2 上一轮已通过）与编排门控用例本轮**未改动**。

## 2. 回滚结果可区分（本轮第 1 项）

复审指出：`restore_retired()` 静默跳过恢复失败的端口，最终仍返回 `BindFailed`，与「恢复到调用前状态」的约定不符。

### 2.1 错误变体

```rust
pub enum BindError {
    Superseded,
    /// 候选装不上，且本次退休的监听**全部**以原 inner 端口恢复。
    /// relay 服务的与调用前完全一致。
    BindFailed,
    /// 候选装不上，且至少一个退休监听**没能**恢复。其端口现已关闭，
    /// relay 服务的比调用前更少。调用方不能依赖「left as found」。
    BindFailedRollbackIncomplete,
}

impl BindError {
    /// 本次失败是否让 relay 保持与调用前一致。
    pub fn rollback_complete(self) -> bool {
        matches!(self, Self::Superseded | Self::BindFailed)
    }
}
```

`restore_retired` 的签名从 `()` 改为 `bool`，`bind_listener` 返回 `None` 时置 `complete = false` 而不是 `continue` 静默跳过。`bind_prepared` 的三个失败点统一走 `Self::failure(restored)` 映射。

### 2.2 两个用例正好覆盖两侧

- `failed_rebind_reports_an_incomplete_rollback_when_a_port_stays_taken`（原 `failed_rebind_restores_the_retired_listener`，改名）：squatter 一直占住第二端口到断言之后，第二端口**确实**恢复不了 → 断言 `BindFailedRollbackIncomplete`，并断言 `rollback_complete()` 为 `false`。
- `rollback_is_reported_complete_when_nothing_had_to_be_restored`（新增）：`fresh` 预取失败、无可恢复集 → 断言 `BindFailed` 且 `rollback_complete()` 为 `true`。

### 2.3 一处必须说清的边界

「`replace` 失败但**全部**恢复」在无注入时**不可确定性构造**：`replace` 失败的直接原因就是该地址被占（`bind_listener` 返回 `None`），而恢复需要的正是同一地址，恢复必然同样失败。所以 `replace` 路径只能观测到「不完整」，完整一侧我用 `fresh` 路径（空恢复集）做对照。若复审要求 `replace` 路径也有完整恢复的用例，需要引入可注入的 bind 失败点——这与你「不新增 spawn 失败注入」的取向相邻，我不擅自加，请裁定。

## 3. 候选 socket 释放顺序（本轮第 2 项）

复审建议：先转换完全部 socket，全部成功后再启动任务。已按此实现。

### 3.1 新增 `convert_all`

```rust
fn convert_all(acquired: Vec<PendingSocket>) -> Result<Vec<ConvertedSocket>, Vec<PendingSocket>>
```

先对整批 socket 做 `TcpListener::from_std`，任一失败即返回**尚未迭代的整批 pending**，调用方 `drop(pending)` 后所有地址一起空出，再 `restore_retired`。

原实现边转换边启动，失败时后续替换 socket 仍被持有，妨碍恢复对应旧端口——这正是复审指出的问题。

### 3.2 `spawn_listener` 改签名

改为接收已转换的 `TcpListener`、返回 `ActiveListener`（不再 `Option`），自身不再 `from_std`，因此**不可能失败**。随之：

- 启动循环不再有失败分支；
- `release_spawned` 失去唯一调用点，已删除（上一轮我保留它是为了「未来可达时正确」，现在这个分支根本不存在了，留着才是死代码）。

`restore_retired` 内部仍需自己 `from_std`（那里拿到的是 `bind_listener` 的裸 socket），保持原样并计入 `complete`。

### 3.3 提取两个类型别名

`PendingSocket` / `ConvertedSocket`，避免 Clippy `type_complexity`（`-D warnings` 会直接拒）。

## 4. 门禁

WSL Ubuntu-24.04，rustc 1.100.0，`CARGO_NET_OFFLINE=true`：

| 段 | 命令 | 结果 |
|---|---|---|
| 1 | `cargo test -p runtime-host --lib relay::` | **29 passed**, 0 failed |
| 2 | `cargo test -p runtime-host` | **135 passed**, 0 failed |
| 3 | `cargo test -p pcryoxy-daemon` | 7 + 4 + 1 + 1(+1 ignored) 全 passed |
| 4 | `cargo clippy ... -- -D warnings` | **exit 0** |

relay 定向连跑 **5 次**，均 29 passed / 0 failed。

## 5. 变异验证

| # | 变异 | 结果 |
|---|---|---|
| N1 | 抹平回滚区分（`failure()` 恒返 `BindFailed`） | `failed_rebind_reports_an_incomplete_rollback...` **红** |
| N2 | 恢复失败静默 `continue` | 同上 **红** |
| N3 | `replace` 失败时不先 `drop(acquired)` | 同上 **红** |
| N4 | `convert_all` 失败不释放整批（`mem::forget`） | **未变红** |

N4 未变红的原因与上一轮 `spawn_listener` 同源：`bind_listener` 产出的是已绑定、非阻塞的 socket，`TcpListener::from_std` 对它**不会失败**，该分支当前不可达。我不引入注入点，也不声称它被覆盖。

上一轮的 M1–M8 结论不变：M2/M3/M4/M5/M6/M7 变红；M1（revision 比对，本轮你已裁定保留作纵深）、M8（首检早退）未变红，属设计如此。

## 6. 未做的事

- `linux_runtime.rs` 仍未接 `BridgeGate`（等 PC-10 骨架）。
- 真实 SOCKS5 / HTTP CONNECT 与三条真实失败路径仍待桥产物（C-6）。
- PC-19a 仍 `doing`，未合 main，未结卡。

## 7. 需要复审确认

1. §2.3 的边界处理是否可接受：`replace` 路径只测「不完整」，完整一侧用 `fresh`（空恢复集）对照。若要求 `replace` 路径也有完整恢复用例，需引入可注入 bind 失败点，请明确是否放行。
2. `BindError` 增加变体是否影响你已确认的对外契约。实查全仓 `BindError` 仅出现在 `relay.rs` 与 `lib.rs` 导出行，属 crate 内类型，未进 IPC 或 `ErrorCode`；`rollback_complete()` 是新增的只读方法。若你认为变体名或语义需要调整，我一并改。
3. N4 未变红是否接受现状（注释说明分支不可达），与你上一轮对 `spawn_listener` 的处理一致。
