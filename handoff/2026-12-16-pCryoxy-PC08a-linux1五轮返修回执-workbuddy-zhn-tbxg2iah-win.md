---
project: pCryoxy
card: PC-08a-linux1（五轮返修）
author: workbuddy@zhn-tbxg2iah-win
parent: 6c98172（四轮返修）
branch: agent/workbuddy/pc08a-linux1
commit: 4a1e923
---

# PC-08a-linux1 五轮返修落码回执

依据：`handoff/notes/2026-12-16-pCryoxy-G五卡合入核验与四轮返修裁定-hzh-mac-b.md`
§08 四项阻断（GPT-6.3-astra xhigh，2026-12-16，对四轮候选 6c98172）。上轮
公开接口越界问题 G 已确认关闭（E0603/E0599 独立消费方验证通过）。本轮改动
`crates/plugin-xray/src/supervisor.rs` 与 `crates/plugin-xray/tests/linux_core.rs`
（+256/-55），未新增依赖、unsafe、锁值或扩大文件范围。双端
`agent/workbuddy/pc08a-linux1` 均为 4a1e923（origin+github 推送，rev-parse
三方一致），tree 80fc07342d7218f9309b1e0c88c070787ceabc4a。

## 阻断 1：Linux 全目标检查（已闭合）

复现 G 原命令退出 101、11 条（与 G 的 blob 3ab09b1 行号一致）：

```sh
cargo clippy --locked --offline -p plugin-xray --all-targets \
  --all-features --no-deps --target x86_64-unknown-linux-gnu -- -D warnings
```

- :15/:17 失效导入 2 条：删 `Read`、`Command`、`Stdio`（SIGPIPE 夹具搬入
  crate 后残留；`Write` 仍在 :468/:489 使用，保留）。
- :113-120 doc_lazy_continuation 8 条：doc 内裸 `- ` 列表项与后续段落补
  空行+缩进。
- :517-518 empty_line_after_doc_comments 1 条：悬空 doc 块（SIGPIPE 搬移
  说明，不归属任何项）整体改为普通注释 `//`，归属 `field_rule_wire...`
  的 doc 保留 `///`。

修复后 G 原命令退出 0 零告警。回执全目标参数完整列明（见验证记录）。

## 阻断 2：B5（注释已对齐；memfd 升级列为待授权方案）

**已落码（不越本轮红线）**：

- :327-330 注释声称「drop 写句柄后已无名字」与实现相反——改为逐字对齐：
  drop 写句柄时 inode **仍有名**，0700 私有目录是窗口期唯一门控；chmod
  （:336）→ 按名只读重开（:341）→ 删目录项（:348）顺序如实声明，按名
  验证发生在删名前正是其可观察的原因。
- 函数头 doc 的 copy-then-chmod 窗口声明同步更正（不再声称该窗口
  「unreachable by any open」——0700 目录门控的是 same-uid path open，
  不是不可达）。

**如实申报现有 DAC 方案边界（不假装闭合）**：现有方案对「存量写端」的
保证依赖「写句柄在 chmod 前已 drop」这一进程内时序——它约束**本进程**的
写入能力；同 uid 进程在拷贝窗口内可通过 0700 目录 DAC 阻挡，chmod 后
无名字可寻、/proc 重开受 0o500 DAC 拒绝。破界需 ptrace/root，超出本卡
威胁模型。

**待授权方案（memfd_create 内核封印，交 G 裁定）**：G 引用
memfd_create(2) 即指此路。工作区 `daemon-server/src/linux_runtime.rs:
281-470` 已有完整先例（PC-04 卡落）：`libc::SYS_memfd_create` +
`MFD_ALLOW_SEALING`，写毕加 `F_SEAL_WRITE|SHRINK|GROW|SEAL` 四印，
**封印后从 fd 全量 re-hash**，再经 /proc/self/fd 执行。内核级保证覆盖
存量写端（F_SEAL_WRITE 使已持有的写 fd 也无法写）、重开（seal 不可
解除）与执行中（不可变 inode）。所需授权：①plugin-xray 增依赖
`libc = "=0.2.191"`（与 daemon-server 同版本）；②unsafe syscall 封装
（约 3 处，均有 daemon-server SAFETY 注释先例）。两项均撞本轮「未授权
新增依赖、unsafe」红线，故本轮未落码，仅方案备核。

## 阻断 3：超时回收归属与总截止闭合（已落码）

- **清理计入绝对总截止**：`reap(child, deadline)` 签名加 deadline，
  回收窗 `min(REAP_GRACE, deadline)`——超时路径 deadline 已到，bound
  即当前时刻，kill 后单次 try_wait（已死/zombie 即 Ok），未死则立即
  类型化 Unavailable，**不再另起 2s 窗**（G 原文「另起两秒回收窗，未
  纳入原总截止」的修复）。
- **创建失败路径核回收结果**：:1016/:1044 两处 `let _ = reap(...)` 改
  `reap(...)?`——child 未收尸时 Unavailable 优先于 spawn 错误上抛
  （G：「创建失败路径未核回收结果」）。
- **丢弃线程句柄的归属**：维持 detached+RAII guard 设计（函数 doc 已
  详证 kill child→断管→reader EOF→guard 归还的归属链），
  `conversion_workers_in_flight()` 为「剩余在途数」可观测面。
- **G 隔离复现表第三行的 Linux 机制版**（新测试
  `timeouts_with_live_pipe_holders_still_serve_and_recover`）：
  `controlled("sleep 3.7")`（本环境 dash 不 exec 优化，kill shell 后
  孙 sleep 持 stderr 管道——正是 G 的持管形态）×3 次连续 150ms 截止
  调用。断言：①每次调用在截止+折叠清理内返回（<1s，非持管者 3.7s
  自然退出）；②持管者存活期新调用**完整服务**（printf 'x' 产物核验，
  非「仅接纳」）；③持管期 parked ≤ baseline+6（有界）；④持管者自然
  退出后延迟释放回基线（10s 有界窗）。
- 两个超时对照保留：`a_silent_child_is_deadlined_killed_and_reaped`
  （机制层硬截止）+ 真核层 `a_silent_core_is_deadlined...`（分阶段
  观测，见阻断 4）。

## 阻断 4：能力判据与真核用例（已落码）

- **置位判据前移到语义验证**：`convert_to_protobuf` 成功路径加
  `ConvertedConfig::parse` 语义门（supervisor.rs:779 区段）——产物解码
  失败返回 InvalidConfig 且 `LINUX_CORE_VERIFIED` 不置位。G 隔离复现
  「受控进程消耗输入、输出非空无效字节并正常退出→标志从假变真」不再
  可能发生。解析接受的语义门槛：空 tag/重复 tag/双 router 拒绝
  （rpc.rs parse 内建）。
- **新测试 `junk_output_on_exit_zero_does_not_open_the_capability_flag`**：
  自写脚本（cat 消耗 stdin + printf junk 到 fd2 + exit 0——G 复现原样）
  经生产 `snapshot_to_anonymous_copy` 封印 + `from_parts_for_test` 构造
  VerifiedCore + 生产 `convert_to_protobuf` 全链（re-hash + /proc/self/fd
  spawn + deadline 机制 + parse 门）。断言：调用 InvalidConfig、标志
  保持 false。
- **超时预算公式修正**（G：「预算取自然耗时一半与 100ms 较大者，在
  60-90ms 样本上预算已长于自然耗时，正常完成反会触发失败」）：
  budget = natural/2 **无下限**（floor 100ms 撤除）；natural ≤ 50ms 时
  断言矛盾由「快核 Ok 提前返回合法」消除（快核完成是有效结果，报告
  分阶段数据后 return）；超时分支保留 elapsed≥budget/2（排除启动失败
  误报）与 elapsed<natural（截止而非自然退出）。硬截止证明仍由机制层
  受控静默进程测试承担（G 方案原文「用可控阻塞验证硬截止」）。
- **产物判据分层**：机制层 `run_conversion` 保持传输职责（非空+exit0
  透传，junk 由调用方 parse 门拒绝——`exit_zero_with_junk_output_
  is_transported_for_the_caller_to_refuse` 已钉死该分层）；语义层
  `convert_to_protobuf` parse 门新增（上文）。区分自然失败（InvalidConfig
  透传）、断管（EPIPE→writer 报错→InvalidConfig）与超时强杀（Unavailable
  +kill/reap）三路径的回收均已闭合（阻断 3 的 reap? 全路径）。
- **真核用例执行**：本轮 B1 未批、无 PC07_XRAY_BIN 实物，真核 5+1 项
  依 G 上轮口径维持 ignore 待批后同批树执行；linux_core.rs 集成编译
  通过（--tests --no-run 3 个目标）。**编译通过不等于已运行，如实
  报告**。

## 三层测试区分

| 层 | 内容 | 状态 |
|---|---|---|
| 无锁机制层（真机原生跑） | 全机制 + 持管者存活场景 + junk 置位反例 + 快照封印 + 三态门禁穷举 | 91 过/0 败/7 忽略 |
| 已批准同树真核层 | PC07_XRAY_BIN ignore 用例 | 待 B1 批准（本轮未跑，未注入锁值） |
| 跨目标编译层 | 五目标 --all-targets -D warnings | linux-gnu/windows-msvc/android-arm64/android-x64 全 0；aarch64-apple-darwin 本机 target 未安装（E0463），G Mac 原生验 |

## 验证记录（WSL Ubuntu /mnt/c 原位，Rust 1.100.0）

| 检查 | 完整参数 | 结果 |
|---|---|---|
| fmt | cargo fmt -p plugin-xray -- --check | 清洁 |
| lib 测试 | cargo test -p plugin-xray --lib | 91 过/0 败/7 忽略（11.08s） |
| 集成编译 | cargo test -p plugin-xray --tests --no-run | 3 目标全编译 |
| linux 全目标 | cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target x86_64-unknown-linux-gnu -- -D warnings | 退出 0 零告警 |
| windows 全目标 | 同上 --target x86_64-pc-windows-msvc | 退出 0 零告警 |
| android arm64 | 同上 --target aarch64-linux-android | 退出 0 零告警 |
| android x64 | 同上 --target x86_64-linux-android | 退出 0 零告警 |
| mac arm64 | 同上 --target aarch64-apple-darwin | 本机 target 未装（E0463 环境限制，G Mac 原生验） |
| gitleaks | protect --staged（staged 全量 14.29 KB） | 零命中 |
| 双推 | origin+github agent/workbuddy/pc08a-linux1 | 4a1e923 三方一致 |

## 遗留（待 G 裁定）

1. **B5 memfd 升级授权**：需 plugin-xray 增 libc 依赖 + unsafe syscall
   封装（先例 daemon-server/linux_runtime.rs，四 seal + 封后 re-hash）。
   未授权则维持现 DAC 方案及其如上如实申报的边界。
2. **B1 钉值**：待锁负责人独立核准实物；核准后同批树执行真核 5+1 项、
   Linux 原生门禁、gRPC 控制更新与重放、Windows 回归。
3. aarch64-apple-darwin 交叉编译本机不可用（依赖限制），Mac 原生验证
   由 G 执行（历轮口径一致）。
