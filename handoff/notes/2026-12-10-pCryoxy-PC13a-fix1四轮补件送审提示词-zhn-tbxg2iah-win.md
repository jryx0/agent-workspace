# PC-13a-fix1 四轮补件送终审（含 Windows/WSL 门禁实测）

上轮终审把 D2、D3 判为闭合，D1 留有一个 P1 与两个相邻分支。本轮只动 D1，D2/D3 未改。门禁本次已本机实跑。

## 提交结构

- 返修：`agent/workbuddy/pc13a-fix1` @ `d817473f4bb447aea50c5c309b8e5b33cb283c89`，父提交 `e19021dba7d4a6ba247f3e1f4fc818f319af526e`，单个原子提交（`e19021d..d817473` 仅一行）。
- 集成候选：`pc13a-integration-candidate` @ `7050977c0268010dadfde6d43e1149665cfb4067`，双父 `d817473` 与 `8656fbb448eb6608a35ca6073fc497a47c08a3ad`，树哈希 `ebbaba643cbb60982090df00b21b0e3342c1fdfa`。
- 白名单 `e19021d..d817473`：仅 `core_version.rs`、`core_version/tests.rs`，`git diff --check` 通过。
- 集成候选相对 `8656fbb` 会看到 `lib.rs` 三行差异，那是主卡 `e19021d` 把 `pub mod core_version;` 从注释改为真实声明，不属于本轮返修提交。
- 两分支均已推 Gitee。

## 三项修复

### 1. `.pending` 残留（P1）

`Store::write` 走临时文件加 `create_new`，中断后盘上只剩 `publish.json.pending`。`open()` 因此阻断，但发布窗清理以**完整** `publish.json` 为键，`clear_core_pending()` 也只覆盖 `current`／`transaction` 两个变体，从不覆盖 publish。于是 `recover()` 报成功、解除阻断、临时文件仍在，下一次发布 `create_new` 同路径必然失败。

新增 `clear_publish_pending()`，在**每个解阻断点之前**调用：`Ok(None)` 路径、已有核心成功路径、事务分支三处成功点、`execute_journaled_transition` 的 `RolledBack` 与已提交两条出口；`retire_publish_record()` 改为删记录加清 pending，不再分两步。

### 2. 状态未知不得视作不存在

`publish_directory_landed()` 原为 `symlink_metadata(...).is_ok()`，把权限与 I/O 错误读成「目录不存在」。现只认 `std::io::ErrorKind::NotFound` 为不存在，其余错误返回 `Err`；`apply()` 发布失败分支改三臂 `match`——只有 `Ok(false)` 才删记录，`Err` 置 `self.blocked = true` 并保留记录。

### 3. 目录已删仍须确认持久化

上轮把 `sync_dir(versions/)` 放在 `if stale.exists()` 内；若上次恢复删了目录、同步前失败，下次恢复因路径不存在整段跳过，就在未持久化的 unlink 上退役记录。现移出 `exists()` 判断，续跑同样同步。

## 反向对照（三处，撤修复即失败）

| 注入 | 失败断言 |
|---|---|
| 删 `Ok(None)` 路径的 `clear_publish_pending()` | `recover() must clear publish.json.pending before lifting the block` |
| `publish_directory_landed` 改回 `is_ok()` | `a permission-denied lookup must be reported as unknown state`（仅 Unix 编译） |
| `sync_dir` 移回 `exists()` 内 | `retiring the record without confirming the deletion is durable must fail` |

第三处需说明：本轮第一版该用例**无区分度**——`0o300` 施加在 `open()` 之前，`read_dir(versions)` 先失败，新旧错误码同为 `InternalError`，旧代码下用例也「通过」。修正办法是先把盘面做成「已装一个稳定版」，恢复走已有核心路径、不再 `read_dir`，再在 `open()` 之后设 `0o300`，让只有 `sync_dir` 的 `File::open` 失败。已写入详证 §5 自省。

## 门禁实测（本次补测，非沿用作者记录）

### Windows（集成候选树 `7050977`）

```
tools/check-all.ps1 -GitRange 8656fbb..7050977
[1/7] rustfmt                  OK
[2/7] TS DTO 零漂移             OK
[3/7] 前端 typecheck + build    OK
[4/7] Clippy 全工作区           OK
[5/7] 协议解耦 + workspace 测试  OK
[6/7] proto 描述符/RPC 锁        OK（9 proto / 3 TS / 31 方法）
[7/7] Gitleaks                OK（区间 2 commits，245,813 字节，无泄漏）
ALL CHECKS PASSED (exit 0)   ·  $LASTEXITCODE=0
```

各 crate：`core-updater` 44、`engine-scheduler` 26+1 ignored、`runtime-host` 118、`plugin-xray` 69+6 ignored、`protocol-parser` 29、`contracts/ir` 20、`daemon-server` 7+4+1+1、`plugin-sdk` 10。

### WSL Ubuntu-24.04 原生（rustc 1.100.0）

```
[1/6] cargo fmt --all --check                                   OK
[2/6] cargo clippy --workspace --exclude pcryoxy-app
      --all-targets --all-features -D warnings                   0 警告
[3/6] protocol-parser 解耦                                      OK
[3/6] cargo test --workspace --exclude pcryoxy-app              0 失败
[4/6] generate_types --check（DTO 零漂移）                        OK
[build-linux]                                                  9 产物 SHA256 全 OK
```

`core-updater` 在 WSL 为 **48/48**，比 Windows 多 4 个 `#[cfg(unix)]` 用例，正是本轮修复的关键证据；`secure-store` 7+3 ignored、`runtime-host` 118、`plugin-xray` 69+6/9+11 ignored。`build-linux` 的 Geo 基座验证 9,884,603 字节并暂存 `dist/linux-x86_64-unknown-linux-gnu`。

严格 Clippy `-D warnings`：host、`aarch64-linux-android`、`x86_64-linux-android` 均 0 警告。

### WSL 未能原生执行的三段

前端 typecheck/Vite build、proto 锁、Gitleaks。WSL 内无 Linux 原生 node（只有 Windows 版 `node.exe`，在 Linux 下报 `process.platform=win32`，驱动不了 esbuild/rollup 的 Linux 二进制）、无 protoc、无 gitleaks，且无免密 sudo 可安装。这三段以 Windows 同一棵树结果为准。

## 需要评审知悉的环境限制

`secure-store` 的 3 个 `linux_tests` 在 `/mnt/c`（WSL 的 9p 挂载盘，目录恒 `0o777`，`chmod` 不生效）上必定失败于 `Linux::initialize → check_directory`（要求祖先 `mode & 0o022 == 0`）。把整棵树复制到 Linux 原生盘（`~/`，`0o755`）后同一批用例 **7/7 通过、0 失败**。两棵树三处内容指纹逐字节一致：

```
e0a5bacd…  core_version.rs
e4d06e8a…  core_version/tests.rs
e8518b2c…  Cargo.lock
```

这是挂载文件系统语义限制，不是代码缺陷，也不影响本卡结论。后续在 WSL 复核本卡时应在 Linux 原生盘副本上跑测试段，否则会把环境限制误判为缺陷。

## 订正

上轮送审提示词曾称「`8656fbb..6e18d7b` 含 15 个 PC-21a 文件、应按 `e19021d..f23c264` 判白名单」，评审的核对结论是对的：该区间实为 PC-13a 的三个白名单文件。该错误表述只存在于对话提示词，交接文件本身未写入，本轮已更正。

实测全程 `git status --porcelain` 为空，HEAD 仍为 `7050977`，补测未改动仓库任何文件。未合 `main`、未标 `done`，卡面保持原状态。
