---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc10
model: deepseek-v4.1-flash-1017
date: 2026-12-10
---

# pCryoxy PC-10 前置申请｜Windows SCM 服务、服务 SID 凭据与会话代理协作

- 性质：**前置申请，不是认领，不是实施**。按人类 2026-12-10 指令「本轮交付前置申请，拟议代码及依赖变更待批复后执行」。
- 本轮仅做只读取证与方案编制；**项目仓零改动**（`git status` 干净，未建分支、未建 worktree、未追加认领行）。
- 依据：任务卡总表 v2.0 `PC-10`（依赖 `PC-18b`，状态 `todo`）；任务卡 v1.1/v1.2 §9 追记；需求基线 v1.3 REQ-13/REQ-31/Q-B=A；`docs/05` ADR §3.3、§3.4；PC-03 结卡裁定与 H1～H3 人类裁定；PC-18b 结卡交接。

## 0. 结论摘要

1. **依赖已满足、无认领冲突**，可认领。基线 `origin/main` 实测 `48ed4d0`（与人类上次核对一致，上游无新提交）。
2. **不需要新建 crate、不新增外部依赖包**。SCM 入口复用 `pcryoxy-daemon` 二进制新增 `--service` 分派；会话代理为同一 package 新增第二个 bin。所需 Win32 能力仅通过 `windows-sys` **feature** 增补，`Cargo.lock` 预期零变化。
3. **公开契约零变更**：不加 `Command`、不改 `ErrorCode`、不动 `public_dto.rs` / `proto.lock` / `generated.ts`。会话代理走内部 IPC，不属于公开 DTO 面。
4. **三个必须先裁定的决策点**（详见 §6）：B-1 认领时点；B-2 服务身份形态（虚拟服务账户＋文件型密钥 vs 专用本地账户＋CredMan 现状）；B-3 会话代理启动方式。
5. **一处硬约束发现**：现有 `daemon-server` 的命名管道 DACL 与 `LocalAuth` 都只放行「服务进程自身的 logon SID / peer」，Session 0 化之后**任何交互用户都无法连接**。PC-10 必须新增一条受 ACL 保护的代理通道与独立鉴权，但要做到不改 `gateway.rs`。

---

## 1. Windows SCM 服务入口、Session 0 运行身份、服务 SID 与最小权限

### 1.1 服务入口形态（复用 PC-18b 生命周期）

现状（`main 48ed4d0` 实测）：

| 现有构件 | 位置 | 与 PC-10 的关系 |
|---|---|---|
| 组合根 | `crates/daemon-server/src/main.rs`（bin `pcryoxy-daemon`，`--data-dir` / `--core-dir`） | 新增 `--service` 分派，其余参数解析与 `run_local_with_options` 保留不动 |
| 停机信号 | `main.rs` 的 `SetConsoleCtrlHandler` → `STOP: AtomicBool` → `run_local_with_options(shutdown)` | SCM 停机改为 `HandlerEx` 置同一停止条件，**复用同一 shutdown future 契约** |
| 装配 | `service.rs::run_local_with_options_and_auth` → `run_assembly_with_options` | 该函数**已有** `platform: Option<Box<dyn PlatformExtension>>` 形参，当前恒传 `None`；PC-10 只需新增一个服务态入口把 `Some(WindowsPlatform)` 传进去 |
| 平台协作契约 | `contract.rs::PlatformExtension` / `PlatformSession` / `PlatformEvent{StopRequested, SessionChanged}` | 已冻结、当前无实现（空脚手架），正是本卡落点 |
| 单写者 | `storage.rs::WriterGuard`（`.writer.lock` OS 排他锁 + 目录/锁文件 ACL 与重解析点校验） | 直接复用，不改协议 |
| 优雅停机 | `run_assembly_with_options` 的 `stop_transports` 逆序 + `STOP_TIMEOUT` 8s | 服务态下 SCM `SERVICE_STOP_PENDING` 的 checkpoint 只要把 deadline 映射到 8s 内即可，不重写 |

**拟改点（最小）**：`main.rs` 增加 `--service` 分支 → `service::run_service(options)`；`service.rs` 增加 `run_service_with_options`，构造 `WindowsPlatform`（`PlatformExtension`）并复用 `run_assembly_with_options`。SCM 的 `ServiceMain` / `HandlerEx` / `SetServiceStatus` 全部关在 `platform/windows.rs` 内，`service.rs` 只看见 `PlatformSession` trait。

`HandlerEx` 受理的控制码与映射：

| SCM 控制 | 处理 | 映射到现有机制 |
|---|---|---|
| `SERVICE_CONTROL_STOP` / `SHUTDOWN` | 置停止条件，状态置 `STOP_PENDING`，按 checkpoint 递增等待 | 与 `main.rs` 的 `STOP` 语义合一 → 现有 shutdown future |
| `SERVICE_CONTROL_INTERROGATE` | 回报当前状态 | 直返 |
| `SERVICE_CONTROL_SESSIONCHANGE`（`WTS_SESSION_LOGON` / `LOGOFF` / `LOCK` / `UNLOCK`） | 转 `PlatformEvent::SessionChanged{sid, session, kind}` | **权威的登录/注销信号源**，见 §3 |
| `SERVICE_CONTROL_PRESHUTDOWN`（可选） | 若注册，需 `SERVICE_ACCEPT_PRESHUTDOWN` 且同截止时间内完成 | 建议 P0 不注册，避免与 8s deadline 冲突 |
| 其他 | 返回 `ERROR_CALL_NOT_IMPLEMENTED` | — |

启动顺序（对齐 ADR §3.3 冻结的 5 步，不新增第 6 步）：`ReportStatus(START_PENDING)` → 校验配置与数据根 ACL → `WriterGuard::acquire` → 主密钥迁移/打开 vault → 恢复宿主与 relay → 挂平台会话（`PlatformExtension::start` → `recover_owned`）→ 注册 IPC 模块 → `ReportStatus(RUNNING)`。任一步失败：逆序回收、`ReportStatus(STOPPED, dwWin32ExitCode=固定错误)`、非零退出，**不在争锁失败时进入重试循环**（避免 SCM 恢复策略把 `PermissionDenied` 当成可恢复故障反复拉起）。

### 1.2 Session 0 运行身份与最小权限

- 服务进程运行在 **Session 0**，无桌面、无 `HKCU` 目标用户上下文、无 `CreateProcessAsUser` 所需特权（低权限账户无 `SE_TCB_NAME` / `SE_ASSIGNPRIMARYTOKEN_NAME`）。
- 因此 **PC-10 明确不做**：不写任意用户 `HKCU`、不代用户创建进程、不建网卡/改路由（后者归 P1 `PC-P1-04b` 的独立特权组件，REQ-31 / Q-B=A 已裁定）。
- 权限清单（P0 目标）：

| 能力 | 是否授予 | 说明 |
|---|---|---|
| `SeServiceLogonRight` | 是（仅该服务账户） | `sc.exe` 注册即隐式写入 |
| 交互登录 `SeInteractiveLogonRight` | **否** | 从 `Users` 组移除或 `Deny log on locally` |
| 管理员组 | **否** | 安装时需要管理员，运行时不带 |
| `SeTcbPrivilege` / `SeAssignPrimaryToken` / `SeDebugPrivilege` / `SeLoadDriver` | **否** | 一律不授，防越权拉起 |
| `SeChangeNotifyPrivilege`（bypass traverse checking） | 保留（系统默认） | 不改 |
| 数据根写权限 | 仅服务 SID | ACL 见 §2.1 |
| 日志目录写权限 | 仅服务 SID＋管理员读 | 本卡冻结（v1.2 C-6） |

- **服务 SID**：以 `sc.exe sidtype pcryoxy-daemon unrestricted` 让服务取得 `NT SERVICE\pcryoxy-daemon`（`S-1-5-80-…`）形式的不受限服务 SID；该 SID 可写入文件 ACL，且不依赖账户密码。这也是任务卡「服务 SID ACL」的直接落点。

### 1.3 与 PC-18b 的边界（不重做已结卡内容）

PC-18b 已交付并可复用的部分：无 GUI 组合根、`WriterGuard` 单写者、`(snapshot, vault_version, config_revision)` 单指针恢复、命名管道 IPC、`EventCursor` 断线重同步、`stop_public` 的条件代理恢复与指针写入、`tauri-app` 在锁被占用时自动降级 `Client` 模式。

PC-10 **只补三件 PC-18b 明确留下的缺口**（`main` 实测均未实现）：

1. SCM 生命周期与 `--service` 入口（`services/windows` + `platform/windows.rs`）；
2. 服务身份下的凭据可读与主密钥迁移（`secure-store` 身份/ACL 扩展 + 迁移状态机）；
3. 登录用户会话代理协作（新 IPC 通道 + `SystemProxyBackend` 远程实现）。

PC-18b 遗留的未测项（GUI/托盘长时、第二个 Windows 账户、IPC 慢响应取消时延）中，**第二个 Windows 账户**本卡矩阵可以顺带覆盖（本机已有 `pcx-t2`）。

---

## 2. 凭据库 ACL、主密钥迁移、跨进程单写者

### 2.1 现状事实（`main 48ed4d0` 实测，逐条可复核）

| 事实 | 代码位置 | 对 PC-10 的约束 |
|---|---|---|
| Vault 目录要求：所有者 `== 当前进程 TokenUser SID`，DACL 必须 `SE_DACL_PROTECTED` 且 **恰好 1 条 ACE**（`FILE_ALL_ACCESS`） | `secure-store/src/windows.rs::check_acl`（约 388-455 行） | 服务 SID 与账户 SID 若需**双 ACE**，必须改 `check_acl`（已结卡文件，需批准） |
| `identity()` 显式拒绝 `LocalSystem` / `LocalService` / `NetworkService` 三个 SID（返回 `UnsupportedIdentity`） | 同上 `identity()`（约 242-299 行） | 证实「不用 SYSTEM」已被代码强制；虚拟账户 `NT SERVICE\x` 不在拒绝列表 |
| 主密钥存 Credential Manager：`pCryoxy/v1/<16B marker hex>/master`，`CRED_TYPE_GENERIC`，`CRED_PERSIST_LOCAL_MACHINE` | `windows.rs::target_with_prefix` / `write_credential_locked` | 写入绑定**当前 token 的登录会话**；无凭据集的登录会话返回 1312 |
| 凭据操作锁 `CREDENTIAL_MANAGER_LOCK` 为**进程内** `Mutex` | `windows.rs:47` | 文档已写明「跨进程一致性由 PC-10 单实例服务保证」（`docs/secure-store.md`） |
| 凭据读重试 5 × 25ms（约 100ms 上限），仅为有界重试 | `CREDENTIAL_READ_ATTEMPTS` / `CREDENTIAL_READ_DELAY` | 不是一致性保证，迁移必须自建幂等 |
| 初始化顺序：先写 `vault/key-id`(16B marker)，再写凭据，再回读校验；失败走 `fail_initialization` | `windows.rs::initialize_with_target_prefix` 约 644-676 行 | 该顺序被 PC-03 W5 cleanup 兜底依赖；**改动必须加顺序注释或回归测试**（v1.2 明确要求） |
| 孤儿主密钥诊断需调用方传入**全部** vault 根 | `diagnose_orphan_master_keys(known_roots)` | PC-10 接手「vault 根目录注册表」（v1.2 §9） |
| 现有用户态数据根 | `%LOCALAPPDATA%\com.pcryoxy.app`（本机实测 ACL：SYSTEM/Administrators/Zhn_X 三 ACE，**非 protected、非单 ACE**） | 该目录本身不满足 `secure-store` 严格校验（校验对象是 `data\vault` 子目录），迁移后形态需重新由服务创建 |

> 关键判断：**服务身份下 CredMan 能否工作，是本卡最大的未知量**。微软文档明确「网络登录会话没有关联的凭据集」，`CredWrite` 可能返回 `ERROR_NO_SUCH_LOGON_SESSION`(1312)；虚拟服务账户（无交互式登录、无完整用户配置）属高频触发场景。这一点**不能靠推断，必须实测**（矩阵 W-3）。

### 2.2 服务身份形态：两个候选（B-2 决策点）

| 维度 | **方案 S（推荐）**：虚拟服务账户 `NT SERVICE\pcryoxy-daemon` + **文件型主密钥** | 方案 U：专用本地账户 `pcx-svc` + **CredMan 现状** |
|---|---|---|
| 账户密码 | 无（系统托管） | 安装期生成并 `sc.exe config obj= password=`，此后不落盘；需设「密码永不过期」 |
| Vault 属主 | 服务 SID（`S-1-5-80-…`） | `pcx-svc` 账户 SID |
| 主密钥位置 | `data\vault\master.key`（服务 SID 独占 ACL + DPAPI-NG 保护描述符 `SID=<服务SID>`） | Credential Manager（`pCryoxy/v1/<marker>/master`） |
| 需改 `secure-store` | **是**：`identity()` 接受服务 SID；`check_acl` 允许受控双 ACE；新增文件型 key backend | **否**（`pcx-svc` 是真实账户，`identity()` 与 `check_acl` 现状即通过） |
| 需新增 `windows-sys` feature | `Win32_Security_Cryptography`（`CryptProtectData`/`NCryptProtectSecret` 或 `Cryptography_DPAPI`） | 无 |
| 依赖 1312 风险 | 无（完全绕开 CredMan） | **有**，且失败即阻塞本卡 |
| 与 REQ-31 表述贴合度 | 高（「明确凭据归属、ACL」字面） | 中（凭据归属在某本地账户的私有凭据集） |
| 对本机现有 78 条 `pCryoxy/v1/*` 凭据的影响 | 旧凭据全部成为「待迁移」，需一次性导出主密钥 | 同 |
| 复用 PC-03 已验证证据 | 部分（目录 ACL 校验可复用；密钥后端为新代码） | **全部**（W1～W6 全流程不改） |
| 实施风险 | 中（新密钥后端 + 需改安全存储核心文件） | 低（代码零改 secure-store），但**卡在 CredMan 是否可用** |

**建议**：先按方案 U 做 30 分钟实测（矩阵 W-3 的最小前置探针：`pcx-svc` 与 `NT SERVICE\` 各写读一次凭据），**以实测结果定稿**。若虚拟账户与专用账户的 CredMan 均可用，走方案 U（代码改动最小、PC-03 证据全复用）；若两者皆 1312 或虚拟账户是唯一可行形态，则走方案 S（需 `secure-store` 的 diff 逐行报批）。

### 2.3 凭据 ACL 方案（两方案共用的目标形态）

数据根迁移到机器级目录，由服务独占：

```
%PROGRAMDATA%\pCryoxy\            owner: 服务SID, DACL(P): (OI)(CI) FA 服务SID
  vault\                          owner: 服务SID, DACL(P): FA 服务SID   ← secure-store 严格校验对象
    key-id                        16B marker
    master.key                    （方案 S）DPAPI-NG 保护, ACL 同上
  state.pointer.json
  snapshots\  import-tickets\  logs\
```

- 管理员/ SYSTEM 仅在**显式恢复**时通过 `takeown` 介入，不进默认 DACL（`check_acl` 要求单 ACE，正是为了「默认不可被他人代写」）。若采用双 ACE（方案 S 允许服务 SID + 账户 SID），必须在 `check_acl` 中改为**受控白名单集合**，不允许「任意第二条 ACE」。
- 交互用户对 `%PROGRAMDATA%\pCryoxy\` **零权限**（连读都不给）；用户侧只保留一个只读的 `HKLM\SOFTWARE\pCryoxy\DataRoot`（`Users` 可读）供桌面与会话代理定位管道名。
- 日志目录 ACL 本卡冻结（v1.2 C-6）：`logs\` 服务 SID 完全控制 + `Administrators` 只读，用户无权限；供 `PC-21b` 直接引用。

### 2.4 主密钥迁移（旧数据 → 服务身份）

**迁移是状态机，不是一次性脚本**。阶段落盘在 `%PROGRAMDATA%\pCryoxy\.migrating-<id>\`（复用 `PC-15a-ux6-fix1` 的「暂存 → 校验 → 原子落位」范式，不新造协议）：

| 阶段 | 动作 | 落盘证据 | 中断后处理 |
|---|---|---|---|
| M0 探测 | 扫描旧根（`%LOCALAPPDATA%\com.pcryoxy.app\data`、便携 `data\`）；读 `vault/key-id` 与 `state.pointer.json`；**不搬任何文件** | 无（只读） | 无副作用 |
| M1 取得源密钥 | 需在**旧属主的用户会话内**由会话代理读取旧主密钥（CredMan 或旧 DPAPI），经受鉴权 IPC 交给服务 | `.migrating-<id>\source.json`（**不含密钥明文**，只记 SID/session/marker/时间/代理签名） | 授权过期即作废；重跑重取 |
| M2 建新根 | 服务 SID 创建 `%PROGRAMDATA%\pCryoxy\` 全树并设 ACL；新 `key-id` 用**新** 16B marker（不复用旧 marker，避免新旧凭据目标撞车） | 新树 + `.migrating-<id>\new-marker` | 树已存在且完整 → 判「已建」，续跑 M3；不完整 → 整树删除重建（树内无已提交数据，安全） |
| M3 重封装 vault | 用源密钥解密每个条目 → 用新密钥重加密 → 写入 `vault\`；**用 `Zeroizing` 作用域擦除明文与源密钥** | `vault\` 逐条 + `.migrating-<id>\progress.json`（条目 id 列表 + 逐条 SHA-256） | 有 `progress.json` 则按已完成条目续跑；未完成条目重做（幂等：同 id 覆盖写） |
| M4 搬快照与指针 | 复制 `snapshots\`、`import-tickets\`；**最后**写 `state.pointer.json` | 指针文件为唯一提交点 | **指针未写 = 未迁移成功**，`.migrating-*` 保留供诊断 |
| M5 校验并落定 | 以服务身份 `Vault::open` + 回读全部条目 + `load_pointer` + 解码 `StoredSnapshot` + 校验 revision/引用 | `.migrating-<id>\verified.json` | 校验失败 → 回 M3 该条目，或整体判失败（见下） |
| M6 保留旧件 | 旧根**不删**，改名 `<old>.migrated-YYYYMMDD` 只读保留；由人类确认后手动清理 | 改名记录 | 人类可回退 |

**四类异常的处理口径**：

1. **旧数据**：旧根永不自动删除（`R1` 与「不静默丢失」双重理由）。旧凭据（本机实测 78 条 `pCryoxy/v1/*`）在 M6 后成为孤儿，纳入 `diagnose_orphan_master_keys` 的 `known_roots` 注册表 → 由人类确认后清理，与 PC-03 既有语义一致（`docs/secure-store.md`「Orphan-key cleanup requires explicit user confirmation」）。
2. **服务重启（正常）**：`state.pointer.json` 存在 → 走 `open_daemon` 既有恢复路径；`.migrating-*` 存在但指针未写 → 判「迁移未完成」，**不得**当作全新安装初始化（ADR §3.3 第 3 条：已有不完整状态须对账，不能以 `NotFound` 泛化成新装）。
3. **迁移中断**：按上表逐阶段续跑；M2 未完成则整树重建；M3 有 `progress.json` 则续跑。**任何情况下服务都不在 `START_PENDING` 里无限等待**——超过 30s（可配）即 `ReportStatus(STOPPED, RepairRequired)` 并释放 `WriterGuard`，避免把桌面端锁死。
4. **失败回退**：指针未提交 → 释放锁 → 服务停在 `STOPPED(RepairRequired)`，**不自动重试**；桌面端因锁已释放可正常以 Standalone 模式启动旧根，业务不中断。人类确认后可（a）修因重跑迁移，或（b）把 `.migrated-*` 改回原名彻底放弃迁移——服务侧只需「发现指针指向旧根形态」时拒绝启动并报固定错误，不做形态猜测。

### 2.5 跨进程单写者（H3 的落地）

三层，全部复用现有机制、不新造协议：

1. **OS 层**：`WriterGuard` 的 `.writer.lock` 排他锁，按规范化数据根唯一标识；`storage/windows.rs` 已实现「持锁句柄 + 重开比对 volume serial / file index」防替换，以及锁文件 DACL 校验。第二实例（无论同 SID 还是异 SID）抢锁一律 `PermissionDenied`。
2. **SCM 层**：同名服务 SCM 天然单实例；外加「`--service` 之外的手工 `pcryoxy-daemon.exe` 不得指向同一数据根」——由第 1 层拒绝，不需要额外互斥体。
3. **凭据层**：只有服务进程持有 vault 密钥，**其他进程无 vault 读权限**（ACL 层拒绝），因此不存在「两个进程并发 CredWrite 同一目标」。这正是 PC-03 H3「只保证进程内互斥」的补完方式：**用 ACL 把并发写降成不可能，而不是让 CredMan 变并发安全**。
   - 桌面端 `tauri-app` 现状：锁被占用 → 自动 `Client` 模式（`lib.rs` 约 690-706 行），不重复写库。**PC-10 不改这段**，只保证服务先持锁。

**PC-10 沿 PC-03 H3 明确由服务负责的行为**（逐条对应，避免范围漂移）：

| # | H3 移交项 | 由服务负责的具体行为 | 不属于 PC-10 |
|---|---|---|---|
| H3-1 | 凭据写入单实例 | 全机只允许 `pcryoxy-daemon`（服务态）写 vault 与主密钥；其他进程经 IPC 请求，不直接写 | CredMan 自身的并发语义改进 |
| H3-2 | 第二实例被拒或只读 | 抢锁失败 → `PermissionDenied` 非零退出；桌面端转 `Client` 只读 | 提供「第二个可写服务」 |
| H3-3 | 孤儿诊断的 vault 根注册表 | 维护「本机所有 vault 根」清单（`HKLM\SOFTWARE\pCryoxy\VaultRoots`），供 `diagnose_orphan_master_keys` 使用 | 自动清理孤儿凭据（须人类确认） |
| H3-4 | `key-id` 先于凭据写入的顺序保护 | 改动该顺序时加顺序注释 + 回归测试（v1.2 明确要求） | 改变该顺序本身 |
| H3-5 | 服务重启后凭据仍可读 | 服务 SID 下 `Vault::open` 成功；迁移后重启、改密、重启再读 | 账户切换（P0 只要求设计与用例，不要求实现） |

> 「服务身份变更时主密钥的重新封装和迁移路径」（REQ-31 / Q-B=A）在 P0 的交付物是**本文 §2.4 的状态机设计 + 一条可执行用例**（服务 SID → 另一 SID 的重新封装演练），**不实现账户切换流程**。

---

## 3. 登录用户会话代理与服务协作

### 3.1 硬约束（必须正面处理，不能绕）

| 事实 | 依据 | 后果 |
|---|---|---|
| `WindowsRegistryProxy` 读写 `HKEY_CURRENT_USER` | `runtime-host/src/system_proxy.rs` | Session 0 里 `HKCU` 是服务账户的 hive，**绝不能**用它代替登录用户 |
| 命名管道 DACL 仅放行**服务进程自身 logon SID** | `ipc/windows.rs::Listener::bind` → `TokenLogonSid` → `D:P(A;;GA;;;<logonSid>)` | Session 0 服务化后**任何交互用户都连不上**现有管道 |
| `LocalAuth::authenticate` 要求 `evidence.0 == self.peer`（自身 SID+session） | `gateway.rs` 约 35-90 行 | 即便连通，交互用户也会被 `PermissionDenied` 拒掉 |
| 现有 78 条用户凭据、桌面端 `Standalone` 路径 | 本机实测 | 服务化后桌面端必须走 `Client`，不得双写 |
| `SystemProxyBackend::read/write` 是**同步** trait | `system_proxy.rs:46-49` | 远程实现会阻塞宿主 mutex；ADR 明确要求「有期限、不回调重入、外层 prepare/complete」 |

### 3.2 三方分工

| 角色 | 运行位置 | 职责 | 绝不做的事 |
|---|---|---|---|
| **daemon（服务）** | Session 0，服务 SID | **唯一权威**：决定何时启用/切换/恢复代理；保存 `proxy_recovery`（原值）与代次；对账 | 不直接写任何用户 `HKCU`；不信任代理上报的 SID |
| **会话代理（Session Agent）** | 每个交互登录会话一个，以该用户身份、**不提权** | **纯执行器**：按服务指令读写本会话用户的 `ProxyEnable/ProxyServer/ProxyOverride`；只操作**自己会话**；回读校验并上报 | 不自行决定启用/恢复；不跨会话；不缓存凭据；不写日志含敏感值 |
| **桌面端（tauri-app）** | 交互会话 | 只做 UI 与命令下发（走既有 IPC） | 不再持 vault 写权限；代理写入不经它 |

**系统代理状态由谁保存**：保存在 **daemon 的 `PersistedState`**（`proxy_recovery` + 新增 `proxy_session` 归属），与现有 `restore_owned_proxy` 语义完全一致——只是执行者从本地 `WindowsRegistryProxy` 换成「经 IPC 的会话代理」。会话代理**不持久化**任何代理状态，进程退出即忘，避免两份真相。

**谁设置**：daemon 决策 → IPC `proxy_apply{sid, session, generation, value}` → 代理校验自身 SID/session 与请求一致 → 写三键 → 回读 → 返回实际值 → daemon 比对 `== 期望值` 才提交状态（`proxy_recovery=原值`，`generation+1`）。

**谁恢复**：仍是 daemon。`restore_owned_proxy` 现有三条判定（`current==previous` 视为已被外部改回、`current==owned` 才写回、否则报 `DiskMemoryDiverged` 绝不覆盖）**逐条保留**，只是把 `self.proxy.read/write` 换成远程桥。这是本卡最重要的「不发明新语义」约束。

### 3.3 异常退出与登出的对账

| 情形 | 检测方 | 动作 | 落盘证据 |
|---|---|---|---|
| 代理进程正常退出（用户注销） | SCM `SESSIONCHANGE(WTS_SESSION_LOGOFF)` **＋** 代理自身退出前主动 `proxy_restore` | 双保险：代理在注销窗口内先恢复；若来不及，服务在下一会话登录时补做 | `state.pointer.json` 的 `proxy_session{ sid, session, generation, pending_restore }` |
| 代理被强杀 / 崩溃 | 服务侧管道断开 | 服务置该会话 `pending_restore=true`，**不立即重试**（会话可能正在销毁）；有界重试 3 次后转「待下次登录对账」 | 同上 |
| 会话整体销毁，`HKCU` 已卸载 | 服务写回失败（`ERROR_FILE_NOT_FOUND`/访问拒绝） | 标记 `deferred`，**不视为脏状态**；下次同 SID 登录时代理连上即先做对账 | 同上 |
| 用户自己改了代理设置（`current != owned`） | `restore_owned_proxy` 现有判定 | **绝不覆盖**，报 `DiskMemoryDiverged` 并清 `proxy_recovery`（现有语义） | 现有逻辑 |
| 服务被 SCM 停止 / 机器关机 | `SERVICE_CONTROL_STOP`/`SHUTDOWN` | 走 `run_assembly_with_options` 逆序停机，`stop_public` 内做最终恢复；超 8s 则记 `DeadlineUnknown` 并保留待对账标记 | 现有 + 新增标记 |
| 服务启动时发现历史 `pending_restore` | `recover_owned`（`PlatformSession::recover_owned` 已冻结） | 只对**当前仍登录且 SID 匹配**的会话发起恢复；其余 `deferred` | 现有 |

**代次（generation）是防串台的关键**：`proxy_apply` 与 `proxy_restore` 都带 `generation`，代理拒绝处理低于自身已执行代次的请求（防乱序重放）；daemon 侧以 `(sid, session, generation)` 三元组登记归属，跨会话一律 `PermissionDenied`。这与 ADR §3.4「`AuthContext` 绑定主体/会话/通道/代次」一致，不新造鉴权模型。

### 3.4 通道与鉴权（最小侵入方案）

不改 `gateway.rs`、不改 `LocalAuth`：

1. `platform/windows/agent_ipc.rs` 自建**第二条**命名管道 `\\.\pipe\pcryoxy-agent-<dataRootHash>`，DACL 由 `ipc::windows::with_security_attributes` 生成，放行 **`Authenticated Users` + `OWNER RIGHTS` 受限集合**，`reject_remote_clients(true)`、`first_pipe_instance` 仅首实例。
   - 需要把 `ipc/windows.rs::with_security_attributes` 从 `pub(crate)` 提一级或在本模块内复制 20 行 SDDL 转换（**倾向后者：零改动已结卡文件**）。
2. 鉴权由一个**新增的 `AgentAuthenticator`** 完成，不复用 `LocalAuth`：取管道客户端 SID + `GetNamedPipeClientSessionId`（现有 `evidence()` 已实现这两个取证），要求 `peer.session != 0`（**拒绝 Session 0 进程冒充**）、`peer.sid` 属于 `Users` 且不在管理员组强制集合内、`peer.session` 与 `SESSIONCHANGE` 记录的活跃会话匹配。
3. 代理侧注册为独立 `DaemonModule`（`name = "session-agent"`），经 `Registry` 注册 → 完全落在既有模块生命周期（`quiesce`/`stop`/逆序回收），不需要改 `service.rs` 的装配骨架。

### 3.5 阻塞边界

`SystemProxyBackend::read/write` 是同步的，因此远程实现：

- 超时 **2s**（可配，`IO_TIMEOUT` 现为 5s，代理通道用更短值）；超时返回 `SystemProxyError::Io`，**降级为「代理状态未知，不写、不清 `proxy_recovery`」**，绝不视为成功。
- 只在 `spawn_blocking` 之外的当前线程做**有界**同步等待，**不回调宿主**（ADR 明确禁令）。
- 长等待（如等用户确认）不进 `read/write`，由外层 prepare/complete 承担——本卡 P0 不需要长等待。

---

## 4. 逐文件拟改白名单

> 标注：**已授权**＝既有卡面/裁定已覆盖；**需批准**＝超出当前授权，须本次批复；**零改动**＝只读复核，不改。

### 4.1 `services/windows/`（新建目录，PC-10 独占）

| 文件 | 目的 | 授权 | 与 PC-19a/20 冲突 |
|---|---|---|---|
| `services/windows/README.md` | 安装/卸载/恢复策略/安全边界说明；服务 SID 获取方式 | 已授权（v1.1「独占 services/windows」） | 无（PC-19a 只碰 `services/linux`） |
| `services/windows/install-service.ps1` | `New-Service`/`sc.exe create` + `sidtype unrestricted` + 恢复策略（3 次 × 60s，之后 reset 1 天）+ 延迟自启 + 账户权限收紧 | 已授权 | 无 |
| `services/windows/uninstall-service.ps1` | 停止、删除服务、可选保留数据根 | 已授权 | 无 |
| `services/windows/session-agent-task.xml` | 「任意用户登录时」触发的计划任务模板（最低权限、不隐藏、失败重试 3 次） | 需批准（B-3 决策点依赖启动方式） | 无 |
| `services/windows/recovery-config.md` | 恢复策略与「不重试不可恢复错误」的口径（配合 §1.1） | 已授权 | 无 |

### 4.2 `daemon-server`（`crates/daemon-server`）

| 文件 | 改动目的 | 授权 | 与 PC-19a/20 冲突 |
|---|---|---|---|
| `src/main.rs` | 增 `--service`、`--session-agent` 两个分派分支；参数解析与 `run_local_with_options` 不动 | 已授权（「平台 Windows glue」） | 无（PC-20 不碰 main.rs） |
| `src/platform.rs`（新） | `#[cfg]` 门 + `pub use` 平台扩展（Windows 落 `windows.rs`，Linux 落 `linux.rs` 由 PC-19a 填） | **需批准**（新模块；且 PC-19a 也会改同一文件） | **中**：与 PC-19a 在 `platform.rs`、`lib.rs` 各一行冲突，需按合入顺序 rebase，冲突面 ≤ 2 行 |
| `src/platform/windows.rs`（新） | `ServiceMain`/`HandlerEx`/`SetServiceStatus`、`SERVICE_ACCEPT_SESSIONCHANGE`、Session 0 编排、`WriterGuard` 与 `PlatformSession` 接线 | 已授权 | 无（PC-19a 走 `platform/linux.rs`） |
| `src/platform/windows/agent_ipc.rs`（新） | 第二条管道 + `AgentAuthenticator` + `DaemonModule` 实现 | 需批准（新增鉴权实现；**因不改 `gateway.rs` 而归本卡**） | **低**：PC-20 的鉴权在 HTTP 层，不复用此模块 |
| `src/platform/windows/proxy_bridge.rs`（新） | `SystemProxyBackend` 的远程实现（有界 2s、不回调宿主） | 已授权（「与登录用户会话代理的系统代理设置/异常恢复 IPC 协作」） | 无 |
| `src/platform/windows/migrate.rs`（新） | §2.4 迁移状态机 M0～M6 | 已授权（REQ-31 / Q-B=A「PC-10 增加主密钥迁移设计」） | 无 |
| `src/platform/windows/vault_roots.rs`（新） | vault 根注册表（`HKLM\SOFTWARE\pCryoxy\VaultRoots`）读写，供孤儿诊断 | 已授权（v1.2 §9「接手孤儿诊断的 vault 根目录注册表」） | 无 |
| `src/bin/pcryoxy-session-agent.rs`（新） | 会话代理主程序（用户身份、不提权、单会话） | 需批准（新增 bin） | 无 |
| `src/lib.rs` | `+ pub mod platform;`（**单行**） | 需批准（PC-18a 结卡时约定「模块导出由本卡所有者合入」，此处需人类确认该约定是否延伸到 PC-10） | **低**：与 PC-19a/PC-20 各一行，冲突面 1 行 |
| `src/service.rs` | 新增 `run_service_with_options`，把 `Some(WindowsPlatform)` 传入既有 `run_assembly_with_options`；不改 `Registry`/`stopping` 逻辑 | 需批准（PC-18b 结卡文件） | **低**：PC-20 若要注册 HTTP 模块也需碰此处，冲突面约 10-20 行 |
| `src/storage.rs` / `src/storage/windows.rs` | 服务 SID 下的数据根/锁文件 ACL 校验放宽为「受控集合」（原为单 SID 严格比对） | 需批准（已结卡文件，改动方向为**收紧而非放宽**：仍拒绝 SYSTEM/BA 之外的第三条 ACE） | 无 |
| `src/tests.rs` | 补 `writer guard` 在服务 SID 形态下的单元用例 | 已授权 | 无 |
| `tests/service_windows.rs`（新） | SCM/迁移/代理对账的受控集成测试（**需管理员/服务权限的部分标 `#[ignore]`**） | 已授权 | 无 |
| `Cargo.toml` | `windows-sys` features 增加 `Win32_System_Services`、`Win32_System_RemoteDesktop`、`Win32_Security_Authorization`（若走方案 S 再加 `Win32_Security_Cryptography`） | **需批准**（AGENTS.md：修改公共 `Cargo.toml` 须批准） | 无（PC-19a 改 `cfg(linux)` 段） |
| `Cargo.lock` | **预期零变化**（feature 开关不进 lock；无新包） | — | 无 |

### 4.3 `runtime-host`

| 文件 | 改动目的 | 授权 | 冲突 |
|---|---|---|---|
| `src/system_proxy.rs` | **零改动**（trait 已够；`ProxySettings` 结构不变） | — | 无 |
| `src/host.rs` | **零改动**（`restore_owned_proxy` 语义原样保留；远程后端从 `Arc<B>` 注入） | — | **与 PC-21b 潜在交叉**：PC-21b 会碰 `host.rs` 的日志接线，本卡刻意不改 `host.rs` 以彻底避让 |
| `src/recovery.rs` | **零改动**（`open_daemon` 的 `Backend` 由 cfg 选，服务 SID 复用同一 `secure_store::windows::Windows`） | — | 无 |

> 结论：**PC-10 在 `runtime-host` 零改动**。这是刻意设计——`SystemProxyBackend` 与 `HostFactory` 两个已冻结的注入点足够，不需要侵入宿主。若实施中发现必须改 `host.rs`，按「宿主所有者批准」流程另报，不在本申请预批范围内。

### 4.4 `secure-store`

| 文件 | 改动目的 | 授权 | 冲突 |
|---|---|---|---|
| `src/windows.rs` | **方案 U：零改动**。**方案 S：需批准**——`identity()` 接受服务 SID（仍是拒绝 SYSTEM/LS/NS）、`check_acl` 允许受控双 ACE、新增文件型 key backend（DPAPI-NG）、`key-id`→凭据顺序处补注释 | 需批准（PC-03 已结卡核心文件） | 无（PC-11 只碰 Android 分支） |
| `src/lib.rs` | 方案 S 时 `Vault` 需支持「外部注入 key backend」的构造点（**尽量不做，改为在 `windows.rs` 内封闭**） | 需批准（若必须） | 无 |

> 说明：`docs/secure-store.md`「跨进程一致性由 PC-10 的单实例服务保证」这句话是 PC-03 的书面移交，本卡**继承该承诺**，因此修改 `windows.rs` 属「履行移交义务」，但仍须按文件所有权报批。

### 4.5 `Cargo.toml` / `Cargo.lock` 汇总

| 项 | 变更 | 授权 |
|---|---|---|
| 根 `Cargo.toml` | **零改动**（不新增 workspace member；新 bin 在既有 package 内自动发现） | — |
| `crates/daemon-server/Cargo.toml` | `cfg(windows)` 段 `windows-sys` features +3（方案 S 再 +1） | 需批准 |
| `Cargo.lock` | **预期零变化**；若 `cargo` 因 feature 解析产生任何 delta，**立即停下重新报批**（ADR §5「零新增外部包」精神） | — |

### 4.6 公开契约

| 项 | 结论 | 理由 |
|---|---|---|
| `plugin-sdk/src/public_dto.rs` | **零改动** | 不新增 `Command`；会话代理属内部 IPC，不是公开管理面 |
| `ErrorCode` | **零改动** | 复用 `PermissionDenied` / `RepairRequired` / `UnsupportedCapability` / `DeadlineUnknown` / `DiskMemoryDiverged` |
| `crates/plugin-xray/proto.lock` | **零改动** | 不碰 Proto |
| `ui/src/api/generated.ts` | **零改动** | 无 DTO 变更 → 零漂移 |
| `contracts/*.json` | **零改动** | 不动核心锁与 ABI |

> 若实施中发现必须新增错误码或 DTO，**停下报批**，不在本申请范围内自行扩展。

### 4.7 文档

| 文件 | 目的 | 冲突 |
|---|---|---|
| `docs/07-服务部署与目录ACL.md`（新） | 冻结 Windows 服务安装形态、数据根/日志目录 ACL（v1.2 C-6 交付物，供 `PC-21b` 引用） | 无（PC-19a 出 Linux 对应文档，建议命名 `docs/08-…` 避免撞号） |
| `docs/BUILD.md` | 补 `--service` 运行方式与「不安装、不下载」边界 | **低**：多卡共用文件，冲突靠 rebase |
| `docs/secure-store.md` | 服务身份边界（PC-03 书面移交的落地结论：单写者如何实现） | 无 |
| `docs/05-架构决策记录-PC00c.md` | **不改**（ADR 正文受 `R4` 保护；若需记录实现偏差，另出 ADR-04 增量） | — |
| `docs/02-任务卡总表.md` / `docs/03-工作进展.md` | 认领、结卡、进展 | 常规冲突，按合入顺序 rebase |

### 4.8 与 PC-19a / PC-20 的交叉结论

| 对方卡 | 交叉文件 | 冲突等级 | 处置建议 |
|---|---|---|---|
| **PC-19a** | `daemon-server/src/lib.rs`（各 1 行）、`daemon-server/src/platform.rs`（同文件）、`daemon-server/Cargo.toml`（不同 cfg 段）、`docs/BUILD.md` | **中** | 建议 PC-10 先合入并落 `platform.rs` 骨架（只含 Windows 分支 + 空 Linux 占位），PC-19a 后续只填 `platform/linux.rs`；**先合者定形**，后合者 rebase。两卡均未认领，可协商 |
| **PC-20** | `daemon-server/src/service.rs`（模块注册点）、`daemon-server/src/lib.rs`、`docs/BUILD.md` | **低-中** | PC-20 的 HTTP 模块走 `Registry::register`（`DaemonModule`），与 PC-10 的 `session-agent` 模块天然并列；冲突集中在 `service.rs` 的注册段。建议 PC-10 不动 `Registry`，只在 `run_service_with_options` 内注册自己的模块 |
| **PC-21b** | `runtime-host/src/host.rs`、`logs/` 目录 ACL | **低** | 本卡刻意**零改动** `host.rs`；只输出 `docs/07` 的 ACL 冻结供 21b 引用，避免同时改一个文件 |
| **PC-13b / PC-12b** | 无（仅依赖） | 无 | 本卡完成后解除其阻塞 |

---

## 5. Windows 实机验收矩阵

图例：**Admin**＝需管理员权限；**Svc**＝需创建/控制 Windows 服务；**Acct**＝需测试账户或专用服务账户；**Reboot**＝需重启或注销。全部在本机 `Zhn-TBXG2IAH`（当前会话 `SessionId=1`、**未提权**）实施。

### 5.1 L-CI（自动化，单卡合入必过，不需要特权）

| ID | 场景 | 通过判据 |
|---|---|---|
| C-1 | `tools/check-all.ps1 -GitRange <base>..HEAD` | 7/7 exit 0，区间 Gitleaks 0 命中 |
| C-2 | 四目标严格 Clippy（`host`/Android arm64/x86_64）| 0 警告 |
| C-3 | `cargo test --workspace --locked --offline` | 0 失败；新增用例全绿 |
| C-4 | `Cargo.lock` 相对基座 | **字节相同** |
| C-5 | 公开契约零漂移 | `printf`/`proto.lock`/`generated.ts` 摘要不变，`check-proto` exit 0 |
| C-6 | `build-linux` | 9 产物 SHA256 全 OK（服务化代码不得污染无桌面构建） |

### 5.2 L-HW（Windows 实机签收）

| ID | 场景 | 步骤要点 | 通过判据 | 所需授权 |
|---|---|---|---|---|
| **W-1** | SCM 安装与启动 | `install-service.ps1` 注册 → `sc start` | `SERVICE_RUNNING`；`sc qc` 显示正确账户/SID 类型；恢复策略生效 | **Admin + Svc** |
| **W-2** | SCM 停止与优雅停机 | `sc stop`（有活跃连接、有 relay 任务、有日志队列） | 8s 内 `SERVICE_STOPPED`；`dwWin32ExitCode=0`；`.writer.lock` 已释放；无残留管道；日志 flush 完整 | **Admin + Svc** |
| **W-3** | **服务身份下凭据可读** | ① 服务 SID 下 `Vault::open` 成功；② 写一条 → `sc stop` → `sc start` → 再读 | 同一条可读、内容一致；跨重启幂等 | **Admin + Svc + Acct** |
| **W-3b** | **（前置探针）CredMan 在服务身份下是否可用** | `pcx-svc` 与 `NT SERVICE\` 各做一次 `CredWrite/CredRead`；记录返回码 | 明确产出「可用/1312/其他」结论，**决定方案 S 或 U** | **Admin + Acct** |
| **W-4** | **非授权身份拒绝** | ① `pcx-t2` 直接读 `%PROGRAMDATA%\pCryoxy\vault`；② 尝试抢 `.writer.lock`；③ 尝试 `sc stop`（非管理员） | ① 拒绝访问；② `PermissionDenied` 且锁文件未被删改；③ 拒绝 | **Acct**（③ 仅普通用户） |
| **W-5** | 第二实例被拒（跨进程单写者） | 服务运行时手工跑 `pcryoxy-daemon.exe --data-dir <同一根>` | 非零退出 + 固定错误码；服务不受影响；桌面端转入 `Client` 只读 | 无需提权 |
| **W-6** | **迁移正常路径** | 以旧用户数据根（含真实凭据）跑迁移 → 校验 → 重启服务再读 | 全部条目可读；旧根保留为 `.migrated-*`；新旧 marker 不同；孤儿诊断列出旧凭据 | **Admin + Acct**（需旧属主会话在场） |
| **W-7** | **迁移中断可恢复（三点注入）** | 在 M2 / M3 / M4 各自强杀进程后重启服务 | M2 中断 → 整树重建成功；M3 中断 → 按 `progress.json` 续跑、无重复条目；M4 中断 → 指针未写、判「未完成」而非新装 | **Admin + Svc** |
| **W-8** | 迁移失败回退 | 人为让 M5 校验失败 | 服务 `STOPPED(RepairRequired)`、**不自动重试**、锁已释放；桌面端可 `Standalone` 正常启动旧根 | **Admin + Svc** |
| **W-9** | 登录会话代理装配 | 用户登录 → 代理自动启动 → 服务 `SESSIONCHANGE` 收到 LOGON | 代理 SID/session 与登录会话一致；会话 0 进程连接被拒 | **Acct + Reboot** |
| **W-10** | 系统代理设置（经代理） | 桌面端开系统代理 → 检查代理设置 | 目标用户 `HKCU` 三键被正确写入；`proxy_recovery` 记录原值；`generation` 递增 | **Acct** |
| **W-11** | **代理异常恢复** | 任务管理器中强杀代理进程，再重启代理 | 服务检测断连 → `pending_restore`；重连后按代次恢复原值；**不覆盖用户手改值**（改值场景报 `DiskMemoryDiverged`） | **Acct** |
| **W-12** | **用户注销对账** | 开代理 → 注销 → 重新登录 | 注销窗口内代理已完成恢复；或登录后补做恢复；均无残留代理设置 | **Acct + Reboot** |
| **W-13** | 服务被停止时代理恢复 | 开代理 → `sc stop` | 8s 内恢复原值；`DeadlineUnknown` 时不谎报成功、保留待对账标记 | **Admin + Svc** |
| **W-14** | 第二个 Windows 账户并发的正面对账 | `Zhn_X` 与 `pcx-t2` 同时登录，各开代理 | 两会话代理互不串台（代次隔离）；服务为两会话各存一份 `proxy_session` | **Acct** |
| **W-15** | 日志目录 ACL 冻结 | 检查 `%PROGRAMDATA%\pCryoxy\logs` | 服务 SID 完全控制、`Administrators` 只读、用户无权限；服务重启后日志续写 | **Admin + Svc** |
| **W-16** | 崩溃后无残留 | 强杀服务进程 → 重启 | 无残留管道、锁可重取、`state.pointer.json` 一致、`.migrating-*` 被识别 | **Admin + Svc** |

### 5.3 明确不在本卡签收（如实标注为未覆盖）

- Windows TUN / 网卡 / 路由（P1 `PC-P1-04b`，独立特权组件）；
- 服务账户**切换**（REQ-31 只要求设计与用例；W-3 的「另一 SID 重新封装演练」是设计验证，不是切换流程）；
- 域账户 / 组托管服务账户（gMSA）形态；
- 上游安装包签名与 MSI 打包（另审）；
- 非 Windows 原生运行（`platform/linux.rs` 归 PC-19a）。

---

## 6. 回填与待裁定

### 6.1 回填项

| 项 | 值 |
|---|---|
| **实际模型** | `deepseek-v4.1-flash-1017`（执行会话） |
| **精确基座 SHA** | `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（`origin/main`，实测 `git log -1`）；树 `02569fa60624376885e57ec0b5f0ace56f431ec5` |
| 与人类上次核对 | 上次 `48ed4d0` → **本次实查同为 `48ed4d0`，上游无新提交** |
| 本地 `main` | `48ed4d0`，与 `origin/main` 零差异 |
| 共享仓 | `v3.0.13`，`git pull --rebase` → `Already up to date`，`692529b` |
| **认领状态** | **PC-10 未认领**。项目记忆 13 处 `PC-10` 命中均为依赖/裁定/待办说明，**无 doing/open 认领行**；`memory/suspended.md` 无 pCryoxy 条目；远端分支 `agent/*/pc10` **不存在**（`git ls-remote` 实测）；总表状态 `todo` |
| 交叉卡状态 | `PC-19a` `todo`、`PC-20` `todo`、`PC-21b` `todo`（依赖 PC-10）、`PC-13b`/`PC-12b` `todo`（被 PC-10 阻塞）——均无在途分支 |
| 主工作树 | 停在 `agent/antigravity/pc18b-fix1`（`2efc399`，**1 个未合并提交**：`crates/tauri-app/src/portable.rs`，属他人，按 `R5` 不碰） |
| 在途分支 | 仅 2 个领先 `origin/main`：`origin/agent/workbuddy/pc13a-fix1-integration`（+2，已随 PC-13a 结卡失效）、`agent/antigravity/pc18b-fix1`（+1，同上）；**均与本卡无文件交叉** |
| 本轮改动 | **项目仓零改动**（`git status` 干净）；共享仓仅新增本交接文件 |
| 拟议分支 / worktree | `agent/workbuddy/pc10` / `~/source/pCryoxy.wt/workbuddy-pc10`（尚未创建，见 B-1） |
| 待测环境缺口 | 本机当前会话 `SessionId=1`、**未提权**；`sc.exe` 存在但创建/控制服务需 Admin。测试账户已有 `pcx-t2`、`test1` |

### 6.2 拟议实施顺序（批复后）

| 步 | 内容 | 产出 | 门禁 |
|---|---|---|---|
| 0 | 追加认领行 → 建分支与 worktree | 认领记录 | `S3.5c` 防撞复查 |
| 1 | **W-3b 前置探针**（CredMan 在服务账户/服务 SID 下是否可用） | 探针结论 → 定稿方案 S/U | 无代码 |
| 2 | `services/windows/` 安装脚本 + `platform/windows.rs` SCM 骨架（仅 START/STOP） | W-1、W-2 可跑 | C-1～C-6 |
| 3 | 数据根迁移到 `%PROGRAMDATA%` + ACL 冻结 + vault 根注册表 | W-15、W-4、W-5 | 同上 |
| 4 | 主密钥迁移状态机 M0～M6 | W-6、W-7、W-8 | 同上 |
| 5 | 服务 SID 凭据可读（按第 1 步结论落方案 S 或 U） | W-3 | 同上（方案 S 需先获 `secure-store` 批准） |
| 6 | 会话代理 bin + agent 通道 + 鉴权 | W-9 | 同上 |
| 7 | `proxy_bridge` + 代次对账 + 异常/注销恢复 | W-10～W-14 | 同上 |
| 8 | 崩溃/残留与二次重启 | W-16 | 同上 |
| 9 | `docs/07` 冻结、`docs/BUILD.md`、卡面结卡 | 交付包 | 全量复跑 |

**每步独立可回退**：2～8 均为新增文件为主，任一步失败不影响已合入部分（服务未安装即无运行时影响）。

### 6.3 待裁定项

| ID | 问题 | 建议 | 影响 |
|---|---|---|---|
| **B-1** | 现在就追加 PC-10 认领行并建 `agent/workbuddy/pc10`，还是等批复后再认领？ | **等批复后再认领**（本轮暂停实施，提前占卡会阻塞他人且违反「认领后即开工」惯例）。若人类希望锁定，我可立即追加认领行 + 建分支/worktree | 认领时序 |
| **B-2** | 服务身份形态：**方案 S** 虚拟服务账户 `NT SERVICE\pcryoxy-daemon` + 文件型 DPAPI-NG 密钥（需改 `secure-store/windows.rs` + 新增 `Win32_Security_Cryptography`）／**方案 U** 专用本地账户 `pcx-svc` + CredMan 现状（`secure-store` 零改动） | **先做 W-3b 实测再定**；若两者均可用倾向 **U**（代码改动最小、PC-03 证据全复用） | 决定第 5 步与 §4.4 是否需报批 |
| **B-3** | 会话代理启动方式：计划任务（任意用户登录触发）／`Run` 键／由服务 `CreateProcessAsUser` | **计划任务**（服务无 `SeTcbPrivilege`，无法代建进程；`Run` 键易被用户禁用且难审计） | 决定 `session-agent-task.xml` 是否保留 |
| **B-4** | `crates/daemon-server/Cargo.toml` 的 `windows-sys` features +3（`Win32_System_Services`、`Win32_System_RemoteDesktop`、`Win32_Security_Authorization`）是否批准 | 批准（不新增包，`Cargo.lock` 预期零变化） | 决定能否落 SCM 代码 |
| **B-5** | `daemon-server/src/lib.rs` 加 `pub mod platform;`、`service.rs` 加 `run_service_with_options`（均属 PC-18a/18b 已结卡文件）是否批准 | 批准（各 1 处、纯增量；PC-18a 结卡时已有「模块导出由本卡所有者合入」的先例） | 决定能否接线 |
| **B-6** | `platform.rs` 与 PC-19a 的文件交叉如何排序 | **PC-10 先落骨架**（含空 Linux 占位），PC-19a 后填 `platform/linux.rs` | 决定合入顺序 |
| **B-7** | 迁移是否允许在**未被人类现场确认**时自动执行（服务首启即迁移） | **不允许**：首启只做 M0 探测并 `STOPPED(MigrationRequired)`，等待人类显式触发（首次迁移涉及主密钥跨身份传输，属高危） | 决定 W-6 的触发方式 |
| **B-8** | 日志目录 ACL 冻结值是否按 §2.3（服务 SID 完全控制 + Administrators 只读 + 用户无权限） | 按此冻结，写入 `docs/07` 供 `PC-21b` 引用 | 决定 `docs/07` 正文 |

### 6.4 未实测项（如实标注）

1. **CredMan 在服务 SID / 专用账户下的可用性**——未实测（本会话未提权、未建服务），已列为第 1 步探针；文档层面已知 `CredWrite` 可能返回 1312。
2. **`sc.exe sidtype unrestricted` 后 `.writer.lock` 与 `vault` 的 DACL 实际形态**——未实测，仅按 `check_acl` 现有要求推断需放宽。
3. **Session 0 下 `GetNamedPipeClientSessionId` 对交互用户的取证**——现有 `evidence()` 对「服务端在 Session 0、客户端在 Session 1」的组合未测试过。
4. **`SERVICE_CONTROL_SESSIONCHANGE` 在低权限服务账户下是否被投递**——按文档需 `SERVICE_ACCEPT_SESSIONCHANGE`，实际投递行为未实测。
5. **8s `STOP_TIMEOUT` 对 SCM 的 30s 默认 `WaitToKillServiceTimeout` 是否够用**——未实测代理恢复与日志 flush 的最坏耗时。
6. **DPAPI-NG 保护描述符 `SID=` 在虚拟服务账户下的行为**（仅方案 S 相关）——未实测。
7. **域环境 / gMSA**——不可测（本机非域）。
8. **WSL 侧不受影响**：本卡全部为 Windows 分支代码，`build-linux` 仅需保持 9 产物不变。

---

## 7. 取证清单（可复核）

| 取证项 | 命令/位置 | 结果 |
|---|---|---|
| 规范版本 | `global/rules.md` 首行 | `v3.0.13 (2026-12-09)` |
| 自检 | `bash env/startup-check.sh --project pCryoxy` | 全部 OK；`SUSPENDED: 2`（均 `prnmgt`） |
| 共享仓同步 | `git pull --rebase origin main` | `Already up to date`；HEAD `692529b` |
| `origin/main` | `git log -1 origin/main` | `48ed4d0…` `docs(pc13a): mark PC-13a done after independent final review` |
| PC-10 分支 | `git ls-remote --heads origin` | 无 `*pc10*` |
| 认领 | `grep -n "PC-10" memory/projects/pCryoxy.md`（13 处逐条阅读） | 无认领行 |
| 挂起 | `memory/suspended.md` | 无 pCryoxy 条目 |
| 本机账户 | `Get-LocalUser` | `Zhn_X`、`pcx-t2`、`test1`、`Administrator`(禁用) |
| 当前会话 | `WindowsIdentity` | `Zhn-TBXG2IAH\Zhn_X`，`Elevated=False`，`SessionId=1` |
| 现有凭据规模 | `cmdkey /list`（仅计数，不读值） | `pCryoxy` 目标 **78 条**（`pCryoxy/v1/*/master`） |
| 旧数据根 ACL | `icacls %LOCALAPPDATA%\com.pcryoxy.app` | 3 ACE（SYSTEM/BA/Zhn_X，继承）；非 protected |
| 关键源码 | `daemon-server`（main/service/contract/gateway/ipc/storage）、`secure-store/windows.rs`、`runtime-host`（host/system_proxy/recovery/windows/persistence）、`tauri-app/client_mode` | 逐节阅读，结论见 §1～§3 |
