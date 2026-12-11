---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: glm-5.3
---

# PC-19a 第十二轮裁定接收回执（T0 只读）

## 1. 摘要

裁定由人类 2026-12-12 07:19 UTC+8 转达，**共享仓无裁定提交号**（origin/本地均 `7077c5c`）。`be6e0ac` **接受为 Linux 桥适配层候选**，**完整生产接线与恢复契约暂不签**，**真桥实测继续挂起**；门禁与两条变异作为**监听回滚分类证据**接受。四条裁定**全部与源码一致**，第 2、3、4 条缺口**多于所列**。

**本轮唯一实质新增结论**：`native/xray-bridge/abi/fixture/main.go` 生成的 `config.pb` **不含任何 inbound**，裁定第 4 条「已生成的 protobuf 夹具可单独用来验证桥」**在当前仓内不成立**。

## 2. 逐条核对

**① 落点合适、生产入口待补 —— 一致，缺口两项**。`LinuxBridgeGate` 在 `linux_runtime.rs:676`、`arm_gated` 在 `relay.rs:1089`，落点 2 成立。`host.rs:1284` 仍走 `relay.sync()`，`arm_gated` 调用点仅 `relay.rs` 内 5 处 `#[cfg(test)]`；`LinuxBridgeGate::new` 零调用。**新增**：(a) `map_status_health`（`:216`）对 `PHASE_CLOSING && ready==0` 返 `Ok`，`probe` 放行正在关闭的桥，「显式 `PHASE_READY && ready`」未实现；(b) `probe_timeout=2s` 只用于**单次**连接，`probe` 串行循环**无 deadline**，N 端口最坏 N×2 s，与 `service.rs` 8 s 停机 deadline 冲突。TCP 只证 accept、端口竞争须单独验证 —— 接受；`occupied_inner_port_fails_before_binding` 用替身，非真桥。

**② `config_builder` 注入 —— 接受，两处待补**。同源成立（config/probe/bind 消费同一 `PreparedInnerBindings`）；但**无对账断言**（配置端口集合 vs `targets` 无校验，写错探测也会通过）；且**构造顺序与裁定相反** —— `start()` 第一行 `self.close()`（`:724`）无条件关旧桥，配置构造在其后，正是「旧桥已关未恢复」的成因。裁定要求的前置校验须移到 `close()` 之前。

**③ 两档语义不足 —— 一致，缺口 4 条**。`recovery()` 只把 `BindFailedRollbackIncomplete` 判 `RebuildListeners`。(a) `BridgeStart`：`close()` 已关旧桥；(b) `Probe`：桥在跑、无清理、无可用性判断；(c) **`Superseded` 同变体两语义** —— `:1338`（retire 前，安全）与 `:1419`（`retired_tasks` 已 abort 并 await **之后**，旧监听已关未 restore）；(d) `RebuildListeners` 文档只讲监听、不覆盖桥。建议 `RebuildListeners`→**`RebuildService`**，`RetrySafe` 收窄为「监听与桥均与调用前一致」；`Superseded` 须拆变体或让 `ArmError` 携带「监听是否被触碰」维度，否则判别用例无法表达断言。两个判别用例（旧桥关闭后候选启动失败／监听恢复完整但旧桥不可用）**设计已写入，本轮不实施**。

**④ 最短真桥路径 —— 接受，夹具环节不成立**。`.so` 全仓零命中；`go`/`zig`/`cargo` 本机均无，WSL 为 `Stopped`；`replay-linux.sh` 硬校验 go1.27.4 + zig 0.16.0 + 1,318,088 B xray 包（`3932cefe…`）三者均缺。**新发现**：`fixture/main.go` 的 `config.pb` 只含 outbound（`sys/reject`、`sys/direct`）+ dispatcher/dns/router，**无 inbound**，无法跑 SOCKS5/HTTP CONNECT —— 须桥所有者补**带 SOCKS5 与 HTTP CONNECT 入站的夹具变体**。替身结果继续记门控证据。E2 阶段一可独立推进：产物未交付（截止 08:30），`pc19a-pre-e2` 未创建。

## 3. 交付与边界

- 项目文档分支 `agent/workbuddy/pc19a-docs` 新增 `docs/PC19a-第十二轮裁定接收回执.md`（14,211 B）；共享仓本 handoff + 记忆行。
- **同步完成**（07:36 重跑 v3.3）：origin 与 backup 均 `275be35`，脚本核验 + 独立 `ls-remote` 双验一致。
- T0 只读：**未写代码、未改源码/依赖/`native/**`、未登录虚机、未启停创建任何对象、未代签**。守 R1／R4／R5。E5 待验；暂不镜像 GitHub；PC-19a 仍 doing，**不合入、不结卡**。
