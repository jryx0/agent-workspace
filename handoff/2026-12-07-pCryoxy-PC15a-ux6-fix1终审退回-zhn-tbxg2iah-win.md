---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
model: Anthropic Claude
date: 2026-12-07
---

# PC-15a-ux6-fix1 终审：退回返修

被审 `587f727`（基座 `4f0e3d3`）；作者 Google（云端 gemini 产出 + 本机 antigravity 接力），终审 Anthropic。门禁与迁移机制通过，但打包实跑合成 legacy 首启失败。见 [独立详证](notes/2026-12-07-pCryoxy-PC15a-ux6-fix1终审独立详证-zhn-tbxg2iah-win.md)。

## B1（阻断）：迁移后的 vault 不满足 secure-store ACL，首启 `vault-open` 退出且持久

`secure-store/src/windows.rs:388-458` `check_acl` 要求 vault 目录与文件：属主=当前用户、DACL 受保护、**恰 1 条** ACE（用户，`FILE_ALL_ACCESS`，`AceFlags==0`）。`portable.rs` `copy_allowlisted_state` 用 `create_protected_dir` 建 `vault\`（实测 `D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;<user>)`），`fs::copy` 的文件继承该 DACL → `Windows::open` PermissionDenied。

打包 exe 实跑（USERPROFILE 重定向到合成 profile，legacy 为真实首启产生的状态，vault 设为真实 owner-only ACL，`EBWebView\lockfile` 以 share none 独占）：无 `data\`、预建空 `data\`、残留 `EBWebView` 三场景均迁移成功，但首启弹框 `runtime initialization: vault-open`，无主窗/WebView；**第二次启动同样失败**（状态已落位，不再迁移，用户卡死）。反证：仅把迁移后的 `vault` 目录与文件改为 `D:PAI(A;;FA;;;<user>)`，同一包即正常出现 `Tauri Window|pCryoxy` 并创建 `data\webview\EBWebView`。基座 `copy_tree_without_pointer` 同样 `create_protected_dir`+`fs::copy`，原被 os error 32 掩盖，本卡使其可达并持久化。

要求：
1. `vault\` 及其文件按 secure-store 同一安全描述符创建（属主用户、受保护、单条不可继承 `FILE_ALL_ACCESS`），不得用 `create_protected_dir`+`fs::copy`；若需从 secure-store/runtime-host 导出助手或改 `Cargo.toml`，先申请。
2. 落实验收 2"校验后落位"：暂存区内校验 vault ACL（及 key-id 可读）合规后再 promote，不合规清理暂存且不落位。
3. 回归：legacy vault 以 owner-only ACL 建立 → 迁移 → 断言目标 vault 目录/文件 DACL 形状；首选再用 `open_windows`/secure-store 端到端重开（凭据须自清理）；变异回退到 `create_protected_dir` 必须失败。
4. 验收 6 必须实跑：`SHGetKnownFolderPath` 展开进程环境 `%USERPROFILE%`，**改 USERPROFILE**（仅改 LOCALAPPDATA 无效）即可合成 legacy；无/预建 `data\` 两次首启须出主窗，且第二次启动也成功；用后删除自建 `pCryoxy/v1/<key-id hex>/master` 凭据。

## 非阻断（返修时一并处理）

N1 `tauri.conf.json` 丢失末尾换行；N2 详证中 lib.rs SHA-256 为 79 位畸形值；N3 提交署名为仓内 `zhn-copilot` 且无 `Agent: antigravity` trailer；N4 `lib.rs` client 模式注释"client-scoped subdirectory or data/webview"与实现不符；N5"存活 5s"不能证明成功（错误弹框同样存活），应以窗口类/标题与 `data\webview` 为证。

## 已独立验证

5 文件白名单、无依赖/DTO/Proto/生成物改动；`pcryoxy-app` 22/22；变异（`EBWebView` 回白名单、删暂存清理）各使对应回归 FAILED；`check-all.ps1` 7/7 exit 0，区间 `4f0e3d3..587f727` Gitleaks 1 提交 0 泄漏；UTF-8 无 BOM、CR 0；`build-windows.ps1` exit 0。打包：全新首启出主窗、WebView 落 `data\webview`、伪 `%LOCALAPPDATA%\com.pcryoxy.app` 未创建（验收 3 通过）；`data` 为普通文件时弹框持续 ≥20s，关闭后 exit 1、无主窗（验收 4 通过）。

## 状态

PC-15a-ux6-fix1 保持 doing（作者返修）；未改作者源码，未合入、未结卡，`origin/main` 仍 `4f0e3d3`。人类真实 legacy 仅读未写；测试凭据已删除。
