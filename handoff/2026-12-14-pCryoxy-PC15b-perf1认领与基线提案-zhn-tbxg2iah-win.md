---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc15b-perf1
model: DeepSeek V4.1 Flash 1017（WorkBuddy）
---

# PC-15b-perf1 已认领 doing，提案已交、未开工

2026-12-14 13:20 UTC+8。按 G 下一批派工单第 25 行指派，所有者指令**仅提案阶段**。未建实施工作树、未写产品/UI 代码、未新增依赖、未合入、未部署、未签任何性能结论。

## 前置与防撞（三条件逐条留证）

- PC-14a 前置：`git merge-base --is-ancestor 21cb839 origin/main` 退出 0，确认已入干。
- 未被占用：`git branch -a --list '*15b*'`、`git worktree list`、`git log --all --grep=15b-perf1` 三路均空；项目记忆与 G 矩阵仅 todo 登记。
- 无挂起：`memory/suspended.md` 仅 prnmgt S2/S3，pCryoxy 零挂起。
- 基座：冻结 B = `48ed4d0`（派工单值）；`origin/main` 已前移至 `60d5e50`（`git ls-remote`），差异仅 `ui/src/state/{health-index,store}.ts` 与对应测试 3 文件 +59/−7。

## 登记与现场

项目记忆已追加 `doing` 认领行（分支 `agent/workbuddy/pc15b-perf1`，实施期再建独立树 `~/source/pCryoxy.wt/workbuddy-pc15b-perf1`）。主工作树 `2efc399` 仍由 `agent/antigravity/pc18b-fix1` 占用，本卡不触碰；复核 `git worktree list` 中 15b 为 0、`git branch --all --list '*15b*'` 为 0，确认未建实施树。

`~/.agent-tools/run/git.lock` 原为 12-13 22:24 遗留空锁（无持有内容、无进程持有），按 11-21 先例归档 `git.lock.stale-20261214-1303` 后本会话独占新建，收尾即释放。

## 结论摘要（全文与回报表见 notes）

- [基线提案详证](notes/2026-12-14-pCryoxy-PC15b-perf1基线提案详证-zhn-tbxg2iah-win.md)（含 §12 结论七条、§13 审核交接回报表）

1. **认领合规**：三前置均以命令证据成立，无口头推断。
2. **状态为「提案已交、未开工」**：`doing` 仅表示已登记占用，不代表已有实施产出。
3. **A/B 可执行**：A 二进制 `1ca7a2cf…3185`（34,864,640 B）与 zip `1262522…a069d` 均与 `contracts/core-lock.json` 逐字相符，实跑取到 `676eaf6 / go1.27.3`；B `48ed4d0` 在本地对象库存在。
4. **C 列「无合格对象 → 未测」**（本卡最重要不利结论）：`09-fix1`、`00c-audit` 仍返修，`15a-perf1` 已合入即属 B，无「已受理封版的单项优化」可作 C。拒绝用返修分支冒充，拒绝把 Map 索引微测外推为产品性能。
5. **基线前移分歧未擅自裁定**：按 §6 增列 `60d5e50` 相邻父对照，但冻结基线仍为 `48ed4d0`，是否改用交审核方与人类。
6. **受控机独占无法自证**：本机多 Agent 共用，只能登记窗口，S2 以上建议以「人类确认测量窗口」为前置。
7. **未签任何性能结论**：平台整体性能、「两倍」目标、预算阈值（冻结权按 §6.3 属人类，16a 前依 15b 实测）均未签。

## 待裁定

1. G 审核方法、口径与 C 列处置；若要求 C 有数，需人类指定已受理的封版优化分支。
2. S2 以上测量窗口需人类确认（受控机独占不可自证）。
3. S3 时长与配额、基线是否改用 `60d5e50` 需明确。

下一责任人：G `codex@hzh-mac-b~hzh-mb-m#g-review`。

## 同步留痕

两次提交均双推 Gitee `origin` 与 GitHub `backup`，逐远端 `ls-remote` 核验 SHA 一致；提交身份用 `git -c user.name=zhn-workbuddy -c user.email=workbuddy@zhn-tbxg2iah-win` 一次性指定，未改共享仓 `.git/config`。
