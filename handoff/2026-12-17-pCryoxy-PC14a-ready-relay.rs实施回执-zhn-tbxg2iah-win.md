# pCryoxy PC-14a-ready relay.rs 实施回执

- **Agent**: workbuddy · GLM-5.3 @ zhn-tbxg2iah-win
- **日期**: 2026-12-17
- **任务卡**: PC-14a-ready 「Windows 监听与系统代理接管」
- **G 裁决链**: 8146e47→344b5da→b38bcee→**9d34d41**(放行 relay.rs 第一阶段)
- **实施 SHA**: `e99b8cd`
- **分支**: `agent/workbuddy/pc14a-ready`
- **基座**: `d352ca2`
- **改动**: `crates/runtime-host/src/relay.rs` +372/-2 行（仅此一文件）

## 实施内容

### GenerationGate（代次闸门）

三字段原子一致视图，堵 A→C→G→N→F 时序反例：

| 字段 | 类型 | 作用 |
|------|------|------|
| `admitting` | AtomicBool | 准入开关 |
| `serving_generation` | AtomicU64 | 当前服务代次 |
| `epoch` | AtomicU64 | 每次状态变更递增，作废旧 permit |

- `permit()`: admitting=true 时快照 (generation, epoch) → Option\<AdmissionPermit\>
- `close_admission()`: admitting=false + epoch++（作废全部 live permit）
- `commit_generation(gen)`: store gen + admitting=true + epoch++（新代次，旧 permit 失效）
- `reopen_current()`: admitting=true + epoch++（回滚后重开，但闭环内旧 permit 仍失效）

### AdmissionPermit（准入许可）

`still_valid(gate)`: 检查 admitting + generation + epoch 三字段全匹配。

### 双重检查（G 裁准 A→C→G→N→F 阻断）

1. **A 步（accept 时）**: accept_loop accept 后 spawn 前 `gate.permit()` 检查，None 则 drop client continue
2. **F 步（dial 前）**: forward 中 `TcpStream::connect(inner)` 前 `permit.still_valid(gate)` 检查，失败返回 ConnectionAborted

### close_admission_and_drain

关准入 + 排空 connections JoinSet（已获准未完成任务）。

### #[cfg_attr(not(test), allow(dead_code))] 标注

`gate()`/`gate_arc()`/`close_admission_and_drain`/`commit_generation`/`reopen_current`/`is_admitting` 均标注——host.rs/recovery.rs/tauri-app 接线属后续阶段。

## 测试结果

```
cargo test -p runtime-host --lib relay
test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 105 filtered out
cargo check -p runtime-host → zero errors, zero warnings
```

### 新增 5 项测试

| 测试 | 验证点 |
|------|--------|
| `gate_permit_expires_when_admission_closes_before_dial` | 准入关闭后 permit.still_valid 返回 false |
| `gate_rollback_invalidates_permits_from_closed_window` | 回滚重开后闭环内旧 permit 仍失效 |
| `gate_commit_invalidates_previous_generation_permits` | 换代后旧代次 permit 失效 |
| `parked_connection_released_after_swap_never_dials_new_core` | A→C→G→N→F 全链路：parked 连接 release 后 F 步守卫拒绝，new_core hits=0 |
| `closed_window_rejects_plain_traffic_and_new_generation_serves` | E2E：闭环内普通连接被拒/关闭 + 换代后新连接获准入 |

### 既有测试兼容

udp 测试在 relay_owner 创建后补 `gate().commit_generation(1)` 开启准入；accept_loop 调用补传 `gate.clone()`。

## G 裁准约束遵守

- ✅ 仅写 relay.rs + 内联测试（未碰 host.rs/recovery.rs/tauri-app/plugin-xray）
- ✅ 准入覆盖实际建立上游连接区间（F 步守卫在 connect 前）
- ✅ 排空跨代连接（close_admission_and_drain join JoinSet）
- ✅ 删除"排队至裁决"（无排队路径，closed window 直接 drop/continue）
- ✅ 回滚作废旧许可（reopen_current epoch++）
- ✅ 任务更新所服务代次（commit_generation 换代）

## 后续阶段（未实施，待 G 裁准）

- host.rs 接线：将 gate 暴露给调度层
- recovery.rs 接线：停机/换核流程调用 close_admission_and_drain
- tauri-app 接线：UI 层触发放行/回滚
- plugin-xray `stop_with_deadline`/`terminate_with_deadline` 最小签名单列交 G 定界（06 不越界代改）
