---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 返修件 v5（接口差异与反例预期结果）

依据 G 平台返修逐项裁定 §06（`handoff/notes/2026-12-15-pCryoxy-G平台返修逐项裁定-hzh-mac-b.md`）「仅交一份短的接口差异和上述反例的预期结果，注明现有符号与拟新增符号」。基座 60d5e50，以下全部行号现场实查。不重写 W1–W25。

## §1 现有符号盘点（实查确认，v4 详证 §2 修正基础）

| 符号 | 位置 | 实际能力 |
|---|---|---|
| `SchedulerCore::core()/core_mut()` | scheduler.rs:177–185 | 仅借用，无运行/就绪查询 |
| `SchedulerCore::configure_inbounds()` | scheduler.rs:51–65 | 写入口；instance 存在时 `CoreError::Unavailable`（lib.rs:571–577） |
| `SchedulerCore::current_stamp()` | scheduler.rs:64 | 版本戳，不证存活 |
| `XrayCoreAdapter::stamp()` | plugin-xray lib.rs:563–565 | `instance.as_ref().map(version)`，只读存在性 |
| `Host::inbound_configuration()` | host.rs:1247–1263 | 生成入站+relay 重写（含内部端口改写） |
| `Host::sync_connection_relay()` | host.rs:1268–1282 | 非 Ready 即 `relay.stop()`；Ready 时对账记 `relay_failed` |
| dispatch 尾部对账 | host.rs:1970 | 命令结束后才 sync |
| transition 落盘门 | host.rs:4608–4635 | 仅 running+SystemProxy+**主端口改变**三条件；先落盘后停核（:4628→:4635） |
| runtime_set 状态序 | host.rs:4975–5010 | Starting→(写代理/读回)→Ready 尾部发布 |
| `ConnectionRelay::rewrite_inbounds()` | relay.rs:989–1010 | user- tag 入站改 LOCALHOST+内部端口 |
| `ConnectionRelay::sync()` 差集 | relay.rs:1057–1076 | 期望集外监听立即 abort+await |
| `relay_bindings()` | relay.rs:1167–1186 | 期望地址集（UNSPECIFIED/LOCALHOST 混合） |
| `load_pointer()/write_pointer()` | persistence.rs:265–285/336–343 | 指针含 proxy_recovery+proxy_transition(old/new_port)；load 校验 schema+transition 合法性 |
| `rpc_deadline=5s / startup_deadline=20s` | recovery.rs:166–167、plugin-xray lib.rs:255–256 | 既有真实值（**v4 写 4s/15s 系虚构，修正**）；启动三段=verify+check_config→spawn_core→READY 轮询（lib.rs:860–891） |
| `ProxySettings::system_proxy(port)` | system_proxy.rs:24–31 | `http=…;https=…;socks=…` 三协议同端口串 |
| `ErrorCode` 枚举 | plugin-sdk public_dto.rs:128–135 | **无 RollbackExhausted**（映射为现有码） |
| tauri 宿主锁 | tauri-app lib.rs:215–217/:536–537 | dispatch 与 stop_public 同一把 `host.lock()` |

**v4 虚构符号修正**：`scheduler.running()`、入站快照查询、「4s/15s」、公开 RollbackExhausted 均不存在。以「持有实际绑定监听资源+核任务存活+协议应答+核心代次」组合替代运行查询。

## §2 拟新增符号（四文件白名单内，最小集）

| 新符号 | 文件 | 用途 | 与现有符号关系 |
|---|---|---|---|
| `TakeoverGuards`（私有结构） | host.rs | 持有实际绑定的监听任务句柄+核代次戳+转发目标表 | 替代端口试绑证据；核 `task.is_finished()`（借 relay.rs:1071 同判据） |
| `verify_takeover_listeners(&guards)` | host.rs | 核任务存活/转发目标/代次一致/协议应答 | 组合 `current_stamp`+guards，不依赖 trait 新查询 |
| `production_verify_socks(port, expect_auth)` | host.rs | 仅本地协商：方法协商+（按配置）RFC1929 子协商，**认证应答后即中止，不发 CONNECT**（业务外发中止点=认证应答） | 依据 host.rs:5585 标签集真实认证挂载 |
| `production_verify_http(port)` | host.rs | HTTP 副入口真实判据；**无法证明无外发时返回拒绝接管**（v4 §3 将所有入口发 SOCKS 之误修正） | RFC 9110 §9.3.6 识别 2xx，不固定原因短语 |
| `sync_connection_relay` 就绪前置放宽 | host.rs:1268 | 状态=Starting+guards 存在时允许 relay 绑定（冷启先验链），非 Ready 仍 stop | 修正循环依赖；**不临时发布 Ready** |
| relay 期望集过渡合并 | relay.rs | S3 期间把 old_port 并入 desired（`relay_bindings` 扩）——旧监听不被差集撤销（:1057–1076 兼容）；确认后撤出 | 旧外部端口一直持有，切换间隙仅拒绝或旧链服务 |
| `takeover_deadline(kind)` | host.rs | 引用真实 rpc 5s/startup 20s；min(剩余,局部)；RollbackExhausted 内部原因→映射现有 `CoreUnavailable/DeadlineUnknown/DiskMemoryDiverged` | 不新增公开错误码 |
| W18 指针辨识函数 | host.rs | 按 persistence 实际结构：指针版本(schema 1/2)+recovery+transition 组合辨认已提交/过渡中/缺失/不可读 | 用 `load_pointer` 原始错误分类，不猜方向 |

**预算修正**：S3 总 30s=停核(rpc 5s)+起新核(startup 20s，内含 verify/check/READY 轮询)+拆绑/验证/写读回/确认共享剩余 5s（各步 min(剩余,局部)）。5s 内完成验证序列，不足即 RollbackExhausted（映射现有码）+保全依据。**不再声明 25s 主路径**（4s/15s 系虚构，G 已点名）。

## §3 单列最小跨文件接口（四文件覆盖不了，交 G 定界）

1. **宿主锁外停止路径**：tauri-app lib.rs:215（dispatch 持锁）与 :536（stop_public 同锁）——S3 持锁执行期间外部 Stop 只能排队，持锁函数内算 min 无法实现外部停机抢占。最小方案候选：①tauri 侧 Stop 请求先落原子取消标志（新增共享 `AtomicBool`/channel，dispatch 各阶段轮询）→需 tauri-app+runtime-host 两文件；②dispatch 收 Stop 时中断排队等待（tokio select）→ tauri 侧单点改。**与 PC-18b-lock 对齐**（G 已点名）。请 G 定界选择与文件范围。
2. （不申请）SchedulerCore 查询扩展：v5 已用 guards 组合替代，**不申请** trait 新符号；若 G 认为协议应答必须经核心控制面，再单列。

## §4 三路径修正后调用序列

**冷启（S1）**：open→configure（recovery.rs:154 起，relay 已重写内部端口）→scheduler.start→Starting→**guards 捕获（relay 绑定+代次+目标）**→`verify_takeover_listeners`（任务存活+转发目标+代次）→`production_verify_socks/http`（仅本地协商，认证应答后中止）→写代理（system_proxy 三协议串）→读回→Ready 发布（:5010）→sync 对账。**先验链再发布，不临时发布 Ready**。上一轮 sync 成功/通配 bind 失败不作证据；bind 失败按 Winsock 权限/网络原因分类，不当「端口被占」唯一判据。

**旧端口保护（S3）**：transition 三条件不满足（同端口改认证/协议）→走 recovery 依据（非 transition）；旧外部端口经 §2 期望集合并一直持有；切换间隙外部请求仅拒绝或由已验证旧链服务；无法保留时先安全恢复+读回用户代理值，失败停止破坏性动作。新链未确认时不接收被指向流量（guards 确认后才撤旧）。

**停止路径（W22 修正）**：外部 Stop 从**请求到达时**计时（排队期计入）；阻塞阶段可接收取消=§3 跨文件接口（待 G 定界）；旧代不能晚到提交（guards 代次比对）；停机与 S3 取更早截止；超时后保全依据。RollbackExhausted 仅内部原因，公开映射现有 ErrorCode。

## §5 反例预期结果（G 点名）

| 反例 | 预期结果 |
|---|---|
| 同端口改认证 | transition 不落（:4608 三条件不满足）→recovery 依据+S3 重建；注册表值不变（同端口），**以核心代次+监听归属辨认新旧，不按注册表端口定方向**；成功=新代 Ready+读回同值+代次已换；失败=回滚至旧代（依据保全） |
| 落盘报错但实际已写 | 指针辨识读到「已写」状态（磁盘 new）→与注册表同读 new→补落盘重试一次；不可读→停自动恢复+DiskMemoryDiverged+保全现状 |
| 过渡未清（S3 中断后重启） | load_pointer 校验出 transition 残留（recovery 必在，persistence.rs:336–343 合法性）→冷启恢复分支按 transition 终局化：读注册表判实际指向→指向 new 走新链验证、指向 old 回滚终局、外部值失权不覆盖 |
| 用户抢改 | 注册表读出非 new/old 外部值→失权不覆盖+停自动恢复+报告（W5/W6 口径不变） |
| 注册表不可读 | 停止自动恢复+DiskMemoryDiverged+保全依据+明确错误（不强行覆盖） |
| W22 停机计时 | Stop 请求到达即计时；S3 持锁 25s 后 Stop 才获锁→停机预算已耗大半→立即走停机终态（恢复原值+停核）；「阻塞期可取消」待 §3 接口定界后补断言 |
| 测试侧拒绝路径 | W17 补「本次实际命中的拒绝路径」动态取证（非仅静态规则）；HTTP 副入口按实际协议穿业务入口（不再全发 SOCKS） |

## §6 边界

维持：仅提案、白名单四文件+内联测试、不写真实代理、与 PC-09-fix2 host.rs 串行、不重写 W1–W25。测试侧覆盖 system_proxy.rs:24–31 三协议主端口用途。待 G 对 §3 定界后，本卡接口差异闭合。
