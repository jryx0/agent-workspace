---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 输出约束与父退出修订设计（回应 G `f81b679` 二审退修）

2026-12-25 20:32 UTC+8。由原实施会话 `#pc08a-linux1` 提交，续 [`2957c7e`](../2026-12-23-PC08a-linux1真核断管失败定界与返修提案-zhn-tbxg2iah-win.md)、[`8dec784`](../2026-12-21-pCryoxy-PC08a-linux1-B1-4真核5加1原生Linux独立复验-zhn-tbxg2iah-win.md)、[G `95e196b`](../2026-12-23-G复审08真核断管与09分平台取证-hzh-mac-b.md) 及 [G `f81b679`](../2026-12-25-G复审08输出方案与09双平台写锁及隔离偏差-hzh-mac-b.md)。

**本次交付严格只提交修订设计**：产品仓与工作树停写在 `1a5c422fe6392a52bb2c257397b185849b08c9cf`，未执行任何新测试、无核心模型、真核运行、安装、跟踪、凭据操作或产品写入；不重做已签实物与断管实验；原 `#pc08a-linux1-verify` 保持独立。

---

## 1. T2 自检、设备映射、全卡认领、冻结树、勘误与授权边界

- **T2 与共享仓同步**：遵循 `global/rules.md` (`v4.0.2`)，经 Git Bash 执行 `startup-check.sh --project pCryoxy` 退出 `0`（`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3` 无 `pCryoxy` 挂起、`PROJECT_HOOK(pCryoxy): OK`）；持 `~/.agent-tools/run/git.lock` 拉取共享仓至 `31fa55d`（含 G `f81b679`）。
- **设备映射与代理策略**：本机 `zhn-tbxg2iah-win`（hostname `Zhn-TBXG2IAH`，os `win`，主设备暂定；按 `_devices.md` 执行 Gitee `origin` 直连、GitHub `backup` 走本机常驻 `socks5://127.0.0.1:10808`，与 Mac 侧直连策略按设备分列互不混用）。逻辑根映射：`~/` → `C:\Users\Zhn_X\`、`~/.agent-shared` → `C:\Users\Zhn_X\.agent-shared`、`~/.agent-tools` → `C:\Users\Zhn_X\.agent-tools`、`~/source` → `C:\Users\Zhn_X\source`。
- **全卡认领与冻结树复核**：
  - `08 · PC-08a-linux1`：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1` 原认领 `doing` 停写；`#pc08a-linux1-verify` 保持独立。工作树 `~/source/pCryoxy.wt/antigravity-pc08a-linux1`（分支 `agent/antigravity/pc08a-linux1`）`git status --porcelain` 空，`HEAD = 1a5c422fe6392a52bb2c257397b185849b08c9cf`、`HEAD^ = c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`、`tree = 30ceb8aee9780ac7a7b12d461067a36ed2d90a73`，Gitee `origin` 与 `github` `ls-remote` 一致，4 关键文件 SHA-256 保持不变；
  - `09 · PC-09-fix2`：`#pc09-b8-03` `doing`，H 未交还；`06 · PC-14a-ready` 仍冻结；不越界触碰两卡文件或认领。
- **既有裁定与分开记录**：主案 A（`2957c7e`）未准入，正式撤回；B1-4 的 P1 保留；`8dec784` 真核旧五项通过（`linux_core` 5/0/0）与断管失败退出 `101`（`TimedOutKilled(Some(9))`）分开记录；热转换全局保持关闭；无变化历史门禁不重签。
- **对 `2957c7e` 的三项勘误与过度表述撤回**：
  1. **行号勘误**：`1a5c422` `crates/plugin-xray/src/supervisor.rs` 中，第 `805–807` 行是调用 `core.command(...)`（第 `808` 行）前的截止检查，命令返回后的截止检查位于第 **`809–811`** 行（`2957c7e` 误标为 `804–806`，现更正）。
  2. **现场实测边界收紧**：撤回 `2957c7e` 中超出原生现场证据的定值表述（不再把现场管道容量写死为 64 KiB、不再把读者数写死为 `2→1`、不再把收养者写死为 PID 1、不再把 5 秒观测直接断言为“永久阻塞”）。明确：`8dec784` 实测仅证明“5 秒内未自然退出、由守卫强杀 `SIGKILL(9)` 并回收”；`os.Create`（含 `O_RDWR | O_TRUNC`）重开管道可能自持读端属于与上游 `protobuf.go` 及 Go `os/file.go#L399` 吻合的机制解释；旧 12-14 `141` 仅作历史出处保留。
  3. **撤回 `2957c7e` 主案 A**：接受 G `f81b679` 的四项 P1 否决及 Darwin 10/10 反例（5 ms 轮询防不住单次 0.075–0.155 ms 1 MiB 突发写入，提前 `ftruncate(0)` 不重置写偏移导致续写后恢复 1,048,577 B，`EINVAL` 回退 `MFD_CLOEXEC` 无不可执行保证，且 `memfd` 输出超出 B5 可执行镜像范围）。

---

## 2. 方案重构结论：放弃 `out_memfd` 输出，改用「保留匿名管道 + 专用常驻派生线程 + `pre_exec(PR_SET_PDEATHSIG)`」（方案 I）

### 2.1 为何放弃 `out_memfd` 输出通道并转向方案 I

经逐项对照 G `f81b679` 四项 P1 约束，任何不改上游 `os.Create(..., O_RDWR | O_CREAT | O_TRUNC)` 的 Linux 方案都面临刚性三角约束：
- 若改用 `memfd` 输出，不能通过预分配 + `F_SEAL_SHRINK`/`F_SEAL_GROW` 限容（加 `F_SEAL_SHRINK` 会直接拒绝上游 `O_TRUNC`；只加 `F_SEAL_GROW` 会在 `O_TRUNC` 归零后拒绝后续一切写入）；唯一能在写入端硬封顶的内核机制是 `pre_exec` 设置 `RLIMIT_FSIZE`，同时仍需 `pre_exec` 设置 `PR_SET_PDEATHSIG`（否则无法覆盖父死后子进程失去响应/CPU 死循环），还要额外强制 Linux ≥ 6.3 `MFD_NOEXEC_SEAL` 核验、将 `out_memfd` 纳入 `PendingReap` 托管至确认退出后锁外擦除，并扩大 B5 授权到输出对象，引入多 GiB 级并发 shmem 峰值。
- **反观方案 I（保留现有匿名管道 `/proc/self/fd/2` + 专用常驻派生线程 `"pcryoxy-spawner"` + 最小异步信号安全 `pre_exec(PR_SET_PDEATHSIG(SIGKILL) + getppid())`）**：
  - 同样仅申请一次最小 `pre_exec` 扩权，**彻底免除** B5 `memfd` 扩权、免除 `RLIMIT_FSIZE`、免除 `MFD_NOEXEC_SEAL` 内核版本门槛、免除 `ftruncate` 续写竞态、免除多 GiB 内核中间 shmem 峰值；
  - 完整保留现有 `read_pipe_bounded`/`write_pipe_bounded`、`MAX_IN_FLIGHT_WORKERS = 64`（双槽 = 32 并发）、单锁 `ReaperState` 与 109 项既有单测的通道核心逻辑；
  - 在父异常死亡的所有四种阶段（含 `O_RDWR` 自锁管道与 CPU 死循环子进程）均由内核直接投递不可捕获、不可忽略的 `SIGKILL`。

| 对比维度 | **方案 I（修订主案，推荐）**：保留匿名管道 + 专用常驻派生线程 + `pre_exec(PDEATHSIG + getppid)` | **方案 II（备选）**：`out_memfd`（强核 `MFD_NOEXEC_SEAL` 无回退）+ 专用常驻派生线程 + `pre_exec(RLIMIT_FSIZE + PDEATHSIG + getppid)` |
|---|---|---|
| 扩权需求（均须所有者与 G 另批） | 仅 `mod pdeathsig_spawn` 极小 `pre_exec`（`prctl(PR_SET_PDEATHSIG)` + `getppid` + `_exit`）；复用既有 `libc = "=0.2.191"`；**零 B5 扩大、零新 crate 依赖、零上游补丁、零外部守护** | 除方案 I 全部扩权外，**额外**需 `setrlimit(RLIMIT_FSIZE)`、**额外**扩大 B5 `memfd` 至输出对象、强绑 Linux ≥ 6.3 `MFD_NOEXEC_SEAL` |
| 内核中间对象峰值（单请求 / 进程总计） | 单请求恒为单匿名管道内核缓冲（受内核管道容量约束，远小于 256 MiB）；32 并发总计 `≤ 32 × pipe_buf`（回收期最多 `64 × pipe_buf`） | 单请求内核 shmem 最高 `256 MiB + 1 B`（`RLIMIT_FSIZE`）；32 并发 + 回收持有最坏可达数 GiB shmem（须重设并收紧总配额） |
| 256 MiB 边界与 `+1 B` 及先 `exit 0` 行为 | 流式字节级 `append_capped`：`256 MiB` 通过，`256 MiB + 1 B` 立即 `OverLimit` 强杀；所有字节流经读端，**不可能先 `exit 0` 绕过检查** | 需 `RLIMIT_FSIZE = MAX_OUTPUT + 1`（`256 MiB + 1 B`），使写超界时要么触发 `SIGXFSZ`/`EFBIG`，要么即使子忽略错误 `exit 0` 仍因 `len == MAX_OUTPUT + 1` 被拒 |
| 不可执行保证与内核兼容 | 匿名管道在**所有 Linux 内核版本**天然不可执行，无回退缺口 | 须 `MFD_NOEXEC_SEAL` + `F_GET_SEALS` 核实 `F_SEAL_EXEC`，旧内核 `EINVAL` 必须直接拒绝无回退 |
| 擦除与释放时序 | 无 `ftruncate` 续写问题；用户态 `SecretBuf(Zeroizing)` 锁外独立零化；子进程回收沿用单锁 `ReaperState` | 必须将 `out_memfd` 所有权绑定进 `PendingReap`，仅在确认退出后锁外擦除释放 |
| 父死亡四阶段覆盖（含子进程不退出） | **全覆盖**（输入未完 / 创建登记前后 / 输出中 / 子进程挂死或忽略 `SIGPIPE`） | 同样依赖 `PR_SET_PDEATHSIG` 才能覆盖全部四阶段 |
| 拟改动文件面 | 严格限 `supervisor.rs` 与 `tests/linux_core.rs`；`capabilities.rs` 与 `lib.rs` 冻结 | 需重写 `run_conversion`、`ReaperState` 与大批读线程/槽位单测 |

以下第 3–6 节逐一直接回答 G `f81b679` 的四项 P1 问题及截止/交付要求（均以**方案 I** 为修订主案，并在关键点对照说明方案 II 约束边界）。

---

## 3. 直接回答 P1-1：写入端实际约束、请求与总体峰值、并发与回收配额、边界及 `+1 B` 行为

1. **写入端实际约束与内核中间对象峰值（严格区分「产物返回上限」与「内核中间对象占用」）**：
   - **内核中间对象占用**：方案 I 保持现有匿名管道（`Stdio::piped()`）。写方每向 fd 2 写入数据，均受内核匿名管道容量背压约束（内核页环形缓冲，受系统管道容量限制，而非 256 MiB 缓冲）；若读端停止读取，写方无法继续分配内核页；若父进程死亡，内核通过 `PR_SET_PDEATHSIG(SIGKILL)` 立即终结写方，写方不可能在父死后继续写入。
   - **用户态产物返回上限**：`read_pipe_bounded`（`supervisor.rs:984–1031`）使用 `append_capped`（`supervisor.rs:741–748`）流式累加至 `MAX_OUTPUT = 256 * 1024 * 1024`（256 MiB）。不把剩余时间换算成字节上界。
2. **并发与回收持有配额（消除单槽扩容漏洞）**：
   - **保持双工作槽不变**：`MAX_IN_FLIGHT_WORKERS = 64`，每次转换固定占用 2 槽（1 写线程 + 1 读线程），并发转换上限严格保持 **`32`**，**不因改方案而增加并发请求数**。
   - **统一子进程持有配额**：`MAX_PENDING_REAPS = 64`，`ReaperState::outstanding_children() = reserved_children + pending.len() + in_flight_reaps <= 64`。每次请求在进入 `"pcryoxy-spawner"` 之前先由 `ConversionReaperGuard::acquire(deadline)` 预留 1 槽；请求进入队列时将 `ConversionReaperGuard` 所有权一并移交 `SpawnRequest`（最多 32 个活跃排队/运行 + 最多 64 个总未决子进程），确保活跃并发与后台回收持有总量严格封顶于 `64`。
   - **总体峰值**：
     - 内核中间管道缓冲总峰值 ≤ `64 × 单管道内核容量`（远低于多 GiB shmem 风险）；
     - 用户态在飞 `SecretBuf` 峰值 ≤ `32 × MAX_OUTPUT`（单请求最高 256 MiB，异常/超限/取消路径立即释放零化；且仅在真实接收相应字节时按需增长，非预分配）。
3. **边界（`MAX_OUTPUT`）与多一字节（`MAX_OUTPUT + 1`）及先 `exit 0` 行为**：
   - `output.len() == MAX_OUTPUT` 后收到 EOF → `ReadOutcome::Done`，若子进程 `exit 0` 且解析在截止前通过则接受；
   - 收到第 `MAX_OUTPUT + 1` 字节时，`append_capped` 立即返回 `false` → `ReadOutcome::OverLimit` → 协调线程立即 `cancel_io` + `reap_with_guard`（`SIGKILL`）→ 返回 `Err(CoreError::InvalidConfig)`；
   - **兼顾子进程在检查前已 `exit 0`**：在匿名管道中，即使子进程写完 `MAX_OUTPUT + 1` 字节后立即 `exit 0`（例如总写入未超管道缓冲的边界单测或最后一块触发退出），父侧仍先从内核管道缓冲读出字节流并在 `append_capped` 命中第 `MAX_OUTPUT + 1` 字节时判定 `ReadOutcome::OverLimit`；`run_conversion` 在检验 `wait_with_deadline` 之前即已按 `ReadOutcome::OverLimit` 拒绝并返回 `Err(CoreError::InvalidConfig)`，**不可能因退出 0 先于检查而漏放**。
4. **若未来审签备选方案 II 的硬前提（对比声明）**：`F_SEAL_SHRINK` / `F_SEAL_GROW` 无法与 `os.Create` 的 `O_TRUNC` 兼容；若改用 `memfd`，必须经 `pre_exec` 设 `RLIMIT_FSIZE = MAX_OUTPUT + 1`（硬封顶内核对象为 `256 MiB + 1 B`，同时使子进程忽略 `EFBIG`/`SIGXFSZ` 强行 `exit 0` 时仍因 `len == MAX_OUTPUT + 1 > MAX_OUTPUT` 被读端拒绝），并同步大幅收紧总并发与回收持有配额。因方案 I 无须承受该代价，修订主案已放弃 `memfd` 输出。

---

## 4. 直接回答 P1-2：不可执行保证、数据寿命、换出与同用户边界及 B5 边界

1. **不可执行保证（创建即不可执行、无内核回退缺口、不改系统策略）**：
   - 方案 I 的输出通道是内核匿名管道（`pipe2(O_CLOEXEC)`，由 Rust `Stdio::piped()` 创建），管道 inode 在**所有 Linux 内核版本**上均不可执行（无法 `execve`），不存在 `MFD_NOEXEC_SEAL` 遇旧内核 `EINVAL` 回退为可执行 `memfd` 的漏洞，也不依赖或修改 `vm.memfd_noexec` 等任何系统策略。
2. **B5 边界零扩大**：
   - 既有 B5 授权严格保持**仅用于 `VerifiedCore` 的不可变可执行镜像封印**（`mod sealed_memfd`，4 处既有 `unsafe` 不增不改，不复用于输出对象）。
3. **数据寿命、内存换出与同用户边界（按内核文档准确声明，不作过度承诺）**：
   - **内核管道缓冲**：匿名管道无目录项、不落持久化文件系统路径，缓冲页随父子两端 fd 关闭立即释放；管道环形缓冲为内核页分配（非 tmpfs/shmem 文件映射），但在子进程或父进程存活期间，**同 UID 进程或具备 `CAP_SYS_PTRACE` 的进程**按 Linux 标准 DAC 可见 `/proc/<pid>/fd/2` 符号链接并受 `ptrace_may_access` 约束。
   - **用户态 `SecretBuf`**：存放读回后的 protobuf 字节，属进程普通匿名堆内存，退出时通过 `Zeroizing` 主动擦除；**如实声明**：与常规 Linux 用户态内存一致，若宿主机启用 swap 且未做内存锁定（本卡不申请 `mlock`/`RLIMIT_MEMLOCK`），用户态页在内存压力下**可能被内核换出至 swap**，且同 UID / `CAP_SYS_PTRACE` 进程可读取进程内存。
   - **（仅作方案 II 对比说明）**：若改用 `memfd`，则必须在 `memfd_create` 创建时即带 `MFD_CLOEXEC | MFD_NOEXEC_SEAL` 并用 `F_GET_SEALS` 核实 `F_SEAL_EXEC`，任何 `EINVAL` 或缺失即直接拒绝（绝不回退 `MFD_CLOEXEC`）；且按 `memfd_create(2)` 与 `tmpfs.rst`，`memfd`/shmem 页同样**可被换出至 swap**，同用户可经 `/proc/<pid>/fd` 打开。

---

## 5. 直接回答 P1-3：写者终止、句柄与清理责任一并移交、释放顺序及拒绝语义

1. **彻底消除「写者退出前截断续写」问题**：
   - 方案 I 使用匿名管道而非可定位常规文件，不存在 `ftruncate(0)` 不重置写偏移导致续写恢复长度的竞态。
2. **写者终止、句柄与清理责任一并移交及可观测归零顺序**：
   - **正常/取消/超时/`OverLimit` 路径**：
     1. 协调线程调用 `cancel_io(&cancelled, &cancel)` 通知读/写工作线程退出并释放其 `ChildStdin`/`ChildStderr` 句柄；
     2. 协调线程调用 `reap_with_guard(child, deadline, Some(&mut reaper_guard))`：发送 `SIGKILL` 并仅在 `(Instant::now() + REAP_GRACE).min(deadline)` 内非阻塞 `try_wait`；
     3. 若确认退出（`Ok(Some(_))`）→ `DirectReaped`，子进程已回收；若到截止仍未确认退出（`Ok(None)` 或 `kill`/`try_wait` 故障）→ **将 `Child` 所有权与预留配额一并移交** `park_for_reap_guarded(child, Some(&mut reaper_guard))`（`ReaperHandoff`），由后台 `"pcryoxy-reaper"` 按指数退避（10/20/40/80/160 ms）持续 `kill` + 非阻塞 `try_wait` 直到确认退出并回收，**绝不丢弃未回收的 `Child`**；
     4. 随后调用 `join_worker_bounded(writer/reader, deadline)`，未在截止前结束的线程句柄移交 `pending_joins` 由后台 reaper 回收；
     5. 用户态 `SecretBuf`（`Zeroizing<Vec<u8>>`）仅归读线程/调用方私有，在释放时于**全局锁外**自行清零，不在截止路径或持 `ReaperState` 全局锁期间执行无界文件覆写。
   - **新增异常 unwind 兜底（闭合父存活但调用线程 panic 漏洞）**：
     - 在 `run_conversion` 中引入零 `unsafe` 的内部 `ChildReapGuard` 包装 `Child` 与 `&mut ConversionReaperGuard`：正常/已回收路径显式 `disarm()`；若发生未预期 panic/unwind，在 `Drop` 中自动执行 `kill_child` + `park_for_reap_guarded`，不丢失 `Child` 回收责任。
   - **派生线程超时交接失败路径**：
     - 调用方在等待 `"pcryoxy-spawner"` 回复期间若到达 `deadline`，置 `cancelled = true`、丢弃 `reply_rx`、退还 `IN_FLIGHT`（2 槽）并返回 `Err(CoreError::Unavailable)`；
     - 若 `"pcryoxy-spawner"` 尚未弹出请求，弹出时见 `cancelled == true` 或 `Instant::now() >= deadline` 即直接丢弃 `SpawnRequest`（`ConversionReaperGuard::drop` 自动释放配额，零创建子进程）；
     - 若 `"pcryoxy-spawner"` 正在执行 `command.spawn()` 且返回 `Ok(child)` 后向已断开的 `reply_tx` 发送失败（`Err(SendError)`），spawner **不阻塞 `wait`**，而是立即调用 `kill_child(&mut child)` + `park_for_reap_guarded(child, Some(&mut guard))` 将 `Child` 与预留配额一并移交后台 reaper。
   - **可观测归零顺序**：
     - (1) `child` 确认退出（`DirectReaped` 或 `reaper_loop` 确认 `try_wait == Ok(Some(_))`）→ `pending` & `in_flight_reaps` 归 0；
     - (2) 读/写工作线程结束并被 join → `IN_FLIGHT` 回落基线、`pending_joins` & `in_flight_joins` 归 0；
     - (3) `ConversionReaperGuard` 全部释放 → `active_conversions == 0`、`reserved_children == 0`；
     - (4) 后台 `"pcryoxy-reaper"` 原子判定全部计数为 0 后退出 → `ReaperStatus::Stopped`。
3. **保留全部既有拒绝语义**：写端 `BrokenPipe` → `InvalidConfig`、空输出 → `InvalidConfig`、部分输入/非零退出 → `InvalidConfig`、校验/元数据不符 → `VerificationFailed`、`/proc` 缺失或派发/超时/等待失败 → `Unavailable`、`OverLimit` → `InvalidConfig`、解析失败 → `InvalidConfig`、取消 → `Unavailable`，全部逐项保持不变。

---

## 6. 直接回答 P1-4：父异常退出四阶段责任归属、创建线程与登记竞态、`pre_exec` 审签申请及等强独立观测测试

### 6.1 父死四阶段与责任归属矩阵（不依赖进程内 `Drop` 或计时器）

| 场景 | 责任主体与内核机制 | 终止结果与证明要求 |
|---|---|---|
| **S1 · 父死于输入（`stdin`）未写完** | Linux 内核 `PR_SET_PDEATHSIG(SIGKILL)`（随 `"pcryoxy-spawner"` 随父进程整体消亡立即触发）；**不依赖**「假定输入不全子进程必然退出 1」 | 内核直接向子进程投递 `SIGKILL(9)`，独立观测者实测 `WIFSIGNALED && WTERMSIG == 9` 并回收 |
| **S2 · 父死于创建登记前后（`fork`↔`prctl` 窗口）** | ① `fork` 前在 `"pcryoxy-spawner"` 取得 `expected_ppid = libc::getpid()`（父进程 TGID）；② `pre_exec` 先调 `prctl(PR_SET_PDEATHSIG, SIGKILL)`（失败则 return `Err` 中止于 `execve` 前）；③ 紧接复核 `libc::getppid() != expected_ppid`，若父已死立即 `libc::_exit(127)` 于 `execve` 前退出 | `fork` 后、`prctl` 前父死 → `_exit(127)` 且零执行目标程序；`prctl` 后父死 → 内核 `SIGKILL(9)`；零窗口漏网 |
| **S3 · 父死于输出写入进行中（含 `O_RDWR` 重开管道）** | Linux 内核 `PR_SET_PDEATHSIG(SIGKILL)` | 即使子进程因 `os.Create(O_RDWR)` 自持管道读端阻塞在 `pipe_write`，内核仍直接以 `SIGKILL(9)` 终结子进程，彻底闭合 `8dec784` 暴露的写入期孤儿风险 |
| **S4 · 子进程失去响应 / 忽略 `SIGPIPE` 与 `SIGTERM` / CPU 死循环 + 父死** | Linux 内核 `PR_SET_PDEATHSIG(SIGKILL)`（`SIGKILL` 不可被捕获、阻塞或忽略） | 内核强制以 `SIGKILL(9)` 终结子进程，不依赖管道背压或子进程自身合作 |

### 6.2 创建线程存续、专用派生线程与 `execve` 继承边界

1. **为何不能在调用线程直接设 `PR_SET_PDEATHSIG`**：按 [`PR_SET_PDEATHSIG(2const)`](https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html)，内核按**创建子进程的 OS 线程**关联父死亡信号，而非按整个进程。生产调用点 `crates/plugin-xray/src/lib.rs:1008` 使用 `tokio::task::spawn_blocking`，blocking 池线程空闲即退出，直接在调用线程 `fork` 会在池线程回收时误杀正常在飞子进程。
2. **专用常驻派生线程（`"pcryoxy-spawner"`）设计**：
   - 进程级 `OnceLock` 惰性创建唯一常驻线程 `"pcryoxy-spawner"`，生命周期与父进程绑定，**正常期间永不退出**；
   - 仅执行极轻量的 `command.spawn()`（不做 35 MB SHA-256 复核、不做管道读写、不做 `wait`）；队列深度受上层 `MAX_IN_FLIGHT_WORKERS / 2 = 32` 硬封顶；
   - 若 `"pcryoxy-spawner"` 创建失败或通道异常断开，调用方直接 fail-closed 返回 `Err(CoreError::Unavailable)` 且零创建子进程；
   - 父进程存活期间调用线程任意退出/panic 均不触发 `PDEATHSIG`；父进程整体死亡（`SIGKILL`/`abort`/OOM/`_exit`）时内核销毁包括 `"pcryoxy-spawner"` 在内的全部线程，触发内核对所有由其派生的在飞转换子进程立即投递 `SIGKILL`。
3. **`execve` 保留 `PR_SET_PDEATHSIG` 的前置条件**：按 Linux `prctl(2)` 语义，非 setuid/setgid、无文件 capabilities 提权且凭据未变更的 `execve` 保留 `pdeath_signal`；本项目通过当前 UID 创建的匿名封印 `memfd`（`/proc/self/fd/N`）执行，无凭据提权。将在后续批准的无核心原生 Linux 测试中通过受控封印 `memfd` 实测验证跨 `execve` 生效。

### 6.3 新增 `unsafe` 与 `pre_exec` 审签清单（单列申请，未批绝不实施）

- **零新依赖**：复用 `crates/plugin-xray/Cargo.toml` 既有 Linux x86_64 锁版本 `libc = "=0.2.191"`（`Cargo.toml` 与 `Cargo.lock` 零改动）。
- **生产新增最小私有模块 `mod pdeathsig_spawn`**（仅 `#[cfg(all(target_os = "linux", target_arch = "x86_64"))]`，全在 `supervisor.rs` 内，共 2 处 `unsafe`）：
  1. `unsafe` #1（总第 5 处）：`libc::getpid()`，在 `fork` 前取得父进程 TGID；
  2. `unsafe` #2（总第 6 处）：`std::os::unix::process::CommandExt::pre_exec` 闭包，内部**严格仅调用异步信号安全系统调用**：`libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGKILL)`、`libc::getppid()`、`libc::_exit(127)`；无堆分配、无锁、无格式化、无 panic；`prctl != 0` 直接返回 `Err(io::Error::last_os_error())` 阻止 `execve`（fail-closed）。
- **测试侧独立观测者所需 `unsafe` 透明申报**：
  - 为了让独立观测者进程 `R` 真正接管并 `waitpid` 核实子进程 `C` 的精确退出信号（`WIFSIGNALED && WTERMSIG == SIGKILL(9)`）及确认已回收，测试需在**仅限隔离观测子进程 `R` 自身**内调用 `libc::prctl(libc::PR_SET_CHILD_SUBREAPER, 1)` 与 `libc::waitpid`（置入 `#[cfg(test)]` 私有辅助，不污染主测试进程）。
  - 诚实说明：若所有者与 G 坚持测试侧严格保持 `0 unsafe`，则无 `SUBREAPER` 时 `C` 会被 PID 1 或会话 subreaper 瞬间收割，独立观测者将无法通过 `waitpid` 取得 `WTERMSIG == 9` 原生退出状态；故明确申请批准上述仅限隔离观测子进程的 `#[cfg(test)]` `SUBREAPER`/`waitpid` 辅助，交所有者与 G 裁决。

### 6.4 等强独立观测者父死验证协议（不改判原管道失败，单列申请替代判据）

保留 `sigpipe_after_early_reader_close_leaves_no_residue` 的原始失败记录（退出 `101`、`TimedOutKilled(Some(9))`）与 `BrokenPipeExit` 分类，不改判。申请由所有者与 G 裁定以下**等强/更强父死验证协议**作为 B1-4 父异常退出门禁（先无核心全通过，批准后新树真核复验）：

- **三进程隔离拓扑**：测试运行器 `O` → 独立观测者隔离进程 `R`（启用 `PR_SET_CHILD_SUBREAPER = 1`）→ 辅助父进程 `P`（运行真实生产 `"pcryoxy-spawner"` + `pre_exec` 链路）→ 被测转换子进程 `C`。
- **同一子进程身份证明（防 PID 复用）**：`P` 将 `C` 的 `(pid, starttime)`（取自 `/proc/<pid>/stat` 第 22 字段启动时钟滴答）及 `PPid` 经同步管道回报 `R`；`R` 在杀 `P` **之前**独立读取 `/proc/<C.pid>/stat` 与 `/proc/<C.pid>/status`，校验 `(pid, starttime)` 完全一致且 `PPid == P.pid`、进程处于存活态（非 `Z` 僵尸）。
- **写入已开始且尚未完成的同步证据（覆盖 S1–S4）**：
  - **S1（输入未完父死）**：`P` 仅写入部分 JSON 且保持 `stdin` 未关，确认 `C` 存活并同步给 `R` → `R` 对 `P` 发 `SIGKILL` 并 `waitpid(P)` 确认 `P` 死于 `SIGKILL(9)`；
  - **S2（登记前后父死）**：S2a 受控故障注入使 `expected_ppid` 不匹配，marker 文件证明子进程在 `execve` 前 `_exit(127)` 零执行；S2b 压测 `P` 在连续派生窗口被 `R` 随机 `SIGKILL`，校验所有派生出的 `(pid, starttime)` 零残留；
  - **S3（输出写入进行中父死，精准对应 `8dec784` 现场阶段）**：`P` 启动 4000 节点生产转换，完成 `stdin` 写入，读取首块（≤ 4096 B）并与对照 protobuf 校验前缀匹配（证明**写入已开始**），同时 `P` 校验 `child.try_wait() == Ok(None)`、`R` 独立复核 `/proc/<C.pid>/stat` 同一 `(pid, starttime)` 仍存活（证明**写入尚未完成**），随后 `P` 通知 `R` 就绪并**不触碰 `C`** → `R` 直接对 `P` 发 `SIGKILL` 并 `waitpid(P)` 确认 `P` 死于 `SIGKILL(9)`；
  - **S4（不退出/忽略 `SIGPIPE` 与 `SIGTERM` 子进程 + 父死）**：无核心受控子进程 `trap '' PIPE TERM` 写首块标记后持续自旋/阻塞，同 S3 同步后 `R` 杀 `P`。
- **精确退出原因、回收与守卫兜底判败**：
  - `R` **绝不向 `C` 发信号**，在有界观察窗内仅轮询 `waitpid(C.pid, WNOHANG)`；
  - 断言 `waitpid` 收集到同一 `C` 且 **`WIFSIGNALED(status) && WTERMSIG(status) == SIGKILL(9)`**、回收完成且 `/proc/<C.pid>` 消失（无僵尸）；
  - 若观察窗到期 `C` 仍未退出，**必须先判测试失败**，随后仅在 teardown 中由守卫强杀清理（**守卫兜底杀死永远判失败**）。
- **后续可用性 & 并发/线程退出回归**：
  - `R` 退出后，`O` 立即执行一次正常小载荷 `convert_to_protobuf` 并校验解析产物有效；
  - 另增 **S5（调用线程提前退出）**：短命调用线程经 `"pcryoxy-spawner"` 启动受控子进程后调用线程立即退出，断言子进程**不被误杀**且自然 `exit 0`；
  - 另增 **S6（并发无误伤）**：多路并发转换中单路触发取消/超时/`OverLimit` 被 `reap_with_guard` 强杀，断言其余并发请求全部 `Ok`、标签完整，最终 `ReaperState` 归零至 `Stopped`。

---

## 7. 直接回答截止与交付要求（含 `204.708398 ms` → `327.870867 ms` 缺口闭合规范）

1. **每块前后核时与错误区分（`still_matches_before(deadline: Instant)`）**：
   - 保持 100% 全长与完整 SHA-256 校验，绝不跳过或降级为元数据检查；
   - 在 `supervisor.rs:153–176` 的每 64 KiB `read_at` + `digest.update` **之前与之后**均检查 `if Instant::now() >= deadline { return Err(CoreError::Unavailable); }`；
   - 严格区分两类错误：长度/摘要/读取不符 → `Err(CoreError::VerificationFailed)`；复核未完成但截止耗尽 → `Err(CoreError::Unavailable)` 且**禁止创建子进程**；
   - **如实声明**：不把 64 KiB 分块间隔当作硬返回延迟保证（仍受单块 I/O、CPU 与调度抖动影响），返回上界以明确约定的容差与观测判据衡量。
2. **全链路服从同一单一截止（修正 `drain_capped` 与读写内循环）**：
   - 生产读取继续走 `read_pipe_bounded`（不把测试专用、无截止检查的 `drain_capped` 第 753 行用于生产）；
   - 同时补齐 `read_pipe_bounded`（`L1012–1025`）与 `write_pipe_bounded`（`L964–978`）内部 `try_read`/`try_write` 紧循环：每次非阻塞块读写前均检查 `cancelled.load(Ordering::Acquire) || Instant::now() >= io_deadline`，防止管道持续可读/可写突发时跳过截止检查；
   - `still_matches_before`、`ConversionReaperGuard::acquire`、`"pcryoxy-spawner"` 等待、`write_pipe_bounded`/`read_pipe_bounded`、`wait_with_deadline`、`reap_with_guard`、`join_worker_bounded` 与 `parse_product_within_deadline` 全部服从同一 `deadline`。
3. **每请求私有 `ConversionTrace`（移交时间与实际回收完成时间严格分列）**：
   - 仅限包内私有（零公开 API 扩张、零全局可变状态、零敏感配置内容），记录相对 `t_enter` 的单调时间戳与状态：
     - `t_enter`、`t_rehash_start`、`t_rehash_end`、`rehash_result`（`Matched` / `VerificationFailed` / `TimedOutBeforeSpawn`）；
     - `child_spawned: bool`、`t_spawn_req`、`t_spawn_end`；
     - `t_io_end`、`io_outcome`；
     - `reap_mode`（`NotSpawned` / `DirectReaped` / `ReaperHandoff`）、**`t_handoff_or_reap_end`**（调用方直接回收或将 `Child` 移交 `ReaperState::pending` 的时刻），并在发生 `ReaperHandoff` 时由独立观测字段 **`t_actual_reap_done`**（后台 `"pcryoxy-reaper"` 实际 `try_wait == Ok(Some(_))` 时刻，通过单请求轻量原子槽或测试回调记录，不阻塞调用方返回）分列报告；
     - `t_parse_end`、`t_return`。
4. **缺口闭合的预先约定（保留 `204.708398 ms` / `327.870867 ms` 记录与旧五项结果不变）**：
   - **量测范围**：单次调用内以同一 `Instant::now()` 单调时钟采集 `ConversionTrace`，不以预估时长替代实际 `child_spawned` 标记。
   - **三类用例严格分开验证与判据**：
     1. **前置超时零创建**：构造预算严格小于复核耗时（如观测基准 `rehash_dur` 后取 `budget = (rehash_dur / 4).max(1 ms)`），断言返回 `Err(CoreError::Unavailable)`、**`child_spawned == false`**、**`reap_mode == NotSpawned`**，且 `t_return <= budget + PRE_SPAWN_TOLERANCE`（约定 `PRE_SPAWN_TOLERANCE = 30 ms`，同步打印实际 `t_return - budget`；若 `child_spawned == true` 或超出容差即判失败）；
     2. **运行中取消**：基于同次基线观测 `ConversionTrace` 构造 `budget = baseline.t_rehash_end + (baseline.t_io_end - baseline.t_spawn_end) / 2`；当返回 `Err(CoreError::Unavailable)` 时，断言 **`child_spawned == true`**（若 `child_spawned == false` 必须判为「未进入运行期」而失败，绝不混入运行期超时）、`reap_mode ∈ {DirectReaped, ReaperHandoff}`（分列 `t_handoff_or_reap_end` 与 `t_actual_reap_done`），且 `t_return <= budget + RUNTIME_RETURN_TOLERANCE`（约定 `RUNTIME_RETURN_TOLERANCE = 50 ms`，超出即判失败）；
     3. **快核合法成功**：若在上述运行期预算内返回 `Ok(product)`，必须严格满足 **`child_spawned == true`**、**`t_return <= budget`（零容差，晚成功判失败）**，且解析产物精确包含所请求的 `4000` 个出站标签。

---

## 8. 拟改动文件边界与待所有者及 G 审批清单

- **拟改动文件（严格收窄至两文件）**：
  1. `crates/plugin-xray/src/supervisor.rs`：新增私有 `mod pdeathsig_spawn`（`"pcryoxy-spawner"` 常驻线程 + 2 处 `unsafe` 的 `pre_exec(PR_SET_PDEATHSIG + getppid)`）、`ChildReapGuard` unwind 兜底、`still_matches_before(deadline)` 前后核时、读写内循环截止检查、包内 `ConversionTrace`（含移交/实收分列）及无核心/独立观测测试；
  2. `crates/plugin-xray/tests/linux_core.rs`：保留既有五项真核用例（含 `a_silent_core_is_deadlined_without_blocking_on_read` 同步公开可观容差与三类分离，细粒度包内 `ConversionTrace` 阶段断言置于 `supervisor.rs` 避免扩公开 API）。
- **冻结零改动文件**：`crates/plugin-xray/src/capabilities.rs`、`crates/plugin-xray/src/lib.rs`、`crates/plugin-xray/src/rpc.rs`、`contracts/core-lock.json`、`Cargo.toml`、`Cargo.lock`、`crates/core-updater/**`、`crates/runtime-host/**`、`crates/daemon-server/**`；不改 `#[ignore]` 策略，热转换全局保持关闭。
- **待所有者与 G 审批事项（未批不执行、不写产品）**：
  1. 批准修订主案 **方案 I**（放弃 `out_memfd` 输出，保留匿名管道 + `"pcryoxy-spawner"` 专用常驻派生线程 + 2 处最小 `pre_exec` `unsafe`：`prctl(PR_SET_PDEATHSIG, SIGKILL)` + `getppid()`/`_exit(127)`；零新 crate 依赖、B5 零扩大）；
  2. 批准测试侧隔离观测子进程 `R` 使用 `#[cfg(test)]` `PR_SET_CHILD_SUBREAPER` + `waitpid` 以获取精确 `WTERMSIG == 9` 退出证明与回收证明，并裁定 S1–S6 独立观测者父死协议作为新树 B1-4 父异常退出判据（原管道断管失败 `101` 保留不改判）；
  3. 确认第 7 节的三类截止分桶判据与容差（`PRE_SPAWN_TOLERANCE = 30 ms`、`RUNTIME_RETURN_TOLERANCE = 50 ms`、快核 `Ok` 零容差）；
  4. 明确后续授权顺序：先批准 `#pc08a-linux1` 仅在两文件实施并做无核心验证，落地新树后再另批独立验证会话 `#pc08a-linux1-verify` 在原离线环境对同一新树执行受限真核复验并送 G 复审（其余 6 项库内忽略、控制更新重放、Windows 及组合树统一门禁继续保留）。
