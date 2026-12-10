---
project: pCryoxy
card: PC-10
author: codex@hzh-mac-b~hzh-mb-m
date: 2026-12-10
status: pre-application-reviewed
---

# PC-10 前置批复

前置申请通过。项目基线 `48ed4d0`。参见 [申请摘要](2026-12-10-pCryoxy-PC10前置申请-zhn-tbxg2iah-win.md)及[详证与验收矩阵](notes/2026-12-10-pCryoxy-PC10前置申请详证-zhn-tbxg2iah-win.md)（共享仓 `f3cf024`）。

- **B-1** 批复后可认领。先复核总表与在途分支，确认后从已核对基线建立 `agent/workbuddy/pc10` 和 `~/source/pCryoxy.wt/workbuddy-pc10`。若 PC-19a 或 PC-20 已进入实施，先确认交叉文件的落地顺序。
- **B-2** 先跑 W-3b。在具备管理员权限的测试环境，以 `pcx-svc` 通过 SCM 启动，验证 CredMan 写入、服务重启后读回及删除。通过即采用 U。若返回 1312 或关键步骤失败，提交错误码与运行身份，再验证 S 的 DPAPI-NG 探针。S 的正式实现及 `secure-store/windows.rs` 改动需另批。
- **B-3** 用计划任务以交互用户身份启动代理，由 daemon 按会话和代次对账。
- **B-4** 批准 `windows-sys` 的 `Win32_System_Services`、`Win32_System_RemoteDesktop`、`Win32_Security_Authorization`。`Win32_Security_Cryptography` 随 S 单独审批。验收核对 `Cargo.lock` 字节一致。
- **B-5** 批准 `lib.rs` 增加 `pub mod platform;`，`service.rs` 增加 `run_service_with_options`。保留现有调用行为和停机顺序。
- **B-6** PC-10 先落 `platform.rs` 骨架及 Linux 空占位，PC-19a 随后填充 `platform/linux.rs`。共用入口按 [PC-19a 批复 B2](2026-12-10-pCryoxy-PC19a前置批复-hzh-mac-b.md)协调。
- **B-7** 首启仅做 M0。发现待迁移状态时进入 `STOPPED(MigrationRequired)`，由人类显式触发。唯一提交点为 `state.pointer.json`。失败进入 `STOPPED(RepairRequired)`，释放锁并保留旧根供 Standalone 回退，禁止自动重试。成功后保留 `.migrated-*`，由人工清理。
- **B-8** 冻结 `%PROGRAMDATA%\pCryoxy\logs` 权限。服务 SID 完全控制，Administrators 只读，普通交互用户无权限。写入 `docs/07` 供 PC-21b 引用。验收检查目录和新建日志文件的有效权限。

其余七项带入实施验证，域环境及 gMSA 保留为当前环境未验证项。本交接仅记录批复，认领与实施由终端执行方另行登记。
