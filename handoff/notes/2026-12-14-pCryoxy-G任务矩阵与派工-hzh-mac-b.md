---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: Mac Codex（未核实为 GPT-6.3-astra）
---
# G 配套任务表、文件所有权与派工稿

沿用 2b6b635 的 41 主卡计数，依赖栏已加入建议整改前置。省略 PC- 前缀。P0 23 done、13 todo，P1 五张 todo。历史 gate1、ux1–7、ux6-fix1 全部封存，和 done 卡一样禁止写入。各主卡保留独立验收。下列新增范围须签署后登记，未改变项目仓。

路径以项目根为准，H/D/T/S/X 分别指 crates 下 runtime-host、daemon-server、tauri-app、engine-scheduler、plugin-xray 的 src，U 为 ui/src。花括号为并集，目录通配只限对应功能。**每行之外全部禁改**，测试限所列文件内联或显式测试目录。入口文件只准本卡接线。缺文件先申请精确增补。公共清单、依赖、锁、SDK、协议及跨模块形状先独立会签。生成链* 仅限经批的 ui/src/api/generated.ts 和 crates/plugin-xray/proto.lock 自动产物，禁手改。新模块若须新增导出另报。∅ 表示无权限。

|主卡|范围|状态|前置|允许写入|验收重点|
|---|---|---|---|---|---|
|00|独立项目与可复现基线|done|—|∅|保留已合入基线|
|01|core-ir、P0 入口类型与八字段指纹|done|00|∅|保留已合入基线|
|02|plugin-sdk、桥协议及公开 API 契约|done|01|∅|保留已合入基线|
|17|Linux 无桌面构建基线|done|00, 02|∅|保留已合入基线|
|03|跨平台安全存储与强制脱敏|done|02, 17|∅|保留已合入基线|
|04|薄 Go 桥：完整快照与 Linux Runtime ABI v2|done|02, 17|∅|保留已合入基线|
|04b|受限 Profile 扩展（freedom/sniffing/FinalMask/DNS）|done|04|∅|保留已合入基线|
|04c|默认拒绝首出站、XMC 派生与出站集合生命周期|done|04b|∅|保留已合入基线|
|06|订阅、分享链接、冲突与一次入口校验|done|01, 02, 03|∅|保留已合入基线|
|07|IR 到固定核心配置与互通支持矩阵|done|02, 06, 04b, 04c|∅|保留已合入基线|
|00b|工程债清理、敏感零化、解析解耦与统一门禁|done|00, 02, 03, 06, 07, 17|∅|保留已合入基线|
|15a|SolidJS 桌面交互原型与双通道传输底座|done|02, 00b|∅|保留已合入基线|
|08a|Xray 进程监管与官方回环 gRPC 控制适配|done|02, 07, 00b|∅|保留已合入基线|
|09|真实 HTTP 204 探测、健康状态机与选路调度|done|06, 08a|∅|保留已合入基线|
|14a|独立 runtime-host 用户态集成、系统代理与桌面联调|done|03, 09, 15a|∅|保留已合入基线|
|14c|Xray 参数/多规则集/默认主出口/节点流量与运行日志宿主增量|done|07, 14a|∅|保留已合入基线|
|15a-v2|紧凑高密度桌面工作台重构与 v2rayN 交互对齐|done|15a, 14c|∅|保留已合入基线|
|00c|服务化与跨端控制面架构 ADR 冻结|done|02, 04c, 00b|∅|保留已合入基线|
|18a|pcryoxy-daemon 无界面宿主骨架与单写者恢复状态机|done|00c, 14c, 17|∅|保留已合入基线|
|18b|pcryoxy-daemon 跨端运行编排与 tauri-app 瘦客户端化|done|04c, 18a|∅|保留已合入基线|
|10|Windows SCM 服务、服务 SID 凭据与会话代理协作|todo|18b, 14a-ready, 18b-fix1|services/windows/**、D/windows_service.rs、D/{main,lib}.rs、H/windows.rs|SCM、SID、跨会话恢复|
|19a|Linux systemd 常驻服务与本地 SOCKS5/HTTP 基线|todo|18b, 19a-R2|services/linux/systemd/**、D/{main,service}.rs|桌面与无界面实转|
|19b|Linux 原生 TUN、策略路由防环与软路由转发|todo|19a|services/linux/tun/**、D/linux_tun.rs、D/{lib,service}.rs|策略防环及归属回滚|
|20|pcryoxy-daemon 内置 Web 管理端（HTTP/WS + 鉴权）|todo|00c, 18b, 02-fix1|D/web/**、D/{web,lib,service}.rs|双通道鉴权和拒绝矩阵|
|21a|本地结构化日志域与三槽环形存储（系统运行日志 + 访问日志）|done|02, 03, 18a|∅|保留已合入基线|
|21b|观测源接入、服务目录 ACL 与日志查询/导出命令|todo|21a, 10, 19a, 20, 09-fix2, 14a-perf1|H/{host,relay,log_store,events}.rs、D/{gateway,service}.rs、tests/integration/logs/**|日志六命令与真实来源|
|12a|Geo 平台无关管理引擎与基础包锁定|done|07, 14a|∅|保留已合入基线|
|12b|Windows / Linux Geo 热加载与跨层回滚适配|todo|12a, 10, 19a|H/{host,geo}.rs、X/{lib,rpc}.rs、H/lib.rs|Geo 三态与回滚|
|13a|核心版本管理、预发布门禁与回退通用引擎|done|07, 14a|∅|保留已合入基线|
|13b|Windows / Linux 核心独立升级与自动回退|todo|13a, 10, 19a, 12b|H/{host,updates,lib}.rs、crates/core-updater/src/platform.rs|升级失败回退|
|15b|SolidJS 双通道完整增强页与性能基线实测|todo|15a-v2, 20, 21b, 12b, 13b, 15b-events, 15b-perf1|U/api/http.ts、U/state/store.ts、U/views/**、U/App.tsx、tests/perf/ui/**|双端等价及性能报告|
|05|Android 原生 TUN 与全路径 protect 真机门禁|todo|04c, 00b|native/android/tun/**、native/xray-bridge/android*.go|双机 protect|
|11|Android :proxy 生产生命周期、Binder IPC 与 Gradle 集成|todo|03, 05, 09, 15a, 09-fix2|native/android/{SecretStore.kt,app/**,*.gradle.kts}|Binder、H2/H4 与生命周期|
|12c|Android Geo 隔离预检与高 versionCode APK 更新回退|todo|11, 12a, 13a|native/android/app/**/updates/**、native/android/app/build.gradle.kts|Geo 与 APK 回退|
|16a|量化预算冻结与 CI 自动化全量回归门禁|todo|15b|tools/budgets/**、tests/perf/budgets/**、docs/BUILD.md|冻结后自动阻断|
|16b|三端硬件测试床与协议矩阵最终签收|todo|16a, 19b, 12c|tests/integration/hardware/**、docs/acceptance/**|三端证据和协议矩阵|
|P1-01|AI 助手非关键路径工具总线|todo|16a|H/assistant.rs、U/views/assistant/**|仅安全上下文|
|P1-02|用户主动触发的高级吞吐测速|todo|16a|S/throughput.rs、U/views/throughput/**|手动预算和取消|
|P1-03|一致性哈希负载均衡策略|todo|16a|S/{scheduler,hash}.rs|连接键稳定性|
|P1-04a|本地入站进程分流（不依赖 TUN）|todo|16a|H/{relay,process}.rs|本地入站归属|
|P1-04b|Windows 原生 TUN 与独立特权组件|todo|16b|services/windows/tun/**|签名与最小权限|

## 整改与补缺

|卡|前置|允许写入|验收|
|---|---|---|---|
|00c-audit|00c|docs/{01-需求总表,02-任务卡总表,audit}.md、tools/check-cards.mjs|修引用、负例及本表|
|00b-mac1|00b,03|crates/secure-store/src/lib.rs|仅 backend 非支持目标不可达分支|
|15b-perf1|14a|tests/perf/**|先出 A/B 样本和 C 复现入口|
|02-fix1|02|crates/plugin-sdk/examples/generate_types.rs、ui/src/api/contract.ts、tests/contracts/command-flags.test.mjs、生成链*|两集合全等|
|18b-fix1|18b|T/portable.rs|原作者获准后验版本目录及旧路径|
|09-fix1|09|S/{health,scheduler}.rs|轮次状态与中位数单测|
|09-fix2|09-fix1|S/{scheduler,probe,lib}.rs、H/host.rs、D/gateway.rs、X/lib.rs|全链租约、统计与直接提交|
|18b-lock|09-fix2|T/lib.rs、D/{gateway,service}.rs、H/host.rs|慢探测并发控制测试|
|14a-ready|14a|H/{host,relay,system_proxy,recovery}.rs|监听事务和回滚|
|08a-linux1|08a|X/{supervisor,lib}.rs、contracts/core-lock.json（先批）、crates/plugin-xray/tests/linux_core.rs|真核钉与转换|
|19a-R2|18b,08a-linux1,14a-ready,18b-lock|H/{host,recovery,relay}.rs、D/{linux_runtime,service}.rs|新树重做生产装配，旧树禁动|
|14a-perf1|14a-ready,15b-perf1,19a-R2|H/relay.rs|归因队列与转发对照|
|15a-perf1|15a|U/state/{health-index,store}.ts、tests/contracts/health-index.test.mjs|首项一致与线性读取|
|15b-events|15a-perf1,02-fix1,09-fix2,15b-perf1|U/api/{events,client}.ts、U/state/store.ts、H/events.rs、tests/contracts/events.test.mjs|断序恢复，协议变更另批|
|21a-perf1|21a,15b-perf1|H/log_store.rs|P1 优化，正确性测试前移 21b|
|00c-refactor1|19a-R2,18b-lock,14a-perf1,21b,12b,13b|H/{host,relay}.rs、H/{host,relay}/*.rs|P1 纯拆分|
|00c-refactor2|00c-refactor1|X/{config,protocols}.rs|P1 等价语料差分|

00c-audit、09-fix1、15a-perf1 为 #audit 的 doing，余为待办或建议。新增 00b-mac1、08a-linux1、15b-events 尚未认领。18b-fix1 已释放。主卡加整改 58 个节点按表遍历无缺边或环。工程拆分后若路径变化先重签清单。

## 需求验收索引

列末端取证卡，历史实现仍见原表。未签平台项目均留待实测。

|REQ|要求|责任卡与证据|
|---|---|---|
| 01 | 独立项目，与 pRayShell 完全隔离 |00 仓隔离|
| 02 | 图形化前端与调度外壳，不重写内核、不叠加带宽 |14a/16b 核心边界|
| 03 | P0 平台 Windows/Android/Linux；Linux 含无桌面与桌面 |10/19a/11/16b 三端|
| 04 | Rust+Tokio / Tauri v2 / SolidJS+TS+Tailwind |00b/15b 构建|
| 05 | Rust Workspace 模块边界，IR 与核心格式解耦 |01/07 类型边界|
| 06 | 插件接口意图（start/stop/hot_reload…） |08a/08a-linux1 生命周期|
| 07 | 订阅/分享链接解析、指纹去重、节点状态 |06/09-fix2/15b 指纹与历史|
| 08 | 协议/传输/安全能力全集与支持矩阵 |07/16b 逐协议解析生成连接|
| 09 | 自动 HTTP 204 探测；吞吐测速仅手动 |09-fix2 指定出口|
| 10 | 同组唯一决策方；故障转移/最低延迟/新连接轮询 |09-fix1/09-fix2 决策序列|
| 11 | 切换不重启核心；不承诺零断流 |16b PID 与存量连接|
| 12 | 全失效不转直连；**明确直连规则继续生效** |16b 拒绝及显式直连|
| 13 | Windows 系统代理；Android VPN + 按应用 |14a-ready/10/11 接管|
| 14 | 代理模式与域名/IP/端口/**协议嗅探**规则、拖拽排序 |07/15b/16b 规则命中|
| 15 | 独立 Geo 包，首次即可用基础分流 |12a/12b/12c 离线|
| 16 | Geo 仅手动更新；校验、回滚、三态反馈 |12b/12c 加载回滚|
| 17 | 固定 Xray 发行版，可升可退；预发布通道可选 |13a/13b 渠道|
| 18 | Windows 核心独立更新、校验、自动/手动回退 |13b 故障回退|
| 19 | Android 随 APK 更新，回退用高版本号 APK |12c 同签升级|
| 20 | 应用本体 <10MB 是目标，不含内核与 Geo |15b/16a 字节|
| 21 | 包体分列统计 |15b/16a 分项|
| 22 | 冷启动/内存/UI 响应实测 |15b-perf1/15b/16a 实测|
| 23 | 纯本地、平台安全存储、日志脱敏、凭据导出提示、AI 非关键路径 |03/15b/21b 脱敏导出|
| 24 | 七条编码铁律 |00b/16a 自动检查|
| 25 | 已并入 REQ-03 |并 03|
| 26 | 独立无界面 `pcryoxy-daemon` |18a/18b/19a 无 GUI|
| 27 | systemd / Windows Service 生命周期 |10/19a 生命周期|
| 28 | daemon 内置 HTTP/WS Web 管理端 |20/15b 浏览器|
| 29 | Tauri IPC 与 HTTP+WS 双通道同一前端 |02-fix1/20/15b 一致性|
| 30 | Web 默认回环，非回环强制 Token |20 拒启|
| 31 | 跨平台密钥边界（0600 / 服务账户 ACL） |03/10/19a 权限|
| 32 | 路由与权限模型，控制面/数据面分离 |19b/20 防环鉴权|
| 33 | Windows/Linux 本地结构化访问日志 |21b 来源及耗时|
| 34 | 日志保留、容量、启动清理 |21a/21b 三槽|
| 35 | 日志安全与隐私（域名级，不进 AI） |21b 隐私|
| 36 | Web 日志查看、导出、受控清理 |21b/15b 查询清理|

## 并行与交接

当前仅可只读准备。签署、登记、认领后第一批按下列提示发出。Mac 原作者两卡在同一主树串行，独立树才可并行。性能台独占，不能与构建同机同测。Windows 代理与调度第一步可并行，进入 host.rs 后按 ready → fix2 → lock → R2 → 14a-perf1 串行。Linux 核心前置先做锁提案。D/service.rs 后续按 19a → 10 → 20 → 21b 排队，12b → 13b 与 21b 共享 host 时先完成 21b。19b、Android 在独立文件和实机授权下并行。生成物始终单写。Mac 集成会话只处理已签版本，平台验证与实现分人。云端 F 委派已用完，另有新增争议再委派 Gemini。Step5 保留 2500 积分。优先看复现实验和缺陷遗漏调配，不能按回执数分配。

## 可复制提示词

每段已含公共条件，配套引用同目录 G设计评审及本表。所有提示均为草案，不构成当前派单。
### PC-00c-audit · Mac Codex #audit 原作者

> 你负责 pCryoxy PC-00c-audit，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc00c-audit 隔离，限本表白名单。在 2b6b635 上续修。补需求与主卡引用验证，落实 G 表及真实状态。跑 node tools/check-cards.mjs，并给出正常及逐项变异退出码，禁止只靠硬编码总数。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-09-fix1 · Mac Codex #audit 原作者

> 你负责 pCryoxy PC-09-fix1，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc09-fix1 隔离，限本表白名单。在 558b37a 续修。保留五样本，按 G 双轮规则使用完整自动轮边界，测试 120/40 手动交错、失败守卫、平局与 17/33 节点，跑 cargo test --locked --offline -p engine-scheduler --lib。若需越界传入轮号，先交 fix2 接口提案，禁止以假轮次过关。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-00b-mac1 · Mac Codex 独立实施会话

> 你负责 pCryoxy PC-00b-mac1，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc00b-mac1 隔离，限本表白名单。按 C 的 A1 方向，仅在非 Win/Linux/Android 对空枚举按值穷尽匹配，保持 backend 返回类型及三平台分支，不造后端、不引入 panic。先复现 E0004，再 cargo check --locked --offline -p secure-store 和全仓检查，记录首个后继错误。交 Antigravity 核三目标。Mac 仅开发检查，不升级正式平台，不代替 Windows、Linux、Android。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-15b-perf1 · WorkBuddy DeepSeek V4.1 Flash 1017

> 你负责 pCryoxy PC-15b-perf1，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc15b-perf1 隔离，限本表白名单。按 G 性能实验交付无新增依赖的测试驱动、原始样本格式与摘要，先验小规模回环及错误分母，B 固定 48ed4d0。未授权大流量与系统改动不得执行。不得用查找耗时推算整体倍数。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-02-fix1 · Antigravity 契约实施

> 你负责 pCryoxy PC-02-fix1，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc02-fix1 隔离，限本表白名单。先交 55 命令两属性精确差集与生成和锁更新方案，会签后从 Rust 自动导出。跑 generate_types --check、node tools/check-proto.mjs、前端构建和集合/信封负测，二次生成零漂移。另交 GLM-5.2 独立验差异。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-14a-ready · WorkBuddy GLM-5.3

> 你负责 pCryoxy PC-14a-ready，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc14a-ready 隔离，限本表白名单。按 G 监听事务做模拟代理与端口故障注入，验证接管前就绪、失败保旧和用户外改不覆盖。单测不得写真实系统代理，真实会话点验另授权。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-08a-linux1 · WorkBuddy GLM-5.2

> 你负责 pCryoxy PC-08a-linux1，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc08a-linux1 隔离，限本表白名单。第一步只读，按 supervisor.rs、core-lock 与 G6 给出 Linux 核心钉、私有转换及回放测试方案。无可信二进制证据不填摘要，锁审批前不落代码，不触旧树。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。

### PC-15a-perf1 · Antigravity 独立验证会话

> 你负责 pCryoxy PC-15a-perf1，按同目录 G设计评审和本表执行。先做 T2、读项目 AGENTS 和 BUILD，核对 G 签署、共享仓挂起、全文件卡号、最新 origin/main 和前置。未放行只读。已有 doing 仅原作者获准续修，验证方不接卡。新实施登记后从核准基座用 agent/<agent>/pc15a-perf1 隔离，限本表白名单。只读核对 60d5e50 与 D 证据，复用已过的两项测试，只补 Solid 真实事件小批与万节点渲染、断序重开和 groups_list 计数。报告环境、分位数及未测项，禁止改候选或代签。 设置 RUSTUP_AUTO_INSTALL=0，实施先验基线，按目标执行 tools/check-all.ps1 或 bash tools/check-all 和基座至候选 gitleaks。只读阶段不提交。单次回报角色、模型、基座与候选完整 SHA、差异、命令、退出码、证据、忽略项、待补与下一责任人。禁越界、代签、合并、部署及重启旧轮。
