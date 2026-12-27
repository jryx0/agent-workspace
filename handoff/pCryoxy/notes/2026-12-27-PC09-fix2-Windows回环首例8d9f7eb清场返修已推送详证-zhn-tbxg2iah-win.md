---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · 8d9f7eb 清场判定返修已推送详证

2026-12-27 22:23 UTC+8。接 G 独立复审 `2e7ec3e`（[2026-12-27-G复审08超时误判与09清场边界-hzh-mac-b.md](2026-12-27-G复审08超时误判与09清场边界-hzh-mac-b.md)），依所有者既有单文件写权与认领范围内直接提交推送授权，从 `8d9f7eb` 仅修改 `crates/daemon-server/src/service.rs` 的 Windows 测试模块完成清场判定返修，并快进推送至 Gitee `agent/antigravity/pc09-fix2`（不推 GitHub）。未执行该 `#[ignore]` 首例、未执行 `xray.exe`、未触碰凭据或旧现场。

## 1. 提交与只读组合核对

- **交付分支与远端**：Gitee `origin` `refs/heads/agent/antigravity/pc09-fix2`（`git ls-remote` 回读 = `46c41ccc44eb866227667f4d7e4c8d0971987c5c`）
- **新提交 SHA**：`46c41ccc44eb866227667f4d7e4c8d0971987c5c`
- **唯一父 SHA**：`8d9f7eb640dca28de119a4df5e1b72fe6fc0ebba`（祖父 `e7138ec15d4d8a80ab3ede3b884d2d383af2b9d7`，基线 `6faed6cdec5397b9931e1971d38d757ac4738ece`）
- **新提交树**：`ee1207ebc0d94dd0eb1a214d9e2c5a7e564a15ed`
- **Gitee `main`**：`d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- **只读组合树**：`a170b297fbe357d4eb939341628a17a11f821526`（`git merge-tree --write-tree`，`git diff --check` 退出 0）
- **唯一修改文件**：`crates/daemon-server/src/service.rs`（SHA-256 `d7cad37a576ef65b76f7ecf7514b8681d31742cd6b2401f020aa1d4367e0dc18`，共 3510 行；对 `8d9f7eb` `+986/-121`；对 `6faed6c` `+2751/-0`；0 新增 `unsafe`；`mod windows_loopback_first_case` 内 `.exists()` 调用数 = 0）

## 2. 逐项修订与关键行号

纯决策逻辑集中于连续无 OS API 区块（L1796–2048），供 Windows 回环首例（L3111）与纯内存矩阵测试（L2632）共用，便于 G 独立摘录复核：

1. **显式三态存在探测与四态根所有权（L1796–1827, L2050–2056）**：
   - `PathPresence`（`Absent` / `Present` / `Unreadable`）+ `probe_path_presence` 基于 `fs::symlink_metadata` 区分不存在、存在与查询出错，彻底移除 `Path::exists()`。
   - `RootOwnershipState` 区分 `NeverCreated`、`ExclusiveOwnedNoKey`、`InitAttemptedUnverified`、`KeyIdRecorded([u8; 16])`。
   - 首例入口（L3161–3210）先探根为 `Absent`；`WriterGuard::acquire` 前置 `InitAttemptedUnverified`、成功后转 `ExclusiveOwnedNoKey`；`open_headless` 前再置 `InitAttemptedUnverified`；仅当 `read_verified_key_id` 校验 16 字节成功后方转 `KeyIdRecorded(key_id)`。
2. **关闭后命名管道不确定性分类（L1828–1870, L2058–2089）**：
   - `probe_post_shutdown_ipc` 通过 `ClientOptions::new().security_qos_flags(SECURITY_IDENTIFICATION).open(&endpoint)`（2 秒 `spawn_blocking` 限时）探测关闭后端点，并在闭包内丢弃/分类。
   - `classify_named_pipe_open_error` + `evaluate_ipc_shutdown_probe` 仅将 Win32 `Some(2)`（`ERROR_FILE_NOT_FOUND`）判为 `PipeConfirmedAbsent`；`PipeStillOpen`、`Some(231)`（`PipeBusy`）、`Some(5)`（拒绝访问）、其他 OS 错误、无 Win32 错误码的 `NotFound`、`ClientCreateFailed` 与 `TimedOut` 一律判为不确定并阻止清场。
3. **非短路 8 门与清场动作（L1872–2048, L2091–2135, L3272–3465）**：
   - `TeardownGates` 要求 `daemon_exit_confirmed`、`ipc_probe_confirmed_absent`、`writer_reacquired`、`final_pointer_verified` 与四路 `fwd1/fwd2/http/stub` 收取全部为真；`DaemonShutdownReport` 在 `daemon_join_res` 成功后独立执行三项关闭后核验而不互相短路；`setup_res` 失败时 `started = false` 且 `setup_res` 原败优先断言。
   - `evaluate_cleanup_decision` 仅在八门全过且处于 `NeverCreated`+`Absent` 时返回 `NoOpNeverCreated`，或 `KeyIdRecorded(id)`+`root/vault` 均为 `Present`+复核匹配+`PC09_ALLOW_FIXTURE_CRED_CLEANUP=1` 时返回 `DeleteVerifiedCredAndRoot(id)`；其余 `ExclusiveOwnedNoKey`、`InitAttemptedUnverified` 及任何缺项/不符/不可读均返回 `Preserve(...)` 并保留现场。
   - `VlessStubChild::start`（L1490–1596）在派生后即封装并返回 `(Option<Self>, Result<(), String>)`，避免写配置/等端口失败在 `start` 内丢弃句柄并掩盖后续 `reap_stub` 超时。
4. **纯内存对照矩阵（L2632–3109）**：
   - 新增默认运行测试 `windows_cleanup_and_ipc_decision_matrix_in_memory`，通过 `run_cleanup_with_ops` 布尔哨兵（`cred_deleted` / `root_removed`）与 `classify_named_pipe_open_error` 覆盖：
     - `NeverCreated`：`Absent`、`Present`、`Unreadable`、门未过（均不删）。
     - `ExclusiveOwnedNoKey`：4 种存在组合（均 `Preserve`、不删）。
     - `InitAttemptedUnverified`：`(Present, Absent)`（`2e7ec3e` 首例反例）、`(Present, Unreadable)`（`exists()` 假阴性反例）、`(Present, Present)`、`(Unreadable, Absent)`、`(Absent, Absent)`（全部 `Preserve`、不误报 `root_never_created`）。
     - `KeyIdRecorded`：匹配且授权（唯一删除路径）、未授权、错 ID、`Mismatch`、`MissingOrUnreadable`、`NotChecked`、根/vault 缺失或不可读、删凭据失败、删后仍存在或不可读。
     - `TeardownGates` 8 个布尔位逐一取反拦截。
     - IPC 关闭探测全部 6 种分类及向清场门联动拦截。

## 3. 锁定离线静态检查回执（未运行测试）

工作目录 `~/source/pCryoxy.wt/antigravity-pc09-fix2`，环境变量 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`：

| 检查项 | 命令 | 退出码 |
|---|---|---|
| 单文件格式化校验 | `rustfmt --edition 2024 --check crates/daemon-server/src/service.rs` | `0` |
| 包级格式化校验 | `cargo fmt -p pcryoxy-daemon -- --check` | `0` |
| Windows 静态检查 | `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc` | `0` |
| Linux 静态检查 | `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu` | `0` |
| Windows 严格 Clippy | `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc -- -D warnings` | `0` |
| Linux 严格 Clippy | `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings` | `0` |
| 差异空白与单文件检查 | `git status --porcelain`（仅 `service.rs`）+ `git diff --check` | `0` |
| 文件密文扫描 | `gitleaks.exe dir --no-banner crates/daemon-server/src/service.rs` | `0` |
| 区间密文扫描 | `gitleaks.exe git --no-banner`（`8d9f7eb..HEAD` 与 `6faed6c..HEAD`） | `0` |
| 组合树空白检查 | `git diff --check d352ca2... a170b29...` | `0` |

## 4. 未执行项与既有边界声明

- **未执行项**：未执行 `cargo test`（含 `windows_cleanup_and_ipc_decision_matrix_in_memory` 与 `#[ignore]` 首例）、未启动 `xray.exe` 或守护进程、未触碰凭据/HKCU/旧现场、未安装依赖、未合入、结卡或部署。
- **既有边界**：Linux 写锁 P1 与 Windows `154` 过/`2` 忽略沿用；统一门禁仍缺本地工作树前端依赖，宿主工具未核；`H` 未交还、`B2` 仍为草案、`06` 冻结；`windows_cleanup_and_ipc_decision_matrix_in_memory` 及真实 `#[ignore]` 首例待 `#g-review` 静审后交 `#pc09-win-verify` 另批运行，生产矩阵与更新重放保留待验。
