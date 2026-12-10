---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: evidence
---

# PC-13a-fix1 五轮返修详证

## 1. 本轮范围

四轮终审结论：D2、D3 维持闭合；四轮三项 D1 补件核对通过。本轮新增一条 P1：

> 「`publish_directory()` 返回错误后，`Ok(true)` 分支保留 `publish.json`，但没有设置 `blocked`。……恢复目录权限后，直接用同一管理器重试，中间没有调用 `recover()`。实测返回 `Ok(Applied)`。重试把残留目录当成已发布版本复用，随后提交 `current.json` 并退役发布记录，未补做此前失败的 `versions/` 同步。」

要求：让未对账的发布记录阻断**同一实例**上的 `apply` 和 `rollback`；回归需覆盖①同步失败后直接重试被拒绝、②发布记录仍保留、③`recover()` 成功后重试可提交；并指出既有用例「在头一次失败后立即重开管理器，只覆盖了 `open()` 的阻断路径」。

## 2. 实现

### 2.1 新增 `ensure_reconciled()`

```rust
fn ensure_reconciled(&self) -> CoreResult<()> {
    if self.blocked
        || self.store.read::<PersistedTransaction>("transaction.json")
            .map_err(CoreError::from)?.is_some()
        || self.store.read::<PersistedPublish>(PUBLISH_RECORD)
            .map_err(CoreError::from)?.is_some()
        || self.store.control(&format!("{PUBLISH_RECORD}.pending")).exists()
    {
        return Err(CoreError::new(
            ErrorCode::RepairRequired,
            RejectionReason::CorruptOrBlockedState,
        ));
    }
    Ok(())
}
```

四项与 `open()` 置 `blocked` 的口径完全一致，因此「重启后的阻断」与「同一实例的阻断」不会出现偏差 —— 这正是原缺陷的成因（两处判定集合不同）。

### 2.2 两个入口改成一行

`apply()`（原 1748 附近）与 `rollback()`（原 2009 附近）原有守卫

```rust
if self.blocked { return Err(...) }
if self.store.read::<PersistedTransaction>("transaction.json")?.is_some() { return Err(...) }
```

整体替换为：

```rust
self.ensure_reconciled()?;
```

### 2.3 `Ok(true)` 臂置标志

```rust
match Self::publish_directory_landed(&final_dir) {
    Ok(false) => { let _ = self.store.remove(PUBLISH_RECORD); }
    Ok(true) => self.blocked = true,
    Err(state_error) => {
        self.blocked = true;
        let _ = self.cleanup_stage(&stage, &request.candidate.executable_name);
        return Err(state_error);
    }
}
```

注释原文（已按反向对照结果改写，未声称标志本身是拦截点）：

> the rejection itself is enforced by `ensure_reconciled()`, which reads the persisted record rather than this flag … The flag is raised here as well so `is_blocked()` reports the failure to callers without waiting for a restart.

## 3. 回归用例

### 3.1 同实例重试被拒绝（评审复现场景）

在既有 `move_succeeded_but_directory_sync_failed_keeps_the_publish_record` 末尾补段：

```rust
assert!(mgr.is_blocked(), "a failed publish must block this instance");
let retry = mgr.apply(/* 同一 &v1 / &snap1，op_sync_only_retry */);
match retry {
    Ok(outcome) => panic!("retrying on a dirty instance must be refused, got {outcome:?}"),
    Err(e) => assert!(e.code() == ErrorCode::RepairRequired, ...),
}
assert!(!root.join("control").join("current.json").exists(), "the refused retry must not commit current.json");
assert!(root.join("control").join(PUBLISH_RECORD).exists(), "the refused retry must keep the publish record");
drop(mgr);
// 重启 -> recover -> 此时重试才提交
```

要点：**先恢复目录权限再重试**，与评审「恢复目录权限后直接用同一管理器重试」完全一致；中间不 `drop`、不 `recover()`。

### 3.2 跨平台双入口阻断（新增）

`unreconciled_publish_record_blocks_both_mutating_entry_points` —— 不用 `0o300` 注入，因此 Windows 也编译执行：

1. 装 v1（`op_install`）。
2. 写入 v2 **真实身份**的 `publish.json`：`v2.version_id()`、`v2.executable_pin`、`snap2`、tag `v26.11.10`、commit `COMMIT_2`；同时在 `versions/` 下建同名目录、只放 `xray.exe`。
3. `apply()` → 必须 `RepairRequired`（不得 `Applied`）。
4. `rollback()` → 必须 `RepairRequired`。
5. 断言存储未被移动：`publish.json` 仍在、`current.json` 仍指向 v1。
6. `drop` → 重开 → `recover()`：记录消失、残留目录被清。
7. 再次 `apply()`：成功。
8. 追加：截断的 `{"operationId":"op_half"` 写入 `publish.json.pending`，同样阻断 `apply()`，`recover()` 后清除。

第 2 步的坑：`PersistedPairing::validate()` 会由 `channel`/`tag`/`commit`/`target` **重算** `expected_id` 并要求等于 `version_id`。首版手写 `"ver_leftover"` 被正确判为外来记录、`recover()` 返回 `RepairRequired`；改用 v2 真实身份后通过。

另：重开管理器前必须 `drop(mgr2)`，否则 `Store::open()` 的 `try_lock` 报 `RevisionConflict`。

## 4. 反向对照

```
B 撤（ensure_reconciled 去掉 publish.json 与 .pending 两项）
  -> panicked: apply() must refuse while a publish record is unreconciled: Applied
     test result: FAILED. 44 passed; 1 failed
     （与评审复现的现象逐字一致）

A 撤（Ok(true) => self.blocked = true 改回 {}）
  -> test result: ok. 45 passed; 0 failed
     （B 仍在拦截；证明 A 是纵深防御，不是修复本体）

A+B 全撤
  -> 与 B 单独撤相同
```

据此把 §2.3 的注释从「标志负责阻断」改为「`ensure_reconciled()` 负责阻断，标志负责 `is_blocked()` 可见性」。

## 5. 证据同一棵树

```
git log --oneline e19021d..8a129af                 -> 8a129af 仅一行
git rev-list --parents -n 1 8a129af                -> 8a129af e19021d
git diff --name-only e19021d..8a129af              -> core_version.rs, core_version/tests.rs
git diff --check e19021d..8a129af                  -> 通过
git rev-list --parents -n 1 cd82365                -> cd82365 8a129af 8656fbb
git rev-parse cd82365^{tree}                       -> f0b4523769a888ed30de70266bf23446f645a062
git diff 7050977 cd82365 --stat                    -> 仅本轮两白名单文件（340 insertions, 25 deletions）
git ls-remote origin refs/heads/main               -> 8656fbb448eb6608a35ca6073fc497a47c08a3ad
git status --porcelain                             -> 空
```

只推两条分支，`main` 未被触及。

## 6. 门禁与实跑

### 6.1 Windows（`tools/check-all.ps1`，7 段）

```
Set-Location C:\Users\Zhn_X\source\pCryoxy.wt\workbuddy-pc13a-fix1   # 集成候选 cd82365
$env:CARGO_HOME="...\runtimes\rust\cargo"; $env:RUSTUP_HOME="...\runtimes\rust\rustup"
& .\tools\check-all.ps1 -GitRange 8656fbb..cd82365
  [1/7] Rust formatting                                    OK
  [2/7] TS DTO 零漂移                                       OK
  [3/7] 前端 typecheck + Vite build                         OK
  [4/7] Clippy all targets & features                       OK
  [5/7] 协议解耦 + workspace 测试                            OK
  [6/7] Proto 描述符/RPC 锁                                 OK（9 proto / 3 TS / 31 方法）
  [7/7] Gitleaks                                            OK（2 commits, 259181 bytes, no leaks）
ALL CHECKS PASSED (exit 0).   EXITCODE=0
```

严格 Clippy 另跑三目标，均 `Finished` 无警告：

```
cargo clippy -p core-updater --all-targets --offline -- -D warnings                    -> 0 warning
cargo clippy -p core-updater --all-targets --offline --target aarch64-linux-android    -> 0 warning
cargo clippy -p core-updater --all-targets --offline --target x86_64-linux-android     -> 0 warning
```

### 6.2 WSL Ubuntu-24.04（`~/pc13a-native`，Linux 原生盘）

```
rsync -a --delete --exclude target --exclude node_modules --exclude .git \
      /mnt/c/.../workbuddy-pc13a-fix1/ ~/pc13a-native/
sha256sum 校验：core_version.rs / core_version/tests.rs / Cargo.lock 与源逐字节一致

[1/6] cargo fmt --all -- --check                                          fmt-ok
[2/6] cargo clippy --workspace --exclude pcryoxy-app --all-targets
      --all-features -- -D warnings                                       REAL_EXIT=0, 0 error
[3/6] protocol-parser 解耦                                                decouple-ok
[3/6] cargo test --workspace --exclude pcryoxy-app                        REAL_EXIT=0
                                                                         332 passed / 0 failed / 31 ignored
[4/6] generate_types --check ui/src/api/generated.ts                      REAL_EXIT=0
[build-linux]                                                             REAL_EXIT=0
```

`[3/6]` 逐 crate：

```
core-ir        9 + 20 (contracts/ir)
core-updater   49          <- Linux 比 Windows 多 4 项 #[cfg(unix)]
engine-sched   26 + 1 ignored
daemon-server  7 + 4 + 1 + 1 ignored
plugin-sdk     9
plugin-xray    69 + 6 ignored / 9 ignored / 11 ignored
protocol-parse 29
runtime-host   101
secure-store   7 + 3 ignored
```

`[build-linux]`：

```
libcore_ir / libplugin_sdk / libsecure_store / libprotocol_parser / libplugin_xray /
libengine_scheduler / libcore_updater / libruntime_host / pcryoxy-daemon   全部 OK（sha256sum -c）
Verified Geo base: geo-20261129235146-ae3b02e85eb67a54 (9884603 bytes)
Clean Linux artifacts staged at: ~/pc13a-native/dist/linux-x86_64-unknown-linux-gnu
```

与四轮数值一致（9 产物全过、Geo 9,884,603 字节），本轮改动未影响产物清单。

### 6.3 WSL 未能原生执行的三段

前端 typecheck/Vite build、proto 锁、Gitleaks 需 Linux 原生 node（含 protoc、gitleaks）。WSL 内无这三者，无免密 sudo；Windows 版 `node.exe` 报 `process.platform=win32`，不能驱动 Linux 侧 esbuild/rollup。三段以 §6.1 同一棵树（指纹见送审件 §2）的 Windows 结果为准，**未声称已在 WSL 通过**。

### 6.4 本轮两处操作顺序坑（自省）

`rsync -a` 保留源权限，把 `/mnt/c` 的 `0o777` 带到了原生盘，结果 `secure-store` 的 3 个 `linux_tests` 依旧 `PermissionDenied`（`linux_tests.rs:15` → `Linux::initialize`），因为 `check_directory()` 要求祖先 `mode & 0o022 == 0`。规范化后才复现四轮的 7/7：

```
find . -path ./target -prune -o -type d -print0 | xargs -0 chmod 755
cargo test -p secure-store --lib   -> 7 passed; 0 failed; 3 ignored
```

但同一步 `chmod 644` 连 `tools/build-linux` 的可执行位一起剥掉了，`./tools/build-linux` 直接 `Permission denied`（exit 126）。`git ls-files -s` 显示该文件模式为 `100755`，`chmod 755` 恢复后正常。教训：同步到原生盘后**先按 git 记录的模式还原可执行位**，再规范化其余权限。

初次 `build-linux` 还报 `Pinned Geo base is missing or invalid`（exit 30），原因是 `PCRYOXY_GEO_DIR` 默认指向 WSL 侧 `~/.agent-tools/cache/pCryoxy/geo-<tag>`，该缓存只存在于 Windows 侧。复制过去（12,978,051 字节，与源一致）后通过。

## 7. 未做的事

- 未合 `main`，未改任务卡状态。
- 未在 Android 上做交叉链接，只跑 Clippy（沿用既往口径）。
- 未清理 `~/pc13a-native`（供下一轮复跑）；`dist/`、`target/` 只在该临时树内，未进仓库。
