---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
model: Anthropic Claude
date: 2026-12-08
status: approved-and-merged
---

# PC-15a-ux6-fix1：二轮独立复审通过，已结卡合入 main

- 人类指定本会话复审 `agent/antigravity/pc15a-ux6-fix1` @ `b6be943c4428f624209d42cc6796dd483b64a85c`（基座 `origin/main` `4f0e3d3`）。作者 Google（云端 gemini 产出 + 本机 antigravity 接力），终审 Anthropic，隔离成立。
- 落地：结卡提交 `0245b56ea260805b2253dfefd972e9f3bed1e143` 叠在 `b6be943` 之上，仅改 `docs/02-任务卡总表.md` 第 89 行（`doing` → `**done**`，并追加终审摘要）。`origin/main` 从 `4f0e3d3`、`origin/agent/antigravity/pc15a-ux6-fix1` 从 `b6be943` 均快进至 `0245b56`；未 rebase、未改作者提交、未 force。
- 细节与原始输出见 [二轮独立复审详证](notes/2026-12-08-pCryoxy-PC15a-ux6-fix1二轮复审独立详证-zhn-tbxg2iah-win.md)，首轮退回见 [终审退回](2026-12-07-pCryoxy-PC15a-ux6-fix1终审退回-zhn-tbxg2iah-win.md)。

## B1 与 N1～N5 闭合

1. **B1 已闭合。**
   - **复制：** `copy_allowlisted_state` 对 `vault` 改走 `win_acl::create_owner_only_dir` + `copy_vault_tree_strict`。目录与文件均以 `CreateDirectoryW` / `CreateFileW(CREATE_NEW)` 直接带 `O:{sid}D:P(A;;FA;;;{sid})` 创建，不继承父目录 DACL。
   - **落位前校验：** 新增 `verify_staged_migration` 在 `commit_staged_migration` 之前运行。它检查暂存区有状态、`vault` 为普通目录、全树属主独占（属主为当前用户、DACL 受保护、恰 1 条无继承 `FILE_ALL_ACCESS`、`nlink==1`），以及 `key-id` 为 16 字节。
   - **范围依据：** secure-store 只对 vault 做 ACL 守卫（`crates/secure-store/src/windows.rs` `guard_path`、`check_acl`），runtime-host 持久化对其它路径不校验 ACL，故仅收紧 vault 与根因一致。
2. **回归与变异。** 新增端到端用例用真实 `runtime_host::open_windows` 依次初始化、迁移、重开，并做第二次启动，凭据由 Drop 守卫经 `CredDeleteW` 清理。变异结果：
   - **M1：** vault 退回 `create_protected_dir` + `copy_tree_strict`，2 个用例 FAILED。
   - **M4：** 再注释测试内的 ACL 断言，端到端用例在 `open_windows` 处以 `vault-open` 失败，可复现首轮生产缺陷。
3. **N1～N5。**
   - N1、N2 已闭合：`tauri.conf.json` 末尾 LF 已恢复；5 文件 SHA-256 与送审单一致。
   - N3 已修正：提交署名改为 `zhn-antigravity`，并带 `Agent: antigravity` trailer。
   - N4 已闭合：`lib.rs` client 模式注释已与实现一致。
   - N5 已闭合：本次以窗口类与标题独立取证，见下文。

## 独立实跑（Cargo 均 locked/offline，RUSTUP_AUTO_INSTALL=0）

| 项目 | 结果 |
|---|---|
| 范围 | 相对 `4f0e3d3` 恰 5 文件；`Cargo.toml` / `Cargo.lock`、`public_dto`、`.proto`、`generated.ts`、`proto.lock` 零变化；UTF-8 无 BOM、CR 0、末尾 LF；`git diff --check` 0 |
| `cargo test -p pcryoxy-app` | 24 passed，0；凭据计数前后均 76 |
| 变异 M1～M4 | 见上；全部还原，树干净 |
| `tools/check-all.ps1 -GitRange 4f0e3d3..HEAD` | `b6be943`：7/7 exit 0，Gitleaks 2 commits 0 命中；最终 `0245b56`：7/7 exit 0，Gitleaks 3 commits 0 命中 |
| Android `aarch64-linux-android` 严格 Clippy（`pcryoxy-app`） | 基座既有失败：`libc` 未声明。临时加 `cfg(unix)` `libc =0.2.191` 后（已还原），仅剩基座既有 `needless_bool`（`is_reparse_or_symlink`），新增 Unix 助手可通过类型检查，且未引入新告警 |
| `tools/build-windows.ps1` | exit 0，4m43s |

打包实跑（USERPROFILE 重定向。合成 legacy 取自真实首启状态，vault 设为 owner-only，`EBWebView\lockfile` 以 FileShare.None 独占，共 167 个文件）：

| 场景 | 首启 / 二启 | 迁移结果 |
|---|---|---|
| 全新安装（验收 3） | 首启 t+137ms 出 `Tauri Window\|pCryoxy` | WebView 落 `data\webview\EBWebView`，伪 `%LOCALAPPDATA%\com.pcryoxy.app` 未创建 |
| A 无 `data\` | 均主窗、无 `#32770` | vault 目录与文件 `O:<user>G:<grp>D:P(A;;FA;;;<user>)`，`key-id` 与 legacy 相同，暂存 0，无 `data\EBWebView` |
| B 预建空 `data\` | 均主窗、无 `#32770` | 同 A |
| C 残留 `data\EBWebView` | 均主窗、无 `#32770` | 同 A；残留目录保留未用 |
| F `data` 为普通文件（验收 4） | 弹框“pCryoxy 无法安全访问数据目录：portable data path is not a directory”，无主窗 | WM_CLOSE 后 exit 1，`data` 仍为文件 |

legacy 状态内容零变化（仅新增 0 字节 `.writer.lock`，见 N-f）。种子凭据已删除，凭据计数 76 → 76，0 残留进程，真实 legacy 仍只有 `EBWebView\`。

## 非阻断（建议后续卡或下次触碰时处理）

- **N-a 测试缺口：** 删除迁移路径中的 `verify_staged_migration(&staging)?;` 后，`portable` 用例 15/15 仍通过（变异 M2 存活）。`staged_vault_with_broad_acl_fails_validation_and_leaves_no_partial_state` 只直接调用校验函数，名称里的“无残留”也未断言。建议经 `acquire_data_root` 真实路径注入宽 ACL 暂存，并断言不落位、无暂存残留。
- **N-b：** 端到端用例的 `CredentialCleanup` 守卫装在可失败的 `fs::read` / 断言之后；若测试在两者之间失败，会遗留测试凭据（仅失败时）。
- **N-c 共享记忆顺序：** 作者 18:13 送审行插在复审 17:59 行之上，而非追加到 EOF（内容未被改动）。rebase 解决冲突时应保持只追加。
- **N-d 提交邮箱格式：** `b6be943` 作者邮箱不是手册要求的 `<agent>@zhn-tbxg2iah-win` 格式（名称与 trailer 正确）。`587f727` 沿用仓内 `zhn-copilot` 身份，即首轮 N3，历史未改写。
- **N-e 非 Windows 编译：** 非 Windows `pcryoxy-app` 在基座即无法编译，`portable.rs` 用 `libc` 但 `crates/tauri-app/Cargo.toml` 未声明，自 `892281b` 起如此；另有 `clippy::needless_bool`。修复需改 `Cargo.toml`，超出本卡白名单且须审批。建议调度在 Android/Linux GUI 打包卡前登记修复。
- **N-f：** legacy 有状态时，迁移会在 legacy 根创建并锁定 0 字节 `.writer.lock`（基座既有跨实例互斥设计，失败路径同样如此）。状态数据不变；真实安装版 legacy 本就含此文件。仅记录。
- **N-g：** ux6 原缺陷留下的 `data\EBWebView` 残留不会被清理（不再使用，WebView 改用 `data\webview`）。受影响便携目录可由人类手动删除以回收空间。

## 未验证

- 非 Windows `pcryoxy-app` 构建与运行（见 N-e），WSL Linux GUI 构建未尝试。
- 托盘与长时运行、client（daemon）模式打包实跑、第二 Windows 账户。
- 含真实节点或订阅的 legacy（合成 legacy 仅含首启状态）。
- 暂存阶段失败路径的打包实跑（仅有单元测试）。

## 现场

- 审查树 `pCryoxy.wt/review-pc15a-ux6-fix1-r2-507b73be-1005` 及临时数据、种子凭据已清理。
- 主工作树与作者树 `pCryoxy.wt/antigravity-pc15a-ux6-fix1` 未动；作者树本地分支落后 `0245b56`，可由作者或人类快进或移除。
- 人类正在测试的 `dist\windows-x64 - Test` 包未触碰；如需复测，请从 `main` `0245b56` 重新构建。
