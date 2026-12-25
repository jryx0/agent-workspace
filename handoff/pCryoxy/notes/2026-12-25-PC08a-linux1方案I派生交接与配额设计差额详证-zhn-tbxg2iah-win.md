---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 派生交接、配额与父死/截止设计差额（回应 G `686d629`）

2026-12-25 21:08 UTC+8。由原实施会话 `#pc08a-linux1` 提交，回应 [G `686d629`](../2026-12-25-G复审08派生交接与09锁冲突定点证据-hzh-mac-b.md)，沿用并引用 [`56e0ecd`](../2026-12-25-PC08a-linux1输出约束与父退出修订设计-zhn-tbxg2iah-win.md) 已接受章节（不重写已接受内容）。

**范围与边界**：仅补方案 I 的四组设计差额与最小报批清单；产品仓与工作树 `antigravity-pc08a-linux1` 保持停写在 `1a5c422fe6392a52bb2c257397b185849b08c9cf`（零改动、零推送）；`#pc08a-linux1-verify` 保持独立；B1-4 P1 保留，`8dec784` 旧五项与断管退出 `101` 分列，热转换保持关闭；未执行任何新测试、真核、安装、跟踪或凭据操作。

---

## 1. 差额 1（P1）· 已核执行对象与子进程跨交接全程所有权协议

### 1.1 执行对象跨线程保活（`OwnedSpawnCommand` + `Arc<File>`）

冻结树 `supervisor.rs:122–136, 183–190, 483–497, 799–814` 原由 `VerifiedCore` 在同步借用期内持有 `_held: File` 并以 `/proc/self/fd/<raw_fd>` 构造 `Command`。改为跨线程排队派生后，不能依赖借用、裸 fd 编号或前置一次检查保活：

1. **私有句柄共享化（零公开签名与 Windows 变更）**：仅在 `#[cfg(all(target_os = "linux", target_arch = "x86_64"))]` 下将 `VerifiedCore` 内部私有字段 `_held: File` 改为 `held: Arc<File>`。
2. **`OwnedSpawnCommand` 绑定**：定义私有结构：
   ```rust
   struct OwnedSpawnCommand {
       _executable_handle: Option<Arc<File>>, // 生产路径始终 Some(Arc::clone(&core.held))；受控单测可 None
       command: Command,
   }
   ```
   在 `still_matches_before(deadline)` 通过后，先 `Arc::clone(&self.held)`，再基于该持有的 `Arc<File>` 的 `as_raw_fd()` 构造 `/proc/self/fd/<raw_fd>` 并与 `Arc<File>` 一同装入 `OwnedSpawnCommand`，随后移交至 `SpawnRequest`。
3. **保活生命周期**：`OwnedSpawnCommand` 随 `SpawnRequest` 在队列中移动，并在 `"pcryoxy-spawner"` 执行 `command.spawn()` 期间全程存活；直到 `spawn()` 返回结果明确（`Ok(child)` 或 `Err`）或请求在 `Queued` 态被撤销丢弃时，才在派生线程中释放该 `Arc<File>`。即使调用方超时返回并释放最后一份外部 `VerifiedCore`，fd 仍由 `OwnedSpawnCommand` 保持打开且指向同一密封匿名 inode，绝不关闭或被复用。
4. **四项必验清单（无核心单测）**：
   - **队列撤销**：请求在 `Queued` 态超时撤销 → 零创建子进程、`OwnedSpawnCommand` 丢弃后 `Arc::downgrade` 弱引用计数归 0；
   - **派生中超时**：用测试屏障暂停在 `Spawning` 进入 `spawn()` 前，调用方超时返回并释放最后一份 `VerifiedCore` → 屏障内 `Weak::upgrade().is_some()` 且 `/proc/self/fd/<fd>` 仍指向同一 `(st_dev, st_ino)`；
   - **调用方释放最后一份 `VerifiedCore`**：同上验证释放外层 `VerifiedCore` 后，放行屏障仍能成功 `execve` 该密封 `memfd`，待 `spawn()` 返回后 `Weak::upgrade()` 归 `None`；
   - **启动失败**：`EACCES`（`MFD_NOEXEC_SEAL`）或 `prctl` 失败 → `OwnedSpawnCommand` 释放句柄、退还配额、零子进程创建。

### 1.2 消除「发送成功却无人接收」漏洞（`ManagedChild` + 每请求 `Arc<(Mutex<SpawnSlot>, Condvar)>`）

接受 G `686d629` 100/100 标准库反例：普通 `mpsc::Sender::send` 成功不保证接收端未在接收超时后销毁，`Child` 被丢弃不会自动终止或回收。方案 I **彻底放弃普通 `mpsc` 回复通道**，改为 RAII 唯一所有者 `ManagedChild` 与每请求共享状态槽 `SpawnSlot`：

1. **唯一可移动所有者 `ManagedChild`**：
   ```rust
   struct ManagedChild {
       inner: Option<(Child, ConversionReaperGuard)>,
   }
   ```
   - `command.spawn()` 返回 `Ok(child)` 的**下一行**即构造 `ManagedChild`，同时绑定 `Child` 与预留的 `ConversionReaperGuard`；
   - 仅提供两个显式消费方法：`into_parts()`（仅当已确认 `wait` 退出后由调用方拆解 `reaper_guard`）与 `reap_and_consume(deadline)`（调用 `reap_with_guard` 并返还结果）；
   - **`Drop` 兜底（恰好一次）**：若 `ManagedChild` 在**任何位置**未经消费即被 `Drop`（包含写入失败、已放入 `SpawnSlot` 却无人接收、调用方已取出但未接管即 unwind/panic、派生方 panic、通道关闭），`Drop` 自动执行 `kill_child(&mut child)` + `park_for_reap_guarded(child, Some(&mut guard))`（非阻塞 `kill` + 移交后台 reaper，绝不在 `Drop` 内阻塞 `wait`）。
2. **每请求共享状态槽 `Arc<(Mutex<SpawnSlot>, Condvar)>`**：
   ```rust
   enum SpawnSlot {
       Queued,
       CancelledBeforeSpawn,
       Spawning,
       SpawningCallerLeft,
       Ready(Result<ManagedChild, SpawnFailure>),
       Taken,
   }
   ```
   - **派生方永不阻塞**：派生方取得 `SpawnSlot` 短锁，若见 `Spawning` / `SpawningCallerLeft` 且已构造 `ManagedChild`，在锁内直接写入 `SpawnSlot::Ready(Ok(mc))`，立即 `cvar.notify_one()` 并退出锁、丢弃自身 `Arc`（**绝不等待慢调用方**）。
   - **调用方离场前复查**：调用方 `cvar.wait_timeout` 返回或超时/取消时，持 `SpawnSlot` 短锁：
     - 若见 `Ready(res)` → 置 `Taken`、出锁，若已超时则立即在**锁外** `drop(mc)`（触发 `ManagedChild::drop` 强杀移交 reaper）；
     - 若调用方在出锁前或 `wait_timeout` 期间直接 panic 跳过该步，`ManagedChild` 仍安放在 `SpawnSlot::Ready` 内，直到最后一份 `Arc<SpawnSlot>` 释放时自动执行 `ManagedChild::drop`。
3. **六种故障路径「恰好一次」核对表**：
   - **路径 A（派生方发送时调用方已超时标记 `SpawningCallerLeft`）**：`Ready(Ok(mc))` 写入后，调用方已离开；待调用方或派生方最后一份 `Arc` 释放（或调用方复查取出后锁外 `drop`），`ManagedChild::drop` 触发一次；
   - **路径 B（成功投递后无人接收——对应 G 反例第二组）**：派生方写入 `Ready(Ok(mc))` 并 `notify_one()` 后丢弃 `Arc`；调用方因超时离场时未取出，则调用方持有的最后一份 `Arc` 释放时立即触发 `ManagedChild::drop`；
   - **路径 C（已接收未接管）**：调用方刚从 `SpawnSlot` 取出 `mc` 尚未进入 `run_conversion` 后续逻辑即发生错误或 panic → `mc` 自动 `Drop` 强杀移交；
   - **路径 D（调用方 panic）**：未取出由 `Arc` 末份释放触发 `Drop`；已取出由栈展开触发 `Drop`；
   - **路径 E（派生方 panic）**：若在 `spawn()` 前 panic，队列内 `ConversionReaperGuard` 随请求 `Drop` 释放配额、零创建；若在 `spawn()` 后写入 `SpawnSlot` 前 panic，`mc` 随栈展开立即 `Drop` 强杀移交；`SpawnerExitGuard` 同步置 `Dead` 并唤醒所有等待者；
   - **路径 F（通道关闭）**：队列清空时未决 `SpawnRequest` 随 `Drop` 释放 `OwnedSpawnCommand` 与 `ConversionReaperGuard`。

### 1.3 启动结果未定、竞争决胜点、晚到观测、停摆拒绝与禁写失效配置

1. **唯一原子决胜点（`SpawnSlot` 短锁）**：
   - 调用方取消/超时：持 `SpawnSlot` 锁，若状态为 `Queued` → 改为 `CancelledBeforeSpawn`，**直接从 `SpawnerQueue` 摘除该项**并释放队槽，明确记为 `ConversionStopReason::CancelledInSpawnQueue`（**证实零创建**）；若状态为 `Spawning` → 改为 `SpawningCallerLeft`，明确记为 `ConversionStopReason::TimedOutWhileSpawning`（**绝不声称零创建**）；
   - 派生方准入：出队后、调用 `command.spawn()` 前持 `SpawnSlot` 短锁，**最后一次核对** `Instant::now() < req.deadline` 且状态为 `Queued`；通过才转为 `Spawning` 并立即出锁执行 `spawn()`；若已超时或为 `CancelledBeforeSpawn` 则直接放弃（零创建）。
2. **通道断开/派生线程退出不推断零创建**：若调用方在 `SpawnSlot` 见派生器 `Dead`：原态为 `Queued` 标 `SpawnerDeadBeforeSpawn`；原态为 `Spawning` 标 `SpawnerFailedIndeterminate`（不假定未创建）。
3. **晚到结果观测**：每请求携带私有 `Arc<TraceState>`（含 `AtomicBool`/`Mutex<TraceData>`）；若派生方在 `SpawningCallerLeft` 后 `spawn()` 完成并 `drop(mc)`，同步在 `TraceState` 原子写入 `child_spawned = true`、`t_spawn_end` 与 `t_handoff_or_reap_end`，并在移交给 `PendingReap` 时附带 `Weak<TraceState>` 供后台 reaper 实收后回填 `t_actual_reap_done`。
4. **派生线程停摆与退出有界拒绝**：调用方仅在 `Condvar::wait_timeout(deadline.saturating_duration_since(Instant::now()))` 等待，到点立即离开决不永久阻塞；若 `"pcryoxy-spawner"` 异常退出，`SpawnerExitGuard` 将全局状态置 `Dead`、排空剩余队列项并 `notify_all()` 唤醒全部等待者，后续请求在入队前非阻塞直接返回 `Err(CoreError::Unavailable)`。
5. **锁外回收**：所有 `drop(mc)`、`kill_child` 与 `park_for_reap_guarded` 均在释放 `SpawnSlot` 锁与 `SpawnerQueue` 锁**之后**执行。
6. **绝不向失效请求写入配置**：`json: &[u8]` **不放入 `SpawnRequest`**。仅当调用方在 `deadline` 之前实际取回 `Ok(mc)`，且再次确认 `Instant::now() < io_deadline` 后，才将 `Zeroizing::new(json.to_vec())` 交给写线程写入 `stdin`；任何撤销、超时或失效请求零启动写线程、零写入配置字节。

---

## 2. 差额 2（P1）· 四项独立配额与精确内存核算边界

接受 G 两项确定性演算反例（写线程先退还 1 槽导致 64 槽可准入 63 请求；派生停滞 32 超时退双槽再入 32 累积 64 保留名额）。方案 I 将「并发请求」「派生排队」「OS 工作线程」「子进程持有」拆为 **4 项相互独立的显式配额**（全部非阻塞 fail-closed）：

| 配额常量 | 守卫与持有期 | 上限 | 释放时机与满时行为 |
|---|---|---:|---|
| `MAX_CONCURRENT_CONVERSIONS` | `ConversionRequestGuard`（独立 `AtomicUsize`） | **32** | 从进入 `convert_parsed`（校验通过后）持有至离开 `convert_parsed`（含解析结束或错误退出）；**不随写线程早退归还**；满时非阻塞返回 `Unavailable` |
| `MAX_SPAWN_QUEUE` | 显式有界 `SpawnerQueue`（`VecDeque`） | **32** | 满时非阻塞返回 `Unavailable`；调用方在 `Queued` 态超时撤销时**立即从队列摘除该项释放队槽** |
| `MAX_IN_FLIGHT_WORKERS` | `InFlightGuard`（`IN_FLIGHT`） | **64** | 仅计真实创建且存活的读/写 OS 工作线程（每存活请求最多 2 槽）；由各自工作线程退出时 `InFlightGuard::drop` 归还 |
| `MAX_PENDING_REAPS` | `ConversionReaperGuard` + `ReaperState` | **64** | `reserved_children + pending.len() + in_flight_reaps <= 64`；涵盖排队/派生/运行/后台待回收全部子进程；满时非阻塞拒绝 |

### 逐项精确内存核算边界

1. **输入缓冲**：`Zeroizing<Vec<u8>>`（大小 `json.len()`），仅在取得 `Ok(mc)` 且未超 `io_deadline` 时分配给写线程，写完/取消即释放零化。
2. **匿名管道内核缓冲**：**严禁以 POSIX `PIPE_BUF` 原子写入界限（`pipe(7)`）替代管道容量**。每请求 2 条匿名管道（`stdin`、`stderr`），其内核环形缓冲按系统页与 `fcntl(F_GETPIPE_SZ)` 实际容量（受 `/proc/sys/fs/pipe-max-size` 与 `pipe-user-pages-*` 约束）核算，随两端 fd 关闭立即释放。
3. **`SecretBuf` 暂存与扩容瞬态峰值**：产物上限 `MAX_OUTPUT = 256 * 1024 * 1024`（256 MiB），单请求按需增长（初始 64 KiB）。**明示 `lib.rs:167–175` 扩容瞬态**：`SecretBuf::extend` 倍增扩容期间新旧两块缓冲短时共存（最坏到达 `MAX_OUTPUT` 附近最后一次倍增时，瞬态峰值约 `1.5×–2× MAX_OUTPUT`，随即旧缓冲 `zeroize()` 立即释放）。全进程在飞 `SecretBuf` 受 `MAX_CONCURRENT_CONVERSIONS = 32` 封顶。
4. **回执队列**：不复制产物字节，仅移动 `Zeroizing<Vec<u8>>` 指针，零额外数据拷贝。
5. **解析副本**：`parse_product_within_deadline` 期间 `ConvertedConfig`（`prost` 解码结构）与原始 `product` 短时共存；`lib.rs:1007` 解构取出 `converted` 后立即丢弃 `_protobuf`。
6. **子进程独立地址空间**：受 `MAX_PENDING_REAPS = 64` 硬封顶（活跃 + 待回收总计 ≤ 64）。
7. **移交上层边界**：`convert_to_protobuf` 将 `Zeroizing<Vec<u8>>` 移交外部调用方后，后续生命周期与内存归调用方核算，不再计入 `supervisor` 在飞配额。
8. **保留全部既有门禁**：等界（`256 MiB`）、多一字节（`256 MiB + 1 B`）、先 `exit 0`、写失败、无 EOF、并发取消与最终归零门禁全部保留。

---

## 3. 差额 3 · 父死三事件、ABI/`unsafe` 精确论证与 S2a/S2b/S3 测试协议修正

### 3.1 父死三事件与线程退出分列

- **明确分列三事件**：① 内核投递 `SIGKILL(9)` → ② 子进程实际终止退出 → ③ 观测者/父侧 `waitpid` 完成回收并移除 `/proc/<pid>`。
- **调用线程退出**：`lib.rs:1008` `spawn_blocking` 调用线程正常退出不触发 `PDEATHSIG`（子进程由 `"pcryoxy-spawner"` 创建）；若调用线程异常 panic，由 `ManagedChild::drop` / `SpawnSlot` 末份 `Arc` 兜底回收。
- **常驻派生线程 `"pcryoxy-spawner"` 异常退出**：`SpawnerExitGuard` 原子置全局状态为 `Dead`、排空未入池请求并唤醒全部等待者；`Spawning` 态未决请求标 `SpawnerFailedIndeterminate`；后续请求非阻塞 fail-closed 零创建；已存在子进程由内核投递 `SIGKILL` 并由 `ManagedChild`/reaper 回收，零僵尸。

### 3.2 去除 `libc::getpid()`，目标 ABI 与全部 `unsafe` 精确论证

1. **`fork` 前父 PID 零 `unsafe`**：改为安全标准库 `std::process::id() as libc::pid_t`。
2. **目标 ABI 与 `prctl` 参数宽度**：
   - 目标三元组：`x86_64-unknown-linux-gnu`（System V AMD64 LP64，`c_int` 32 位、`c_ulong` 64 位）；
   - 对照 Linux `prctl(2)` 与 glibc 2.39 `sysdeps/unix/sysv/linux/prctl.c#L20-L35`（以 `va_arg(ap, unsigned long)` 固定读取 4 个变参），**所有 `prctl` 调用均显式传入完整 5 个定宽参数**（第 1 参 `c_int`，第 2–5 参全部显式转为 `libc::c_ulong`，零省略变参）。
3. **生产侧唯一 `pre_exec` `unsafe` 论证（`mod pdeathsig_spawn`，仅 Linux x86_64）**：
   - `CommandExt::pre_exec` 闭包按值捕获 `expected_ppid: libc::pid_t`（`Copy`）；
   - 仅执行以下 async-signal-safe 操作（**零堆分配、零锁、零格式化、零 panic**）：
     1. `let rc = libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGKILL as libc::c_ulong, 0 as libc::c_ulong, 0 as libc::c_ulong, 0 as libc::c_ulong);` 若 `rc != 0` 立即 `return Err(std::io::Error::last_os_error());`（仅读取线程局部 `errno`，阻止 `execve`）；
     2. `if libc::getppid() != expected_ppid { libc::_exit(127); }`（`getppid` 与 `_exit` 均为 POSIX async-signal-safe，直接终止于 `execve` 前，不运行任何析构）。
4. **测试侧隔离观测子进程 `R` 全部 `unsafe` 清单（仅 `#[cfg(test)]`，仅在隔离子进程 `R` 内部运行，不污染主测试进程）**：
   - `libc::prctl(libc::PR_SET_CHILD_SUBREAPER, 1 as libc::c_ulong, 0 as libc::c_ulong, 0 as libc::c_ulong, 0 as libc::c_ulong)`（5 参定宽，启用孤儿收养）；
   - `libc::waitpid(pid, &mut status, libc::WNOHANG)`（定参，检查 `-1` 区分 `EINTR`/`ECHILD`，`>0` 时解析 `WIFSIGNALED`/`WTERMSIG`/`WIFEXITED`/`WEXITSTATUS`）；
   - `libc::fcntl(fd, libc::F_GETPIPE_SZ)`（查询实际管道内核容量字节数，用于 S3 数学证明）。
5. **明确申报 `Cargo.toml:26–31` `libc` 用途扩批**：`Cargo.toml` 当前明确限定 `libc = "=0.2.191"` 仅用于 B5 `memfd_create`/`fcntl`；虽零新增 crate 或版本变更，上述 `prctl`/`getppid`/`_exit`/`waitpid`/`F_GETPIPE_SZ` 复用同版本仍明确属 **`libc` 用途扩批**，单列报批，未批不改 `Cargo.toml` 注释。

### 3.3 S2a / S2b / S3 测试协议精准修正

- **S2a（身份不符拒绝于 `execve` 前）**：刻意注入 `expected_ppid != actual_ppid`，断言子进程在 `execve` 前以 **`_exit(127)`** 退出（`WIFEXITED && WEXITSTATUS == 127`）且受控程序 marker 文件不存在（**不再统一要求信号 9**）。
- **S2b（确定性覆盖「已创建但尚未回报身份的后代」）**：
  - `R` 启用 `PR_SET_CHILD_SUBREAPER = 1`；同步点确认 `P` 已进入 `Spawning` 发起派生但**尚未向 `R` 回报 `C.pid`** 时，`R` 立即对 `P` 发 `SIGKILL` 并 `waitpid(P)` 确认 `P` 死于 `SIGKILL(9)`；
  - 随后 `R` 限时轮询 `waitpid(-1, WNOHANG)`，**硬断言至少收割到 `≥ 1` 个未回报孤儿后代**（彻底杜绝把「0 后代」当成命中），逐个核实退出原因（`prctl` 前 `_exit(127)` 且无 marker / `prctl` 后 `WTERMSIG == 9`），直至 `waitpid(-1, WNOHANG)` 返回 `ECHILD` 完成无遗漏核对；超时先判测试失败再清场并核 `ECHILD`。随机压力仅作附加证据。
- **S3（确定性证明「写入已开始且确有未写完数据」）**：
  - **无核心基线**：用受控同步点子进程，写首块标记后阻塞等待继续写入；
  - **大载荷 / 真核**：设 `total_len = control.len()` 与实测 `pipe_cap = fcntl(stderr_fd, F_GETPIPE_SZ)`，前置硬断言 **`total_len > first_read_len + pipe_cap`**；单读者仅读 `first_read_len`（≤ 4096 B）校验前缀后停止读取，由鸽巢原理数学证明仍有至少 `total_len - first_read_len - pipe_cap > 0` 字节未写完；
  - 保持同一 `(pid, starttime)`、独立退出状态（`WTERMSIG == 9`）、无测试守卫干预、最终回收与后续转换可用；S1、S4–S6 保留；另单列「父仍在时取消及生产提前关读端有界拒绝与回收」用例；明确不以父死信号 9 冲销旧断管失败 `101`。

---

## 4. 差额 4 · 截止预算公式、`ConversionStopReason` 与撤回 30/50 ms 门禁

1. **修正运行期预算公式（计入排队与创建耗时）**：
   - 基线测量经 `ConversionTrace` 取得 `pre_spawn_dur = baseline.t_spawn_end`（完整覆盖前置复核 + 配额 + 排队 + `spawn()`）与 `io_run_dur = baseline.t_io_end - baseline.t_spawn_end`；
   - 运行期超时用例预算改为 **`budget = pre_spawn_dur + io_run_dur / 2`**，确保大概率越过创建阶段进入运行期（若快核仍提前完成则按快核成功零容差分支校验）。
2. **细粒度 `ConversionStopReason`（互斥终态枚举）**：
   在包内私有 `ConversionTrace` 中精确记录终止原因，**不单凭 `child_spawned == true` 混同其他错误**：
   - `CompletedOk`
   - 前置/排队：`InvalidBudget`、`RehashFailed`、`RehashExpiredBeforeSpawn`、`ReaperAcquireExpired`、`ConcurrentCapRejected`、`SpawnQueueFull`、`SpawnerDeadBeforeSpawn`、`CancelledInSpawnQueue`
   - 创建期：`TimedOutWhileSpawning`、`SpawnerFailedIndeterminate`、`SpawnFailed`
   - 运行期：`PostSpawnWorkerSetupFailed`、`RuntimeIoDeadlineExpired`、`RuntimeReaderFailed`、`RuntimeOverLimit`、`RuntimeWriterBrokenPipe`、`ChildNonZeroExit`、`ChildWaitDeadlineExpired`、`ChildExitedPastDeadline`、`ParseInvalidConfig`、`ParseDeadlineExpired`
3. **确定性阶段触发与双时间记录**：
   - 无核心单测实现前置超时、队列撤销、派生期超时、运行期 I/O 超时、等待超时、启动后故障、读取错误、解析超时等各阶段的确定性触发；
   - 每次调用同时记录 `ConversionTrace`（含 `deadline_at`、移交 `t_handoff_or_reap_end`、实收 `t_actual_reap_done`、`stop_reason`）与调用方外测总耗时 `outer_elapsed`。
4. **正式撤回 30/50 ms 放宽门禁**：
   - **快核成功路径**：保持严格零容差 `outer_elapsed <= budget` + 完整 4000 出站语义校验；
   - **超时/拒绝路径**：硬核命中精确目标 `stop_reason` 与零创建/回收/归零不变量，如实上报实测 `outer_elapsed - budget` 差值供 G 审查，**不再以 30/50 ms 作为预设放宽门禁标准**。

---

## 5. 最小报批清单（供 G 复核与所有者逐项授权）

1. **拟改文件白名单**：仅 `crates/plugin-xray/src/supervisor.rs` 与 `crates/plugin-xray/tests/linux_core.rs`（`capabilities.rs`、`lib.rs`、`rpc.rs`、`Cargo.lock`、`contracts/core-lock.json` 冻结）。
2. **`Cargo.toml:26–31` `libc = "=0.2.191"` 用途扩批**：零新增 crate 或版本变更，批准将既有 `libc` 用途扩展至 `prctl`/`getppid`/`_exit`/`waitpid`/`F_GETPIPE_SZ`（及是否允许同步更新该注释）。
3. **生产侧唯一 `pre_exec` 异步信号安全 `unsafe`**：5 参定宽 `libc::prctl(PR_SET_PDEATHSIG, SIGKILL, 0, 0, 0)` + `libc::getppid()` + `libc::_exit(127)`（`fork` 前改用安全 `std::process::id()`）。
4. **测试侧隔离观测子进程 `R` 辅助**：`#[cfg(test)]` 下仅在隔离子进程 `R` 调用 5 参定宽 `prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)`、`waitpid`、`fcntl(F_GETPIPE_SZ)` 及修正后 S1–S6 独立观测协议。
5. **分阶段实施与验证授权**：经 G 复核与所有者批准后，先由 `#pc08a-linux1` 在两文件实施并做无核心验证 → 再另批 `#pc08a-linux1-verify` 对同一新树执行受限真核复验（其余 6 项库内忽略、控制更新重放、Windows 与组合树统一门禁继续保留）。
