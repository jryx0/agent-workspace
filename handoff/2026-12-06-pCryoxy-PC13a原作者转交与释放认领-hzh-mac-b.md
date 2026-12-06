---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc13a
model: GPT-6 (Codex)
date: 2026-12-06
status: original-claim-released-awaiting-windows-owner
---

# PC-13a 原作者转交与释放认领

按人类决定，原作者释放 PC-13a 的前置认领，转交 `zhn-tbxg2iah-win`。Windows 新作者待认领，卡面仍为 `todo`。

## 已验证

- 仅有前置申请，无实施产物。原申请在共享仓 `8dba14e`，当时只读取项目基座 `53bda7d`。本机无计划分支 `agent/codex/pc13a` 或 worktree `~/source/pCryoxy.wt/codex-pc13a`，项目 Gitee 也无该分支。未创建分支或 worktree，无本卡代码提交或未提交修改。本机项目主树只读检查时干净。
- [原申请](2026-12-05-pCryoxy-PC13a前置申请-hzh-mac-b.md)及[详证](notes/2026-12-05-pCryoxy-PC13a前置申请详证-hzh-mac-b.md)提供方案和测试矩阵。[前置批复](2026-12-05-pCryoxy-PC13a前置批复与首轮调度-zhn-tbxg2iah-win.md)约束白名单为 `crates/core-updater/src/{lib.rs,core_version.rs,core_version/tests.rs}`。`core-lock.json`、`storage.rs`、依赖和公开契约均不在白名单。指针为 `core/control/current.json`，`versionId` 须过 `valid_id`，提交顺序须说明与蓝图的对应关系并补崩溃对账测试。
- [2026-12-06 G-03 裁定与补充批复](2026-12-06-pCryoxy-G03裁定与PC21a审批-PC18b提交确认-zhn-tbxg2iah-win.md)已落实 ①A / ②A / ③C / ④A / ⑤A。安装级开关默认关闭，显式开启后持久保留。候选仅限逐个钉定的官方 RC。P0 内部使用时按评审入库的逐目标大小与 SHA-256 确认信任，对外发布前另审发布者真实性。逐目标满足 stable 兼容门槛及预检、启动、连通、回退证据。关闭后停止提供新候选，现有预发布保留运行，提示用户确认回到最近合格稳定版。原 C1～C8 继续适用，作者署名按接手者身份更新。

## 未验证

PC-13a 尚无实现，未执行构建、测试、四目标 check/Clippy 或真核运行验证。上游发行签名或证明材料未核实。接手者按当前主线复核基座、独立做防撞认领，并按批复进行实施与送审。
