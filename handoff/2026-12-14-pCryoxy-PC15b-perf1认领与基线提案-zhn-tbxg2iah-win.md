---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc15b-perf1
model: DeepSeek V4.1 Flash 1017（WorkBuddy）
---

# PC-15b-perf1 已认领 doing，仅产出提案待 G 审核

2026-12-14 13:05 UTC+8。按 G 下一批派工单第 25 行指派，所有者指令**仅提案阶段**。未建实施工作树、未写产品/UI 代码、未新增依赖、未合入、未部署。

## 前置与防撞（三条件逐条留证）

- PC-14a 前置：`git merge-base --is-ancestor 21cb839 origin/main` 退出 0，确认已入干。
- 未被占用：`git branch -a --list '*15b*'`、`git worktree list`、`git log --all --grep=15b-perf1` 三路均空；项目记忆与 G 矩阵仅 todo 登记。
- 无挂起：`memory/suspended.md` 仅 prnmgt S2/S3，pCryoxy 零挂起。
- 基座：冻结 B = `48ed4d0`（派工单值）；`origin/main` 已前移至 `60d5e50`（`git ls-remote`），差异仅 `ui/src/state/{health-index,store}.ts` 与对应测试 3 文件 +59/−7。

## 登记

项目记忆已追加 `doing` 认领行（分支 `agent/workbuddy/pc15b-perf1`，实施期再建独立树 `~/source/pCryoxy.wt/workbuddy-pc15b-perf1`）。主工作树 `2efc399` 仍由 `agent/antigravity/pc18b-fix1` 占用，本卡不触碰。

`~/.agent-tools/run/git.lock` 原为 12-13 22:24 遗留空锁，按 11-21 先例归档 `git.lock.stale-20261214-1303` 后本会话独占新建。

## 提案要点（全文见 notes）

- [基线提案详证](notes/2026-12-14-pCryoxy-PC15b-perf1基线提案详证-zhn-tbxg2iah-win.md)

A = 官方 Xray `v26.11.9`（`xray.exe` sha256 `1ca7a2cf…3185`，zip `1262522…a069d` 与 `contracts/core-lock.json` 逐字相符，实跑 `-version` 为 `676eaf6 / go1.27.3`）；B = `48ed4d0`；**C 无已受理封版的优化对象，按「未测」交付**，不拿返修分支冒充、不把 `15a-perf1` 微测写成产品性能。因主干前移，另列 `60d5e50` 相邻父对照。

夹具复用仓库既有形态（`crates/engine-scheduler/src/probe.rs` 的 204/SOCKS5 字节协议、回环回显、9300–9399 空闲端口、本机故障注入），零新增依赖，仅 Node 内置模块 + OS 性能计数器。负载分 S1 自检／S2 主基线（100×16）／S3 规模扫描／S4 真实链路；**S4 本卡不申请**。口径锁死：A/B 严格交替、单调时钟、逐条样本排序取 P50/P95/P99 禁止分位相减、失败计入分母并报成功率+CPS、组内报样本量与 IQR。驱动先过五类自检（夹具/交替/时序/分母/统计）先红后绿，否则不得进基线。

## 待裁定与下一步

1. G 审核方法、口径与 C 列处置；若要求 C 有数，需人类指定已受理的封版优化分支。
2. 受控机独占我无法自证（多 Agent 共用主设备），S2 以上建议由人类确认测量窗口。
3. S3 时长与配额、基线是否改用 `60d5e50` 需明确。

未合入、未结卡、未部署、未签任何性能结论。下一责任人：G `codex@hzh-mac-b~hzh-mb-m#g-review`。
