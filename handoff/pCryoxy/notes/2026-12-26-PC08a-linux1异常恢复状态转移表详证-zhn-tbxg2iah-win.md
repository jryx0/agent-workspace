---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 异常恢复状态转移表详证（回应 G `0fefa6c`）

2026-12-26 23:20 UTC+8。由原实施会话 `#pc08a-linux1` 提交，回应 [G `0fefa6c`](../2026-12-26-G复审08缓冲与回收及09隔离修订和书面纠正-hzh-mac-b.md)。本文**仅补 G `0fefa6c` 要求的异常重启失败后回收推进状态转移表、不可达证明、适用范围区分与可控故障验证矩阵**，不重写 `56e0ecd` / `692fd19` / `29918e6` 已采纳部分。

**冻结边界与固定验收口径确认**：
- 产品仓与工作树 `antigravity-pc08a-linux1` 保持停写在 `1a5c422fe6392a52bb2c257397b185849b08c9cf`（父 `c7e39d1`，树 `30ceb8aee9780ac7a7b12d461067a36ed2d90a73`，双端一致）；`#pc08a-linux1-verify` 保持独立；B1-4 P1 保留；热转换关闭；未执行任何新构建、测试、真核、安装或凭据操作。
- 明确确认并遵循 G `0fefa6c` 固定口径：① `lib.rs` 具名 `_protobuf` 所在块实际结束于第 `1020` 行；② `linux_core.rs` 6 项既有用例起始行依次为 `124, 220, 367, 401, 465, 559`（前 5 项 `#[ignore]`，第 6 项无核心默认跑），未来获准执行统一加 `--locked --offline` 并核唯一命中；③ 仅 `waitpid`/`try_wait` 取得明确退出状态才记本观察者实收，`ECHILD` 仅记扫描结束/无可等待对象，不回填实收时刻、信号或回收人，普通 `spawn` 失败不能全归 `fork` 后，无法区分时保留未知；④ S2b-2 由隔离 `R` 独占解除等待管道的写端（`P` 与 `C` 均零写端副本，显式传递所需端点且不与 `C` 标准流重定向冲突）；⑤ **`8dec784` 勘误确认**：`204.708 ms` 预算与 `327.871 ms` 返回属集成截止用例，断管退出 `101` 属库内另行 5 秒未自然退出后守卫强杀用例，二者不共用时间。
- 本补件新增的常驻恢复驱动线程仅使用安全标准库线程，**零新增 `unsafe`、零新增依赖**，`29918e6` 第 6 节最小报批清单 5 项不变。

---

## 1. 状态变量与旧任务唯一持有人（全部在 `L3: REAPER_SYNC` 下维护）

1. **`recovery_driver: RecoveryDriverState`**（`NotStarted | Starting | Running`）：
   - 进程级唯一轻量常驻恢复驱动线程 `"pcryoxy-reaper-recovery"`（纯安全标准库 Rust，主循环在 unwind 构建以 `std::panic::catch_unwind` 保护）；
   - 空闲时阻塞于 `cvar.wait`（零 CPU 占用）；**仅在 `status == RecoveryBackoff` 时**按指数退避唤醒并负责 `RecoveryBackoff -> Starting` 重启 `"pcryoxy-reaper"`，**绝不预留任何新子进程名额**。
2. **`status: ReaperStatus`**（`Stopped | Starting | Running | RecoveryBackoff`），配合 `reaper_gen: u64`、`recovery_attempts: u32`、`next_recovery_at: Instant`。
3. **辅助谓词**：
   - `has_backlog() = !pending.is_empty() || !pending_joins.is_empty()`；
   - `outstanding_children() = reserved_children + pending.len() + in_flight_reaps <= 64`。
4. **旧任务唯一持有人**：
   - 所有移交的 `Child`（含 `kill_child` 失败后入队者）连同强引用 `Arc<ReapTrace>` **唯一由 `ReaperState::pending: VecDeque<PendingReap>` 持有**；
   - 所有未 `join` 完的 OS 工作线程句柄**唯一由 `ReaperState::pending_joins: VecDeque<PendingJoin>` 持有**；
   - `reaper_loop` 弹出条目执行单步轮询时由栈上 `ReapStepGuard` 守卫（若在 unwind 构建下发生展开且未完成，析构时自动将条目放回队列、递增退避并递减 `in_flight_*`，绝不丢弃未收 `Child` 或 `JoinHandle`）。

---

## 2. 异常恢复完整状态转移表

| 现态 & 条件 | 触发事件 | 动作（锁内外严格分明） | 次态 | 关键不变量 |
|---|---|---|---|---|
| **1.** `recovery_driver == NotStarted` | `acquire(deadline)` 第 0 步 | 持 `L3` 置 `NotStarted -> Starting`，释放 `L3` 创建 `"pcryoxy-reaper-recovery"`；失败回滚 `NotStarted` 并立即返 `Err(Unavailable)`；成功置 `Running` | `Running`（或回退 `NotStarted`） | 失败零预留、零派生，后续可重试 |
| **2.** `status == Stopped`、`!has_backlog()`、`outstanding < 64` | `acquire(deadline)` | 持 `L3` 预留 `active_conversions += 1, reserved_children += 1`，置 `Starting`，锁外 `spawn_reaper_thread`；成功转 `Running` 返守卫；失败且 `!has_backlog()` 回滚预留并转 `Stopped` 返 `Err(Unavailable)` | `Running`（或 `Stopped`） | 正常启动失败零派生 |
| **3.** `status == Starting`（最后一次移交） | `park_for_reap_guarded` / `park_worker_join`（含 `Drop`） | 持 `L3` 短锁入队 `pending`（若带守卫同步 `reserved_children -= 1`）/ `pending_joins`，直接 `cvar.notify_all()` 并立即退出锁返回 | `Starting` | **`Drop` 零等待、零循环、零线程创建** |
| **4.** `status == Starting` 启动失败且 `has_backlog() == true`（含行 3 新到移交或驱动重试失败） | `spawn_reaper_thread` 返回 `Err` | 持 `L3` 回滚自身 `acquire` 预留（若有），因 `has_backlog()` 不落 `Stopped`，转 **`RecoveryBackoff`**，`delay = reaper_backoff(recovery_attempts)`（`10/20/40/80/160/160 ms`），`recovery_attempts += 1`，`next_recovery_at = now + delay`，在相关 `ReapTrace` 记重启失败元数据，`cvar.notify_all()` | `RecoveryBackoff` | 永不把待办旧任务遗留在 `Stopped` 无人推进 |
| **5.** `status == Running` | `park_for_reap_guarded` / `park_worker_join` | 持 `L3` 短锁入队、`cvar.notify_all()` 立即返回；`"pcryoxy-reaper"` 按 `reaper_backoff` 重试 `kill_child` + `reaper_try_wait_child`（仅 `Ok(Some(_))` 记实收；`ECHILD` 仅记无可等待）及 `handle.join()` | `Running` | 锁外执行 `kill`/I/O/`join` |
| **6.** `status == Stopped` 异常兜底移交（仅绕过 `acquire` 的单测） | `park_*`（含 `Drop`） | 持 `L3` 短锁入队，直接置 `RecoveryBackoff`（`recovery_attempts = 0, next_recovery_at = now`），`cvar.notify_all()` 立即返回 | `RecoveryBackoff` | **`Drop` 永不调 `spawn`、永不 `wait`** |
| **7.** `status == Running` 中 `"pcryoxy-reaper"` 展开退出（**仅 test/unwind 构建**） | `reaper_loop` unwind | `ReapStepGuard` 归还在途条目并减 `in_flight_*`；`ReaperExitGuard` 检查 `has_backlog()`：为 `true` 转 `RecoveryBackoff`（`attempts = 0, next = now + 10ms`）并唤醒；为 `false` 转 `Stopped` | `RecoveryBackoff`（或 `Stopped`） | 仅限 unwind 构建有效 |
| **8.** `status == RecoveryBackoff`（**系统无新流量**） | `"pcryoxy-reaper-recovery"` `cvar.wait_timeout` 到 `next_recovery_at` | 由唯一推进者 `"pcryoxy-reaper-recovery"` 持 `L3` 置 `RecoveryBackoff -> Starting`（**不占任何子进程名额**），锁外 `spawn_reaper_thread`；成功转 `Running` → `"pcryoxy-reaper"` 排空全部 `pending`（1/63/64 及 `kill` 曾失败项）与 `pending_joins`（含仅 join 待办）；失败回行 4 | `Running`（或 `RecoveryBackoff`） | **完全独立于新名额与新业务流量，零忙轮询** |
| **9.** `status == RecoveryBackoff` 且 `outstanding >= 64` | 新请求调 `acquire(deadline)` | **立即非阻塞返回 `Err(Unavailable)`**（绝不放行第 65 个子进程、绝不借新请求重启或制造忙重试） | `RecoveryBackoff` | 既有 64 项由行 8 独立排空至 `< 64` 后才恢复准入 |
| **10.** `status == RecoveryBackoff` 且 `outstanding < 64` | 新请求调 `acquire(deadline)` | 不抢先创建 `"pcryoxy-reaper"`，仅在 `deadline` 剩余时间内 `cvar.wait_timeout` 等 `Running`（超时返 `Unavailable`、零预留） | `RecoveryBackoff`（或等至 `Running`） | 唯一恢复推进者避免多线程争抢重启 |
| **11.** `status == Running` 排空完成 | `pending.is_empty() && pending_joins.is_empty() && active_conversions == 0 && in_flight_* == 0` | `"pcryoxy-reaper"` 原子置 `Stopped`、`cvar.notify_all()` 退出；`"pcryoxy-reaper-recovery"` 见非 `RecoveryBackoff` 回到无限期 `cvar.wait` | `Stopped` | 静态零 CPU、零后台线程残留 |

---

## 3. 不可达组合证明（与实现边界严格对应）

- **生产路径不可达组合：`(recovery_driver != Running && has_backlog() == true)`**：
  1. 生产中全部受管子进程与工作线程均只能在 `ConversionReaperGuard::acquire(deadline)` 返回 `Ok` **之后**创建；
  2. `acquire` 第 0 步强制要求 `recovery_driver == Running`（创建失败立即 fail-closed 返 `Unavailable`，零预留、零创建）；
  3. `"pcryoxy-reaper-recovery"` 一旦进入 `Running` 即常驻进程生命周期（不因空闲退出；unwind 构建主循环受 `catch_unwind` 保护，release 构建下任何 panic 直接整进程 abort）。
  4. 因此在进程存活且存在任何 `pending` / `pending_joins` 时，`"pcryoxy-reaper-recovery"` **必然处于 `Running`**，不会出现有积压却无独立恢复推进者的状态。
- **测试边界**：若 `#[cfg(test)]` 夹具绕过 `acquire` 直接调用 `reap()`/`park_worker_join()`，须先初始化 `recovery_driver`（`REAPER_SPAWN_FAULT` 仅作用于 `"pcryoxy-reaper"`；另设独立 `RECOVERY_DRIVER_SPAWN_FAULT` 专测 `acquire` 第 0 步失败零创建）。

---

## 4. 适用范围严格区分（对照根 `Cargo.toml:23–26` `panic = "abort"`）

| 故障/退出类别 | 适用构建配置 | 负责机制与恢复路径 | 验证与声明边界 |
|---|---|---|---|
| **① 进程存活时的线程创建失败**（`EAGAIN`/`ENOMEM`、`REAPER_SPAWN_FAULT`） | debug/test 与 release 均适用 | 本表 `RecoveryBackoff` + `"pcryoxy-reaper-recovery"` 独立退避重启排空 | 未来由 `supervisor.rs` 受控故障测试验证 |
| **② `"pcryoxy-reaper"` 线程 panic 展开退出** | **仅限 test / `panic = "unwind"` 构建** | `ReapStepGuard` + `ReaperExitGuard` 转入 `RecoveryBackoff` | **绝不将测试中依赖 `Drop`/展开的结果签为 release 进程退出保证** |
| **③ `profile.release` 下任意 panic 整进程中止**（`Cargo.toml:23–26`） | **`profile.release`（`panic = "abort"`）** | 不运行任何 `Drop` / `ReaperExitGuard` / 恢复线程；在飞子进程仅靠内核 `PR_SET_PDEATHSIG(SIGKILL)` | 必须由独立三进程父死观测协议（S1–S6）验证 |

---

## 5. 未来受控故障验证矩阵（获批后置于 `supervisor.rs` `#[cfg(test)]`）

1. **`pending = 1` 无新流量**：注入 `REAPER_SPAWN_FAULT` 移交后清故障、零新调用 → `"pcryoxy-reaper-recovery"` 唤醒排空至 `pending == 0`、`Stopped` 且可再服务。
2. **`pending = 63` 无新流量**：同上 63 路移交后无新调用 → 独立排空至 `0` 与 `Stopped`。
3. **`pending = 64` 满额拒绝与无新流量自愈**：64 路占满且置 `RecoveryBackoff`，随后连续 100 次 `acquire` **全部被拒（0 次进入启动、绝不放行第 65 个子进程）**；清故障且零新调用 → 排空 64 至 `0` 与 `Stopped` 后新请求恢复成功。
4. **仅 `pending_joins`（`pending == 0`）无新流量**：仅工作线程挂起入 `pending_joins` + `REAPER_SPAWN_FAULT`，清故障且零新调用 → 排空 join 至 `0` 与 `Stopped`。
5. **`kill` 与启动双故障并发**：同时注入 `REAP_KILL_FAULT` 与 `REAPER_SPAWN_FAULT`（子进程存活入队）→ 清除双故障且零新调用 → 恢复后实杀实收（显式退出状态、`/proc/<pid>` 消失）至 `Stopped`。
6. **`Starting` 期间最后一次移交 + 启动失败**：在 `Starting` 启动窗口内发生最后一次 `Drop` 移交并触发 `spawn_reaper_thread` 失败 → `Drop` 非阻塞 O(1) 返回、状态转 `RecoveryBackoff`、无新流量排空。
7. **unwind 构建 `reaper_loop` 单步 panic（显式标仅限 unwind）**：单步展开不丢 `Child`/`JoinHandle`，`ReaperExitGuard` 转 `RecoveryBackoff` 并排空。
8. **正常启动失败基准**：无积压时 `REAPER_SPAWN_FAULT` / `RECOVERY_DRIVER_SPAWN_FAULT` 均零子进程派生、容量 `64` 门禁不变，清故障后服务恢复。
