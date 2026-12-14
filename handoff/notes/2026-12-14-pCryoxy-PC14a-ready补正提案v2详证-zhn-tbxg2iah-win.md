---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 补正提案 v2 详证（三情形资源表 · 验证协议 · 终态矩阵 · 测试矩阵）

依据 G 复审 06（`notes/2026-12-14-pCryoxy-G八卡逐项裁定-hzh-mac-b.md`）五项缺口逐条补正。基座 60d5e50。锚点行号均为该基座实查。

## §1 四条生产路径的现状事务时序（实查修正）

| 路径 | 函数（行号） | 现状时序 | 缺口 |
|---|---|---|---|
| 启/停/切模式 | `runtime_set` (4947)：Start 分支 4968-5043；Stop 分支 5022-5043 | Start：读旧值→start 核心→**写代理**(4993)→落盘指针；Stop：**先停核心**(5025)→后恢复代理(5030) | Start：代理先于 relay 绑定；Stop：核心已停而代理仍指向本应用=黑洞窗口（停核后 relay 随即 stop，但代理恢复在其后） |
| 换端口 | `core_settings_set` (4531)：4628 落 transition→4635 `scheduler.stop`→configure→start 新核→4666-4680 读旧值符合才写新值→4709 清 transition | 代理切值时新 relay 未绑（dispatch 尾部 1970 才绑） | 先切代理后绑监听；4628 保留旧监听句柄但核心已停（4635），句柄存活≠可转发 |
| 备份导入 | `apply_backup` (3607)：3723 同款 transition 落盘→3732 停核→3760 起→**3766-3777 代理切值**→`commit_change_with_staged` | 与换端口同构 | G 点名纳入；v1 遗漏此路径 |
| 重启恢复 | `open_daemon`→`recover_proxy` (1757)→`restore_owned_proxy` (5058)；`stop_public` (1289) | 按 proxy_recovery/transition 恢复，外部改值不覆盖 | 冷启语义基本合规；运行时事务缺口在上述三条 |

配套现状：`sync_connection_relay` (1268) 失败仅置 `relay_failed`；`relay.sync` (relay.rs:1024) keep/差集/abort+await；`rollback_core_settings` (4726) 已有有界回滚骨架（重启旧配置→旧端口写回→清 transition），v2 复用其结构不重写。

## §2 三情形资源归属与时限（G 缺口 2 补正核心）

### 情形一·入口可并存（换端口 + 双链并存）
- 资源：旧核+旧监听（服务旧流量）+ 新核+新监听（验证中）同时存活；系统代理仍指旧端口。
- G 要求：新链提交前用旧链完成真实受控请求；需要第二套核心或跨层接口改动时**先报方案**。
- **v2 处置：本卡不实施**。需要 `scheduler` 支持双实例或抽出第二 core handle（涉 engine-scheduler/plugin-xray 接口，超四文件白名单）。列**开放项 O-2**：若所有者要求零中断换端口，另立方案卡（预计改 scheduler 接口，需会签）。本卡情形三如实中断。

### 情形二·同端口复用（切模式 LocalProxy↔SystemProxy、启停、非端口变更的 core_settings_set）
- 资源：监听与核心不变（relay keep 语义：同地址同 inner_port 任务存活即保留）；变化的是系统代理注册表值。
- 事务：**V1+V2 验证旧链可转发**（此时核心在跑）→ 先持久化恢复依据（proxy_recovery 落盘）→ 写前核用户/会话/原值/代次（内存代次+注册表原值==owned 或 transition 形态）→ 写代理 → 读回 == 期望 → 确认态指针落盘 → Ready → 无旧资源需释放。
- 时限：绑定复用零成本；V1/V2 各 ≤2s（回环本地）；写注册表+读回 ≤1s；指针落盘 ≤1s。**总 ≤5s**。

### 情形三·必须停旧重建（换端口：core_settings_set / apply_backup 触发）
固定顺序（对 G §2「撤就绪→回建」条款的落实）：

```
撤就绪(status=Starting,发事件) 
→ 停旧核(4635既有) → 拆旧监听(新增显式,abort+await) 
→ 起新核(新配置) → 绑新监听(relay差集) 
→ V1协议握手 + V2经核往返(新inner端口,旧核不可达,防误连) 
→ 先持久化恢复依据(transition{old,new}落盘,含persistence.rs:336校验) 
→ 写前核(会话/原值/代次) → 写新值 → 读回 
→ 确认态指针(清transition)落盘 → Ready → 释放(无旧资源,已在头部拆除)
```

- 回建（任一步失败，逆序）：**恢复代理**（restore_owned_proxy 语义：仅本实例所写、外部改值报 DiskMemoryDiverged 不覆盖）→ 回建旧核（rollback_core_settings 既有结构：旧配置 configure+start）→ 重绑旧监听 → 重验 V1/V2 → 恢复就绪。重验失败=**安全拒绝**：status=Failed、state_diverged、停止自动恢复、上报错误码，不回落直连。
- 时限：停旧核 ≤5s（rpc deadline）+ 拆监听 ≤2s + 起新核 ≤20s（startup deadline 既有）+ 绑定 ≤2s + V1/V2 ≤2s + 持久化+写+读回 ≤3s。**总上限 30s**，超时即走回建。
- 禁止宣称无中断：情形三头部撤就绪到 Ready 之间存在真实中断（秒级），交接与日志如实记录（G 原文「禁止宣称全程无中断」）。

### 修正 v1 缺陷
v1 §4 T3「旧监听在事务期间仍在服务」错误：4628 保留句柄但 4635 已停核，监听 accept 后无 core 转发路径。v2 情形三显式拆旧监听，情形二核心不停无需处理。

## §3 验证协议（G 缺口 3）

- **V1 协议握手**（每必需入口）：SOCKS5 `05 01 00` → 期望 `05 00`（方法协商成功）；或 HTTP `CONNECT host:port` → 期望 2xx。防「仅端口可连」。
- **V2 经核往返**：CONNECT 到 `per-接管 nonce` 的回环 echo 源（本地受控，新增于测试与实现内）；期望响应经**新核心**返回。防误连旧核的机制：入口监听由 relay 在**新 inner 端口**转发至新核独占的回环 inbound，旧核（已停或不同 inner 端口）不可达；V2 数据带 nonce，echo 源回显 nonce，客户端核对。
- **LocalProxy 同规**：必需绑定失败（relay.sync false 或 V1/V2 失败）→ 不发布 Ready（修正 v1 仅 SystemProxy 收紧的口径；G 原文「LocalProxy 同样不能在必需绑定失败时发布 Ready」）。现状 1268 仅记标志，v2 统一为：事务内失败→中止+回滚；事务外（dispatch 尾部对账）失败→SystemProxy 撤代理转 Failed、LocalProxy 记标志维持现状？——**否**，对账失败也按 G 口径不 Ready：状态投影如实降级，但避免 dispatch 尾部频繁误杀（对账失败仅影响下一次事务前置校验拒绝+状态降级，不自动回滚注册表，防对账抖动误恢复）。该取舍列入开放项 O-3 请裁定。
- 发布顺序（G 逐句落实）：先持久化恢复依据 → 写前核（当前注册表值 == owned 或 transition 形态；内存会话/代次匹配；不一致=外部抢改→停止覆盖）→ 写 → 读回 → 确认态指针成功 → Ready → 释放旧资源（情形三无、情形二无）。

## §4 四失败点终态矩阵（G「分别记录」要求）

| 失败点 | 系统代理注册表 | 指针（磁盘） | 内存态 | 核心/监听 | 错误码 |
|---|---|---|---|---|---|
| F1 接管前（验证失败/写前核失败） | 未触碰（原值） | transition 已落（情形三）或未落（情形二） | Starting/回建中 | 回建旧链；回建失败=Failed | CoreUnavailable/PermissionDenied |
| F2 写后（write 失败或读回不符） | 可能部分写（system_proxy.rs 三键写回滚已尽力恢复） | transition 在 | 回滚：恢复代理→回建 | 拆新绑→回建旧链 | PermissionDenied |
| F3 确认写盘失败（清 transition 的 write_pointer 失败） | 已写新值 | 仍含 transition（旧） | state_diverged=true、Failed | 新链存活（代理已指新值且验证过） | DiskMemoryDiverged；**冷启按 transition 双端口口径恢复**（既有测试 `proxy_recovery_handles_both_ports_of_interrupted_transition` 扩展） |
| F4 回滚本身失败（恢复代理失败/回建失败） | 保持现状（不强行覆盖） | 如实 | Failed、state_diverged | 尽力清理；失败如实上报 | DiskMemoryDiverged；报告含「代理可能仍指向本应用端口」明确警示（错误码字段/日志） |

重开（冷启）终态：load_pointer 读到 F3 形态 → recover_proxy 按 transition 恢复；外部改值 → 不覆盖+DiskMemoryDiverged（现状语义保留）。F4 重开：证据不足停止自动恢复并报告（G 缺口 4 口径）。

## §5 测试矩阵 W1–W14（全部 Mock 代理+回环夹具，不碰 HKCU）

| # | 场景 | 注入 | 断言 |
|---|---|---|---|
| W1 | 冷启接管（情形二/Start） | Mock 全绿 | 时序：V1/V2 先于 proxy.write；读回核对；Ready 后 transition 清 |
| W2 | 运行换端口（情形三） | 全绿 | 撤就绪→拆旧监听→新链验证→切值；旧端口释放（复用 relay 释放测试模式）；状态序列 Starting→Ready |
| W3 | 部分绑定失败 | 占用 secondary | 事务中止+已绑拆除+代理未变+非 Ready |
| W4 | keep 复用 | 同端口切模式 | 监听任务不重建；连接不中断 |
| W5 | 外部抢改 | 事务中 Mock 外写 | DiskMemoryDiverged；不覆盖；proxy_recovery 清 |
| W6 | 崩溃重启 | 模拟 F3（drop host 保留磁盘） | 冷启 transition 双端口恢复；外部改值不覆盖 |
| W7 | 落盘失败 | write_pointer 注 IO | F2/F3 终态矩阵逐项断言 |
| W8 | SCM 前置 | 不实施 | stop_public 幂等+Stop 先恢复代理后停核（新顺序）回归 |
| W9 | **每步故障枚举** | F1-F4 × 各路径（runtime_set/core_settings_set/apply_backup） | 终态矩阵 §4 逐格 |
| W10 | 备份导入换端口 | apply_backup 全绿路径 | 与 W2 同构断言（G 点名路径） |
| W11 | **回滚失败** | 恢复代理注入失败 | F4 终态+警示记录；不强覆盖 |
| W12 | **重开后读取** | W9 各失败后重开 | load_pointer+recover_proxy 终态一致 |
| W13 | **资源清理** | 各场景收尾 | 端口可重绑、监听任务数=期望、核心进程退出、无 orphan |
| W14 | LocalProxy 必需绑定失败 | 夹具占端口 | 不发布 Ready（新口径回归） |

落点：host.rs tests（9250+ 区）、relay.rs tests（2517+ 区）、recovery.rs tests；内联，不新增文件。

## §6 实施排期约束

- host.rs 与 PC-09-fix2 串行（G 接力条目 2）：本卡实施启动前查其 doing/占用状态，冲突则等待所有者调度。
- 实施门禁：`RUSTUP_AUTO_INSTALL=0`；`cargo test --locked --offline -p runtime-host` 基线先行 → 变更后全绿 → `tools/check-all.ps1 -GitRange 60d5e50..HEAD`（若 main 前移按新基座重验）→ 区间 gitleaks。Mock only，不写真实系统代理，不碰 v2rayN/10808。
- 分支 `agent/workbuddy/pc14a-ready`，独立树 `~/source/pCryoxy.wt/workbuddy-pc14a-ready`。

## §7 开放项（请裁定）

- **O-2**：零中断换端口（双核心并存）是否另立方案卡——本卡情形三如实中断。
- **O-3**：事务外对账（dispatch 尾部）失败时，是否一律不 Ready 并降级状态（v2 建议），或仅当 SystemProxy 时撤销代理（更保守）。
- **O-4**：30s 总时限与各段 deadline 取值（复用 rpc 5s / startup 20s 既有值是否接受）。
