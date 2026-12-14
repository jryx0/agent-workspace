---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 返修件 v3 详证（四情形全表 · 回滚两值 · 认证验证 · 外发论证 · 断言全集）

依据 G 返修复审 06（`notes/2026-12-14-pCryoxy-G返修五项裁定与对照试验-hzh-mac-b.md` §06）五项定点补件。基座 60d5e50，锚点实查。

## §1 四情形状态与时限表（完整版）

| 维度 | S1 冷启 | S2 已运行复用 | S3 必须重建 | S4 停机/LocalProxy 化 |
|---|---|---|---|---|
| 触发 | open_daemon 后 RuntimeSet(SystemProxy) 首次启动 | 同端口 core_settings_set（不换端口）、RuntimeSet 切到 SystemProxy（核心已 Ready） | core_settings_set/apply_backup 换端口（:4635/:3730 停核点） | RuntimeSet Stop/切 LocalProxy |
| 旧核 | 无 | 有效 | 停止→重建 | 停止 |
| 旧监听 | 无 | 有效（keep 语义） | 拆除→重绑 | 拆除 |
| 旧内外映射 | 无 | 有效 | 重建（新 inner 端口） | N/A |
| 旧代理注册表值 | 未写 | 可能已写（owned） | 已写（old_port） | 已写 |
| 恢复依据（proxy_recovery+transition）落盘时机 | 写代理前 | 写代理前 | **停核前**（修正 v2） | 已有（S4 用其恢复） |
| 验证对象 | 新链（V1 认证+V2 nonce） | 旧链（V1+V2 经旧链） | 新链（V1+V2 经新核新映射） | 无需验证（恢复事务） |
| 代理写入时机 | 验证通过后 | 验证通过后 | 验证通过后 | 恢复（写回原值） |
| 读回+确认指针 | 是 | 是 | 是（清 transition） | 是（清 recovery） |
| Ready 发布 | 确认指针成功后 | 同 | 同 | N/A（Stopped） |
| 旧资源释放 | N/A | N/A | 确认后 | 停核后 |
| 总预算（单调时钟） | 5s | 5s | 30s（回滚预留 5s，破坏性切换 ≤25s） | 5s（并入既有 8s 停机截止） |
| 阶段上限公式 | min(剩余预算, 局部上限) | 同 | 同 | 同 |
| 预算耗尽终态 | 停机优先（8s 截止，走 S4） | 恢复原值+维持旧链 | 停机优先（8s 截止） | Failed+报告 |
| 中断如实报告 | N/A（无旧流量） | 零中断（复用验证） | 有中断（秒级，日志/交接如实） | 有中断（Stop 语义） |

局部上限明细：V1 协议握手+认证 ≤1s；V2 nonce 往返 ≤1s；写注册表+读回 ≤1s；指针落盘 ≤1s；S3 停核 ≤5s（复用 rpc deadline）、起新核 ≤20s（startup deadline 既有）、拆/绑监听 ≤2s。S3 各段相加局部上限 31s < 30s 总预算——**当各段耗尽局部上限时按总预算截断**（min 公式生效），走停机终态，不以局部上限相加超总预算。

## §2 O-3 三层处置细化

1. **对账（dispatch 尾部 sync_connection_relay）失败**：relay.sync 返回 false → 不立即撤 Ready（可能短暂端口冲突）→ 触发单次限时重验：重绑失败监听（有界）+ V1 验证（仅受影响入口）→ 总 2s。
2. **重验通过**：恢复 Ready，日志记录对账失败事件（计数）。
3. **重验失败（确认失效）**：
   - LocalProxy：status → 非 Ready（显式失败，G「LocalProxy 显式失败」）；
   - SystemProxy：读当前注册表值判所有权——==owned（本实例所写）：有界恢复（写回 proxy_recovery 保存值，复用 restore_owned_proxy 语义但**保全依据直到恢复成功**）；==外部值：失权不覆盖，status→Failed，DiskMemoryDiverged；
   - 恢复失败：依据不清、Failed、明确错误码（PermissionDenied 或 DiskMemoryDiverged）。
4. **转换期旧端口保护**（S3）：旧监听拆除时机的三重前置：①transition 已落盘（崩溃可恢复）；②新链已验证（有可用替代）；③确认指针成功（代理已指新值）。三条件齐备才实际 abort 旧监听任务。此前旧监听保持 accept（流量经已停旧核会被拒——如实中断，但端口不被外部进程抢占导致恢复歧义）。

## §3 回滚两值区分（G 补件 4 完整落地）

**两个「恢复」的语义区分**：
- `restore_owned_proxy`(:5058)=**恢复用户接管前原值**（previous_proxy）+清依据——仅用于：S4 停机、F 终态（放弃接管）。G 原文「写回接管前保存值，还会清恢复依据」。
- **运行中换端口失败回滚**=回到旧链运行态（代理指 old_port）——语义不同，不能直接调 restore_owned_proxy（那会恢复到「接管前用户原值」而非「我们写的 old_port 值」）。

**S3 失败回滚序列**（新顺序）：
```
失败检测（任一步）
→ 保全恢复依据（不清 proxy_recovery/transition）
→ 判定回滚方向（见 §3 F3 三分支）
→ 回建旧核（rollback_core_settings 既有结构：旧配置 configure+start）
→ 重绑旧监听（同端口差集 rebind）
→ 实际请求重验（V1+V2 经回建旧链）
→ [重验成功] 改写代理至 old_port（system_proxy(old_port)）→ 读回 → 清依据 → 恢复 Ready
→ [重验失败] 撤就绪 + Failed + DiskMemoryDiverged + 保全依据 + 报告（禁止误发成功）
```

**F3 确认写盘失败的三分支回读判定**（G「回读判定新、旧或未知」）：
- 读注册表 == system_proxy(new_port) → 新值已生效：保留新链（已验证），仅补落盘（重试 write_pointer 一次，失败→state_diverged，等冷启恢复）；
- == system_proxy(old_port) → 旧值仍在：走完整回滚序列；
- 其他值 → 未知/外部改值：停止自动恢复+DiskMemoryDiverged+报告（W5/W6 断言口径）。

**v2 矛盾修正记录**：v2 §2 情形三将「落 transition」排在「停旧后」，而 §4 F1 假定「transition 已落（情形三）」——两处不一致。v3 统一：**先落恢复依据（停核前），再做破坏性切换（停核/拆监听）**。F1 终态矩阵相应修正：情形三 F1 时 transition 必然已在盘。

## §4 F1–F4 终态矩阵（v3 修订版）

| 失败点 | 注册表 | 指针 | 内存 | 核/监听 | 错误码 |
|---|---|---|---|---|---|
| F1 接管前（验证失败/写前核失败/外部抢改） | 未触碰 | S3：依据已落（含 transition）；S1/S2：未落 | Starting | S3：回建旧链（依据保全）；回建失败=Failed | CoreUnavailable/PermissionDenied/DiskMemoryDiverged |
| F2 写后（write 失败/读回不符） | 三键写回滚尽力恢复 | 依据在 | 回滚中 | S3：拆新绑→回建旧链 | PermissionDenied |
| F3 确认写盘失败 | 三分支判定（§3） | 旧（含 transition） | 按 | 新链存活（已验证） | DiskMemoryDiverged（新值分支：补落盘重试） |
| F4 回滚本身失败 | 保持现状（不强行覆盖） | 如实 | state_diverged、Failed | 尽力清理+如实上报 | DiskMemoryDiverged+「代理可能仍指向本应用端口」警示 |

## §5 验证协议与外发论证（G 补件 5）

**V1 认证协商**（实查 config.rs:626-683 依据）：业务入口 `user-socks`（host.rs core_inbound_configuration 生成）在 `has_lan_auth` 时携带 `auth_credentials`（config.rs:651-667 读取并生成 accounts + auth:"password"）。因此 V1 必须按 SOCKS5 RFC1929 完整流程：
```
客户端 → [05 01 02 00]（声明支持 GSSAPI/用户名密码/无认证）
核心   → [05 02]（要求用户名密码）或 [05 00]（无认证）
[认证分支] 客户端 → [01 ULEN USER PLEN PASS] → 核心 → [01 00]（成功）
```
- 夹具凭据：测试专用（test- 前缀 tag 体系内），非生产凭据；
- 断言：无认证方法协商（仅 `05 01 00`）对认证入口必须失败（W15）。

**V2 经核往返**：
- 目标：`127.0.0.1:echo_port`（测试内起本地 echo 源，回显收到的字节）；
- 请求数据：接管 nonce（每次事务唯一 u64）+ magic（`PCRYOV2`）；
- 路由论证（外发防护核心）：echo_port 是**测试专用回环目标**，核心配置中该目标的路由经 probe 体系隔离（lib.rs:767-804 probe 路由 tag `probe/{revision}`，绑定 probe inbound 的 tag 规则）——验证流量不会进入业务出站池；
- 生产默认无该 echo 服务（echo 源由测试夹具起停），故生产路径无「为验证放宽直连」——业务默认拒绝规则不变；
- W23 静态断言：`core_inbound_configuration` 输出的 InboundSpec tag 均以 `user-` 开头，无 `test-` 前缀（测试注入与生产生成源隔离的证据）。

**空池默认拒绝（W17）**：无业务节点时核心出站为 sys/reject（G5 既有）。V2 到 echo_port 的 CONNECT 若被策略拒绝（代理链路本身正常但目标被拒）→ 验证层须区分：SOCKS5 响应码 `01`（一般性失败=策略拒绝，链路 OK）vs TCP 层连不上（监听/链路故障）。断言：空池状态下验证「链路在但目标被拒」为**预期行为**，不误判为链路故障；错误码与状态分层报告。

**旧端口被占（W16）**：S3 拆旧监听前（或 S1 绑新监听时）bind 失败 → 判定端口被外部占用：不误认旧链（读注册表判所有权）、不覆盖外部值、按外部改值口径终止事务+报告。

## §6 新增断言全集（W15–W23，接 v2 W1–W14）

| # | 场景 | 注入 | 断言 |
|---|---|---|---|
| W15 | 认证入口 | lan_auth=true 夹具 | V1 完整认证子协商成功；无认证协商（仅 05 01 00）失败；认证错误凭据失败 |
| W16 | 旧端口被占 | 夹具预占旧端口 | 事务终止；不覆盖外部值；不误认旧链；错误码 DiskMemoryDiverged |
| W17 | 空池默认拒绝 | 无节点配置 | sys/reject 生效；「策略拒绝」≠「链路故障」分层断言；不误判 |
| W18 | F3 回读三分支 | write_pointer 注 IO 失败 × 注册表三态（new/old/external） | 三分支各自终态正确（新→补落盘；旧→回滚；外部→停自动恢复） |
| W19 | 旧链指回前置 | 换端口失败回滚 | 依据未清+旧核回建+重验成功三条件齐备才指回 old_port；缺任一=撤就绪+报告 |
| W20 | 转换期端口保护 | S3 各步骤注入 | transition 落盘前旧监听不拆；确认前代理不指新值；被指向端口不被无保护释放 |
| W21 | O-3 撤 Ready | 对账失败→重验失败 | 撤 Ready；SystemProxy 有界恢复/失权不覆盖；恢复失败保全依据+Failed |
| W22 | 停机优先 | 30s 预算耗尽 | 走 S4 停机（8s 截止）；无半就绪态终局 |
| W23 | 测试豁免隔离 | 静态检查 | core_inbound_configuration 无 test- tag；生产配置路径不含测试直连路由 |

## §7 实施映射（获批后）

- S1/S2 接管事务主体落在 runtime_set（4947 Start 分支）与 core_settings_set（4531 非换端口分支）；
- S3 落在 core_settings_set/apply_backup 换端口分支（4628/3730 停核点前后重排）；
- S4 落在 RuntimeSet Stop 分支（5022 顺序修正）与 stop_public（1289）；
- O-3 对账哨兵落在 sync_connection_relay（1268）；
- 时限框架：RuntimeHost 内存字段（Instant 锚点+预算），不进持久化；
- 验证协议 V1/V2 实现：host.rs 内私有函数（测试用 Mock backend + 回环夹具），SOCKS5 客户端最小实现（std::net，无新依赖）；
- 全部 W1–W23 内联于四文件 tests 模块。

## §8 与 G 裁定原文逐条对照（自检）

| G 原文要点 | v3 落点 |
|---|---|
| 「不要求双核心或零中断，不另立卡」 | O-2 撤销双核方案；S3 如实中断 |
| 「冷启、停机、同端口重配不能共用旧链已在服务」 | 四情形 S1-S4 划分 |
| 「避免把切换到 LocalProxy 写成再次接管」 | S4 定义为恢复事务 |
| 「必需监听失效一律撤销 Ready，区分短暂与确认」 | O-3 三层（重验 2s→撤 Ready→有界恢复） |
| 「不能把注册表长期指向死端口」 | O-3 SystemProxy 分支处置 |
| 「转换期间不可让仍被代理指向的旧端口无保护地释放」 | W20 三重前置 |
| 「只接受 5 秒和 30 秒」「单调时钟绝对截止」「回滚预留」 | O-4 双预算+Instant+5s 预留 |
| 「明确停机优先并沿用现有 8 秒总截止」 | W22 |
| 「不得用逐步骤重置计时」 | 单调时钟锚定一次 |
| 「回滚必须分清两个值」 | §3 语义区分+S3 回滚序列 |
| 「统一为先落恢复依据，再做破坏性切换」 | S3 顺序修正+v2 矛盾记录 |
| 「F3 不得假设失败必然留下旧指针，回读判定」 | F3 三分支 W18 |
| 「plugin-xray 认证入口，无认证协商不足以覆盖」 | V1 RFC1929+W15 |
| 「旧端口被占、默认拒绝、无可用业务节点夹具」 | W16/W17 |
| 「nonce 回显只证收发，仍需证实正确核心和映射」 | V2 probe 路由 tag 论证+nonce 核对 |
| 「说明已有路由如何保证本地验证不会外发」 | §5 外发论证 |
| 「测试专用直接路由不得变成生产默认豁免」 | W23 静态断言 |
