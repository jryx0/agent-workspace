---
project: pCryoxy
date: 2026-12-10
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
status: evidence
---

# PC-13a-fix1 二轮补件详证

外发摘要见 `handoff/2026-12-10-pCryoxy-PC13a-fix1二轮补件送终审-zhn-tbxg2iah-win.md`。

---

## 1. 提交与树

| 提交 | 说明 |
| --- | --- |
| `8b1cc4e` | 首轮：`publish.json` 发布意图记录、Unix 执行位、`stable_baseline` |
| `24e0ce7` | 按终审退回补件：恢复顺序、双记录一致性、权限修改时序、`is_version_referenced` 计入基线 |
| `01d25a8` | 二轮自纠 + 补测（本次送审 HEAD） |
| `527367e` | 集成候选：`01d25a8` + `--no-ff` `origin/main` `8656fbb`，无冲突，用于门禁；已推 `agent/workbuddy/pc13a-fix1-integration` |

白名单核对（`git diff --name-only`）：

- `e19021d..01d25a8` → `crates/core-updater/src/core_version.rs`、`crates/core-updater/src/core_version/tests.rs`
- `0245b56..01d25a8` → 上述两文件 + `crates/core-updater/src/lib.rs`（原作者首提，未改）

`git diff --check e19021d..01d25a8` 通过；作者/提交者均为 `zhn-workbuddy <workbuddy@zhn-tbxg2iah-win>`（前次误署名为 `zhn-copilot` 已用 `reset --soft` 重做，未改仓库 git config）。

---

## 2. 三项退回意见的逐条闭合

### D1｜恢复顺序与双记录处理

实现位置：`core_version.rs` `recover()`、`retire_publish_record()`、`is_version_referenced()`。

1. **记录先于目录**：`apply()` 在 `storage::publish_directory()` **之前**写 `publish.json`（含 `operationId`、`candidate`、`created_version_dir`），发布失败即删记录。
2. **顺序**：无 journal 且存在记录时 → 校验记录 → 精确布局检查（目录内必须恰好只有该可执行文件）→ 删文件 → `remove_dir` → `storage::sync_dir(versions/)` → 解 blocked；**记录退役推迟到常规对账成功返回之后**（`Ok(None)` 与 `Ok(Some)` 两个返回点各一次），保证「清目录 → 同步 versions/ → 退役记录 → 对账成功才解 blocked」的次序。
3. **只删可归属的**：仅当 `created_version_dir == true` 且 `is_version_referenced(target) == false` 才清理；目录内容与记录不符（多文件/异名）一律 `RepairRequired` 保留现场。
4. **双记录并存**：`transaction.json` 在时先 `tx.validate()`，再校验 `publish.json` 的 `operationId` 与 `candidate`（版本号 + 整个 pairing 全等）与 journal 一致，一致才退役记录并按 journal 对账；任一不一致返回 `CorruptOrBlockedState`（`RepairRequired`），不删任何东西。
5. **引用保护**：`is_version_referenced` 覆盖 `current` / `previous` / `stable_baseline` 三个持久指针（此项为首轮遗漏，见 §3-①）。

测试：`publish_window_crash_recovers_first_install_and_keeps_referenced_version`、`crash_after_publish_before_journal_leaves_no_repair_required_wedge`、`dual_record_restart_validates_op_and_candidate_before_journal_reconcile`、`repeated_recovery_after_publish_window_is_idempotent`。

### D2｜Unix 实跑（关键举证）

原测试只断言发布后的权限位，无法证明「预检时暂存路径已可执行」。本轮改为**真实执行**：

- `MockRuntime` 新增 `exec_probe` 与 `preflight_mode`（`#[cfg(unix)]`）。`exec_probe` 打开时，`preflight()` 用 `std::process::Command` **真的执行**暂存路径，非零退出即 `PreflightFailed`；同时捕获预检时看到的模式位。
- 夹具改为 `#!/bin/sh\nexit 0\n`（无害、可 exec）。
- 断言：预检时模式 **0o500**（发布前）；发布后 `0o500`，owner exec 置位、group exec 与 world write 为 0。

**反向对照**（证明测试真能抓缺陷）：临时移除 `set_permissions` 修复后，WSL 实跑得

```
thread '...unix_staged_executable_is_executable_before_preflight_and_after_publish' panicked:
called `Result::unwrap()` on an `Err` value: CoreError("preflight_failed", preflight_or_probe_failed)
```

即审核所述「Linux 上直接执行暂存文件失败」真实复现；恢复修复后该测试通过。

**时序**：`set_permissions` 在 `dst_file.sync_all()` **之前**；`sync_dir()` 之后不再改权限（父目录同步只覆盖目录项，不能替代 inode 元数据落盘）。

### D3｜稳定配对引用保护 / 降级 / 继承

- 引用保护：新增 `stable_baseline_alone_counts_as_a_durable_reference` —— `stable → rc1 → rc2` 后 `current=rc2`、`previous=rc1`，`stable_baseline` 仍指向 stable；直接断言 `is_version_referenced(stable_id)` 为真、无关 id 为假，且目录仍在。
- 降级：`deleted_stable_directory_degrades_return_prompt` —— 手工删掉稳定目录后，`evaluate_prerelease_disabled_state` 返回 `KeepRunningActionRequired`，不再给出不可用目标。
- 继承：`stable_baseline_directory_is_protected_and_inherited` —— 连续写成功后回退到稳定版，基线不丢失。
- 连续 RC：`two_consecutive_rc_upgrades_keep_qualified_stable_baseline` —— 关闭预发布开关时能提示回到仍合格的稳定版；旧 `current.json`（无 `stableBaseline` 字段）经 serde default 仍可加载且不臆造目标。

---

## 3. 本轮自纠的两个真实缺陷

### ① `is_version_referenced` 漏 `stable_baseline`（首轮引入）

首轮只比对 `current` / `previous`。后果：stable 在两轮 RC 后已被移出 `previous`，此时若发生发布窗口恢复或清理，会**删除仍在被返回提示引用的稳定目录**。已在 `24e0ce7` 修复并补直接断言。

### ② 发布后 `0o500` 使既有损坏注入测试在 Linux 上失败

WSL 首跑 `post_commit_crash_with_corrupt_candidate_falls_back_to_before` 失败：

```
panicked at tests.rs:2082: fs::write(&v2_exe, b"corrupted").unwrap();
Os { code: 13, kind: PermissionDenied, message: "Permission denied" }
```

这不是产品缺陷，而是**测试手段与新的最小权限冲突**：`0o500` 合法拒绝进程外写入。Windows 上因权限位不生效而一直掩盖。修复：新增 `corrupt_file()` 辅助——Unix 下先提权到 `0o700`、写坏、再降回 `0o500`；Windows 下保持原 `fs::write`。这条同时说明：**只跑 Windows 测试会漏掉 Unix 语义**，与审核 D2 的判断一致。

### ③ 顺带修掉自身的 Clippy 违规

`assert_eq!(bool, true/false)` 在 `#[cfg(unix)]` 内，Windows 侧 Clippy 不编译该分支所以看不到；Android 目标 Clippy 报 `bool_assert_comparison` 两条。改为 `assert!` 后三目标均干净。

---

## 4. 命令与结果

Windows（`CARGO_HOME`/`RUSTUP_HOME` 指向 `~/.agent-tools/runtimes/rust`）：

```
cargo test -p core-updater --offline --lib          -> 39 passed; 0 failed
cargo test -p engine-scheduler --offline            -> 26 passed; 1 ignored
cargo clippy -p core-updater --all-targets --all-features --offline -- -D warnings   -> clean
cargo check  -p core-updater --tests --target {x86_64-pc-windows-msvc|aarch64-linux-android|x86_64-linux-android}
cargo clippy -p core-updater --all-targets --all-features --target {aarch64|x86_64}-linux-android -- -D warnings -> clean
```

WSL（Ubuntu-24.04，rustc/cargo 1.100.0，`CC=gcc` → clang 21.1.0 target `x86_64-unknown-linux5.10.0-gnu2.39.0`）：

```
cargo clippy -p core-updater --all-targets --all-features --locked -- -D warnings  -> clean
cargo test   -p core-updater --locked              -> 41 passed; 0 failed
cargo test   -p engine-scheduler --locked          -> 26 passed; 1 ignored
```

门禁（集成候选树 `527367e`）：

```
tools/check-all.ps1 -GitRange 8656fbb..527367e
[1/7] fmt  [2/7] DTO contract  [3/7] frontend typecheck+build  [4/7] workspace clippy
[5/7] protocol-parser + workspace tests  [6/7] proto descriptor/RPC lock  [7/7] gitleaks
ALL CHECKS PASSED (exit 0)
gitleaks: 4 commits scanned, no leaks found
```

Windows 比 Linux 少 2 项是 `#[cfg(unix)]` 测试不参与编译（`unix_staged_executable_is_executable_before_preflight_and_after_publish` 等），并非用例缺失。

---

## 5. 边界与未验证

- `integrity.rs`、`storage.rs` 不在白名单，故权限修复落在 `core_version.rs`（D2 裁定 A）。
- 真实网络下载、ZIP 解包、真核拉起、维护窗口归 PC-13b；Android APK 升级归 PC-12c。
- 两条远端分支：`agent/workbuddy/pc13a-fix1` @ `01d25a8`（交付物）、`agent/workbuddy/pc13a-fix1-integration` @ `527367e`（门禁树，不合入）。
