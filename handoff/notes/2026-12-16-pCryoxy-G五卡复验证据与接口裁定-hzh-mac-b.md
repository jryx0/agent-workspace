---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按所有者会话标注）
---

# 五卡复验证据与接口裁定

截至 2026-12-16。核对共享仓 8146e47..e04c86842dfd419dc36043752c6bbed0de24229b 中的新增登记和定向交接，沿用[02 的终审范围](2026-12-14-pCryoxy-G返修五项裁定与对照试验-hzh-mac-b.md)、[03 的第一层签署](2026-12-14-pCryoxy-G复核调度接力与平台返修-hzh-mac-b.md)及[04、06、08 上轮裁定](2026-12-15-pCryoxy-G平台返修逐项裁定-hzh-mac-b.md)。项目 Gitee main 两次均为 60d5e50afa838354b187359e3d148775a651b08e，GitHub main 为 48ed4d081bc85d4fad689adf0be4d3f709cb5d55。两端 08 分支相同。未以协同远端的旧主干替代集成基座。

## 02、04、03 · 签署与实际组合

下表中的树是 Git 内容树。G 将预览结果写入临时对象目录，按实际路径、模式和对象核验，未在项目仓创建合并提交。Mac arm64、Rust 1.100.0、Node 24.22.3，Cargo 采用 --locked --offline，RUSTUP_AUTO_INSTALL=0。组合专项仅证明所列检查。

| 范围 | Git 树 | 本次核验 |
|---|---|---|
| 02 与现主干 | b0bca04863bff5624faa940048469b7aac5a0374 | 与原签署完全一致 |
| 04 候选 | ca29ce879c32b16335f17cc7ca8edf9c84d16c40 | 现主干为祖先，仅 secure-store 的一个文件 |
| 02、04 与现主干 | e33acbcd9775b043c49d5d4e2b1d232da84b1a9c | 核对 338 项。审计 58 节点无环，变异负测 26/26，健康索引 2/2，secure-store 4/4 |
| 03 内核与现主干 | 11e79e8e84ce5652ac23c5ee0d8d79d24bfb04ff | 与上轮预览完全一致 |
| 02、04、03 内核与现主干 | 9177541807045a84d2c40c417d4adea13db75005 | 在双卡树加入调度器两个文件，engine-scheduler --lib 55/55，调度器与存储包严格 Clippy 通过。未含 fix2 |

### 02 · PC-00c-audit 维持终审通过

Gitee agent/codex/pc00c-audit 仍为 b194ce47682e3a5a5fa824f667551e7f8bee6baa，和主干的合并基座为 48ed4d0。未发现后续集成或结卡回执。原 [Windows 独立验证](../2026-12-14-pCryoxy-PC00c-Windows门禁复验-zhn-tbxg2iah-win.md)覆盖候选及 b0bca04 组合，两次七步均通过。优先由独立集成人在获得所有者主干授权后保留双亲，第一父 60d5e50，第二父 b194ce4，核对完整树 b0bca04。直接将主干指向候选会丢失 01 的健康索引改动。推后核验再结卡。

### 04 · PC-00b-mac1 本卡终审通过，限定开发机编译修复

Gitee agent/codex/pc00b-mac1 为 1ff40abd8f21282abe992c44aac359c54a1b5ece，父 d7402d24f253d5932ddb344f054700e1702146f9。相对 60d5e50 仅 crates/secure-store/src/lib.rs，+27/-8。G 逐段比对 Platform::backend 与 Vault::reopen，支持平台的匹配表达式和去缩进的处理语句一致，两处以外字节完全相同。linux.rs、linux_tests.rs 未变。git diff --check 与 gitleaks 60d5e50..1ff40ab 通过，两提交零命中。

[Antigravity 独立回执](../2026-12-15-pCryoxy-PC00b-mac1平台独立复验-zhn-tbxg2iah-win.md)与实际 SHA、父及文件范围一致。Windows 原生 secure-store 21 过、5 忽略，统一门禁 7/7，Rust 386 过、0 败、37 忽略。Windows 宿主交叉检查 Linux x64 与 Android arm64、x64 均通过，后两者库 release 构建通过。WSL2 的严格 Clippy 和 build-linux 返回 0。以上为独立平台回执，G 未在 Mac 重跑这些平台，也未签 Android 设备运行或 Linux 整端交付。

**保留失败记录。** WSL2 的 cargo test -p secure-store 返回 101，4 过、3 败、3 忽略。首错 linux_tests.rs:15 为 Fixture::new 中 Linux::initialize 返回 PermissionDenied。:29、155、179 三项均先进入这一夹具。linux.rs:41–53、69–110 还检查每级祖先和末级目录，不能据首错断定必然只是末级 0700。回执将其归因于 /mnt/c，符合 [WSL 挂载权限差异](https://learn.microsoft.com/en-us/windows/wsl/file-permissions) 的可能情形，仍缺逐级权限记录和对照。原卡要求 Linux 编译、Windows 原生回归和 Android 编译，本次已满足。该首错位于本卡未改动的初始化路径，不据此要求 04 扩修。Mac 全工作区此前的 runtime-host 严格 Clippy 101 继续单列。

**给独立平台终端的最小复跑。** 维持同一源码树和同一候选，取 cargo test --locked --offline -p secure-store --no-run --message-format=json 给出的测试可执行文件路径。以同一非 root 身份从原挂载工作目录和已有的 Linux 原生私有工作目录分别执行同一测试二进制，过滤 linux_tests::linux_real_。核对各级权限、文件系统及三项退出结果。用例使用 current_dir()，单改 CARGO_TARGET_DIR 或 TMPDIR 无法改变夹具根目录。无需复制 WSL 工程、放松校验或修改挂载。若合规目录仍失败，在 60d5e50 做同条件对照，若出现候选独有回归则撤回本卡集成放行。

**集成顺序。** 04 单卡在当前主干可快进。建议先按 02 原签署合入，再把 04 与实际新主干核对，目标树 e33acbc。02、04 各自的原生通过记录没有覆盖二者合成树。若按此顺序，独立集成时核 02 实际双亲与树、04 原 SHA，在合成树补统一门禁。已变化的基座不可沿用先前的快进推断。以上均未授予主干写权。

### 03 · PC-09-fix1 冻结内核，尚未交付远端

新增 b971a76 是原作者接收签署的登记。本机 agent/codex/pc09-fix1 仍为 e73dc5a0f3f88e43b1fd29a2527a7f146848d1e1，Gitee 同名分支仍为 558b37accdacd9f5a18f216c72037525176f281f。本机领先 3 次提交，祖先关系及 diff --check 均通过。只涉及 engine-scheduler/src/{health,scheduler}.rs。没有新增返修项。表中组合实验不替代生产自动轮联验。

所有者允许后，由原实施 #audit-repair 仅快进该分支并核对完整 SHA，随后才可登记 PC-09-fix2。第一层保持冻结。生产入口、按轮分批、取消重试、Windows 和真核联验仍由 fix2 承接。与 06 就 host.rs 串行，第一层不单独合入。

## 06 · PC-14a-ready 采纳部分设计并裁定接口，尚未放行实施

[WorkBuddy v5](../2026-12-15-pCryoxy-PC14a-ready返修件v5-接口差异与反例-zhn-tbxg2iah-win.md) 为 50b4995，登记 45a7f90，未见实施分支。接受实际监听任务和目标核验、SOCKS 认证后中止、HTTP 无法证明无外发则拒绝、内部失败映射现有错误码、排队期计入截止。无需新增 SchedulerCore 查询。core()/core_mut() 属于 Scheduler。以下裁定纠正 v5 与 60d5e50 的差异。

### 锁外停止采用 §3 方案①，保留单写与取消确认

- 允许在设计矩阵中将 crates/tauri-app/src/lib.rs 限定加入 06，范围仅限独立桌面模式的停止通知、初始化接线和测试。原 crates/runtime-host/src/{host,relay,system_proxy,recovery}.rs 及内联测试边界保留。使用现有 tokio sync 能力，禁止扩展命令契约、依赖、客户端模式或守护进程。PC-18b-lock 仍负责通用锁调整。两个任务串行接续，06 不代做整卡锁重构。
- tauri-app/src/lib.rs:215–217 持锁等 dispatch，:536–537 退出时等同一锁。采用锁外可唤醒的停止信号，包含目标代次、到达时刻、最早绝对截止和完成确认。由事务持有者执行清理，不允许第二条路径并发写代理。单布尔值可能串代，单纯取消排队等待也无法停止当前事务。覆盖 :79–92 托盘路径与 :313 RuntimeSet 入口。托盘切换须按实际动作处理。无效、冲突、已处理的请求不得提前取消当前代。退出请求与普通命令分别验证。
- 被阻塞阶段必须能收到通知，所有持久化、写代理、发布 Ready 的边界检查代次并拒绝晚到结果。运行中的阻塞任务仍须有明确归属和回收。S3 保留 30 秒总预算，主路径最迟在第 25 秒结束，最后 5 秒专供回滚或安全保全。5/20 秒是配置值。plugin-xray/src/lib.rs:860–891 在校验和拉起后重新计控制就绪等待，:1101 的 stop 直接释放实例，不能把 5 秒 RPC 当作既有 stop 上限。v5 用最后 5 秒做正常确认会耗尽回滚预留。停止取重叠截止中最早者。等待 25 秒已超过 8 秒停机上限，W22 必须判失败。W22 还需覆盖取消发生在阻塞和提交临界点、超时零迟到写入及旧代信号不误伤新代。

### 不能仅把旧端口加入期望集

- relay.rs:967–974 按外部端口复用内部端口。:1057–1076 还要匹配实际地址、内部端口和任务状态。:1201–1224 接收后直接向该内部地址转发。若只把旧端口加入集合，同端口重建时旧任务也会把普通请求交给刚占用同一内部端口的未验证新核心。即使外部端口未变，改变监听地址也可触发撤销。
- 过渡期间保持旧绑定，明确区分已验证旧链、只允许受控验证、已提交新链。旧链失效即拒绝普通流量，防止排队连接在换代后错误放行。无法保留就先按所有权恢复用户原值并读回，失败则停止破坏性动作。测试在新核已启动而验证尚未完成时发送普通回环请求，要求未确认新核的普通请求数为零。补同端口换认证、地址变化、旧核在切换中退出三例。生产验证不得给业务新增直连路径，HTTP 2xx 回显只用于受控端到端夹具。测试同时覆盖系统代理主端口的三种用途。

### 冷启动和崩溃恢复以持久化证据为准

- v5 §4 漏写代理前持久化原值、确认指针后才发布 Ready 的步骤。host.rs:4975–5008 现状为先 Starting 再 start，写代理后才在内存保存原值，:5004 已置 Ready，:5007 才写指针。:5010 并非就绪发布点。候选监听必须由现有资源持有者绑定后再核验，消除 Starting 必须先有 guards 而 guards 又依赖先绑定的循环。确认入口、恢复依据持久化成功、再核当前所有权、写入并读回、确认指针、放行普通流量并发布就绪，逐步注入失败。
- host.rs:4608–4635 保存过渡端口，:4664–4687 可先改代理再提交新配置。此刻中断，注册表可能是 new，磁盘仍只有旧配置。persistence.rs:120–158 的 schema_version 仅表示格式，transition 只有两个端口。内存代次在重启后也无法作证。持久状态须核 config_revision、snapshot、vault_version、实际配置与恢复依据。禁止凭注册表选新链。windows.rs:38 既有 recover_proxy 走 host.rs:1757–1765 的原值恢复，优先保留该语义。仍属本实例时安全恢复并读回，外部改值不覆盖，未知则保全依据并报告。后续只允许从一致的已提交配置重新验证启动。
- 运行中回滚与最终停止分开。W24、W25 沿用。host.rs:1293–1298、5025–5043 的停核与恢复顺序及 :4926–4929 的复合重启都须纳入故障验证。

**原 06 会话下一步** 仅补上述冷启、同端口隔离、提交中断、阻塞停机的最短时序与观测断言，指出现有接口可证明的界限。若底层阻塞无法取消，单列需要的最小接口和责任人。无须再提交整份 W1–W25。本裁定不代替所有者的转实施许可，禁止写真实代理。

## 08 · PC-08a-linux1 三轮候选退修，按阻断顺序处理

[三轮回执](../2026-12-15-pCryoxy-PC08a-linux1三轮返修回执-workbuddy-zhn-tbxg2iah-win.md)对应 Gitee 和 GitHub 的 agent/workbuddy/pc08a-linux1，均为 1148e8c510ff0b25f71b340c175eeb330e85b4cc，父 2d823a2b65590d2bc0d2a73c60c0af6944dd41d2，树 12b70989fbc12eef4a019f9c16a4efef62525375。相对父版 +973/-93，相对 60d5e50 +2213/-27。仅 crates/plugin-xray/src/{supervisor,capabilities}.rs 和 tests/linux_core.rs，未改锁、清单或 lib.rs。回执中“未新增公共接口”和“已证明不可写”均不成立。

### 独立检查

原始归档运行 cargo fmt --all -- --check 返回 0，cargo test --locked --offline -p plugin-xray --lib 在 Mac 为 71 过、0 败、6 忽略。cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target TARGET -- -D warnings 在 Linux x86_64 GNU、Windows x64 MSVC、Android arm64 和 x64、Mac arm64 五目标均返回 0。git diff --check 与 gitleaks git --log-opts=60d5e50..1148e8c --no-banner --redact . 均返回 0，三提交零命中。作者另报 WSL --lib 为 86 过、6 忽略。

G 另用临时归档抽取快照、run_conversion、计数器、读写辅助和路由解码原函数，仅适配平台条件与模块路径。以下均为 Mac 机制对照，未执行 Linux 二进制、未使用真实核心、未注入待批钉值。

| 试验 | 结果 |
|---|---|
| 合成文件，umask 022 | 快照权限 0500，原先缺执行位已修。Linux 通过 fd 执行 /bin/true 仅有作者回执 |
| 独立按锁定协议手工编码字段 1、8、9 | 分别读出 sys/reject、user-socks、tls。确认字段修正。作者的线格式用例实际使用第二份 prost 镜像 |
| 正常写入和 4 MiB 输入被提前关闭 | 正常转换成功，断管返回 InvalidConfig |
| 连续 3 次超时，每次 100 ms，后代持管 1.5 秒 | 初始 0，最后一次超时后 80 ms 仍有 3 个在途线程，按现有测试谓词不会等待，持管者自然退出后回到 0 |

### 1. 撤回新增公开接口，重定快照完整性方案

- src/lib.rs:4、9 导出两个模块。supervisor.rs:431–435 的 held_descriptor_for_test 在 Linux x64 正常库中是 pub，未受 cfg(test) 限制。[doc(hidden)](https://doc.rust-lang.org/rustdoc/write-documentation/the-doc-attribute.html#hidden) 只控制文档。capabilities.rs:68–100 的 HotConversionGate、hot_conversion_gate、open 同样公开。G 以候选非测试库的 Linux rmeta 编译独立消费方，rustc --target x86_64-unknown-linux-gnu --crate-type=lib --emit=metadata 成功引用上述四项。把需要内部句柄的受控测试放回模块内，门禁细节限制在包内，保持既有对外 API。
- supervisor.rs:255–276 正确创建 0700 目录与 0600 文件，:313 关闭写端，:319 仍用文件名改权限，:324 按名重开，:331 才删除目录项。回执声称关闭写端至改权限期间已经匿名，与实际顺序矛盾。权限位不证明同一属主不可再变更权限，也未证明不存在其他存量写端。:1487–1494 的 status() 等结束后才复查写权限，并未覆盖执行中。参见 [Linux 权限变更](https://man7.org/linux/man-pages/man2/chmod.2.html) 与[文件封印和校验时序](https://man7.org/linux/man-pages/man2/memfd_create.2.html)。
- 保留类型化拒绝、完整摘要和原路径隔离。B5 仍要求最终执行对象可验证不可变，无法证明则拒绝。先交一种可核验的方案及最低授权清单，别再以 chmod 或再次计算摘要代替证明。若需引入支持内核封印的安全封装，必须在锁负责人或所有者批准依赖及文件范围后进行，本轮不授权 unsafe 或新增依赖。

### 2. 准入上限有效，回收和时限尚未闭合

- :750–759 已将计时移到复核前，:869–881 有 64 个工作线程名额的原子准入和进程创建失败退还。:897–918 仍用两次 thread::spawn，计数守卫在线程内部建立。创建线程失败时可能 panic，已占名额和已启动进程缺少对应清理。参见 [Rust 线程创建失败](https://doc.rust-lang.org/std/thread/fn.spawn.html#panics) 和 [Child 生命周期](https://doc.rust-lang.org/std/process/struct.Child.html)。需覆盖第一、第二线程创建失败及名额退还。
- :927–932 忽略 kill 结果并同步 wait，没有覆盖失败后的剩余截止。持管线程仍依赖管道最终关闭。64 的上限只约束总数，长期持管时可用名额持续下降。给出可结束阻塞 I/O 的受控清理、终止及归属证据，要求重复超时后在可说明的时限内恢复基线并能再接收请求。
- :1994–2005 在所有调用已返回之后才读取 residue，随后比较当前数是否大于刚读的残留量，还丢弃 join 结果。G 复现剩余 3 个时该条件为假。改用请求开始前的基线，核每次返回及线程退出，并覆盖延迟释放和持续持管两组。不得以故意剩余两个线程作为回收成功。

### 3. 真核夹具和能力声明

- linux_core.rs:133–140 的预算为自然耗时除以 4，且必须至少 50 ms。因此对照耗时至少要 200 ms。按作者给出的 60–90 ms 样本只得到 15–22.5 ms，断言先失败。未证明实际进入转换，预检查耗尽也可能报 Unavailable。用可控机制测试硬截止，真核报告实测并区分预检查、启动与运行。
- :516–550 已有成功对照并关闭 stdin。:527–543 仍自行拼命令，未复用生产 command 的复核和环境处理。:545 写入、:559 首读均无截止，:586 才启动 5 秒等待。提前出错的清理、产物首段证据和退出原因仍不足。回执称本轮未跑批准真核，所述 EPIPE 现象不能算本树验收。
- 接受无钉时关闭和三态函数。supervisor.rs:103、396 仅凭一次摘要校验就把全进程标志永久置真，早于真实执行、控制或转换成功。不得把曾经校验过文件等同于当前实例已具备热转换能力。未能区分时保留关闭。contracts/core-lock.json 仍无 Linux executable。tests/linux_core.rs 共 7 项，其中 6 项 ignore、1 项线格式常规测试。--tests --no-run 只编译。按实际清单更正回执中仍有的“8 项”。
- 原 08 会话先提交 B5 可行边界和回收证明方案，再按获准范围定点修正。B1 独立实物核准、同树原生 Linux 全门禁和六项显式真核用例、控制更新重放及 Windows 回归仍待补。不得临时注入锁值或另建 WSL 工程副本。

## 审核边界

本轮修改范围仅为共享仓审核记录及项目记忆。五卡认领不变，均未新增主干授权或结卡。未改产品工作树、全局规范、代理或核心锁，未推送项目分支、安装依赖或部署。
