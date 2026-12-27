---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（6faed6c / 266cdbd 原生 Linux x86_64 离线 lifecycle 独立复验全过；送 #g-review 裁定）
---

# 09 · PC-09-fix2 · 6faed6c Linux 独立复验详证

- **验证身份与授权出处**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify`；依据所有者 `2026-12-27 09:54 UTC+8` 明示授权（`授权执行`）与 G 复审 `9c93a5b` §09 第 4 条（未套用旧版 `913810a`、08 或 06 授权；虚机连接口令按 R1 脱敏不落盘）。未接管 `#pc09-ag-impl` 或 `#pc09-b8-03`，未改任务卡、产品代码、测试或 `#[ignore]` 标记。
- **原生平台与离线工具链**：
  - 虚机：Hyper-V `ubuntu-24045-server.mshome.net`，`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux`，`Ubuntu 24.04.5 LTS`，`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`，`uid=1000(zhn-vu)`，`nproc=8`。
  - 离线工具链（来自宿主机 `~/.agent-tools/runtimes/copilot/linux-x86_64-gnu` 与合并 Cargo 注册表，未复制 Windows `config.toml`）：`rustc 1.100.0 (0ef1bc386 2026-11-09)`（`x86_64-unknown-linux-gnu`，LLVM 23.1.5）、`cargo 1.100.0 (3acc79c0c 2026-11-05)`、`rustfmt 1.11.0-stable`、`clippy 0.1.100`、`zig 0.16.0`（`cc/c++/ar` 包装 `-target x86_64-linux-gnu.2.39`）。
  - 隔离环境变量：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`unset PC07_XRAY_BIN`（实测 `PC07_XRAY_BIN=UNSET`），`HOME`/`TMPDIR`/`XDG_*`/`ZIG_*_CACHE_DIR`/`CARGO_HOME`/`CARGO_TARGET_DIR` 均位于 `0700` `~/pc09-linux-verify` 下（`home`、`tmp`、`xdg-*` 均自建即 `0700`）。

## 一、来源、组合树与跑前后六摘要核验

- Gitee `origin` `ls-remote` 回读：`agent/antigravity/pc09-fix2` = `6faed6cdec5397b9931e1971d38d757ac4738ece`（唯一父 `c1612fbd890a47a959204100031ba9b1ec006c83`，树 `c4602f285d19bcfd659fc9ebf51171d2d7213aa2`），`agent/codex/pc09-fix2` = `250deec`，`main` = `d352ca21415422e0b6be6e140b9e6acd028a4e4c`。
- 宿主机隔离裸仓 `git merge-tree --write-tree 6faed6c d352ca2` 得 `266cdbd24179434d16d4480f9b8261b842c997a2`；`git diff --stat 913810a 266cdbd` 仅 `crates/daemon-server/tests/lifecycle.rs`（`+997/-107`）；`git diff --check d352ca2 266cdbd` 退出 `0`；`~/source/pCryoxy` 全程 `0` 改动。

| 文件 | `9c93a5b` / `6eb9949` 基线 SHA-256 | VM 跑前 | VM 跑后 |
|---|---|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` | 一致 | 一致 |
| `crates/runtime-host/src/host.rs` | `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7` | 一致 | 一致 |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` | 一致 | 一致 |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` | 一致 | 一致 |
| `crates/daemon-server/src/service.rs` | `72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c` | 一致 | 一致 |
| `crates/daemon-server/tests/lifecycle.rs` | `92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a` | 一致 | 一致 |

## 二、离线静态检查与 `lifecycle` 实测汇总

### 2.1 静态与编译检查

| 步骤 | 命令 | 退出码 | 耗时 |
|---|---|---:|---:|
| 1 | `rustfmt --edition 2024 --check crates/daemon-server/tests/lifecycle.rs` | 0 | 46 ms |
| 2 | `cargo check --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | 20705 ms |
| 3 | `cargo clippy --locked --offline -p pcryoxy-daemon --test lifecycle -- -D warnings` | 0 | 5710 ms |

### 2.2 默认并行 `lifecycle` 连续 10 轮（未传 `--test-threads=1`、无重试）

首轮（`--nocapture`）实测通过用例清单：
1. `another_process_cannot_take_or_remove_the_writer_lock` (`ok`)
2. `damaged_pointer_and_orphaned_vault_are_never_reinitialized` (`ok`)
3. `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind` (`ok`)
4. `writer_guard_and_std_try_lock_are_mutually_exclusive` (`ok`)
5. `linux_lock_gate_blocks_release_during_spawn_and_allows_unrelated_work` (`ok`)
6. `linux_lock_gate_blocks_spawn_during_both_release_measurements` (`ok`)
7. `linux_lock_gate_parallel_dual_read_probe` (`ok`，输出 `pc09-dual-read-parallel: proved_concurrent`)
保留忽略（`ignored`）：`linux_lock_gate_exact_uncontested_dual_read_and_unrelated_work`（`uncontested exact dual-read proof; run standalone with --exact --ignored`）。

| 轮次 | 命令 | 退出码 | 通过 / 失败 / 忽略 / 过滤 | 耗时（墙钟 / test） |
|---:|---|---:|---|---|
| R1 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- --nocapture` | 0 | `7 / 0 / 1 / 0` | 14899 ms（0.56s） |
| R2 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 665 ms（0.56s） |
| R3 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 555 ms（0.47s） |
| R4 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 536 ms（0.45s） |
| R5 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 640 ms（0.56s） |
| R6 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 444 ms（0.36s） |
| R7 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 643 ms（0.56s） |
| R8 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 548 ms（0.46s） |
| R9 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 642 ms（0.57s） |
| R10 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle` | 0 | `7 / 0 / 1 / 0` | 674 ms（0.57s） |

### 2.3 独立精确双读忽略例与忽略清单

- **独立精确双读**：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- linux_lock_gate_exact_uncontested_dual_read_and_unrelated_work --exact --ignored --nocapture` → 退出码 **`0`**，**`1 passed; 0 failed; 0 ignored; 0 measured; 7 filtered out`**（112 ms / test 0.00s）。
- **只读忽略清单**：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- --list --ignored` → 退出码 `0`，仅 `linux_lock_gate_exact_uncontested_dual_read_and_unrelated_work: test` 1 项。

## 三、清理与未覆盖边界

- **清理零残留**：跑后 `home`/`xdg-data`/`xdg-runtime` 均空，`ps -u zhn-vu` 无 `pcryoxy-daemon` 或测试进程，`ss -xl` 无 `pcryoxy`/`control.sock`，`/tmp` 干净；执行 `rm -rf ~/pc09-linux-verify` 后复核 `ls -la ~` 恢复跑前基线。宿主机临时区已删，`~/source/pCryoxy` 零改动。
- **边界声明**：本轮仅按 `9c93a5b` §09 第 4 条复验 `266cdbd` `lifecycle`；原 Linux P1 结案与否由 `#g-review` 裁定；Windows（154 过 / 2 忽略）不重跑；带核心生产矩阵、更新重放与统一门禁（缺 `pnpm`）仍待另批；`H` 未交还、`06` 冻结。
