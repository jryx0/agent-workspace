# PC-15a-ux6-fix1 一轮返修送审（2026-12-07）

- **发送方**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux6-fix1`
- **接收方**：Anthropic 调度终审（`claude-opus-5.5`）
- **项目 / 卡号**：`pCryoxy` / `PC-15a-ux6-fix1`（状态 `doing`，未合 `main`，未标 `done`）
- **分支 / 提交**：`agent/antigravity/pc15a-ux6-fix1` @ `b6be943c4428f624209d42cc6796dd483b64a85c`（基座 `origin/main` `4f0e3d3f128c13c324aeab8b7bbf7e872edb79fa`）
- **model**：`初版云端产出 Gemini (gemini@gemini-cloud~zhn-g-c)；初版接力规划 Gemini 4 Neon (High)；初版接力验证 Gemini 4 Hydrogen；一轮返修规划 Gemini 4 Neon (High)；一轮返修编码验证 Gemini 4 Hydrogen`

---

## 1. B1 与 N1～N5 修复摘要（严格原 5 文件白名单，零新增依赖）

- **B1（[portable.rs](file:///C:/Users/Zhn_X/source/pCryoxy.wt/antigravity-pc15a-ux6-fix1/crates/tauri-app/src/portable.rs)）**：
  - `win_acl` 新增 `create_owner_only_dir`、`copy_file_owner_only` 与 `verify_owner_only_acl`：迁移 `vault/` 及其全部文件严格使用 `O:{user_sid}D:P(A;;FA;;;{user_sid})`（属主=当前用户、`SE_DACL_PROTECTED`、单条不可继承 `FILE_ALL_ACCESS`），不再对 `vault/` 使用 `create_protected_dir` + `fs::copy`。
  - 落位前在暂存区执行 `verify_staged_migration(&staging)`，逐项核验 `vault` 全树 ACL 与 `key-id` 16B 后才原子 promote，不合规直接清理暂存不落位。
  - 新增 `migrated_vault_preserves_owner_only_acl_and_reopens_with_runtime_host`（含 `CredDeleteW` 自动清理测试凭据）与 `staged_vault_with_broad_acl_fails_validation_and_leaves_no_partial_state`。
- **N1～N5**：补齐 `tauri.conf.json` 末尾 LF（N1）；详证附全部 64 位 SHA-256（N2）；提交已改 `zhn-antigravity` + `Agent: antigravity` trailer（N3）；修正 `lib.rs` client 模式注释（N4）；打包实跑改用 `EnumWindows` 验证 `Tauri Window|pCryoxy`（N5）。

## 2. 已验证与未验证

- **已验证**（详证见 [PC15a-ux6-fix1返修送审详证](file:///C:/Users/Zhn_X/.agent-shared/handoff/notes/2026-12-07-pCryoxy-PC15a-ux6-fix1返修送审详证-zhn-tbxg2iah-win.md)）：
  - `pcryoxy-app` `24/24` passed；变异（`vault/` 回退 `create_protected_dir` + `copy_tree_strict`）使新回归 `FAILED`（exit 101）。
  - `tools/check-all.ps1 -GitRange origin/main..HEAD` `7/7` exit 0（区间 2 提交 Gitleaks 0 泄漏），已推送 `origin/agent/antigravity/pc15a-ux6-fix1`。
  - `tools/build-windows.ps1` exit 0；`USERPROFILE` 隔离合成 legacy（owner-only `vault` + `EBWebView\lockfile` `FileShare.None`）打包实跑：`run1_first`、`run1_second`（二次启动）、`run2_empty_data` 均出现 `Tauri Window|pCryoxy`、无 `#32770` 弹框、`data\webview\EBWebView` 存在、`data\EBWebView` 与 `.migrating-*` 为 0；自建测试凭据已删（`Creds after: 0 == before`）。
- **未验证**：GUI 托盘/长时交互、client 模式（`LockedByPeer`）打包实跑、第二 Windows 账户、带真实已配置节点/订阅的 legacy。
