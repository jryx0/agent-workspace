---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（项目所有者在本会话确认）
---

# G 独立复审 · 01–08 逐项裁定

2026-12-14，Mac，#g-review。沿用共享仓 dd9a583 的[正式设计](2026-12-14-pCryoxy-G正式设计裁定-hzh-mac-b.md)、[任务与所有权矩阵](2026-12-14-pCryoxy-G正式任务矩阵-hzh-mac-b.md)及[原三候选终审](2026-12-14-pCryoxy-G三候选终审-hzh-mac-b.md)。回执截至共享仓 e7d87d11e4282d85c94e4cf1191d1a168b073b27。序号按所有者下发的八份工作提示词。仅裁定本批增量，旧结论只在下述范围更新。没有新增可合入候选。

## 对象与证据边界

|序号及卡|实核对象|G 结论|下一责任人|
|---|---|---|---|
|01 PC-15a-perf1|60d5e50afa838354b187359e3d148775a651b08e|已合入，维持 done|不再派工|
|02 PC-00c-audit|b194ce47682e3a5a5fa824f667551e7f8bee6baa|原退修项通过，正式门禁待补|Antigravity 独立平台验证，#audit-repair 维护快照|
|03 PC-09-fix1|7a281f62b0f2e78284bc86c45ef25c9889b52738，仅本机|退修，两条反例，禁止单独合入|#audit-repair|
|04 PC-00b-mac1|d7402d24f253d5932ddb344f054700e1702146f9|原 E0004 已修，追加最小范围续修|#pc00b-mac1|
|05 PC-15b-perf1|[基线详证](2026-12-14-pCryoxy-PC15b-perf1基线提案详证-zhn-tbxg2iah-win.md)|方案有条件通过，未采样|WorkBuddy · DeepSeek V4.1 Flash 1017|
|06 PC-14a-ready|[接管详证](2026-12-14-pCryoxy-PC14a-ready生产路径图与事务提案详证-zhn-tbxg2iah-win.md)|退回补事务与回滚证据设计|WorkBuddy · GLM-5.3|
|07 PC-02-fix1|[契约详证](2026-12-14-pCryoxy-PC02-fix1契约生成方案详证-zhn-tbxg2iah-win.md)|技术方案通过，锁与执行权限另核|Antigravity 契约会话，独立会话复验|
|08 PC-08a-linux1|[Linux 提案](../2026-12-14-pCryoxy-PC08a-linux1认领与私有转换提案-workbuddy-zhn-tbxg2iah-win.md)|部分方向接受，补证重审，锁暂不批|WorkBuddy 实报 GLM-5.3，另由独立终端复核实物|

以 git ls-remote 核 Gitee。main 和 01 同头，01 直接父为冻结基座 48ed4d081bc85d4fad689adf0be4d3f709cb5d55。02 远端同表，父 2b6b635111fb6dc8fa018852f0001d4607c9afb4。03 远端仍为其父 558b37accdacd9f5a18f216c72037525176f281f，旧退修有效。04 远端同表，父为 01。05–08 未见对应远端实施分支，均按已交提案评估。G 仅在临时归档副本复跑专项与对照试验，未改项目跟踪文件。

02–04 的差异均在原白名单内。逐个从 48ed4d0 到候选做 git diff --check 与 gitleaks git 区间核验，退出 0，未命中。Rust 验证关闭自动安装，Cargo 使用 --locked --offline。以下区分 G 复跑、作者回执和未测项。合入须以实际验收树和 SHA 交付统一门禁成功记录，旧 Windows 结果不能跨版代签。

## 03 · 最高优先级，先修健康状态与核心成员不一致

[返修回执](../2026-12-14-pCryoxy-PC09最低延迟返修本地候选-hzh-mac-b.md)。G 复跑 cargo test -p engine-scheduler --lib，38/38 通过。原两条反例已闭合，单补挑战者不能投票，Degraded 保留成功窗口参与单赢家选优。五成功中位数、完整轮编号、手动与失代隔离方向保留。另做以下两组隔离对照，只扩测试夹具，未改生产逻辑。均为模拟核心，未运行真实 daemon 或真实节点。

### 阻断 1 · 后批失败让不健康节点留在轮询池

- 位置为 crates/engine-scheduler/src/scheduler.rs 的 observe、probe_nodes、finish_round、reconcile_groups，约 463–547、624–638 行。当前提前重算只照顾失去单赢家或尚无赢家。轮询成员在整轮完成时才同步。下一批准备报错使函数提前退出。
- 重现用仅一个 RoundRobin 组，17 个成员，默认并发 16，首轮全部成功，模拟核心持有 17 个成员。此后三个周期各推进 30 秒，第一批节点 1 超时，其余成功。只让第二批 [17] 的 replace_probe_nodes 返回 Unavailable。三次观察依次为 Degraded、Degraded、Unhealthy，但每次核心成员表都仍含节点 1。最终排除断言失败，退出 101。撤去第二批故障后三次均已排除，退出 0。
- 同卡只改 crates/engine-scheduler/src/{health,scheduler}.rs 及内联测试。轮询资格失效在进入下一批前同步，不能依赖整轮计票。覆盖后批失败、取消、晚到、恢复及下发失败。下发失败须上报并保留可重试差异，不能把未生效的表当作已同步。不得给中断轮补票，避免每个结果全表扫描。补回归先红后绿。

### 阻断 2 · daemon 自动批次不能触发正常择优

- 调用链从 crates/daemon-server/src/service.rs:522 到 gateway.rs:310–329，逐批调用 complete_probe_batch 并忽略返回。crates/runtime-host/src/host.rs:1573–1607 安装缓冲后调用 probe_round_for，布尔参数只控制事件。scheduler.rs:424–440 没有自动轮身份，645–675 在当前赢家仍可用且无完整轮证据时保持原赢家。另一条 host.rs:1474 的 probe_tick 走 probe_round，不能替 daemon 作证。
- 对照沿用 latency_fixture，初始节点 1，RTT 固定 120/40 ms，容差 50 ms，每周期前进 30 秒。完整 probe_round 三轮为 1→2→2。按宿主提交形态每轮对 [1,2] 调一次 probe_round_for，得到 1→1→1，期望切换的断言失败，退出 101。此试验证实接口差异，生产影响由调用链相互印证。手动入口本身拒绝投票正确，禁止靠将每批当完整轮修补。
- 按正式设计 §3，fix1 保留原生产路径，新增内核经验证后随 fix2 接入。若无法安全分开，先报最小接口和联合验收方案，未另签不得单独切换生产调用。fix1 先交纯内核修订及接口提案，禁越界动宿主。fix2 仍按原依赖，不能凭本记录抢先认领。设计需明确自动轮冻结集合、手动不挪期限、共享租约、锁外运行、一次提交、失败或取消中止、轮末唯一比较及错误传播。联合实测经真实 gateway 入口覆盖 2/17/33 节点、混入手动、换代、取消和重复回传，核实没有二次探测。禁止推旧版充当返修通过。

## 04 · 仅追加 Vault::reopen 的目标条件处理

[编译回执](../2026-12-14-pCryoxy-PC00bMac编译基线修复待复审-hzh-mac-b.md)。Platform::backend 的五行改动保留，支持目标分支无变化。作者报告 Mac 当前包 check 与排除桌面应用的工作区检查均 0，统一门禁 101。G 复跑 secure-store 测试 4/4，严格 Clippy 带 --all-targets --all-features --no-deps -- -D warnings，Mac 退出 101，在 crates/secure-store/src/lib.rs:189–190 见不可达定义及 version、backend 未使用，属于父版已有后继问题。相同严格检查加 --target，x86_64-pc-windows-msvc、x86_64-unknown-linux-gnu、aarch64-linux-android、x86_64-linux-android 均 0。交叉检查未覆盖原生运行。

G 设计增量仅扩同一文件的 Vault::reopen，在无支持后端目标按值穷尽并处理参数，保留公开签名和受支持目标行为。禁止伪后端、panic、unsafe、压制 lint、新依赖或扩大 cfg 范围。续交新 SHA，复跑 check、测试、fmt、严格 Clippy、四目标、sh tools/check-all，遇下一处越界错误单列。Antigravity 验新 SHA 的 Windows 原生回归和正式平台门禁。Mac 仍为开发检查环境。

## 02 · 文档与检查器返修通过，等待正式平台

[审计回执](../2026-12-14-pCryoxy-PC00c审计返修待重审-hzh-mac-b.md)。G 独立对照需求验收索引及矩阵，36 编号、25 并 03、41 主卡、17 整改、132 条直接依赖以及可写范围相符。主卡 P0 为 23 done、13 todo，P1 五张 todo。复跑 node tools/check-cards.mjs --self-test 通过 26 项。另以独立进程分别变异为 v1.0、PC-999、PC-P1-99，均退出 1。核对与 60d5e50 的组合树 b0bca04863bff5624faa940048469b7aac5a0374，两个方向的差异恰为另卡的文件，复跑负测 26 项和健康索引 2/2 通过。此树无合入效力。

- 非阻断限制。将 REQ-33 的 PC-21b 改成合法但无关的 PC-00 仍退出 0。当前脚本检查引用存在性，不能判断责任语义。当前表逐项对齐，后续变更继续与批准矩阵比对，无需为本次通过复制第二套需求表。
- 文件记录当时 1 done、2 doing、14 todo。此后 04–08 认领，03 由所有者指定 #audit-repair 接续。以共享记忆最新状态为准，17 整改现为 1 done、7 doing、9 todo。若发布时刷新表，由原责任人标明快照时间和接续人，变更 SHA 后按新树重验。
- 由独立 Windows 会话验该候选的 pwsh -NoProfile -File tools/check-all.ps1 -GitRange 48ed4d0..b194ce4 及 node tools/check-cards.mjs --self-test。作者报告 Mac 全门禁 101，停在旧 secure-store。主干已前移，不能从当前 main 直接快进此候选。先核组合树与最终区间，再交 G 签署。不要复用 01 的授权。

## 01 · 维持结卡

[集成回执](../2026-12-14-pCryoxy-PC15a-perf1健康索引集成完成-hzh-mac-b.md)与远端一致。48ed4d0 至 60d5e50 仅修改 ui/src/state/{health-index,store}.ts 与 tests/contracts/health-index.test.mjs。专项复核 2/2。既有等价与轨迹证据仅覆盖索引语义及读取次数。小批开销交 PC-15b-events。此次一次性主干授权已用毕。

## 06 · Windows 接管方案退回补正

认可先准备监听、再接管、最后确认和清理的顺序。原提案 W1–W8 作底稿，下列缺口补齐前不放行实施。

1. 60d5e50 的 crates/runtime-host/src/host.rs:4993 在 :1970 的 relay 同步前写代理，:1268 的失败标志不能保证恢复，relay.rs:1031 可能先撤旧监听。换端口正常路径写值在 host.rs:4666–4680，:4788 一带属回滚。纳入 :3723 附近的备份导入路径及启停、切模式、重启恢复，暂不做模块拆分。
2. :4628 先落 transition，:4635 已停旧核心。保留监听句柄无法保证旧链还能转发。按入口可并存、同端口复用、必须停旧重建三种情形列出资源所有者和时限。可并存时在新链提交前用旧链完成真实受控请求。不可并存时撤就绪，明确失败后的回建顺序、时限、重验和安全拒绝条件，禁止宣称全程无中断。需要第二套核心或改跨层接口时先报方案。
3. 每个必需入口验证 SOCKS5 或 HTTP 协议握手以及经目标核心到受控回环的响应，防止仅端口可连或误连旧核心。LocalProxy 同样不能在必需绑定失败时发布 Ready。先持久化恢复依据，写前再核用户、会话、原值和代次，写后读回，确认态指针成功才发布 Ready，随后释放旧资源。外部改值或归属不明停止覆盖，分别记录接管前、写后、确认写盘失败及回滚本身失败的最终状态。
4. O-1 裁定桌面单实例的会话和操作代次在内存校验。保留现有 proxy_recovery、proxy_transition 的旧新端口及 persistence.rs:336 的约束。重启不能拿丢失的内存代次当作归属证明，证据不足停止自动恢复并报告。跨会话留 PC-10，若确需改持久化格式先会签。
5. 仍限 host.rs、relay.rs、system_proxy.rs、recovery.rs 与内联测试。补每步故障、部分绑定、外部抢改、回滚失败、重开后的读取及资源清理断言。只许模拟代理和本地夹具，不写真实系统代理。

## 08 · Linux 私有转换与核心校验

回执列明实际 GLM-5.3，原指派 GLM-5.2。作者称项目仓零改动，同时报告从官方 Release 下载到工具缓存、WSL 临时写入及执行。应明确区分这些操作与离线只读核对，补说明既有授权和来源。此处未确认相关操作许可，不追认下载或额外执行权限。G 未在 Mac 获取或执行该二进制。

|提案|裁定与进入下一步的条件|
|---|---|
|B1 可执行文件锁|保持待批。现有 contracts/core-lock.json 仅核定 linux/x86_64 的 Xray-linux-64.zip，16,754,078 B，SHA-256 为 b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82。作者报告解压成员 xray 为 35,434,620 B，e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d。独立终端从已核 ZIP 离线复算成员、目标和版本，交锁负责人或所有者核准后方可写入。|
|B2 匿名管道|有条件接受仅用于转换的私有 stdout。提案一处称提示后接字节，另一处称提示只进 stderr。用无敏感固定输入分流记录长度、摘要、退出码和期望标签，和可验证的文件输出对照。拒绝空流、截断、超限、语义不符及非零退出。不能靠删前缀凑出可解析结果。|
|B3 父进程退出|不批当前 pre_exec 和 unsafe。Linux 的父死亡信号关联创建子进程的线程，创建线程退出可能提前终止核心，登记前父已死亡也可能漏信号。需交创建线程寿命、启动竞态、父崩溃及无残留的验证方案。见 [Linux PR_SET_PDEATHSIG](https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html)。|
|B4 依赖|不批 cfg(unix) 全域 libc。已有传递依赖仍涉及清单、依赖边及锁，超出本卡。若确需新增，另报 Linux 最小目标、原因、替代方案、清单及锁差异给基线负责人或所有者。|
|B5 执行已验证文件|保留持有已验句柄并从 /proc/self/fd/N 启动的方向。需证明句柄生命周期、路径替换、原文件就地改写、proc 不可用及失败拒绝。仅持有句柄无法防止原文件内容变化。不得回退到未经验证路径。提案中的 Command::Fd 须先证实可用。|

关键补件如下。

- crates/plugin-xray/src/supervisor.rs:180–202 在返回前同步写 stdin，并忽略写错误。:213 的 wait_success 只轮询退出。新方案须并发写入后关闭 stdin 和有界读取 stdout，从启动到 I/O、退出共用一个截止，处理阻塞、早退、提前 EOF、超 256 MiB、终止回收及工作线程退出。转换数据按敏感内容清零，不留原始配置或输出。参见 [Rust Stdio 管道说明](https://doc.rust-lang.org/std/process/struct.Stdio.html)。
- rpc.rs:90 的 ConvertedConfig::parse 可接受空输入并跳过未识别字段。解析成功不能独自证明数据纯净，须核验本次配置应有的出站、标签、路由语义。参见 [Protobuf 未知字段](https://protobuf.dev/programming-guides/proto3/#unknowns)。
- L1-R6 的 HOT_CONVERSION 位于 crates/plugin-xray/src/capabilities.rs:32、45，原白名单不含该文件。它只控制对外列出的三项能力。G 接受把该文件中对应常量、说明和能力断言列为下一版提案的最小增补，待修订确认后方可实施。只有已验证 Linux x86_64 的转换、真实 gRPC 控制、热更新、故障重放全部有证据才可声明能力。不得在 lib.rs 再造一份能力表，勿扩到其他 Unix 或 Android。
- 保持原项目锁、清单和旧工作树不动。WSL 探索不覆盖真实 Linux 完整门禁、19a-R2 宿主就绪或 19a systemd 双形态实转。保留真核、并发转换、超限、泄漏、崩溃和替换用例，标明哪些需显式启用。

## 05 · 基线方法有条件通过

- A 采用同版官方 Xray。Windows 资产锁的 ZIP 16,697,596 B、xray.exe 34,864,640 B 及摘要与提案相符，实跑版本来自作者。B 固定 48ed4d0，60d5e50 仅另列现主干对照，纠正“已合入即属 B”。C 留给可归因的单项优化，当前转发 C 未测。UI 索引可单列与父版配对测试，不能推断转发或整端提升。
- 限 tests/perf/baseline/**。先交等价的启动、配置、入口协议、受控目标与结果校验方案，证明请求确经被测路径，剔除直连假成功。固定同机同档、核心摘要、节点集合、日志、预热、随机种子和负载模型。分列 TCP、UDP、长短流、故障及恢复，记录所测进程范围与不可观测指标。WorkBuddy 仅用登记端口段并先查占用。
- 两组按 AB/BA 交替，三组轮换起始顺序。成功 CPS 按固定测量秒数及完成数计算，超时、失败、取消各列并保留总分母，吞吐按有效载荷计。注入 10% 失败能保证成功率变化，要求 CPS 同比例下降还需固定到达率和时间。逐请求算阶段差后取 P50/P95/P99，报样本数和离散度。先校验顺序偏置、固定延迟和失败注入。
- 所有者此次只放行提案。进入实施后先做 S1 本地自检，1–10 节点、1–4 并发、至多 60 秒。S2 预约独占窗口，100 节点 × 16 并发，预热 30 秒，至少五组各 60 秒，冷启 30 次另列。S3 为 10/100/500/1000 × 1/16/64/256，先定总时长和资源上限。S4 外部或大流量需单独授权。未确认任何性能增益、预算或两倍目标。

## 07 · 契约技术方案通过

G 从 public_dto.rs 与 contract.ts 独立提取并比对，55 项名字唯一，强制 revision 为 24 对 21，漏 logging_settings_set、logs_cleanup、logs_export。查询 20 对 17，漏 logging_settings_get、logs_query、logs_stats。无额外项，交集为空。其余 11 项允许省略 revision，有值仍受合法十进制 u64 约束。client.ts:104 及 mock/driver.ts:737–743 均消费上述属性。

- D1 以 60d5e50 为当前起点，开工前重核远端及差异。D2 同意 crates/plugin-sdk/examples/generate_types.rs 由 Command::ALL 和 Rust 方法生成只读 COMMANDS、COMMAND_METADATA 与 CommandMetadata。ui/src/api/contract.ts 从 ./generated.ts 派生两集合。保留原导出与 wire。
- D3 同意 tools/update-ts-lock.mjs 仅对 proto.lock 的 typescript.files 既有三个路径做确定性更新和 --check。public_dto.rs 不变，实际只应变动另外两个摘要。禁止改其余字节、协议、依赖或手工改生成物。锁负责人或所有者核准后再写。离线安装须在获准实施树内按 BUILD 复用项目依赖，安装前 tools-scan.sh --check，禁止下载和用户级安装。此审查未代发安装授权。
- D4 本卡保留 decimal() 行为，u64 上界差异单列后续。tests/contracts/command-flags.test.mjs 须有独立 Rust 对照，不能只比较两个同源派生表。逐项核全集、两属性、11 项可选值、真实客户端封包、Mock 拒绝、写冲突与确认失败。跑生成 --check、锁 --check、check-proto、专项、二次生成零漂移和目标全门禁。日志业务成功路径留 PC-21b。

## 接力及权限

1. 02 的独立 Windows 验证、03 的调度器返修、04 的同文件续修可并行。03 由 #audit-repair 续办，若 02 需编辑快照则同一实施人串行。授权不足时只回传本地证据，不代推 03。
2. 05 和 07 在所有者确认实施范围及相应锁批准后可独立推进。06 和 08 先补提案。按正式矩阵串行占用 host.rs 和 plugin-xray/src/lib.rs，勿同 PC-09-fix2 重叠。受控性能采样时测试机不并发构建。保持原认领，复审不产生新认领。
3. 人类待定事项为返修后单分支推送范围、05/07 从提案转实施的权限和测试窗口、需要时的契约或锁会签。06/08 补证前不申请真实代理、额外依赖、unsafe、锁写入或服务权限。所有候选的主干写入另行授权。不得复活旧轮、部署或代签。
