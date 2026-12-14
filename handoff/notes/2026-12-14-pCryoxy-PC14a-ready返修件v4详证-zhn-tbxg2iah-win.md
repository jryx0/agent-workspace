---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 返修件 v4 详证（生产/测试调用路径 · 协议判据 · F3 二维矩阵 · 时限 · 断言）

依据 G 复核调度接力 §06（`handoff/notes/2026-12-14-pCryoxy-G复核调度接力与平台返修-hzh-mac-b.md`）。基座 60d5e50，以下所有行号均现场实查核对。

## §1 完整状态表（四情形五分支）

| 维度 | S1 冷启 | S2 已运行复用 | S3 必须重建 | S4a 停机 | S4b 切 LocalProxy |
|---|--- scheduler running | 核(可能)运行 | scheduler running | 核运行 | 核运行 |
| 旧监听 | 无 | 有效(keep) | 拆除→重绑 | 拆除 | **保留** |
| 旧内外映射 | 无 | healthy | 重建(新 inner) | N/A | 保留 |
| 旧代理注册表值 | 未写 | owned | old_port | owned | owned |
| 恢复依据落盘时机 | 写代理前 | 写代理前 | **停核前**(v3 序已合规：:4628 先写 transition 再 :4635 停核) | 已有 | 已有 |
| 验证方式 | 三核验证 | 三核验证+监听归属 | 三核验证(经新链) | 无需 | 本地链重验 |
| 代理写入时机 | 验证通过后 | 验证通过后 | 验证通过后 | 恢复原值 | 恢复原值 |
| 读回+确认 | 是 | 是 | 是(清 transition) | 是(清 recovery) | 是(清 recovery) |
| Ready 发布 | 确认指针成功后 | 同 | 同 | N/A | 确认后 |
| 预算 | 5s | 5s | 25s+5s=30s | 5s | 5s |
| 耗尽终态 | 停机优先(走 S4a) | 源值+维持旧链 | RollbackExhausted+保全依据 | Failed | 保留接管警示+报告 |
| 中断 | N/A | 零中断 | 有中断(如实) | Stop 语义 | 无中断(继续转发) |

**S2 复用四依据（G「列明复用成立条件」）**：① `scheduler.running()`（host.rs:4979 前的 start 状态机）为真且 status ∈ {Ready, Starting 完成后}；② 内核配置快照含预期 inbound（tag/port/protocol/auth 与 settings 精确匹配——不因「同端口」直接判复用）；③ `sync_connection_relay`(:1268) 最近一次对账 healthy（内外映射差集为空）；④ 每个预期监听端口实际 LISTEN 归属本进程（或 Mock 树下 Mock 归属）。四者全成立→S2；任一不成立→转 S3 重建。

**S3 主路径预算 25s 分解（修正 v3「31s<30s」错误说法）**：停核 4s（scheduler.stop 既有 rpc deadline）+起新核 15s（startup deadline 既有）+拆/绑监听 2s+V1 握手/认证 1s+三核验证(含读回) 2s+确认指针 1s = 25s。回滚预留 5s。**5s 不保证最坏 20s 的核心重启**——超限时不再假装回滚完成，落 RollbackExhausted 明确失败：保全依据、状态 Failed、警示「代理可能仍指向本应用端口」、报告错误码 RollbackExhausted。阶段上限=min(剩余预算, 局部上限)，单调时钟（Instant 锚定一次）绝对截止。

**外部停机请求抢占**：S3 进行中收到 RuntimeSet(Stop) → 取 min(S3 剩余截止, 停机截止) 为新截止，按停机事务优先处置（恢复依据已在盘，走 S4a 路径恢复原值）。重叠时更早截止优先。

**S4b 细化（G「不能与 Stop 共用一律停核终态」）**：切 LocalProxy = 「恢复事务+保留服务」：① 读注册表判所有权，==owned → 恢复系统原值(restore_owned_proxy 语义+清 recovery)（==外部值 → 失权不覆盖，仅清 transition/内指针，报告）；② **核心与监听全部保留**（scheduler 不 stop、listeners 不 abort）；③ 对每个保留监听做本地链重验（V1 无认证协商经 user-socks →三核验证轻量版）；④ 重验全过→ Ready(LocalProxy)；任一失败→显式失败状态+报告（不静默假装服务仍在）。旧端口保留期间：外部再请求 SystemProxy → 明确拒绝或仍由旧链服务，**不转内端口**。

## §2 生产侧三核验证（G「明确区分生产监听归属/端口映射/协议/核心状态验证，与受控环境端到端取证」）

生产侧不做端到端业务流量验证（生产无 echo 源，探测路由只匹配 probe-socks 入口，业务入口流量不经 probe 出站——见 §4 论证）。生产侧验证为三步只读核对，任一失败即不接管：

1. **配置语义核对**：启动后从 scheduler 拉取内核配置快照，逐字段核对 InboundSpec（tag/port/protocol/auth_credentials 挂载）与 settings 预期一致（对 60d5e50 host.rs:5585 core_inbound_configuration 的静态调用路径）。
2. **核心状态核对**：scheduler.running() && status==Ready（不含 probe 请求）。
3. **监听归属组合**：对每个预期端口做 TCP bind(0.0.0.0:{port}) 试探——成功绑定=无监听（失败即证端口 LISTEN），再以本进程监听表核对归属；三种组合：{bind 失败+归属本进程}=监听有效；{bind 成功}=配置与实际不符→不接管；{bind 失败+归属不明}=端口被外部占用→按外部改值口径终止（W16）。

**生产侧零业务流量、零外发**：三核验证无 CONNECT 请求、无真实网络出站。G「不能证明时不接管」落地：组合不足即 fail-fast，不依赖探测路由假设。

## §3 测试侧端到端取证（受控环境专用）

测试侧在 Mock 出站树下起本地回环 echo 源（127.0.0.1:echo_port），业务入口（user-socks/user-secondary/user-lan 按配置逐个）发真实 SOCKS5 CONNECT 到 echo_port，断言：① 响应帧完整；② echo 载荷 nonce+magic 回显一致；③ Mock 出站（及模拟外网 socket 计数器）**零外发**——出站目标白名单仅含回环 echo_port（W23 测试侧断言）。新旧核可区分：Mock 出站记录经手请求的核代次，echo 载荷含 revision 字段，回显一致即证「抵达预期新核的映射」（G「可区分新旧核心的回环目标」）。

## §4 协议判据（G 缺口 2 全量修正）

**v3 帧错误修正**：v3 写 `[05 01 02 00]`（NMETHODS=1 却跟两个方法字节）——错误。正确帧：
- 客户端方法协商：`[05 NMETHODS METHODS...]`，如支持 2 方法 → `[05 02 02 00]`（NMETHODS=2，方法 02+00）；仅无认证 → `[05 01 00]`。
- 核心选择：`[05 00]`（无认证）或 `[05 02]`（用户名密码）。
- RFC1929 认证子协商：`[01 ULEN USER PLEN PASS]` → `[01 00]`（成功）。

**按真实配置选择认证方式（认证入口不得降级）**（实查 host.rs:5585–5661）：`user-socks` 固定 `auth_credentials: None`（无认证协商 `[05 01 00]`）；`user-secondary` 同样无认证（SOCKS 或 HTTP 按 secondary_protocol）；`user-lan` 仅 `lan_auth_enabled=true` 时挂凭据（RFC1929 完整子协商）+验证须用真实 lan_username_ref/lan_password_ref；`probe-socks` 独立（probe_only/probe_credentials，tag 不以 user- 开头）。V1 按入口配置选方式——认证入口不得用无认证降级通过（W15 断言：对 lan_auth 入口发 `[05 01 00]` 必须失败）。

**SOCKS reply 01 分层（G「01=一般失败，不能据此签署策略拒绝或链路健康」）**：收到 01 的语义=「握手完整走完、核心有应答、一般性失败」。我们的判据改为：
- **策略拒绝证据** = 握手完整（方法协商+认证成功+CONNECT 帧送达）**且**收到 reply 01 **且**配置路径证据（内核配置中该目标路由规则指向 sys/reject 出站——测试侧从 Mock 配置树断言）三条件齐备。三者缺一（例如监听层直接 RST、认证失败、超时无应答）→ 判「链路/认证/监听故障」，不是策略拒绝。
- **链路健康** 单独以「握手完整+预期应答」为据；01 不单独签署任何结论（W17 断言分层）。

**HTTP 入口判据（补 HTTP 分支）**：user-secondary 为 HTTP 时：发 `CONNECT host:port HTTP/1.1`，断言 `200 Connection established`（成功）或按 RFC 7231 分类：4xx（客户端/策略）与 5xx（代理侧故障）分层，连接被拒/TCP 层失败为链路故障。认证（如启用）按 Proxy-Authorization 头协商。

**W23 修正（v3 断言必失败）**：原「所有 tag 以 user- 开头」改为精确白名单断言：`core_inbound_configuration` 输出 tag ∈ {user-socks, user-secondary(仅 secondary_enabled), user-lan(仅 lan_port_enabled), probe-socks}，无任何 test- 前缀 tag；probe_credentials 仅为 probe-socks 挂载；auth_credentials 仅为 user-lan 挂载（按设置）。W15 认证断言改用真实凭据挂载路径（lan_username_ref/lan_password_ref），不用测试硬编码凭据冒充生产入口。

## §5 回滚与恢复依据（G 缺口 4 全量修正）

**v3 错误修正——回滚成功不能清 proxy_recovery**：v3 §3 回滚序列「[重验成功]→清依据」错误。回滚到旧链≠结束接管——代理仍指向本应用端口（old_port），**recovery 必须保留直至最终停止接管**。修正序列：
```
S3 任一步失败
→ 保全 proxy_recovery 与 transition（两者都不清）
→ F3 判定方向（§6 二维矩阵）
→ 回建旧核（旧配置 configure+start，受回滚预算约束）
→ 重绑旧监听（同端口差集 rebind）
→ 重验旧链（V1 经旧链 user-socks/secondary/lan 按配置）
→ [成功] 改写代理至 old_port → 读回 → 仅清 transition → 恢复 Ready（recovery 保留）
→ [失败/超限] RollbackExhausted：撤就绪+Failed+保全依据+警示「代理指向本应用端口」+报告
→ [此后最终停机] 走 S4a：恢复用户原值（此步才清 recovery）——W25 断言
```
**W25（新）**：S3 回滚成功（Ready, 代理指 old_port, recovery 在盘）→ 随后 RuntimeSet(Stop) → 断言：恢复用户接管前原值成功、recovery 清除、停核、拆监听。证明「回滚后再停机仍能恢复用户原值」——v3 因回滚阶段已清依据，此路径无法恢复（G 点名缺口）。

## §6 F3 二维回读矩阵（G「F3 同时回读磁盘指针和注册表，明示新旧不一致、不可读、外部抢改时的安全终态」）

**v3 错误修正——不能从注册表倒推磁盘**：F3（确认写盘失败）时须**同时读两个源**：磁盘指针文件（persisted state 的 proxy_transition/proxy_recovery 字段）与注册表三键值。二维矩阵取关键格（完整 5×4=20 格见断言 W18，此处列判定规则）：

| 磁盘指针 | 注册表 | 判定 | 终态 |
|---|---|---|---|
| new | new | 一致已提交 | 新链保留（已验证），仅补落盘重试 |
| new | old | 不一致 | **停自动恢复**+DiskMemoryDiverged+报告（不猜方向） |
| old | old | 一致未提交 | 走完整回滚序列（§5） |
| old | new | 不一致 | 停自动恢复+报告 |
| 任一不可读 | 任意 | 不可读 | 停自动恢复+DiskMemoryDiverged+保全现状+报告（不强行覆盖） |
| 任意 | 外部值(≠new/old) | 外部抢改 | 失权不覆盖+停自动恢复+报告 |

规则：注册表显示 new **不能**推定磁盘已确认（v3 缺口：从注册表倒推磁盘）；两源不一致一律停自动恢复+报告，禁止自动二选一。W18 断言按此 5 关键格×各自终态。

## §7 与 G §06 六缺口逐条对照（自检）

| G 原文要点 | v4 落点 |
|---|---|
| 「W23 假定所有标签以 user- 开头会直接失败」 | §4 W23 精确白名单（实查标签集含 probe-socks） |
| 「探测路由不能证明业务入口会抵达本地回显服务」 | §2/§3 生产/测试分离：生产三核零流量，测试业务入口 CONNECT+回环取证 |
| 「交出生产侧不会外发的完整调用路径及失败判据」 | §2 三步只读核对+组合不足即不接管 |
| 「不能证明时不接管」 | §2 fail-fast |
| 「协商帧声明一个方法却跟了两个方法字节」 | §4 帧修正（[05 02 02 00]） |
| 「按真实配置选择认证方式，认证入口不得降级」 | §4 按入口配置选方式+W15 |
| 「reply 01 不能据此签署策略拒绝或链路健康」 | §4 三条件齐备+分层 |
| 「HTTP 分支也须覆盖」 | §4 HTTP CONNECT 判据 |
| 「切为 LocalProxy 须恢复系统原值、保留或重验本地链」 | §1 S4b+重验 |
| 「不能与 Stop 共用一律停止核心的终态」 | S4a/S4b 拆分 |
| 「不能按同端口直接判为复用，列明复用条件」 | §1 S2 四依据 |
| 「旧端口保留期间只能明确拒绝或仍由旧链服务」 | §1 S4b 尾 |
| 「仅清过渡标记，必须保留最初的 proxy_recovery」 | §5 修正+W25 |
| 「验证回滚后再停机仍能恢复用户原值」 | W25 |
| 「F3 同时回读磁盘指针和注册表」 | §6 二维矩阵 |
| 「不能从注册表倒推出磁盘已确认」 | §6 规则 |
| 「W18 不能仅枚举三个注册表值」 | W18 二维 5 关键格 |
| 「31 秒小于 30 秒的说法错误」 | §1 预算修正 |
| 「S3 主路径最多 25 秒，后 5 秒为回滚预留」 | §1 25s+5s |
| 「超限应落明确失败及保全状态」 | RollbackExhausted 终态 |
| 「W22 不得在 30 秒耗尽后重置为又一段 8 秒」 | W22 修订 |
| 「外部停机请求按既有停机截止优先，重叠时取更早截止」 | §1 抢占规则 |
| 「以可控时钟覆盖截止前后及停机抢占」 | W22 断言 |
| 「下一次仅提交更正的状态表、实际调用路径、W15/W17/W18/W22/W23 和两条断言」 | §1 状态表+§2/§3 调用路径+§6/§8 断言（W24/W25 两条新断言） |

## §8 断言修订与新增总表

| # | 修订内容 | 断言 |
|---|---|---|
| W15 | 帧修正+按真实配置选认证方式 | 无认证方法（[05 01 00]）对 lan_auth 入口必须失败；RFC1929 完整子协商按入口配置；错误凭据失败 |
| W17 | reply 01 三条件分层 | 策略拒绝=握手完整+01+sys/reject 路径证据三者齐备；缺任一判链路故障；不误判；HTTP 分支分层 |
| W18 | 二维回读矩阵 | 磁盘×注册表 5 关键格（§6）各自终态；不一致/不可读/外部抢改格均停自动恢复 |
| W22 | 耗尽不重置 | 30s 耗尽后不再追加 8s 窗口（单截止）；停机重叠取更早；可控时钟（注入时钟）覆盖截止前/后/停机抢占三态 |
| W23 | 精确白名单 | tag∈{user-socks,user-secondary?,user-lan?,probe-socks}，无 test-；凭据挂载位置断言；测试侧 Mock 出站白名单仅回环+零外发计数 |
| W24（新） | S4b LocalProxy 继续服务 | 切 LocalProxy：系统原值恢复+核心/监听保留+本地链重验全过+继续转发（echo 回显）；任一失败显式失败不静默 |
| W25（新） | 回滚再停机 | S3 回滚成功→Stop：用户原值恢复成功+recovery 清除+停核拆监听（证明依据链完整） |

W1–W14（v1/v2 基线）与 W16/W19/W20/W21（v3）维持不变，全矩阵 W1–W25。

## §9 实施映射（获批后，不变项略）

- S4b 落在 RuntimeSet 切 LocalProxy 分支（与 Stop 分支分离，不再共用终态）；
- F3 二维回读：读回路径扩为磁盘指针+注册表双源（host.rs 现有 read 辅助+注册表读取既有封装）；
- 可控时钟：测试注入 clock（trait Clock 抽象或泛型注入，白名单内最小接口，不加新依赖）；
- 其余同 v3 §7（runtime_set:4947/core_settings_set:4531/apply_backup:3607/stop_public:1289/sync_connection_relay:1268 锚点不变）。

## §10 边界与承诺

- 仅提案，不写产品代码、不写真实系统代理、不占 host.rs 实施窗口（与 PC-09-fix2 串行维持）；
- 白名单四文件（H/{host,relay,system_proxy,recovery}.rs）+内联测试不变；
- 若 G 认为需跨四文件改配置/路由才可完成业务入口端到端验证——v4 不预设此路径：测试侧经 Mock 出站树即可取证（§3），**不新增业务直连豁免**；生产侧仅三核只读核对。若确需最小接口变更，将另交最小接口提案待裁定，不在本件夹带。
