---
project: pCryoxy
card: PC-10
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc10
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: approval-received-review-recorded
---

# PC-10 前置批复接收与复核结论

对应[前置申请](../2026-12-10-pCryoxy-PC10前置申请-zhn-tbxg2iah-win.md)（`f3cf024`）与
[前置批复](../2026-12-10-pCryoxy-PC10前置批复-hzh-mac-b.md)（**`45e7a41`**，codex@hzh-mac-b~hzh-mb-m）。
本文件记录批复接收与复核取证的完整结论：**未认领、未建分支/worktree、未改卡面、项目仓零改动**。
主摘要见 [handoff](../2026-12-10-pCryoxy-PC10批复接收与复核结论-zhn-tbxg2iah-win.md)。

## 一、批复接收（B-1～B-8）

| 项 | 批复结论 | 对原建议 | 落地约束（实施时必须遵守） |
|---|---|---|---|
| B-1 | 批复后可认领。先复核总表与在途分支，确认后从已核对基线建 `agent/workbuddy/pc10` 与 `~/source/pCryoxy.wt/workbuddy-pc10`；若 PC-19a/PC-20 已进入实施，先确认交叉文件落地顺序 | 采纳（等批复后认领） | 认领须在交叉顺序确认后；基线 `48ed4d0` |
| B-2 | **先跑 W-3b**：管理员测试环境下以 `pcx-svc` 经 SCM 启动，验证 CredMan 写入、服务重启后读回、删除。通过即采用 **U**；若返回 1312 或关键步骤失败，提交错误码与运行身份，再验证 **S** 的 DPAPI-NG 探针。**S 的正式实现及 `secure-store/windows.rs` 改动需另批** | 采纳（先探针后定） | 服务身份账户名定为 `pcx-svc`；U 通过则本卡不碰 `secure-store` |
| B-3 | 计划任务以交互用户身份启动代理，daemon 按会话和代次对账 | 采纳 | `session-agent-task.xml` 保留；服务不 `CreateProcessAsUser` |
| B-4 | 批准 `windows-sys` 三 feature：`Win32_System_Services`、`Win32_System_RemoteDesktop`、`Win32_Security_Authorization`。`Win32_Security_Cryptography` **随 S 单独审批**。验收核对 `Cargo.lock` 字节一致 | 采纳（+3） | Cryptography 本轮**不得**引入；`Cargo.lock` 须字节零变化 |
| B-5 | 批准 `lib.rs` 增 `pub mod platform;`、`service.rs` 增 `run_service_with_options`；保留现有调用行为与停机顺序 | 采纳 | 各 1 处纯增量，不得改动既有 8s 逆序停机路径 |
| B-6 | **PC-10 先落 `platform.rs` 骨架及 Linux 空占位，PC-19a 随后填充 `platform/linux.rs`**；共用入口按 PC-19a 批复 B2 协调 | 采纳（PC-10 先落骨架） | 顺序已锁定，见下文第三节 |
| B-7 | 首启**仅做 M0**；发现待迁移即 `STOPPED(MigrationRequired)`，由人类显式触发；唯一提交点 `state.pointer.json`；失败 `STOPPED(RepairRequired)`，**释放锁并保留旧根供 Standalone 回退**，禁止自动重试；成功后保留 `.migrated-*` 由人工清理 | 采纳，并新增「释放锁＋供 Standalone 回退」要求 | 首启绝不自动迁移 |
| B-8 | 冻结 `%PROGRAMDATA%\pCryoxy\logs`：服务 SID 完全控制、Administrators 只读、普通交互用户无权限；写入 `docs/07` 供 PC-21b 引用；验收查目录与**新建日志文件**的有效权限 | 采纳 | `docs/07` 为本卡新增文档，非既有文件 |

批复另明确：其余七项（未实测项）带入实施验证；**域环境与 gMSA 保留为当前环境未验证项**。
批复原文声明「本交接仅记录批复，认领与实施由终端执行方另行登记」。

## 二、复核结论

1. **双远端基线**：共享仓 Gitee `origin/main` 与 GitHub `backup/main` **实查均为 `3c2a6a9`**（PC-19a 认领提交），`45e7a41` 是它的父提交、已被两端包含。人类所述「均指向 45e7a41」实为「均包含 45e7a41」——**批复本身确实在两端可达**，无缺失；差异仅因 PC-19a 会话在其后 3 分钟推了认领提交。
2. **PC-10 认领前置全部满足**：总表 `docs/02` 行 98 状态 `todo`；`git ls-remote origin` 无 `*pc10*` 分支；`~/source/pCryoxy.wt/workbuddy-pc10` 不存在；项目记忆无 PC-10 `doing` 认领行；`memory/suspended.md` pCryoxy 0 挂起；基座 `origin/main = 48ed4d0` 未变。
3. **PC-19a 已于 2026-12-10 18:22 认领为 `doing`**（同设备另一会话，记忆第 679 行，建 `agent/workbuddy/pc19a` 与 worktree `~/source/pCryoxy.wt/workbuddy-pc19a`，HEAD `48ed4d0`，其后已推进至 `227d1b4` 完成首轮独占文件工作）。这命中 B-1 的交叉条款：B-6 虽已锁定「PC-10 先落骨架 → PC-19a 填 linux」，但 `service.rs`/`main.rs`/`platform.rs` 的**入口签名、文件归属与落地顺序尚有 C-1～C-4 四项未定案**（见 §5.7）。故 PC-10 认领前置**尚未全部满足**，当前状态为「防撞检查通过，共用入口待确认」。
4. **接口签名已按 main 核对**：`PlatformExtension::start(self: Box<Self>, context: PlatformContext) -> Call<'static, Result<Box<dyn PlatformSession>, ErrorCode>>`；`run_assembly_with_options` 共 **9 个形参**（含易漏的 `gateway_slot: Option<Arc<OnceLock<Arc<Gateway>>>>` 与 `has_core: bool`），其 `platform` 形参已存在且恒传 `None`；`lib.rs` 现有 `pub mod contract/gateway/ipc/linux_runtime/service`，`storage` 为 `mod`。B-5/B-6 落点无需改签名。
5. **本轮遵嘱未触碰 PC-19a**：未 checkout 其分支、未进出其 worktree、未改其记忆行、未动其批复文件。

## 三、交叉顺序（B-6 落地口径）

```
PC-10  ├─ 建 platform.rs 骨架（lib.rs 加 pub mod platform; → 模块根就是 platform.rs）
       │   ├─ platform/windows.rs        SCM / CredMan / 计划任务
       │   └─ platform/linux.rs          仅留空占位（不实现）
       └─ service.rs 增 run_service_with_options（新入口，不改既有路径）
PC-19a ──► 在 PC-10 骨架上填 platform/linux.rs 与 linux_runtime 接线
```

- **模块布局铁律**：`platform.rs` 与 `platform/mod.rs` **只能存在其一**。两者同时存在会让 rustc 找到两个模块根并直接报错（`file for module 'platform' found at both ...`）。本卡按协调提案 §2.1 **保留 `platform.rs`**，子模块一律放 `platform/` 目录下（`platform/windows.rs`、`platform/linux.rs`），**不创建 `platform/mod.rs`**。
- 对应 `platform.rs` 内容即协调提案 §2.1：`#[cfg(windows)] pub mod windows;` + `#[cfg(target_os = "linux")] pub mod linux;`，不含其他逻辑。
- PC-19a 在其骨架落地前**不得**自行创建 `platform.rs` 或改 `service.rs` 入口签名。
- 两卡合并顺序：PC-10 骨架先入 main，PC-19a rebase 其上。
- 该口径需在与 PC-19a 会话的正式协调中书面确认；协调提案 §6「待确认」三项（`platform/linux.rs` 占位用 `IncompatibleVersion` 而非 `unimplemented!()`、Linux 侧是否改名避开重名、`main.rs` 的 `cfg` 委托由谁落地）**尚未裁定**，见第五节 5.7。

## 四、现状与待人类指令

- **PC-10 卡面仍 `todo`，未认领**；本轮仅交付本文件。
- 待人类点头即可执行：①追加 `doing` 认领行 ②建 `agent/workbuddy/pc10` + worktree ③按详证 §6.2 九步顺序开工，**第 1 步即 B-2 要求的 W-3b 探针**。
- W-3b 探针需要：管理员权限、`pcx-svc` 账户创建与 `SeServiceLogonRight`、临时测试服务安装/卸载授权。**当前会话未提权**（`net session` 被沙箱拒绝），故探针须在提权环境或由人类代为执行。
- 未实测项 8 条按批复「带入实施验证」，其中第 1 条（CredMan 在 `pcx-svc` 下是否 1312）决定 B-2 分支走向，优先级最高。

## 五、取证流水（可复核）

### 5.1 共享仓与批复可达性（**取证快照：2026-12-10 18:31 UTC+8**）

> 下表 SHA 均为**当时快照**，不代表当前值。共享仓随后已因本文档提交`61f3d4d`而前进；引用时须重新 `git ls-remote` 实查。

| 取证项 | 命令 | 快照结果 |
|---|---|---|
| 本地 shared HEAD（取证时） | `git log --oneline -4 HEAD` | `3c2a6a9` → `45e7a41` → `9615e97` → `300e88b` |
| Gitee main（取证时） | `git ls-remote origin refs/heads/main` | `3c2a6a90d0e2aa34a7d26fb7836bbacef688bef3` |
| GitHub main（取证时） | `git ls-remote backup refs/heads/main` | `3c2a6a90d0e2aa34a7d26fb7836bbacef688bef3` |
| 批复提交内容 | `git show --stat 45e7a41` | 1 file changed, 22 insertions：`handoff/2026-12-10-pCryoxy-PC10前置批复-hzh-mac-b.md` |
| 批复在两端可达 | `git branch -r --contains 45e7a41` | `backup/main`、`origin/main` 均包含 |
| 工作区洁净 | `git status --short` | 空 |
| 同步 | `git pull --rebase origin main` | `Already up to date.` |

**取证时结论（快照）**：人类所述「Gitee 与 GitHub 的 main 均指向 45e7a41」应理解为「两端均包含该提交」。取证当时远端比批复多一个提交（`3c2a6a9`，PC-19a 认领），故**当时**远端 main 精确 SHA 为 `3c2a6a9` 而非 `45e7a41`；批复文件完整存在于两端历史，无丢失、无篡改迹象。

**后续状态（2026-12-10 18:36 复核方实查）**：两端 main 已前进至 `61f3d4d`（本文档提交），仍包含 `45e7a41`。**引用本文件时以最新实查为准，不要沿用 `3c2a6a9`。**

### 5.2 PC-10 认领防撞

| 取证项 | 命令/位置 | 结果 |
|---|---|---|
| 总表状态 | `git show origin/main:docs/02-任务卡总表.md \| sed -n '98p'` | `| PC-10 | ... | PC-18b | todo | ...` |
| 远端 pc10 分支 | `git ls-remote origin 'refs/heads/*pc10*'` | 空 |
| 本地/远端分支 | `git branch -a --list '*pc10*'` | 空 |
| PC-10 worktree | `ls -d ~/source/pCryoxy.wt/workbuddy-pc10` | 不存在 |
| 记忆 doing 行 | `grep -n "#pc10\|PC-10.*doing" memory/projects/pCryoxy.md` | 第 677 行为本会话前置申请行（todo/未认领），**无 doing** |
| 挂起表 | `grep -in pcryoxy memory/suspended.md` | 空（pCryoxy 0 挂起） |
| 项目基座 | `git rev-parse origin/main`（项目仓） | `48ed4d081bc85d4fad689adf0be4d3f709cb5d55` |

### 5.3 在途分支与交叉复核

| 卡 | 状态 | 证据 | 与本卡交叉 |
|---|---|---|---|
| PC-19a | **doing**（18:22 认领） | 记忆第 679 行；`git worktree list` 含 `workbuddy-pc19a @ 48ed4d0`；共享仓 `3c2a6a9` | **中**：`service.rs`、`main.rs`、`platform.rs`。已由 B-6 锁定顺序 |
| PC-20 | todo | 无 `*pc20*` 分支；总表 | 低-中：`service.rs` 模块并列 |
| PC-21b | todo | 无在途分支 | 低：本卡刻意零改 `host.rs` |
| PC-19b | todo | 无在途分支 | 无 |
| `agent/antigravity/pc18b-fix1` | 主工作树所在分支（`2efc399`，1 未合并提交 `portable.rs`） | `git worktree list`、`git log` | 无文件交叉；按 R5 未触碰 |
| `review-pc18b-r2/r3/r4` | detached（历史审查树） | `git worktree list` | 无 |

### 5.4 接口签名核对（支撑 B-5/B-6）

```
contract.rs:156  pub trait PlatformExtension: Send {
                     fn start(self: Box<Self>, context: PlatformContext)
                         -> Call<'static, Result<Box<dyn PlatformSession>, ErrorCode>>;
                 }

service.rs:445   async fn run_assembly_with_options(
                     assembly: HostAssembly<Gateway>,
                     auth: Arc<dyn Authenticator>,
                     registry: Registry,
                     platform: Option<Box<dyn PlatformExtension>>,   // 现恒传 None
                     platform_stop: watch::Sender<bool>,
                     shutdown: impl Future<Output = ()>,
                     failed: &mut watch::Receiver<bool>,
                     gateway_slot: Option<Arc<OnceLock<Arc<Gateway>>>>,
                     has_core: bool,
                 ) -> Result<(), ErrorCode>

lib.rs:4-15      pub mod contract; pub mod gateway; pub mod ipc;
                 pub mod linux_runtime; pub mod service; mod storage; mod tests;
```

- `platform` 形参**已存在**且恒为 `None` → PC-10 只需新增服务态入口传 `Some(WindowsPlatform)`，**无需改签名**，B-5 的 `run_service_with_options` 是新函数而非改旧函数。
- **共 9 个形参，末两位易漏**：`gateway_slot: Option<Arc<OnceLock<Arc<Gateway>>>>` 供外部在装配后取到 `Gateway`（Windows 侧代理通道与 `AgentAuthenticator` 需要它）；`has_core: bool` 表示本次装配是否带核（服务态恒有核，Standalone 可能无核）。新入口复用现有装配时必须原样补齐这两项，否则无法接线或装配语义漂移。
- `lib.rs` 目前无 `pub mod platform;` → B-5 批准的正是这一行；`storage` 为私有 `mod`，不动。
- 既有 8s 逆序停机在 `run_assembly_with_options` 内，B-5 要求「保留现有调用行为与停机顺序」即新入口须复用同一函数、不复制停机逻辑。

### 5.5 与批复的四处偏差提醒（实施时须注意）

1. **账户名已定**：批复写 `pcx-svc`（非前置申请中的「虚拟服务账户 `NT SERVICE\pcryoxy-daemon`」）。因 B-2 先验 U 方案，`pcx-svc` 是**专用本地账户**，须配 `SeServiceLogonRight` 与「作为服务登录」策略。
2. **B-7 新增要求**：失败时除 `RepairRequired` 外，还须**释放锁**并**保留旧根供 Standalone 回退**——前置申请原方案未显式写「释放锁」，实施时须补。
3. **B-4 收紧**：`Win32_Security_Cryptography` 明确**不在本轮批准范围**，故 `Cargo.toml` 只加 3 项；若 B-2 判为 S 才另批。
4. **B-8 的验收口径**：不只查目录 ACL，还要查**新建日志文件**的有效权限（继承或显式），这比原方案更严。

### 5.6 未执行事项（遵嘱未触碰 PC-19a）

- 未 checkout `agent/workbuddy/pc19a`，未进入 `~/source/pCryoxy.wt/workbuddy-pc19a`。
- 未读写、未修改 PC-19a 的批复文件与认领交接文件。
- 未改动记忆第 678/679 行（PC-19a 相关），仅在需要时追加自己的 PC-10 行。
- 未执行任何项目仓 Git 写操作；主工作树检出状态保持原样（`agent/antigravity/pc18b-fix1`）。

### 5.7 B2=C3 共用入口协调状态（**未定案，PC-10 认领的真正前置**）

协调提案：[PC-19a 与 PC-10 共用入口协调提案](../2026-12-10-pCryoxy-PC19a与PC10共用入口协调提案-zhn-tbxg2iah-win.md)（`3c2a6a9` 前后由 PC-19a 会话产出，**是提案不是裁定**）。

**已由 B-6 锁定的部分**：

| 项 | 结论 | 来源 |
|---|---|---|
| 落地顺序 | PC-10 先落 `platform.rs` 骨架 + `platform/linux.rs` 空占位 → PC-19a 后填 | PC-10 批复 B-6 |
| `platform.rs` 归属 | PC-10 独占 | 提案 §3 |
| `platform/windows.rs` 归属 | PC-10 独占 | 提案 §3 |
| `lib.rs` 的 `pub mod platform;` | PC-10 落地 | PC-10 批复 B-5 + 提案 §3 |
| `service.rs` 的 `run_service_with_options` | PC-10 落地 | PC-10 批复 B-5 + 提案 §3 |
| `services/windows/**` 与 `services/linux/**` | 目录级不冲突，各归各卡 | 提案 §3 |

**尚待裁定（提案 §6 三项 + 一项隐含）**：

| # | 待确认项 | 提案倾向 | 对 PC-10 的影响 |
|---|---|---|---|
| C-1 | `platform/linux.rs` 占位实现是否用 `Err(ErrorCode::IncompatibleVersion)` 而非 `todo!()`/`unimplemented!()` | 用 `IncompatibleVersion`（与基座 `resolve_core_path` 非 Windows 拒绝 `--core-dir` 的语义一致，避免 panic 进生产） | PC-10 落占位时直接按此实现 |
| C-2 | Linux 侧同名 `run_service_with_options` 是否改名（如 `run_systemd_service`）以彻底避开重名 | 路径不同即不冲突，可保留同名 | 若裁定改名，PC-10 骨架里的 `platform/linux.rs` 占位函数名随之调整 |
| C-3 | `main.rs` 的 `cfg(target_os="linux")` 委托由 PC-19a 落地，还是并入 PC-10 骨架提交一次落地 | 未定 | 决定 PC-10 是否要碰 `main.rs` |
| C-4（隐含） | `platform/linux.rs` 的两个函数签名（`parse_args` 与 `run_service_with_options`）是否被 PC-10 采纳 | 提案 §2.2 已给出完整签名 | PC-10 骨架须按此写占位，否则 PC-19a 填充时要重写 |

**结论**：B-6 只锁定了「谁先落、文件归谁」，**没有**锁定 C-1～C-4。故 B-1 所说「先确认交叉顺序」在当前**尚未满足**——这也是本卡「防撞检查通过，但共用入口待确认」而非「前置全满足」的原因。四项裁定后 PC-10 即可认领开工。

