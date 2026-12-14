---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#audit-repair
model: GPT-6 (Mac Codex)
---

# PC-09-fix1 · 自动轮接口与联合验收提案

2026-12-14 17:28 UTC+8。执行者为 03 原认领续办人。依据 [G 八卡复审 §03](2026-12-14-pCryoxy-G八卡逐项裁定-hzh-mac-b.md)、[正式设计 §3](2026-12-14-pCryoxy-G正式设计裁定-hzh-mac-b.md)、[正式矩阵](2026-12-14-pCryoxy-G正式任务矩阵-hzh-mac-b.md)。本次未增加跨 crate 接口。以下签名待评审，未经另签不切换生产调用。fix2 依赖 fix1，仍须按矩阵串行占用 host.rs、gateway.rs、service.rs 和 plugin-xray/src/lib.rs。请 G 明确内核验收后如何解锁 fix2 与联合验收树，禁止把本候选单独合入。

## 1. 本地证据

- 版本与完整 SHA 见[主交接](../2026-12-14-pCryoxy-PC09轮询返修与接线提案-hzh-mac-b.md)。Rust 1.100.0，RUSTUP_AUTO_INSTALL=0，离线使用已有工具链。相对远端 558b37a 仅 health.rs 和 scheduler.rs（+1143/-324），相对 48ed4d0 同两文件（+1172/-282）。git merge-tree --write-tree origin/main HEAD 无冲突，预览树 90bac3e3b7da94e0e0a0298df0d998d57ed83a04。与候选只差主干三处 UI 及测试，crates、Cargo.toml、Cargo.lock 一致。未创建合并提交。
- 7a281f6 原库测 38/38。仅扩 DummyCore 和前四个用例，cargo test --locked --offline -p engine-scheduler --lib scheduler::tests::pool_ 退出 101。首次 Degraded、尾批取消、混合最低延迟组中断三例仍保留不合格成员。两组中第二组拒绝下发时，已派批 [16,1]，预期 [16]。迭代中还复现删除组后新配置探测准备失败导致旧差异复活，改成在准备前重建组索引和重试集合后通过。
- 候选 scheduler.rs 的 observe 只跟踪健康资格变化。probe_nodes 在批间调用 flush_pools。只有核心确认才移除对应待写记录，失败立即返回，下次即使周期未到也能只重试未确认组。差异应用不提供轮次证据。17 节点首轮全成功，后续仅 [17] 准备失败，节点 1 三次超时再两次成功，前三次与恢复首胜均被排除，恢复第二胜才重入。16 节点同批降级合并一次下发，下一批资格不变零下发。
- cargo test --locked --offline -p engine-scheduler --lib 退出 0，46/46。加过滤 scheduler::tests:: --quiet -- --test-threads=4 连跑 15 轮，每轮 26/26。去掉 --lib 的包测退出 0，PC07_XRAY_BIN 未设置，跳过 1 条真核集成。均未用真实节点。
- cargo clippy --locked --offline -p engine-scheduler --all-targets --no-deps -- -D warnings、cargo fmt --all -- --check、git diff --check、gitleaks git --staged --no-banner --redact 和 gitleaks git --log-opts=<起点>..fc8da5f --no-banner --redact 均退出 0。起点分别为 48ed4d0、558b37a、7a281f6，零命中。
- Mac 的父版与候选 sh tools/check-all 均在第 2 步退出 101。crates/secure-store/src/lib.rs:132 的 E0004、184–185 行不可达定义与未用变量共四项。未叠加 04，后续门禁步骤未跑，等待目标树复验。

## 2. 第二项阻断与最小接口

service.rs:522 调 gateway.rs:310–329，准备错误经 ok().flatten() 消失，提交结果未处理。runtime-host/src/host.rs:1573–1607 的缓冲安装后走 probe_round_for，布尔量只管事件。host.rs:1474 的 probe_tick 走另一入口。新增 full_unidentified_batches_do_not_count_as_automatic_cycles 以模拟核心、初始赢家 1、120/40 ms、容差 50 ms、间隔 30 秒，分别跑三次 probe_round 和三次 probe_round_for([1,2])，得 1→2→2 与 1→1→1。后者应继续拒绝计票。该对照只验证内核，尚未运行真实 gateway。

拟由调度器单写者持有轮次账本，宿主只传递不可伪造的句柄。建议内部 Rust 签名如下，沿用现有 CoreError、ProbeResult 和公开错误码，不改 wire。

```rust
fn begin_auto(&mut self) -> Result<Option<CycleId>, CoreError>
fn begin_manual(&mut self, ids: &[NodeId]) -> Result<CycleId, CoreError>
fn reserve_batch(&mut self, cycle: CycleId) -> Result<BatchLease, CoreError>
fn commit_batch(&mut self, lease: BatchLease, results: Vec<(NodeId, ProbeResult)>)
    -> Result<ApplyPlan, CoreError>
fn confirm(&mut self, receipt: BatchAck) -> Result<Progress, CoreError>
fn abort(&mut self, cycle: CycleId, cause: AbortReason)
```

1. begin_auto 用调度器单调时钟判断到期，冻结实例、epoch、配置 revision、探测代次、自动轮号、应探集合和策略。未到期或空集合返回 None，待重试的安全差异仍可独立执行。自动轮只允许一个在途，积压合并。分派前分配轮号，中止留下断点。手动请求独立去重，从不读取或改写自动期限、待收集合和已封存中位数。移除宿主按 observed_at 再筛自动应探节点的逻辑。
2. 自动与手动共享每核心一条有界公平队列，按批轮转。BatchLease 为不可克隆的独占槽位租约，绑定轮次、批号、槽位代次和有序节点集合。每批按策略限流，硬上限 16，只有当前租约可改槽。准备前先重试未确认的安全差异。宿主锁内只快照与核版本，核心单写执行器在锁外映射一次，返回携带租约的 PreparedProbeBatch。run_tracked 锁外执行，每节点一次真实请求，原样移交结果和租约。取消先作废身份，等阻塞任务退出或隔离旧槽再释放，禁止直接复用。
3. commit_batch 一次消费租约。先整批校验实例、版本、代次、轮、批、租约、节点唯一性和集合相等，避免先收进 Map 覆盖重复项。过期回传丢弃并记原因，不影响后继轮。当前批缺项、伪造、取消、任务异常或准备错误均中止所属轮，不能补作超时。重复的已消费回传无副作用。真实超时等确定失败计终态，指定出口 HTTP 204 才算成功。手动可更新健康和触发安全选路。禁止经 BufferedProber 回绕、重新映射或再次发探测。
4. 单写者按批更新健康和安全动作。自动轮逐个封存终态时的五成功中位数，跨批收齐才做一次最低延迟比较，保留 Degraded 单赢家资格和严格容差。连续两完整轮同一挑战者胜出才切换。ApplyPlan 为目标差异和一次性回执标识。执行器锁外执行必要的目标写入，禁止重建探测映射。confirm 只核对回执并发布已确认差异及轮末投票，不再提交样本。Progress 仅表示继续或完成。失败或取消保留安全重试，撤销未发布票，已成功的组不重复下发。新版本清理旧轮和失效重试。
5. gateway 的自动和手动入口均显式处理准备、运行、提交、确认与中止。自动周期返回 Result<(), ErrorCode>，service 消费错误、按固定码记录并按周期重试。手动操作只在确认完成后返回 Applied。失代映射 RevisionConflict，取消用 Cancelled，集合校验失败用 PreflightFailed，核心不可用用 CoreUnavailable，沿用既有错误映射。记录拒绝、晚到、去重、失败原因与耗时，不记录凭据、地址或原始错误。

## 3. 待签后经真实 gateway 联验

|场景|验收判据|
|---|---|
|2、17、33 节点，赢家 1，挑战者在首批或末批|从 service 定时入口调用真实 gateway，固定时钟与可计数的受控探测端。每完整轮映射及提交分别为 1、2、3 次，实际请求为 2、17、33 次，峰值 ≤16。末批前无择优票，轮末只比较一次，三轮 1→2→2。恰等容差不切。|
|混入手动、乱序、重复、迟到与失代|手动走真实命令入口，29 秒插入不推迟第 30 秒启动。共享槽无重叠，单列手动请求数，自动集合无缺漏。重复或跨版本回传无二次观察、网络请求、事件或票。|
|后批报错、取消、核心拒绝及恢复|复跑 §1 的 17 节点反例。首批应先剔除，取消不记失败，中断后另需连续两完整轮。确认失败向上传播，仅重试未确认差异，重试探测数为零。恢复第二胜才重入。|
|慢探测及停止|阻塞受控请求时快照可返回，手动请求可排队，停止有界。核对锁等待与持有、命令 P95/P99、取消至排空、剩余在途数及槽位复用时点，确认旧实例不回写。|

以上联合场景均待 fix2 获签后实测。以实际验收树和 SHA 重跑 Mac、Windows 门禁、真核和区间扫描，交 G 独立复核。
