---
project: pCryoxy
date: 2026-12-10
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
status: evidence
---

# PC-13a-fix1 三轮补件详证

外发摘要见 `handoff/2026-12-10-pCryoxy-PC13a-fix1三轮补件送终审-zhn-tbxg2iah-win.md`。

## 1. 提交形态（回应「单个原子返修提交」）

前两轮曾产生 `8b1cc4e`／`24e0ce7`／`01d25a8` 三个提交，与约定的单提交不符。本轮以 `e19021d` 为基座重建：

```
git reset --soft e19021d
git commit  (含三轮全部改动)  -> f23c264
```

校验：`git log --oneline e19021d..f23c264` 只有一行；`git rev-list --parents -n 1` 父提交为 `e19021d`；`git diff --name-only e19021d..f23c264` 仅两个白名单文件；`git diff --check` 通过。集成候选 `6e18d7b` 双父为 `f23c264` 与 `8656fbb`。

---

## 2. 四项补件与反向对照

### D1-1｜目录移动成功、父目录同步失败时不得删记录（P1）

**问题**：`storage::publish_directory()` 先 `rename`、后 `sync_dir(versions/)`，两者共用一个 `Result`。`apply()` 原在 `Err` 分支无条件 `store.remove(PUBLISH_RECORD)`，于是「move 已落地、fsync 失败」时目录已发布却无 journal，首装重启回到原缺陷。

**修复**：新增 `publish_record_survives_error(final_dir)`，以目录是否真实存在为唯一可靠证据：存在即保留记录，确不存在才删。

**测试**（`move_succeeded_but_directory_sync_failed_keeps_the_publish_record`，`#[cfg(unix)]`）：把 `versions/` 置为 `0o300`（可写+可搜索、不可读），使 `rename` 成功而随后的 `File::open(versions).sync_all()` 失败——精确复现该窗口。断言：`apply` 返回 `InternalError`、目录已在 `versions/` 下、`publish.json` 仍在、无 `transaction.json`；随后重启 `recover()` 成功清理并解 blocked。

**反向对照**：把该分支改回无条件 `store.remove(PUBLISH_RECORD)`，WSL 实跑即失败：

```
panicked: a landed move with a failed sync must keep the publish record
```

恢复后通过。Windows 不编译该用例，故此项证据仅由 WSL 提供。

### D1-2｜恢复被中断后可续跑（P1）

**问题**：清理顺序是「删可执行文件 → 删目录」。若两步之间退出，下次恢复读到空目录，原逻辑以 `entries.len() != 1` 判 `RepairRequired`，永久卡死；既有幂等测试是在第一次完整恢复**成功后**再调用，没覆盖这个中断点。

**修复**：把空布局视为合法续跑状态（只剩删目录），保留对未知内容的拒绝：

- `entries.is_empty()` → 直接删目录；
- `entries == {expected_name}` → 删文件再删目录；
- 其他（多余条目、异名单独条目）→ `RepairRequired` 并保留现场。

**测试**（`interrupted_publish_cleanup_resumes_and_still_refuses_foreign_content`）三个子场景：

| 场景 | 目录内容 | 期望 |
| --- | --- | --- |
| A 续跑 | 空 | 恢复成功，目录与记录均被清理 |
| B 外来内容 | `someone-else.bin` | `RepairRequired`，目录与记录保留 |
| C 多余条目 | `xray.exe` + `extra.bin` | `RepairRequired`，目录与记录保留 |

**反向对照**：把空布局分支改回拒绝，A 场景立刻失败：

```
called `Result::unwrap()` on an `Err` value: CoreError("repair_required", corrupt_or_blocked_state)
```

B、C 在所有版本下都应拒绝，说明放宽续跑没有放宽安全边界。

### D1-3｜双记录须比较 `created_version_dir`（P1）

**问题**：`created_version_dir` 决定 journal 是否有权删目录。两记录该字段矛盾时，原逻辑仍先退役发布记录，再让 journal 依据矛盾信息决定归属。

**修复**：一致性比较加入 `published.created_version_dir != tx.created_version_dir`，不一致即 `RepairRequired`，不删任何东西。

**测试**：在 `dual_record_restart_validates_op_and_candidate_before_journal_reconcile` 增加子场景 `dual-created`——op id 与候选全同，仅把 journal 的 `createdVersionDir` 改为 `false`。断言 `RepairRequired` 且 `publish.json`、`transaction.json`、版本目录三者均保留。

**反向对照**：删掉该比较后失败：

```
panicked: contradictory created_version_dir must fail closed
```

### D2｜权限修改改用已打开的句柄

**裁定偏差**：上一轮要求「改用已打开的 `dst_file` 句柄」，我先前仍走路径（`fs::set_permissions(staged_exe, ...)`）。本轮改为：

```rust
dst_file.set_permissions(fs::Permissions::from_mode(0o500))
```

顺序不变：摘要校验 → 设 `0o500` → `dst_file.sync_all()` → `sync_dir(parent)` → `preflight`。句柄式设权保证「改权限」与「最终同步」指向同一文件对象，避免路径在并发下解析到别的 inode。已核验代码中不再有 `fs::set_permissions` 调用。

**证据**：`unix_staged_executable_is_executable_before_preflight_and_after_publish` 在 WSL 通过，断言预检时模式 `0o500`、发布后 `0o500`，且 `preflight` 真实执行 `/bin/sh` 夹具。上一轮的反向对照（移除设权即 `preflight_failed`）继续成立。

### D3｜回退落盘基线与旧盘面继承

**问题一**：`rollback()` 的基线取自 `before`。若回退目标本身是稳定配对，落盘基线应取本次目标，否则会保留一个较旧的稳定版作为「最新合格稳定」。

**修复**：目标优先 —— `target.channel == Stable` 时取目标，否则沿用 `before.current`／`nearest_stable()`。

**判别性测试**（`rollback_onto_a_newer_stable_moves_the_baseline_to_the_target`）：S1 → S2 → RC1 后 `current=RC1`、`previous=S2`、基线 `S2`；再回退到 S1（较旧稳定，且不是保留基线）。断言落盘基线为 `S1`（本次目标），而非 `S2`。

**反向对照**：改回「只从 before 计算」后失败，实测落盘值确为 S2：

```
assertion failed: baseline must follow the rollback target...
  left:  Some("stable_v26_11_10_111111111111_...")   // S2，旧实现
  right: Some("stable_v26_11_9_676eaf66f8f0_...")    // S1，期望
```

**问题二**：缺「无 `stableBaseline`、但 `previous` 为稳定版」旧盘面的继承验证，且原测试只断言 `current`。

**测试**（`legacy_current_without_baseline_promotes_previous_on_next_write`）：stable → rc1 后，从 `current.json` 删掉 `stableBaseline`（模拟旧格式），确认仍可反序列化、`previous` 为稳定版；下一次成功写入 rc2 后断言 `current=rc2`、`previous=rc1`、**基线被提升为 stable**，且其目录仍在。

同时在 `stable_baseline_directory_is_protected_and_inherited` 补落盘断言（读 `current.json` 校验基线等于稳定目标）。

**反向对照**：把 `apply()` 的基线改为不继承（`None`）后失败：

```
assertion failed: a legacy `previous` stable must be promoted into the baseline on the next write
  left: None
  right: Some("stable_v26_11_9_676eaf66f8f0_...")
```

---

## 3. 门禁与统计

```
tools/check-all.ps1 -GitRange 8656fbb..6e18d7b
[1/7] fmt  [2/7] DTO  [3/7] frontend  [4/7] clippy  [5/7] proto+tests  [6/7] descriptor/RPC  [7/7] gitleaks
ALL CHECKS PASSED (exit 0)
gitleaks: 2 commits scanned, no leaks found
```

| 环境 | core-updater | engine-scheduler |
| --- | --- | --- |
| Windows | 43 passed / 0 failed | 26 passed / 0 failed |
| WSL 原生 | 46 passed / 0 failed | 26 passed / 0 failed |

Windows 比 Linux 少 3 项，均为 `#[cfg(unix)]` 用例不参与编译（执行位、真实同步失败注入等），非用例缺失。严格 Clippy 在 host、`aarch64-linux-android`、`x86_64-linux-android` 三目标均 0 警告。

## 4. 一次自查发现

首轮提交门禁在 `[1/7] cargo fmt` 失败，原因是我新增测试里有两处超长表达式未按 rustfmt 排版。已 `cargo fmt -p core-updater` 后复跑测试再并入提交，现 `cargo fmt --check` 干净。此问题纯属格式，不影响逻辑。

## 5. 边界

- `integrity.rs`、`storage.rs` 不在白名单，故 D1-1／D2 的修复都落在 `core_version.rs`（D2 裁定 A）。
- 真实网络下载、ZIP 解包、真核拉起归 PC-13b；Android APK 升级归 PC-12c。
