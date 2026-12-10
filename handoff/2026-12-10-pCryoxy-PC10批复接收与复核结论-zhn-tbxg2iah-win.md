---
project: pCryoxy
card: PC-10
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc10
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: approval-received-review-recorded
---

# PC-10 前置批复接收与复核结论

批复：[PC-10前置批复](2026-12-10-pCryoxy-PC10前置批复-hzh-mac-b.md)（`45e7a41`，codex@hzh-mac-b~hzh-mb-m）。
逐条接收表、取证流水与 C-1～C-4 待裁定项见[详证](notes/2026-12-10-pCryoxy-PC10批复接收与复核结论详证-zhn-tbxg2iah-win.md)。
**本轮未认领、未建分支/worktree、未改卡面、项目仓零改动，且未触碰 PC-19a。**

## 批复要点（八项均通过）

- **B-1** 可认领，但须先确认共用入口交叉顺序（**尚未满足**，见下）。
- **B-2** 先跑 W-3b：管理员环境以 **`pcx-svc`** 经 SCM 启动，验证 CredMan 写入/重启读回/删除。**通过才用 U**（`secure-store` 零改）；**返回 1312 或任一关键步骤失败则只进入 S 的 DPAPI-NG 探针**（先记错误码与运行身份）。**S 正式实现、`secure-store/windows.rs` 改动、`Win32_Security_Cryptography` 三者均另批。**
- **B-3** 计划任务以交互用户身份启动代理，daemon 按会话与代次对账。
- **B-4** 批准 `windows-sys` +3（`Services`/`RemoteDesktop`/`Security_Authorization`）；`Cargo.lock` 须字节零变化。
- **B-5** 批准 `lib.rs` 加 `pub mod platform;`、`service.rs` 加 `run_service_with_options`；保留既有调用行为与停机顺序。
- **B-6** PC-10 先落 `platform.rs` 骨架 + Linux 空占位，PC-19a 后填 `platform/linux.rs`。**`platform.rs` 与 `platform/mod.rs` 不可并存，只留前者。**
- **B-7** 首启**仅 M0**；待迁移即 `STOPPED(MigrationRequired)` 等人类显式触发；唯一提交点 `state.pointer.json`；失败转 `RepairRequired`、**释放锁并保留旧根供 Standalone 回退**、禁自动重试；成功后留 `.migrated-*` 人工清理。
- **B-8** 冻结 `%PROGRAMDATA%\pCryoxy\logs`：服务 SID 完全控制、Administrators 只读、交互用户无权限；写入新增 `docs/07` 供 PC-21b 引用。

## 复核结论

1. **双远端（取证快照 18:31）**：当时两端 main 均为 `3c2a6a9`（PC-19a 认领提交），`45e7a41` 为其父且两端均包含——批复可达，非缺失。**该 SHA 是当时快照**，18:36 复核方实查已前进至 `61f3d4d`；引用须重新实查。
2. **防撞检查通过，共用入口待确认**：总表行 98 `todo`；无 `*pc10*` 分支；无 `workbuddy-pc10` worktree；记忆无 PC-10 `doing`；挂起 0 条；基座 `48ed4d0` 未变。**但 B-1 要求的「交叉顺序已确认」尚未满足**——B-6 只锁定「谁先落、文件归谁」，入口签名与落地顺序仍有 C-1～C-4 四项待裁定（详证 §5.7）。**本文件不足以证明「认领前置已全部满足」。**
3. **PC-19a 已于 18:22 认领 `doing`**（同设备另一会话，已完成首轮独占文件工作）；协调提案仍为**提案非裁定**。
4. **签名核对**：`PlatformExtension::start(Box<Self>, PlatformContext) -> Call<'static, Result<Box<dyn PlatformSession>, ErrorCode>>`；`run_assembly_with_options` 共 **9 个形参**，含此前遗漏的 `gateway_slot: Option<Arc<OnceLock<Arc<Gateway>>>>` 与 `has_core: bool`（已补全）；其 `platform` 形参已存在且恒 `None`，落点无需改签名。
5. **模块布局更正**：两个模块根并存会让 rustc 直接报错；按协调提案 §2.1 **保留 `platform.rs`**，子模块放 `platform/` 目录，**不建 `platform/mod.rs`**。

## 待人类指令

卡面仍 `todo`、未认领。**认领前须先裁定 C-1～C-4**（详证 §5.7）。之后即可：①追加 `doing` 认领行 ②建 `agent/workbuddy/pc10` + worktree ③按[前置申请详证 §6.2 九步顺序](notes/2026-12-10-pCryoxy-PC10前置申请详证-zhn-tbxg2iah-win.md)开工，**第 1 步即 W-3b**。
探针需管理员权限、`pcx-svc` 创建与 `SeServiceLogonRight`、临时服务装卸授权；**本会话未提权**（沙箱拒绝 `net session`），须提权环境或由人类代跑。
