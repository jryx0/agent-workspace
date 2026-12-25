---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 写锁失败调用栈取证完成：PAR_R4 定位 lifecycle.rs:77:18；待 #g-review 裁定）
---

# 09 · PC-09-fix2 · Linux 写锁失败调用栈取证详证

- **依据与身份**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify`；依所有者 `2026-12-25 11:52 UTC+8` 指令与 `28e7f5a`（续 `ec0bc8f`、`0592385`、`88437d6`、`95e196b`、`6eb9949`、`1ed8ccb`），口令按 R1 脱敏，未引用 06/08，未改产品、测试或任务卡，未接管 `#pc09-b8-03`。
- **平台与隔离环境**：Hyper-V 原生 `ubuntu-24045-server`（Ubuntu 24.04.5 LTS，`Linux 6.8.0-155-generic x86_64`，`glibc 2.39`，`nproc=8`，`zhn-vu`）；离线 `rustc/cargo 1.100.0` + `zig 0.16.0`（`-target x86_64-linux-gnu.2.39`），`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN=UNSET`、`RUST_BACKTRACE=full`（仅测试进程设置）。隔离根目录 `~/pc09-linux-verify` 与 `home`/`tmp`/`xdg-*` 均自建即 `0700`。`913810a` 五文件跑前后 SHA-256 与 `6eb9949` 一致。

## 一、实测轮次与并发设置

先执行 `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle --no-run`（退出码 `0`，耗时 `28541 ms`）。`lifecycle` 共 4 个测试，未显式传 `--test-threads`（默认并行上限受 `nproc=8` 与测试数 4 约束）。

| 阶段 | 命令 | 退出码 | 通过/失败/忽略/过滤 | 耗时 |
|---|---|---:|---|---:|
| 精确单例 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- another_process_cannot_take_or_remove_the_writer_lock --exact --nocapture` | 0 | `1/0/0/3` | 249 ms（0.00s） |
| 默认并行 R1 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `4/0/0/0` | 540 ms（0.45s） |
| 默认并行 R2 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `4/0/0/0` | 637 ms（0.55s） |
| 默认并行 R3 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `4/0/0/0` | 631 ms（0.55s） |
| **默认并行 R4** | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | **101** | **`3/1/0/0`** | 652 ms（0.55s） |

## 二、`PAR_R4` 完整原始输出与调用栈

```text
running 4 tests
test writer_guard_and_std_try_lock_are_mutually_exclusive ... ok
test damaged_pointer_and_orphaned_vault_are_never_reinitialized ... ok
test another_process_cannot_take_or_remove_the_writer_lock ... FAILED
test recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind ... ok

failures:

---- another_process_cannot_take_or_remove_the_writer_lock stdout ----
pcryoxy-daemon: errors.permission_denied

thread 'another_process_cannot_take_or_remove_the_writer_lock' (70033) panicked at crates/daemon-server/tests/lifecycle.rs:28:13:
fixture writer lock
stack backtrace:
   0:     0x55ace97d8121 - std[c60ef17cbf7de79f]::backtrace_rs::backtrace::libunwind::trace
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/../../backtrace/src/backtrace/libunwind.rs:117:9
   1:     0x55ace97d8121 - std[c60ef17cbf7de79f]::backtrace_rs::backtrace::trace_unsynchronized::<std[c60ef17cbf7de79f]::sys::backtrace::_print_fmt::{closure#1}>
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/../../backtrace/src/backtrace/mod.rs:66:14
   2:     0x55ace97d8121 - std[c60ef17cbf7de79f]::sys::backtrace::_print_fmt
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/sys/backtrace.rs:74:9
   3:     0x55ace97d8121 - <<std[c60ef17cbf7de79f]::sys::backtrace::BacktraceLock>::print::DisplayBacktrace as core[62e902411887be45]::fmt::Display>::fmt
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/sys/backtrace.rs:44:26
   4:     0x55ace97ef50a - <core[62e902411887be45]::fmt::rt::Argument>::fmt
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/core/src/fmt/rt.rs:152:76
   5:     0x55ace97ef50a - core[62e902411887be45]::fmt::write
   6:     0x55ace97dd13c - core[62e902411887be45]::io::write::default_write_fmt::<alloc[2a0ada2ddd1fabff]::vec::Vec<u8>>
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/core/src/io/write.rs:402:11
   7:     0x55ace97dd13c - <alloc[2a0ada2ddd1fabff]::vec::Vec<u8> as core[62e902411887be45]::io::write::Write>::write_fmt
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/core/src/io/write.rs:335:13
   8:     0x55ace97aec56 - <std[c60ef17cbf7de79f]::sys::backtrace::BacktraceLock>::print
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/sys/backtrace.rs:47:9
   9:     0x55ace97aec56 - std[c60ef17cbf7de79f]::panicking::default_hook::{closure#0}
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/panicking.rs:289:27
  10:     0x55ace97ce2c9 - std[c60ef17cbf7de79f]::panicking::default_hook
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/panicking.rs:313:9
  11:     0x55ace8dc3a00 - <alloc[2a0ada2ddd1fabff]::boxed::Box<dyn for<'a, 'b> core[62e902411887be45]::ops::function::Fn<(&'a std[c60ef17cbf7de79f]::panic::PanicHookInfo<'b>,), Output = ()> + core[62e902411887be45]::marker::Send + core[62e902411887be45]::marker::Sync> as core[62e902411887be45]::ops::function::Fn<(&std[c60ef17cbf7de79f]::panic::PanicHookInfo,)>>::call
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/alloc/src/boxed.rs:2409:9
  12:     0x55ace8dc3a00 - test[a219e1e8d32224be]::test_main_inner::{closure#0}
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/test/src/lib.rs:137:21
  13:     0x55ace97ce5f2 - <alloc[2a0ada2ddd1fabff]::boxed::Box<dyn for<'a, 'b> core[62e902411887be45]::ops::function::Fn<(&'a std[c60ef17cbf7de79f]::panic::PanicHookInfo<'b>,), Output = ()> + core[62e902411887be45]::marker::Send + core[62e902411887be45]::marker::Sync> as core[62e902411887be45]::ops::function::Fn<(&std[c60ef17cbf7de79f]::panic::PanicHookInfo,)>>::call
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/alloc/src/boxed.rs:2409:9
  14:     0x55ace97ce5f2 - std[c60ef17cbf7de79f]::panicking::panic_with_hook
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/panicking.rs:819:13
  15:     0x55ace97aed34 - std[c60ef17cbf7de79f]::panicking::panic_handler::{closure#0}
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/panicking.rs:678:13
  16:     0x55ace97a75b9 - std[c60ef17cbf7de79f]::sys::backtrace::__rust_end_short_backtrace::<std[c60ef17cbf7de79f]::panicking::panic_handler::{closure#0}, !>
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/sys/backtrace.rs:182:18
  17:     0x55ace97afcad - __rustc[45371133cddedda4]::rust_begin_unwind
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/std/src/panicking.rs:676:5
  18:     0x55ace97efd2c - core[62e902411887be45]::panicking::panic_fmt
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/core/src/panicking.rs:80:14
  19:     0x55ace89b46a5 - <lifecycle[ce87bf5b16d3273c]::Fixture>::lock::{closure#0}
                               at /home/zhn-vu/pc09-linux-verify/src/crates/daemon-server/tests/lifecycle.rs:28:13
  20:     0x55ace896cf43 - <core[62e902411887be45]::result::Result<daemon_server[eb51bc6e6a6300bd]::storage::WriterGuard, plugin_sdk[5006646ee1098548]::public_dto::ErrorCode>>::unwrap_or_else::<<lifecycle[ce87bf5b16d3273c]::Fixture>::lock::{closure#0}>
                               at /rustc/0ef1bc386059596dada8fb65b50425aab2ea637a/library/core/src/result.rs:1619:23
  21:     0x55ace895dad2 - <lifecycle[ce87bf5b16d3273c]::Fixture>::lock
                               at /home/zhn-vu/pc09-linux-verify/src/crates/daemon-server/tests/lifecycle.rs:26:39
  22:     0x55ace895c7be - lifecycle[ce87bf5b16d3273c]::another_process_cannot_take_or_remove_the_writer_lock
                               at /home/zhn-vu/pc09-linux-verify/src/crates/daemon-server/tests/lifecycle.rs:77:18
  23:     0x55ace89b0537 - lifecycle[ce87bf5b16d3273c]::another_process_cannot_take_or_remove_the_writer_lock::{closure#0}
                               at /home/zhn-vu/pc09-linux-verify/src/crates/daemon-server/tests/lifecycle.rs:71:59
```
（后接标准库 `test::run_test_in_process` / `thread_start` 帧 24–46；退出码 `101`。）

## 三、调用点映射与清理结果

- `crates/daemon-server/tests/lifecycle.rs:73`（`let guard = fixture.lock();`）、`L74`（`failed_with(fixture.run(), "permission_denied");`）、`L75`（`assert!(fixture.0.root.join(".writer.lock").is_file());`）及 `L76`（`drop(guard);`）均已执行完毕，**第 22 帧明确位于 `L77:18` `drop(fixture.lock());`**。
- VM `~/pc09-linux-verify` 与宿主机临时区均已彻底清理，跑前后 `~`、`/tmp`、`ps -u zhn-vu`、`ss -xl` 及 `~/source/pCryoxy` 均零残留、零改动。
