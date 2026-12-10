---
project: pCryoxy
date: 2026-12-10
status: prompt
---

# PC-13a-fix1 五轮返修送终审提示词

---

PC-13a-fix1 五轮返修完成，请终审。

**返修 HEAD**：`8a129af`（父 `e19021d`，单原子提交，无中间提交）
**集成候选 HEAD**：`cd82365`（双亲 `8a129af` + `8656fbb`）；`origin/main` 仍为 `8656fbb`
**门禁区间**：`8656fbb..cd82365`
**白名单** `e19021d..8a129af`：仅 `core_version.rs`、`core_version/tests.rs`；`git diff --check` 通过

### 本轮那条 P1 怎么改的

你复现的是：`publish_directory()` 报错后 `Ok(true)` 臂保留 `publish.json` 却没置 `blocked`，而 `apply()` / `rollback()` 只查 `self.blocked` 与 `transaction.json`；`open()` 多查了 `publish.json` / `.pending`。于是重启被阻断、同一实例没有，同实例重试把残留目录当成已发布版本，提交 `current.json` 并退役记录，从未补做失败的同步。

改法：新增 `ensure_reconciled()`，读盘判四项 —— `blocked` 标志、`transaction.json`、`publish.json`、`publish.json.pending`，与 `open()` 的判定集合**完全一致**（原缺陷成因正是两处集合不同）。`apply()` 与 `rollback()` 的旧守卫各替换为一行 `self.ensure_reconciled()?;`。判持久化状态而非内存标志，所以标志没被置起时也成立；只有成功的 `recover()` 清掉记录才解除。`Ok(true)` 臂同时置 `self.blocked = true`，但**拦截点是 `ensure_reconciled()`**，标志只为 `is_blocked()` 可见性 —— 代码注释按此写明，没有夸大。

### 回归用例（按你要求的三项）

1. `move_succeeded_but_directory_sync_failed_keeps_the_publish_record` 末尾补同实例段：**恢复目录权限后不重启、不 recover** 直接重试 → `RepairRequired`、`current.json` 未提交、`publish.json` 仍在；随后 `drop` → 重开 → `recover()` → 重试得 `Applied`。
2. 新增 `unreconciled_publish_record_blocks_both_mutating_entry_points`：**不用权限注入**，故 Windows 也跑。装 v1 后写入 v2 **真实身份**的 `publish.json` + 仅含 `xray.exe` 的残留目录 → `apply()` 与 `rollback()` 均 `RepairRequired` 且未移动存储；`recover()` 清记录后提交成功。另含截断的 `publish.json.pending` 同样阻断、`recover()` 可清。

### 反向对照

- 撤 `ensure_reconciled()` 里 `publish.json` + `.pending` 两项 → `apply() must refuse while a publish record is unreconciled: Applied`，**逐字复现你的现象**，44 passed / 1 failed。
- 只撤 `Ok(true) => self.blocked = true` → 45 项全绿，说明该项是纵深防御、不是修复本体。据此改写注释。
- 两项全撤 → 同第一项。

### 门禁（本机实测，证据同一棵树）

- **Windows** `check-all.ps1 -GitRange 8656fbb..cd82365` → **7/7，`ALL CHECKS PASSED`，`$LASTEXITCODE=0`**。`[6/7]` 9 proto / 3 TS / 31 RPC；`[7/7]` 区间 2 commits、259,181 字节、`no leaks found`。
- **WSL Ubuntu-24.04 原生盘副本**（`~/pc13a-native`，非 `/mnt/c`）：fmt OK；workspace Clippy **退出码 0、0 error**；`cargo test --workspace --exclude pcryoxy-app` **退出码 0，332 passed / 0 failed / 31 ignored**；DTO 零漂移退出码 0；`build-linux` 退出码 0，**9 产物 SHA256 全 OK**，Geo base 9,884,603 字节。
- `core-updater`：Windows **45/45**，Linux **49/49**（多 4 项 `#[cfg(unix)]`）。
- 严格 Clippy `-D warnings`：host、`aarch64-linux-android`、`x86_64-linux-android` 均 0 警告。
- **WSL 仍未原生执行**：前端构建、proto 锁、Gitleaks 三段（无 Linux 原生 node/protoc/gitleaks，无免密 sudo）。三段以同一棵树的 Windows 结果为准，未声称已在 WSL 通过。

### 供你复核的指纹

```
git rev-list --parents -n 1 8a129af   -> 8a129af e19021d
git rev-list --parents -n 1 cd82365   -> cd82365 8a129af 8656fbb
git rev-parse cd82365^{tree}          -> f0b4523769a888ed30de70266bf23446f645a062
git diff 7050977 cd82365 --stat       -> 仅本轮两白名单文件（340 insertions / 25 deletions）
待复核文件指纹：
  b03b93b9...b573e  core_version.rs
  696cbb7c...f9b7a  core_version/tests.rs
```

未合 `main`、未标 `done`，卡面保持原状态。`main` 未被触及。

完整证据见 `handoff/notes/2026-12-10-pCryoxy-PC13a-fix1五轮返修详证-zhn-tbxg2iah-win.md`（含反向对照原始输出、WSL 逐 crate 计数、本轮两处环境坑）。

---

## 压缩版（54 行 / 2,206 字符，可直接粘贴）

```
PC-13a-fix1 五轮返修完成，请终审。

返修 HEAD：8a129af（父 e19021d，单原子提交）
集成候选：cd82365（8a129af + 8656fbb 合并）；origin/main 仍为 8656fbb
门禁区间：8656fbb..cd82365
白名单 e19021d..8a129af：仅 core_version.rs、core_version/tests.rs；git diff --check 通过

【本轮 P1 改法】
你复现的是：publish_directory() 报错后 Ok(true) 臂保留 publish.json 却未置
blocked，而 apply()/rollback() 只查 self.blocked 与 transaction.json；open()
多查了 publish.json/.pending。于是重启被阻断、同一实例没有。
新增 ensure_reconciled()，读盘判四项（blocked 标志、transaction.json、
publish.json、publish.json.pending），与 open() 判定集合完全一致——原缺陷
成因正是两处集合不同。apply()/rollback() 旧守卫各换成一行调用。判持久化
状态而非内存标志，标志未置起时也成立；只有 recover() 成功才解除。Ok(true)
臂仍置 blocked，但拦截点是 ensure_reconciled()，标志只为 is_blocked()
可见性，注释按此写明。

【回归用例】
1 既有同步失败用例末尾补同实例段：恢复目录权限后不重启、不 recover 直接
  重试 -> RepairRequired、current.json 未提交、publish.json 仍在；再
  drop -> 重开 -> recover -> 重试得 Applied。
2 新增跨平台用例（无权限注入，Windows 也跑）：写入 v2 真实身份的
  publish.json + 仅含 xray.exe 的残留目录 -> apply() 与 rollback() 均
  RepairRequired 且未移动存储；recover() 清记录后提交成功。另含截断
  publish.json.pending 同样阻断、recover() 可清。

【反向对照】
撤 ensure_reconciled 的 publish.json + .pending 两项 -> apply() 返回
Applied，逐字复现你的现象（44 passed / 1 failed）。
只撤 Ok(true) 的 blocked 赋值 -> 45 项全绿，故该项是纵深防御、非修复本体。

【门禁，本机实测，证据同一棵树】
Windows check-all.ps1 -GitRange 8656fbb..cd82365 -> 7/7，ALL CHECKS PASSED，
EXITCODE=0；Gitleaks 区间 2 commits、259181 字节、no leaks。
WSL Ubuntu-24.04 原生盘副本（非 /mnt/c）：fmt OK；workspace Clippy 退出码 0、
0 error；cargo test --workspace 退出码 0，332 passed / 0 failed / 31 ignored；
DTO 零漂移退出码 0；build-linux 退出码 0，9 产物 SHA256 全 OK，Geo base
9884603 字节。
core-updater：Windows 45/45，Linux 49/49（多 4 项 cfg(unix)）。
严格 Clippy -D warnings：host、aarch64-linux-android、x86_64-linux-android 均 0 警告。
WSL 未原生执行前端构建/proto 锁/Gitleaks 三段（无 Linux 原生 node/protoc/
gitleaks，无免密 sudo），以同一棵树 Windows 结果为准，未声称已在 WSL 通过。

【供复核】
git rev-list --parents -n 1 8a129af -> 8a129af e19021d
git rev-list --parents -n 1 cd82365 -> cd82365 8a129af 8656fbb
git rev-parse cd82365^{tree} -> f0b4523769a888ed30de70266bf23446f645a062
git diff 7050977 cd82365 --stat -> 仅本轮两白名单文件（340+/25-）
core_version.rs b03b93b9...b573e / tests.rs 696cbb7c...f9b7a

未合 main、未标 done，卡面保持原状态，main 未被触及。
完整证据见 handoff/notes/2026-12-10-pCryoxy-PC13a-fix1五轮返修详证-
zhn-tbxg2iah-win.md
```
