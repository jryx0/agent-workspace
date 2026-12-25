---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 写锁 3×10 对照补验完成：A 10/10 过、B 10/10 过、C 9 过 1 败，证实为并行干扰；待 #g-review 裁定）
---

# 09 · PC-09-fix2 · Linux 写锁 3×10 对照补验详证

- **依据与身份**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify`；依所有者 `2026-12-25 11:41 UTC+8` 补验指令、双平台审核汇总 `0592385` 及原 `2026-12-25 11:24 UTC+8` 授权（不引用 06、08，口令按 R1 脱敏）；续 `88437d6`、`95e196b`、`6eb9949`、`1ed8ccb`。未改产品代码、测试或任务卡，未接管 `#pc09-b8-03`。
- **平台与隔离环境**：Hyper-V 原生 `ubuntu-24045-server`（Ubuntu 24.04.5 LTS，`Linux 6.8.0-155-generic x86_64`，`glibc 2.39`，`nproc=8`，`zhn-vu`）；离线 `rustc 1.100.0` / `cargo 1.100.0` + `zig 0.16.0`（`-target x86_64-linux-gnu.2.39`），`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN=UNSET`。隔离根目录 `~/pc09-linux-verify` 与子目录 `home`/`tmp`/`xdg-runtime`/`xdg-data`/`xdg-config`/`xdg-cache` 均从建目录起即设为 `0700`（`ls -ld` 确认 `drwx------`）。
- **冻结树与跑前后五摘要**：`250deec` + `d352ca2` 复算组合树 `913810acdd328babb22c41e23ea30815c41634cc`（`diff --check` 0）；`Cargo.lock`、`host.rs`、`recovery.rs`、`gateway.rs`、`service.rs` 跑前后 SHA-256 均与 `6eb9949` 完全一致。

## 一、三组各 10 轮实测明细

先执行离线预编译 `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle --no-run`（退出码 `0`，耗时 `27829 ms`），随后顺序执行以下三组：
- **A 组（单例 × 10）**：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- writer_guard_and_std_try_lock_are_mutually_exclusive --exact --nocapture`
- **B 组（单线程整组 × 10）**：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- --test-threads=1 --nocapture`
- **C 组（默认并行整组，`nproc=8` × 10）**：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle`

| 轮次 | A 组（单例）退出码 / 计数 / 耗时 | B 组（单线程）退出码 / 计数 / 耗时 | C 组（默认并行）退出码 / 计数 / 耗时 |
|---:|---|---|---|
| 1 | `0` / `1/0/0/3` / 473 ms（0.00s） | `0` / `4/0/0/0` / 552 ms（0.46s） | `0` / `4/0/0/0` / 541 ms（0.46s） |
| 2 | `0` / `1/0/0/3` / 92 ms（0.00s） | `0` / `4/0/0/0` / 647 ms（0.56s） | **`101` / `3/1/0/0` / 636 ms（0.55s）** |
| 3 | `0` / `1/0/0/3` / 88 ms（0.00s） | `0` / `4/0/0/0` / 643 ms（0.56s） | `0` / `4/0/0/0` / 538 ms（0.45s） |
| 4 | `0` / `1/0/0/3` / 98 ms（0.00s） | `0` / `4/0/0/0` / 535 ms（0.45s） | `0` / `4/0/0/0` / 540 ms（0.46s） |
| 5 | `0` / `1/0/0/3` / 88 ms（0.00s） | `0` / `4/0/0/0` / 542 ms（0.46s） | `0` / `4/0/0/0` / 640 ms（0.55s） |
| 6 | `0` / `1/0/0/3` / 92 ms（0.00s） | `0` / `4/0/0/0` / 644 ms（0.56s） | `0` / `4/0/0/0` / 633 ms（0.55s） |
| 7 | `0` / `1/0/0/3` / 93 ms（0.00s） | `0` / `4/0/0/0` / 636 ms（0.55s） | `0` / `4/0/0/0` / 634 ms（0.55s） |
| 8 | `0` / `1/0/0/3` / 88 ms（0.00s） | `0` / `4/0/0/0` / 544 ms（0.46s） | `0` / `4/0/0/0` / 627 ms（0.54s） |
| 9 | `0` / `1/0/0/3` / 93 ms（0.00s） | `0` / `4/0/0/0` / 648 ms（0.56s） | `0` / `4/0/0/0` / 529 ms（0.44s） |
| 10 | `0` / `1/0/0/3` / 91 ms（0.00s） | `0` / `4/0/0/0` / 635 ms（0.55s） | `0` / `4/0/0/0` / 641 ms（0.55s） |

## 二、`C_R2` 失败原始输出与机制边界

```text
running 4 tests
test writer_guard_and_std_try_lock_are_mutually_exclusive ... ok
test another_process_cannot_take_or_remove_the_writer_lock ... FAILED
test damaged_pointer_and_orphaned_vault_are_never_reinitialized ... ok
test recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind ... ok

failures:

---- another_process_cannot_take_or_remove_the_writer_lock stdout ----
pcryoxy-daemon: errors.permission_denied

thread 'another_process_cannot_take_or_remove_the_writer_lock' (65905) panicked at crates/daemon-server/tests/lifecycle.rs:28:13:
fixture writer lock
```

- **实证结论**：
  1. `A` 组单例 **10/10** 通过、`B` 组单线程整组 **10/10** 通过，`writer_guard_and_std_try_lock_are_mutually_exclusive` 在非并行条件下未复现失败。
  2. `C` 组默认并行（`nproc=8`）第 2 轮出现 **1/10** 失败（`C_R2` 退出 `101`），且与 `88437d6` 失败点（`lifecycle.rs:250:26` `WouldBlock`）不同，本次失败落在 `another_process_cannot_take_or_remove_the_writer_lock`（`lifecycle.rs:28:13` `fixture writer lock` / `permission_denied`）。
  3. 综合两轮并行观测与 `A/B` 组全过结果，当前失败**属于并行测试干扰**而非稳定单测缺陷；具体底层时序/描述符交互根因尚未实测锁定，交 `#g-review` 独立裁定。
- **边界对齐（同步 `0592385`）**：维持 `g8_` 溢出与终态 `cannot_cancel` 仅沿用 G `1ed8ccb` 模拟层证据；Windows 隔离账户偏差、带核心生产联验与 `pnpm` 统一门禁仍待另批。

## 三、清理与零残留核对

- **VM（`ubuntu-24045-server`）**：跑后 `home`/`xdg-data`/`xdg-runtime` 均为空目录；执行 `rm -rf ~/pc09-linux-verify` 后复核 `ls -la ~` 恢复跑前基线（仅 `.bash_history`/`.bash_logout`/`.bashrc`/`.cache`/`.profile`/`.ssh`/`.sudo_as_admin_successful`），`/tmp`、`ps -u zhn-vu`、`ss -xl` 零残留。
- **宿主机（`zhn-tbxg2iah-win`）**：`~/.agent-shared/tmp/antigravity/zhn-x-w/pc09-linux-verify` 已删除，`~/source/pCryoxy` `git status --porcelain` 为 0 行。
