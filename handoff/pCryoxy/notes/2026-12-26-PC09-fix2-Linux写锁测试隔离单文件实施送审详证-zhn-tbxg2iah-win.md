---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 Linux 写锁测试隔离单文件实施送审详证

2026-12-27 00:00 UTC+8。依据 `83b4906` 第 22–56 行、`G 0fefa6c` 及所有者 2026-12-26 23:52 UTC+8 单文件写权批准，完成 `crates/daemon-server/tests/lifecycle.rs` 单文件实施与本地静态校验，未触碰任何其他文件、分支或历史工作树。

## 1. 基线与提交信息

- **本地工作树与分支**：`~/source/pCryoxy.wt/antigravity-pc09-fix2`，`agent/antigravity/pc09-fix2`（仅本地提交，未推送）
- **父提交**：`250deecfadb2354e54d512e56c542f1e030e65ad`
- **新提交**：`c1612fbd890a47a959204100031ba9b1ec006c83`（带 `by antigravity@zhn-tbxg2iah-win~zhn-x-w` 与 `Agent: antigravity` trailer）
- **新树**：`6dd37160b91d67e2167dfcde408367ce59922410`
- **与 Gitee main `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树**：`45b3d7d92ff963eaf69348bdec6fa59ca3c50ea9`（`git merge-tree --write-tree` 退出码 `0`）
- **单文件差异**：`crates/daemon-server/tests/lifecycle.rs | 962 ++++++++++++++++++++++++++++----`（仅 1 文件）
- **文件 SHA-256**：
  - 改前：`e3ea8ee0dfa4f18260b8f7b9fb94d967d24cdd978932d0c4f9863190ad58795a`
  - 改后：`2462d49be89b4e223578640d524cf3486da6db283067176330cde6304deb1ca3`

## 2. 对照 `83b4906` 与 `G 0fefa6c` 的实施要点

1. **进程内唯一静态门与派生覆盖**：Linux 下在 `linux_lock_gate` 定义唯一静态 `std::sync::RwLock<()>`，中毒直接 `panic` 不绕过。`Fixture::new` 在 Linux 下使用进程号加单调递增序号避免同进程复用根。`Fixture::run` 统一委托 `run_with_hooks`，先构造命令再在 `output()` 前取写侧，保持至 `output()` 返回并回收子进程后先释门再 `unwrap`，覆盖原第 74、87、93、206 行。不改生产锁，不倒填 `errno`。
2. **两处释放测量与身份/错误断言**：
   - `PreparedAnotherProcessRelease`：在读侧外完成独立派生拒绝与初始 `(dev, ino)` 记录；取读侧后紧接 `drop(guard)` 与 `drop(fixture.lock())`，随后复核 `!is_symlink && is_file && nlink == 1` 及 `(dev, ino)` 不变再退读侧。
   - `PreparedStdTryLockRelease`：先核首次 `TryLockError::WouldBlock` 与 `(dev, ino)`；取读侧后紧接 `drop(guard)` 与一次 `lock_file.try_lock()`，以 `matches!(WriterGuard::acquire(&self.fixture.0), Err(ErrorCode::PermissionDenied))` 核反向错误，复核 `(dev, ino)` 一致后先关文件再退读侧。
   - 两处 `drop(guard)` 到重取之间无同步、探针、日志、等待或重试；`#[cfg(not(target_os = "linux"))]` 路径与 Windows 断言零改动。
3. **重绑分段驱动**：Linux `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind` 初探在释放前取读侧、释放后退门；三轮复用同一 `current_thread` runtime，每轮首段 `block_on` 完成空连接与请求响应后退出异步上下文，同步外层持读侧发 `stop` 并驱动第二段 `block_on`（内建原 10 秒 `timeout` 等待同一 `JoinHandle`），成功后退读侧再关连接；标准库守卫不跨 `await`、不压 lint、不嵌套 runtime；末轮后第 206 行在读侧外走写侧派生。
4. **交错与双读验证用例**：新增 `linux_lock_gate_blocks_release_during_spawn_and_allows_unrelated_work`、`linux_lock_gate_blocks_spawn_during_both_release_measurements`、`linux_lock_gate_allows_concurrent_readers_and_unrelated_work`，全部复用唯一静态门、真实入口、独立夹具根、有期限通道、原子序号与无关夹具文件操作；双读探测采用 `try_acquire_release_read()` 并在遇排队写者时立即释放首读不死等，失败或超时先解除阻塞并 `join` 全部线程再判败。

## 3. 真实执行命令与退出码（`RUSTUP_AUTO_INSTALL=0`，离线锁版本）

- `rustfmt --edition 2024 --check crates/daemon-server/tests/lifecycle.rs`：退出码 `0`
- `cargo check -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-pc-windows-msvc`：退出码 `0`
- `cargo check -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-unknown-linux-gnu`：退出码 `0`
- `cargo clippy -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-pc-windows-msvc -- -D warnings`：退出码 `0`
- `cargo clippy -p pcryoxy-daemon --test lifecycle --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings`：退出码 `0`
- `git diff --check 250deec..HEAD`：退出码 `0`（UTF-8 无 BOM、`CRLF=0`、末尾 LF）
- `gitleaks dir crates/daemon-server/tests/lifecycle.rs --no-banner` 与 `gitleaks git . --log-opts="250deec..HEAD" --no-banner`：均退出码 `0`（0 leaks）

## 4. 未执行与阻断项

- **未执行 `cargo test`**：按本次授权边界，未在 Windows 或 Linux 运行任何测试，未访问验证机或真实核心。
- **未推送/合入/结卡/部署**：`agent/antigravity/pc09-fix2` 仅存在本地，待 `#g-review` 复审与所有者另批传递新树后交 `#pc09-linux-verify` 独立复验（编译、`fmt`、严格 Clippy、两精确单例、默认并行整组、刻意交错、三轮重绑、阻塞排空与外层专属进程组清场）。Linux P1 保留至新证据通过 `#g-review` 复审。
- **其他边界不变**：Windows 四例技术收件与书面纠正不变（不重跑、不查凭据）；带核心生产矩阵、统一门禁缺本地前端依赖、`H` 交还与 `06` 冻结均待独立处理。
