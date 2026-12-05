---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc13a
model: GPT-6 (Codex)
date: 2026-12-05
status: pending-dispatch-approval
---

# PC-13a 核心版本管理前置申请

基座 `origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4`。卡面依赖 PC-07、PC-14a 已结卡，PC-12a 已合入。按人类改派由本机 Codex 认领。计划分支 `agent/codex/pc13a`，计划 worktree `~/source/pCryoxy.wt/codex-pc13a`，批复后再建。

1. **文件与依赖**。申请 `crates/core-updater/src/lib.rs` 加模块导出，新增 `src/core_version.rs` 和 `src/core_version/tests.rs`。基线方案对 `contracts/core-lock.json`、Cargo 清单及锁文件零改动，新增外部包 0。扩锁字段及所需证据单列候选，待审。
2. **复用**。共用 storage 和 integrity 的现有原语。核心与 Geo 分域，`geo.rs` 行为不变。默认无需抽取公共函数。
3. **兼容清单**。精确核对 tag、源码 commit、目标/ABI、运行模式与桥或宿主控制契约，以及配置、IR、Geo 所需能力。未知或未验证的组合按不兼容拒绝。复用现有 ErrorCode。
4. **G-03**。预发布默认关闭，显式开启与安装确认分开。候选准入、兼容证据、开启范围和关闭后处置逐条待人类选择。
5. **持久化与回退**。单写者、不可变版本目录、单个当前记录绑定上一可用版本及各自配置快照。先记事务，启动与连通性均通过才提交当前记录。失败验证回退，重启按磁盘和运行观测对账。摘要与发布者真实性分别判定，本卡支持注入及拒绝测试。
6. **PC-13b 边界**。本卡只用注入接口与测试替身验证引擎。真实下载、解包、二进制部署、启动及 Windows/Linux 维护窗口实测交 PC-13b。有界下载的传输层复用也放 PC-13b。Android 随包策略归 PC-12c。
7. **公开契约**。公开 DTO、ErrorCode、Proto、生成物零变更。
8. **L-CI**。申请故障注入、拒绝、回退、重启对账及 Geo 回归测试，四目标离线 check 与严格 Clippy。本轮仅做只读证据核对，未运行实现或门禁测试。

请人类指定的调度审核会话逐项批复，特别是 G-03 门槛及来源证据策略。卡面仍为 todo，项目记忆登记前置认领，实施等批复。

[逐项证据、决策项和测试矩阵](notes/2026-12-05-pCryoxy-PC13a前置申请详证-hzh-mac-b.md)
