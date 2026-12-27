# 08 · PC-08a-linux1 · G 7c163d8 定点返修送审回执

- **边界**：仅完成静态返修与离线门禁，**未推送产品远端**（待所有者授权）；未执行测试二进制/VM/真核；B1-4 P1 保留；热转换关闭；`#pc08a-linux1-verify` 独立；卡状态 `doing`。
- **产品提交**：`agent/antigravity/pc08a-linux1` 基线 `d662d92` -> 本地 `c275981c0f7b850ffb09791241dcbb4f3a4c5010`（树 `7b46bee208d903acf57b7161e8cd8564155bc2d6`），仅改 `crates/plugin-xray/src/supervisor.rs`（SHA-256 `973E809A8A4CD3A42E1D003EFDE5690AC2236332F1992C2549F38C1B38816BCB`）。
- **返修摘要**：
  - **P1-1**：`pdeathsig_spawn` 与测试严格门控于 `linux+x86_64+gnu+64`，非 GNU/x32 返回 `UnsupportedCapability`；抽取 `waitpid_any_nohang`。
  - **P1-2**：`convert_parsed_traced` 在 `conversion_command_before` 前获取并全程持有 `ConversionRequestGuard` 与 `BufferSlotGuard`；`BufferSlotGuard::allocated` 防未分配误记；6 项缓冲测试改为真实调用与 `READER_PAUSE_GATES` 实测。
  - **P1-3**：`S3_coreless` 同步写 stdin 并用 `read_pcry_msg_bounded`；`ChildWaitDeadlineExpired` 关 stderr 触发真实超时。
  - **P1-4**：直接 park 测试前置 `ensure_recovery_driver_running`、`wait_reaper_idle` unwind-safe、`ensure_recovery_driver_running_on` 与 `REAPER_SPAWN_FAIL_COUNT` 实测。
  - **P1-5**：补齐 S1/S2b-1/S4/S5(`pcryoxy-spawner`+主线程验活读 `s5_ok`)/S6(`Barrier(3)`)/真核 S3 五字段。
  - **P2**：`SpawnedAwaitingTargetEvidence`、`WorkerJoinTracker`、`cancel_spawn_request` 护栏、白盒真核 `CompletedOk`/`HandedOffToCaller` 与 `cvar` 等待。
- **离线门禁（全 0）**：`cargo fmt --check`、Linux/Win `clippy -D warnings`、`git diff --check`、`gitleaks`（0 泄漏）。
- **详证**：`handoff/pCryoxy/notes/2026-12-27-PC08a-linux1定点返修送审详证-zhn-tbxg2iah-win.md`。