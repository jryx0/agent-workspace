---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 真核断管失败定界与返修提案（详证）

2026-12-23 21:05 UTC+8。由原实施会话 `#pc08a-linux1` 提交，回应 [G 复审 `95e196b`](../2026-12-23-G复审08真核断管与09分平台取证-hzh-mac-b.md) 及 [8dec784 原生回执](../2026-12-21-pCryoxy-PC08a-linux1-B1-4真核5加1原生Linux独立复验-zhn-tbxg2iah-win.md)。当前仅提交处置提案与补充证据边界，**产品仓与工作树保持停写于 `1a5c422fe6392a52bb2c257397b185849b08c9cf`**，未执行任何新真核运行或采证。

---

## 1. T2 自检、设备映射、原认领、冻结树与最新授权核对

- **T2 自检**：遵循 `global/rules.md` (`v4.0.2`)，经 Git Bash 执行 `startup-check.sh --project pCryoxy` 退出 `0`（`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3` 无本卡挂起、`PROJECT_HOOK(pCryoxy): OK`）；持 `~/.agent-tools/run/git.lock` 拉取共享仓至 `95e196b1ead195cd33a7ff0ff02d0d0c78625c09`（父 `8dec784`）。
- **设备映射与会话边界**：
  - 设备：`zhn-tbxg2iah-win`（hostname `Zhn-TBXG2IAH`，os `win`，主设备暂定；Gitee `origin` 直连，GitHub `backup` 走本机常驻 `socks5://127.0.0.1:10808`）；
  - 路径映射：`~/` → `C:\Users\Zhn_X\`、`~/.agent-shared` → `C:\Users\Zhn_X\.agent-shared`、`~/.agent-tools` → `C:\Users\Zhn_X\.agent-tools`、`~/source` → `C:\Users\Zhn_X\source`；
  - 身份隔离：本会话为原实施会话 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1`；原独立验证会话 `#pc08a-linux1-verify` 保持独立，本会话不代签、不改其认领或既有回执。
- **原认领**：`2026-12-16 20:30 UTC+8` 接续 WorkBuddy `e320e7d` 交还声明认领 `PC-08a-linux1`，当前状态 `doing`（停写）。
- **冻结树复核**：
  - 工作树 `~/source/pCryoxy.wt/antigravity-pc08a-linux1`（分支 `agent/antigravity/pc08a-linux1`）`git status --porcelain` 为空；
  - `HEAD = 1a5c422fe6392a52bb2c257397b185849b08c9cf`，`HEAD^ = c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`，`tree = 30ceb8aee9780ac7a7b12d461067a36ed2d90a73`；
  - 双远端 `origin`（Gitee）与 `github` `ls-remote refs/heads/agent/antigravity/pc08a-linux1` 均为 `1a5c422fe6392a52bb2c257397b185849b08c9cf`；
  - 四关键文件 SHA-256 与 `8dec784` / `95e196b` 逐字一致：
    - `contracts/core-lock.json`：`89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6`
    - `crates/core-updater/src/core_version/tests.rs`：`69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23`
    - `crates/plugin-xray/src/supervisor.rs`：`bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0`
    - `Cargo.lock`：`2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd`
- **最新授权声明**：产品停写于 `1a5c422`，热转换全局保持关闭；2026-12-21 13:01 UTC+8 仅跑 `5+1` 的真核授权**不延展**到任何追加真核实验或采证；既有 B5 授权不扩大到 `pre_exec`、新 `unsafe`、父死亡信号、外部守护、新依赖或上游补丁。

---

## 2. P1 断管失败定界（事实 vs 机制解释、伪解证伪与影响界限）

### 2.1 实测事实（保留原始失败与分类）

`8dec784` 在原生 Hyper-V Ubuntu 24.04.5 x86_64（`6.8.0-155-generic`、glibc `2.39`）执行 `supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue`（`crates/plugin-xray/src/supervisor.rs:3245–3366`）：
- 4000 节点对照转换通过；按生产参数 `convert pb -o /proc/self/fd/2 stdin:` 启动子进程并完成写入；首读至多 4096 B 且前缀与对照匹配后关闭父侧 `stderr` 读端；
- `wait_and_classify_broken_pipe(..., 5s)`（`supervisor.rs:3094–3139`）在 5 秒窗口内未观察到子进程因 `SIGPIPE (13)` 自然退出，触发强杀 `SIGKILL (Some(9))` 并确认进程已回收且后续小载荷转换可用；
- 最终于 `supervisor.rs:3161` 因 `BrokenPipeExit::TimedOutKilled(Some(9))` 失败，总耗时 `6.62s`。
- **边界声明**：原失败现场未采集 `/proc/<pid>/fdinfo`、打开标志、管道容量或阻塞栈，故下文将**机制解释**与**现场实测**严格区分。保留原始失败与 `BrokenPipeExit` 全部四类分类，绝不加长等待、缩小载荷、将强杀后无残留折算为自然成功、删除断言、跳过校验或临时改钉。

### 2.2 高置信度机制解释（结构性不相容）

1. **生产与夹具同路径**：生产 `supervisor.rs:799–814` 与测试夹具 `supervisor.rs:3263–3282` 均以 `stderr(Stdio::piped())` 配合 `-o /proc/self/fd/2`。
2. **上游 `os.Create` 打开语义**：按 `contracts/core-lock.json` 固定上游提交 `676eaf66f8f05d4d558ee7a74b4736623d3feeb9` 的 `main/commands/all/convert/protobuf.go`（L90–105，SHA-256 `a3e4fea3a0db79563712987a60e0766258d4dc9eab7d9fa9549de60933cd1d32`），`convert pb` 通过 Go `os.Create` 打开输出路径，在 Linux 下固定传入 `O_RDWR | O_CREAT | O_TRUNC`。
3. **Linux `fifo_open` 自持读端死锁**：Linux v6.8 `fs/pipe.c` `fifo_open` 对 `/proc/self/fd/2` 指向的 pipe inode 以 `O_RDWR` 重新打开时，同时递增 `pipe->readers` 与 `pipe->writers`。父进程关闭自身读端后，`pipe->readers` 从 2 降至 1（非 0），因子进程自身新打开的读写描述符仍持有 1 个读端计数；当 4000 节点 protobuf 输出超过 64 KiB 默认管道容量后，`pipe_write` 永久阻塞等待自身永不读取的读端，内核永不发出 `SIGPIPE (13)`。

### 2.3 伪解逐项证伪与旧记录废止

- **更换指向同一管道的路径别名**（`/dev/stderr`、`/dev/stdout`、`/proc/self/fd/1`）或改命名 FIFO：同样走 `fifo_open(O_RDWR)`，同样自持读端死锁（G 在 Mac 的 20 次无核心 FIFO 对照已证：`O_RDWR` + 早关读端 5/5 超时强杀 9）。
- **改 Unix domain socket / `socketpair`**：`open()` 对 socket inode 报 `ENXIO` 失败（2026-12-14 v1 已实测证伪）。
- **`fchmod(pipe, 0200)` 禁止 `O_RDWR`**：导致 Go `os.Create` 直接 `EACCES` 失败（Go 不会自动降级为 `O_WRONLY`）。
- **正式废止旧记录**：正式废止 2026-12-14 提案 v2 中 `PIPESTATUS 141` 的旧记录，因其缺少本次实际写入描述符、读端存续与等价调用链证据，不得覆盖本次精确反例。

### 2.4 影响界限（正常取消 vs 父异常离开）

- **正常取消 / 超时 / `OverLimit`**：在宿主/插件进程存活时，`run_conversion`（`supervisor.rs:1962–2131`）与 `reap_with_guard`（`supervisor.rs:1899–1926`）会主动 `SIGKILL` 并直接回收或移交单锁后台 reaper，不因管道自锁泄漏子进程。
- **真实 P1 风险（父异常退出）**：当父进程在子进程输出写入阶段异常死亡（`SIGKILL`、`abort`、OOM）时无父侧回收器存活；内核关闭父读端后 `pipe->readers` 仍为 1，短命 `convert pb` 子进程被 PID 1 收养并**永久阻塞挂死**、持续滞留内存与明文配置缓冲，且不在 `19a-R2` 长命核心恢复接管范围内。

---

## 3. 最小处置方案对比与推荐（主案 A 与备选 B/C/D）

| 方案 | 核心机制 | 需否扩 B5 / `pre_exec` / 新 `unsafe` / 新依赖 | 父存活取消与 `OverLimit` | 父写入期 `SIGKILL` 异常退出 | 能否过原/等价断管判据 | 结论 |
|---|---|---|---|---|---|---|
| **主案 A（推荐）** | 每请求私有匿名非可执行 `out_memfd` 挂 fd 2（`convert pb -o /proc/self/fd/2 stdin:`） | 不新增 `unsafe`、不用 `pre_exec`、不加依赖、不改上游/锁；**申请确认复用 `sealed_memfd::create_memfd` 用途** | `POLL` 轮询 `MAX_OUTPUT` + `reap_with_guard` 强杀 + `ZeroizingMemfd` 擦除释放 | 无 64 KiB 管道背压，子进程有限转换完成或 `stdin` EOF 后自然退出，内核回收页 | 与 `SIGPIPE 13` 结构不兼容，**申请以「真实父死自然退出零残留」替代** | **推荐** |
| **备选 B** | 保留管道 + `pre_exec(PR_SET_PDEATHSIG)` + `getppid()` | **需扩批** `pre_exec`、新 `unsafe` 与专用常驻 spawn 线程 | 与现状同（主 `SIGKILL`） | 由内核 `PDEATHSIG` 杀子进程 | **不能**通过早关读端测试（父存活时仍自锁被杀 9） | 不推荐单用 |
| **备选 C** | 主案 A（`out_memfd`）+ 专用常驻 spawn 线程 + `pre_exec(PDEATHSIG)` + `getppid()` | **需扩批** `pre_exec`、新 `unsafe` 与专用常驻 spawn 线程 | 同主案 A | 兼治有限转换与假想子进程 CPU 死循环 | 同主案 A 等价判据 + `PDEATHSIG` | 仅在 G 要求覆盖 CPU 死循环时叠加 |
| **备选 D** | 上游 `protobuf.go` 补丁或外部中转守护 | 破坏 `patchSet: []` 或新增外部常驻进程/攻击面 | — | — | — | 不推荐（超范围） |

### 推荐主案 A 详细设计

1. **匿名非可执行输出对象创建**：复用 `supervisor.rs` 内既有 `sealed_memfd::create_memfd`，优先传 `MFD_CLOEXEC | MFD_NOEXEC_SEAL`（旧内核 `EINVAL` 回退 `MFD_CLOEXEC`，**绝不设 `MFD_EXEC`**）。通过 `try_clone()` + `Stdio::from(child_out)` 挂载为子进程 `stderr`（fd 2），命令参数保持 `convert pb -o /proc/self/fd/2 stdin:`，零目录项、零落盘、零临时文件。
2. **根治 `O_RDWR` 自锁原因**：`out_memfd` 为 shmem regular inode，Go `os.Create("/proc/self/fd/2")` 以 `O_RDWR | O_CREAT | O_TRUNC` 打开写入时直接截断并顺序写入常规匿名内存页，永不触发 `fifo_open` 读端计数自锁。
3. **正常取消 / 超时 / `OverLimit` 保障**：
   - 保留 `write_pipe_bounded` 独立写线程（`IN_FLIGHT` 槽位可由每请求 2 槽收窄为 1 槽或保持常数上限清晰标注）、`ConversionReaperGuard`（上限 64）与单锁 `ReaperState`；
   - 协调线程在 `io_deadline` 内每 `POLL`（5 ms）轮询 `child.try_wait()` 并检查 `out_memfd.metadata().len() > MAX_OUTPUT`；一旦超限立即 `cancel_io` + `reap_with_guard` 强杀子进程并返回 `CoreError::InvalidConfig`（诚实申报：5 ms 轮询粒度相较管道字节级背压，单次超限峰值缓冲可能略高出单个 5 ms 窗口写入量，但受 `io_deadline` 与 `MAX_OUTPUT` 双重封顶）；
   - 仅当子进程在截止前 `exit 0` 且长度未超限，才将 `out_memfd` `seek(0)` 并经 `drain_capped` 读入 `SecretBuf` 与 `parse_product_within_deadline`；
   - 新增 `ZeroizingMemfd` Drop 守卫：在所有正常/错误/unwind 路径对已写长度区间全零覆写 + `set_len(0)` + `drop`；若子进程未在截止前确认退出而移交后台 `ReaperState::pending`，须先 `set_len(0)` 或随 `PendingReap` 托管至确认退出后再全零擦除释放，确保无明文配置滞留。
4. **父异常退出保障**：
   - 父在 `stdin` 写完前被 `SIGKILL`：内核关闭 `stdin` 写端，子进程读到不完整 JSON EOF 后立即 `exit 1`；
   - 父在 `stdin` 写完后被 `SIGKILL`：子进程无管道背压阻滞，完成有限 JSON 转换写入 `out_memfd` 后自然 `exit 0`；父子均退出后，内核自动释放匿名 `out_memfd` 内存页，彻底消除管道自锁永久孤儿。
5. **诚实边界与两项待批事项**：
   - **申请核准用途复用**：主案 A **零新 `unsafe`、零 `pre_exec`、零新依赖、零上游补丁、零锁改动、零公开 API 变更**，但在用途上复用了 B5 既有 `sealed_memfd::create_memfd`（既有 4 处 `unsafe` 的前 2 处）作为非可执行转换输出缓冲；须请所有者与 G 明确核准，未批不动工。
   - **残余边界**：`out_memfd` 闭合「有限转换因管道自锁挂死」的 P1 风险，但不覆盖假想子进程自身陷入 CPU 死循环且父被 `SIGKILL` 的场景（若 G 要求连 CPU 死循环亦由内核强杀，需另批备选 C）。
   - **申请裁定替代判据（未批不改判）**：原 `SIGPIPE 13` 判据与 `os.Create(O_RDWR)` 管道及 `out_memfd` 通道均结构性不相容。提请 G 裁定采用**等价或更强的可测判据**：(a) 保留原 `BrokenPipeExit` 四类枚举及管道 `O_RDWR` 失败反例回归（防止误回退管道）；(b) 新增**真实父死隔离进程验证**：独立辅助父进程在转换写入阶段被真实 `SIGKILL` 杀死（无父侧回收器），验证短命转换子进程在有界窗口内**自然退出（未经测试守卫强杀 9）**、`/proc/<child_pid>` 归零且后续小转换可用。

---

## 4. 异常退出与创建竞态专题说明

1. **创建线程提前退出**：`crates/plugin-xray/src/lib.rs:1008` 通过 `tokio::task::spawn_blocking(move || convert_parsed(...))` 调用转换，blocking 池工作线程在空闲后可自然退出。Linux `PR_SET_PDEATHSIG` 绑定的是**创建子进程的线程**而非进程组/进程本身，若直接在 `spawn_blocking` 线程设置 `PDEATHSIG` 会在线程回收时误杀子进程（因此备选 B/C 必须另设专用常驻 spawn 线程）。**主案 A 完全不依赖父线程存活**，天然免疫创建线程提前退出误杀。
2. **登记前后父死竞态**：
   - 进程内 `ConversionReaperGuard` 与 `ReaperState` 在 `command.spawn()` 之前完成配额预留，覆盖父存活时的所有取消/超时/fault 路径；
   - 当父进程自身被 `SIGKILL` 杀死时，进程内登记表随地址空间一起销毁，主案 A 依靠 `out_memfd` 无背压自然完成退出，**不依赖任何创建后登记步骤**，不存在登记前后父死竞态窗口；
   - 仅在备选 B/C 存在 `fork` 至 `prctl` 极短窗口，须采用「`fork` 前记录 `parent_pid` → `pre_exec` 先 `prctl(PR_SET_PDEATHSIG, SIGKILL)` → 再核对 `getppid() != parent_pid` 则 `_exit(1)`」双步防竞态。
3. **并发误伤**：主案 A 每次转换独享独立匿名 `out_memfd`、独立 `stdin` 管道与独立 `Child` PID；不使用进程组强杀（`-pgid`），单次取消、超时或 `OverLimit` 仅定向 `kill_child` 自身 `Child` 并只擦除释放自身 `out_memfd`，并发转换间零串扰、零误伤。

---

## 5. 独立证据缺口 · 真核耗时用例与预检超时返修提案

### 5.1 缺口定界与源码定位

- `8dec784` 回执实测：`{}` 小转换全流程 `387.155711 ms`，4000 节点自然耗时 `409.416797 ms`（两者仅差 `22.26 ms`），派生的半预算 `204.708398 ms` 实际返回耗时 `327.870867 ms`（超出预算 `123.162469 ms`）。
- 源码链路定位（严格区分机制分析与待证实测）：
  1. `supervisor.rs:153–176` `still_matches()` 在每次 `core.command()` 前同步读取并全量计算 `35,434,620 B` 镜像 SHA-256，循环内**无截止检查**（debug 测试编译下未优化 SHA-256 耗时极可能主导该 ~328–387 ms，但现日志缺少分阶段时间戳，不把推测当实测）；
  2. `supervisor.rs:804–806` 在 `core.command()` 返回后才检查 `Instant::now() >= deadline`，导致预算小于复核耗时时既溢出预算百余毫秒，又可能未创建子进程即返回 `Unavailable`；
  3. `tests/linux_core.rs:152–210` 的 `Unavailable` 分支仅断言 `elapsed >= budget / 2 && elapsed < natural`，未断言在预算内返回，也未区分「前置复核拒绝」与「运行期超时」。

### 5.2 最小返修方案（绝不跳过或削弱完整性校验）

1. **分块截止前置复核（`still_matches_before(deadline: Instant)`）**：保持 100% 完整长度核对与全量 SHA-256 计算，仅在每 64 KiB `read_at` 分块之间检查 `Instant::now() >= deadline`；一旦到期立即 fail-closed 返回 `Err(CoreError::Unavailable)` 且零创建子进程，将前置超时的返回延迟收敛至毫秒级而不削弱任何校验。
2. **包内私有 `ConversionTrace` 阶段观测**（不修改 `convert_parsed` / `convert_to_protobuf` 公开签名，零敏感数据）：记录并向包内测试报告：
   - `t_enter`（入场）、`t_rehash_end`（复核结束）；
   - `child_spawned: bool` 与 `t_spawn`（是否创建子进程及时刻）；
   - `t_io_end`（I/O 结束及终止分类：`Done` / `OverLimit` / `TimedOut` / `Failed`）；
   - `reap_mode`（`NotSpawned` / `DirectReaped` / `ReaperHandoff`）与 `t_reap_end`；
   - `t_return`（调用方返回）。
3. **前置拒绝与运行期超时严格分桶统计**：
   - 单独测量 `rehash_dur` 与 `spawn+run` 纯运行期 `run_dur`；
   - **前置拒绝桶**：以 `budget < rehash_dur` 触发，硬断言 `child_spawned == false`、返回 `Unavailable` 且 `elapsed` 在有界预算窗口内；
   - **运行期超时桶**：确保预算越过复核阶段（例如按 `rehash_dur + run_dur / 2` 或慢载荷构造），硬断言 `child_spawned == true`；若快核在预算内 `Ok` 返回则按既有 4000 出站语义校验 + `elapsed <= budget`，若超时则断言已进入运行、已回收或移交 reaper 且有界返回。

---

## 6. 拟影响文件与精确改动范围清单

当前产品仍停写于 `1a5c422`，以下清单供返修授权审批：

- **拟修改文件**：
  1. `crates/plugin-xray/src/supervisor.rs`：`out_memfd` 输出通道与 `ZeroizingMemfd` 守卫；`run_conversion` 适配（`POLL` 轮询 `MAX_OUTPUT` + 1 写线程 + 保持单锁 `ReaperState`）；`still_matches_before(deadline)` 分块截止；包内 `ConversionTrace` 阶段计时；同步更新 `IN_FLIGHT` 相关既有单测，并新增无核心四模式差分、真实父死隔离及前置/运行期分桶单测。
  2. `crates/plugin-xray/src/capabilities.rs`：仅同步注释描述（可选；运行时三态门禁逻辑与全局热转换关闭不变）。
  3. `crates/plugin-xray/tests/linux_core.rs`：保持公开 API 不扩面；`a_silent_core_is_deadlined_without_blocking_on_read` 仅测公开接口可观行为，细粒度包内 `ConversionTrace` 阶段分桶真核断言与既有 `sigpipe` 迁入方式一致，置入 `supervisor.rs` 内联测试（避免暴露测试专用 `pub` API）。
- **明确不动文件**：`contracts/core-lock.json`、`Cargo.toml`、`Cargo.lock`、`crates/core-updater/**`、`crates/plugin-xray/src/lib.rs`、`crates/plugin-xray/src/rpc.rs`、`crates/runtime-host/**`、`crates/daemon-server/**`；不改 `#[ignore]` 策略，不开放全局热转换。

---

## 7. 无核心验证计划（第一阶段，零真核、不设 `PC07_XRAY_BIN`）

1. **原生 Linux x86_64 四模式差分实验**（响应 G `95e196b` 建议；仅使用无核心受控程序与固定非敏感字节，不采集任何其他进程或业务负载，仅记录本次受控子进程 `/proc/<pid>/fd`、`/proc/<pid>/fdinfo/<fd>`、`pipe:[inode]`、`F_GETPIPE_SZ`、总写量、首读量、父关闭时刻、退出信号/码与强杀来源）：
   - **模式 1**：直接写继承 fd 2 管道 + 父读 4096 B 早关 → 观测 `SIGPIPE (13)`；
   - **模式 2**：`O_WRONLY` 重开 `/proc/self/fd/2` 管道 + 父早关 → 观测 `SIGPIPE (13)`；
   - **模式 3**：`O_RDWR | O_CREAT | O_TRUNC` 重开 `/proc/self/fd/2` 管道（复刻 `os.Create`）+ 父早关 → 由 `/proc/<pid>/fdinfo` 显式证实 `O_RDWR` 与同 `pipe:[inode]`，阻塞至窗口期满 → `TimedOutKilled(Some(9))`；
   - **模式 4**：`O_RDWR | O_CREAT | O_TRUNC` 重开 `/proc/self/fd/2` 匿名 `out_memfd` + 辅助父进程在写入阶段被真实 `SIGKILL` → 验证子进程无父回收器时在有界窗口内自然退出（`exit 0`；若父死于 `stdin` 未写完则 `exit 1`）且 `/proc/<pid>` 归零。
2. **返修落地后的无核心全量门禁**：`cargo fmt --check`、Linux/Windows 双目标严格 `clippy --all-targets --all-features -- -D warnings`、`core-updater --lib`、`plugin-xray --lib`（含前置截止零创建、前置/运行期分桶、父死隔离与并发零误伤、全部单锁 reaper/屏障/B5 封印回归）、`linux_core` 无真核项、`git diff --check`、区间 `gitleaks`。

---

## 8. 后续真核采证与复验授权申请清单（当前未执行，待所有者另批）

- 声明本次提交零真核执行，2026-12-21 仅跑 `5+1` 的授权不延展。
- 建议优先由所有者批准第 7 节无核心原生 Linux 四模式差分与主案 A + 阶段分桶返修落地；返修落地形成新树后，另批独立验证会话 `#pc08a-linux1-verify` 在原 Hyper-V 原生 Ubuntu x86_64 离线隔离环境、使用原已核实物（`e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`）对**同一新树**执行受限真核复验：
  - **新树复验范围**：`linux_core` 原 5 项 + 包内阶段分桶真核超时用例 + 新批「写入期父死自然退出零残留」真核用例；
  - **若 G 仍要求对冻结树 `1a5c422` 补采 1 次真核 `fdinfo`**：另需所有者单独批准，限定仅采集该次单个 `xray` 子进程 PID 的 `/proc/<pid>/fd`、`/proc/<pid>/fdinfo/*` 与 `F_GETPIPE_SZ`，执行次数上限 `1` 次，并沿用跑前后 6 文件 SHA-256 校验与零残留清理协议；
  - **保留门禁**：其余 6 项库内 `#[ignore]`、控制更新与重放、Windows 原生全库回归及最新组合树统一门禁（含 `pnpm`）保持保留；未变历史项（两份静态会签、B5 封印主体）不重复重签。
