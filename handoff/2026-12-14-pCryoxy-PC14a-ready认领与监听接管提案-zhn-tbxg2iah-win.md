---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 认领与生产路径图提案（仅提案阶段）

## 1. 背景与结论

按 G 正式派工单（`notes/2026-12-14-pCryoxy-G下一批派工单-hzh-mac-b.md` 第 37 行）指派 WorkBuddy · GLM-5.3 执行 PC-14a-ready「Windows 监听与系统代理接管」。**本卡仅提案阶段**：所有者指令明确无需创建实施工作树，本提案不写产品代码、不建分支、不装依赖、不合入、不部署。主工作树 `2efc399`（agent/antigravity/pc18b-fix1）占用中，全程未触碰。

**结论先行**：基座 60d5e50 的四处现场实查证实 G §2（D-02）所列缺口成立——现有实现「先写代理、后同步 relay、失败仅记标志」，`RuntimeSet` 在核心已就绪（4993）**之前**写系统代理，relay 监听在 `dispatch` 尾部（1970）才追上；`sync_connection_relay`（1268）失败只置 `relay_failed` 标志不回滚已写的系统代理；`relay.sync`（relay.rs:1031）会先撤旧监听再绑新监听。按 G 统一时序应为：准备候选核心与监听 → 验证真实入口握手与指向 → 写恢复记录 → 核对会话/原值/代次 → 接管并读回 → 确认指针后释放旧资源。下文给出逐现场证据、统一事务模型提案、覆盖七类场景的测试矩阵与实施边界。

## 2. 认领与前置核验（命令证据）

- 派工依据：G 下一批派工单第 37 行（PC-14a-ready · WorkBuddy · GLM-5.3 · 可认领，仅提案）；G 正式设计裁定 §2 D-02；G 任务矩阵整改表 14a-ready 行（白名单 `H/{host,relay,system_proxy,recovery}.rs`，验收「监听事务和回滚」）。
- 前置合入：`git merge-base --is-ancestor 21cb839756e6873b599ae9addb2635859a44da83 origin/main` → 退出 0（PC-14a 收官提交已在 origin/main 60d5e50 内）。
- 三路防撞全空：`git branch -a --list '*14a-ready*'`（0）、`git worktree list | grep -i 14a-ready`（0）、`git log --all --oneline --grep=14a-ready`（0）。
- 挂起核对：`memory/suspended.md` pCryoxy 项目零挂起（全局 2 项均为 prnmgt S2/S3，无关）。
- 项目记忆全文核查：PC-14a-ready 仅有 2026-12-13 21:32 的 todo 登记（旧轮终止批次），无任何 doing/open 认领。
- 共享仓：写前 `pull --rebase` 已最新（dce96c4）；git.lock 独占取得，认领行提交 4a95b6e。
- 基座：origin/main 60d5e50。相对 48ed4d0 差异仅 `tests/contracts/health-index.test.mjs`、`ui/src/state/health-index.ts`、`ui/src/state/store.ts` 三文件（59+/7-），**runtime-host 零变化**，不与卡面文件冲突。
- 主工作树：HEAD 2efc399 干净，属 antigravity/pc18b-fix1，按 R5/R3 未动。

## 3. 生产路径图：四处现场实查（基座 60d5e50）

### 3.1 host.rs:4993 —— RuntimeSet 在核心就绪前写系统代理（冷启/启动路径）

`runtime_set` → `RuntimeAction::Start` 分支实际时序（4947-5043）：

1. 读取 `previous_proxy`（SystemProxy 模式时）→ 置 `HostStatus::Starting` → `scheduler.start()` 启动核心；
2. 核心启动成功后（4993 附近）：构造 `expected = ProxySettings::system_proxy(socks_port)` 并 `self.proxy.write(&expected)` —— **此时 relay 尚未同步**，若 write 失败：置 Failed、`scheduler.stop()`、返回 PermissionDenied（已处理，但见 §3.3）；
3. `write_pointer` 落盘失败时：`restore_owned_proxy` + `scheduler.stop()` + 回退 LocalProxy（已处理）；
4. 写代理成功后经 dispatch 尾部 `sync_connection_relay`（1970）补绑 relay —— **时间窗口**：系统代理已指向本应用，但 relay 监听尚未绑定成功（见 §3.3 失败语义）。

**缺口 A**：接管时序违反 G「未确认新入口绝不让系统代理指向它」——写代理发生在 relay 监听确认可用之前。若 relay 绑定失败（端口被抢等），系统代理仍指向一个无监听的端口，用户流量被丢弃。

### 3.2 host.rs:1970 —— dispatch 尾部同步 relay（运行中换端口路径）

所有命令（含 RuntimeSet/CoreSettingsSet）走完业务后统一在 dispatch 尾部调 `sync_connection_relay`（1969-1970）。运行中换端口（CoreSettingsSet, 4564+）流程：

1. 前置校验（4564）：running 且 SystemProxy 模式下，`proxy_recovery` 为 None 或注册表当前值非本应用所写 → 拒绝 DiskMemoryDiverged；
2. 构造 `ProxyTransition{old_port, new_port}`（4628/3723，两处重复代码）并**先写指针**（4788 附近）；
3. `scheduler.stop()` → `configure_inbounds` → `scheduler.start()`（新端口核心）→ 4788 段：读注册表，若仍为 old_port 所写才改写为 new_port，否则 DiskMemoryDiverged 回滚；
4. dispatch 尾部 `sync_connection_relay` 绑定新 relay 监听。

**缺口 B**：步骤 3 改写系统代理到 new_port 时，**relay 尚未在新端口绑定**（步骤 4 才绑）。同为「先写代理、后同步监听」。另注意 3723/4628 两段 transition 构造逻辑重复（G 拆分项提及，但本卡不动结构，只在提案中标注）。

### 3.3 host.rs:1268 —— sync_connection_relay 失败仅记标志（半绑定/部分绑定）

```
async fn sync_connection_relay(&mut self) {
    if !Ready { relay.stop(); ... return }
    relay.set_labels(...);
    let healthy = relay.sync(&self.state.core_settings).await;
    if !healthy && !self.relay_failed {
        self.log(RuntimeLogRecord::CoreStartFailed);
    }
    self.relay_failed = !healthy;
}
```

**缺口 C**：`relay.sync` 返回 false（部分绑定失败）时仅置 `relay_failed = true` + 记日志，**不回滚已写的系统代理**。G §2 要求「失败保旧」——外部监听未成套绑定就不应发布 READY / 不应让系统代理继续指向本应用。当前 status 仍为 Ready，事件仍发 RuntimeChanged(Ready)，UI 会显示就绪但用户流量实际黑洞（部分绑定：如 primary 成功 secondary 失败，`sync` 返回 false 但已绑定部分监听）。

### 3.4 relay.rs:1031 —— sync 先撤旧监听再绑新监听

`ConnectionRelay::sync`（1024-1081）：desired targets 与现 listeners 求差集 → 旧监听 abort + await（已修的端口释放等待）→ 逐项 `bind_listener`，失败则 `healthy = false` 继续。特性：
- 同端口同 inner_port 且任务存活 → 保留（`keep` 逻辑），**能复用不拆旧监听**（G 要求已部分满足）；
- 不同端口切换：旧监听先撤后绑新（与 G「能复用则不拆旧监听，同端口不可并存时先制定有界回滚，未确认新入口绝不让系统代理指向它」对照，差在**绑定结果未确认前系统代理已切新值**）；
- `bind_listener` 失败仅置 healthy=false，无回滚（已绑的保留）。

**缺口 D**：`RuntimeSet`/`CoreSettingsSet` 写系统代理与 relay 绑定是**两个独立步骤、无事务性**：4993/4788 先写代理，1970 尾部才绑监听，且绑定失败不回滚。system_proxy.rs 的 `write` 有三键写回滚（写失败时恢复 before），但只保证注册表单次写原子性，不覆盖跨「注册表 vs 监听」的一致性。

### 3.5 关联现场（recovery.rs / 冷启恢复）

- `open_daemon` 末尾 `host.recover_proxy()`（recovery.rs:271 附近调用链）：仅当指针 `proxy_recovery` 存在才恢复，`restore_owned_proxy` 校验「当前值仍是本应用所写（owned 或 transition 口径）」才写回，外部改值不覆盖并返回 DiskMemoryDiverged（测试 `proxy_restore_never_overwrites_an_external_change` 已覆盖）。**冷启崩溃恢复路径基本符合 G 要求**；缺口在运行时事务（§3.1-3.4）。
- `stop_public`（1290）：Stopped 且无 proxy_recovery 时直接幂等返回；否则 stop→restore→落盘。符合「仅当当前值仍是本应用所写才恢复」。
- 桌面模式 `runtime_host_windows`：与 daemon 共用同一 RuntimeHost 事务逻辑（桌面会话)。

## 4. 统一监听事务模型提案（供审核裁定，不写码）

按 G §2 D-02 统一时序，建议将「系统代理接管」重构为显式三阶段事务（改动均落在卡面四文件内）：

**T1 准备（不碰系统代理）**：核心已按候选配置启动（`scheduler.start`，本地回环 inner 端口）→ 调 relay 在**新端口集合**上预绑定外部监听 → 用本地回环夹具对每个外部端口做真实 TCP 握手 + 验证指向（经 inner 端口连通核心）→ 任一失败即中止事务，已绑监听拆除（relay.sync 的 keep/差集逻辑可复用，不拆未变化监听）。

**T2 接管（先恢复记录，后写值，再读回）**：`write_pointer` 落盘 `proxy_recovery`（含会话/原值/代次口径）→ `proxy.write(expected)` → `proxy.read()` 读回核对 == expected（防 partial write）→ 失败走回滚。

**T3 确认释放**：读回成功后置 Ready、清 transition、再写指针；此后才允许 dispatch 尾部对「未变化」的监听做 no-op 校验（保留 sync_connection_relay 作对账哨兵，但失败语义改为：relay 绑定失败且处于 SystemProxy 模式 → 主动撤销系统代理（恢复 previous_proxy）并转 Failed/DiskMemoryDiverged，不再仅记标志）。

**回滚边界（有界）**：任一阶段失败按「先恢复系统代理 → 再停核心 → 再拆监听」逆序；恢复时用 `restore_owned_proxy` 语义（仅恢复本实例所写值，外部改值报 DiskMemoryDiverged 不覆盖）。T1 失败则核心已停/未启，系统代理未被触碰，零影响。

与 G §2 逐条对照：
- 「未确认新入口绝不让系统代理指向它」→ T1 握手确认后 T2 才写代理。
- 「能复用则不拆旧监听」→ 保留 relay.sync keep 逻辑，事务内仅对「变化端口」做拆/绑。
- 「同端口不可并存时先制定有界回滚」→ T1 差集绑定失败即拆已绑新监听，旧监听未拆（因为只在确认后进入 T3 才拆旧——注意：keep 语义下旧端口与新端口不同时旧监听在 T1 期间仍在服务，系统代理还指向旧端口，用户流量不中断；T3 确认后才撤旧监听并改代理，此窗口用 transition 先行落盘保证崩溃可恢复）。
- 「核对当前会话、原值及代次」→ T2 先写 pointer（含 recovery 口径）再写注册表，崩溃后冷启 recover_proxy 按既有语义恢复。
- 「写失败、落盘失败、用户抢改及崩溃逐步注入」→ §5 测试矩阵 W2/W5/W6/W7。

**依赖关系**：本提案不引入新依赖（Mock backend 已存在于 system_proxy.rs `#[cfg(test)]`）。Windows 全门禁要求实跑 `tools/check-all.ps1`（含真实 Xray 集成测试 windows_core），但按 R3 与派工单「单测不得写真实系统代理」，Mock 测试 + 真核集成（不碰 HKCU）组合已满足；真实系统代理会话点验「另授权」。

## 5. 测试矩阵提案（模拟系统代理 + 受控回环夹具）

| # | 场景 | 注入方式 | 断言要点 |
|---|---|---|---|
| W1 | 冷启接管就绪 | MockSystemProxy + 回环夹具全绿 | T1 握手全过 → 代理写入 → 读回一致 → Ready；系统代理在监听可用前**未**被写入（时序断言：记录 write() 调用序 vs bind 完成序） |
| W2 | 运行中换端口 | 起于 old_port，改 CoreSettingsSet 到 new_port | 事务期间旧监听不拆（旧端口可连）；T3 后新端口可连、旧端口释放；系统代理值变更发生在新监听确认后 |
| W3 | 部分绑定失败 | 夹具占用 secondary 端口 | relay.sync 返回 false → 事务中止 → 已绑新监听拆除 → 系统代理未变（仍指旧值/原值）→ 状态非 Ready |
| W4 | 旧链保留 | keep 语义：同端口同 inner_port | 监听任务不重建（任务句柄复用），连接不中断 |
| W5 | 外部改值 | 事务中途 Mock write 外部值 | restore_owned_proxy 返回 DiskMemoryDiverged，不覆盖外部值，proxy_recovery 清空 |
| W6 | 崩溃重启恢复 | 注入 write_pointer 失败 / kill -9 语义（drop host 模拟） | 冷启 recover_proxy 按 proxy_recovery 恢复本实例所写值；外部改值不覆盖；transition 两端口口径均恢复 |
| W7 | 落盘失败 | write_pointer 注入 IO 失败 | 系统代理先恢复（restore_owned_proxy）再停核心；状态 Failed；指针与内存一致（重开一致性由既有迁移测试保障） |
| W8 | SCM/Service 前置 | PC-10 范围，本卡不实现 | 仅验证现有 stop_public 幂等与恢复语义不阻碍 SCM 生命周期（提案标注，不写码） |

测试落点：host.rs 既有 tests 模块（9250+ 代理测试区）、relay.rs tests（2517+ 端口释放区）、recovery.rs tests（单测已在）。新增测试均为内联，不新增文件（卡面白名单约束）。

## 6. 实施边界与回报承诺

- 白名单：`crates/runtime-host/src/{host,relay,system_proxy,recovery}.rs` 四文件，逐字执行 G 矩阵；测试内联于这四文件。
- 基座：60d5e50（若实施时 main 前移，按 G 矩阵对最新 origin/main rebase 后重验基线）。
- 实施提交门禁（提案获批后）：`RUSTUP_AUTO_INSTALL=0`，先验 `cargo test --locked --offline -p runtime-host` 基线绿，再按目标跑 `tools/check-all.ps1 -GitRange 60d5e50..HEAD` 全绿 + 基座至候选 gitleaks 零命中 + Windows 全门禁；缺证标明。
- 单测**绝不写真实系统代理**（HKCU），Mock only；真实系统代理会话点验「另授权」。不碰 v2rayN 进程与其 10808 端口（R3）。
- 不抢 Linux 装配（PC-19a-R2 范围）、不把 SCM 带入（PC-10 范围）。
- 分支定名 `agent/workbuddy/pc14a-ready`，实施期建独立树 `~/source/pCryoxy.wt/workbuddy-pc14a-ready`。
- 单次回报：角色、设备、模型、基座与候选完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。

## 7. 风险与开放点（供审核方裁定）

1. **relay 预绑定与 scheduler.start 的先后**：T1 要求核心先起（握手经 inner 端口过核心），但现有 `scheduler.start` 内含 inbound 绑定；若候选核心 start 失败，relay 预绑定需先拆。顺序提案：核心起 → relay 预绑 → 握手 → T2。此顺序在 RuntimeSet Start 分支内可行，但 CoreSettingsSet 换端口时涉及 stop→start 窗口，事务内核心不可用窗口比现状长（现状：stop→configure→start→写代理→尾部绑 relay）。需审核方确认「窗口拉长换一致性」的取舍。
2. **relay_failed 对账哨兵语义收紧的影响面**：SystemProxy 模式下 relay.sync 失败改撤销代理，LocalProxy 模式维持现状（仅记标志）——避免非 SystemProxy 场景行为变化。
3. **3723/4628 transition 构造重复**：本卡只统一语义不动结构（G 拆分归 00c-refactor1），提案按「行为不变、代码不动」处理，标注待 refactor。
4. **transition 先行落盘与两阶段写指针**：T2 前写 pointer（含 recovery）会短暂出现「指针已记 transition、注册表尚未改」的中间态；崩溃后由 recover_proxy 处理（既有测试已覆盖两端口口径）。W6 需补「中间态崩溃」用例。
5. **会话/代次口径**：G 要求「核对当前会话、原值及代次」。现有 ProxySettings 无会话/代次字段；提案新增内存字段（不进 ProxySettings 序列化结构、不进 DTO），指针 `proxy_recovery` 结构不变——若审核方要求持久化会话标识，需扩 PersistedState 字段（仍在卡面文件 persistence 之外？**不**——PersistedState 定义在 persistence.rs，非本卡白名单）。**此为开放点 O-1**：请审核方裁定「会话核对」实现层位（内存态 vs 持久化扩字段）。
6. **PC-10 交接**：SCM 服务 SID/跨会话代理（Session 0 不直接写交互用户配置）依赖本卡事务原语；提案保证 stop_public 幂等与 recover 语义可复用，详细 SCM 适配留 PC-10。

## 8. 状态与下一步

- 本卡 doing（仅登记占用，提案已交）；未建实施工作树、未建分支、未写产品代码、未跑门禁（提案阶段）。
- 下一步：等待审核方（按派工单为 Antigravity 或 G）对本提案 §4 事务模型、§5 测试矩阵、§7 开放点（尤其 O-1）裁定；获批后按 §6 边界建 `agent/workbuddy/pc14a-ready` 独立树实施。
- 建议审核路径：本交接 → G §2 D-02 对照 → §3 现场证据复核（60d5e50 源码）→ §4/§5/§7 裁定。

## 9. 同步记录

- 认领行已入项目记忆（共享仓提交 4a95b6e）。
- 本交接随认领提交后按规范执行 git-sync 双推（origin Gitee + backup GitHub）。
