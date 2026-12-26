---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 方案 I 本地实施送审详证（回应 G `6fc1001`）

2026-12-26 23:52 UTC+8。原实施会话 `#pc08a-linux1` 依所有者指令「按 G `6fc1001` 裁定执行」，在限定三文件白名单内完成方案 I 本地实施与本地提交送审。**未推产品、未运行 Linux/Windows 测试二进制、未执行真核、未合入/结卡/部署、`#pc08a-linux1-verify` 保持独立**。

---

## 1. 本地提交与文件 SHA-256 锚点

- **工作分支**：`agent/antigravity/pc08a-linux1`（本地唯一提交，**远端仍停 `1a5c422fe6392a52bb2c257397b185849b08c9cf`**）
- **本地提交**：`d662d9276e04bf46c9b1261d7c0bf4676e082b40`（父 `1a5c422fe6392a52bb2c257397b185849b08c9cf`，树 `8175b5b7abfd15cd9cd2146ae3ea2915cb188ed5`，`3 files changed, 3132 insertions(+), 176 deletions(-)`）
- **SHA-256（UTF-8 无 BOM + LF，工作树干净）**：

| 文件 | 状态 | SHA-256 |
|---|---|---|
| `crates/plugin-xray/Cargo.toml` | 仅改 L26–31 注释 | `9d25e80d22469b1d5945867306bc2e14ecde234a84b4ffc77d4b7f407d04a27d` |
| `crates/plugin-xray/src/supervisor.rs` | 方案 I + 单元测试 | `a01e9130a0792edcdb48e72663049eb7e88ff62a22ed0841f945caacf352669f` |
| `crates/plugin-xray/tests/linux_core.rs` | 公开集成测试（4000 标签 + overshoot） | `536484851aaa6957d36a935b223920b563c53893c79b3707e0bbd36f3da0d279` |
| `Cargo.lock` | **冻结未改** | `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd` |
| `contracts/core-lock.json` | **冻结未改** | `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6` |
| `crates/plugin-xray/src/lib.rs` | **冻结未改** | `33a32815039beecc62437f6c82d6585342f4b6e4f560d2e12e877701586a4620` |
| `crates/core-updater/src/core_version/tests.rs` | **冻结未改** | `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23` |

---

## 2. 实施要点与 G `6fc1001` 五项约束落地对照

1. **已核对象保活与 `OwnedSpawnCommand`**：Linux `x86_64` 私有 `VerifiedCore::held: Arc<File>` + `still_matches_before(deadline)`（每 64 KiB 块前后核时，区分 `VerificationFailed` 与 `Unavailable`）+ `conversion_command_before` 保活至 `spawn()` 返回明确。
2. **五项独立配额与 `GuardedSecretBuf`**：`MAX_CONCURRENT_CONVERSIONS=32`、`MAX_ACTIVE_PLAINTEXT_BUFFERS=32`（`BufferSlotGuard` 置于 `GuardedSecretBuf` 第二字段，先零化 `SecretBuf` 后还槽；经 `into_inner_handoff` 仅在返上层边界记 `HandedOffToCaller`）、`MAX_SPAWN_QUEUE=32`、`MAX_IN_FLIGHT_WORKERS=64`、`MAX_PENDING_REAPS=64`。
3. **常驻派生 `"pcryoxy-spawner"` + `ManagedChild` + `SpawnSlot`**：全局无环锁序 `L1(SpawnerQueue)->L2(SpawnSlot)->L3(ReaperState)->L4(ReapTrace)`，全部 `kill`/`park`/`drop(ManagedChild)` 在锁外执行；`json` 仅在取回 `Ok(mc)` 且 `< io_deadline` 后分配；`write_pipe_bounded`/`read_pipe_bounded` 内循环每次块读写前检查 `cancelled || Instant::now() >= io_deadline`；强引用 `Arc<ReapTrace>` 移入 `PendingReap`（仅显式 `Ok(Some(_))` 写 `t_actual_reap_done`，`ECHILD` 仅置 `echild_no_waitable_child`）。
4. **常驻恢复驱动 `"pcryoxy-reaper-recovery"` 与代次/容量不变量**：`acquire` 第 0 步须 `recovery_driver == Running`；`outstanding_children() >= 64` 判断先于所有等待；`Drop`/移交 O(1) 非阻塞入队（`RecoveryBackoff` 不推迟 `next_recovery_at`，`Stopped` 兜底转 `RecoveryBackoff`）；只允许当代同 `reaper_gen` 发布与回滚；常驻线程基线每进程至多 1 条 `"pcryoxy-spawner"` + 1 条 `"pcryoxy-reaper-recovery"`（不占 64 名额，不逐轮增长）。
5. **测试位置、回归修订与父死 S1–S6**：
   - `tests/linux_core.rs` 保留全部 6 项既有用例，零新增公开诊断 API，`a_silent_core_is_deadlined_without_blocking_on_read` 在快核 `Ok` 分支补全 4000 个去重请求标签核验，`Unavailable` 打印 `overshoot`；
   - `supervisor.rs` 更新原有 4 处故障/并发/竞态回归并新增：缓冲寿命 2 组（含 32 延迟读者/排队撤销/半败/出队窗口）、`OwnedSpawnCommand`/迟到 `Arc<ReapTrace>`、`ChildExecStage` 5 态、异常恢复 8 情景（含隔离 `RecoveryDriverState` 首启失败、`pending=1/63/64`+100 次全拒、仅 join、kill+启动双故障、unwind 单步 panic、`<=1` 常驻基线）、白盒 `ConversionStopReason`、隔离 `R->P->C` S1/S2a/S2b-1/S2b-2/S3_coreless/S4/S5/S6，以及 2 项 `#[ignore]` 真核用例（白盒阶段追踪 + 真核 S3）。

---

## 3. 新增 `unsafe` 全量审计表（100% 吻合 G `6fc1001` 报批范围）

| 位置 | 作用域 | 调用内容 | 核对结论 |
|---|---|---|---|
| `supervisor.rs` `mod pdeathsig_spawn::install_pdeathsig` | **生产唯一新增 `unsafe`**（Linux `x86_64` GNU LP64） | `CommandExt::pre_exec`：5 参定宽 `prctl(PR_SET_PDEATHSIG, SIGKILL, 0, 0, 0)` + `getppid()` + `_exit(127)`（父 PID 用安全 `std::process::id()`） | 吻合 |
| `supervisor.rs` `mod pdeathsig_spawn::install_pdeathsig_with_pre_hook` | 仅 `#[cfg(test)]` 隔离 S2b-2 | 异步信号安全 1 B `libc::write` + `libc::read` 后接同款 `prctl`/`getppid`/`_exit(127)` | 吻合 |
| `supervisor.rs` `query_pipe_cap_bytes` | 仅 `#[cfg(test)]` 隔离 `P` | `libc::fcntl(fd, F_GETPIPE_SZ)` 查询 `P` 独占读端容量 | 吻合 |
| `supervisor.rs` 隔离 `R`（S1–S6 & 真核 S3） | 仅 `#[cfg(test)]` 隔离子进程 `R` | 5 参定宽 `prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)` + `waitpid(-1, &mut status, WNOHANG)` | 吻合 |

---

## 4. 离线静态核验记录（`RUSTUP_AUTO_INSTALL=0`，`rustc 1.100.0`）

- `cargo fmt --check`：退出 `0`
- `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline`：退出 `0`
- `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings`：退出 `0`
- `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings`（Windows 宿主对照）：退出 `0`
- `git diff --check`：退出 `0`
- `gitleaks git --log-opts="1a5c422..HEAD" --no-banner`：退出 `0`（1 commit / ~131 KB，无泄漏）

---

## 5. 下一步待所有者授权事项

1. 批准将本地提交 `d662d9276e04bf46c9b1261d7c0bf4676e082b40` 推送至双端 `agent/antigravity/pc08a-linux1`（或明确外送机制）；
2. 另批 `#pc08a-linux1-verify` 在原生 Linux 独立执行 `--locked --offline` 无核心全套验证（含 `supervisor::tests::*` 与 `linux_core::field_rule_wire_numbers_match_the_locked_upstream_definition`）；
3. 无核心全过后另批同一新树受限真核验证（保持 `8dec784` 旧五过 + 断管 `101` + `204.708/327.871 ms` 分列、B1-4 P1 保留、热转换关闭）。
