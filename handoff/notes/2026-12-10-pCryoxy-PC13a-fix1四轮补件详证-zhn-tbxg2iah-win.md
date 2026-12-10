---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: evidence
---

# PC-13a-fix1 四轮补件详证

## 1. 本轮范围

第三轮终审结论：D2、D3 闭合；D1 一项 P1 加两处相邻分支需收口。本轮只动 D1，D2/D3 代码保持三轮形态不变。

四项要求原文要点：

1. 「请在常规对账确认可安全恢复后、解除阻断前清理 `.pending`，并补测『重启 → 恢复 → 重试首次安装成功』。」
2. 「只有明确的 `NotFound` 才能据此退役发布记录。状态未知时应保留记录并维持阻断。」
3. 「若上次恢复已经删掉目录、但在同步 `versions/` 前失败，下次恢复会因路径已不存在而跳过同步。退役发布记录前仍须确认这次目录删除已持久化。」

## 2. 逐条实现与证据

### 2.1 P1：`.pending` 残留解除阻断

**缺陷链**：`Store::write` 用 `control("{name}.pending")` + `create_new` + `replace()`。中断后盘上只有 `publish.json.pending`。`open()` 把它计入 `blocked`，但 recover 的发布窗分支以**完整** `publish.json` 为键（`store.read::<PersistedPublish>` 返回 `None`），而 `clear_core_pending()` 只清 `current.json.pending` / `transaction.json.pending`，从不覆盖 publish。于是 `recover()` 报成功、解阻断、`.pending` 仍在；下一次发布 `create_new` 同路径直接失败。

**修复**：新增 `clear_publish_pending()`，并在**每个解阻断点之前**调用：

- 「无核心」`Ok(None)` 路径
- 「已有核心」成功路径
- 事务分支三处成功点（`restored_state`、候选可用、回落旧版）
- `execute_journaled_transition` 的 `RolledBack` 与已提交两条出口

`retire_publish_record()` 改为「删记录 + 清 pending」，保证两者不脱节。

**回归用例**：`interrupted_publish_intent_write_is_cleared_and_first_install_retries`
盘面只写一个截断的 `{"operationId":"op_pending"`，断言：`open()` 阻断 → `recover()` 返回 `Ok(None)` → `.pending` 已消失 → 同一管理器 `apply("op_retry")` 得 `Outcome::Applied` → 再次重启不阻断、无残留。

**反向对照**：删掉 `Ok(None)` 路径上的 `clear_publish_pending()?;`，用例在断言行失败：

```
thread '...interrupted_publish_intent_write_is_cleared_and_first_install_retries'
panicked at tests.rs:2993:5:
recover() must clear publish.json.pending before lifting the block
test result: FAILED. 0 passed; 1 failed
```

### 2.2 状态未知不得视作不存在

**缺陷链**：`publish_directory_landed()` 原实现 `fs::symlink_metadata(final_dir).is_ok()`，把 `PermissionDenied`、I/O 错误与「目录不存在」混为一谈。权限错误会被读成「移动没发生」，于是删掉发布记录、解除阻断，本管理器的下一次操作就能覆盖待恢复意图。

**修复**：

```rust
fn publish_directory_landed(final_dir: &Path) -> CoreResult<bool> {
    match fs::symlink_metadata(final_dir) {
        Ok(_) => Ok(true),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(false),
        Err(e) => Err(CoreError::from(io_error(e))),
    }
}
```

`apply()` 的发布失败分支改成三臂 `match`：`Ok(false)` 才删记录；`Ok(true)` 保留；`Err(state_error)` 置 `self.blocked = true`、清理暂存目录后返回错误，使阻断保持。

**证据**：`publish_record_is_kept_when_move_landed_but_sync_failed` 内含三态断言（存在=land、`NotFound`=未发布、权限拒绝=未知）。未知态用 `#[cfg(unix)]` 构造：父目录置 `0o600`（无搜索位），`publish_directory_landed` 必须返回 `Err`。Windows 无法区分（`file/child` 也返回 `NotFound`），故该断言只在 Unix 编译。

**反向对照**：把实现改回 `Ok(fs::symlink_metadata(final_dir).is_ok())`，WSL 上失败：

```
panicked at tests.rs:2798:9:
a permission-denied lookup must be reported as unknown state, not as 'not published'
test result: FAILED. 0 passed; 1 failed
```

### 2.3 目录已删仍须确认持久化

**缺陷链**：上一轮把 `storage::sync_dir(&self.store.root.join("versions"))` 放在 `if stale.exists()` 内部。若上一次恢复已删目录、但在同步前失败，下次恢复因路径不存在而**整段跳过**，于是在未持久化的 unlink 上退役记录；掉电后目录条目可能复活，指向一个已退役的意图。

**修复**：把 `sync_dir` 移出 `exists()` 判断，置于该分支末尾，并保留注释说明「无论本次删除还是续跑都要同步」。`sync_dir` 本身幂等。

**回归用例**：`recovery_confirms_directory_durability_even_when_the_version_dir_is_already_gone`（`#[cfg(unix)]`）

盘面：先真实安装一个稳定版（`op_stable`），再写入一个指向**另一个**候选（RC）的发布记录，其目录已被删除 —— 正是「删了目录、没同步」的重启态。

注入点选择说明：早先版本把 `0o300` 施加在 `open()` 之前，结果 `open()` 自己 `read_dir(versions)` 先失败，新旧实现错误码相同、无区分度（该版本在旧代码下也「通过」，已被弃用）。现改为：先 `open()`（此时还有读权限），再设 `0o300`，再 `recover()`。同时盘面已有 `current.json`，恢复走「已有核心」路径而不走首装路径，`read_dir(versions)` 不再介入，`0o300` 只让 `sync_dir` 的 `File::open` 失败。

断言：`recover()` 必须 `Err(InternalError)`；`publish.json` 仍在；`mgr.is_blocked()` 仍为真。随后恢复权限，同一管理器再次 `recover()` 应返回 `Some(稳定版)`、记录消失、RC 目录不存在、稳定版目录仍在；最后 `apply("op_rc")` 应成功。

**反向对照**：把 `sync_dir` 移回 `if stale.exists()` 内，WSL 上失败：

```
panicked at tests.rs:3054:18:
retiring the record without confirming the deletion is durable must fail:
an already-removed directory still needs its parent synced
test result: FAILED. 0 passed; 1 failed
```

## 3. 证据同一棵树

```
git log --oneline e19021d..HEAD              -> d817473 仅一行
git rev-list --parents -n 1 d817473          -> d817473 e19021d
git diff e19021d..d817473 --name-only        -> core_version.rs, core_version/tests.rs
git diff --check e19021d..d817473            -> 通过
git rev-list --parents -n 1 7050977          -> 7050977 d817473 8656fbb
git rev-parse 7050977^{tree}                 -> ebbaba643cbb60982090df00b21b0e3342c1fdfa
git diff 8656fbb..7050977 --name-only        -> 两白名单文件 + lib.rs
```

`lib.rs` 的三行差异来自主卡 `e19021d`（把 `pub mod core_version;` 从注释改为真实声明），不属于本轮返修提交；返修提交本身严格两文件。

## 4. 门禁与实跑

```
pwsh tools/check-all.ps1 -GitRange 8656fbb..7050977
  [1/7] rustfmt            OK
  [2/7] TS DTO 零漂移       OK
  [3/7] 前端 typecheck+build OK
  [4/7] Clippy all targets  OK
  [5/7] 协议解耦 + workspace 测试 OK
  [6/7] proto 描述符/RPC 锁  OK（9 proto / 3 TS / 31 方法）
  [7/7] Gitleaks            OK（2 commits，无泄漏）
ALL CHECKS PASSED (exit 0)
```

- Windows（host，rustc 1.100.0）：`core-updater` 44/44；`engine-scheduler` 26/26 + 1 ignored。
- WSL Ubuntu-24.04（原生 rustc 1.100.0，zigcc clang 21.1.0 / glibc 2.39 作 linker）：`core-updater` 48/48（多出的 4 项为 `#[cfg(unix)]`）。
- 严格 Clippy `--all-targets -- -D warnings`：host 0 警告；`aarch64-linux-android` 0 警告；`x86_64-linux-android` 0 警告。

期间修掉两处只有 Linux/Android 才暴露的问题：`needless_borrows_for_generic_args`（`versions.join(&stable.version_id().unwrap())`）。

## 5. 订正与自省

- **订正**：三轮送审提示词曾称「`8656fbb..6e18d7b` 含 15 个 PC-21a 文件，应按 `e19021d..f23c264` 判白名单」。评审独立核对后指出该区间实为 PC-13a 三个白名单文件。该错误表述仅出现在对话提示词中，交接文件本身未含此说法；本轮据此更正。
- **自省**：本轮第一版「目录已删」用例在旧代码下也通过，属无效对照。原因是注入点同时命中 `read_dir`，错误码与修复版一致。教训：注入必须只落在一个分支上，且要先确认「撤修复后必然失败」再采信结果。
- 仍不合并 `main`、不修改任务卡状态，卡面保持原状态。

## 6. 门禁补测实测（2026-12-10 13:20–13:35 UTC+8）

初版交接里 Windows 与 WSL 只引用了「作者实测」，评审据此无法复核。本节为人类要求补测后在本机的实跑记录。

### 6.1 Windows（`tools/check-all.ps1`，7 段）

```
Set-Location C:/Users/Zhn_X/source/pCryoxy.wt/workbuddy-pc13a-fix1   # 集成候选 7050977
& .\tools\check-all.ps1 -GitRange 8656fbb..7050977
  [1/7] Checking Rust formatting...                                  OK
  [2/7] Verifying generated TypeScript DTO contract (zero drift)...  OK
  [3/7] Running frontend typecheck (including tests/contracts) and Vite build... OK
  [4/7] Running Clippy across workspace (all targets & features, locked offline)... OK
  [5/7] Verifying protocol-parser decoupling & running workspace tests... OK
  [6/7] Verifying Protobuf descriptor and RPC lock...                OK
  [7/7] Running Gitleaks secret scan...                              OK
ALL CHECKS PASSED (exit 0).
EXITCODE=0
```

`[5/7]` 内各 crate 结果：`contracts/ir` 20、`core-updater` 44、`engine-scheduler` 26＋1 ignored、`daemon-server` 7＋4＋1＋1、`plugin-sdk` 10、`plugin-xray` 69＋6 ignored、`protocol-parser` 29、`runtime-host` 118、`secure-store` 1＋7（Windows 侧 linux_tests 不编译）。

`[6/7]` 输出：`verified 9 proto and 3 TypeScript file digests, descriptor, and 31 RPC methods`。
`[7/7]`：working-tree / staged 各 0 commits（无差异），区间 `8656fbb..7050977` 扫描 2 commits、245,813 字节，`no leaks found`。

### 6.2 WSL Ubuntu-24.04 原生（`tools/check-all`，6 段 + build-linux）

WSL 内工具盘点：`gitleaks`、`protoc`、`node` 均 MISSING，`cargo`/`rustc` 仅在 `~/.cargo/bin`（需显式加 PATH）；`sudo` 需密码，无法 apt 安装。

`[2/6]` 首次在 `/mnt/c` 下用 `--offline` 失败：`failed to download aead v0.5.2`（WSL 的 `~/.cargo` 无该 crate 缓存）。去掉 `--offline` 后正常拉取并通过。

已通过的段：

```
[1/6] cargo fmt --all -- --check                       FMT_OK
[2/6] cargo clippy --workspace --exclude pcryoxy-app
      --all-targets --all-features -D warnings          0 警告，Finished
[3/6] protocol-parser 解耦检查                          decoupling OK
[3/6] cargo test --workspace --exclude pcryoxy-app     全绿，0 失败
[4/6] generate_types --check ui/src/api/generated.ts    零漂移
[build-linux]                                           9 产物 SHA256 全 OK
```

`[3/6]` 各 crate：`contracts/ir` 20、`core-updater` **48**（比 Windows 多 4 个 `#[cfg(unix)]`）、`engine-scheduler` 26＋1 ignored、`daemon-server` 7＋4＋1＋1、`plugin-sdk` 10、`plugin-xray` 69＋6 ignored＋9＋11 ignored、`protocol-parser` 29、`runtime-host` 118、`secure-store` **7＋3 ignored**。

`[build-linux]`（`PCRYOXY_GEO_DIR` 指向 Windows 侧缓存 `geo-20261129235146`）：

```
libcore_ir.rlib, libplugin_sdk.rlib, libsecure_store.rlib, libprotocol_parser.rlib,
libplugin_xray.rlib, libengine_scheduler.rlib, libcore_updater.rlib, libruntime_host.rlib,
pcryoxy-daemon                                       全部 OK（sha256sum -c 通过）
Verified Geo base: geo-20261129235146-ae3b02e85eb67a54 (9884603 bytes)
Clean Linux artifacts staged at: ~/pc13a-native/dist/linux-x86_64-unknown-linux-gnu
```

### 6.3 WSL 未能原生执行的三段及理由

`[5/6]` 前端 typecheck/Vite build、`[6/6]` proto 锁、Gitleaks 扫描需要 Linux 原生 node（含 protoc、gitleaks 二进制）：

- WSL 内无 node；可见的只有 Windows 版 `node.exe`（`/mnt/c/.../node/versions/22.23.4-6/node.exe`），在 Linux 下执行报 `process.platform = win32`，无法驱动 esbuild/rollup 的 Linux 二进制。
- 无免密 sudo，不能在 WSL 内 apt 安装 node/protoc/gitleaks；按规则未擅自申请权限或安装工具链。
- 结论：这三段以 §6.1 同一棵树的 Windows 结果为准（该树与原生树内容指纹一致，见 §6.4）。

### 6.4 两棵树的内容指纹对齐

```
e0a5bacd5aa7db4ec36e0f55901b41551ebb4dea5841c5a60835292f4a6f9471  core_version.rs
e4d06e8af8e4196a2f46ba4ea9a4c5c9f9dbb50c208ec7bfbb08a134aa7dc4cc  core_version/tests.rs
e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78  Cargo.lock
```

`/mnt/c` 工作树与 `~/pc13a-native` 三处逐字节相同。实测全程 `git status --porcelain` 为空，HEAD 仍为集成候选 `7050977`；补测未改动仓库任何文件。`dist/` 与 `target/` 只存在于 Linux 原生临时树，未进仓库；临时树已清理。

### 6.5 环境限制（重要，影响 WSL 结论适用性）

`secure-store` 的 3 个 `linux_tests` 在 `/mnt/c` 上全部 `PermissionDenied`，失败点统一是 `linux_tests.rs:15` 的 `Linux::initialize(&root)`：

- `/mnt/c` 是 WSL 的 9p 挂载盘，目录模式恒为 `0o777`（实测 `stat` 得 `0o40777`，原生盘为 `0o40755`）；`chmod 600` 在该盘上不生效（实测仍为 `rwxrwxrwx`），原生盘生效。
- `Linux::check_directory()` 要求祖先目录 `mode & 0o022 == 0`（group/other 无写权限），9p 挂载点必然不满足。
- **不是代码缺陷**：把整棵树复制到 `~/`（`0o755`/`0o750`）后，同一批用例 **7/7 通过、3 ignored、0 失败**。
- 因此后续 WSL 实跑一律使用 Linux 原生盘上的副本，不要直接在 `/mnt/c` 上跑 `check-all` 的测试段，否则会把环境限制误判为代码缺陷。
