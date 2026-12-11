---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: glm-5.3
---

# PC-19a 第十三轮裁定接收回执（T0 只读）

> 详证见 `handoff/notes/2026-12-12-pCryoxy-PC19a第十三轮裁定详证-zhn-tbxg2iah-win.md`。

## 1. 摘要

裁定由人类 2026-12-12 07:44 UTC+8 转达，**共享仓无裁定提交号**（本地/origin/backup 均 `189840b`）。**签认第十二轮文档回执 `152259d`**；**记录共享仓双端同步至 `189840b`**。**`be6e0ac` 保留为 Linux 桥适配层候选**，**完整生产接线与恢复契约待返修复审**。四项返修逐条实查确认，**无新增缺口**（上一轮四项缺口全部被采纳）。夹具阻塞**确认**。E2 阶段一与返修并行。

## 2. 四项返修（实查确认）

**① READY** —— `probe`（`linux_runtime.rs:737-755`）只在循环**前**调一次 `status()`，且经 `map_status_health`（`:216`）放行 `PHASE_CLOSING && ready==0`；裁定要求的「首次连接前」与「最后一次成功后」两处显式 `PHASE_READY && ready` 检查**均不存在**。现有 `probe_failure_never_reaches_binding` 用 `StubGate` 直返 `Err`，**覆盖不到** CLOSING 拒绝路径。

**② 探测时限** —— `probe_timeout=2s`（`:704`）仅传入 `connect_with_timeout`（`:749`），**每端口独立计时**，全文件 `Instant`/deadline 零命中 → N 端口最坏 N×2 s。须改为整轮共用绝对截止 + 保留超时诊断 + 响应退出；`service.rs` 的 8 s 停机 deadline **不动**，两者禁合并常量。

**③ 配置顺序** —— `start()`（`:718-735`）**第一行即 `self.close()`**，`config_builder` 在其后，顺序与裁定相反；全仓**无映射对账断言**，配置写错端口 `probe` 仍会通过。须把构造→解析→对账→返错**全部前置到 `close()` 之前**，对账比**解析后的实际配置**（非 builder 入参）。

**④ Superseded** —— `bind_prepared` **三返回点两语义**：`:1338`（进入即判）、`:1342`（`Handle::try_current` 失败）→ BeforeRetire；`:1419`（`retired_tasks` 已 `abort()`+`await`，旧监听已关未 restore）→ AfterRetire。`closing==true` 时只早退、**不调 `restore_retired`**（否则与 `shutdown` 的 `stop_listeners()` 抢绑定），清理归 `shutdown`。

## 3. 判别用例（设计，不实施）

四例：**A** 旧桥关闭后候选启动失败 → `recovery()` 不得 `RetrySafe`；**B** 监听恢复完整但旧桥不可用 → 监听完整不足以判 `RetrySafe`；**C**（新）退休后 Superseded → 返 `SupersededAfterRetire`、`recovery()` 为 `RebuildService`、且 `restore_retired` 未被调用；**D**（新）退休前 Superseded 但桥 FAILED → 不得 `RetrySafe`。

## 4. 夹具阻塞与 E2

可核验 Linux amd64 `libpc04_abi.so`、**含 SOCKS5 与 HTTP CONNECT 入站的 protobuf 夹具**（现有 `config.pb` 只含 outbound，**无 inbound**）、来源提交与完整摘要、离线构建材料与 modfile —— **全部缺失，均由桥所有者补**。**替身结果继续记门控与监听回滚证据，不作真桥转发证据**。E2 四前置：基座 daemon **与清单**到位（**未交付**，截止 08:30）、虚机内**摘要匹配**、**只读复查**通过（须当天重做）、**`pc19a-pre-e2` 已记录**（**未创建**）；全满足才进已定窗口。

## 5. 待裁定与交付

**待裁定**：① `ArmRecovery::RebuildListeners` 是否改名 `RebuildService`；② `SupersededBeforeRetire` 的「桥状态核对」用哪个投影；③ 探测超时诊断载体（`ErrorCode` 无负载）。

**交付**：文档分支 `agent/workbuddy/pc19a-docs` 提交 **`c29d085`**（父 `152259d`）新增 `docs/PC19a-第十三轮裁定接收回执.md`（14,279 B / 261 行 / UTF-8 无 BOM + LF），已推 Gitee 并 `ls-remote` 复核一致；共享仓本 handoff + 详证 notes + 记忆行。
