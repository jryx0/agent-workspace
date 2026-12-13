________________


project: pCryoxy author: gemini@gemini-cloud~zhn-g-c model: Gemini Pro (Cloud High-Reasoning) date: 2026-12-13 task: F (全项目需求覆盖与架构交叉审核) target_repo: agent-workspace base_shared: 9fc478f4b830055f42876272c8f40f9af5735579 base_project: 48ed4d081bc85d4fad689adf0be4d3f709cb5d55 status: readonly-audit-completed
pCryoxy F 段：全项目需求覆盖与架构交叉审核报告（独立复核）
角色与边界：云端独立需求审核人（gemini@gemini-cloud~zhn-g-c），依据 memory/projects/pCryoxy.md 2026-12-13 23:37 UTC+8 显式委派与 global/rules.md v3.0.14 / global/spec/cloud-agent.md S5.4 执行只读交叉复核。本报告不修改任何只读视图、不认领/标记任务卡、不改动源码、不替代 Mac VS Code GPT-6.3-astra 独立终审。 基线与缺失项声明：


* 共享仓视图：agent-workspace@9fc478f4b830055f42876272c8f40f9af5735579（2026-12-13T23:38:40+08:00，ready，compact_lock: clear）。
* 项目仓视图：pCryoxy@48ed4d081bc85d4fad689adf0be4d3f709cb5d55（2026-12-13T23:39:17+08:00，ready）。
* 授权参考件：handoff/notes/2026-12-13-pCryoxy-gpt-6.3-完整检查报告.md（SHA-256 dedaf0056b67ab8a28c61c2eb22b54d53c9268ac75b5f468dd27fbfef47fc7c6）及 A/B/C/D/E 五份 2026-12-13 回执。
* 明确缺失项：pCryoxy 默认分支视图仅包含 main@48ed4d0，不含三候选分支（PC-00c-audit@2b6b635 的 docs/audit.md 与 tools/check-cards.mjs、PC-09-fix1@558b37a、PC-15a-perf1@60d5e50）的源码 diff；涉及三候选的复核严格限定在 A/B/C/D/E 实测回执与《完整检查报告》口径，不推断未见源码。


________________


A. 全项目需求覆盖矩阵（REQ-01～REQ-36）
权威口径：《需求确认基线 v1.3》（2026-11-23）+ G6 裁定（11-25）+ M2.5 规范（11-27）+ ADR-01/02/03（11-30）+ G-03 裁定（12-06）+ 日志三槽 10 MiB 环形裁定（12-09）+ 旧轮终止裁定（12-13）。REQ-25 已并入 REQ-03，不重复计入。


REQ
	需求摘要
	责任卡（当前真实状态）
	生产入口现状（main@48ed4d0）
	实测证据现状
	覆盖判定与核心缺口
	REQ-01
	独立项目，与 pRayShell 隔离
	PC-00 (done)
	独立 Gitee/GitHub 仓与目录
	已验
	已闭环
	REQ-02
	前端与调度外壳，不重写内核/不叠加带宽
	全卡 / PC-09 (done)
	架构分层落地
	单测+真核
	基本满足（可靠性缺口见 B/C）
	REQ-03 (含 REQ-25)
	P0 正式支持 Win/Android/Linux（含无桌面/桌面，无 WebKitGTK 污染）
	PC-00/17/05/10/11/19a/19b/16b
	Win 用户态可运行；Linux 无桌面可离线编译但无生产转发；Android 仅 SecretStore.kt 独立测过，无生产 APK 链路
	Win 实测；Linux 仅编译+单测；Android 0 生产实测
	严重未闭环：四端交付差悬殊（仅 Win 用户态接近可用）
	REQ-04
	Rust+Tokio / Tauri v2 / SolidJS+TS
	PC-00/15a/14a (done)
	10 crate workspace + SolidJS UI（注：UI 采用原生 CSS 变量，未引入 Tailwind，属 PC-15a 已批偏差）
	check-all 7/7
	已落实（Tailwind 偏离未在基线标注）
	REQ-05
	Workspace 边界，IR 解耦核心格式
	PC-00/01/02/07 (done)
	10 crate 边界清晰；plugin-ai-agent 留 P1
	单测+树审计
	基本满足（host.rs 11.7k 行职责过载）
	REQ-06
	插件接口意图，不掩盖平台热更新差异
	PC-02/08a (done)
	ProxyCorePlugin 显式区分 UnsupportedCapability
	单测
	已落实
	REQ-07
	订阅/分享解析、八字段指纹去重、节点状态（含历史可用率、抖动、延迟）
	PC-01/06/09/15a (done)
	解析、八字段指纹、冲突弹窗、状态与 latencyMs 已通
	单测+真核
	部分缺口：NodeViewDto 与 health.rs 未实现历史可用率与抖动（jitter）计算与展示；冲突 replace_confirmed 在 runtime-host 仍返 UnsupportedCapability
	REQ-08
	7 协议 × 传输 × 安全 × FinalMask 支持矩阵
	PC-04b/04c/06/07 (done), PC-16b (todo)
	IR/配置生成与矩阵落地；G6 定案节点出站直连核心；MASQUE FinalMask P0 裁剪；wireguard:///masque:// 链接拒收走高级入口
	local_interop 9 项 Win 实测
	未闭环：缺跨平台（Linux/Android）及完整组合真实连接签收（PC-16b）
	REQ-09
	启用策略组自动 HTTP 204 探测（G5：30s/5s/16 并发/3 失/2 复/50ms）；吞吐测速仅手动
	PC-09 (done), PC-09-fix1 (doing)
	engine-scheduler 单 SOCKS5 16 槽位实核可跑
	Win 14+1 实核；D 段 26/27 单测
	存在可靠性缺陷：① daemon 探测重复构配置（§4.3）；② 自动/手动 16 槽位争用（§4.4）；③ 桌面独立模式持 host.lock() 探测阻塞命令（§4.5）
	REQ-10
	同组唯一决策方；Failover/LowestLatency/RR
	PC-08a/09 (done), PC-09-fix1 (doing)
	三策略已接入
	单测+真核
	存在语义偏离：main 用 last_rtt 非蓝图窗口中位数；候选 558b37a 补 5 样本中位数但引入 E-09-2（轮次语义）与 E-09-7（failures != 0 拒 Degraded）两项待裁定
	REQ-11
	正常切换不重启核心；验证 RR 逐连接与存量连接保留
	PC-04/08a/09 (done), PC-16b (todo)
	Win HandlerService/RoutingService 无重启切换
	Win 单次集成测
	部分缺口：非 Win convert_to_protobuf 返 UnsupportedCapability（无法热增出站/改规则）；缺高并发长时 RR 逐连接与存量不断流压测
	REQ-12
	全失效拒绝代理不转直连；显式直连与 DNS 边界
	PC-07/09/14c (done), PC-10/11/12b (todo)
	首出站 sys/reject 强制；M2.5 开放宿主直连结构化 DNS
	Win 实核测试
	存在设计张力与缺口：v1.3 写「P0 拒绝远端 DNS」，M2.5（PC-14c）在宿主直连路径开放了远端 DNS，权威基线未同步；缺 Win 服务/Linux/Android 断网/全失效实机防泄漏取证
	REQ-13
	Win 本地+系统代理；Android VPN+按应用（白/黑名单+应用列表界面）
	PC-14a (done), PC-10/05/11/15b (todo)
	Win 用户态系统代理已通；Android VPN 与应用选择 UI 为零
	Win Mock/用户态
	严重未闭环：① Win 系统代理写入早于 relay 监听成功（§4.1）；② Win SCM 跨会话代理（PC-10）未实施；③ Android VPN/按应用（PC-05/11）与 UI 选择页（PC-15b）未实施
	REQ-14
	代理模式、域名/IP/端口/嗅探规则、拖拽排序；进程分流留 P1
	PC-04b/07/14c/15a-v2 (done)
	4 预置规则集、拖拽排序、sniffing 均已落地
	Win 单测+UI
	已基本满足（Linux/Android 真实运行期规则生效待 PC-19a/11）
	REQ-15
	独立可版本化 Geo 包，首次断网可用基础分流
	PC-12a (done), PC-12b/12c (todo)
	contracts/geo-lock.json 锁定 20261129235146（9.88 MB），三端构建强校验
	geo_pack+构建
	半闭环：打包与库引擎完成，Linux/Android 真实首启断网加载未验证
	REQ-16
	Geo 仅手动更新、校验/回滚/三态反馈、.gz
	PC-12a (done), PC-12b/12c/15b (todo)
	core-updater::geo 状态机完成，但 runtime-host 的 updates_check/update_apply 仍返 UnsupportedCapability
	纯库单测（替身）
	名义引擎完成、生产入口未接通：用户无法通过 UI/daemon 执行真实 Geo 更新
	REQ-17
	固定 Xray 发行版、可升可退、预发布显式可选（G-03）
	PC-00/13a (done), PC-13b/15b (todo)
	core-updater::core_version 落实 G-03 ①A/②A/③C/④A/⑤A，但未接 runtime-host
	纯库单测（45/49）
	名义引擎完成、生产入口未接通：core-lock.json 仍缺 Linux/Android executable 钉；无用户可见预发布开关 DTO
	REQ-18
	Win 核心独立更新、SHA256+兼容性校验、自动/手动回退
	PC-13a (done), PC-13b/15b (todo)
	core_rollback 在 runtime-host 仍返 UnsupportedCapability；且 main 的 portable.rs:102 存在 core/ vs cores/xray/v26.11.9/ 路径回归
	纯库单测
	未闭环 + 生产路径回归（见新增发现 1）
	REQ-19
	Android 随 APK 更新、高 versionCode 回退
	PC-13a (done 仅拒绝独立升级), PC-12c (todo)
	core_version 对 Android 返 UnsupportedCapability
	无真机 APK 证据
	未启动（归 PC-12c）
	REQ-20
	应用本体 <10MB 目标（不含内核/Geo）
	PC-16a (todo)
	pcryoxy.exe 在 PC-14c/15a-ux1 已达 10,345,472 B（>10 MB 十进制 / 9.87 MiB）
	历史构建体积
	已触及红线边界：接入 PC-18b/21a/20 后需明确 10 MB vs 10 MiB 口径与裁剪
	REQ-21
	包体分列统计（含 WebView 与 Android APK 分项）
	PC-15b/16a (todo)
	仅零散记录在 handoff，无自动化分列脚本
	无自动化门禁
	未闭环
	REQ-22
	冷启三时间点、全进程内存、并发探测/流量下 UI 响应（G-04）
	PC-15b/16a (todo), PC-15a-perf1 (doing)
	仅 PC-14a 留存旧冷启 374ms/RSS 18.69MB；无转发中 IPC P95/P99 与代理就绪基线
	无正式平台基线
	未闭环：缺自动化端到端测量与冻结预算
	REQ-23
	纯本地、安全存储、日志脱敏、含凭据导出二次确认（G-02）、AI 非关键路径
	PC-03/14c/15a-v2 (done), PC-10/11/P1-01 (todo)
	PCRYBK01 加密导出与脱敏已通；但 PC-18b 瘦客户端与 PC-20 Web 方案均禁用 8 类凭据/文件/备份命令
	Win/Linux/And 存储单测
	部分缺口：客户端模式与 Web 模式的导出/凭据替换被降级为 UnsupportedCapability，与双通道一致预期存在落差
	REQ-24
	七条编码铁律
	全卡
	入口强类型校验与真实核心测试基础良好
	源码审计
	局部违背：host.rs 11.7k 行过载、重复配置构建、JSON 内部往返、手写命令集合漂移、raw_fd_is_open 死桩
	REQ-26
	独立无界面 pcryoxy-daemon
	PC-18a/18b (done)
	crates/daemon-server 编译与本机 IPC 已通
	Win/WSL 生命周期测
	半闭环：Windows daemon 可带核，Linux daemon 在 main 上无生产数据面（recovery.rs:278 直接拒启）
	REQ-27
	systemd / Windows Service 生命周期
	PC-10 (todo), PC-19a (todo, 旧轮终止)
	services/ 目录在 main@48ed4d0 不存在
	仅 E1/E4 虚机账户与目录
	未闭环：双端系统服务均未落地 main
	REQ-28
	daemon 内置 HTTP/WS Web 管理端（含日志）
	PC-20 (todo), PC-15b (todo)
	ui/src/api/http.ts 为预留骨架，后端无 HTTP/WS 路由
	无
	未启动（PC-20 前置申请已退回 todo）
	REQ-29
	Tauri IPC 与 HTTP+WS 双通道同一前端
	PC-02/14a/15a (done), PC-20/15b (todo)
	前端 ApiClient 抽象已建，但 contract.ts 漏 6 项日志命令属性
	仅 Tauri/Mock 实测
	存在契约漂移且 HTTP/WS 未实测
	REQ-30
	Web 默认 127.0.0.1，非回环强制 Token，不入 URL/日志/持久化
	PC-20 (todo)
	尚未实现（PC-20 前置已拟定 D-2 全模式强制 Token）
	无
	未启动
	REQ-31
	跨平台密钥边界（Linux 0600 / Win Service 最小权限+密钥迁移设计 Q-B=A）
	PC-03 (done), PC-10/19a (todo)
	Win 用户态/Linux UID 0600/0700 已验；Win Service CredMan 1312 风险未实测
	PC-03 W1W6/L1/A1A3
	服务态未闭环（PC-10 W-3b 探针尚未执行）
	REQ-32
	Linux 控制面/数据面权限分离、无 WebKitGTK
	PC-17/18a (done), PC-19a/19b (todo)
	FORBIDDEN_LINUX_DEPS=0 已实证；TUN 与策略路由未实现
	构建依赖树审计
	数据面未闭环
	REQ-33
	Win/Linux 本地结构化访问日志（域名/SNI/IP/策略组/节点/重试链/分阶段耗时/吞吐/来源应用）；Android 隐藏
	PC-21a (实际已合入 done, 表标 doing), PC-21b/15b (todo)
	relay.rs+log_store.rs 记录连接明细与 clientIp；缺分阶段耗时（dnsMs/connectMs/handshakeMs/ttfbMs）与节点重试链 attempts 数据源
	Win 13 log_store 单测
	存在字段级缺口：现有 ConnectionLogEntry 仅记录总 durationMs 与最终 outbound，无法填满 API v1.3 AccessLogDto 的分阶段耗时与重试链
	REQ-34
	日志保留、容量、滚动、启动清理（12-09 裁定改三槽 × 10 MiB 软阈值环形 + none）
	PC-21a (8656fbb 已合入)
	log_store.rs 已按 12-09 裁定实现双流 3 槽 × 10 MiB 环形
	Win 13 单测
	已按最新裁定落地，但与基线 v1.3 原文冲突未收口
	REQ-35
	域名级脱敏、不进 AI/SafeEvent、clientIp 导出默认省略
	PC-21a (8656fbb), PC-21b (todo)
	磁盘与 DTO 脱敏边界已定；logs_export 命令仍返 UnsupportedCapability
	契约+存储单测
	查询/导出未闭环（归 PC-21b）
	REQ-36
	Web 日志查询/筛选/统计/导出/受控清理
	PC-21b/20/15b (todo)
	6 条日志命令在 host.rs 均返 UnsupportedCapability；contract.ts 漏配 6 条命令属性
	仅占位单测
	未闭环
	

________________


B. 未闭环问题清单（含「名义完成、实际未接通」核查）
编号
	类别
	问题描述
	涉及文件 / 证据
	影响范围
	U-01
	名义完成·生产回归
	PC-18b（done）重写 portable.rs 时将 core_path 从 cores/xray/v26.11.9/xray.exe 改坏为 core/<ver>/xray.exe；build-windows.ps1 产出在 cores/xray/v26.11.9/ 且清理根级旧核；修复分支 PC-18b-fix1@2efc399 已退回 todo 且仅存本机单副本、远端无备份
	crates/tauri-app/src/portable.rs:102、memory/projects/pCryoxy.md 12-08 17:41 & A 段回执
	当前 main@48ed4d0 打包出的 Windows 便携版存在找不到内置核心的断链风险
	U-02
	顶层架构分裂
	G6/ADR-01 定案「业务节点出站走宿主直连官方 xray-core，Go 受限桥只放行 freedom/dns/blackhole」，但 PC-19a R2 路线试图用受限 Go 桥（libpc04_abi.so）承载 Linux 生产代理。受限桥拒绝全部 7 种业务节点出站，无法转发真实代理流量；而直连官方 xray 路径又缺 Linux executable 钉与非 Windows convert_to_protobuf
	docs/05-架构决策记录-PC00c.md ADR-01、native/xray-bridge/restricted_profile.go:358-362、plugin-xray/src/supervisor.rs:269-350
	Linux P0（REQ-03/26/27/32）走错路线将导致投入白费或无法代理任何业务节点
	U-03
	名义完成·无生产入口
	PC-12a（Geo 引擎）与 PC-13a（核心版本引擎）均标 done 并合入 main，但 runtime-host/src/host.rs 中 updates_check/update_apply/core_rollback 仍全部返回 UnsupportedCapability，core-updater 在 runtime-host / daemon-server 中无生产调用
	crates/core-updater/、crates/runtime-host/src/host.rs
	REQ-16/17/18 用户侧完全不可用
	U-04
	名义完成·无生产入口
	PC-21a（8656fbb）已合入 main 且项目记忆标 done，但 docs/02 仍标 doing；6 条新日志命令全部返回 UnsupportedCapability，且 ui/src/api/contract.ts 遗漏这 6 条命令的 REVISIONED_COMMANDS / QUERY_COMMANDS 注册
	ui/src/api/contract.ts:10-53、crates/plugin-sdk/src/public_dto.rs、docs/02-任务卡总表.md
	REQ-33/35/36 未接通，且 PC-21b 接入时前端写命令将因缺 expectedRevision 被后端拒为 InvalidInput
	U-05
	名义完成·就绪语义漏洞
	PC-14a（done）中 runtime_set 在 sync_connection_relay 绑定外部监听之前即接管 Windows 系统代理并发布 Ready，端口占用时界面显就绪但代理不可用
	crates/runtime-host/src/host.rs（runtime_set、sync_connection_relay）
	REQ-13 真实用户可用性
	U-06
	名义完成·并发与锁缺陷
	① 桌面独立模式 start_scheduler_loop 持 host.lock() 执行网络探测，极端超时可阻塞 UI 命令；② daemon 探测 prepare_probe_batch+complete_probe_batch 重复构建配置，且自动/手动探测共享 16 槽位无仲裁；③ TCP 建连前同步 await lookup_process
	tauri-app/src/lib.rs、runtime-host/src/{host.rs,relay.rs}、plugin-xray/src/lib.rs
	REQ-09/22/24
	U-07
	需求遗漏·无承接卡
	REQ-07 要求展示节点「历史可用率、抖动（jitter）和延迟」，目前 DTO 与 health.rs 只有最近延迟与健康态；REQ-33 要求访问日志含 dnsMs/connectMs/handshakeMs/ttfbMs 与重试链 attempts，当前 relay.rs+core-access.log 无法提供这些字段
	public_dto.rs (NodeViewDto, AccessLogDto)、engine-scheduler/src/health.rs、runtime-host/src/relay.rs
	REQ-07、REQ-33 验收不完整
	U-08
	跨平台交付断崖
	Windows 用户态桌面端接近可用；Windows SCM 服务（PC-10）、Linux systemd+转发+TUN（PC-19a/19b）、Web 端（PC-20/15b）、Android 生产链路（PC-05/11/12c）在 main 中均处于未接通/未启动状态；macOS 编译基线存在 secure-store E0004
	docs/02-任务卡总表.md、C/D 段回执
	REQ-03/13/19/27/28/32
	U-09
	调度/日志/基线文档漂移
	① docs/01-需求总表.md 仍指向 v1.2；② docs/02 表头写 21 P0 done（表内实为 22，加 PC-21a 实为 23）；③ 日志规则 3 次变更（7天/1GiB → 3天/10MiB → 3槽×10MiB 环形）未反向在需求基线与 API Spec 加修订注记；④ PC-18b Linux 同 UID 写锁方案 A 例外未同步 docs/05
	docs/01、docs/02、docs/05、需求确认基线 v1.3
	多 Agent 误读旧口径、重复返工
	

________________


C. P0 / P1 / P2 风险清单
P0（阻断级 / 高危生产与架构风险）
1. R-P0-1｜Linux 数据面架构分裂（直连核心 vs 受限 Go 桥）：若继续按受限 Go 桥路线推进 PC-19a，因 G6 限制桥拒绝全部业务节点出站，Linux 端将沦为无法代理业务节点的空壳；若改走宿主直连官方 xray，需补 Linux executable 钉并解决非 Windows convert_to_protobuf 缺失。
2. R-P0-2｜main 便携核心路径回归（PC-18b 破坏 portable.rs）：48ed4d0 上 portable.rs:102 查找 core/<ver>/xray.exe 与打包脚本 cores/xray/v26.11.9/ 不匹配，且修复提交 2efc399 仅存单机未推远端，随时可能丢失或导致发包不可用。
3. R-P0-3｜系统代理接管与外部监听顺序倒置（PC-14a-ready）：外部端口被占用时系统代理已切换且 UI 报 Ready，直接导致用户断网。
4. R-P0-4｜探测并发槽位争用与桌面独立模式持锁探测（PC-09-fix2 / PC-18b-lock）：自动/手动并发探测可污染 16 槽位归属；桌面模式持锁探测可冻结 UI 切换与退出命令。
5. R-P0-5｜前后端 6 项日志命令属性漂移（PC-02-fix1）：contract.ts 手写集合与 Rust public_dto.rs 不同步，CI 无法拦截，PC-21b/PC-20 接入必触发 InvalidInput。
P1（重要功能 / 验收 / 治理风险）
1. R-P1-1｜两倍性能目标口径失真与 G5 冲突：将「两倍性能」定义在回环短连接 CPS，易通过移除同步进程查询“刷出”2x 达标但掩盖公网真实体验；且「故障恢复缩短 50%」与已冻结的 G5 参数（30s×3）直接矛盾。
2. R-P1-2｜PC-09-fix1 语义偏离蓝图：E-09-2（success_count 混淆单点手动探测与完整轮次）与 E-09-7（failures != 0 拒绝 Degraded 候选）若未经裁定合入，将改变 G5 既定选路行为。
3. R-P1-3｜Windows SCM 服务凭据 1312 未知风险：PC-10 依赖 pcx-svc 专用账户在 Session 0 下使用 Credential Manager，W-3b 探针尚未实测，若返回 1312 将触发 secure-store 架构变更（DPAPI-NG）。
4. R-P1-4｜REQ-07（可用率/抖动）与 REQ-33（分阶段耗时/重试链）字段缺失：现有数据源无法填满需求与 API v1.3 承诺字段，需裁定是 P0 补齐还是显式裁剪。
5. R-P1-5｜客户端模式 / Web 模式 8 类命令降级与 REQ-28/29 冲突：瘦客户端和 Web 端均对凭据查看/替换、文件导入、备份导入导出返回 UnsupportedCapability，未在需求基线冻结为 P0 受控边界。
6. R-P1-6｜跨平台门禁不对等：WSL tools/check-all 缺 Linux node/pnpm/protoc/gitleaks 无法跑全量，且 tools/check-all 缺工具时有条件跳过仍可能输出通过；macOS 存在 secure-store E0004 阻断全仓检查。
7. R-P1-7｜高频共享文件耦合与并行冲突：host.rs（11,780 行，15 次修改）、relay.rs（2,679 行，R2 涨至 4,166 行）、public_dto.rs、proto.lock、driver.ts 为多卡热点，极易引发 rebase 冲突与返工（如 PC-19a 未提交改动 +995/-29）。
P2（工程卫生 / 优化 / 长期演进风险）
1. R-P2-1｜应用本体 <10MB 目标边界：pcryoxy.exe 已达 10.35 MB（9.87 MiB），后续引入 hyper Web 服务与更多模块将突破 10 MiB。
2. R-P2-2｜PC-15a-perf1 仅有查找微基准：未优化 refreshGroupsAfterHealth() 每次批量全量拉取和后端全量推送，典型规模改善不可感知。
3. R-P2-3｜局部过度防御与死代码：linux_runtime.rs 的 raw_fd_is_open 恒返 false 死桩；plugin-xray/src/lib.rs 单节点重组 Snapshot 重复校验；host.rs 内部强类型→JSON→DTO 往返；relay.rs bind_listener 在单线程 daemon runtime 内同步 sleep(20ms)。
4. R-P2-4｜未登记的重复工具链副本：WSL ~/.rustup+~/.cargo 存在未登记的 Rust 1.100.0 副本（D 段实测发现）。


________________


D. 建议调整的任务卡及直接依赖
不直接修改 docs/02-任务卡总表.md，以下为提交 GPT-6.3-astra 与人类裁定的调整建议：


建议卡号
	调整类型
	建议直接依赖
	核心范围与理由
	PC-00c-audit (候选 2b6b635)
	确认收口
	PC-00c, PC-13a, PC-21a
	同步 docs/02（PC-21a 改 done，表头改 23/36，清理旧轮 doing）、docs/01 指向 v1.3+最新裁定、docs/05 补 Linux 写锁方案 A；落 tools/check-cards.mjs 纳入 check-all 自动校验
	PC-18b-fix1 (恢复原 2efc399 并推远端)
	紧急前置修复
	PC-18b, PC-15a-ux6-fix1
	立即修复 main@48ed4d0 中 portable.rs:102 的 core/ → cores/xray/v26.11.9/ 路径回归（零依赖，仅 1 文件），避免主干便携包断链
	PC-02-fix1
	新增 P0 修复卡
	PC-02, PC-21a
	由 Rust public_dto.rs 自动生成 REVISIONED_COMMANDS 与 QUERY_COMMANDS（或增契约双侧零差集测试），彻底消除 6 项日志命令漂移；作为 PC-20 与 PC-21b 的直接前置
	PC-14a-ready (原报告 PC-14a-fix1)
	新增 P0 修复卡
	PC-14a, PC-18b
	修正 runtime_set 顺序（核就绪 → inner 探测 → 外部监听绑定成功 → 系统代理接管 → 发布 Ready），并修正 relay.rs bind_listener 异步退避
	PC-09-fix1 (候选 558b37a) + PC-09-fix2
	拆分/串行修复
	PC-09, PC-14c
	fix1 待 Astra 裁定 E-09-2/E-09-7 后合入；fix2 解决 daemon 重复构配置、16 槽位仲裁与结果直接提交，并补充 health.rs 历史可用率与抖动（或显式裁剪 REQ-07）
	PC-18b-lock (原报告 PC-18b-fix1，建议更名避与路径修复撞号！)
	新增 P0 修复卡
	PC-18b, PC-09-fix2
	解除桌面独立模式 tauri-app/src/lib.rs 持 host.lock() 探测，复用分阶段锁外执行与可取消等待
	PC-00b-mac1 (新增轻量门禁卡)
	新增 P1/门禁卡
	PC-00b-gate1
	按 C 段分析最小修复 crates/secure-store/src/lib.rs macOS E0004（保持 P0 平台边界，不造空后端），解除 Mac 审核环境全仓检查阻断
	PC-19a (调整前置与路线)
	依赖与路线修订
	PC-18b, PC-14a-ready（路线待 Astra 裁定）
	必须先由 Astra 裁定 Linux 数据面走「直连官方 Xray」还是「受限桥」，再重启 PC-19a；若走直连官方 Xray，需先补 core-lock.json Linux executable 钉与 Unix protobuf 转换通道
	PC-20 / PC-21b
	依赖增补
	均增加 PC-02-fix1
	防止 6 项命令漂移带入 Web 与日志查询实现
	PC-15b-perf1 + PC-14a-perf1 + PC-15a-perf1
	提前性能基线
	PC-14a-ready, PC-09-fix2
	将性能测量前置到优化前（建 A/B/C 可复现脚本），PC-15a-perf1（60d5e50）需补端到端度量与增量健康推送/按需组刷新，避免仅做微基准优化
	PC-00c-refactor1/2
	保持 P1 后置
	待 PC-14a-ready / PC-19a 稳定后
	拆分 host.rs、relay.rs、清理 raw_fd_is_open 与单节点重复校验，避免在热点修复期引发大规模合并冲突
	

并行冲突提醒：原报告把「桌面/daemon 缩短宿主锁」命名为 PC-18b-fix1，但项目记忆 2026-12-08 已占用 PC-18b-fix1 用于 portable.rs 核心路径修复（2efc399），必须错开编号（建议新轮用 PC-18b-lock）。


________________


E. 需要 GPT-6.3-astra 裁定的问题清单
编号
	裁定主题
	冲突/分歧焦点
	备选方案与审核人建议
	D-01
	Linux P0 生产数据面路线（最高优先）
	G6/ADR-01 定案业务节点出站直连官方 xray-core、受限 Go 桥拒全部业务节点；但 PC-19a R2 却在接 libpc04_abi.so 受限桥，导致无法转发任何业务节点
	建议 A：Linux P0 统一走宿主直连官方 xray（补 Linux executable 钉 + Unix convert_to_protobuf），受限桥仅留 ABI/纯路由专项验证；备选 B：仅允许 PC-19a 用受限桥验服务载体与直连，另开扩展卡解决 Linux 业务节点代理
	D-02
	PC-18b-fix1（2efc399）紧急恢复与编号避撞
	main@48ed4d0 存在 portable.rs:102 路径回归，原修复仅存本地单副本，且报告拟议的锁优化卡重名 PC-18b-fix1
	建议：立即核验并推送 2efc399 走独立终审合入，同时将锁优化卡定名为 PC-18b-lock
	D-03
	PC-09-fix1（558b37a）两项语义裁定（E-09-2 / E-09-7）
	① success_count 不区分完整探测轮次与手动单点探测；② failures != 0 拒绝切换至 Degraded 节点，严于蓝图 G5 容忍 Degraded
	建议：① 显式引入 probe_round_id 或书面修订蓝图为「连续两次成功样本」；② 明确是否保留 failures != 0（偏向稳定）并同步蓝图，且统一 current=Reject 路径的行为
	D-04
	「两倍性能目标」的冻结口径与 G5 边界
	报告 §7.1 用「受控短连接 CPS ≥ 2.0x」作核心定义，且将「故障恢复缩短 50%」纳入目标，后者与已冻结的 G5（30s×3）直接冲突
	建议：拆分两层目标——① 本机宿主开销以「回环短连接 CPS ≥ 2.0x 且宿主引入 P95 额外耗时 -50%」验收；② 故障恢复提速单列为 G5 策略演进议题（连接错误触发受限快速复核），需人类单独裁定，不混入两倍性能验收
	D-05
	REQ-07（可用率/抖动）与 REQ-33（分阶段耗时/重试链）口径
	基线与 API v1.3 有明确字段要求，但 main 实现与数据源（relay.rs+core-access.log）均无法产出
	建议：明确裁定为「P0 保持 null（仅留字段占位、不伪造数据），转后续增量」或「在 PC-09-fix2 / PC-21b 补齐采集逻辑」
	D-06
	瘦客户端 IPC 与 Web 端 8 类命令降级边界
	PC-18b（B1/C18-2）与 PC-20（D-3）禁用 8 类凭据/文件/备份命令，与 REQ-28/29 字面表述存在差距
	建议：正式冻结为 P0 安全边界并写入《需求确认基线》补充注记，避免在 PC-15b/PC-16b 验收时判为缺口
	D-07
	PC-15a-perf1（60d5e50）准入标准（E-15-5）
	仅改前端 Map 查找，缺端到端渲染/IPC 度量，且未解决后端全量推送与每次 batch 触发 groups_list
	建议：若仅作轻量前置优化，可按「正确性+无退化」放行，但不得计入两倍性能目标的实质进展，须在 PC-15b-perf1 补端到端基线与增量事件
	D-08
	secure-store macOS E0004 最小修复方案（C 段）
	macOS 下 PlatformKind 空枚举触发 E0004，阻断 Mac 端全仓编译检查
	建议：采纳 C 段 A1/A2 最小修复（仅改 crates/secure-store/src/lib.rs，严禁空密钥后端），恢复 Mac 审核机跑跨平台库测试的能力
	D-09
	REQ-20 应用本体 <10MB 统计口径
	pcryoxy.exe 已达 10.35 MB（9.87 MiB），按 10^6 已超标
	建议：冻结为 10 MiB（10,485,760 B）或要求在 PC-16a 前引入 LTO/strip/依赖裁剪预算
	

________________


F. 对《gpt-6.3-完整检查报告》的独立复核意见
报告章节 / 结论
	独立复核立场
	复核依据与补充说明
	§1 保留总体架构、不重写
	支持
	10 crate 分层、强类型 IR、安全存储与双通道底座扎实，问题集中在集成顺序、并发仲裁与热点文件膨胀，无需重写。
	§3.1 主卡拓扑（41 卡、0 环 0 悬空）及台账冲突
	部分支持 + 1 项时效更正
	实测确认 docs/02 表头 21 与逐行 22 冲突、PC-21a 已合入 8656fbb 未更新、docs/01 停在 v1.2。更正：报告成文时 PC-19a 为 doing，但 12-13 21:24 所有者已终止旧轮，当前 PC-19a 已退回 todo。
	§3.2 需求覆盖表
	部分支持 + 补充遗漏
	整体方向准确，但漏报了：PC-18b 破坏 portable.rs 路径回归（REQ-18）、Linux 受限桥无法承载业务节点的顶层架构分裂（REQ-03/26/32）、REQ-33 分阶段耗时与重试链在 relay.rs 无数据源、REQ-20 本体已达 10.35 MB。
	§4.1 系统代理与监听顺序不一致
	支持
	源码核实 runtime_set 先切代理后调 sync_connection_relay，端口冲突时会误报 Ready，确为 P0 可靠性缺陷。
	§4.2 最低延迟缺窗口中位数
	支持 + 补充反例约束
	蓝图 v0.3 确有窗口中位数要求；但结合 E 段反例，实施 558b37a 引入了轮次语义（E-09-2）与 Degraded 拦截（E-09-7）两处新偏差，须先裁定。
	§4.3 / §4.4 / §4.5 探测重复构配置、16 槽位争用、桌面持锁探测
	支持
	源码链路属实，属于典型架构与并发短板，应优先于 UI 微优化整改。
	§4.6 TCP 建连前同步 await lookup_process
	支持
	实码确认在 forward 前阻塞等待，且非 Windows 仍承担无意义调度开销，移出关键路径收益高且风险可控。
	§4.7 Linux PC-19a R2 缺生产调用点、放行 CLOSING、恢复语义冲突
	支持 + 升级为顶层架构质疑
	报告指出的三处代码缺陷完全属实；但报告未点破更深层矛盾——即便补齐 R2 调用链，受限 Go 桥本身拒绝全部业务节点出站（G6），不解决路线分裂就无法交付 Linux 生产代理。
	§4.8 前后端 6 项命令属性漂移
	强支持（已独立实码核验）
	逐行核对 ui/src/api/contract.ts 全文，确认 REVISIONED_COMMANDS（21 项）与 QUERY_COMMANDS（17 项）确实遗漏全部 6 个日志命令，且 check-proto.mjs 无法捕获。
	§5.2 / §5.3 模块拆分与精简防御
	支持
	host.rs（11.7k 行）与 relay.rs 确需在热点稳定后按职责拆分；raw_fd_is_open 死桩与单节点重复构配置应清理；核心安全与原子恢复防线必须保留。
	§6.3 UI 查找微基准（50x 加速）
	证据不足
	纯 JS 查找微基准在典型 10～50 节点下节省 <0.5ms，未覆盖 SolidJS DOM 渲染、IPC 传输及每次 batch 触发的全量 groups_list，不能推导为用户可感知体验翻倍。
	§7.1 两倍性能目标定义
	部分反对
	① 以受控短连接 CPS ≥ 2.0x 作为「提高一倍」主定义存在指标错位风险（易靠去阻塞归因刷出 2x，不代表公网吞吐/首字节翻倍）；② 将「故障恢复时间缩短 50%」写入目标与已冻结 G5 参数直接冲突，须拆出另行裁定。
	§7.2 A/B/C 对照与采样方法
	支持
	A（裸 Xray）/ B（基线 pCryoxy）/ C（单优化候选）三组对照、交替采样、失败不剔除分母、分阶段时间戳防误减 P95 的方法论严谨、具备可验证性。
	§11 任务卡建议编号
	反对 1 处编号冲突
	建议新增的 PC-18b-fix1（缩短宿主锁）与 12-08 既有 PC-18b-fix1（portable.rs 路径修复 2efc399）重号，须更名为 PC-18b-lock。
	

________________


G. 回执元数据（按分模型提示词模板）
* 角色：F · 云端独立需求审核人
* 设备 / 身份：gemini-cloud / gemini@gemini-cloud~zhn-g-c
* 模型：Gemini Pro（云端高推理模式）
* 时间：2026-12-13 23:58 UTC+8
* 任务 ID：F（全项目需求覆盖与架构交叉审核）
* 核对 SHA：
   * agent-workspace：9fc478f4b830055f42876272c8f40f9af5735579
   * pCryoxy（main）：48ed4d081bc85d4fad689adf0be4d3f709cb5d55
   * 《gpt-6.3-完整检查报告.md》SHA-256：dedaf0056b67ab8a28c61c2eb22b54d53c9268ac75b5f468dd27fbfef47fc7c6
* 实测命令与退出码：无（云端只读审核，未运行本机编译/测试命令）
* 证据位置：Google Drive agent-workspace/cloud-inbox/cr-20261213-2358-gemini-cloud/
* 未测项 / 缺失材料：pCryoxy 默认分支视图不含 2b6b635 的 docs/audit.md、tools/check-cards.mjs 及 558b37a/60d5e50 源码 diff；未执行本机编译、测试、Gitleaks 或真机验证。
* 阻塞：无（需 GPT-6.3-astra 裁定 D-01～D-09 后指导下一轮编码）
* 下一责任人：antigravity@zhn-tbxg2iah-win~zhn-x-w（按 S5.4d 排他拉取本批次、核验同步至共享仓并回执）→ Mac VS Code GPT-6.3-astra（G 段设计与终审裁定）
