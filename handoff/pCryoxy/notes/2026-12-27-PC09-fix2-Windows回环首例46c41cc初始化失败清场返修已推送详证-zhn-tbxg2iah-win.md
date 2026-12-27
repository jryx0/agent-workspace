---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
date: 2026-12-27 22:49 +0800
---

# 09 · PC-09-fix2 · 46c41cc 初始化失败清场返修已推送详证

2026-12-27 22:49 UTC+8。回应 G 复审 `94d438c`（`~/handoff/pCryoxy/notes/2026-12-27-G复审08期限通过与09初始化失败清场退修-hzh-mac-b.md`）指出的 P1 问题：在 `crates/daemon-server/src/service.rs` 仅限 Windows 测试模块内修正初始化指针失败后的所有权升级时机与停机门控组装顺序，并补充真实调用顺序的内存对照。

## 1. 产品提交与远端回读

- **交付分支（仅 Gitee `origin`，不推 GitHub）**：`refs/heads/agent/antigravity/pc09-fix2`
- **新提交 SHA**：`98b01de56750b88b45ac96e0ad49f2e8e611f17a`
- **唯一父提交 SHA**：`46c41ccc44eb866227667f4d7e4c8d0971987c5c`
- **Tree SHA**：`fe0919f1846ac56626a94152ca5cfb785b88a013`
- **与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`248cd35c346b65cc39fa4cc065856afe9c70b541`（`git diff --check` 退出 0）
- **Gitee `ls-remote` 回读**：`98b01de56750b88b45ac96e0ad49f2e8e611f17a`（与本地 `HEAD` 一致）
- **唯一改动文件**：`crates/daemon-server/src/service.rs`
  - SHA-256：`49f93d93154ca1f5f6ffd5a56c49514af35865b9a7d6898a834d365d0df54a31`
  - 规模：3902 行；对 `46c41cc` 为 `+499/-107`；对 `6faed6c` 为 `+3143/-0`
  - 卫生：UTF-8 无 BOM、纯 LF、单尾换行、0 新增 `unsafe`、模块内 0 `.exists()`

## 2. 针对 G `94d438c` P1 的定点修订

1. **纯决策区扩展（保留既有 92,160 组合内核不动）**：
   - `PathPresence`、`RootOwnershipState`、`KeyIdRecheck`、`IpcShutdownProbe`、`classify_named_pipe_open_error`、`evaluate_ipc_shutdown_probe`、`TeardownGates`、`CleanupInputs`、`CleanupDecision`、`evaluate_cleanup_decision`、`run_cleanup_with_ops`（L1796–2048）保持原样未改。
   - 新增 `DaemonShutdownReport` 枚举（L2051：`NotStarted` / `Started { ... }`）、`finalize_init_ownership`（L2061）与 `assemble_teardown_gates`（L2089）紧邻置于同一无 OS-API 纯决策块内。
   - `finalize_init_ownership` 要求初始态必须为 `InitAttemptedUnverified`，依次执行 `read_key_id`、`read_pointer`、`decode_pointer_fn`、`check_pointer_state`，**全部通过后**才写入 `RootOwnershipState::KeyIdRecorded(key_id)`；任一步失败均保持 `InitAttemptedUnverified`。
   - `assemble_teardown_gates` 对 `DaemonShutdownReport::NotStarted` 仅在 `!matches!(ownership, RootOwnershipState::KeyIdRecorded(_))` 时将服务停机四门视为不适用；若防御性出现 `KeyIdRecorded` 配 `NotStarted`，四门均为 `false`，阻断清理。
2. **首例调用处与日志同步（L3467–3902）**：
   - 初始化阶段（L3576）改由 `finalize_init_ownership` 统一判定；未启动守护进程分支构造 `DaemonShutdownReport::NotStarted`；清场前统一调用 `assemble_teardown_gates`（L3747）。
   - `println!`（L3829）对未执行的 `business`、未启动/未 join 的 `daemon_join_ms` / `ipc_probe` / `writer_reacquire` / `final_pointer` 与 `clean_counts` 如实输出 `"skipped"`。
   - 断言顺序保持 `setup_res`（保留原始初始化失败）-> `business_res` -> `DaemonShutdownReport` 因果四项 -> 资源收取 -> `clean_counts_res` -> `cleanup_res`。
3. **新增内存对照第 7 节（L3181–3465）**：
   - 在 `windows_cleanup_and_ipc_decision_matrix_in_memory`（L2705）内以真实 `finalize_init_ownership` + `assemble_teardown_gates` + `run_cleanup_with_ops` 串联核验：
     - `init:key_id_unconfirmed(vault_missing)`、`init:read_pointer_failed`、`init:decode_pointer_failed`、`init:pointer_state_mismatch` 四路在最坏条件（`root=Present`、`vault=Present`、`Matched(id_a)`、`cred_cleanup_approved=true`、四路收取全真）下均保持 `InitAttemptedUnverified` 并返回 `Err("cleanup:preserved_init_unverified_root_and_vault")`，两个删除回调均未触发。
     - 非 `InitAttemptedUnverified` 状态调用 `finalize_init_ownership` 返回 `Err("init:unexpected_ownership_state")`。
     - 防御性 `KeyIdRecorded + NotStarted` 被 `assemble_teardown_gates` 拦截并返回 `Err("cleanup:preserved_unconfirmed_daemon_exit")`。
     - 保留 `NeverCreated`、验证通过后 `Started`（含正常清场、未授权保留与 4 项停机失败各自拦截）原边界。

## 3. 锁定离线静态检查与卫生核验（全部退出码 0）

环境变量：`CARGO_HOME=/c/Users/Zhn_X/.agent-tools/runtimes/rust/cargo`、`RUSTUP_HOME=/c/Users/Zhn_X/.agent-tools/runtimes/rust/rustup`、`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`。

| 检查项 | 结果 |
|---|---|
| `rustfmt --edition 2024 --check crates/daemon-server/src/service.rs` | 退出 0 |
| `cargo fmt -p pcryoxy-daemon -- --check` | 退出 0 |
| `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc` | 退出 0 |
| `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu` | 退出 0 |
| `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc -- -D warnings` | 退出 0 |
| `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings` | 退出 0 |
| `git status --porcelain` / `git diff --check` | 仅 `service.rs` / 退出 0 |
| `gitleaks dir --no-banner crates/daemon-server/src/service.rs` | 退出 0 |
| `gitleaks git --no-banner --log-opts="46c41cc..HEAD"` 与 `6faed6c..HEAD` | 退出 0 |

## 4. 未执行项与后续边界

- 本轮未执行 `cargo test`、未运行被忽略的 Windows 回环首例、未执行 `xray.exe`、未启动守护进程、未操作真实凭据或旧夹具、未安装依赖、未合入/结卡/部署。
- Linux 写锁 P1 与 Windows 154 过 2 忽略沿用；统一门禁工作树缺本地前端依赖；H 未交还、B2 草案、06 冻结。
- 交 `#g-review` 独立复审，静审通过后再由 `#pc09-win-verify` 另批运行。
