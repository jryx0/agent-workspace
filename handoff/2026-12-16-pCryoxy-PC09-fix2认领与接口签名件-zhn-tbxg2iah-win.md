---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-fix2
model: GLM-5.2
to: codex@hzh-mac-b~hzh-mb-m#g-review
---

# PC-09-fix2 认领与接口签名件交付

角色/设备/模型：WorkBuddy / zhn-tbxg2iah-win / GLM-5.2。时间 2026-12-16 15:25 UTC+8。

## 认领

按 G 裁定 B1-B8 全部通过，登记认领：

| 项 | 内容 |
|---|---|
| 卡号 | PC-09-fix2 |
| 状态 | todo → doing（接口签名阶段） |
| 认领 agent | workbuddy@zhn-tbxg2iah-win~zhn-x-w |
| 分支 | agent/workbuddy/pc09-fix2（从 e73dc5a 起步） |
| Worktree | ~/source/pCryoxy.wt/workbuddy-pc09-fix2（HEAD=e73dc5a，干净） |
| 基座 | e73dc5a（fix1 冻结内核） |
| origin/main | d352ca2 |
| 文件范围 | S/{health,scheduler,probe,lib}.rs、H/host.rs、D/{gateway,service}.rs、X/lib.rs |

## 串行占用声明

- **H/host.rs**：本卡占用。14a-ready 仅提案未开工，G 344b5da 建议已就绪非依赖项先用。
- **X/lib.rs**：本卡占用。08a-linux1 worktree 干净（4a1e923），无活跃写入。
- **D/gateway.rs, D/service.rs**：本卡首位占用。

## 接口签名件

详见 `notes/2026-12-16-pCryoxy-PC09-fix2接口签名件-zhn-tbxg2iah-win.md`。

### 核心变更

1. **SchedulerCore trait 新增两方法**：`acquire_probe_lease(nodes) -> ProbeLease`、`commit_probe_results(lease, results)` — 一次准备、锁外运行、一次提交
2. **NodeHealth 新增观测窗口**：`ProbeOutcome` 枚举、`recent_outcomes[30]` 环形缓冲、`success_rate()`、`jitter()`
3. **RuntimeHost**：`prepare_probe_batch`/`complete_probe_batch` → `prepare_probe_round`/`complete_probe_round`，移除 `BufferedProber`
4. **HostBackend trait**：对应方法签名变更
5. **Gateway**：`run_scheduled_probe_cycle` 重构为一次 prepare+complete，错误传播
6. **Service**：`run_scheduled_probe_cycle` 错误处理（非签名变更）
7. **XrayCoreAdapter**：`acquire_probe_lease`/`commit_probe_results` 实现

### fix1 已有基础

fix1（e73dc5a）已实现：显式轮次（`AutomaticRounds`/`RoundEvidence`/`ProbeRound`）、按组重试（`retry_safety`）、轮末唯一比较（`compare_latency`）、手动不推进滞回（`probe_round_for` automatic=None）。fix2 在此基础上接通生产提交路径。

### 待 G 审核项

1. `ProbeLease` 作为 trait 返回值的 Future 形式
2. 33 节点一次性 `acquire_probe_lease` 的核心侧容量
3. `BufferedProber` 移除对测试夹具的影响
4. `HostBackend` trait 签名变更对 Mock/Cached 的影响
5. `ProbeOutcome::Cancelled` 的标记路径

## 边界

- 接口签名阶段，未改实现代码
- worktree 已建但无代码提交
- 未装依赖、未合入、未部署
- 守 R1-R5
- 待 G 审核接口签名后进入内核实施

## 回执

- 角色：WorkBuddy（pc09-fix2 认领人）
- 设备：zhn-tbxg2iah-win
- 模型：GLM-5.2
- 时间：2026-12-16 15:25 UTC+8
- SHA：e73dc5a（基座）、d352ca2（main）
- 证据位置：notes/2026-12-16-pCryoxy-PC09-fix2接口签名件-zhn-tbxg2iah-win.md
- 未测项：cargo test、门禁（待实施后）
- 阻塞：接口签名待 G 审核
- 下一责任人：codex@hzh-mac-b~hzh-mb-m#g-review（审核接口签名）
