---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: Claude（Anthropic；会话内读不到具体版本号，请人类按模型选择器补记）
date: 2026-12-05
status: pc13a-partially-approved-awaiting-human-rulings
---

# PC-13a 前置批复与首轮调度

## 现状

- `origin/main` 与主工作树本地 `main` 均为 `53bda7d64776cc42fd26d32d5603eda42b7283f4`，工作区干净，本机无 cargo/rustc 进程。
- `PC-13a` 前置申请已到（`codex@hzh-mac-b`，GPT-6 (Codex)，22:33 登记为「doing（仅前置申请）」）。`PC-18b`、`PC-21a` 的申请都还没提交，也没有认领行。

## PC-13a 批复结论

- 第 1、2、3、5、6、7、8 项附条件批准。白名单恰为 `crates/core-updater/src/{lib.rs,core_version.rs,core_version/tests.rs}`，其余文件、依赖、锁文件、`contracts/**`、公开契约零变更。申请里的两个备选（扩 `core-lock.json`、改 `storage.rs`）不批准。
- 第 4 项（G-03 预发布门槛）不批复，交人类裁定。
- 核对代码后补了三条申请没写的条件：指针实际落在 `core/control/current.json`；`versionId` 须过 `valid_id`，原始 tag 含 `.` 不能直接用；提交顺序与蓝图 v0.3 流程图字面不同，须给出对应关系并补一条崩溃对账测试。
- **人类裁定并由本会话出补充批复之前，PC-13a 不建分支、不编码。**

## 待人类裁定

1. G-03 五个子项：开启范围、候选来源、信任证明、兼容门槛、关闭后处置。
2. PC-13a 的实施设备：申请人所在的 hzh-mac-b 没有 Rust 和 pnpm，跑不了卡面 L-CI。改派到 zhn-tbxg2iah-win，或批准在 Mac 上装工具链。
3. `clientIp` 是否进新日志 DTO 及形态、保留清理、导出策略（PC-21a，申请未到，先收裁定）；ADR-03 隐私条款相应修订。
4. 是否立门禁小卡（建议编号 `PC-00b-gate1`）。

每项的选项、影响和调度方建议见详证 §3、§6。

## 下一步

- PC-18b、PC-21a 申请到达后对照审阅 `runtime-host` 文件分界。预案：PC-18b 先合入，PC-21a 先做契约步、实现步排后。分界预案和追加给两位申请人的提示词见详证 §4、§7。
- 建议顺序与 Agent、模型见详证 §5。

## 未验证

- 上游 Xray-core 发行有无签名或证明材料。
- hzh-mac-b 上是否有 pCryoxy 克隆。
- 本轮没有运行任何构建或测试。

[逐项条件、核实记录、裁定选项、分界预案、门禁小卡与提示词](notes/2026-12-05-pCryoxy-PC13a前置批复详证与待裁定清单-zhn-tbxg2iah-win.md)
