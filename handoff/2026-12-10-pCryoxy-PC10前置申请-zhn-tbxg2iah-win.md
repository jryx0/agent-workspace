---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc10
model: deepseek-v4.1-flash-1017
date: 2026-12-10
---

# pCryoxy PC-10 前置申请（摘要）

- 性质：**前置申请，不是认领、不是实施**。项目仓**零改动**（`git status` 干净，未建分支/worktree，未追加认领行）。
- 详证（含逐文件白名单、验收矩阵、取证清单全文）：[notes/2026-12-10-pCryoxy-PC10前置申请详证-zhn-tbxg2iah-win.md](notes/2026-12-10-pCryoxy-PC10前置申请详证-zhn-tbxg2iah-win.md)
- 依据：任务卡 v2.0 `PC-10`（依赖 `PC-18b`）、v1.2 §9 追记、需求基线 v1.3 REQ-13/REQ-31/Q-B=A、`docs/05` ADR §3.3/§3.4、PC-03 结卡裁定与 H1～H3 裁定、PC-18b 结卡交接。

## 实查与认领（详见详证 §6.1）

- `origin/main` = **`48ed4d0`**（与人类上次核对一致，上游无新提交；树 `02569fa6…`）。
- 共享仓 `v3.0.13`，`pull --rebase` → up to date（`692529b`）；自检全 OK，`SUSPENDED` 2 项均属 `prnmgt`。
- **PC-10 未认领、无冲突**：项目记忆 13 处命中全为依赖/裁定/待办，无 doing 行；挂起表无 pCryoxy；远端无 `*pc10*` 分支；总表 `todo`。
- 交叉卡 `PC-19a`/`PC-20`/`PC-21b` 均 `todo` 无在途分支；主工作树停在他人分支 `agent/antigravity/pc18b-fix1`（1 个未合并提交，按 `R5` 不碰）。
- 拟议 `agent/workbuddy/pc10` + `~/source/pCryoxy.wt/workbuddy-pc10`，**尚未创建**。

## 四项结论

1. **SCM 与生命周期**：不新建 crate。`pcryoxy-daemon` 加 `--service` 分派，`service.rs` 新增 `run_service_with_options` 把 `Some(WindowsPlatform)` 传入**已存在但恒为 `None`** 的 `platform` 形参；`PlatformExtension`/`PlatformSession`/`PlatformEvent` 已在 `contract.rs` 冻结。SCM 控制码 → 现有 8s deadline 逆序停机。身份：虚拟服务账户 `NT SERVICE\pcryoxy-daemon`（`sc sidtype unrestricted`），不授 `SeTcb`/`SeAssignPrimaryToken`/`SeDebug`，**不用 SYSTEM**（`secure-store::identity()` 已代码级拒绝 SYSTEM/LS/NS）。
2. **凭据与单写者**：ACL 落到 `%PROGRAMDATA%\pCryoxy\`，vault 服务 SID 独占、用户零权限；日志 ACL 本卡冻结供 `PC-21b`。主密钥迁移为 M0～M6 状态机（暂存→校验→最后写指针），旧根**永不自动删除**、改 `.migrated-*` 保留；重启/中断/失败回退逐档有明确口径，失败即 `STOPPED(RepairRequired)` 且**不自动重试**（桌面端锁释放后可 Standalone 启动旧根，业务不中断）。跨进程单写者＝`WriterGuard`（现有）＋SCM 单实例＋**ACL 让并发写根本不可能**，正是 H3「只保证进程内互斥」的补完；H3-1～H3-5 逐条落到服务侧。
3. **会话代理**：**发现一处硬约束**——现有管道 DACL 只放行服务自身 logon SID、`LocalAuth` 只放行自身 peer，Session 0 化后**任何交互用户都连不上**。方案：新增第二条受 ACL 保护的 agent 管道 + 独立 `AgentAuthenticator`（拒 Session 0 冒充、校验活跃会话），**不改 `gateway.rs`/`LocalAuth`**。状态由 daemon 的 `PersistedState` 唯一保存（`proxy_recovery` + 新增 `proxy_session{sid,session,generation}`），代理只是执行器、不持久化；`restore_owned_proxy` 三条判定**逐条保留**，只把执行者换掉。异常/注销/强杀/会话销毁四情形均按代次对账，`current != owned` 时绝不覆盖。
4. **改动面**：`runtime-host`、公开契约（`public_dto.rs`/`ErrorCode`/`proto.lock`/`generated.ts`/`contracts`）、根 `Cargo.toml`、`Cargo.lock` **全部零改动**；主要新增在 `services/windows/` 与 `daemon-server/src/platform/windows/`；需批准项集中在 `windows-sys` features +3、`lib.rs`/`service.rs` 各一处增量、以及与 PC-19a 共享的 `platform.rs`。**PC-19a 交叉中等**（建议 PC-10 先落骨架定形），**PC-20 低-中**（模块并列，冲突集中 `service.rs`），**PC-21b 低**（本卡刻意零改 `host.rs`）。

## 待裁定（8 项，详见详证 §6.3）

| ID | 问题 | 建议 |
|---|---|---|
| B-1 | 立即认领还是批复后认领 | 批复后认领（本轮暂停实施） |
| B-2 | 服务身份：方案 S 虚拟服务账户+文件型密钥（需改 `secure-store`）／方案 U 专用账户+CredMan 现状（零改） | **先跑 W-3b 探针再定**，倾向 U |
| B-3 | 代理启动：计划任务／`Run` 键／服务代建进程 | 计划任务（服务无 `SeTcb`，代建不可行） |
| B-4 | `windows-sys` features +3 | 批准（不新增包） |
| B-5 | `lib.rs` + `service.rs` 增量（PC-18a/18b 已结卡文件） | 批准（纯增量，各 1 处） |
| B-6 | `platform.rs` 与 PC-19a 排序 | PC-10 先落骨架，PC-19a 后填 |
| B-7 | 服务首启是否自动迁移 | **不允许**，首启探测后 `STOPPED(MigrationRequired)` 等人类触发 |
| B-8 | 日志目录 ACL 冻结值 | 按 §2.3，写入 `docs/07` |

## 未实测（8 项，详见详证 §6.4）

最关键是 **CredMan 在服务 SID / 专用账户下是否返回 1312**（决定 B-2），其次为 `sidtype unrestricted` 后 vault/锁 DACL 实际形态、Session 0 服务端 + Session 1 客户端的 `GetNamedPipeClientSessionId` 取证、`SERVICE_CONTROL_SESSIONCHANGE` 在低权限账户下的投递、8s 与 SCM 30s 的余量、DPAPI-NG 在虚拟账户下行为。本会话 `SessionId=1`、**未提权**，`sc.exe` 需 Admin。

## 拟议实施顺序（9 步，详见详证 §6.2）

探针 W-3b → SCM 骨架 → 数据根/ACL → 迁移状态机 → 凭据可读 → 代理 bin/通道 → 代次对账与异常恢复 → 崩溃残留 → 文档冻结与结卡。每步独立可回退。

**本轮到此暂停，等待批复。**
