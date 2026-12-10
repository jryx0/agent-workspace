# PC-13a-fix1 四轮补件送终审

D2、D3 上轮已闭合，本轮只改 D1（一个 P1 + 两个相邻分支）。

**提交**

- 返修 `agent/workbuddy/pc13a-fix1` @ `d817473f4bb447aea50c5c309b8e5b33cb283c89`，父 `e19021dba7d4a6ba247f3e1f4fc818f319af526e`，单原子提交（`e19021d..d817473` 仅一行），`git diff --check` 通过。
- 集成候选 `pc13a-integration-candidate` @ `7050977c0268010dadfde6d43e1149665cfb4067`，双父 `d817473`＋`8656fbb448eb6608a35ca6073fc497a47c08a3ad`，树 `ebbaba643cbb60982090df00b21b0e3342c1fdfa`。
- 白名单仅 `core_version.rs`、`core_version/tests.rs`。候选相对 `8656fbb` 多出的 `lib.rs` 三行来自主卡 `e19021d`（`pub mod core_version;` 转正），非本轮改动。
- 两分支均已推 Gitee。

**三项修复**

1. `.pending` 残留（P1）：`Store::write` 中断后只剩 `publish.json.pending`，`open()` 阻断但清理分支以完整记录为键、`clear_core_pending()` 不覆盖 publish，故 `recover()` 报成功解阻断、文件仍在，下次发布 `create_new` 必败。新增 `clear_publish_pending()` 在全部解阻断点前调用（4 处显式＋`retire_publish_record` 内 1 处）。
2. 状态未知≠不存在：`publish_directory_landed()` 由 `is_ok()` 改为只认 `ErrorKind::NotFound`，其余错误返回 `Err`；`apply()` 发布失败分支改三臂 `match`，`Err` 置 `blocked` 并保留记录。
3. 目录已删仍须持久化：`sync_dir(versions/)` 移出 `if stale.exists()`，续跑亦同步。

**反向对照（三处，撤修复即失败）**

| 注入 | 断言 |
|---|---|
| 删 `Ok(None)` 路径清理调用 | `recover() must clear publish.json.pending…` |
| 改回 `is_ok()` | `a permission-denied lookup must be reported as unknown state`（仅 Unix） |
| `sync_dir` 移回 `exists()` 内 | `retiring the record without confirming…durable must fail` |

第三处首版无区分度：`0o300` 施加在 `open()` 前会先让 `read_dir` 失败、新旧错误码相同。已改为「先装稳定版走已有核心路径，`open()` 后再设 `0o300`」，只命中 `sync_dir`。

**门禁实测（本次本机实跑）**

- Windows `check-all.ps1 -GitRange 8656fbb..7050977`：**7/7 exit 0**，Gitleaks 区间 2 commits 无泄漏；`core-updater` 44、`engine-scheduler` 26+1 ignored、`runtime-host` 118、`plugin-xray` 69+6、`protocol-parser` 29。
- WSL Ubuntu-24.04 原生：fmt OK、全工作区 Clippy 0 警告、解耦 OK、`cargo test --workspace` 0 失败（`core-updater` **48/48**，比 Windows 多 4 个 `#[cfg(unix)]`）、DTO 零漂移 OK、`build-linux` 9 产物 SHA256 全 OK＋Geo 基座 9,884,603 字节。
- 严格 Clippy：host 与 Android arm64/x86_64 均 0 警告。
- WSL 未原生执行：前端构建、proto 锁、Gitleaks —— WSL 无 Linux 原生 node（Windows 版 `node.exe` 报 `platform=win32`）、protoc、gitleaks，且无免密 sudo。以 Windows 同树结果为准。

**请评审知悉**：`secure-store` 3 个 `linux_tests` 在 `/mnt/c`（9p，目录恒 `0o777`、`chmod` 无效）必失败于 `check_directory`（要求祖先 `mode & 0o022 == 0`）；复制到 Linux 原生盘（`~/`，`0o755`）后 **7/7 通过**。两树指纹一致（`core_version.rs` `e0a5bacd…`、`tests.rs` `e4d06e8a…`、`Cargo.lock` `e8518b2c…`）。属挂载语义限制，非缺陷；WSL 复核请在原生盘副本跑测试段。

**订正**：上轮称 `8656fbb..6e18d7b` 含 15 个 PC-21a 文件系有误，该区间实为 PC-13a 三个白名单文件。

实测全程 `git status` 干净、HEAD 仍 `7050977`，未改动仓库。未合 `main`、未标 `done`。
