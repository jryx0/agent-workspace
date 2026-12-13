---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（项目所有者在本会话确认）
---

# G 正式任务总表与文件所有权 v1

沿用 2b6b635 的 41 主卡计数，依赖栏已加入本轮整改前置。省略 PC- 前缀。P0 23 done、13 todo，P1 五张 todo。历史 gate1、ux1–7、ux6-fix1 全部封存，和 done 卡一样禁止写入。各主卡保留独立验收。本表是 G 审核后的执行边界，PC-00c-audit 原作者负责同步项目索引。签署不等于已认领、已合入或已授权执行旧任务。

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
|10|Windows SCM 服务、服务 SID 凭据与会话代理协作|todo|18b, 14a-ready|services/windows/**、D/windows_service.rs、D/{main,lib,service}.rs、H/{windows,system_proxy}.rs、crates/daemon-server/tests/windows_service.rs|SCM、SID、跨会话恢复|
|19a|Linux systemd 常驻服务与本地 SOCKS5/HTTP 基线|todo|18b, 19a-R2|services/linux/systemd/**、D/{main,service}.rs、D/usage.txt、crates/daemon-server/tests/linux_service.rs|桌面与无界面实转|
|19b|Linux 原生 TUN、策略路由防环与软路由转发|todo|19a|services/linux/tun/**、D/linux_tun.rs、D/{lib,service}.rs|策略防环及归属回滚|
|20|pcryoxy-daemon 内置 Web 管理端（HTTP/WS + 鉴权）|todo|00c, 18b, 02-fix1|D/web/**、D/{web,lib,service,gateway}.rs、crates/daemon-server/tests/web.rs|双通道鉴权和拒绝矩阵|
|21a|本地结构化日志域与三槽环形存储（系统运行日志 + 访问日志）|done|02, 03, 18a|∅|保留已合入基线|
|21b|观测源接入、服务目录 ACL 与日志查询/导出命令|todo|21a, 10, 19a, 20, 09-fix2, 14a-perf1|H/{host,relay,log_store,events}.rs、D/{gateway,service}.rs、crates/daemon-server/tests/logs.rs、tests/integration/logs/**|日志六命令与真实来源|
|12a|Geo 平台无关管理引擎与基础包锁定|done|07, 14a|∅|保留已合入基线|
|12b|Windows / Linux Geo 热加载与跨层回滚适配|todo|12a, 10, 19a|H/{host,geo}.rs、X/{lib,rpc}.rs、H/lib.rs|Geo 三态与回滚|
|13a|核心版本管理、预发布门禁与回退通用引擎|done|07, 14a|∅|保留已合入基线|
|13b|Windows / Linux 核心独立升级与自动回退|todo|13a, 10, 19a, 12b|H/{host,updates,lib}.rs、crates/core-updater/src/{platform,lib}.rs|升级失败回退|
|15b|SolidJS 双通道完整增强页与性能基线实测|todo|15a-v2, 20, 21b, 12b, 13b, 15b-events, 15b-perf1|U/api/{http,client}.ts、U/state/store.ts、U/views/**、U/App.tsx、tests/perf/ui/**|双端等价及性能报告|
|05|Android 原生 TUN 与全路径 protect 真机门禁|todo|04c, 00b|native/android/tun/**、native/xray-bridge/android*.go|双机 protect|
|11|Android :proxy 生产生命周期、Binder IPC 与 Gradle 集成|todo|03, 05, 09, 15a, 09-fix2|native/android/{SecretStore.kt,app/**,*.gradle.kts}|Binder、H2/H4 与生命周期|
|12c|Android Geo 隔离预检与高 versionCode APK 更新回退|todo|11, 12a, 13a|native/android/app/**/updates/**、native/android/app/build.gradle.kts|Geo 与 APK 回退|
|16a|量化预算冻结与 CI 自动化全量回归门禁|todo|15b, 18b-lock|tools/budgets/**、tests/perf/budgets/**、docs/BUILD.md|冻结后自动阻断|
|16b|三端硬件测试床与协议矩阵最终签收|todo|16a, 19b, 12c, 18b-fix1|tests/integration/hardware/**、docs/acceptance/**|三端证据和协议矩阵|
|P1-01|AI 助手非关键路径工具总线|todo|16a|H/{assistant,lib}.rs、U/views/assistant/**|仅安全上下文|
|P1-02|用户主动触发的高级吞吐测速|todo|16a|S/{throughput,lib}.rs、U/views/throughput/**|手动预算和取消|
|P1-03|一致性哈希负载均衡策略|todo|16a|S/{scheduler,hash,lib}.rs|连接键稳定性|
|P1-04a|本地入站进程分流（不依赖 TUN）|todo|16a|H/{relay,process,lib}.rs|本地入站归属|
|P1-04b|Windows 原生 TUN 与独立特权组件|todo|16b|services/windows/tun/**|签名与最小权限|

## 整改与补缺

|卡|状态|前置|允许写入|验收|
|---|---|---|---|---|
|00c-audit|doing 退修|00c|docs/{01-需求总表,02-任务卡总表,audit}.md、tools/check-cards.mjs|修引用、负例及本表|
|00b-mac1|todo 开发支持|00b,03|crates/secure-store/src/lib.rs|仅 backend 非支持目标不可达分支|
|15b-perf1|todo|14a|tests/perf/baseline/**|先出 A/B 样本和 C 复现入口|
|02-fix1|todo|02|crates/plugin-sdk/examples/generate_types.rs、ui/src/api/contract.ts、tests/contracts/command-flags.test.mjs、tools/update-ts-lock.mjs（仅 typescript.files）、生成链*|两集合全等|
|18b-fix1|todo 保全|18b|T/portable.rs|原作者获准后验版本目录及旧路径|
|09-fix1|doing 退修|09|S/{health,scheduler}.rs|轮次状态与中位数单测|
|09-fix2|todo|09-fix1|S/{health,scheduler,probe,lib}.rs、H/host.rs、D/{gateway,service}.rs、X/lib.rs|全链租约、统计与直接提交|
|18b-lock|todo|09-fix2|T/lib.rs、D/{gateway,service}.rs、H/host.rs|慢探测并发控制测试|
|14a-ready|todo|14a|H/{host,relay,system_proxy,recovery}.rs|监听事务和回滚|
|08a-linux1|todo|08a|X/{supervisor,lib}.rs、contracts/core-lock.json（先批）、crates/plugin-xray/tests/linux_core.rs|真核钉与转换|
|19a-R2|todo 新轮|18b,08a-linux1,14a-ready|H/{host,recovery,relay}.rs、D/{linux_runtime,service}.rs、crates/daemon-server/tests/{linux_abi_smoke,linux_ready}.rs、H/lib.rs|新树重做生产装配，旧树禁动|
|14a-perf1|todo|14a-ready,15b-perf1|H/relay.rs|归因队列与转发对照|
|15a-perf1|doing 审过待集成|15a|U/state/{health-index,store}.ts、tests/contracts/health-index.test.mjs|首项一致与线性读取|
|15b-events|todo|15a-perf1,02-fix1,09-fix2,15b-perf1|U/api/{events,client}.ts、U/state/store.ts、H/{events,host}.rs、U/state/health-index.ts、tests/contracts/events.test.mjs、契约增量†|断序恢复，协议变更另批|
|21a-perf1|todo|21a,15b-perf1|H/log_store.rs|P1 优化，正确性测试前移 21b|
|00c-refactor1|todo|19a-R2,18b-lock,14a-perf1,21b,12b,13b,15b-events|H/{host,relay}.rs、H/{host,relay}/*.rs|P1 纯拆分|
|00c-refactor2|todo|00c-refactor1|X/{config,protocols}.rs|P1 等价语料差分|

† 契约增量仅为 15b-events 的待批范围，涉及 crates/plugin-sdk/src/public_dto.rs、crates/plugin-sdk/examples/generate_types.rs 和生成链*。先交语义、可见性、兼容、降级、双端测试及精准 diff 提案，未获独立契约签字时这几份文件禁动。02-fix1 仅生成现有属性，不含新增字段。其他卡引用 SDK、协议或锁一律遵守同样的先审要求。

### 边界与拓扑说明

- PC-00c-audit、09-fix1、15a-perf1 原认领不变。新登记 00b-mac1、08a-linux1、15b-events 均为 todo。18b-fix1 既有号仅指便携路径，原报告锁卡改用 18b-lock，Windows 就绪卡用 14a-ready。19a-R2 重新核准的是新设计，不恢复旧树、委派或虚机权限。已完成主卡只有通过对应子卡才能追加修正。审计卡处置不阻塞无关模块。
- 41 主卡加 17 整改共 58 节点。已结历史子卡不进分母。仅 P1 优化和纯拆分按收益选择；故障恢复、队列完整性、隐私不因优化后置而延期。00b-mac1 支持开发机，不是正式交付前置。16b 的 18b-fix1 限 Windows 便携实物，可独立验其他载体；若同一缺陷已被其他核准改动消除，核证后结卡，禁止重放旧补丁。
- 表中前置用于合入及验收。实施前核实真实状态与被审 SHA。只读设计和非冲突的基线测量可前置。未合入父版本不得当 main。合入后按最新基座复核，串行孤岛不得超过两层。框架提案尚未获准新增依赖、主清单或协议。不得以“接线”为由越出本行。

### 并行矩阵

|共享资源|同一时刻唯一写者与排队原则|可并行|
|---|---|---|
|项目索引、卡检查器|00c-audit，后续结卡交独立集成会话单写|实现卡禁止顺手改表|
|原作者 Mac 主树|00c-audit 与 09-fix1 串行，15a-perf1 封版，禁止混入返修|独立工作树可并行，Git 写锁仍须遵守|
|H/host.rs、H/recovery.rs|14a-ready → 09-fix2 → 18b-lock → 19a-R2 → 15b-events → 21b → 12b → 13b → refactor1；缺前置时可跳至已就绪的非依赖项|S 内 fix1、Mac 编译诊断、05、契约工具|
|H/relay.rs|14a-ready 后按可用性排 14a-perf1、19a-R2，再 21b、refactor1；无两卡同写|归因性能工作不等 Linux 实机，锁改造不碰 relay|
|D/service.rs、D/gateway.rs、D/lib.rs|09-fix2、18b-lock、19a-R2、10、19a、20、19b、21b 按前置排队，文件相交必串行|已获准的独立载体目录可先做夹具|
|X/lib.rs 与核心锁|08a-linux1、09-fix2、12b、refactor2 串行，核钉与契约锁不同|只读核对可前置|
|SDK、生成物、U/api 与 U/state|02-fix1 → 15b-events → 15b，契约与生成文件一人一批，先集成 15a-perf1 再动 store|15b-perf1 不改产品或 UI|
|Android|05 → 11 → 12c，真机各自授权|Windows、Linux、Web 独立|
|性能测试机与平台验证|受控采样独占，测试时不并发构建；按 SHA、目标、命令、工具链与输入摘要复用同证据|不受影响的另一台机器|

以上顺序为冲突时的默认顺位，不新增图外依赖。路径交集按实际改动核对；分支隔离不能代替所有权。16a 收 15b 预算、18b-lock 控制响应及自动化，16b 收三端实证。通用引擎 done 不替签生产入口，保留 12b、13b、21b、15b 四个装配验收点。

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
| 07 | 订阅/分享链接解析、指纹去重、节点状态 |06/09-fix2/15b-events/15b 指纹与历史|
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
