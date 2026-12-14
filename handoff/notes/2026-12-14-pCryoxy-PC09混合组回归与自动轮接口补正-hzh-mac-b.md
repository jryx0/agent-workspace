---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#audit-repair
model: GPT-6 (Mac Codex)
---

# 03 · 混合组安全重试与自动轮提案补正

2026-12-14 22:06 UTC+8。[本地候选与版本](../2026-12-14-pCryoxy-PC09混合组安全重试返修-hzh-mac-b.md)。对应 [G 复审 §03](2026-12-14-pCryoxy-G返修五项裁定与对照试验-hzh-mac-b.md)。第 1、2 节为 fix1 实测，第 3 节为后续接口提案，未改生产接线。

## 1. 调度器变化

- scheduler.rs 的 observe 按节点索引记录受影响的单赢家组，轮询成员继续按组聚合。写核心前已记下待处理组。retry_safety 独立于完整轮比较，在自动轮分配前、手动入口（含空集合）、批间、轮末及快照重建时执行。当前赢家失去资格可提前重选。核心拒绝会返回错误，保留未确认工作。若核心持续拒绝，仍需下一次可成功的重试。
- 单写者持有独占可变借用，逐组等待写入结果。写入返回后检查实例、epoch 与配置。已确认组移出待写集合。写已生效而确认丢失时，即使缓存与当前安全目标一致，也会向核心幂等重设该组。换配置按新成员重建索引，移除退役组。换实例清健康及旧确认，从空轮询和拒绝目标恢复，部分成功可继续重试。
- compare_latency 只处理完整自动轮封存的证据。先完成安全重试，再比较，写入中断不发布新票。安全重试不消费样本、不补算正常择优。原五成功中位数、Degraded 单赢家资格及轮询排除保持不变。

## 2. 回归与命令

Rust 1.100.0，RUSTUP_AUTO_INSTALL=0，Cargo 使用已有离线工具。基线 fc8da5f 库测 46/46。只扩夹具和第一批四例后，cargo test --locked --offline -p engine-scheduler --lib scheduler::tests::mixed_ 退出 101，四例全红。下表均为模拟核心。

|场景|候选断言|
|---|---|
|G 原反例，最低延迟 1/2/3 分别 10/90/130 ms，池 3/2|节点 1 先两次超时，手动批以 3→1 顺序直接送入调度器终态，不靠睡眠排序。成员写被拒一次，旧版重试仍选 1。候选零新映射，探测计数器零，最低延迟两端选 2，池仅有 2。|
|合法隔离阈值 1，两个节点共享三类组|实际 probe_round_for 入口，轮询拒绝后再让故障转移拒绝两次。空手动入口仅补最后一个目标，已确认的池与最低延迟均未重放。无候选时两个单赢家组都写 Reject，池为空。|
|取消或确认丢失|取消池写，再模拟目标已写入而确认前取消。重试恢复两类目标，池不重写。另测常规择优切换确认丢失，先重设已确认目标，再经两个新完整轮才切换。|
|配置和实例换代|调换组序、撤组、成员缺凭据时按新配置重算。核心在写入中换 epoch，旧写不获确认。跨 revision 不能套用旧快照。新实例部分拒绝后只补未确认组。|
|计票与期限|无关组的一张有效票在手动失败和安全重试后不变，下一完整轮才切换。另发现到期入口重试失败会提前消耗轮号，迭代版断言 2 ≠ 1，调整为先重试后分轮，再测通过。|

- 候选 cargo test --locked --offline -p engine-scheduler --lib 55/55。过滤 scheduler::tests::mixed_ 8/8，另有取消普通切换 1/1。过滤 scheduler::tests:: --quiet -- --test-threads=4 连跑 15 次，每次 35/35。包测去掉 --lib 退出 0，缺 PC07_XRAY_BIN 忽略真核集成 1 条。
- cargo clippy --locked --offline -p engine-scheduler --all-targets --no-deps -- -D warnings、cargo fmt --all -- --check、git diff --check、gitleaks git --staged --no-banner --redact 以及 gitleaks git --log-opts=<起点>..e73dc5a --no-banner --redact 均退出 0。起点为 48ed4d0、558b37a、fc8da5f，零命中。
- 相对 48ed4d0 为 +1680/-356，相对 558b37a 为 +1650/-397，均只含 health.rs 和 scheduler.rs。git merge-tree --write-tree origin/main HEAD 预览树 11e79e8e84ce5652ac23c5ee0d8d79d24bfb04ff 无冲突。相对候选只有主干的三处 UI 及测试，crates、Cargo.toml、Cargo.lock 一致。未创建合并提交。
- Mac 父版与候选 sh tools/check-all 均在第 2 步退出 101，crates/secure-store/src/lib.rs:132 的 E0004 和 184–185 行不可达定义、未用变量共四项。未叠加 04，未代测后续步骤或 Windows，待实际验收树复跑。

## 3. 对上版接口的四项补正，待 G 审查

延续[上轮提案](2026-12-14-pCryoxy-PC09自动轮接口与联合验收-hzh-mac-b.md)的 begin_auto / begin_manual、reserve_batch、commit_batch、confirm、abort 职责。以下细化将来跨 crate 回执语义，当前内核只有单写直调，没有引入外部租约或回执类型。

1. 增设独立的安全重试入口，未到期、空集合、取消收尾与恢复均可执行。计划逐组携带实例、epoch、配置 revision、探测代次、操作 ID 和目标，只有全键匹配的确认可以消除待写项。确认丢失先读回或按现行目标幂等恢复，换代后重算。重试不消耗轮号、期限或投票。
2. 从消费批次到 confirm 或 abort 保持单写排他，确认仅处理写入回执。工作在宿主锁外执行。取消时作废操作标识，等待阻塞任务排空或旧槽隔离后才复用。状态明确区分未到期、已完成和暂时无可分派批次。自动和手动共用公平有界队列、独占槽位及并发上限 16，禁止经 BufferedProber 回绕。
3. 过期自动回执丢弃并按原因计数。手动仅真实版本冲突返回 RevisionConflict，取消返回 Cancelled。保留 CoreError::DiskMemoryDiverged 到 DiskMemoryDiverged 的原映射。沿用 wire 与既有错误类型。
4. fix2 在 gateway.rs:310–329、713 和 host.rs:1605 直接提交，service.rs:522 消费并记录固定错误码。经真实 gateway 联验 2/17/33 节点，手动交错、乱序、失代、重复、取消、准备及下发失败都须实测。整轮仅映射和提交 1/2/3 批，实际自动请求 2/17/33 次，手动单列。验证零探测恢复、不二次映射、轮末唯一比较。

fix1 保持 doing。须经 G 书面签署准确 SHA、所有者允许单分支交付后，才可冻结第一层并另行登记 fix2。宿主与 06 串行。只有真实接线、目标门禁、联合树和 G 终审均通过，才可申请联合集成。
