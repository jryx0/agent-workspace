---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: ready-for-final-review
---

# PC-13a-fix1 五轮返修送终审（2026-12-10）

## 1. Summary & Outcome

- **返修（单原子提交，已推）**：`agent/workbuddy/pc13a-fix1` @ `8a129af`，父 `e19021d`，无中间提交。
- **集成候选（已推）**：`pc13a-integration-candidate` @ `cd82365` ＝ `8a129af` + `--no-ff` `8656fbb`。`origin/main` 仍为 `8656fbb`，未变。
- **本轮只处理一条 P1**：「目录已移动、同步失败后，同一管理器可以绕过恢复直接提交」。D2、D3 维持闭合，代码未动。
- 修复点：`apply()` / `rollback()` 的入口守卫改由**持久化记录**判定（新增 `ensure_reconciled()`），不再只看 `self.blocked` 与 `transaction.json`。同一实例上未对账的 `publish.json` 现在会同时阻断两个变更入口。
- 严格按要求补了三类回归：同步失败后直接重试被拒绝、发布记录仍保留、`recover()` 成功后重试可提交。另加了跨平台用例（无权限注入，Windows 也跑）。
- 反向对照**复现了评审的原始现象**：撤掉两处持久化检查后 `apply()` 返回 `Applied`。未合 `main`、未标 `done`，卡面保持原状态。

## 2. 证据对应同一棵树

| 项 | 值 |
| --- | --- |
| 返修 HEAD | `8a129af`（父 `e19021d`，单提交） |
| 集成候选 HEAD | `cd82365`（双亲 `8a129af` + `8656fbb`） |
| 集成候选树哈希 | `f0b4523769a888ed30de70266bf23446f645a062` |
| 门禁区间 | `8656fbb..cd82365` |
| 白名单 `e19021d..8a129af` | 仅 `core_version.rs`、`core_version/tests.rs` |
| `origin/main` | `8656fbb`（未变） |
| 新旧候选之差 | `git diff 7050977 cd82365` 恰为本轮两文件 |

内容指纹（Windows 工作树 ≡ WSL 原生盘副本，逐字节一致）：

```
b03b93b90dcd04b83749fb21dfb7284aa6bf4848c93110f8d684398b432b573e  core_version.rs
696cbb7ca177044959b06da24243b00c71e318f92f79b341c9267c3ba8ff9b7a  core_version/tests.rs
```

## 3. 缺陷链与修复

**缺陷链**（评审复现路径）：`publish_directory()` 把 `move_path` 与 `sync_dir` 归入同一个 `Result`，`Err` 不证明移动失败。移动已落、`versions/` 同步失败时，`Ok(true)` 臂保留 `publish.json` 但不置 `blocked`；而 `apply()` / `rollback()` 当时只检查 `self.blocked` 与 `transaction.json`。`open()` 额外检查 `publish.json` / `.pending`，所以**重启**被阻断、**同一实例**没有。于是同一实例上的重试把残留目录当成已发布版本（`created_version_dir = false`），提交 `current.json` 并退役记录，从未补做失败的同步。

**修复**：新增 `ensure_reconciled()`，读盘判定四项 —— `blocked` 标志、`transaction.json`、`publish.json`、`publish.json.pending`，任一存在即 `RepairRequired`。`apply()` 与 `rollback()` 的旧守卫整体替换为一行 `self.ensure_reconciled()?;`。判定依据是**持久化状态**而非内存标志，所以标志从未被置起时也成立；只有成功的 `recover()` 会清掉记录、解除阻断。`Ok(true)` 臂同时置 `self.blocked = true`，让 `is_blocked()` 无需重启即可向调用方报告失败 —— 但**真正的拦截点是 `ensure_reconciled()`**，代码注释已照此写明，没有夸大。

## 4. 回归用例与反向对照

| 用例 | 覆盖面 |
| --- | --- |
| `move_succeeded_but_directory_sync_failed_keeps_the_publish_record` | 新增同实例段：恢复目录权限后**不重启、不 recover** 直接重试 → 断言 `RepairRequired`、`current.json` 未提交、`publish.json` 仍在；随后 `drop` → 重开 → `recover()` → 重试得 `Applied` |
| `unreconciled_publish_record_blocks_both_mutating_entry_points`（新增，跨平台） | 无权限注入，Windows 也执行。装 v1 后写入 **v2 真实身份**的 `publish.json` + 仅含 `xray.exe` 的残留目录 → `apply()` 与 `rollback()` 均 `RepairRequired` 且未移动存储；`recover()` 清记录后可提交。另含截断的 `publish.json.pending` 同样阻断、`recover()` 可清 |
| `recovery_confirms_directory_durability_even_when_the_version_dir_is_already_gone`（`#[cfg(unix)]`，四轮遗留） | 目录已删仍须确认 `versions/` 持久化 |

反向对照三项：

- 撤 **B**（`ensure_reconciled` 的 `publish.json` + `.pending` 两项检查）→ `apply() must refuse while a publish record is unreconciled: Applied`，**与评审复现完全一致**。
- 撤 **A** 仅（`Ok(true) => self.blocked = true` 改回空臂）→ 45 项全绿，说明 B 才是拦截点、A 是纵深防御。据此改写注释，未把 A 说成修复本体。
- 撤 **A + B** → 同 B 单独撤。

## 5. 门禁结果（2026-12-10 14:36–14:40 本机实测）

- **Windows** `check-all.ps1 -GitRange 8656fbb..cd82365` → **7/7 `ALL CHECKS PASSED`，`$LASTEXITCODE=0`**。`[6/7]` 校验 9 proto / 3 TS / 31 RPC；`[7/7]` Gitleaks 区间 2 commits、259,181 字节、`no leaks found`。
- **WSL Ubuntu-24.04 原生盘副本**（`~/pc13a-native`，非 `/mnt/c`）：`cargo fmt --check` OK；`cargo clippy --workspace --exclude pcryoxy-app --all-targets --all-features -D warnings` **退出码 0、0 error**；`cargo test --workspace --exclude pcryoxy-app` **退出码 0**，**332 passed / 0 failed / 31 ignored**；DTO 零漂移退出码 0；`build-linux` 退出码 0，**9 产物 SHA256 全 OK**，`Verified Geo base: geo-20261129235146-ae3b02e85eb67a54 (9884603 bytes)`。
- `core-updater`：Windows **45/45**，Linux **49/49**（多的 4 项为 `#[cfg(unix)]`）。
- 严格 Clippy `-D warnings`：host、`aarch64-linux-android`、`x86_64-linux-android` 均 0 警告。
- **WSL 仍未原生执行**：前端 typecheck/Vite build、proto 锁、Gitleaks 三段（无 Linux 原生 node/protoc/gitleaks，且无免密 sudo）。此三段以同一棵树（指纹见 §2）的 Windows 结果为准。

## 6. Open Items / Next Steps

- [ ] 终审：核对同实例阻断是否真实生效（详证 §2 有逐条命令与反向对照）。
- [ ] 通过后再合 `main` 并标 `done`；本卡未自行合入。

## 7. Risks & Notes

- **本轮两处环境坑已记入详证 §6**：`rsync -a` 会把 `/mnt/c` 的 `0o777` 带到原生盘，导致 `secure-store` 3 项 `PermissionDenied`（规范化权限后 7/7 通过）；同一步 `chmod 644` 会剥掉 `tools/build-linux` 的可执行位。二者均为操作顺序问题，非代码缺陷。
- `unreconciled_publish_record_blocks_both_mutating_entry_points` 的 `publish.json` 必须用**真实候选身份**构造：`PersistedPairing::validate()` 会由 `channel`/`tag`/`commit`/`target` 重算 `expected_id`，手写伪造 id 会被判为外来记录。
- Android 两目标只做 Clippy（无 NDK 交叉链接），沿用既往口径。
- 四轮提示词中「15 个 PC-21a 文件」的表述有误，已订正；评审本轮亦确认 `8656fbb` 起 PC-21a 文件进入集成树、白名单按返修区间判。

[完整返修详证（逐条证据、命令、反向对照输出）](notes/2026-12-10-pCryoxy-PC13a-fix1五轮返修详证-zhn-tbxg2iah-win.md)
