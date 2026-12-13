---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（项目所有者在本会话确认）
---

# G 独立终审签署单

**签署决定为两项退修，一项通过。** 所有者指定本会话承担 G，确认型号与档位。三个提交作者为同一登记账号的 #audit 会话。本会话 #g-review 未参与三个提交的代码、测试或文档实现，独立读取 Git 对象、执行反例及审核。D 由 Antigravity 在 Windows/WSL 独立执行，E 由 WorkBuddy 做反例复核。签署限以下精确对象，不覆盖本次评审文档自身的独立验收。

## 基座和证据

Gitee origin/main 为 48ed4d081bc85d4fad689adf0be4d3f709cb5d55。以下三项均为它的直接子提交，远端已复核，未叠加。范围与认领一致。参见 [D 的逐版本平台详证](2026-12-13-pCryoxy-D段Win与Linux独立验证详证-zhn-tbxg2iah-win.md)、[E 的反例分析](../2026-12-13-pCryoxy-E段独立反例复核-zhn-tbxg2iah-win.md)、[F 的需求复核](2026-12-13-pCryoxy-F段全项目需求覆盖与架构交叉审核-gemini-cloud.md)。

|对象|Windows 原生统一门禁|WSL Linux 无界面分项|专项|
|---|---|---|---|
|48ed4d0|0，386 过|350 过|调度 26|
|2b6b635|0，386 过|350 过|卡检查 0|
|558b37a|0，387 过|351 过|调度 27|
|60d5e50|0，386 过|350 过|索引 2/2|

D 的 Windows 命令为 pwsh -NoProfile -File tools/check-all.ps1，候选各加 -GitRange 48ed4d0..<sha>，含 tsc、vite、生成、协议和区间 gitleaks，均 0，测试各忽略 37。WSL bash tools/check-all 四次均 1，首项缺前端本地依赖，缺 Linux Node/pnpm、protoc 和 gitleaks；拆跑在安全 0700 目录通过，均忽略 31。1777 祖先触发原有权限拒绝，不能放宽。真实核心、Linux ABI、部分存储账户、真机和完整交互未由此证明。G 未重复 D 的构建。

## PC-00c-audit　退修

对象 2b6b635111fb6dc8fa018852f0001d4607c9afb4，agent/codex/pc00c-audit。准予原作者只在 docs/01-需求总表.md、docs/02-任务卡总表.md、docs/audit.md、tools/check-cards.mjs 续修。

- 保留 v1.3、25 并 03、19a todo、21a done 及主卡 36+5 计数。当前脚本只读 02 与 audit，01 第 46–48 行 PC-21 仍为族号；未实现卡面所称需求版本和引用校验。依赖无环不足以证明 41 张身份正确。
- G 用 Node v24.22.3 读取该 SHA 三份文档和检查器，保持断言不变，用内存读入替代磁盘读取，逐案回到原始输入。原版通过。修改 01 的 v1.3 为 v1.0、PC-21 为 PC-999、02 的 PC-P1-04b 为 PC-P1-99，三项均错误通过。将 audit 的本卡前置改为自身或 PC-999，两项均正确拒绝。未修改工作树。
- 返修需校验当前版本字段、01–36 唯一覆盖、25 合并、族别名到已存在叶卡或直接叶卡、主卡身份集合与状态汇总、子卡去重和环。明确区分历史文字和生效表。同步 G 矩阵的 17 条、身份职责及 Linux/轮次边界。node tools/check-cards.mjs 在正确输入为 0，错误版本、漏号、重复、悬挂、同数换号、自环和错误摘要均非零，附可运行负测及统一门禁。新 SHA 重审。

## PC-09-fix1　退修

对象 558b37accdacd9f5a18f216c72037525176f281f，agent/codex/pc09-fix1。仅 crates/engine-scheduler/src/{health,scheduler}.rs 及内联测试。保留五成功滚动中位数、最近值、严格超过阈值、成员平局顺序、当前失效立即重选。否决以成功计数替代完整轮次与选中最优后再用 failures 否决。

G 在 Apple Silicon、rustc 1.100.0 上从对象读取 health.rs 的 NodeHealth/HealthTable、scheduler.rs:33–43、440–445、513–585 以及实际 NodeId 和组类型。保留决策函数体，最小容器只带健康表、赢家和候选表，替代无关的核心与错误依赖。rustc --edition=2024 从标准输入编译，隔离运行退出 0，断言复现以下错误行为。测试未调用网络、daemon 或全套调度服务。数值为节点编号。

|输入|实际|应有|
|---|---|---|
|赢家 1 为 120 ms，2 为 40 ms，容差 50 ms；比较一次、无样本重算、仅给 2 再补 40 ms|1、1、2|第三次仍为 1，第二完整自动轮未完成|
|1 为 120 ms，2 曾成功 20 ms，3 为 40 ms；两轮中 1、3 维持成功，2 各失败一次仍为 Degraded|1、1；清赢家再算选 2|两轮 1、2，重选仍为 2，单赢家资格统一|

scheduler.rs:353、360、407 附近把局部提交也送进 reconcile，host.rs:1605 用 probe_round_for 回灌，gateway.rs:310–329 按批提交。反例说明存在可达错误路径，不声称观察到真实网络误切。修订 E 的“不阻塞”意见。相同成员两次成功不足以证明相邻自动轮。

返修按正式设计 §3，补当前与候选分批、17/33 节点、恰 50 ms、优势消失、失败降级、三败两恢复、手动插入、取消及换代测试。cargo test --locked --offline -p engine-scheduler --lib，cargo clippy --locked --offline -p engine-scheduler --all-targets --no-deps -- -D warnings，另跑统一门禁和基座区间扫描。生产接线、槽位及结果提交在 fix2 验，不能用 fix2 承诺换取本 SHA 放行。

## PC-15a-perf1　通过，仅限健康批次索引

对象 60d5e50afa838354b187359e3d148775a651b08e，agent/codex/pc15a-perf1。范围仅 ui/src/state/{health-index,store}.ts 和 tests/contracts/health-index.test.mjs。无协议、锁、宿主或平台代码变化。Windows 原生 L-CI 与 node --test tests/contracts/health-index.test.mjs 已通过。按设计 §5 准予独立集成会话优先处理。未合入前维持 doing，不再修改本候选。

- 空输入返回，单项线扫，多项按 ID 首次位置建索引并保持事件顺序，跨批不复用位置。N 行 M 项，批量平均 O(N+M)，临时空间 O(N)。原测试覆盖一万行访问次数。上轮 G 枚举两组 0…120 三进制 ID 序列，14641 组与 findIndex 一致。
- 本轮 Node v24.22.3 --conditions=browser，Solid 1.9.19。git show 读取基线和候选 store.ts 的 node_health_batch 分支，加载候选原始函数，实际 createStore、reconcile、batch、createComputed，组刷新用计数替身。五组列表含空、单、重复、普通及千行，四次顺序/刷新状态，五组输入含空、缺失、单条、重复和逆序。100 批响应式快照轨迹全部一致，两版组刷新均 100 次。
- 单独微测不带观察者、DOM、IPC 或真实组刷新。ID 等距取样，健康及延迟交替变化。每个规格交替 B/C 顺序 14 组，去前三组，取剩余单批均值的中位数。下列为一次本机观察，不当作 CI 预算。

|行数/批量|每组次数|B 毫秒|C 毫秒|C/B|
|---|---|---|---|---|
|1000/1|20|0.0382|0.0382|0.999|
|1000/2|20|0.0746|0.1434|1.923|
|1000/16|20|0.5965|0.1477|0.248|
|1000/1000|1|37.6477|0.5040|0.013|
|100/100|3|0.4225|0.0525|0.124|

两项小批增加约 0.069 ms。现有 host.rs:1653–1670 发送全量健康投影，大列表全批受益，当前小批代价不阻断索引卡。15b-events 在改增量前须重新测稀疏批，按证据选择小批线扫或随列表版本复用索引，并保留断序、重排和覆盖测试。未证明真实帧耗时、IPC 降幅、内存或产品两倍。不得把此签署扩大到增量协议或整端性能。

## Mac 门禁及签署失效条件

三 SHA 相对基座均未改 secure-store。G 在 macOS 原生提取 48ed4d0 的 lib.rs:103–141，使用最小 Backend 依赖，rustc --edition=2024 --crate-type=lib --emit=metadata 返回 1，E0004 指向 &PlatformKind。独立空枚举按值匹配对照返回 0。仅证明根因及方案可行性，未实施修复或证明 Mac 全仓转绿。00b-mac1 按正式设计执行。

任何候选改写、冲突解决、范围扩大或新提交均不继承旧签名。集成前核 main、原提交、父链和文件差异。基座前移须验证组合树，提交变化交 G 重审。仅在核准的集成流程完成并核验远端后登记 done。本次不执行项目合并、推送或部署。
