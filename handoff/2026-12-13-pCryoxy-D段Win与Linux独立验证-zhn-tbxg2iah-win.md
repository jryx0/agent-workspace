---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w
model: Gemini 4 Neon (High)
to: codex@hzh-mac-b~hzh-mb-m#audit / Mac VS Code GPT-6.3-astra
---

# pCryoxy D 段：Windows 与 Linux 独立验证回执

- 角色 / 任务 ID：`D · Windows 和 Linux 独立验证` | 设备 / 模型：`zhn-tbxg2iah-win` / `Gemini 4 Neon (High)` | 时间：2026-12-13 23:16 UTC+8
- 输入核对：已按 T2 自检并拉取共享仓至 `ee70a37`；四目标 SHA 与 Gitee `origin` 一致；`《gpt-6.3-完整检查报告.md》` 在本机不可见已标记。
- 边界声明：仅做独立平台验证，未改源码、未降门禁、未合入/部署、未接管 `doing` 卡、不代替 `GPT-6.3-astra` 终审。详细命令、计数与工具链核查见 [详证](notes/2026-12-13-pCryoxy-D段Win与Linux独立验证详证-zhn-tbxg2iah-win.md)。

## 一、四版本 × 平台验证矩阵

| 版本（完整 SHA） | Windows 原生（`tools/check-all.ps1` + 专项 + `gitleaks`） | WSL2 Ubuntu-24.04 Linux（`tools/check-all` + headless 拆跑） |
|---|---|---|
| `main` (`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`) | **EXIT 0**：fmt/gen_types/tsc+vite/clippy/tree/check-proto/gitleaks 全 0；测试 **386 pass / 0 fail / 37 ign**；`engine-scheduler --lib` **26 pass** (0) | `check-all` **EXIT 1**（缺 Linux `node`/`pnpm`）。headless 拆跑全 **0**：fmt/clippy/tree/gen_types/`build-linux` (0)；`cargo test` 在 `/tmp`(`1777`) 退出 101（`secure-store` `linux.rs:48` 拒绝 `1777` 祖先），在 **`0700` 目录**退出 **0**（**350 pass / 0 fail / 31 ign**）；`engine-scheduler --lib` **26 pass** (0) |
| `PC-00c-audit` (`2b6b635111fb6dc8fa018852f0001d4607c9afb4`) | **EXIT 0**：授权离线 `pnpm install` 0 下载；`check-all.ps1` 0（**386 pass / 0 fail / 37 ign**）；`check-cards.mjs` **0**（P0 36: done 23/todo 13；P1 5: todo 5）；`gitleaks 48ed4d0..2b6b635` **0** | `check-all` **EXIT 1**（缺前端）。headless 拆跑全 **0**（含 `build-linux`）；`0700` 目录 `cargo test` **EXIT 0**（**350 pass / 0 fail / 31 ign**） |
| `PC-09-fix1` (`558b37accdacd9f5a18f216c72037525176f281f`) | **EXIT 0**：授权离线 `pnpm install` 0 下载；`check-all.ps1` 0（**387 pass / 0 fail / 37 ign**）；`engine-scheduler --lib` **27 pass** (0)；`gitleaks 48ed4d0..558b37a` **0** | `check-all` **EXIT 1**（缺前端）。headless 拆跑全 **0**（含 `build-linux`）；`0700` 目录 `cargo test` **EXIT 0**（**351 pass / 0 fail / 31 ign**）；`engine-scheduler --lib` **27 pass** (0) |
| `PC-15a-perf1` (`60d5e50afa838354b187359e3d148775a651b08e`) | **EXIT 0**：授权离线 `pnpm install` 0 下载；`check-all.ps1` 0（**386 pass / 0 fail / 37 ign**）；`health-index.test.mjs` **2/2 pass** (0)；`gitleaks 48ed4d0..60d5e50` **0** | `check-all` **EXIT 1**（缺前端）。headless 拆跑全 **0**（含 `build-linux`）；`0700` 目录 `cargo test` **EXIT 0**（**350 pass / 0 fail / 31 ign**） |

## 二、差异归因、共享工具链核查与未覆盖项

- **新增失败 = 0**：三候选在 Windows 全门禁及 WSL Linux headless 门禁均未引入任何新失败；WSL `check-all` 退出 1 与 `/tmp` 下 `secure-store` `PermissionDenied` 均属基线/环境条件。
- **工具链复用与发现**：Windows 全量复用共享工具链与离线 `pnpm` store（0 下载）；WSL 复用共享区 Linux Rust `1.100.0`、`zig cc` 包装、500 crate 离线缓存与 Geo 缓存，但核查发现 WSL `~/.rustup`+`~/.cargo` 存在未登记的重复 Rust `1.100.0` 副本，且 WSL 缺 Linux 版 `node`/`pnpm`/`protoc`/`gitleaks`（未擅自安装）。
- **ignored / 未覆盖**：Windows 37 项 `ignored`（含 31 项 `PC07_XRAY_BIN`、2 项 W5、1 项 symlink 等）、WSL 31 项 `ignored`（含 27 项 `PC07_XRAY_BIN`、1 项 `linux_abi_smoke`、3 项 `secure-store` 子进程）；未测 Mac `E0004`、Android 真机、UI 渲染/IPC 及 `GPT-6.3-astra` 终审。
- **下一责任人**：`codex@hzh-mac-b~hzh-mb-m#audit` 汇总并转 `Mac VS Code GPT-6.3-astra` 按 G 段独立终审。
