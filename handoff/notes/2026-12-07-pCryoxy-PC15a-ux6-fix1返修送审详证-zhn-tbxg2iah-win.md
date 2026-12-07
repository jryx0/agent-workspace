# PC-15a-ux6-fix1 一轮返修送审详证（2026-12-07）

- **作者身份**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux6-fix1`
- **终审方**：Anthropic 调度（`claude-opus-5.5`）
- **分支 / 基座 / 提交**：`agent/antigravity/pc15a-ux6-fix1` @ `b6be943c4428f624209d42cc6796dd483b64a85c`（父 `587f727`，基座 `origin/main` `4f0e3d3f128c13c324aeab8b7bbf7e872edb79fa`；未合 `main`，未标 `done`）
- **model**：`初版云端产出 Gemini (gemini@gemini-cloud~zhn-g-c)；初版接力规划 Gemini 4 Neon (High)；初版接力验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen`

---

## 1. 阻断项与非阻断项逐条闭环

### B1（阻断）：迁移后 `vault` ACL 不满足 `secure-store` 严格校验
- **修复**：
  1. `crates/tauri-app/src/portable.rs` `win_acl` 新增 `create_owner_only_dir`、`copy_file_owner_only` 与 `verify_owner_only_acl`：使用与 `secure-store/src/windows.rs` 一致的 `O:{user_sid}D:P(A;;FA;;;{user_sid})` 安全描述符（属主=当前用户、`SE_DACL_PROTECTED`、单条不可继承 `AceFlags == 0`、`FILE_ALL_ACCESS`），通过 `CreateDirectoryW` / `CreateFileW(CREATE_NEW)` 创建并 `sync_all()` 写入，严禁对 `vault/` 使用 `create_protected_dir` + `fs::copy`。
  2. `copy_allowlisted_state` 对 `VAULT_DIR_NAME` 走 `create_owner_only_dir` + `copy_vault_tree_strict`（仅普通目录/文件，遇重解析点拒绝）。
  3. 落位前在暂存区执行 `verify_staged_migration(&staging)`：校验 `vault` 目录与全部子目录/文件的 `verify_owner_only_acl`（属主、受保护 DACL、单条不可继承 `FILE_ALL_ACCESS`、`n_number_of_links == 1`）及 `key-id` 16 字节可读性；任一不符即清理暂存且不落位。
- **新增回归（`portable::tests`）**：
  1. `migrated_vault_preserves_owner_only_acl_and_reopens_with_runtime_host`：在临时 `legacy` 用 `runtime_host::open_windows` 真实初始化产生 `state.pointer.json`、owner-only `vault/`（含 16B `key-id`）与 Windows 凭据 `pCryoxy/v1/<hex>/master`（RAII `Drop` 守卫调用 `CredDeleteW` 自动清理）→ 在 `EBWebView\lockfile` 持 `share_mode(0)` 独占锁 → 调用 `acquire_data_root` → 校验迁移后 `vault/` 全树 ACL → 用 `open_windows` 真实重开 `data_dir` 成功 → 模拟第二次启动再次 `acquire_data_root` + `open_windows` 成功。
  2. `staged_vault_with_broad_acl_fails_validation_and_leaves_no_partial_state`：验证宽 DACL `staging/vault` 在 `verify_staged_migration` 处返回 `PermissionDenied`。

### N1～N5 非阻断项修复
- **N1**：`crates/tauri-app/tauri.conf.json` 已补齐末尾 LF 换行。
- **N2**：核实本次提交 `b6be943` 全部 5 文件 64 位小写 SHA-256：
  - `crates/tauri-app/src/portable.rs`：`1991d5a07f20d37b0d0d5b75c1144ad84727f44f326658025b5b85a34c29bb57`
  - `crates/tauri-app/src/lib.rs`：`dc804be0d7b85d347afd315fb3c16a4165034b0585ddbe38313333bd3525aeb4`
  - `crates/tauri-app/tauri.conf.json`：`1fa51c4d6035929185b14f851f6c95a47cb6c63306b6f0fd016cffa49b72ebe5`
  - `docs/BUILD.md`：`43b894f92dd994ef32a58b5ba4f94cfab69a88c0a34d3ce6806de7f836bafa81`
  - `docs/02-任务卡总表.md`：`8e278a2131a73ba1e89f1189078e5a4444e316970a586967e88213c7a98ed66d`
- **N3**：提交 `b6be943` 已使用 `git -c user.name="zhn-antigravity" -c user.email="997524210@qq.com"` 并附 `Agent: antigravity` trailer。
- **N4**：`crates/tauri-app/src/lib.rs` client 模式注释已改为 `// Client mode does not hold PortableLock; prepare data/webview after confirming peer daemon ownership via IPC.`。
- **N5**：打包实跑改用 Win32 `EnumWindows` + `GetDlgItem(0xFFFF)` 实测主窗 `Tauri Window|pCryoxy` 与无 `#32770` 错误弹框，不再仅以进程存活 5 秒判定成功。

---

## 2. 全量实测与变异证据（均在 `b6be943` 上执行）

- **`cargo test -p pcryoxy-app --locked --offline`**：24/24 passed（含新增 2 项 vault ACL + `open_windows` 端到端回归）。
- **变异验证（测后已还原）**：将 `copy_allowlisted_state` 中 `VAULT_DIR_NAME` 改回 `create_protected_dir` + `copy_tree_strict` → `migrated_vault_preserves_owner_only_acl_and_reopens_with_runtime_host ... FAILED`（`PermissionDenied: "vault DACL must contain exactly one ACE"`，exit 101）。
- **`pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD`**：`[1/7]`～`[7/7]` 全过（`2 commits scanned.`，`no leaks found`，`ALL CHECKS PASSED (exit 0).`）。
- **`tools/build-windows.ps1` + `USERPROFILE` 隔离合成 legacy 打包实跑**：
  - `Creds before: 0` → `seed` 主窗 `Tauri Window|pCryoxy` 出现、`data\webview\EBWebView` 创建；
  - 合成 legacy `<smoke>\legacy-profile\AppData\Local\com.pcryoxy.app`（`vault` 设 `D:PAI(A;;FA;;;<user>)`、`EBWebView\lockfile` 持 `FileShare.None` 独占锁）：
    - `[run1_first]`（无 `data\` 首启）：`window=Tauri Window|pCryoxy alive=True`、`data\EBWebView` 不存在、`data\webview\EBWebView` 存在、`.migrating-*` 计数 `0`；
    - `[run1_second]`（二次启动）：`window=Tauri Window|pCryoxy alive=True`（无 `vault-open` 弹框）；
    - `[run2_empty_data]`（预建空 `data\` 首启）：`window=Tauri Window|pCryoxy alive=True`、`data\EBWebView` 不存在、`data\webview\EBWebView` 存在、`.migrating-*` 计数 `0`；
  - 清理：`CredDeleteW(pCryoxy/v1/af0e1b6750a472c4fdd076d657961688/master) -> True`，`Creds after: 0 (before: 0)`，临时目录与工作树 `dist\` 已删除。

---

## 3. 未验证项
- GUI 托盘交互与长时间运行、client 模式（`LockedByPeer`）打包实跑、第二 Windows 账户实测、带真实已配置节点/订阅的 legacy 迁移。
