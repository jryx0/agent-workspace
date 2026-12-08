---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
model: Anthropic Claude
date: 2026-12-08
parent: ../2026-12-08-pCryoxy-PC15a-ux6-fix1终审结卡合入-0245b56-zhn-tbxg2iah-win.md
---

# PC-15a-ux6-fix1 二轮独立复审详证

对象 `b6be943c4428f624209d42cc6796dd483b64a85c`，基座 `4f0e3d3`，merge-base `4f0e3d3`。审查树为 detached worktree `pCryoxy.wt/review-pc15a-ux6-fix1-r2-507b73be-1005`，已删除。工具链为 `~/.agent-tools` 隔离 Rust 与 Node 22.23.4。环境：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`COREPACK_ENABLE_NETWORK=0`。

## 1. 范围与卫生

- `git diff --name-only 4f0e3d3..b6be943` 恰为以下 5 个文件：
  - `crates/tauri-app/src/portable.rs`
  - `crates/tauri-app/src/lib.rs`
  - `crates/tauri-app/tauri.conf.json`
  - `docs/BUILD.md`
  - `docs/02-任务卡总表.md`
- 返修提交 `b6be943` 只改其中 3 个：`portable.rs`（+514）、`lib.rs`（注释）、`tauri.conf.json`（末尾 LF）。
- 5 个文件均为 UTF-8 无 BOM、CR=0、末尾 LF，SHA-256 与送审详证一致；`git diff --check` exit 0。
- 审查树内 `corepack pnpm install --frozen-lockfile --offline` exit 0，沿用人类批给审核方的条款。

## 2. 代码核对要点

- **迁移主流程：** `migrate_legacy_locked` 先取 legacy 写锁，再建 `data\.migrating-*` 暂存。之后依次执行 `copy_allowlisted_state` → pointer 经 pending 文件 rename → `has_state(&staging)` → `verify_staged_migration(&staging)?` → `commit_staged_migration`。任一步失败都会 `cleanup_staging_dir` 并返回错误。
- **vault 复制：** 走 `create_owner_only_dir` + `copy_vault_tree_strict`，其余白名单项沿用 `create_protected_dir` + 严格复制。拒绝 reparse/symlink 与多重硬链接。
- **`verify_owner_only_acl`（Windows）：** 校验属主 SID 为当前用户、`SE_DACL_PROTECTED`、`AceCount==1`、`ACCESS_ALLOWED_ACE` 且 `AceFlags==0`、`Mask==FILE_ALL_ACCESS`、SID 为当前用户、`nlink==1`。与 `secure-store/src/windows.rs` `check_acl` 条件对齐。
- **非 Windows 实现：** 目录 0o700、文件 0o600，校验 `mode & 0o077 == 0`。
- **ACL 守卫范围：** secure-store 只对 vault 做 ACL 守卫（`guard_path`、`read_file` / `check_acl`）；runtime-host `persistence.rs` 其它路径仅 `create_dir_all`，无 ACL 校验。
- **测试对系统代理无副作用：** `open_windows` 中 `recover_proxy` 在 `proxy_recovery` 为 None（全新状态）时直接返回，测试不触碰系统代理。
- **测试凭据先例：** 使用生产前缀测试凭据并清理的先例见 `daemon-server/tests/lifecycle.rs`（Drop 时 cmdkey 删除）。

## 3. 测试与变异（`cargo test -p pcryoxy-app --locked --offline`）

- 原样运行：24 passed，0 failed；运行前后 `cmdkey /list` 中 `pCryoxy/v1/<32hex>/master` 计数均为 76。
- 变异结果（均 `-- portable`，9 filtered out；逐项还原后树干净，凭据计数仍 76）：

| 变异 | 结果 |
|---|---|
| M1 vault 退回 `create_protected_dir` + `copy_tree_strict` | `FAILED. 13 passed; 2 failed`，exit=101。`portable_directory_wins_over_legacy_and_migrates_by_copy` panicked at `portable.rs:1694:67`；`migrated_vault_preserves_owner_only_acl_and_reopens_with_runtime_host` panicked at `portable.rs:2140:67`（"vault DACL must contain exactly one ACE"） |
| M2 删除 `verify_staged_migration(&staging)?;` | `ok. 15 passed; 0 failed`，exit=0（存活，见 N-a） |
| M3 = M1 + M2 | `FAILED. 14 passed; 1 failed`，端到端用例 panicked at `portable.rs:2145:54`（测试内 ACL 断言） |
| M4 = M3 + 注释测试 ACL 断言 | `FAILED. 14 passed; 1 failed`，端到端用例 panicked at `portable.rs:2157:10`（`open_windows` 返回 `vault-open`），即首轮 B1 生产故障 |

## 4. 统一门禁

`pwsh -NoProfile -File tools\check-all.ps1 -GitRange 4f0e3d3..HEAD`：

- `b6be943`：`[1/7]`…`[7/7]` 全过，`ALL CHECKS PASSED (exit 0).`；区间 Gitleaks 输出 `10:15AM INF 2 commits scanned.`、`10:15AM INF no leaks found`。
- 结卡 `0245b56`：同样 7/7 exit 0；Gitleaks 输出 `10:28AM INF 3 commits scanned.`、`10:28AM INF no leaks found`。其中 `pcryoxy-app` 24 passed；secure-store 21 passed / 5 ignored；runtime-host 103 passed。

## 5. Android 严格 Clippy（补充，非既定四目标范围）

`cargo clippy -p pcryoxy-app --target aarch64-linux-android --all-targets --all-features --locked --offline -- -D warnings`：

- 原样运行 exit 101。原因一：当时 `ui/dist` 尚未构建。原因二：`portable.rs` `open_lock_file` 的 `libc::O_NOFOLLOW` / `libc::geteuid` 无法解析。基座 `4f0e3d3` 同处同样使用 `libc`，自 PC-18b `892281b` 起如此，而 `crates/tauri-app/Cargo.toml` 未声明该依赖。既往终审的 Android 目标仅含 7 个核心 crate，不含 `pcryoxy-app`。
- 一次性实验：`ui/dist` 已由门禁构建后，向 `crates/tauri-app/Cargo.toml` 临时追加 `[target.'cfg(unix)'.dependencies] libc = "=0.2.191"`（与 `Cargo.lock` 同版本），去掉 `--locked` 重跑，结束后 `git restore crates/tauri-app/Cargo.toml Cargo.lock`，树干净。
  - 结果 exit 101，仅剩 lib 与 lib test 各 1 条 `clippy::needless_bool`，位于 `portable.rs:712` `is_reparse_or_symlink`。`git blame` 指向 `365d197`，基座既有。
  - 结论：本卡新增的非 Windows 助手在 Android arm64 可通过类型检查，且未引入新告警。

## 6. 打包实跑

`tools/build-windows.ps1`（`PC07_XRAY_BIN` 指向缓存的 Xray v26.11.9）exit 0，用时 4m43s，产物 `dist\windows-x64`。

验收脚本做法如下：

- 每个场景从产物复制独立包目录，以 `UseShellExecute=false` 启动，进程环境中 `USERPROFILE` / `LOCALAPPDATA` / `APPDATA` 指向临时 profile。
- 以 100ms 间隔用 `EnumWindows` 记录该 PID 的所有可见窗口类与标题；只观察，不交互。
- 每个场景结束后只按“命令行含临时根”结束进程。
- `finally` 中以 `cmdkey /delete` 删除种子凭据，并核对凭据计数与残留进程。

原始输出（SID 已掩码为 `<user>` / `<grp>`）：

```
real legacy before: EBWebView\
pCryoxy master creds before: 76
[seed] t+137ms window: Tauri Window|pCryoxy
[seed] verdict: main_window=True error_dialog=False exited=False
[seed] data top: import-tickets\, logs\, snapshots\, vault\, webview\, .writer.lock, state.pointer.json
[seed] migrated vault sddl: O:<user>G:<grp>D:P(A;;FA;;;<user>)
[seed] data\EBWebView=False data\webview\EBWebView=True staging=0
[seed] fake LOCALAPPDATA com.pcryoxy.app: <absent>
seed credential created: True
legacy top: EBWebView\, import-tickets\, logs\, snapshots\, vault\, state.pointer.json
legacy vault sddl: O:<user>G:<grp>D:PAI(A;;FA;;;<user>)
legacy EBWebView\lockfile held with FileShare.None
legacy files: 167
[A-no-data] pre data top: <absent>
[A-no-data-first] t+116ms window: Tauri Window|pCryoxy
[A-no-data-first] verdict: main_window=True error_dialog=False exited=False
[A-no-data] migrated vault sddl: O:<user>G:<grp>D:P(A;;FA;;;<user>)
[A-no-data] migrated vault\a73ac18224bec524ef285bbec125a9a6.vault sddl: O:<user>G:<grp>D:P(A;;FA;;;<user>)
[A-no-data] migrated vault\key-id sddl: O:<user>G:<grp>D:P(A;;FA;;;<user>)
[A-no-data] key-id equal to legacy: True
[A-no-data] data\EBWebView=False data\webview\EBWebView=True staging=0
[A-no-data-second] verdict: main_window=True error_dialog=False exited=False
[B-precreated-data-first] verdict: main_window=True error_dialog=False exited=False
[B-precreated-data] migrated vault sddl: O:<user>G:<grp>D:P(A;;FA;;;<user>)
[B-precreated-data] key-id equal to legacy: True
[B-precreated-data] data\EBWebView=False data\webview\EBWebView=True staging=0
[B-precreated-data-second] verdict: main_window=True error_dialog=False exited=False
[C-residual-ebwv] pre data top: EBWebView\
[C-residual-ebwv-first] verdict: main_window=True error_dialog=False exited=False
[C-residual-ebwv] migrated vault sddl: O:<user>G:<grp>D:P(A;;FA;;;<user>)
[C-residual-ebwv] key-id equal to legacy: True
[C-residual-ebwv] data\EBWebView=True data\webview\EBWebView=True staging=0
[C-residual-ebwv-second] verdict: main_window=True error_dialog=False exited=False
legacy diff after runs: => .writer.lock|0|E3B0C44298FC1C14
[F] t+114ms window: #32770|pCryoxy
[F] dialog text: [pCryoxy 无法安全访问数据目录：portable data path is not a directory]
[F] verdict: main_window=False error_dialog=True exited=False
[F] after WM_CLOSE exited=True code=1
[F] data is still a regular file=True
cmdkey delete seed credential:  CMDKEY: Credential deleted successfully.
pCryoxy master creds after: 76 (before: 76)
leftover root procs: 0
real legacy after: EBWebView\
```

（B、C 各自的 vault 子文件 SDDL 与 A 相同，已省略。）

### legacy 侧 `.writer.lock` 的说明

legacy 差异只有新增的 0 字节 `.writer.lock`，来源如下：

- `acquire_data_root` 仅在 `has_state(legacy)` 为真时调用 `migrate_legacy_locked`，后者先执行 `try_acquire_lock(legacy)`。该逻辑基座 `4f0e3d3` 即有。
- 合成 legacy 复制种子时刻意排除了 `.writer.lock`；真实安装版以 legacy 为数据根时同样会创建它。
- 状态文件与 vault 内容（含被独占的 `EBWebView`）零变化。
- 只有 `EBWebView` 的 legacy（如本机真实 legacy）不满足 `has_state`，不会取锁，也不会迁移。

## 7. 合入

在 `git.lock` 下执行：

- 合入前 `git fetch` 确认 `origin/main=4f0e3d3`、分支为 `b6be943`；`merge-base --is-ancestor` 两项均为 True。
- 结卡提交署名 `zhn-copilot <copilot@zhn-tbxg2iah-win>`，带 `Agent: copilot` 与 Co-authored-by trailer，未用 `--no-verify`。
- 推送：

```
To https://gitee.com/ParvaUltra/pCryoxy.git
   4f0e3d3..0245b56  HEAD -> main
To https://gitee.com/ParvaUltra/pCryoxy.git
   b6be943..0245b56  HEAD -> agent/antigravity/pc15a-ux6-fix1
0245b56ea260805b2253dfefd972e9f3bed1e143	refs/heads/agent/antigravity/pc15a-ux6-fix1
0245b56ea260805b2253dfefd972e9f3bed1e143	refs/heads/main
```

（`git-credential-manager.exe ... No such file or directory` 为本机既有无害告警。）
