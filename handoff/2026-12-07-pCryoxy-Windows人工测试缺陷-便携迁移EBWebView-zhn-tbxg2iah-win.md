---
title: pCryoxy Windows 人工测试缺陷分诊——便携迁移复制 EBWebView 致 os error 32
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-opus-5.5
date: 2026-12-07 15:10 UTC+8
project: pCryoxy
base: origin/main 659839e
status: 缺陷已分诊，待人类决定立修复卡
---

# 现象（人类实测）

`dist\windows-x64` 与 `dist\windows-x64 - Test` 两处启动 `pcryoxy.exe`（659839e 构建）均弹框：
`pCryoxy 无法安全访问数据目录：另一个程序正在使用此文件，进程无法访问。 (os error 32)`；
随后窗口仍渲染，但所有命令报 `state not managed for field 'state' on command 'events_open'`。

# 已验证根因（调度独立取证，未改代码）

1. 旧版 legacy 目录 `%LOCALAPPDATA%\com.pcryoxy.app` 存在 `state.pointer.json`、`vault/`、`snapshots/` 等状态，同时含 WebView2 用户数据 `EBWebView/`（363 文件，约 41.6 MB）。
2. 新便携 `data\` 无状态 → `crates/tauri-app/src/portable.rs:157` 触发 `migrate_legacy_locked`，
   `copy_tree_without_pointer`（`portable.rs:306`）整树复制，仅排除锁/指针/socket/pipe，**未排除 `EBWebView`**。
3. Tauri 2 在 `setup` 钩子（`crates/tauri-app/src/lib.rs:644`）之前已按配置创建主窗口，其 WebView2 默认使用 `app_local_data_dir()\EBWebView`（即 legacy 目录），复制时文件被自身 WebView2 独占 → `ERROR_SHARING_VIOLATION (32)`。凡存在 legacy 状态的首次便携启动均确定性复现。
4. 残留：两处 `data\` 均留下半截 `EBWebView`（182/184 文件）且无状态，下次启动会再次迁移、再次失败；`created_portable` 为假时（目录预建）失败路径不清理（`portable.rs:159`）。
5. `setup` 返回 `Err` 后窗口仍可见且 State 未注册，用户看到"半可用"UI 而非退出。

引入卡：PC-15a-ux6（`2a63d1e`，便携自包含目录迁移）；PC-18b 未改动该逻辑，不重开 PC-18b。

# 修复卡建议（待人类立卡，编号建议 PC-15a-ux6-fix1）

修改范围限 `crates/tauri-app/src/portable.rs`、`crates/tauri-app/src/lib.rs`（及其内联测试）：
- 迁移改为白名单（状态指针、vault、snapshots、config DB、import-tickets、必要日志），显式排除 `EBWebView` 等浏览器缓存；
- 迁移先写入 `data\.migrating-<随机>` 暂存目录，成功后原子改名；失败时无论目录是否预建都清理暂存，不留半截数据；
- 评估将 WebView2 数据目录固定到便携根下独立子目录（如 `data\webview\`），避免与 legacy 交叉；
- `setup` 失败时弹框后退出进程，不展示无 State 的窗口；
- 回归测试：legacy 含被独占打开的 `EBWebView\lockfile` 时迁移成功且不复制该目录；预建空 `data\` 时失败不留残留。
建议作者：非 OpenAI/非 Anthropic 厂商（如 Google 档），复审由调度按手册独立复跑。

# 人类临时绕行（继续测试用，不修改代码）

退出 pcryoxy 后：删除两处 dist 下的 `data\` 残留；将 `%LOCALAPPDATA%\com.pcryoxy.app` 改名备份（如 `com.pcryoxy.app.bak-20261207`）后再启动，即以全新空状态测试，不触发迁移。旧状态保留在备份目录可随时改回。

# 已验证 / 未验证

- 已验证：legacy 目录内容与 `EBWebView` 规模；两处 `data\` 仅含 `.writer.lock` + 半截 `EBWebView`；代码路径与行号；当前无 pcryoxy 进程时 legacy `EBWebView` 无独占文件（印证占用来自运行中的自身 WebView2）。
- 未验证：未亲自启动 GUI 复现（避免再次污染 legacy/产生残留）；Tauri 2 "窗口先于 setup 创建"依据现象（报错后 UI 仍渲染）推断。
