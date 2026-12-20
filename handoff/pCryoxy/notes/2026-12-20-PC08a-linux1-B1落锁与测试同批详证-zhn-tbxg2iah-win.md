---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Carbon (High)
---

# 08 · PC-08a-linux1 B1 两文件落锁与测试同批详证

依据 [G 复审 `0e7808c`](../2026-12-20-G复审08双会签与09重试七例-hzh-mac-b.md) 第 1–6 条及所有者 2026-12-20 08:33 UTC+8 显式批准（`批准`），在核对主干（Gitee `d352ca2`、GitHub `48ed4d0`）、既有认领与基线 `c7e39d1` 后，于原分支 `agent/antigravity/pc08a-linux1` 完成两文件同批提交。

## 1. 交付对象与文件摘要

- **分支与提交**：`agent/antigravity/pc08a-linux1` @ `1a5c422fe6392a52bb2c257397b185849b08c9cf`
- **父提交 / 树**：父 `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d` / 树 `30ceb8aee9780ac7a7b12d461067a36ed2d90a73`
- **双远端核验**：`origin`（Gitee）与 `github` `git ls-remote` 均为 `1a5c422fe6392a52bb2c257397b185849b08c9cf`
- **改动清单（严格两文件，`+71/-3`）**：
  - `contracts/core-lock.json`：Git blob `aa153d5b7a22cdf1d07b09750d5bb19bd02f8c52`，SHA-256 `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6`（`+7/-1`）
  - `crates/core-updater/src/core_version/tests.rs`：Git blob `187d6178dc41f738e34eab84f6ea1400e1d00985`，SHA-256 `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23`（`+64/-2`）
- **未改动确认**：`crates/plugin-xray/*`、`crates/core-updater/src/core_version.rs`（生产逻辑）、`Cargo.toml`、`Cargo.lock`、`contracts/core-lock.json` 其他资产及 `abi: "unknown"`、`#[ignore]` 均未改动；`PC07_XRAY_BIN` 全程未设置；未解包或执行真实核心；未安装未授权前端依赖。

## 2. 对齐 `0e7808c` 裁定明细

1. **禁止仅改锁 & 独立无钉负例**：在 `crates/core-updater/src/core_version/tests.rs` 的 `real_core_lock_baseline_matches_supervisor_and_enforces_target_pins` 中保留局部合法、无 `executable` 字段的最小 `unpinned_linux_json` 夹具，经 `CoreLock::from_json` 与 `to_candidate` 仍断言返回 `ErrorCode::IncompatibleVersion` / `RejectionReason::MissingExecutablePin`。
2. **真实锁三字段独立期望断言**：对真实锁 `CoreLock::pinned_stable()` 的 `("linux", "x86_64", "unknown")` 候选，使用独立字面量断言 `platform == TargetPlatform::Linux`、`architecture == "x86_64"`、`abi == "unknown"`、`executable_name == "xray"`、`executable_pin.size == 35_434_620`、`executable_pin.sha256 == "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"`。
3. **已知 ABI 且 libc 已验证宿主拒绝升级候选**：构造 `default_host(linux_target("x86_64-unknown-linux-gnu", true))`，先显式断言 `validate_host_profile(&linux_host).is_ok()`（确保跳过 L901–905 宿主前置校验），再调 `linux_cand.evaluate_admission(...)` 断言由 L1004–1011 拒绝为 `IncompatibleVersion` / `UnknownOrMismatchedAbi`；保留 Windows、Bridge 与 Android 原断言。
4. **插件边界**：`plugin-xray` 实测 `b1_gate_matches_the_lock_state_not_a_hardcoded_one` 通过（`pin_present == true` -> `PinnedUnverified`），全局 `capabilities()` 仍关闭 `BALANCER_OVERRIDE`。

## 3. 实测与交叉检查矩阵（均在最终提交树实跑，`RUSTUP_AUTO_INSTALL=0`，`PC07_XRAY_BIN` 未设）

| 平台 | 命令 | 退出码 | 结果（passed / failed / ignored） |
|---|---|---:|---|
| WSL Linux (`x86_64-unknown-linux-gnu`) | `cargo fmt --all -- --check` | 0 | 通过 |
| WSL Linux | `cargo test --locked --offline -p core-updater --lib core_version::tests::real_core_lock_baseline_matches_supervisor_and_enforces_target_pins -- --exact --nocapture` | 0 | `1 / 0 / 0`（48 filtered out） |
| WSL Linux | `cargo test --locked --offline -p core-updater --lib` | 0 | `49 / 0 / 0` |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --lib supervisor::tests::b1_gate_matches_the_lock_state_not_a_hardcoded_one -- --exact --nocapture` | 0 | `1 / 0 / 0`（115 filtered out） |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --lib` | 0 | `109 / 0 / 7` |
| WSL Linux | `cargo test --locked --offline -p plugin-xray --test linux_core` | 0 | `1 / 0 / 5` |
| WSL Linux | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 0 | 通过 |
| WSL 交叉 (`x86_64-pc-windows-msvc`) | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps --target x86_64-pc-windows-msvc -- -D warnings` | 0 | 通过 |
| WSL 交叉 (`aarch64-linux-android`) | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps --target aarch64-linux-android -- -D warnings` | 0 | 通过 |
| Windows 原生 (`x86_64-pc-windows-msvc`) | `cargo fmt --all -- --check` | 0 | 通过 |
| Windows 原生 | `cargo test --locked --offline -p core-updater --lib core_version::tests::real_core_lock_baseline_matches_supervisor_and_enforces_target_pins -- --exact --nocapture` | 0 | `1 / 0 / 0`（44 filtered out） |
| Windows 原生 | `cargo test --locked --offline -p core-updater --lib` | 0 | `45 / 0 / 0` |
| Windows 原生 | `cargo test --locked --offline -p plugin-xray --lib` | 0 | `73 / 0 / 6` |
| Windows 原生 | `cargo clippy --locked --offline -p core-updater -p plugin-xray --all-targets --all-features --no-deps -- -D warnings` | 0 | 通过 |
| Windows 原生 | `cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --check ui/src/api/generated.ts` | 0 | 零漂移 |
| Windows 原生 | `cargo tree -p protocol-parser -e normal --locked --offline` | 0 | 无 `secure-store` |
| Windows 原生 | `node tools/check-proto.mjs ...\protoc.exe` | 0 | 9 proto / 3 TS / 31 RPC 校验通过 |
| Windows 原生 | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange c7e39d1..HEAD` | 1 | 缺工作树 `node_modules\.bin\pnpm.cmd` 前置拒绝（未装依赖） |
| 卫生与安全 | `git diff --check c7e39d1`、`file`（JSON / UTF-8 LF）、`gitleaks`（`--pre-commit` / `--staged` / `c7e39d1..HEAD` 1 提交 / `33cb824..HEAD` 6 提交 / `60d5e50..HEAD` 15 提交） | 0 | 均 0 泄漏 |

## 4. 待验与交接边界

- **独立原生 Linux 复验**：对 `1a5c422fe6392a52bb2c257397b185849b08c9cf` 复核 `core-updater`、`plugin-xray`（含 `supervisor.rs` L2508–2532 `PinnedUnverified`）及前述门禁，不以 WSL 替代。
- **B1-4 真核及保留项**：真实 Xray 5+1 用例（`--lib` 7 项、`linux_core` 5 项保持 `#[ignore]`）、控制更新与重放、最新主干组合树完整门禁（含前端）与 G 终审仍待另批或后段执行。未合入、结卡或部署。