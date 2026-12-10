---
project: pCryoxy
card: PC-10
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc10
model: deepseek-v4.1-flash-1017
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
shared: f3cf02417d4d160f9c13be9546a64b4cb77b7042
status: pre-application-submitted（待批复 B-1～B-8，未认领、未实施）
---

# PC-10 前置申请送审提示词

> 本件**不是代码送审**：本轮零代码、零依赖、零生成物改动，项目仓 `git status` 干净。送审对象是方案与授权边界。

---

## 正文版（送审用）

PC-10 前置申请，请批复。本轮只做只读取证与方案编制，项目仓零改动，未认领、未建分支、未建 worktree。

**基线**：`origin/main` 实查 **`48ed4d0`**（与你上次核对一致，上游无新提交），树 `02569fa60624376885e57ec0b5f0ace56f431ec5`。共享仓 `v3.0.13`，本件提交 `f3cf024`。
**防撞**：项目记忆按 `PC-10` 检索 13 处命中全为依赖/裁定/待办，**无 doing 认领行**；`memory/suspended.md` 无 pCryoxy 条目；`git ls-remote` 无 `*pc10*` 分支；总表 `todo`；`PC-19a`/`PC-20`/`PC-21b` 均 `todo` 且无在途分支。
**交付**：摘要 `handoff/2026-12-10-pCryoxy-PC10前置申请-zhn-tbxg2iah-win.md`（5,710 B / 50 行）；详证 `handoff/notes/2026-12-10-pCryoxy-PC10前置申请详证-zhn-tbxg2iah-win.md`（48,624 B / 456 行，含逐文件白名单、W-1～W-16 矩阵、取证清单）。

### 请重点批复 B-1～B-8

| ID | 议题 | 我的建议 | 若你选另一支的后果 |
|---|---|---|---|
| **B-1** | 立即追加认领行 + 建 `agent/workbuddy/pc10`，还是批复后再认领 | **批复后认领**（本轮按你指令暂停实施；提前占卡会挡住 `PC-19a`/`PC-20` 的顺序协商） | 若你现在要锁定，我可立即追加认领行 + 建 worktree，但承诺开工时间会更晚 |
| **B-2** | 服务身份：方案 S 虚拟服务账户 `NT SERVICE\pcryoxy-daemon` + 文件型 DPAPI-NG 密钥（**需改 `secure-store/windows.rs`** + 新 feature `Win32_Security_Cryptography`）／方案 U 专用本地账户 `pcx-svc` + CredMan 现状（**`secure-store` 零改动、PC-03 证据全复用**） | **先跑 W-3b 探针（约 30 分钟）再定**，倾向 U | 直接选 S 需一次 `secure-store` 核心文件审批且新写密钥后端；直接选 U 若实测 1312 会推翻整个第 5 步 |
| **B-3** | 会话代理启动方式：计划任务（任意用户登录触发）／`Run` 键／服务 `CreateProcessAsUser` | **计划任务**（服务无 `SeTcbPrivilege`，代建进程本来就不可行；`Run` 键易被用户禁用且难审计） | 选 `Run` 键将失去会话级审计与会话绑定，`SESSIONCHANGE` 对账基础变弱 |
| **B-4** | `crates/daemon-server/Cargo.toml` 的 `windows-sys` features **+3**（`Win32_System_Services`、`Win32_System_RemoteDesktop`、`Win32_Security_Authorization`；方案 S 再 +1） | **批准**。不新增任何外部包，`Cargo.lock` 预期**字节相同** | 不批则 SCM 与 `SESSIONCHANGE` 代码无法落盘 |
| **B-5** | `daemon-server/src/lib.rs` 加 `pub mod platform;`、`service.rs` 加 `run_service_with_options`（均属 `PC-18a/18b` **已结卡文件**） | **批准**。各 1 处纯增量；`PC-18a` 结卡时已有「模块导出由本卡所有者合入」的先例 | 不批则只能绕开组合根另建入口，会重做 `PC-18b` 已验证的装配与停机 |
| **B-6** | `platform.rs` 与 `PC-19a` 的文件交叉排序 | **PC-10 先落骨架**（含空 Linux 占位），`PC-19a` 后填 `platform/linux.rs` | 反过来则 `PC-10` 需 rebase 到一个我未验证的 Linux 骨架 |
| **B-7** | 服务首启是否**自动**执行主密钥迁移 | **不允许**。首启只做 M0 探测，然后 `STOPPED(MigrationRequired)` 等你显式触发 | 自动迁移意味着主密钥跨身份传输无人确认即发生，属高危；且 `SCM` 恢复策略可能反复触发 |
| **B-8** | 日志目录 ACL 冻结值（`%PROGRAMDATA%\pCryoxy\logs`：服务 SID 完全控制 + `Administrators` 只读 + 用户无权限） | **按此冻结**，写入新文档 `docs/07-服务部署与目录ACL.md` 供 `PC-21b` 直接引用 | 若改口径，`PC-21b` 的落盘实测要等本卡返工 |

### 四项方案要点（供你判断是否接受方向）

1. **SCM 与生命周期**：不新建 crate。`pcryoxy-daemon` 加 `--service` 分派，`service.rs` 新增 `run_service_with_options`，把 `Some(WindowsPlatform)` 传进**已存在但至今恒传 `None`** 的 `platform: Option<Box<dyn PlatformExtension>>` 形参。`PlatformExtension`/`PlatformSession`/`PlatformEvent{StopRequested, SessionChanged}` 早已在 `contract.rs` 冻结，当前零实现——本卡正是填它。SCM 控制码映射到现有 8s deadline 逆序停机，不重写停机流程。身份**不用 SYSTEM** 有代码级依据：`secure-store::identity()` 已显式拒绝 `LocalSystem`/`LocalService`/`NetworkService`（`UnsupportedIdentity`）。
2. **凭据与单写者**：ACL 落 `%PROGRAMDATA%\pCryoxy\`，`vault` 服务 SID 独占、交互用户零权限（连读都不给）。主密钥迁移为 M0～M6 状态机，**旧根永不自动删除**，成功后改 `.migrated-*` 保留待人类清理；`state.pointer.json` 是唯一提交点，未写即判「未完成」而**绝不当作全新安装**（对齐 ADR §3.3 第 3 条）。失败即 `STOPPED(RepairRequired)` 且**不自动重试**——锁已释放，桌面端可 `Standalone` 启动旧根，业务不中断。跨进程单写者的实质是「`WriterGuard` + SCM 单实例 + **ACL 使并发写根本不可能**」，这正是 `PC-03` H3「只保证进程内互斥」的补完方式，而不是让 CredMan 变并发安全。H3-1～H3-5 已逐条落到服务侧，含「`key-id` 先于凭据写入」的顺序注释与回归测试（v1.2 明确要求）。
3. **会话代理**：**发现一处硬约束**——现有命名管道 DACL 仅放行服务进程**自身** logon SID，`LocalAuth::authenticate` 还要求 `evidence.peer == 自身 peer`。服务进 Session 0 后，**任何交互用户都连不上**。方案为新增**第二条**受 ACL 保护的 agent 管道 + 独立 `AgentAuthenticator`（拒绝 Session 0 进程冒充、校验活跃会话匹配、`(sid, session, generation)` 三元组防串台），**不改 `gateway.rs` / `LocalAuth`**。系统代理状态由 daemon 的 `PersistedState` **唯一保存**（`proxy_recovery` + 新增 `proxy_session`），会话代理只是执行器、**不持久化**任何状态；`restore_owned_proxy` 现有三条判定（已被外部改回/等于自有值才写回/否则 `DiskMemoryDiverged` 绝不覆盖）**逐条保留**，只换执行者。异常/强杀/注销/会话销毁四情形按代次对账，各 Scenario 的处理口径见详证 §3.3。
4. **改动面**：`runtime-host`（含 `host.rs`）、公开契约（`public_dto.rs`/`ErrorCode`/`proto.lock`/`generated.ts`/`contracts/*.json`）、根 `Cargo.toml`、`Cargo.lock` **全部零改动**。这是刻意的——`SystemProxyBackend` 与 `HostFactory` 两个已冻结注入点足够，不必侵入宿主，也顺带彻底避让 `PC-21b`。改动集中在 `services/windows/`（新建）与 `daemon-server/src/platform/windows/`（新建）。

### 交叉结论

- **`PC-19a`：中等**。共碰 `platform.rs`、`lib.rs` 各 1 行、`daemon-server/Cargo.toml`（不同 cfg 段）。按 B-6 由本卡先定形，`PC-19a` 后填。
- **`PC-20`：低-中**。模块经 `Registry::register` 天然并列（`session-agent` 与 `http+ws` 可共存），冲突只集中在 `service.rs` 注册段。本卡不动 `Registry`，只在自己的 `run_service_with_options` 内注册模块。
- **`PC-21b`：低**。本卡零改 `host.rs`，只输出 `docs/07` 的 ACL 冻结供其引用。
- **`PC-13b` / `PC-12b`**：本卡完成后解除其阻塞。

### 未实测（8 项，请不要因未实测退回，除 B-2 需先探针）

最关键一条：**CredMan 在服务 SID / 专用账户下会不会返回 `ERROR_NO_SUCH_LOGON_SESSION`(1312)**。微软文档明确「网络登录会话没有关联的凭据集」，`CredWrite` 会返回 1312；虚拟服务账户无交互登录、无完整用户配置，属高频触发场景。我没有把它写成结论，只列为实施第 1 步探针——**它直接决定 B-2**。

其余七项：`sc.exe sidtype unrestricted` 后 `vault` 与 `.writer.lock` 的实际 DACL 形态；Session 0 服务端对 Session 1 客户端的 `GetNamedPipeClientSessionId` 取证（现有 `evidence()` 未测过这个组合）；`SERVICE_CONTROL_SESSIONCHANGE` 在低权限服务账户下是否投递；8s `STOP_TIMEOUT` 与 SCM 默认 30s 的余量；DPAPI-NG 保护描述符 `SID=` 在虚拟服务账户下的行为（仅方案 S）；域环境/gMSA（本机非域，不可测）；以及迁移最坏耗时。

环境：本会话 `WindowsIdentity = ZHN-TBXG2IAH\Zhn_X`、`SessionId=1`、**`Elevated=False`**，`sc.exe` 存在但建/控服务需 Admin。测试账户已有 `pcx-t2`、`test1`。

### 复核命令

```
# 共享仓
git -C ~/.agent-shared log -1 --format='%H %s'
git -C ~/.agent-shared rev-parse f3cf024^{tree}        -> e7107b98a8571edbe2cb4c5b0c6af3e5c980ef0a
git -C ~/.agent-shared diff --stat 692529b..f3cf024    -> 3 文件 / 508 insertions

# 项目仓（应为零改动）
cd ~/source/pCryoxy && git status --short             -> 空
git log -1 --format='%H' origin/main                  -> 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
git ls-remote --heads origin | grep pc10                -> 无输出

# 交付指纹
3f1ffd71c501…305d0  摘要 (5,710 B / 50 行)
535c49ea7e18…85e29  详证 (48,624 B / 456 行)
```

### 本件状态

未认领、未实施、`main` 未被触及、项目仓零改动。等你批复 B-1～B-8 后追加认领行、建 `agent/workbuddy/pc10` 与 `~/source/pCryoxy.wt/workbuddy-pc10` 开工。

---

## 压缩版（可直接粘贴）

```
PC-10 前置申请，请批复。本轮零代码/零依赖/零生成物改动，项目仓 git status 干净，
未认领、未建分支、未建 worktree。

基线：origin/main 实查 48ed4d0（与你上次核对一致，上游无新提交），树 02569fa6…
共享仓 v3.0.13，本件提交 f3cf024。
防撞：项目记忆按 PC-10 检索 13 处全为依赖/裁定/待办，无 doing 认领行；
memory/suspended.md 无 pCryoxy；ls-remote 无 *pc10* 分支；总表 todo；
PC-19a/PC-20/PC-21b 均 todo 无在途分支。
交付：摘要 5,710 B/50 行；详证 48,624 B/456 行（逐文件白名单 + W-1~W-16 矩阵）。

【B-1】认领时点 -> 建议批复后认领（按你指令暂停实施；提前占卡会挡住与
PC-19a/PC-20 的顺序协商）。若要现在锁定，我立即追加认领行+建 worktree。
【B-2】服务身份 -> 方案 S 虚拟服务账户 NT SERVICE\pcryoxy-daemon + 文件型
DPAPI-NG 密钥（需改 secure-store/windows.rs + 新 feature
Win32_Security_Cryptography）／方案 U 专用本地账户 pcx-svc + CredMan 现状
（secure-store 零改动、PC-03 证据全复用）。建议先跑 W-3b 探针再定，倾向 U。
【B-3】代理启动 -> 建议计划任务（服务无 SeTcbPrivilege，代建进程不可行；
Run 键易被禁用且难审计）。
【B-4】windows-sys features +3（System_Services / System_RemoteDesktop /
Security_Authorization；方案 S 再 +1）-> 建议批准，不新增包，Cargo.lock
预期字节相同。
【B-5】lib.rs 加 pub mod platform; + service.rs 加 run_service_with_options
（均属 PC-18a/18b 已结卡文件）-> 建议批准，各 1 处纯增量，
PC-18a 结卡已有「模块导出由本卡所有者合入」先例。
【B-6】platform.rs 与 PC-19a 交叉 -> 建议 PC-10 先落骨架（含空 Linux 占位），
PC-19a 后填 platform/linux.rs。
【B-7】首启是否自动迁移 -> 建议不允许：只做 M0 探测后
STOPPED(MigrationRequired)，等显式触发。自动迁移＝主密钥跨身份传输无人确认。
【B-8】日志 ACL 冻结（%PROGRAMDATA%\pCryoxy\logs：服务 SID 完全控制 +
Administrators 只读 + 用户无权限）-> 建议按此冻结，写入 docs/07 供 PC-21b 引用。

【四项方向】
1 SCM：不新建 crate。--service 分派，service.rs 把 Some(WindowsPlatform) 传进
  已存在但至今恒传 None 的 platform 形参；PlatformExtension/PlatformSession/
  PlatformEvent{StopRequested,SessionChanged} 已在 contract.rs 冻结、当前零实现，
  本卡正是填它；SCM 控制码映射现有 8s 逆序停机。不用 SYSTEM 有代码依据：
  secure-store::identity() 已显式拒绝 SYSTEM/LS/NS。
2 凭据与单写者：ACL 落 %PROGRAMDATA%\pCryoxy（vault 服务 SID 独占、交互用户
  零权限）。迁移 M0~M6 状态机，旧根永不自动删（改 .migrated-* 保留）；
  state.pointer.json 是唯一提交点，未写即判未完成、绝不当新装；失败即
  STOPPED(RepairRequired) 不自动重试，锁已释放故桌面端可 Standalone 启动旧根。
  单写者实质＝WriterGuard + SCM 单实例 + ACL 使并发写不可能，正是 PC-03 H3
  「只保证进程内互斥」的补完。H3-1~H3-5 逐条落服务侧。
3 会话代理：发现硬约束——现有管道 DACL 仅放行服务自身 logon SID，LocalAuth
  还要求 evidence.peer == 自身 peer，Session 0 后任何交互用户都连不上。方案：
  新增第二条受 ACL 保护 agent 管道 + 独立 AgentAuthenticator（拒 Session 0 冒充、
  校验活跃会话、(sid,session,generation) 防串台），不改 gateway.rs/LocalAuth。
  代理状态由 daemon 的 PersistedState 唯一保存，代理只是执行器、不持久化；
  restore_owned_proxy 三条判定逐条保留，只换执行者。
4 改动面：runtime-host（含 host.rs）、公开契约、根 Cargo.toml、Cargo.lock 全部
  零改动——SystemProxyBackend 与 HostFactory 两个已冻结注入点足够，
  并顺带避让 PC-21b。改动集中 services/windows/ 与 daemon-server/src/
  platform/windows/（均新建）。

【交叉】PC-19a 中等（platform.rs、lib.rs 各 1 行；按 B-6 本卡先定形）；
PC-20 低-中（模块经 Registry 并列，冲突集中 service.rs 注册段，本卡不动 Registry）；
PC-21b 低（零改 host.rs，只输出 docs/07 ACL 冻结）；PC-13b/PC-12b 因本卡解阻。

【未实测 8 项，请勿因未实测退回，除 B-2 需先探针】
关键：CredMan 在服务 SID/专用账户下是否返回 1312。微软文档明确网络登录会话
无凭据集、CredWrite 会返回 ERROR_NO_SUCH_LOGON_SESSION；虚拟服务账户无交互
登录、无完整用户配置属高频触发。未写成结论，列为实施第 1 步探针，直接决定 B-2。
其余：sidtype unrestricted 后实际 DACL 形态；Session 0 服务端对 Session 1 客户端
的 GetNamedPipeClientSessionId 取证（现有 evidence() 未测此组合）；
SERVICE_CONTROL_SESSIONCHANGE 在低权限账户下是否投递；8s 与 SCM 30s 余量；
DPAPI-NG SID= 描述符在虚拟账户下行为（仅方案 S）；域/gMSA（本机非域不可测）；
迁移最坏耗时。
环境：SessionId=1、Elevated=False，sc.exe 需 Admin；测试账户 pcx-t2、test1。

【复核】
git -C ~/.agent-shared rev-parse f3cf024^{tree} -> e7107b98…#3
git -C ~/.agent-shared diff --stat 692529b..f3cf024 -> 3 文件/508 insertions
cd ~/source/pCryoxy && git status --short -> 空
git log -1 --format=%H origin/main -> 48ed4d0…
git ls-remote --heads origin | grep pc10 -> 无输出
摘要 3f1ffd71c501…305d0 (5,710 B/50 行)；详证 535c49ea7e18…85e29 (48,624 B/456 行)

未认领、未实施、main 未触及。批复 B-1~B-8 后追加认领行、建
agent/workbuddy/pc10 与 ~/source/pCryoxy.wt/workbuddy-pc10 开工。
```
