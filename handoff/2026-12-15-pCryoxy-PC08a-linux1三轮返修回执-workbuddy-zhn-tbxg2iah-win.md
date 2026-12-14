---
project: pCryoxy
card: PC-08a-linux1（三轮返修）
author: workbuddy@zhn-tbxg2iah-win
parent: 2d823a2（二轮返修）
branch: agent/workbuddy/pc08a-linux1
commit: 1148e8c510ff0b25f71b340c175eeb330e85b4cc
---

# PC-08a-linux1 三轮返修落码回执

依据：`notes/2026-12-15-pCryoxy-G平台返修逐项裁定-hzh-mac-b.md` §08 四项
（GPT-6.3-astra xhigh，2026-12-15）。直接父为 2d823a2（本分支二轮），主干父链
60d5e50。改动仅 `crates/plugin-xray/src/{supervisor,capabilities}.rs` 与
`crates/plugin-xray/tests/linux_core.rs`（+973/-93），未改 lib.rs、清单或核心锁。
两端 `agent/workbuddy/pc08a-linux1` 均已在 1148e8c510ff0b25f71b340c175eeb330e85b4cc
（origin=Gitee、github 双推，ls-remote 核对一致），tree
12b70989fbc12eef4a019f9c16a4efef62525375，相对 60d5e50 累计 +2213/-27。

## B5 可行边界与回收方案（G §08 收尾指令首项）

**边界（哈希→执行窗口内，快照对象不存在任何可写途径，内核可验证）：**

1. **可执行**：快照以 0o600 写入，摘要比对通过后 chmod 至 0o500（owner r-x），
   `/proc/self/fd` 执行经内核执行位检查（supervisor.rs:318-321，集成测试
   `sealed_snapshot_is_executable_via_fd` 实证 exit 0）。
2. **无名字**：目录项全部移除。路径式 `open(O_WRONLY)` 无靶点；目录本身
   0700，拷贝阶段也仅 owner 可见（supervisor.rs:255-259、331-337）。
3. **无可写描述符**：写句柄在 chmod 可观测前已 drop；存活句柄 O_RDONLY，
   fd 访问模式在 open 时固定（supervisor.rs:310-313、324）。
4. **DAC 拒绝再开**：owner 写位清除后，`open("/proc/<pid>/fd/<fd>", O_WRONLY)`
   重开 inode 并重新做权限检查，任何进程（含同 uid）得 EACCES
   （supervisor.rs:230-235，单测 `sealed_snapshot_refuses_write_reopens_through_proc`
   实证拒绝）。
5. **拷贝-chmod 间隙**：drop 写句柄与 chmod 之间，inode 无名字、无描述符、
   无 /proc/self/fd 条目——该窗口内任何 open 均不可达（supervisor.rs:237-240）。
6. **第二层独立保留**：每次 spawn 前 `read_at` 全量 re-hash，不共享游标
   （supervisor.rs:447-459 `command()`；`still_matches`）。

跨进程攻击边界如实申报：上述边界约束**本进程**对快照的写入能力。同 uid
其他进程可在 chmod 前（拷贝窗口内）以 0700 目录+0600 文件 DAC 阻挡；chmod
后同 uid 恶意进程可先 `chmod(path,…)` 加写位——但无名字（目录项已删），
`/proc/<pid>/fd/<fd>` 的 open(O_WRONLY) 受 0o500 DAC 拒绝；要破此边界需
ptrace 或 root 同 uid DAC 旁路，超出本卡威胁模型，如实声明不假装闭合。
原路径替换/改写攻击（G 上轮反例）已由匿名 inode+re-hash 双层消解（集成
测试 `sealed_snapshot_execution_survives_replacement_and_refuses_rewrites`
四步钉死：换路径/就地改写/损坏原件→下次 verify 拒绝/快照不受影响）。

**回收方案（超时/失败路径的进程、线程与计数回收，G §2「入口锚定总截止+
在途计数+kill/wait 结果核+回落验证」）：**

- **入口锚定**：`convert_to_protobuf` 第一行固定绝对截止（覆盖校验/创建/
  输入/产物/等待/清理全阶段），预算耗尽在 re-hash 前即拒，零 spawn
  （supervisor.rs:746-753；单测 `an_exhausted_budget_spawns_no_child`）。
- **在途计数**：`IN_FLIGHT: AtomicUsize` 真实现（二轮声称无实现，G 点名
  :685–707）。每次调用 +2（writer+reader），worker 线程 RAII guard 在
  drop 时 -1（不 panic、每路径都上报，线程退出必归还 slot）；准入 CAS
  `try_update`（count+2≤64）在 spawn 前拒绝（supervisor.rs:773-808、
  869-883）。拒绝路径零进程创建（单测 `a_refused_admission_creates_no_child`）。
- **kill/wait 结果核**：`reap` 返回 `Result`。kill 幂等安全忽略（zombie/
  已收尸/ESRCH 均含「不再运行」语义）；**wait 结果必核**——失败类型化
  `Unavailable`（supervisor.rs:927-933）。所有异常出口先 reap 再返回
  （拒绝/超限/读失败/非零退出/等待超时五路径，supervisor.rs:958-992）。
- **回落验证**：超时路径断言恰剩 2 个在途 worker（child 已 kill+reap，
  writer/reader 待管道关闭自然收尾）；上界测试全程监测 `count<=64` 不越界、
  结束后回落；拒绝路径断言零残留（三个单测
  `a_timeout_leaves_exactly_two_workers_counted_in_flight`、
  `repeated_calls_never_exceed_the_in_flight_bound`、
  `a_refused_admission_creates_no_child`）。
- **孙进程持管者**：writer/reader 为 detached worker（非 scope join），
  协调器从不 join 可能被持管孙进程阻塞的线程——超时返回时 worker 仍在途
  但有界（受 MAX_IN_FLIGHT_WORKERS 约束），持管者最终退出管道关闭后 worker
  自然归还 slot。进程级总量有界=「never join blocked workers」设计的聚合
  不泄漏证明（supervisor.rs:827-849 线程模型论证）。

## §1 快照执行位与内容不可变性（G 阻断 1）

- 0o500 执行位 + 0700 目录 + 写句柄先 drop 再 chmod 的封印序列（上节详证）。
- 受控程序验证：`/bin/true` 以 0o500 封印后经 `/proc/self/fd` 执行 exit 0
  （`sealed_snapshot_is_executable_via_fd`）；重开写被拒
  （`sealed_snapshot_refuses_write_reopens_through_proc`）。
- 拒绝路径零创建：re-hash 失败/proc 缺失在任何 spawn 前返回类型化错误
  （`command()` 返回 `Result<Command, CoreError>`，二轮已落，本轮保持）。

## §2 入口锚定总截止与在途回收（G 阻断 2）

全部落码（上节「回收方案」）。G 点名行号对照：:685–707 声称的在途计数现为
`IN_FLIGHT`+`InFlightGuard` 真实现；:728–749 丢弃线程句柄改为 channel 上报+
RAII slot；:754–757 忽略 kill/wait 改为 kill 幂等忽略+wait 必核 `reap()?`。
多线程互扰由 `CONVERSION_TESTS: Mutex` 串行化（IN_FLIGHT 为进程级全局）。

## §3 RoutingRule 字段号与 SIGPIPE 夹具（G 阻断 3）

- **字段号修正**：`FieldRule` 镜像 tag=1（oneof target tag，JSON
  outboundTag 映射于此）、inbound_tag=8、protocol=9，Config.rule=2——与
  锁定上游 676eaf6 的 app/router/config.proto:14-43 一致。修正前旧测试误用
  9 当 outboundTag，复合与仅路由测试均误读。
- **独立线格式对照**（G 原文「加独立线格式对照，不手改生成物」）：
  `field_rule_wire_numbers_match_the_locked_upstream_definition` 手编码
  RouterConfig wire 字节（field 2 嵌套 rule，rule 内 field 1/8/9），经
  TypedMessage 包装+`first_router_rule`（与真核断言同路径）解码，断言三
  字段值精确匹配；tag-only 反证：仅含 outbound_tag 的 rule 解码后
  `protocol` 必为空——field 9 不别名 outbound tag（退役 bug 的回归钉）。
- **SIGPIPE 夹具**（linux_core.rs:502-634，G 原文「须复用已验证的执行对象，
  明确关闭输入，限定全过程并保证失败清理」）：
  1. **成功对照先行**：同载荷（4000 节点）先经正常通道转换成功且
     `ConvertedConfig::parse` 过——证明是管道级事件而非载荷级。
  2. **复用已验证对象**：`held_descriptor_for_test()`（doc-hidden）取密封
     快照 fd，`/proc/self/fd/N` canonicalize 后启动，与 `core.command()`
     同路径——不再按原路径直接启动。
  3. **明确关闭输入**：`stdin.write_all` 后显式 `drop(stdin)`——锁定版
     confloader 读 stdin 至 EOF，open stdin 会互相等待（G 反例实测：保留
     输入端 250ms 无应答，关闭后立即收到 1 字节 exit 0）。
  4. **真核行为如实记录**：写阶段证据（读到非空字节）→ 唯一读者主动
     drop 读端 → 有界 `try_wait` 轮询（5s）记录真实退出原因——本机构建
     实测 Go runtime 在 EPIPE 后停于 futex（不死于 SIGPIPE 13，child dup
     了 stderr 写端 fd2+fd4 同管道），卡住即 kill+断言 SIGKILL(9)。
  5. **无残留**：断管后同 VerifiedCore 小载荷转换成功（re-hash 含在内）。
- **超时测试实测基准化**：不再用固定 500ms（G 原文「:101–125 仅靠 4000
  节点无法保证耗时超过 500 ms，立即启动失败也能满足当前断言」）——先跑
  控制转换测 natural 时长，budget=natural/4（≥50ms guard），断言
  elapsed<natural。WSL 慢环境实测 4000 节点约 60-90ms，快环境更快，
  budget 随之自适应。

## §4 能力三态门禁（G 阻断 4）

- `HotConversionGate{NoPin, PinnedUnverified, PinnedVerified}` 三态枚举
  （capabilities.rs:55-88）：纯函数 `hot_conversion_gate(platform_arm,
  pin_present, verified_in_process)` 穷举判定，`open()` 仅 PinnedVerified。
  落钉不再自动开放（G 原文「运行时只查钉值，落钉就会开放」即此 bug）。
- `LINUX_CORE_VERIFIED: AtomicBool`（supervisor.rs:103）在 `verify` 成功
  路径置位（:396）；置位仅当 pin 存在——`pin_from_lock` 先拒绝无钉，标志
  不可能声称无钉校验。
- `hot_conversion_available()` 接三态门禁（capabilities.rs:100-115）：
  Windows 平台臂不变（无三态生命周期）；Linux x86_64 无钉→NoPin 关闭、
  有钉未验→PinnedUnverified 关闭、有钉且本进程验过→开放。**未获批准前
  保持关闭**：锁内无 Linux executable 钉（现状）→ 无钉态 → 关闭。
- **测试不硬断言锁状态**：`b1_gate_matches_the_lock_state_not_a_hardcoded_one`
  （supervisor.rs:1337）改为条件式——按锁实际状态断言对应门禁态（无钉
  断言 NoPin、有钉未验断言 PinnedUnverified），锁变更后测试仍有效。
  三态穷举由 `hot_conversion_gate_three_states_are_exhaustive` 钉死
  （supervisor.rs:1372）。

## 三层测试区分（G 原文「测试区分无锁机制、已批准同树真核和跨目标编译」）

| 层 | 内容 | 状态 |
|---|---|---|
| 无锁机制层（真机原生跑） | run_conversion 全机制（静默/超时/超限/写失败/计数/上界/回落/拒绝）、快照封印（执行/写拒/替换存活）、三态门禁穷举、线格式对照、实测基准超时 | 86 过/0 败/6 忽略，全绿 |
| 已批准同树真核层 | 8 个 `PC07_XRAY_BIN` ignore 用例（含 SIGPIPE 夹具、快照四步、4000 节点真核、超时真核） | 待 B1 锁核准后原生 Linux 同批树执行，本轮未跑（G 明令不临时注入钉值） |
| 跨目标编译层 | 四目标 clippy `-D warnings` | x86_64-linux-gnu/windows-msvc/aarch64-android/x86_64-android 全 0 |

**ignore 计数更正**：上轮回执写「8 个忽略项」，实际 `--lib` 目标 6 个
（config.rs 4 + supervisor.rs 2），集成测试 linux_core.rs 另有 6 个
（均 `PC07_XRAY_BIN` 门禁）。G 详证已指出，本轮更正为精确口径。

## 验证记录（WSL Ubuntu /mnt/c 工作区原位，Rust 1.100.0）

| 检查 | 结果 |
|---|---|
| cargo fmt --all -- --check | 清洁 |
| cargo test -p plugin-xray --lib | 86 过 / 0 败 / 6 忽略 |
| cargo test -p plugin-xray --tests --no-run | 全部测试目标编译通过（含集成） |
| clippy -D warnings × 4 目标 | 全 0（linux-gnu/windows-msvc/aarch64-android/x86_64-android） |
| gitleaks（60d5e50..HEAD 区间 + 工作区目录扫描） | 零命中 |
| git diff --check | 清洁 |

本轮零 WSL 副本（全 /mnt/c 原位）、零锁注入、零依赖/unsafe/公共接口新增
（`held_descriptor_for_test` 为 doc(hidden) 集成测试通道，非稳定接口）。

## 遗留

- B1 Linux executable 钉待锁负责人独立复核签署（本卡不写入锁）。
- 8 个真核 ignore 用例待 B1 批准后原生 Linux 同批树执行。
- check_config/spawn_core 同步写入风险已登记（独立事项，二轮回执）。
- runtime-host 联动验证不在本卡范围。
- 已知环境噪声：WSL 慢环境下 `sealed_snapshot ETXTBSY` 退出竞态单跑稳定、
  全量偶发（与计数无关，drvfs 语义）。
- aarch64-apple-darwin 交叉编译因依赖限制不可用于本卡（G 上轮已在 Mac
  原生验证 darwin 目标）。
