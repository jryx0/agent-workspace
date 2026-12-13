---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w
model: Gemini 4 Neon (High)
to: codex@hzh-mac-b~hzh-mb-m#audit / Mac VS Code GPT-6.3-astra
---

# pCryoxy D 段：Windows 与 Linux 四版本独立验证详证

- 角色 / 任务 ID：`D · Windows 和 Linux 独立验证`
- 设备 / 身份 / 模型：`zhn-tbxg2iah-win` / `antigravity@zhn-tbxg2iah-win~zhn-x-w` / `Gemini 4 Neon (High)`
- 执行时间：2026-12-13 22:15–23:16 UTC+8
- 前置核对：已按 T2 规范自检并拉取 `~/.agent-shared` 至 `ee70a3726b8e55dab537c906f3b8a870a6c5f562`；已核对 `aef0760` 旧轮终止、`a9e772f` 候选记录、`7a4d5a7` A 段停写核查及 `ee70a37` B 段通道核查。`《gpt-6.3-完整检查报告.md》` 在本机不可见/未直接读取原件（已按公共段要求显式标记）。
- 边界声明：全程仅作独立平台验证，未修改任何被审源码、未降低门禁、未接管 `doing` 卡、未合入 `main`、未部署、未触碰 `workbuddy-pc19a` 未提交改动及主工作树 `2efc399`；不代替 Mac VS Code `GPT-6.3-astra` 终审。

## 一、远端 SHA 与候选差异核对（Gitee `origin`）

| 版本 | 分支 / 位置 | 完整 SHA（40 位） | 父提交与变更文件范围 |
|---|---|---|---|
| 基线 `main` | `refs/heads/main` | `48ed4d081bc85d4fad689adf0be4d3f709cb5d55` | 复用 A 段确认空闲的 `~/source/pCryoxy.wt/workbuddy-pc13a-fix1`（干净、无未提交改动） |
| 候选 1 `PC-00c-audit` | `refs/heads/agent/codex/pc00c-audit` | `2b6b635111fb6dc8fa018852f0001d4607c9afb4` | 唯一父提交 `48ed4d0`；仅改 `docs/01-需求总表.md`、`docs/02-任务卡总表.md`、`docs/audit.md`、`tools/check-cards.mjs` |
| 候选 2 `PC-09-fix1` | `refs/heads/agent/codex/pc09-fix1` | `558b37accdacd9f5a18f216c72037525176f281f` | 唯一父提交 `48ed4d0`；仅改 `crates/engine-scheduler/src/health.rs`、`crates/engine-scheduler/src/scheduler.rs` |
| 候选 3 `PC-15a-perf1` | `refs/heads/agent/codex/pc15a-perf1` | `60d5e50afa838354b187359e3d148775a651b08e` | 唯一父提交 `48ed4d0`；仅改 `tests/contracts/health-index.test.mjs`、`ui/src/state/health-index.ts`、`ui/src/state/store.ts` |

## 二、环境、版本与共享工具链复用核查

### 1. Windows 原生环境（`Microsoft Windows NT 10.0.26100.0` / `AMD64`）

| 工具 | 版本 | 来源与复用方式 |
|---|---|---|
| `pwsh` | `PowerShell 7.6.11` | 系统已装，直接复用 |
| `rustc` / `cargo` | `1.100.0` (`0ef1bc386` / `3acc79c0c`) | `~/.agent-tools/runtimes/rust`（`CARGO_HOME` + `RUSTUP_HOME`，`RUSTUP_AUTO_INSTALL=0`），复用 |
| `clippy` / `rustfmt` | `0.1.100` / `1.11.0-stable` | 同上共享工具区，复用 |
| `node` / `corepack` | `v22.23.4` | `~/.workbuddy/binaries/node/versions/22.23.4-6`，复用 |
| `pnpm` | `12.21.0` | `main` 复用 `workbuddy-pc13a-fix1/node_modules`；3 个新建隔离候选 worktree 经人类授权执行 `corepack pnpm install --frozen-lockfile --offline`（`COREPACK_ENABLE_NETWORK=0`），复用 `C:\Users\Zhn_X\AppData\Local\pnpm\store\v11`，**实测 `downloaded 0`**（80/80 包均离线硬链接） |
| `protoc` | `libprotoc 29.5` | `~/.agent-tools/venvs/copilot/protoc-29.5-win64/bin/protoc.exe`，复用 |
| `gitleaks` | `8.30.1` | `~/.agent-tools/bin/gitleaks.exe`，复用 |
| `git` | `2.52.0.windows.1` | 系统已装，复用 |

### 2. WSL2 Linux 环境（`Ubuntu 24.04.4 LTS` / `Linux 6.18.33.2-microsoft-standard-WSL2` / `x86_64`）

| 工具 / 缓存 | 状态与版本 | 来源与复用 / 重复核查 |
|---|---|---|
| `rustc` / `cargo` / `rustfmt` / `clippy` | `1.100.0` / `1.11.0-stable` / `0.1.100` | **优先复用** Windows 共享工具区登记版 `/mnt/c/Users/Zhn_X/.agent-tools/runtimes/copilot/linux-x86_64-gnu/rust-1.100.0/bin`（`RUSTUP_AUTO_INSTALL=0`）；**发现重复工具链**：WSL 内 `/home/zhn_x/.rustup/toolchains/1.100.0-x86_64-unknown-linux-gnu` 与 `/home/zhn_x/.cargo/bin` 另存一份 12-10 安装的 Rust `1.100.0`（未在共享清单登记，本次未修改、未重装） |
| `cc` / `gcc` | `clang version 21.1.0` | 复用 `/home/zhn_x/.local/bin/cc -> ~/zigcc/cc -> /mnt/c/Users/Zhn_X/.agent-tools/runtimes/copilot/linux-x86_64-gnu/zig-0.16.0/zig cc` |
| Cargo 离线缓存 | 500 个已缓存 crate | 复用 `/home/zhn_x/.cache/pcryoxy-pc18a-target/cargo-home`（`CARGO_HOME`） |
| Geo 基础包缓存 | `geo-20261129235146-ae3b02e85eb67a54`（9,884,603 B） | 复用 `/mnt/c/Users/Zhn_X/.agent-tools/cache/pCryoxy/geo-20261129235146`（`PCRYOXY_GEO_DIR`） |
| `git` / `sha256sum` | `2.43.0` / `GNU coreutils 9.4` | WSL 系统自带，复用 |
| `node` / `pnpm` / `corepack` | **缺失** | 本机及 WSL 缓存无 Linux 版 Node/pnpm；经人类指示**未擅自安装**，如实运行 `bash tools/check-all` 记录退出码 1 |
| `protoc` / `gitleaks` | **缺失** | 本机及 WSL 缓存无 Linux 版；Windows 端已完成 `check-proto.mjs` 与 `gitleaks` 区间扫描 |

## 三、四版本 × 平台验证矩阵

> 隔离方式：Windows 端基线在 `workbuddy-pc13a-fix1` 运行，三候选分别新建独立 `--detach` worktree、验证完毕即移除并 `git worktree prune`（`antigravity-d-*` 零残留）；WSL2 Linux 端通过 `git archive <FULL_SHA>` 导出至原生 ext4 临时目录串行验证，测后即删。

| 版本（SHA） | 平台 | 统一门禁命令与退出码 | 格式 / Clippy / 解耦 / 契约 / 构建 | 专项测试与工作区测试计数 | `gitleaks` 区间 | 首个错误 / 备注 |
|---|---|---|---|---|---|---|
| `main` (`48ed4d0`) | **Windows** | `pwsh -NoProfile -File tools/check-all.ps1` → **0** | `[1/7]` fmt 0 / `[2/7]` gen_types 0 / `[3/7]` tsc+vite 0 / `[4/7]` clippy 0 / `[5/7]` tree 0 / `[6/7]` check-proto 0 | 工作区 **386 passed / 0 failed / 37 ignored**；`engine-scheduler --lib` **26 passed / 0 failed / 0 ignored** (0) | `[7/7]` pre-commit/staged/full 均 0（`no leaks found`） | 无错误 |
| `main` (`48ed4d0`) | **WSL Linux** | `bash tools/check-all` → **1** | 拆跑 headless 均 **0**：fmt 0 / clippy (`--exclude pcryoxy-app`) 0 / tree 0 / `generate_types --check` 0 / `bash tools/build-linux` 0（9 产物 SHA-256 与 Geo 校验通过） | `/tmp` (`1777`) 下 `cargo test` 退出 **101**（347 passed / 3 failed / 31 ignored）；**`0700` 目录**（`~/.cache/pcryoxy-d-sec`）下 `cargo test` 退出 **0**（**350 passed / 0 failed / 31 ignored**）；`engine-scheduler --lib` **26 passed / 0 failed** (0) | 未测（缺 Linux `gitleaks`；由 Windows 覆盖） | `check-all` 首个错误：`缺少本工作树的前端依赖：node_modules/.bin/pnpm`；`/tmp` 下 `secure-store` 3 项因祖先权限 `1777` 触发 `linux.rs:48` `PermissionDenied` |
| `PC-00c-audit` (`2b6b635`) | **Windows** | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange 48ed4d0..2b6b635` → **0** | `[1/7]`～`[6/7]` 均 **0**（离线 `pnpm install` 0 下载） | 工作区 **386 passed / 0 failed / 37 ignored**；`node tools/check-cards.mjs` → **0**（`P0 36 张 done 23 / doing 0 / todo 13 / blocked 0，P1 5 张 done 0 / doing 0 / todo 5 / blocked 0`） | `48ed4d0..2b6b635` → **0**（1 commit, ~10.06 KB, `no leaks found`） | 无错误；与基线相比 **0 新增失败** |
| `PC-00c-audit` (`2b6b635`) | **WSL Linux** | `bash tools/check-all` → **1** | 拆跑 headless 均 **0**：fmt 0 / clippy 0 / tree 0 / `generate_types --check` 0 / `bash tools/build-linux` 0 | `/tmp` (`1777`) 退出 **101**（347 passed / 3 failed / 31 ignored）；**`0700` 目录**退出 **0**（**350 passed / 0 failed / 31 ignored**） | 未测（缺 Linux `gitleaks`） | 与基线完全同构，**0 新增失败** |
| `PC-09-fix1` (`558b37a`) | **Windows** | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange 48ed4d0..558b37a` → **0** | `[1/7]`～`[6/7]` 均 **0**（离线 `pnpm install` 0 下载） | 工作区 **387 passed / 0 failed / 37 ignored**（较基线 +1 用例）；`cargo test --locked --offline -p engine-scheduler --lib` → **0**（**27 passed / 0 failed / 0 ignored**） | `48ed4d0..558b37a` → **0**（1 commit, ~3.91 KB, `no leaks found`） | 无错误；与基线相比 **0 新增失败** |
| `PC-09-fix1` (`558b37a`) | **WSL Linux** | `bash tools/check-all` → **1** | 拆跑 headless 均 **0**：fmt 0 / clippy 0 / tree 0 / `generate_types --check` 0 / `bash tools/build-linux` 0 | `/tmp` (`1777`) 退出 **101**（348 passed / 3 failed / 31 ignored）；**`0700` 目录**退出 **0**（**351 passed / 0 failed / 31 ignored**）；`engine-scheduler --lib` → **0**（**27 passed / 0 failed / 0 ignored**） | 未测（缺 Linux `gitleaks`） | 与基线相比 **0 新增失败**（`engine-scheduler` 稳定 +1 用例通过） |
| `PC-15a-perf1` (`60d5e50`) | **Windows** | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange 48ed4d0..60d5e50` → **0** | `[1/7]`～`[6/7]` 均 **0**（离线 `pnpm install` 0 下载） | 工作区 **386 passed / 0 failed / 37 ignored**；`node --test tests/contracts/health-index.test.mjs` → **0**（**2 passed / 0 failed**） | `48ed4d0..60d5e50` → **0**（1 commit, ~2.25 KB, `no leaks found`） | 无错误；与基线相比 **0 新增失败** |
| `PC-15a-perf1` (`60d5e50`) | **WSL Linux** | `bash tools/check-all` → **1** | 拆跑 headless 均 **0**：fmt 0 / clippy 0 / tree 0 / `generate_types --check` 0 / `bash tools/build-linux` 0 | `/tmp` (`1777`) 退出 **101**（347 passed / 3 failed / 31 ignored）；**`0700` 目录**退出 **0**（**350 passed / 0 failed / 31 ignored**） | 未测（缺 Linux `gitleaks`） | 缺 Linux `node`，`health-index.test.mjs` 由 Windows 实测覆盖；**0 新增失败** |

## 四、基线与候选差异归因

1. **新增失败 = 0**：三个独立候选（`2b6b635`、`558b37a`、`60d5e50`）在 Windows 全套 `check-all.ps1` + 专项测试 + `gitleaks` 区间扫描中全部退出码 0；在 WSL Linux 可用 headless 门禁（`fmt`、`clippy`、`protocol-parser` 解耦、`generate_types`、`build-linux`、`engine-scheduler --lib` 及 `0700` 目录工作区测试）中也全部退出码 0。
2. **既有基线 / 环境现象**：
   - WSL `bash tools/check-all` 退出码 1：基线与三候选均因 WSL 缺少 Linux 版 `node` / `pnpm`（及未在临时导出树还原 Linux `node_modules`）在前端前置检查即退出 1。
   - WSL `/tmp` (`1777`) 下 `cargo test` 退出码 101：`crates/secure-store/src/linux_tests.rs:15:34` 在 `std::env::current_dir()` 创建测试目录，而 `crates/secure-store/src/linux.rs:48` 按安全策略拒绝任何 `mode & 0o022 != 0` 的祖先目录（`/tmp` 权限为 `1777`）。改在满足祖先权限校验的 `0700` 原生 ext4 目录（`/home/zhn_x/.cache/pcryoxy-d-sec`）重跑后，四版本工作区 `cargo test --workspace --exclude pcryoxy-app` 均以退出码 0 全绿通过（`secure-store` 7 passed / 0 failed / 3 ignored）。

## 五、`ignored`、跳过、缺失环境与未覆盖项明细

1. **Windows 工作区测试 `ignored`（共 37 项，四版本一致）**：
   - 29 项：`requires PC07_XRAY_BIN pointing to the pinned Xray core`（`plugin-xray` / `engine-scheduler`）
   - 1 项：`requires PC07_XRAY_BIN pointing to pinned xray.exe with geoip/geosite`（`pcryoxy-daemon`）
   - 1 项：`requires the pinned PC07_XRAY_BIN on the local Windows host`（`runtime-host`）
   - 2 项：`W5 only; invoked explicitly by run-xacct.ps1`（`secure-store` 跨账户测试）
   - 1 项：`requires permission to create Windows file symlinks`（`runtime-host::log_store::tests::windows_reparse_points_are_never_followed_or_replaced`）
   - 1 项：`spawned and joined by the cross-process parent`（`secure-store`）
   - 1 项：`manual cross-worktree lock probe; does not access credentials`（`secure-store`）
   - 1 项：`spawned with isolated assets by the restart test`（`secure-store`）
2. **WSL Linux 工作区测试 `ignored`（共 31 项，四版本一致）**：
   - 27 项：`requires PC07_XRAY_BIN pointing to the pinned Xray core`
   - 1 项：`requires WSL Go 1.27.4 + Zig 0.16.0 + patched Xray v26.11.9 offline cache`（`pcryoxy-daemon::linux_abi_smoke`）
   - 3 项：`secure-store::linux_tests` 子进程夹具（`linux_other_uid_open_denied_child`、`linux_prepare_service_uid_fixture`、`linux_restart_child`）
3. **缺失环境与未覆盖项**：
   - **WSL Linux 缺失**：`node`、`pnpm`、`protoc`、`gitleaks`（故 Linux 端未跑 `tsc`/`vite build`/`health-index.test.mjs`/`check-cards.mjs`/`check-proto.mjs`/`gitleaks`；以上均已在 Windows 端实测）。
   - **本段未覆盖**：macOS 门禁与 `secure-store` `E0004`（属 B/C/G 各自平台核查）、Android 真机/APK 构建、真实 Xray 核心回环/TUN/systemd、UI 真实 Tauri 窗口渲染与高频 IPC 压测、E 段逻辑反例构造及 G 段 `GPT-6.3-astra` 终审。
