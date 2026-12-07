# PC-15a-ux6-fix1 交付详证（2026-12-07）

- **交付方**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux6-fix1`（接力落地） / `gemini@gemini-cloud~zhn-g-c`（云端源码与文档产出）
- **终审方**：Anthropic 调度（`claude-opus-5.5`）
- **分支 / 基座 / 提交**：`agent/antigravity/pc15a-ux6-fix1` @ `587f727e2cecf4e9b5abe9f1b0cd6819955478cb`（基座 `origin/main` `4f0e3d3f128c13c324aeab8b7bbf7e872edb79fa`，未合 `main`，未标 `done`）
- **云端批次**：`cr-20261207-1522-gemini-cloud`（Drive `CLAIM-zhn-tbxg2iah-win.md` 与 `RECEIPT.md` 已写入）
- **model**：`云端初稿 Gemini (gemini@gemini-cloud~zhn-g-c)；接力规划 Gemini 4 Neon (High)；接力审核与实测 Gemini 4 Hydrogen`

---

## 1. 严格白名单改动（5 个文件，零新增依赖）

1. `crates/tauri-app/src/portable.rs`
   - 迁移改为严格白名单：`MIGRATION_FILE_ALLOWLIST`（`state.vault`、`config.db`、`config.db-wal`、`config.db-shm`）+ `MIGRATION_DIR_ALLOWLIST`（`vault`、`snapshots`、`import-tickets`）+ 最后提交的 `state.pointer.json`；显式排除 `EBWebView/`、`webview/`、`logs/`（不迁移历史运行/访问日志，仅保留配置与凭据状态）。
   - 暂存原子落位：先复制到 `data\.migrating-<pid>-<nanos>-<seq>`，校验非重解析点与 `has_state(&staging)` 后经 `commit_staged_migration` 原子改名落位（`state.pointer.json` 最后落位），任一步骤失败清理暂存与已晋升项（无论 `data\` 是否预建），legacy 源目录保持只读不删不改。
   - 新增 `prepare_webview_data_dir(&data_dir)`（仅在 `acquire_data_root` 取锁后调用）：校验非重解析点与可信目录权限后创建 `data\webview\`。
   - 新增 4 组单元测试：独占锁定 `EBWebView\lockfile` 迁移排除、预建空 `data\` 失败无残留、目标已有半截 `EBWebView` 仍迁移成功、`prepare_webview_data_dir` 创建隔离目录。
2. `crates/tauri-app/src/lib.rs`
   - 在 `setup_desktop` 获取 `data/` 写锁（或连接对端 `ClientState`）后再调用 `prepare_webview_data_dir` 与 `build_main_window`（`WebviewWindowBuilder::new(app, "main", WebviewUrl::default()).data_directory(webview_dir)`），守住 C18 先锁后写。
   - 初始化或迁移失败时调用 `fail_startup_and_exit`（`MessageBoxW` 弹窗后 `std::process::exit(1)`），不留无 `DesktopState` 空窗口。
3. `crates/tauri-app/tauri.conf.json`
   - `app.windows` 改为 `[]`，由 `setup` 内取锁后再建 `"main"` 窗口。
4. `docs/BUILD.md`
   - 更新 Windows 便携目录结构（补充 `data/webview/`）及白名单迁移、暂存原子落位与失败退出说明。
5. `docs/02-任务卡总表.md`
   - 仅将第 89 行 `PC-15a-ux6-fix1` 状态列从 `todo` 改为 `doing`。

---

## 2. 导出载荷 SHA-256（LF 规范化归档，本地 `cargo fmt` 前）

- `portable.rs`：`71dbb616b84711d4836d368b64151f1fe29b3c5c5622148c10fb75df9577fb97`
- `lib.rs`：`d504a20045313c324aeab8b7bbf7e8d4556d511ae0ce0d0f7b289e592cce79ca43f884bd1a06f`
- `tauri.conf.json`：`e740cb16a0a260cc47d7f24ae1d7295190cdfd6dbe4b4ea75d4707a420b758b4`
- `BUILD.md`：`4f86e3bb8f73f340f34baab2f1c63902a87d27b38067dfdb6ccf7cc7b2c19cab`

---

## 3. 全量实测结果（全部在 `587f727` 上执行）

- `cargo fmt --all` + UTF-8 无 BOM + LF + 零硬编码用户路径校验：通过。
- `pnpm install --frozen-lockfile --offline`（`80 reused, 0 downloaded`）+ `pnpm run build`（`tsc --noEmit && vite build`）：通过。
- `cargo test -p pcryoxy-app --locked --offline`：22/22 passed（含 `portable::tests::*` 13 项、`desktop::tests::*` 3 项、`client_mode::tests::*` 6 项）。
- `cargo clippy --workspace --all-targets --all-features --locked --offline -- -D warnings`：0 warnings。
- `pwsh -NoProfile -File tools/check-all.ps1 -GitRange origin/main..HEAD`：7/7 passed（`exit 0`，区间 Gitleaks 1 commit 0 leaks）。
- `pwsh -NoProfile -File tools/build-windows.ps1`（`PC07_XRAY_BIN` + `PCRYOXY_GEO_DIR`）：`exit 0`，成功生成 Windows x64 便携包；隔离复制运行 `pcryoxy.exe` 存活 5s（`alive=True`）并已清理临时目录与工作树 `dist\`。

---

## 4. 未验证项（诚实声明）

- 打包 `pcryoxy.exe` 读取**环境变量重定向的合成 legacy 目录**：Windows 下 Tauri `app.path().app_local_data_dir()` 底层调用 Win32 `SHGetKnownFolderPath(FOLDERID_LocalAppData)`，不读取 `LOCALAPPDATA` 环境变量，故无法通过仅改环境变量隔离重定向到合成 legacy；该场景已在 `portable.rs` Rust 单元测试中以 `acquire_data_root(&exe_dir, Some(&legacy))` + `share_mode(0)` `EBWebView\lockfile` 实测覆盖，打包后真实 `%LOCALAPPDATA%` 迁移与 GUI 失败弹窗点击行为待人类/第二账户人工验收。
