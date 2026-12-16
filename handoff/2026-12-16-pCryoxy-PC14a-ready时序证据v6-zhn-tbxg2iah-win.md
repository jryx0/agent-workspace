---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 时序证据 v6（四组最短时序与观测断言）

依据 G 五卡复审 §06 裁定（`handoff/notes/2026-12-16-pCryoxy-G五卡复验证据与接口裁定-hzh-mac-b.md`，344b5da）：「仅补上述冷启、同端口隔离、提交中断、阻塞停机的最短时序与观测断言，指出现有接口可证明的界限。若底层阻塞无法取消，单列需要的最小接口和责任人。」基座 60d5e50，全部行号实查。不重写 W1–W25。

## §1 冷启时序（v5 §4 顺序修正）

G 点名：v5 漏写「代理前持久化原值、确认指针后才发布 Ready」；现状 host.rs:4975–5008 为先 Starting 再 start、写代理后才在内存存原值、:5004 已置 Ready、:5007 才写指针、:5010 并非就绪发布点。候选监听须由**现有资源持有者**（recovery.rs:150–170 建立的 relay，经 rewrite_inbounds 持内部端口映射）绑定后再核验，消除「Starting 须先有 guards 而 guards 又依赖先绑定」的循环。

**修正后时序**（每步含注入点与观测）：

| # | 步骤 | 现有接口 | 注入失败 | 观测断言 |
|---|---|---|---|---|
| C1 | scheduler.start（Starting） | host.rs:4975 状态机+recovery.rs 启动链 | start 失败 | Failed；未绑定任何监听；零注册表写入 |
| C2 | relay 绑定候选监听 | ConnectionRelay 现有 sync/绑定（现有持有者，非新结构） | 绑定失败 | Starting 终态 Failed；被外部占用的端口报告 DiskMemoryDiverged；**通配 bind 失败不作端口被占唯一判据**（Winsock 权限/网络原因，G 裁定 1 采纳口径） |
| C3 | 确认入口（guards 核验） | 任务存活（task.is_finished 同 relay.rs:1071 判据）+转发目标+核心代次（current_stamp）+协议应答（production_verify_socks/http：认证应答后即中止，不发 CONNECT） | 任一核验失败 | 未写代理、未发布 Ready；未就绪期普通流量为零 |
| C4 | 恢复依据持久化 | write_pointer 落 proxy_recovery 原值（**先于写代理**，修正现状 :4987–5000 顺序） | 落盘失败 | Failed+DiskMemoryDiverged；注册表未触碰 |
| C5 | 核当前所有权 | proxy.read() 三态 | 外部值/不可读 | 失权不覆盖；停止接管+报告 |
| C6 | 写入并读回 | proxy.write+read（system_proxy.rs:24–31 三协议串） | 写失败/读回不符 | 回滚 C4 依据；不发布 Ready |
| C7 | 确认指针 | write_pointer 全量（含 connection_mode） | 落盘失败 | F3 二维回读判定（v4 §6 矩阵不变） |
| C8 | 放行普通流量并发布就绪 | status=Ready+sync_connection_relay 对账（:1268 在 Ready 才 sync） | — | Ready 后 relay 对账 healthy；`relay_failed` 置位 |

**界限**：C2 由现有 relay 持有者完成（G「候选监听必须由现有资源持有者绑定后再核验」）；C3 协议应答仅本地协商（认证应答中止点）；C8 后才放行普通流量（Ready 发布与放行同点，修正 v5 §4 未明写此步）。

## §2 同端口隔离时序（G 裁定 2）

G 点名：relay.rs:967–974 按外部端口复用内部端口；:1057–1076 匹配实际地址+内部端口+任务状态；:1201–1224 接收后直接转发。**若只把旧端口加入期望集，同端口重建时旧任务会把普通请求交给刚占用同一内部端口的未验证新核心**。即使外部端口未变，改变监听地址（allow_lan 切换 UNSPECIFIED/LOCALHOST）也可触发撤销。

**三态区分时序**（取代 v5 §2「期望集合并」方案）：

| 状态 | 旧绑定 | 普通流量 | 受控验证流量 |
|---|---|---|---|
| T1 已验证旧链（S3 前/回滚后） | 旧任务活跃 | 旧链服务（如常转发） | 允许 |
| T2 切换中（新核已起、验证未完） | 旧任务存活但**挂起转发**（closing 信号或连接级拒绝） | **一律拒绝**（防排队连接换代后错误放行） | 仅 guards 核验经新内部端口 |
| T3 已提交新链（确认指针后） | 旧任务已撤销（:1057–1076 差集） | 新链服务 | 允许 |

**观测断言**：
- A1（G 点名主断言）：T2 状态下发普通回环请求→**未确认新核的普通请求数为零**（连接被拒/挂起，不达新内部端口）；
- A2 同端口换认证（transition 不落：:4608 三条件不满足主端口改变）→走 recovery 依据+S3 三态；注册表值不变，以核心代次+监听归属辨新旧（v5 §5 已立，此处复核 relay 内部端口映射在新核 configure 时重建）；
- A3 地址变化（allow_lan 切换）→:1057–1076 按实际地址差集撤销旧绑定→T2 起 LOCALHOST/UNSPECIFIED 新绑定→三态时序同上；
- A4 旧核在切换中退出→旧任务 is_finished→T1 失效→旧端口仅拒绝（不转内端口）；无法保留→先按所有权恢复用户原值并读回，失败停止破坏性动作。

**内部端口隔离机制**（T2 核心）：新核 configure 时 relay 为新配置分配**独立内部端口组**（inner_port 按 external 映射表 :967–974，重建时新表项与新核绑定）；T2 旧任务持有的旧内部端口与未验证新核端口不同→旧任务转发目标仍是旧核（已停）→如实失败；新核端口仅在 T3 后进入期望集。**期望集合并方案撤销**（G 裁定 2 采纳前的 v5 §2 方案作废）。

## §3 提交中断时序（G 裁定 3）

G 点名：host.rs:4608–4635 保存过渡端口，:4664–4687 可先改代理再提交新配置——**此刻中断，注册表可能是 new，磁盘仍只有旧配置**。persistence.rs:120–158 schema_version 仅表示格式，transition 只有两个端口，内存代次重启后无法作证。**持久状态须核 config_revision、snapshot、vault_version、实际配置与恢复依据。禁止凭注册表选新链**。windows.rs:38 既有 recover_proxy 走 host.rs:1757–1765 原值恢复，优先保留该语义。

**中断窗口时序**：

| 窗口 | 磁盘 | 注册表 | 崩溃恢复动作（保留 windows.rs:38 语义） |
|---|---|---|---|
| W-a :4628 transition 落盘前 | 旧配置，无 transition | old | 冷启正常（旧配置） |
| W-b transition 落盘后、:4666 写代理前 | 旧配置+transition{old,new}+recovery 原值 | old | recover_proxy：恢复原值+清依据+正常冷启（旧配置） |
| W-c 写代理后、commit 前（G 点名窗口） | 同 W-b | **new** | recover_proxy：恢复原值+清依据；**不从注册表 new 推定新链**；正常冷启从磁盘旧配置重新验证启动 |
| W-d commit 后（含 write_pointer :4687 段） | 新配置+transition+recovery | new | 冷启读新配置；按新配置正常验证启动；transition 清理逻辑按已提交处理 |

**观测断言**：
- B1 W-c 注入（写代理成功+commit 前进程终止）→重启后注册表读到 new、磁盘指针读旧配置+transition→**必须恢复原值**（不以注册表选新链）；
- B2 持久证据核验：load_pointer 后核对 config_revision、snapshot、vault_version、core_settings（实际配置）、proxy_recovery 一致组；不可读/不一致→保全现状+DiskMemoryDiverged+报告（不猜方向）；
- B3 recover_proxy 保留语义验证：recovery 存在→恢复原值→write_pointer（host.rs:1757–1765 顺序不变）；外部值→失权不覆盖+仅报告；未知→保全依据+报告；
- B4 后续只允许从一致的已提交配置重新验证启动（W-d 后新配置、W-a/b/c 后旧配置），验证即 §1 C1–C8 全序。

**同端口特例**（transition 不落时）：W-b/c 无 transition 佐证，仅 recovery 原值在盘→恢复原值+旧配置冷启（注册表值本身未变，无歧义）。

## §4 阻塞停机时序（G 裁定 1，方案①）

G 点名：tauri-app/lib.rs:215–217 持锁等 dispatch、:536–537 退出时等同一锁；:79–92 托盘路径与 :313 RuntimeSet 入口均须覆盖。采用锁外可唤醒的停止信号，含**目标代次、到达时刻、最早绝对截止、完成确认**；由事务持有者执行清理，不允许第二条路径并发写代理。单布尔值可能串代，单纯取消排队等待无法停止当前事务。**v5 用最后 5 秒做正常确认会耗尽回滚预留**——修正：主路径（含确认指针）最迟第 25 秒结束，最后 5 秒专供回滚或安全保全。5/20 秒是配置值；lib.rs:860–891 在校验和拉起后重新计控制就绪等待；**:1101 的 stop 直接释放实例，不能把 5 秒 RPC 当作既有 stop 上限**。等待 25 秒已超过 8 秒停机上限，W22 必须判失败。

**信号结构与处理时序**：

```
StopSignal { target_generation, arrived_at, earliest_deadline, completion }
到达（托盘 :79–92 / RuntimeSet :313 / 退出 :536）→ 写入锁外原子信号（tauri-app 通知层）
S3 事务持有者各阶段边界轮询信号：
  ├─ 代次匹配且未过 earliest_deadline → 中断当前事务 → 清理（恢复/保全）→ 完成确认
  ├─ 代次不匹配（旧代信号）→ 忽略（不误伤新代）
  └─ 信号已处理/冲突/无效 → 不提前取消当前代
边界检查：所有持久化、写代理、发布 Ready 的边界核对代次并拒绝晚到结果
```

**可取消性界限**（现有接口核查）：

| 阶段 | 可取消性 | 处置 |
|---|---|---|
| READY 轮询（lib.rs:878–891 loop+sleep） | 可（等待点可轮询信号） | 轮询信号+代次守卫 |
| spawn_blocking 内 verify/check_config/spawn_core（lib.rs:860–869） | **不可中断**（std 阻塞 IO+CPU） | 不强杀；任务返回后经代次守卫**拒绝晚到结果**（丢弃实例，不发布 Ready） |
| scheduler.stop()（lib.rs:1101 instance=None） | 非阻塞（立即释放） | 直接执行 |
| 写指针/注册表（同步 IO，短） | 不可中断 | 前置代次检查（边界检查） |

**预算修正**（v5 §2 修正）：S3 总 30s；主路径（停核+起新核+拆绑+验证+写读回+确认指针+放行）**≤25s**（停核即时、起新核上限为 startup 20s 配置值、其余 min(剩余,局部)）；**最后 5s 专供回滚或安全保全**（不做正常确认——v5 错误修正）。停机截止 8s 从**请求到达时**计（arrived_at）；停止取重叠截止中最早者（earliest_deadline=min(S3 剩余,停机 8s 剩余)）。

**W22 观测断言**（G 点名四项）：
- D1 取消发生在阻塞阶段中→事务在 earliest_deadline 前中断→清理后完成确认；spawn_blocking 不可中断段→晚到结果被代次守卫拒绝，无迟到写入；
- D2 取消发生在提交临界点（写代理/写指针前后）→边界代次检查拒绝晚到结果；**超时后零迟到写入**；
- D3 旧代信号不误伤新代→代次不匹配忽略；单布尔值方案的反例（串代）以本断言否定；
- D4 排队 25s（锁外信号失效的降级路径：信号未被事务持有者观测）已超 8s 停机上限→**W22 判失败**（如实报告超时+保全依据，不假装停机成功）；
- 托盘切换按实际动作处理（tray_runtime_request 三态：Start/Stop/切换），无效/冲突请求不取消当前代。

## §5 接口界限与最小接口结论

**现有接口可证明的界限**：
1. 三态隔离（§2）在 relay.rs 白名单内可闭合（inner_port 映射表+closing 信号+差集撤销均为现有机制组合），**期望集合并方案撤销**；
2. 冷启顺序（§1）各步骤全部映射现有锚点（recovery/relay/pointer/proxy），仅顺序重排+guards 核验新增（host.rs 私有）；
3. 提交中断恢复（§3）完全保留 windows.rs:38 recover_proxy 既有语义，无新接口；
4. 阻塞停机（§4）：READY 轮询/边界检查可取消；**spawn_blocking 段无法取消**——以代次守卫拒绝晚到结果闭合，属 host.rs 白名单内实现，**不需要新增跨 crate 接口**。

**最小跨文件接口单列**（G 方案①已准范围，责任人：06 实施会话即本认领人）：
- `tauri-app/src/lib.rs` 限定加入（G 已裁准）：锁外停止信号通知层（tokio sync 现有能力：watch/Notify+原子代次）+托盘/:313/:536 三入口接线+测试；**禁止**扩展命令契约、依赖、客户端模式或守护进程；
- 信号结构四字段（目标代次/到达时刻/最早绝对截止/完成确认）为 runtime-host 与 tauri-app 间的最小共享约定，以普通类型+现有 tokio 原语承载；
- PC-18b-lock 仍负责通用锁重构（06 不代做），两卡串行接续；host.rs 与 PC-09-fix2 串行维持。

## §6 边界

维持：仅设计+时序证据，未写产品代码/真实代理/未占实施窗口；白名单扩展仅 tauri-app/lib.rs（G 裁定 1 已准）；不重写 W1–W25（本件断言编号 C/A/B/D 接续原矩阵作实施期映射）。本裁定不代替转实施许可。待 G 复审。
