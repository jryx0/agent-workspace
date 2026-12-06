---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-fable-5.2（Anthropic，终审）
date: 2026-12-06
status: 终审详证（结论：不通过）
---

# PC-00b-gate1 终审详证

对应[终审退回](../2026-12-06-pCryoxy-PC00b-gate1终审退回-zhn-tbxg2iah-win.md)。被审 `81cfce7dc36bbb4aed89a01f9477f321abdc4ccd`，基座 `53bda7d64776cc42fd26d32d5603eda42b7283f4`（`origin/main` 未前进）。时间为 2026-12-06 09:52～10:45 UTC+8 本机实跑。

## 1. 环境与防撞

- 模型核对：本地会话记录中本轮调用为 `claude-fable-5.2`；作者送审 handoff 标注 `gpt-6.2-sol`。
- `startup-check.sh --project pCryoxy`：规范 v3.0.12、压缩锁未占用、共享仓干净、工具基线通过、pCryoxy 无挂起。持 `git.lock` 执行共享仓 `pull --rebase`（已最新，`461ef93`）和项目仓 `git fetch origin`。
- 审查树两棵，均为 detached `81cfce7`，各有自己的 `target`：
  - A：`~/source/pCryoxy.wt/review-pc00b-gate1-94818929`，装有前端依赖（此前经人类授权 `corepack pnpm install --frozen-lockfile --offline`，80 复用、0 下载）。
  - B：`~/source/pCryoxy.wt/review-pc00b-gate1-94818929-b`，无 `node_modules`。
- 每次启动 cargo 或测试程序前检查 Windows 与运行中的 WSL 无 `cargo`、`rustc`、`clippy-driver`、`secure_store-*`。09:57 发现 PC-18b 作者在跑 `cargo test -p pcryoxy-daemon --test thin_client`，我等它结束后才开始，未结束任何他人进程。
- Rust 环境：`CARGO_HOME`、`RUSTUP_HOME` 指向 `~/.agent-tools/runtimes/rust/`，`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，命令带 `--locked --offline`。

## 2. 两棵树并发跑真实测试（R1 的证据）

做法：两棵树各自 `cargo test -p secure-store --locked --offline --no-run`，得到各自的测试程序。用 Python `subprocess.Popen` 同时启动两个程序，工作目录分别是各自的 `crates\secure-store`（与 cargo 运行测试时相同），等两者结束后读退出码和 `FAILED` 行。测试只触及 `pCryoxy/pc03-test/`、`pCryoxy/pc03-test-orphan/`、`pCryoxy/pc03-w4-native/` 三个测试前缀；每组前后用 `cmdkey /list` 核对含 `pc03` 的条目均为 0。

| 组 | 启动参数 | 轮数 | 有失败的轮数 | 失败的测试 |
|---|---|---:|---:|---|
| 只跑 orphan | `--exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis` | 12 | 11 | 全部在 `tests.rs:1073`，一轮中通常只有一棵树失败 |
| 完整测试，第一批 | 无 | 3 | 3 | orphan 3 轮；另有一轮 B 同时失败 `missing_master_key…` 和 `actual_cross_process…` |
| 完整测试，第二批 | 无 | 7 | 6 | orphan 6 轮；其中一轮 B 另失败 `missing_master_key…` |
| 跳过 orphan，第一批 | `--skip orphan_master_key_cleanup` | 3 | 1 | A `ambiguous_paths_and_unprotected_directories_are_refused`，B `actual_cross_process…` |
| 跳过 orphan，第二批 | 同上 | 5 | 0 | 无 |
| 串行对照 | 无，A、B 轮流单独跑 | 8 | 0 | 无，每轮 21 通过 5 忽略，40～41 s |

抓到的报错原文：

```text
thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots, PREFIX).unwrap().is_empty()

thread 'tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision' panicked at crates\secure-store\src\tests.rs:741:5:
assertion `left == right` failed
  left: None
 right: Some(KeyUnavailable)
```

第二条的含义：`tests.rs:739` 删除主密钥成功后，`tests.rs:741` 读取仍然成功。`actual_cross_process…` 和 `ambiguous_paths…` 的两次失败发生在没有保存输出的批次里，报错文本缺失。

排除项：PC-18b 工作树（基座旧锁）下没有 `crates\secure-store\target\pc03-native-fixture.lock`，也没有 secure-store 测试程序，说明这些失败不是旧锁工作树造成的。

## 3. 变异验证

在 A、B 两棵审查树的 `crates/secure-store/src/tests.rs` 把 `:1068-1070` 三行临时改为：

```rust
    let _prefix_guard = TestCredentialPrefixGuard::new(PREFIX);
    let active = Fixture::new_during_exclusive_test(PREFIX);
    let mut orphan = Fixture::new_during_exclusive_test(PREFIX);
```

两树重新编译后同时只跑 orphan 测试 12 轮，0 失败（原代码 11 轮失败）。随后两树 `git restore -- crates/secure-store/src/tests.rs`，`git status --short` 为空，HEAD 仍是 `81cfce7`。没有用这份改动跑完整测试，所以它对第二类失败的作用未验证；按机理它不改变常规夹具的共享持锁，预期无效。

## 4. 锁探针（验收①，不访问凭据）

A、B 各自的测试程序直接运行 `--exact tests::native_fixture_lock_probe --ignored --nocapture`，并给两边设置不同的假 `LOCALAPPDATA` 和 `CARGO_TARGET_DIR`。时间戳为 Unix 纪元毫秒。

```text
[1] exclusive(A) blocks exclusive(B)
  A acquire 1796522427429 | B wait 1796522427497 | A release 1796522430430 | B acquire 1796522430430   blocked 2933 ms
[2] exclusive(B) blocks shared(A)
  B acquire 1796522431453 | A wait 1796522431468 | B release 1796522434453 | A acquire 1796522434453   blocked 2985 ms
[3] shared(A) blocks exclusive(B)
  A acquire 1796522435476 | B wait 1796522435491 | A release 1796522438476 | B acquire 1796522438476   blocked 2985 ms
[4] shared(A) coexists with shared(B)
  A acquire 1796522439499 | B wait 1796522439513 | B acquire 1796522439518 | B release 1796522440518 | A release 1796522442499
[5] after normal exit: B wait 1796522442519 | B acquire 1796522442523
[6] A exclusive held; os.rename(%LOCALAPPDATA%\pCryoxy-tests) -> WinError 5; Stop-Process -Id <A>; B acquired 0.285 s later
[7] lock file retained, size 0, nlink 1; fake LOCALAPPDATA and target directories never created
```

不安全路径（`PC03_FIXTURE_LOCK_MODE=reject-path`，私有临时目录，测后逐项删除）：junction 作祖先、junction 作锁目录、硬链接锁文件均返回 `unsafe native fixture lock path`；锁文件名本身是 junction 返回 `os error 5`；普通目录对照组被接受并创建了锁文件。junction 目标目录无新增文件，硬链接目标内容哈希不变。

## 5. 缺前端依赖（验收②）

在无 `node_modules` 的 B 树执行，PATH 最前放 `corepack`、`pnpm`、`npm`、`npx`、`cargo` 记录桩，`CARGO_HOME`、`RUSTUP_HOME` 指向不存在的目录，`COREPACK_ENABLE_NETWORK=0`、`npm_config_offline=true`。

| 入口 | 退出码 | 提示里的缺失项 | 是否进入任何步骤 |
|---|---:|---|---|
| `pwsh -NoProfile -File tools\check-all.ps1` | 1 | `node_modules\.bin\pnpm.cmd` | 否 |
| Git Bash `sh tools/check-all`（有 `pwsh`） | 1 | `node_modules\.bin\pnpm.cmd` | 否 |
| Git Bash `sh tools/check-all`（PATH 去掉 `pwsh`） | 1 | `node_modules/.bin/pnpm` | 否 |
| WSL `sh tools/check-all` | 1 | `node_modules/.bin/pnpm` | 否 |

四次都打印“先取得授权再执行 corepack pnpm install --frozen-lockfile --offline”。事后 `node_modules`、`ui/dist` 不存在，记录桩日志为空，`git status --short` 为空。

补充实测（卡面范围之外）：在 A 树临时移走 `node_modules\.pnpm\rolldown@1.2.19\node_modules\rolldown`，`node_modules\.bin\pnpm.cmd run build` 退出 1（`ERR_MODULE_NOT_FOUND`）；还原后哈希一致，构建退出 0。

## 6. 统一门禁与其余复跑（验收③）

| 命令 | 结果 |
|---|---|
| A 树 `pwsh -NoProfile -File tools\check-all.ps1 -GitRange 53bda7d..81cfce7` | 退出 0，`[1/7]`～`[7/7]` 全部出现，`ALL CHECKS PASSED`；secure-store 21 通过 5 忽略；Gitleaks 工作区、暂存区 0 泄漏，区间 2 个提交 0 泄漏 |
| WSL `cargo test -p secure-store --locked --offline --target-dir $HOME/.cache/<临时>`，`CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER="env --chdir=<临时>"` | 7 通过 3 忽略 |
| WSL `cargo clippy -p secure-store --all-targets --all-features --locked --offline -- -D warnings` | `Finished`，无告警 |
| Windows 同上，`--target x86_64-pc-windows-msvc` | 退出 0 |
| 同上，`--target aarch64-linux-android`、`--target x86_64-linux-android`（NDK 29.0.14206865） | 均退出 0 |

范围核对：`git diff --stat 53bda7d..81cfce7` 为 5 个文件 +228/-39，全部在白名单内；两个提交作者均为 `zhn-copilot <copilot@zhn-tbxg2iah-win>`；`git diff --check` 退出 0；5 个文件无 BOM、索引与工作区均为 LF。`lib.rs:437-441` 表明 `tests.rs` 仅在 `cfg(all(test, windows))` 下编译，Linux 与 Android 的测试代码未受本卡影响。

## 7. 清理

WSL 临时 target 已删除。记录桩目录、私有链接探针目录已删除。并发失败在 B 树 `crates\secure-store` 下留下的 2 个测试夹具目录（`pc03-test-*.vault`，无重解析点）已删除，对应测试凭据条目为 0。两棵审查树保留待返修复审，跟踪文件干净；`%LOCALAPPDATA%\pCryoxy-tests\pc03-native-fixture.lock` 按设计保留。主工作树、作者工作树、作者分支未改动。
