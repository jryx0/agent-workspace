---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-ready
model: GLM-5.3
---

# PC-14a-ready 认领与监听接管提案（仅提案阶段·摘要）

> 完整生产路径图、四处现场逐行证据、统一事务模型与测试矩阵详证见
> `notes/2026-12-14-pCryoxy-PC14a-ready生产路径图与事务提案详证-zhn-tbxg2iah-win.md`（16.7 KB）。

## 背景

按 G 正式派工单第 37 行指派 WorkBuddy · GLM-5.3，仅提案阶段，不建实施工作树、不写产品代码。基座 60d5e50（相对 48ed4d0 仅 UI 三文件，runtime-host 零变化）。主工作树 2efc399 由 pc18b-fix1 占用，未触碰。

## 前置核验（命令证据）

- PC-14a 21cb839 经 `git merge-base --is-ancestor` 退出 0，已在 origin/main 60d5e50；
- 三路防撞全空：分支 0 / worktree 0 / 提交 grep 0；suspended.md pCryoxy 零挂起；
- 共享仓写前 pull --rebase 最新（dce96c4），git.lock 独占。

## 核心结论（缺口证实）

基座 60d5e50 四处现场实查证实 G §2 D-02 缺口全部成立：

- **A｜host.rs:4993**：`RuntimeSet` Start 分支在核心启动后、**relay 同步前**写系统代理——违反「未确认新入口绝不让系统代理指向它」；
- **B｜host.rs:1970**：dispatch 尾部才 `sync_connection_relay`，运行中换端口（CoreSettingsSet 4788）先改代理后绑监听，存在窗口；
- **C｜host.rs:1268**：relay 绑定失败仅置 `relay_failed` 标志，不回滚已写系统代理，状态仍 Ready（用户流量黑洞）；
- **D｜relay.rs:1031**：`sync` 先撤旧监听再绑新监听（keep 语义已有），但绑定结果确认前系统代理已切值，跨「注册表 vs 监听」无事务性。

冷启恢复路径（recovery.rs `recover_proxy`/`restore_owned_proxy`/`stop_public`）基本符合 G「仅恢复本实例所写、外部改值不覆盖」要求，缺口集中在运行时事务。

## 提案要点（待裁定）

1. **三阶段事务模型**：T1 准备（核心起→relay 预绑→回环握手验证指向，不碰代理）→ T2 接管（先写恢复记录落盘→写代理→读回核对）→ T3 确认（置 Ready→清 transition→再写指针→撤旧监听）。失败按「恢复代理→停核心→拆监听」有界逆序回滚；LocalProxy 模式 relay 失败语义维持现状。
2. **测试矩阵 W1–W8**：冷启就绪 / 换端口旧链保留 / 部分绑定失败 / keep 复用 / 外部改值不覆盖 / 崩溃重启恢复（含 transition 中间态）/ 落盘失败 / SCM 前置标注。全部 Mock+回环夹具，不写真实 HKCU。
3. **开放点 O-1**：G「核对当前会话、原值及代次」——会话/代次若需持久化须扩 `PersistedState`（persistence.rs，**不在本卡白名单**），请审核方裁定实现层位（内存态 vs 持久化扩字段）。
4. **取舍确认**：事务化后核心不可用窗口略长于现状（换一致性）；3723/4628 transition 重复代码本卡不动结构（归 00c-refactor1）。
5. **边界**：白名单四文件 `crates/runtime-host/src/{host,relay,system_proxy,recovery}.rs`，测试内联；不抢 PC-19a-R2 Linux 装配、不把 SCM 带入；实施分支 `agent/workbuddy/pc14a-ready`，获批后建独立树；门禁 `cargo test --locked --offline -p runtime-host` 基线先行 + `tools/check-all.ps1` 全绿 + 区间 gitleaks。

## 状态与下一步

本卡 doing（提案已交未开工）。等待审核方裁定事务模型、测试矩阵与 O-1 后实施。认领行与详证已提交共享仓：认领 4a95b6e、详证随本摘要一并提交后 git-sync 双推。
