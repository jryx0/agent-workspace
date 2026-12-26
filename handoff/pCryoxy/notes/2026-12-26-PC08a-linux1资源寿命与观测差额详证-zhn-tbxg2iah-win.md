---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 资源寿命与观测差额详证（回应 G `6a4ebde`）

2026-12-26 22:33 UTC+8。由原实施会话 `#pc08a-linux1` 提交，回应 [G `6a4ebde`](../2026-12-26-G复审08派生资源与09写锁隔离及四例补验-hzh-mac-b.md)。本文**仅补 G `6a4ebde` 指出的 5 项差额与更新后的最小报批清单**，沿用 [`56e0ecd`](../2026-12-25-PC08a-linux1输出约束与父退出修订设计-zhn-tbxg2iah-win.md) 与 [`692fd19`](../2026-12-25-PC08a-linux1方案I派生交接与配额设计差额-zhn-tbxg2iah-win.md) 已采纳章节（不重写）。

**范围与冻结边界**：
- 产品仓与工作树 `antigravity-pc08a-linux1` 保持停写在 `1a5c422fe6392a52bb2c257397b185849b08c9cf`（父 `c7e39d1`，树 `30ceb8aee9780ac7a7b12d461067a36ed2d90a73`，双端一致；零产品修改、零产品推送）；
- `#pc08a-linux1-verify` 保持独立（不代写）；B1-4 P1 保留；`8dec784` 真核 5 过与断管退出 `101`（`204.708 ms` 预算 / `327.871 ms` 返回）保持分列；热转换保持关闭；未执行任何新构建、测试、真核、安装或凭据操作。

---

## 1. 差额 1（P1）· 明文缓冲寿命与容量核算（回应「已返回的请求仍可能保有明文缓冲」）

### 1.1 第 5 项独立配额 `MAX_ACTIVE_PLAINTEXT_BUFFERS = 32`（`BufferSlotGuard` + `GuardedSecretBuf`）

接受 G `6a4ebde` 的 33 份缓冲反例（`supervisor.rs:1006–1024, 1939–1958, 2030–2035, 2065–2071`）：`ConversionRequestGuard`（上限 32）仅约束在飞 `convert_parsed` 请求并发，**不再用于证明全进程 `SecretBuf` 数量上限**。方案 I 新增第 5 项独立、非阻塞、fail-closed 配额：

1. **受控缓冲槽守卫**：
   - `static ACTIVE_PLAINTEXT_BUFFERS: AtomicUsize = AtomicUsize::new(0);`
   - `const MAX_ACTIVE_PLAINTEXT_BUFFERS: usize = 32;`
   - 仅移动 RAII `BufferSlotGuard` 在准入时经 `try_update` 抢占（满 32 立即非阻塞返回 `Err(CoreError::Unavailable)`，记为 `ConversionStopReason::PlaintextBufferCapRejected`，零复核、零入队、零派生、零工作线程、零分配第 33 份 `SecretBuf`）。
2. **与 `SecretBuf` 实际寿命严格绑定**：
   ```rust
   struct GuardedSecretBuf {
       buf: crate::SecretBuf,  // 字段 1：Drop 时先擦除并释放 SecretBuf
       _slot: BufferSlotGuard, // 字段 2：后递减 ACTIVE_PLAINTEXT_BUFFERS
   }
   ```
   按 Rust 字段声明析构顺序，必须先完成 `SecretBuf`（`Zeroizing<Vec<u8>>`）零化与释放，`_slot` 才递减归还。
   - **完整传递链**：准入取得 `BufferSlotGuard` → 派生读线程时将 `BufferSlotGuard` 移入 `read_pipe_bounded` 并绑定为 `GuardedSecretBuf` → 经 `Report::Reader(GuardedSecretBuf, ReadOutcome)` → `run_conversion` → `parse_product_within_deadline(guarded, deadline)` → 在 `convert_parsed` / `convert_to_protobuf` 的包内边界通过显式 `into_inner_handoff()` 拆解移交上层并释放 `_slot`。
   - **所有异常/超时路径**：若调用方已在 `deadline` 离开并丢弃 `receiver`，读线程唤醒或完成读取后 `sender.send` 返回 `Err(SendError(Report::Reader(guarded, _)))`，`GuardedSecretBuf` 立即在读线程内原位 `Drop`（先擦除再归还槽位）；若读线程、解析或写失败提前退出，同样随 `GuardedSecretBuf::drop` 释放。
   - **绝不拖延调用方返回**：调用方到期直接按 `deadline` 返回，绝不等待慢读者排空或析构。
3. **四项里程碑严格分列**：
   - ① `t_return`（请求返回时刻）；
   - ② `t_actual_reap_done`（子进程实际回收完成时刻）；
   - ③ `t_buffer_zeroized_and_released`（受控 `SecretBuf` 擦除且 `BufferSlotGuard` 归还时刻）；
   - ④ `t_workers_joined`（读/写工作线程退出并 join 完成时刻）。
4. **6 项必验无核心单测（全部置于 `supervisor.rs` `#[cfg(test)]`）**：
   - ① **读者延迟跨返回持有**：32 路写方退出、子进程回收且调用方超时返回后，32 个暂停读线程仍持有 `GuardedSecretBuf`（`ACTIVE_PLAINTEXT_BUFFERS == 32`）；第 33 路立即拒绝（零子进程、零第 33 份 `SecretBuf`）；放行 1 个读者并待其擦除后计数降至 31，第 34 路立即成功；
   - ② **排队撤销**：`Queued` 态超时/取消，零分配 `SecretBuf`，`BufferSlotGuard` 同步归零；
   - ③ **写者早退**：写线程 `BrokenPipe` / 提前结束，只要读线程/报告/解析仍持有 `GuardedSecretBuf`，`ACTIVE_PLAINTEXT_BUFFERS` 保持 1（不随写者退出归还）；
   - ④ **启动半败**：仅写线程或仅读线程创建失败（`THREAD_SPAWN_FAULT`）时，`BufferSlotGuard` 随错误处理同步释放归零；
   - ⑤ **满额即拒**：32 槽占满时新请求零阻塞立即返回 `Unavailable`；
   - ⑥ **释放后可再服务**：全部释放归零后常规请求恢复 `Ok`。

### 1.2 `lib.rs` 析构作用域、异步移交边界与非总字节上界声明

1. **`lib.rs:167–175`（`SecretBuf::extend`）**：容量倍增扩容时，新旧两块 `Vec<u8>` 瞬时共存（临近 `MAX_OUTPUT = 256 MiB` 时瞬态峰值约 `1.5×–2×` 当前长度），随后立即 `self.0.zeroize()` 并替换。
2. **包内转交上层与异步未取走阶段（`supervisor.rs:799–821`、`lib.rs:1007–1021`）**：
   - `convert_parsed` 在 `Ok((product, converted))` 返回点通过 `into_inner_handoff()` 释放 `BufferSlotGuard` 并把原始 `Zeroizing<Vec<u8>>` 与解析产物 `ConvertedConfig` 一并转交 `tokio::task::spawn_blocking`（`lib.rs:1008`）返回值；
   - **异步结果尚未被 `.await` 取走的阶段**：在 `spawn_blocking` 闭包返回到外层 `.await` 消费之前（或外层异步任务被取消/丢弃尚未轮询取走时），`Zeroizing<Vec<u8>>` 与 `ConvertedConfig` 暂存于 Tokio `JoinHandle` 结果槽内，已移出 `supervisor` 的 32 份受控缓冲配额，归调用方任务生命周期核算并在 `JoinHandle` 析构或消费时释放；
   - **具名 `_protobuf` 块作用域（`lib.rs:1007–1021`）**：按 [Rust 析构作用域](https://doc.rust-lang.org/reference/destructors.html#drop-scopes)，`let (_protobuf, converted) = ...` 中的具名 `_protobuf` **不会**在绑定处立即析构，而是存活至所在 `else { ... }` 块末尾（`lib.rs:1021`）才零化析构；`converted` 则继续存活至外层 `apply` 逻辑结束（`lib.rs:1023+`）。本轮保持 `lib.rs` 冻结不改，如需提前释放 `_protobuf` 须另批修改 `lib.rs`；
   - `convert_to_protobuf`（`supervisor.rs:815–821`）在返回前即丢弃 `ConvertedConfig`，仅向外部调用方移交 `Zeroizing<Vec<u8>>`。
3. **显式声明上限性质与分项内存核算**：
   - **明确声明**：`MAX_OUTPUT = 256 MiB` 是**单份缓冲长度上限**，`MAX_PENDING_REAPS = 64` 是**受管子进程数量限额**，`MAX_ACTIVE_PLAINTEXT_BUFFERS = 32` 是**受控 `SecretBuf` 份数限额**——**三者均不是进程总内存字节上界**。
   - **分项单列**：① 输入副本 `Zeroizing<Vec<u8>>`（仅取回 `Ok(mc)` 且未超 `io_deadline` 时分配）；② 核内匿名管道（`stdin`/`stderr`，按页与 `F_GETPIPE_SZ` 计，非 `PIPE_BUF`）；③ 受控 `SecretBuf`（含 `lib.rs:167–175` 扩容瞬态重叠）；④ 移交上层的原始字节与 `ConvertedConfig` 解码副本（含未取走 `JoinHandle` 与 `_protobuf` 块作用域）；⑤ 子进程独立 OS 内存（进程数 ≤ 64）。

---

## 2. 差额 2（P1）· 迟到观测、出队竞争、锁序、`wait_timeout` 与非阻塞移交

### 2.1 独立强引用 `Arc<ReapTrace>`（替代 `Weak<TraceState>`）

接受 G `6a4ebde` 关于 `Weak::upgrade` 100/100 失配的实证。移除 `Weak<TraceState>` 回填方案，改为：
- 定义无敏感内容、轻量级 `ReapTrace`（仅含单调时间戳、终态 `ConversionStopReason`、回收状态与 `Condvar`；**严禁持有 `Child`、`ManagedChild`、`SpawnSlot`、`Arc<File>`、`SecretBuf` 或任何配置字节**）。
- `ManagedChild` 携带 `reap_trace: Option<Arc<ReapTrace>>`；在 `park_for_reap_guarded` 移交后台时，将**强引用 `Arc<ReapTrace>`** 一并移入 `PendingReap`。即使调用方与派生方早已销毁所有 `SpawnSlot` 引用，`PendingReap` 仍保活 `ReapTrace` 直至 `"pcryoxy-reaper"` 实际 `reaper_try_wait_child == Ok(Some(_))` 或 `ECHILD`、写完 `t_actual_reap_done` 并 `notify_all()` 后才随 `PendingReap` 丢弃。
- 测试观测者如需等待迟到实收，可独立持一份 `Arc<ReapTrace>` 克隆（完全不保活 `Child` 或 `SpawnSlot`），**分别证明**：① 锁外移交时刻 `t_handoff_or_reap_end`；② 后台实收时刻 `t_actual_reap_done >= t_handoff_or_reap_end` 且 `/proc/<pid>` 消失。失败与未定终态（`SpawnFailed`、`TimedOutWhileSpawning`、`SpawnerFailedIndeterminate`）**绝不回填为未派生**。

### 2.2 出队至 `Spawning` 窗口取消、全局锁序、死亡唤醒与 `wait_timeout` 语义

1. **严格无环全局锁序**：
   `L1: SpawnerQueue` → `L2: SpawnSlot` → `L3: ReaperState` → `L4: ReapTrace`（叶锁）。
   严禁逆序加锁；**所有 `kill_child`、`park_for_reap_guarded`、`drop(ManagedChild)`、`drop(SpawnRequest)` 一律在全部锁外执行**。
2. **出队已摘但尚未转 `Spawning` 的窗口竞争**：
   - 派生方绝不同时持 `L1` 与 `L2`：先持 `L1` 出队 `SpawnRequest` → **释放 `L1`** → 再单独持 `L2` 检查 `Queued && Instant::now() < req.deadline` → 转为 `Spawning` → 释放 `L2` 后才执行 `command.spawn()`。
   - 调用方超时/取消按 `L1 → L2` 顺序加锁：
     - 若见 `SpawnSlot::Queued`：改写为 `CancelledBeforeSpawn`，若仍在 `SpawnerQueue` 中则原地摘除；**若已被派生方在 `L1` 释放后、`L2` 加锁前的窗口摘走**，则派生方紧接着获取 `L2` 时必然看到 `CancelledBeforeSpawn`，立即跳过 `spawn()`、释放 `L2` 并在锁外丢弃 `OwnedSpawnCommand` 与 `ConversionReaperGuard`——调用方与派生方均确认 `CancelledInSpawnQueue`（`NotForked`）；
     - 若见 `SpawnSlot::Spawning`：改写为 `SpawningCallerLeft` 并记录 `TimedOutWhileSpawning`（`SpawnIndeterminateAtReturn`）；派生方后续持 `L2` 见 `SpawningCallerLeft` 后直接转 `Taken`，释放 `L2` 并在锁外直接 `drop(mc)`（不等待任何诊断引用）；
     - 若见 `SpawnSlot::Ready(res)`：取出并置 `Taken`，释放 `L2/L1` 后在锁外按超时状态 `drop(mc)`。
3. **死亡唤醒与 `wait_timeout` 复查**：
   - `"pcryoxy-spawner"` 退出时 `SpawnerExitGuard` 持 `L1` 置 `spawner_dead = true` 并排空队列到局部 `Vec`，释放 `L1` 后逐个持 `L2` 将 `Queued` 置为 `Ready(Err(SpawnerDeadBeforeSpawn))` + `cvar.notify_all()`，再于锁外丢弃请求；
   - 若在 `spawn()` 期间发生 unwind，栈上 `InFlightSpawnGuard` 单独持 `L2` 将 `Spawning` 置为 `Ready(Err(SpawnerFailedIndeterminate))` + `cvar.notify_all()`，确保等待者立即唤醒；
   - 明确声明不把 `Condvar::wait_timeout` 当硬实时保证：每次唤醒均按 `remaining = deadline.saturating_duration_since(Instant::now())` 重新计算并复查状态谓词（`Ready` / `Dead` / `remaining.is_zero()`）。

### 2.3 消除 `supervisor.rs:1375–1439` `Starting` 无期限阻塞

核对 `supervisor.rs:1375–1439` 与 `1561–1582`：
- **正常路径**：`ConversionReaperGuard::acquire` 仅在 `Running` 后返回且持有 `active_conversions >= 1`；`reaper_loop`（`L1561–1582`）在 `active_conversions > 0` 时不退出至 `Stopped`，故 `ensure_reaper_running_for_parked` 命中 `Running`（O(1) `notify_all()` 返回）。
- **异常退出/并发重启路径**：**移除 `ReaperStatus::Starting => state = cvar.wait(state)` 无期限等待循环**！
  - `park_for_reap_guarded` 已将 `PendingReap` 推入 `state.pending`；若见 `ReaperStatus::Starting`，说明并发启动者正在拉起 reaper（转入 `Running` 后 `reaper_loop` 会自动扫描 `state.pending`），因此只需 `cvar.notify_all(); return;`（**零等待**）。
  - 若并发启动者 `spawn_reaper_thread` 失败（`Starting → Stopped`）且 `!state.pending.is_empty()` / `!state.pending_joins.is_empty()`，则在 `Stopped` 回退前向相关 `ReapTrace` 记录启动失败状态并保留 `pending`（子进程已在入队前送出 `SIGKILL`），供下次 `park`/`acquire` 见 `Stopped` 时重建 reaper。
  - 若 `park_for_reap_guarded` 自身见 `Stopped`（仅限 reaper 异常 panic 后），仅在锁外做单次 `spawn_reaper_thread` 尝试并立即返回（绝不在 `Drop` 中做 `cvar.wait`、`waitpid` 或重试循环）。如实注明：仅此异常 panic 恢复路径会触发线程创建，常规 `Drop` 全程非阻塞。

---

## 3. 差额 3（P1）· 启动与执行五态严格分列

撤回 `692fd19` 第 36 行将 `prctl`/`EACCES` 失败并称为「零子进程创建」的表述（`pre_exec` 与 `execve` 均在 `fork()` 之后）。定义包内私有 5 态 `ChildExecStage`：

1. **`NotForked`（未派生）**：在调用 `command.spawn()` 之前即终止（如 `RehashFailed`、`ConcurrentCapRejected`、`PlaintextBufferCapRejected`、`CancelledInSpawnQueue`、`SpawnerDeadBeforeSpawn`）。**仅此状态可声称未创建子进程**。
2. **`ForkedNotExeced`（已派生未执行）**：已进入 `command.spawn()` 且 `fork()` 成功，但在目标映像 `execve` 前失败/退出（`prctl != 0` 经 errpipe 返回 `Err`、`execve` `EACCES`/`ENOENT` 经 errpipe 返回 `Err`、或 `pre_exec` 内 `getppid() != expected_ppid` 触发 `_exit(127)`）。
   - **明确 Rust Unix `spawn` 语义**（对照 [unix.rs#L137-150](https://doc.rust-lang.org/src/std/sys/process/unix/unix.rs.html#137-150)）：父侧 `Command::spawn()` 只要在 CLOEXEC 错误管道读到 EOF 即返回 `Ok(Child)`——`execve` 成功时因 `CLOEXEC` 关闭管道触发 EOF，`pre_exec` 内调用 `_exit(127)` 同样会关闭管道触发 EOF 并返回 `Ok(Child)`；若 errpipe 收到 errno，`Command::spawn()` 会在返回 `Err` 前在内部回收该已 fork 子进程。S2a 保留 **`WIFEXITED && WEXITSTATUS == 127` 且受控目标 marker 文件不存在**。
3. **`Execed`（已执行）**：单凭 `spawn() -> Ok(Child)` 不足以证明目标已执行；须有目标侧观测（无核心测试中目标写入就绪字节/marker；真核测试中产出有效 protobuf 或退出 0）。
4. **`SpawnIndeterminateAtReturn`（返回时未定）**：调用方在 `Spawning` 态超时离开（`TimedOutWhileSpawning` / `SpawnerFailedIndeterminate`），结果异步写入 `Arc<ReapTrace>`，绝不倒填为 `NotForked`。
5. **`FinallyReaped`（最终回收）**：确认进程已退出并被 `waitpid`/`try_wait` 回收（`t_actual_reap_done` 已记录且 `/proc/<pid>` 消失，或 `spawn() -> Err` 由标准库内部回收），相关配额已收敛。

---

## 4. 差额 4（P1）· S2b 确定性命中与 S3 管道端归属及 `F_GETPIPE_SZ`

### 4.1 S2b 确定性触发（隔离 `R -> P -> C` 拓扑内，分清三类场景）

废弃「在 `Spawning` 时随机/竞态杀 `P`」的做法，在隔离 `R -> P -> C` 拓扑内用**可验证拓扑内事件**确定性证明「`C` 已创建（`fork()` 完成）且 `P` 尚未向 `R` 上报 `C.pid`」，并严格分列三子项：

1. **S2a（主动身份错配）**：注入错误 `expected_ppid` → `prctl` 成功，`getppid() != expected_ppid` 于 `execve` 前调用 `_exit(127)` → `WIFEXITED && WEXITSTATUS == 127` 且目标 marker 不存在（`ForkedNotExeced`）。
2. **S2b-1（`prctl` 登记后父死、身份尚未上报）**：`P` 经真实 `"pcryoxy-spawner"` + `pre_exec` 派生 `C`；`spawn()` 返回 `Ok(child)` 且 `C` 经 `P` 独占管道写入 1 字节就绪标记（证明 `fork()` 与 `prctl` 均已完成）后，`P` 在向 `R` 回报 `C.pid` **之前**暂停，仅向 `R` 发 1 字节 `child-exists-unreported` 信号（不含 PID/starttime）并阻塞且不触碰 `C` → `R`（`PR_SET_CHILD_SUBREAPER = 1`）立即对 `P` 发 `SIGKILL` 并 `waitpid(P)` 确认 `P` 死于 `SIGKILL(9)` → `R` 在有界观察窗内轮询 `waitpid(-1, WNOHANG)`，**硬断言收割到 `≥ 1` 个被收养孤儿且 `WIFSIGNALED && WTERMSIG == SIGKILL(9)`**，直至 `ECHILD`；超时先判失败再清场。
3. **S2b-2（`fork()` 后、`prctl` 登记前父已死）**：仅限 `#[cfg(test)]` 隔离 `R -> P -> C` 拓扑，由 `R` 预建两条测试同步管道（测试 fd 均带 `O_CLOEXEC`，防跨 `execve` 泄漏）：
   - `C` 在 `pre_exec` 内**调用 `prctl` 之前**，仅用异步信号安全调用向 `child_forked_wfd` 写 1 字节 `'F'`（证明 `fork()` 已完成、`C` 已存在、`P` 尚未上报身份、`prctl` 尚未执行），再阻塞 `libc::read(parent_dead_rfd, &mut b, 1)`；
   - `R` 收到 `'F'` 后立刻 `SIGKILL` `P` 并 `waitpid(P)` 确认 `P` 死于 `SIGKILL(9)`，随后关闭 `parent_dead_wfd` → `C` 读到 EOF 返回 `0`，立即执行与生产完全一致的 `prctl(PR_SET_PDEATHSIG, SIGKILL, 0, 0, 0)`（返回 `0`）与 `getppid() != expected_ppid` → `_exit(127)`；
   - `R` 收养并 `waitpid` 回收 `C`，硬断言 **`WIFEXITED && WEXITSTATUS == 127` 且目标 marker 文件不存在**，收割至 `ECHILD`；超时先判失败再清场。
4. 保留连续压测作为补充，不替代 S2b-1 / S2b-2。

### 4.2 S3 管道两端归属与 `F_GETPIPE_SZ` 唯一读端方案

统一协调 `692fd19`（曾写仅 `R` 查）与 `56e0ecd`（`P` 持有读端并读前缀），**绝不跨进程照抄裸 fd 整数**：

- **管道两端归属**：
  - `stderr` 写端：仅由被测子进程 `C` 持有（fd 2；`P` 侧副本已由 `Command::spawn()` 在 `fork()` 后关闭）；
  - `stderr` 读端：仅由辅助父进程 `P` 独占持有（`child.stderr.take()` 的唯一 `OwnedFd`；**`R` 及其他线程/进程零副本，保证全拓扑严格唯一读者**）。
- **`F_GETPIPE_SZ` 查询与传递**：
  - 由持有该读端的 **`P` 自己**对其 `stderr_read.as_raw_fd()` 调用 `libc::fcntl(fd, libc::F_GETPIPE_SZ)` 取得内核实际容量 `pipe_cap`（该 `#[cfg(test)]` 辅助明确单列于第 6 节报批表）；
  - `P` 从同一 `stderr_read` 读取首块 `first_read_len`（`1..=4096` B）校验与对照 protobuf 前缀一致，随后**停止读取但保持 `stderr_read` 打开**（避免提前触发 `SIGPIPE`），仅将纯整数 `(C.pid, C.starttime, first_read_len, pipe_cap)` 经控制管道发给 `R`；
  - `R` 校验 `pipe_cap > 0` 且 **`total_len > first_read_len + pipe_cap`**，独立核对 `/proc/<C.pid>/stat` 与 `/proc/<C.pid>/status` 同身份且存活后 `SIGKILL(9)` 杀 `P`，在有界窗口轮询 `waitpid(C.pid, WNOHANG)` 硬断言 `WTERMSIG == 9`（无兜底杀，超时先判失败）、收割至 `ECHILD`、验证后续小载荷服务正常。
- 父仍在时的取消/截止与提前关读端（`BrokenPipe`/`SIGPIPE`）保留为独立用例，不冲销 `8dec784` 退出 `101`。

---

## 5. 差额 5（P1）· 测试位置、Crate 可见性与既有集成用例全映射

接受 G `6a4ebde` 对集成测试独立编译（`E0603` / `E0425`）的核验结果：**绝不为了测试导出任何公开诊断 API**，严格按两文件边界切分：

1. **包外集成侧 `crates/plugin-xray/tests/linux_core.rs`（仅使用公开 API，全部 6 项既有用例逐一映射保留）**：

   | 既有用例名与冻结行号 | 属性 / 范围 | 保留与验证方式（仅公开 API） | 独立精确调用命令 |
   |---|---|---|---|
   | `a_silent_core_is_deadlined_without_blocking_on_read`（`L124–210`） | `#[ignore]`, `PC07_XRAY_BIN` | 仅用 `VerifiedCore::verify`、`convert_to_protobuf`、`ConvertedConfig::parse`；预算仅作选点，快核 `Ok` 零容差校验 `outer_elapsed <= budget` + 4000 出站，`Unavailable` 如实报告 `outer_elapsed` 与 `outer_elapsed - budget`（无 30/50 ms 放宽，不碰私有类型） | `cargo test -p plugin-xray --test linux_core a_silent_core_is_deadlined_without_blocking_on_read -- --ignored --exact --nocapture` |
   | `conversion_semantics_for_the_four_request_classes`（`L216–358`） | `#[ignore]`, `PC07_XRAY_BIN` | 原样保留（4 类请求语义 + 截断拒绝） | `cargo test -p plugin-xray --test linux_core conversion_semantics_for_the_four_request_classes -- --ignored --exact` |
   | `conversions_refusing_bad_inputs`（`L363–394`） | `#[ignore]`, `PC07_XRAY_BIN` | 原样保留（坏 JSON / 未知协议拒绝） | `cargo test -p plugin-xray --test linux_core conversions_refusing_bad_inputs -- --ignored --exact` |
   | `concurrent_conversions_stay_intact`（`L399–456`） | `#[ignore]`, `PC07_XRAY_BIN` | 原样保留（6 路并发独立出站校验） | `cargo test -p plugin-xray --test linux_core concurrent_conversions_stay_intact -- --ignored --exact` |
   | `sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`（`L467–547`） | `#[ignore]`, `PC07_XRAY_BIN` | 原样保留（密封匿名快照替换/重写拒绝矩阵） | `cargo test -p plugin-xray --test linux_core sealed_snapshot_execution_survives_replacement_and_refuses_rewrites -- --ignored --exact` |
   | `field_rule_wire_numbers_match_the_locked_upstream_definition`（`L568–633`） | 无核心默认运行 | 原样保留（Router wire 编号交叉核对） | `cargo test -p plugin-xray --test linux_core field_rule_wire_numbers_match_the_locked_upstream_definition -- --exact` |

2. **包内单元测试侧 `crates/plugin-xray/src/supervisor.rs`（`#[cfg(test)] mod tests`）**：
   - 全部私有状态与白盒核验置于此：`GuardedSecretBuf`/`BufferSlotGuard` 6 项测试、`OwnedSpawnCommand`/`ManagedChild`/`SpawnSlot` 全故障路径与出队窗口取消、`ReaperStatus::Starting` 非阻塞移交、强引用 `Arc<ReapTrace>` 迟到实收、`ChildExecStage` 5 态分列、S1/S2a/S2b-1/S2b-2/S3（无核心 + `#[ignore]` 真核）/S4/S5/S6 与父存活取消/提前关读端测试；
   - 另置无核心各阶段 `ConversionStopReason` 确定性测试，以及 1 项 `#[ignore]` 真核白盒阶段追踪用例（使用 `pre_spawn_dur + io_run_dur / 2` 预算，校验精确 `ConversionStopReason` 或快核零容差 `CompletedOk` + 4000 出站，并分列报告 `t_handoff_or_reap_end`、`t_actual_reap_done` 与 `outer_elapsed - budget`），通过 `cargo test -p plugin-xray --lib supervisor::tests::<用例名> -- --ignored --exact --nocapture` 独立调用。

---

## 6. 更新后的最小报批清单（供 G 复核与所有者逐项裁定）

| 报批项 | 精确范围与内容 | 未批前约束 |
|---|---|---|
| **1. 拟改文件白名单** | 仅 `crates/plugin-xray/src/supervisor.rs` 与 `crates/plugin-xray/tests/linux_core.rs`（`Cargo.toml:26–31` 注释是否同步更新由所有者一并裁定）；`lib.rs`、`capabilities.rs`、`rpc.rs`、`Cargo.lock`、`contracts/core-lock.json` 冻结 | 零写入、零推送 |
| **2. `Cargo.toml:26–31` `libc = "=0.2.191"` 用途扩批** | 零新增 crate 或版本/校验和变更；批准将 Linux x86_64 锁版本 `libc` 从 B5 `memfd_create`/`fcntl` 扩展至生产（`prctl(PR_SET_PDEATHSIG)`、`getppid`、`_exit`）及 `#[cfg(test)]`（`prctl(PR_SET_CHILD_SUBREAPER)`、`waitpid`、`fcntl(F_GETPIPE_SZ)`、`write`、`read`） | 未批不扩用、不改注释 |
| **3. 生产唯一 `pre_exec` `unsafe`** | `supervisor.rs` Linux x86_64 GNU LP64 `mod pdeathsig_spawn`：5 参定宽 `prctl(PR_SET_PDEATHSIG, SIGKILL, 0, 0, 0)` + `getppid()` + `_exit(127)`（父 PID 用安全 `std::process::id()`） | 未批不实施 |
| **4. 测试侧隔离观测 `unsafe` 与 B1-4 替代判据** | 仅 `supervisor.rs` `#[cfg(test)]` 隔离子进程内使用（零污染主测试进程、零公开诊断 API）：`R`（5 参 `PR_SET_CHILD_SUBREAPER`、`waitpid`）、`P`（S3 对独占读端调 `F_GETPIPE_SZ` 传整数至 `R`）、S2b-2 `pre_exec` 钩子（1 B `libc::write`/`libc::read`）；批准 S1–S6 + 父存活用例作为 B1-4 门禁（保留 `8dec784` 5 过与退出 `101`、`204.708 ms / 327.871 ms` 分列） | 未批不实施、不改判旧失败 |
| **5. 三段分离执行** | ① 批准后 `#pc08a-linux1` 在上述两文件实施并本地提交送审 → ② `#pc08a-linux1-verify` 独立执行无核心 Linux 复验 → ③ 另批 `#pc08a-linux1-verify` 对同一新树执行受限真核复验 | 未批不构建、不跑测试/真核 |
