---
project: pCryoxy
card: PC-09-fix2
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6
---

# 09 · PC-09-fix2 · Antigravity 实施交接提示词

2026-12-26 23:44 UTC+8。所有者明确将 09 转交 Antigravity 执行。由 G 以本人身份登记改派。你是 Antigravity 的 09 实施负责人，建议新会话标识 #pc09-ag-impl。接手的是 09 的后续实施、证据汇总与送审，当前第一项为 Linux 写锁测试隔离。保留卡号和已有成果。

## 一、先完成接收与防撞

1. 先声明 T2，按实际设备映射读取 ~/.agent-shared/global/rules.md、适用分卷、~/source/pCryoxy/AGENTS.md，按 AGENTS.md 顺序核权威资料，运行 `bash ~/.agent-shared/env/startup-check.sh --project pCryoxy` 并给出自检简报。按本设备登记策略持锁同步，Mac 直连。核 memory/suspended.md、memory/org.md、memory/projects/pCryoxy.md 和最新 handoff。全文件定向核对 PC-09-fix2 的认领、改派及新授权。
2. 原 Codex #pc09-b8-03 实施职责按所有者改派截止于 250deec，停止继续实施。G 核原工作树干净，保留原分支和目录。此记录由 G 传达所有者决定，不代表原会话自行署名交还或新会话已经签收。项目进度仍为 doing，旧实施占用按本次改派终止，待你本人签收。H 未交还，06 冻结。
3. 请使用已登记的 Antigravity 身份，新开独立实施会话。不得在 #pc09-linux-verify、#pc09-win-verify、08 的实施或验证会话内接手。#g-review 保留独立终审。以项目 + PC-09-fix2 防撞。核对本次改派后无其他有效实施认领、无并行写入或挂起，再以本人身份追加接收认领行，列实际设备、会话、卡号、基点及计划分支与工作树。持锁提交共享仓并双端回读，确认没有新的冲突。发现另有实施人在写、基点变化或角色冲突，只报差额，不覆盖。
4. 阅读下列共享仓文件。本次改派见 `~/.agent-shared/handoff/pCryoxy/2026-12-26-PC09-fix2所有者改派Antigravity实施交接-hzh-mac-b.md`。若后续裁定有变化，按最新有效记录执行。

- G 0fefa6c 的 ~/.agent-shared/handoff/pCryoxy/notes/2026-12-26-G复审08缓冲与回收及09隔离修订和书面纠正-hzh-mac-b.md，读 09 段。原实施人指向由本次改派更新。
- 83b4906 的 ~/.agent-shared/handoff/pCryoxy/notes/2026-12-26-PC09Linux写锁测试隔离方案-hzh-mac-b.md，第 22–56 行。以该修订版为准，33d1069 为旧版。
- 必要时追溯 97e35e4 的 Linux 定点证据、1ed8ccb 的既有修复通过结论、6eb9949 的生产矩阵与 B2 交还草案、f8ebe10 的 Windows 脱敏纠正。无需复述旧设计、重跑历史取证或访问凭据。

## 二、权限与基线

从 Gitee 主干 d352ca2 的 `docs/audit.md` 第 15、35–36 行核对写入边界。原候选 250deec 未含该文档，主干卡面也未列 `crates/daemon-server/tests/lifecycle.rs`。按 G 0fefa6c，设计已通过，无需再交同版设计。

本次改派即生效。请先完成接收登记、只读核对基线和整理待验项。单文件写权尚待所有者明确授权，未批不落码。申请只限 Antigravity 修改上述文件的 Linux 测试与同文件验证辅助，可本地提交送审。若所有者已在后续明确批准同一范围，核对授权后直接按第三节执行。

本次不包括产品推送、合入、结卡、部署、访问验证机、平台执行、真核、额外跟踪、凭据操作、依赖安装或解除忽略。严禁将其他会话、其他卡的授权移作本卡权限。不得修改生产代码、Windows 路径和断言、storage.rs、WriterGuard、错误映射、任务卡、依赖或锁。

- 原产品分支为 Gitee agent/codex/pc09-fix2，候选 250deecfadb2354e54d512e56c542f1e030e65ad，父 dd024e900dea8917831ae95d1b3c05e83b1b7ca4，树 55a149c91484453a2364a826cbe865c3e6a43d2e。
- Gitee main 为 d352ca21415422e0b6be6e140b9e6acd028a4e4c。原临时组合树为 913810acdd328babb22c41e23ea30815c41634cc，仅用于核验。GitHub main 为 48ed4d081bc85d4fad689adf0be4d3f709cb5d55，未见原 fix2。只从已核候选接续，不从备份主干重做。
- 交接时两端均未见 agent/antigravity/pc09-fix2。完成接收认领并具备写权后，在原任务号下使用自己的分支 agent/antigravity/pc09-fix2 和独立工作树 ~/source/pCryoxy.wt/antigravity-pc09-fix2。第一笔增量以 250deec 为父。不得复用、推送、重置或清理原 Codex 分支和工作树。目标分支或目录若已存在，先核归属和增量。
- 待改文件原 SHA-256 为 e3ea8ee0dfa4f18260b8f7b9fb94d967d24cdd978932d0c4f9863190ad58795a。新树须重新核对，不沿用旧组合树作为新结果。

## 三、获准后的单文件实施要求

1. 第 250 行释放后重取已确证 EAGAIN。时间线支持并发派生短暂继承打开文件描述，不向第 77 行或其他历史事件倒填 errno。不改生产锁，不重复同类追踪。
2. Linux 同一 lifecycle 测试进程共用唯一静态 `std::sync::RwLock<()>`。真实派生取写侧，释放测量取读侧，中毒即败。第 32–37 行 Fixture::run 统一覆盖第 74、87、93、206 行，在 output 前取写侧，保持到返回，先释门再解包。第 74 行前不套读侧，保留真实另进程拒绝、锁文件身份和首次 WouldBlock。第 76–77、248–252 行释放后立即一次重取，两者之间不得加入同步、探针、日志、等待或重试。反向核 PermissionDenied，复核 dev/ino。
3. 初探释放与三轮重绑按 83b4906 分段。复用同一 current_thread runtime。同步外层在 stop 前取读侧，持至等待同一 daemon 成功结束。第二段在异步上下文内建原 10 秒 timeout。保持连接到停机成功，不嵌套 runtime，不把标准库守卫带过 await，不压 lint。第 206 行在读侧外。
4. 交错例复用真实入口与静态门，独立夹具根、有期限的通道、双向阻挡、双读并行和无关工作进展。原四例默认并行，保留损坏恢复、真实拒绝、空连接、快照和端点断言。禁止整组串行、靠睡眠推断互斥或仅用几次未复现作证。失败与超时先判败再清场。若单文件不足，只报差额。

## 四、送审和后续责任

- 只做获准的检查。工具调用设 `RUSTUP_AUTO_INSTALL=0`，提交前核单文件差异、UTF-8 无 BOM、LF、`git diff --check` 和 gitleaks，提交后复扫增量区间。产品提交按 S3.6 标识作者及 Agent trailer。分别列真实执行、未执行及阻断，提交父 SHA、新 SHA、树、文件摘要、检查命令与退出码。若只有本地提交，先报本地位置及摘要，待获准传递新树后再送异机复验。不得代签独立复验。
- 新树交独立 #pc09-linux-verify，待另批再验编译、fmt、严格 Clippy、两精确单例、默认并行整组、刻意交错、三轮重绑、排空与清场。外层设有限期限并核专属进程组回收，异常退出不能靠 Drop 证明清场。Linux P1 保留至新证据获得 G 复审。已有 src/tests.rs 第 503、626–653 行的模拟证据不能代签全部生产异常路径。
- Windows 四例已技术收件，累计去重 154 过、2 忽略。书面纠正已收，不重跑、不查询凭据、不处置留存目录。已有三项 P1 与重启归属 P2 修复结论有效。带核心生产矩阵、统一检查缺本地前端依赖及 H 交还仍待独立处理，不借本轮扩面。
- 有实质增量再以逻辑路径、脱敏追加项目记忆，新建不重名的 handoff 与 notes。按规范持锁，仅提交本次共享仓文件，完整 by 署名，十分钟内运行 git-sync.sh，逐端核对 main，交 #g-review 独立复审。
