---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 阻断验证设计 v7（两项阻断的最小验证设计与隔离证据）

依据 G 五卡合入核验 §06（`handoff/notes/2026-12-16-pCryoxy-G五卡合入核验与四轮返修裁定-hzh-mac-b.md`，b38bcee）：「原会话只需交两项阻断的最最小验证设计或已有的隔离证据。若现有接口传不下截止、取消和回收结果，列出最小签名、调用方和资源持有者，交 G 定界。」行号基于 d352ca2（相对 60d5e50 运行时代码零变化，已 diff --stat 确认）。仅两项阻断+两项点名修正，无整版说明。

## §0 两项点名修正（先行采纳，纳入设计）

**C8 修正**（G「确认指针后再次核实际监听、转发目标、核心代次和健康，再放行并发布 Ready」）：C7 确认指针后插入 C7.5 复核步——guards 全量复验（任务存活+转发目标+代次=current_stamp+协议应答）+relay 对账 healthy（`relay_failed==false`，host.rs:1268–1282 口径）——通过才 C8 发布 Ready。不能先报 Ready 再靠 sync_connection_relay 发现失败。:4975–5008 现状待改顺序不变。

**B3 修正**（G「:5058–5085 的写回路径并未再读即清理，不能认定现状已覆盖 B3」）：restore_owned_proxy 现状 write(&previous) 成功后直接清 recovery/transition——**缺读回验证**。设计修正：写回后 `proxy.read()` 比对 previous，读回不符→不清依据+DiskMemoryDiverged+报告（读回成功才清）。注入用例：写返回成功但读回不符（外部并发抢改窗口）→重启后证据仍在（recovery 未清），可再次按所有权处置。

## §1 阻断一 · 同端口隔离不依赖端口换号（最小验证设计）

### 1.1 前提承认（v6 A2/A4 撤回）

- relay.rs:967–974 对同一外部端口返回**缓存值**：同端口重配时 inner_port 不变——「新核自然获得新内部端口组」不成立；
- :1201–1224 accept_loop 任务独立接收派生转发，旧核退出（进程消亡）≠监听任务 is_finished（任务还在 accept）；
- :1116–1147 的 closing/shutdown 是**永久关闭**（send_replace(true) 后不可逆复用）——v6「挂起转发用 closing 信号」不可行，需**可逆、代次隔离**的新机制；
- v6 A3「先撤绑定再重绑」存在代理仍指向空端口的窗口。

### 1.2 设计：代次闸门（可逆准入，取代 closing 复用）

在 relay 白名单内新增**准入闸门**（不新增跨 crate 接口）：

```
GenerationGate {
    serving_generation: AtomicU64,     // 当前放行代次
    admitting: AtomicBool,             // T2 期 false：拒绝普通准入
}
accept_loop（:1201）在 accept 成功后、spawn 转发任务前：
    if !gate.admitting() || gate.serving_generation() != this_listener.generation {
        关闭该连接（drop stream）或排队至持有者裁决   // 拒绝普通请求
    }
relay_connection_until 转发前同检（含已接收未转发连接）
```

三态映射：T1（gating 关）admitting=true+gen=旧；T2 admitting=false（拒绝一切普通请求，仅 guards 经内部直连验证路径）；T3 admitting=true+gen=新。**外部绑定全程保留**（不撤绑定，消除 A3 空窗）；用状态而非关闭信号（可逆：T2→T1 回滚=重开准入；T2→T3 提交=换 gen）。

### 1.3 最小验证矩阵（G「逐例记录系统代理、实际绑定、两代接收数」）

| 例 | 场景 | 系统代理 | 实际绑定 | 旧代接收数 | 新代接收数 | 断言 |
|---|---|---|---|---|---|---|
| E1 | 同端口同内部端口换认证（transition 不落） | 值不变 | 全程在（旧任务持续 accept） | 0（T2 拒绝） | 0（未确认） | 普通请求全部被拒/关闭；**未确认新核普通流量为零** |
| E2 | 地址变化（allow_lan 切换） | 值不变 | 新地址绑定前旧地址**不撤**（G「若不能原位保留，先按所有权恢复代理并读回，失败就停止撤销」） | 0 | 0 | 切换期外部入口或拒绝或旧链服务；无空端口窗口 |
| E3 | 旧核已退出而监听任务仍存活 | 值不变 | 旧任务仍 accept（is_finished=false 实测） | 0 | 0 | T2 拒绝在任务存活时持续生效；恢复经 T1 重验或回滚，不因任务存活误判链路有效 |
| E4 | T2 持续投递（G「T2 持续经外部入口投递」） | 值不变 | 在 | 累计 0 | 累计 0 | 投递期普通流量全拒；受控验证流量可达（经 guards 直连内部端口） |
| E5 | T3 提交后 | new | 在 | —（旧代已撤或闸门换 gen） | >0 | **无积压补发**（T2 期排队的普通连接已关闭/拒绝，提交后不补发）；新请求可达 |
| E6 | 提交后新请求（G「提交后的新请求才可达」） | new | 在 | 0 | N | 闸门 gen=新放行；两代接收数分明 |

**验证须证外部监听到目标的实际路径**（G「直接探内端口不足以证明外部入口就绪」）：受控验证经**外部入口**（外部端口+协议协商）→闸门放行验证流量（gen 匹配+验证标记）→转发→核验应答——不是绕过外部端口直连内部端口。验证流量不形成业务直连（仅协商+中止，无 CONNECT 出站）。

W24/W25 与三种协议用途（http/https/socks 三键）保留。

### 1.4 接口界限

代次闸门全部在 relay.rs 白名单内（AtomicU64/AtomicBool+现有 accept_loop/relay_connection_until 插入检查点）；host.rs 持有者经白名单内方法切换三态；**不需要新增跨文件签名**。

## §2 阻断二 · 8 秒停机的可执行时间上界（最小验证设计）

### 2.1 前提承认（v6 即时停核假设撤回）

- scheduler.rs:417–419 stop→plugin-xray lib.rs:1101–1104 `self.instance=None`→**Drop for Supervised（supervisor.rs:223–232）同步 kill+wait，无截止参数**——停核时长上界=子进程对 SIGTERM/SIGKILL（Windows：TerminateProcess）的响应+wait 返回，**不可控**；
- supervisor.rs:199–201 同步 write_all（阻塞 IO）；lib.rs:860–891 校验/拉起后才计控制等待；
- 运行中 spawn_blocking 任务无法靠取消外层等待强制中止；**代次检查能挡迟到发布，不能撤销已开始的代理/指针写入**。

### 2.2 设计：停核路径拆解与真实上界

停机 8s 预算内不可完成的动作分层（G「明确每一阶段如何唤醒、谁持有子进程和 I/O、谁负责回收确认」）：

| 阶段 | 持有者 | 可唤醒/中断 | 回收确认 |
|---|---|---|---|
| S-a 信号到达（托盘 :53–56 三态：仅 Ready→stop 有效；Stopped/Failed→start；Starting/Replaying 无动作） | tauri 锁外通知层（方案①已裁准） | 即时 | 写入 StopSignal（目标代次/到达时刻/最早绝对截止/完成确认四字段不变） |
| S-b dispatch 边界（:215 持锁） | 事务持有者 | 各阶段边界轮询信号+代次守卫（不变） | 边界拒绝晚到结果 |
| S-c 停核 | **Supervised 析构持有子进程**（kill+wait 同步，无截止） | **不可中断** | 见 2.3 最小签名 |
| S-d 写回代理+读回+清依据 | host 持有者（单写者） | 边界代次检查前置 | 读回确认（§0 B3 修正） |
| S-e 指针落盘 | host 持有者 | 同上 | write_pointer 返回确认 |

**预算分配修正**：有效停机 8s 从到达起算（arrived_at）；S-c 停核真实上界未知——设计为：**S-c 前先判剩余预算**（8s−已耗）。剩余不足以覆盖「S-c 最坏观察值+S-d/S-e」时：不启动停核→先走保全路径（读回当前值+落盘保全依据+报失败），**不强停**。S-c 启动后自身无截止（现状接口），但总截止守卫仍在 S-d/S-e 边界（晚到拒绝）。**未确认安全收尾不得报成功**；超时保全并禁止晚写。

### 2.3 最小签名（现有接口传不下截止、取消和回收结果——单列交 G 定界）

现状缺口：`Drop for Supervised`（supervisor.rs:223–232）与 `stop()`（plugin-xray lib.rs:1101–1104）均无截止参数，回收结果（kill/wait 成败、耗时）不外传。06 白名单不含 plugin-xray。**最小签名（plugin-xray 侧，需 G 定界+08 串行协调）**：

```rust
// plugin-xray/src/lib.rs（现有 stop 旁新增，不改动既有签名）
pub async fn stop_with_deadline(&mut self, deadline: Instant) -> Result<StopOutcome, CoreError>;
// StopOutcome { killed: bool, waited: bool, elapsed: Duration } // 回收结果外传

// supervisor.rs（现有 terminate 旁新增）
pub fn terminate_with_deadline(&mut self, deadline: Instant) -> Result<StopOutcome, CoreError>;
// 内部：kill 后 wait_timeout(deadline−now)；超时返回 Err，子进程句柄不丢弃（归属明确）
```

**调用方**：runtime-host host.rs（06 白名单内新增调用点）；**资源持有者**：Supervised（子进程）——kill/wait 仍由其执行，仅加截止与结果外传。与 08 的 plugin-xray/src/lib.rs 串行约束：**06 不越界代改**，此签名清单交 G 定界后由 08 会话或独立授权实施（G §下一步「06 不得越界代改这两个任务的插件文件」）。

在签名获批前，06 设计以 2.2 的「剩余预算预判+保全路径」作为可执行降级（不强停、保全、报失败），W22 以此口径断言。

### 2.4 W22 观测断言修订（G 点名七项）

| # | 场景 | 观测（记录到达、停止新写、回收、读回、应答时点） |
|---|---|---|
| D1′ | 子进程不读输入（supervisor.rs:199–201 同步 write_all 阻塞点） | 到达→信号写入→事务持有者在 write 返回后的边界感知→代次拒绝后续写入；已开始的写不撤销（如实报告） |
| D2′ | 拉起阻塞（lib.rs:860–891 spawn_blocking 校验/拉起） | 边界轮询不可中断段→晚到结果拒绝发布；无迟到 Ready |
| D3′ | 停核等待（Supervised kill+wait） | 剩余预算预判：足→执行（S-c）；不足→保全路径；执行中无截止（如实）→S-d/S-e 边界总守卫 |
| D4′ | 代理及指针提交中取消 | 边界代次检查：提交前取消→不写；写入中（同步短 IO 不可中断）→完成后读回核对，不符→回滚/保全+报告 |
| D5′ | 跨代请求 | 旧代信号不取消新代（代次匹配+有效 Stop 才唤醒持有者）；重复/冲突/旧代信号忽略 |
| D6′ | 超时（8s 耗尽） | 保全依据+报失败（不报成功）；零晚写（S-d/S-e 边界拒绝） |
| D7′ | 托盘路径 | 仅 Ready→stop 有效信号（:53–56 三态核实）；Starting/Replaying 请求无效不取消当前代 |

### 2.5 接口界限（G「若现有接口传不下截止、取消和回收结果，列出最小签名、调用方和资源持有者」）

- **可白名单内闭合**：信号通知层（tauri-app/lib.rs 已裁准）、边界代次守卫、剩余预算预判+保全路径、C8/B3 修正、§1 代次闸门；
- **需 G 定界**：`stop_with_deadline`/`terminate_with_deadline` 最小签名（plugin-xray 侧，调用方 runtime-host，资源持有者 Supervised）——获批前 06 以降级口径设计，不越界实施。

## §3 边界

维持：仅设计+验证设计，未写产品代码/真实代理；runtime-host 四文件+内联测试+tauri-app/lib.rs（已裁准范围）；不重写 W1–W25（E/D 编号接续映射）；plugin-xray 最小签名**仅列清单交定界**，不代改。本件不代替转实施许可。待 G 复审。
