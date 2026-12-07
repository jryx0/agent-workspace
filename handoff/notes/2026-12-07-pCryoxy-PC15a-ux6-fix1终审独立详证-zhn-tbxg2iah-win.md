---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
model: Anthropic Claude
date: 2026-12-07
---

# PC-15a-ux6-fix1 终审独立详证

被审 `agent/antigravity/pc15a-ux6-fix1` @ `587f727e2cecf4e9b5abe9f1b0cd6819955478cb`，基座 `origin/main` `4f0e3d3`。独立 detached worktree `pCryoxy.wt/review-pc15a-ux6-fix1-507b73be-1730`（审毕已删除）。环境：隔离 Rust 工具链、`RUSTUP_AUTO_INSTALL=0`、`--locked --offline`；开跑前 Windows/WSL 无其他 cargo/rustc。

## 1. 范围与静态

- `git diff --name-only 4f0e3d3..587f727`：`crates/tauri-app/src/lib.rs`、`portable.rs`、`tauri.conf.json`、`docs/02-任务卡总表.md`（第 89 行 todo→doing）、`docs/BUILD.md`；无 Cargo/锁/DTO/Proto/生成物。
- 编码：5 文件 UTF-8 无 BOM、CR=0，`git diff --check` 0；`tauri.conf.json` `\ No newline at end of file`（基座有）。

## 2. 测试、变异、门禁

- `cargo test -p pcryoxy-app --locked --offline`：`test result: ok. 22 passed; 0 failed`。
- 变异（审后 `git restore`）：`MIGRATION_DIR_ALLOWLIST` 加回 `"EBWebView"` + 删除失败分支 `cleanup_staging_dir(&staging)` → `migration_excludes_exclusively_locked_ebwebview_and_browser_caches ... FAILED`、`failed_migration_in_precreated_empty_data_leaves_no_staging_or_partial_state ... FAILED`，`11 passed; 2 failed`，exit 101。
- `pwsh -NoProfile -File tools/check-all.ps1 -GitRange 4f0e3d3..HEAD`：`[1/7]`～`[7/7]` 全过，`1 commits scanned.`、`no leaks found`、`ALL CHECKS PASSED (exit 0).`
- `tools/build-windows.ps1`（`PC07_XRAY_BIN`=缓存 xray v26.11.9）：`Finished release ... in 4m 38s`，`Staged verified core: cores\xray\v26.11.9\xray.exe (34864640 bytes, 1ca7a2cf…3185)`，exit 0。

## 3. 合成 legacy 打包实跑方法（可复用）

- 探针：子进程只改 `LOCALAPPDATA` → `[Environment]::GetFolderPath('LocalApplicationData')` 仍为真实路径；只改 `USERPROFILE` → 指向临时目录（注册表 User Shell Folders `Local AppData` 为 `%USERPROFILE%\AppData\Local`，按进程环境展开）。Tauri `app_local_data_dir` 同走 KnownFolder，故改 USERPROFILE 即可隔离。
- 步骤：包复制到 `%TEMP%` 独立根；seed 以空 profile 全新首启产生真实状态；复制 seed `data\` 中除 `webview`、`.writer.lock` 外内容到 `<profile>\AppData\Local\com.pcryoxy.app`，并复制 seed 的真实 WebView2 目录为 `EBWebView\`；vault 目录与文件设为 `D:PAI(A;;FA;;;<user>)`；审核进程以 `FileShare.None` 持有 `EBWebView\lockfile`。窗口以 EnumWindows 按 PID 取类名/标题，弹框文本取 `GetDlgItem(0xFFFF)`。
- 清理：seed 在真实凭据管理器写入 `pCryoxy/v1/c3144e839b5fbf7cc39157515eeba3fe/master`，审毕以 `CredDeleteW(GENERIC)` 精确删除（`/master` 计数 77→76，仅删自建项）；临时根、进程（含 msedgewebview2）全部清理。人类真实 `%LOCALAPPDATA%\com.pcryoxy.app` 前后均仅 `EBWebView`。

## 4. 打包实跑结果（原样摘录）

- seed：`Tauri Window|pCryoxy`；`data top: import-tickets\, logs\, snapshots\, vault\, webview\, .writer.lock, state.pointer.json`；`data\EBWebView=False data\webview\EBWebView=True staging=0`；`fake LOCALAPPDATA com.pcryoxy.app: <absent>`。
- `[A4-no-data] t+130ms first window: #32770|pCryoxy`、`dialog text: [runtime initialization: vault-open]`、`migrated vault sddl: O:<user>G:<grp>D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;<user>)`、`data\EBWebView=False webview\EBWebView=False staging=0`。
- B4（预建空 `data\`）、C4（`data\EBWebView` 残留）：同一弹框文本与 SDDL，`staging=0`，C4 仅保留用户原残留。
- `[A4-second-start] dialog text: [runtime initialization: vault-open]`（持久失败）。
- 迁移文件哈希：A 的 `state.pointer.json`、`vault\*.vault`、`vault\key-id`、`snapshots\*.snapshot` 与 legacy 完全一致；legacy 仅新增 `.writer.lock`（基座既有取锁行为）。
- 反证 A2：迁移后 `vault` 目录与文件改为 `D:PAI(A;;FA;;;<user>)` → `A2-aclfixed2 windows: 986986|Tauri Window|pCryoxy alive_after_5s=True`、`A2 webview\EBWebView=True`（仅 icacls 保留 OICI 时仍 `vault-open`，印证 `AceFlags==0` 要求）。
- F（`data` 为普通文件）：`[F] dialog text: [pCryoxy 无法安全访问数据目录：portable data path is not a directory]`、`[F] still alive after 20s (no interaction)`、`[F] after WM_CLOSE exited=True code=1`。
- 透明记录：最早两次 A/A2 首启弹框约 3～5s 内消失并 exit 1（审核未交互，原因未定，可能桌面有人点击）；其后 5 次（A4/B4/C4/二次启动/F）均持续至超时，不作为缺陷。

## 5. 代码定位

- `crates/secure-store/src/windows.rs:388-458` `check_acl`；`:570-636` `guard_path`；`crates/runtime-host/src/windows.rs:42-55` `load_or_initialize` → `Windows::open` → `"vault-open"`。
- `crates/tauri-app/src/portable.rs:425-475` `copy_allowlisted_state`（`:441` `fs::copy`、`:464` `create_protected_dir`）；基座 `4f0e3d3` `copy_tree_without_pointer`（`:333`、`:337`）同法。
- 非阻断：`lib.rs` client 模式注释；崩溃遗留 `.migrating-*` 无启动清理；`exit(1)` 跳过 `emit_and_stop`（`open_windows` 仅初始化+代理恢复，风险低）；daemon 对含 `webview\` 无指针根返回 RepairRequired（边缘）。

## 6. 未验证

GUI 托盘/长时交互、client 模式（LockedByPeer）打包实跑、第二 Windows 账户、带真实已配置节点/订阅的 legacy。
