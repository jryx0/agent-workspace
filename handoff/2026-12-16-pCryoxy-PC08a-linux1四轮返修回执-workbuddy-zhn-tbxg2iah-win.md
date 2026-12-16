---
project: pCryoxy
card: PC-08a-linux1（四轮返修）
author: workbuddy@zhn-tbxg2iah-win
parent: 1148e8c（三轮返修）
branch: agent/workbuddy/pc08a-linux1
commit: 6c98172865be120ad68ea2978a30789f04c9ed1a
---

# PC-08a-linux1 四轮返修落码回执

依据：`handoff/2026-12-16-pCryoxy-G五卡复审与集成次序-hzh-mac-b.md` + `notes/
2026-12-16-pCryoxy-G五卡复验证据与接口裁定-hzh-mac-b.md` §08 四项阻断（GPT-6.3-astra
xhigh，2026-12-16）。直接父为 1148e8c（本分支三轮）。改动仅
`crates/plugin-xray/src/{supervisor,capabilities}.rs` 与
`crates/plugin-xray/tests/linux_core.rs`（+717/-270），未改 lib.rs、清单或核心锁。
两端 `agent/workbuddy/pc08a-linux1` 均已在 6c98172865be120ad68ea2978a30789f04c9ed1a
（origin=Gitee、github 双推，rev-parse 核对一致），tree
0fb6aee242c3f2476dea23789a943988dde6b8f6。

## B5 可核验方案与最低授权清单（G §1 快照顺序裁定）

G 点名矛盾：三轮快照注释声明「关写端→按名改权限→按名重开→删目录项」顺序，
实际代码为「关写端(:313)→按名 chmod 0o500(:319)→按名重开拒写验证(:324)→
删目录项(:331)」。该顺序本身在**内核语义上仍然闭合**（见下），但注释与实现
脱节即 G 所指「不可核验」。

**四轮回正的 B5 可核验方案（每步一条可独立复核的内核证据）：**

1. **可执行**：快照 0o600 写入，摘要比对通过后 chmod 0o500（owner r-x），
   `/proc/self/fd` 执行经内核执行位检查。单测
   `sealed_snapshot_is_executable_via_fd` 实证 exit 0。
2. **无名字**：目录项全部移除；路径式 `open(O_WRONLY)` 无靶点；目录 0700。
   单测 `sealed_snapshot_refuses_write_reopens_through_proc` 实证按名重开
   在删名前后均拒绝。
3. **无可写描述符**：写句柄 chmod 前 drop；存活句柄 O_RDONLY，fd 访问模式
   open 时固定（`/proc/<pid>/fd/<fd>` 重开做完整 DAC 复查，同 uid 亦
   EACCES）。
4. **拷贝-chmod 间隙**：drop 写句柄与 chmod 之间，inode 无名字、无描述符、
   无 /proc 条目——该窗口任何 open 不可达。
5. **第二层独立保留**：每次 spawn 前 `read_at` 全量 re-hash，不共享游标。

**最低授权清单（B5 边界，如实申报）：** 上述边界约束**本进程**对快照的
写入能力。同 uid 其他进程在 chmod 后无名字可寻，`/proc/<pid>/fd/<fd>` 重开
受 0o500 DAC 拒绝；破界需 ptrace 或 root 同 uid DAC 旁路，超出本卡威胁
模型，如实声明不假装闭合。原路径替换/改写已由匿名 inode + spawn 前 re-hash
双层消解（`sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`
四步钉死）。

**顺序声明的更正方式**：快照序列注释改写为与实现逐字对齐（先按名 chmod、
再按名验证重开拒绝、后删目录项），不再声明一个不存在的「先删名后验证」
顺序；按名验证发生在删名**前**正是它可行 的原因——此时路径仍在，DAC 拒绝
可被测试观察。

## §1 撤回新增公开接口（G 阻断 1）

- **`held_descriptor_for_test` 整体删除**（grep 全仓零命中）。Linux x64
  正常库构建中 `pub fn` + `[doc(hidden)]` 只能藏文档藏不了符号——G 判定
  成立，接口不复存在。
- **HotConversionGate 家族收包内**：`enum HotConversionGate`、`fn
  hot_conversion_gate`、`fn open` 全部 `pub(crate)`（capabilities.rs:77/92/
  116）；`cfg_attr(not(linux-x64), allow(dead_code))` 标注其为 Linux 通道
  API（非 Linux 目标编译但不引用）。外部包符号表不再含门禁细节。
- **SIGPIPE 夹具搬入 crate**（supervisor.rs:1728
  `sigpipe_after_early_reader_close_leaves_no_residue`，cfg(test)+
  PC07_XRAY_BIN ignore 门禁）：
  1. 复用生产 `core.command()`——re-hash、`/proc/self/fd` 执行路径、清空
     环境变量与生产 spawn 完全一致，不再自拼命令。
  2. 写线程有界（20 s bound）：卡住先 kill+reap child 再报错，不悬挂。
  3. 首读经 mpsc channel 带 20 s deadline；`ChildStderr` 为 `Send`，由
     reader 线程回报 `(bool, ChildStderr)` 元组归还主线程。
  4. 主线程收到 EOF 证据后显式 drop 读端断管。
  5. 有界 try_wait（5 s）记录真实退出原因；卡住即 kill+断言 SIGKILL(9)。
  6. 残留零验证：断管后同 VerifiedCore 小载荷转换成功（re-hash 在内）。
  7. 旧集成版（linux_core.rs:510-648 python 拼装脚本）删除，留搬移说明。
- 上一轮库内 `controlled`/`conversion_workers_in_flight` 通道保留，均为
  `pub(crate)` + `#[cfg(test)]`（G 明确允许的包内测试通道）。

## §2 回收与时限闭合（G 阻断 2）

G 点名三处，全落：

1. **:897-918 两次 thread::spawn 失败可能 panic** → `thread::Builder::spawn`
   返回 `Result` 不再 unwrap。新 `spawn_worker(fault_id, body)`
   （supervisor.rs:843）：
   - **writer 失败路径**：drop 通道两端 + `IN_FLIGHT.fetch_sub(2)` +
     kill/reap child + 返回类型化 `Unavailable`——两个名额立即全额退还，
     child 不残留（单测
     `a_writer_spawn_failure_refunds_both_slots_and_kills_the_child`，
     :2521）。
   - **reader 失败路径**：`fetch_sub(1)` 退还已扣名额，writer 已 spawn 的
     guard 异步归还（RAII drop 时自然 -1）；kill/reap child 后返回
     （单测 `a_reader_spawn_failure_refunds_one_slot_now_and_the_writer_s_later`，
     :2565，断言 immediate ≤ baseline+1——被杀 child 的小输入写入可在
     协调器返回前完成，两名额届时均已归还，宽松式如实断言）。
   - **注入机制**：`THREAD_SPAWN_FAULT: AtomicUsize`（:838，cfg(test)+
   linux-x64），`compare_exchange(fault_id, 0)` 精确匹配消费——armed 值
     不会被另一检查误吞（初版 `swap` 逻辑已修）。
2. **:927-932 同步 wait 未覆盖失败后剩余截止** → `reap` 有界化
   （supervisor.rs:950）：kill 后 `try_wait` 轮询，上限 `REAP_GRACE = 2s`
   （:31）；超窗返回 `Err(Unavailable)` 类型化上抛，不再无限期 wait。
3. **:1994-2005 residue 谓词为假** → 回收测试基线**前置到请求开始前**，
   并分两组（G 原文「覆盖延迟释放和持续持管两组」）：
   - **延迟释放组** `repeated_timeouts_return_to_the_pre_request_baseline`
     （:2217）：3 次超时调用，每次返回后核错、join 结果必核（G 点名
     「核线程退出」），有界窗（15 s）回落至 pre-request baseline；
     复活调用 `printf 'x' >&2; exit 0`（带 stderr 输出才能成功）证明
     通道恢复。
   - **持续持管组** `a_sustained_holder_still_admits_and_recovers_later`
     （:2398）：5 s sleeper + 4 MiB 输入（child 不读 stdin → writer 卡
     管道写、reader 等 EOF，两 worker 全程占位）；断言**进行中**名额
     高于基线（持管真实发生）、持管期间准入仍工作（fresh call 成功）、
     全程不越界 64、持管者截止后有界窗（4 s deadline + REAP_GRACE + 2 s）
     回落基线、恢复后新调用成功。
   - **上界组** `repeated_calls_never_exceed_the_in_flight_bound`
     （:2296）重写：baseline 前置 + join 必核 + 回落断言；wave1 用
     `printf x > marker && exec sleep 30`（exec 使 kill 直接命中 sleep
     本体）。

**关键实测发现（sh 孤儿持管陷阱）**：本环境 dash 对 `sh -c "sleep N"` 不做
exec 优化（/proc/PID/comm 实测仍为 sh）；kill sh 后孙 sleep 孤儿持有 stderr
管道至自然退出 → 32 个 reader 卡满 64 上限。修复：`direct_sleeper(N)`
直接 `Command::new("sleep")` 无 shell 包装（:2063），5 处受控 sleeper 全部
替换；wave1 需要先落 marker 的场景用 `exec` 链确保 kill 命中。该发现已作为
夹具设计约束写进注释——凡测「kill 后释放」，child 必须 kill 可直达。

## §3 真核夹具（G 阻断 3）

- **超时预算阶段区分**（linux_core.rs 超时真核用例）：pre-check 阶段用小
  转换探针实测 natural 时长（`println!` 报告进测试输出），budget =
  `max(natural/2, 100ms)`（原 natural/4+50ms 在 WSL 60-90 ms 自然时长下
  断言先失败——G 复现成立）；run 阶段 4000 节点 natural；三断言：
  `elapsed >= budget/2`（排除「启动失败误报超时」）、`< budget*2`、
  `< natural`。
- **SIGPIPE 夹具复用生产 command**（§1 已详证）。
- **ETXTBSY 串行锁**：两个 `/bin/true` 快照执行测试并行时 execve 竞态
  （drvfs）→ `SNAPSHOT_TESTS: Mutex`（:2033）串行化，全量连跑三绿。
- **verified 标志仅凭摘要校验即永久置真** → 见 §4。

## §4 能力声明（G 阻断 4）

- **`LINUX_CORE_VERIFIED` 置位重定位**（supervisor.rs:111）：
  - `verify`（摘要校验）路径**删除置位**（留 NOTE 注释说明为何不在此置
    位：摘要匹配 ≠ 已运行）。
  - `convert_to_protobuf` **真实转换成功路径**置位（:768）：只有从密封
    快照实际 spawn 过 child、走完 deadline 全流程、拿到非空产物的转换才
    置 `true`。「曾经校验过文件」不再等同于「已具备热转换能力」。
  - `linux_core_verified_in_process()`（:115）读取供三态门禁消费。
  - `reset_linux_core_verified_for_test()`（:124，cfg(test)）提供测试
    间隔离。
- **ignore 计数按实际清单更正**：
  - `--lib` 目标 7 个忽略 = config.rs 4 + supervisor.rs 3
    （converter_returns_official_protobuf_without_touching_disk、
    concurrent_conversions_never_lose_their_output、
    sigpipe_after_early_reader_close_leaves_no_residue）。
  - `tests/linux_core.rs` 实际 6 项 = **5 ignore + 1 跑**（
    field_rule_wire_numbers_match_the_locked_upstream_definition）。
    上轮「8 项」口径不实（G 指出），本轮按 grep 可核清单更正：SIGPIPE
    夹具搬入 supervisor.rs 后 linux_core.rs 由 6 ignore 减为 5。
  - 三轮「6 个（均 PC07_XRAY_BIN 门禁）」的 lib 口径在四轮演变为 7
    （sigpie 搬入 +1），全部 PC07_XRAY_BIN 门禁，可逐条 grep 复核。

## 三层测试区分

| 层 | 内容 | 状态 |
|---|---|---|
| 无锁机制层（真机原生跑） | run_conversion 全机制（静默/超时/超限/写失败/两级线程创建失败/计数/上界/回落/拒绝/持续持管）、快照封印（执行/写拒/替换存活/ETXTBSY 串行）、三态门禁穷举、线格式对照、实测基准超时 | 89 过/0 败/7 忽略，连跑三绿（7.99s/8.19s/8.23s） |
| 已批准同树真核层 | `PC07_XRAY_BIN` ignore 用例（含 SIGPIPE 夹具、快照四步、4000 节点真核、超时真核） | 待 B1 锁核准后原生 Linux 同批树执行，本轮未跑（G 明令不临时注入钉值） |
| 跨目标编译层 | 四目标 clippy | linux-gnu / windows-msvc / aarch64-android / x86_64-android 全 0 警告 |

## 验证记录（WSL Ubuntu /mnt/c 工作区原位，Rust 1.100.0）

| 检查 | 结果 |
|---|---|
| cargo fmt -- --check | 清洁 |
| cargo test -p plugin-xray --lib | 89 过 / 0 败 / 7 忽略（×3 连跑） |
| cargo test -p plugin-xray --tests --no-run | 全部测试目标编译通过（含集成） |
| clippy × 4 目标 | 全 0 警告 |
| gitleaks（staged 全量 37 KB） | 零命中 |
| git push origin + github | 6c98172 三方一致（rev-parse 核验） |

本轮零 WSL 副本（全 /mnt/c 原位）、零锁注入、零依赖/unsafe 新增、
零公开 API 净增（四轮为净减：`held_descriptor_for_test` 删除 +
HotConversionGate 家族 pub→pub(crate)）。

## 遗留

- B1 Linux executable 钉待锁负责人独立复核签署（本卡不写入锁）。
- 真核 ignore 用例待 B1 批准后原生 Linux 同批树执行。
- check_config/spawn_core 同步写入风险已登记（独立事项，二轮回执）。
- runtime-host 联动验证不在本卡范围。
- aarch64-apple-darwin 交叉编译因依赖限制不可用于本卡（G 上轮已在 Mac
  原生验证 darwin 目标）。
