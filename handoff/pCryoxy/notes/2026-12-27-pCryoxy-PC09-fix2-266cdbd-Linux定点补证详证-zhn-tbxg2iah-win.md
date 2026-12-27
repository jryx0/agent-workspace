---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（266cdbd 定点补证完成：7 摘要、cargo fmt、4 条 --exact 与受控失败清场演练全过；送 #g-review 裁定）
---

# 09 · PC-09-fix2 · 266cdbd Linux 定点补证详证

- **依据与身份**：`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify`；依所有者 `2026-12-27 10:12 UTC+8`「全部批准」与 G `438f458` 补证要求（未套用旧版、08 或 06 授权，口令按 R1 脱敏不落盘）。未接管 `#pc09-ag-impl` / `#pc09-b8-03`，未改产品代码、测试、任务卡或 `#[ignore]`，未重跑已通过 10 轮并行、精确双读及 Windows。
- **环境与隔离**：Hyper-V 原生 `ubuntu-24045-server`（Ubuntu 24.04.5 LTS，`Linux 6.8.0-155-generic x86_64`，`glibc 2.39`，`zhn-vu`），`0700` 隔离 `~/pc09-linux-verify/{home,tmp,xdg-*}`，离线 `rustc/cargo 1.100.0` + `zig 0.16.0`（`-target x86_64-linux-gnu.2.39`），`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN=UNSET`。

## 一、7 项 SHA-256（跑前/跑后一致）

| 文件 | `438f458` / `9c93a5b` / `6eb9949` 基线 SHA-256 | VM 跑前 | VM 跑后 |
|---|---|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` | 一致 | 一致 |
| `crates/runtime-host/src/host.rs` | `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7` | 一致 | 一致 |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` | 一致 | 一致 |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` | 一致 | 一致 |
| `crates/daemon-server/src/service.rs` | `72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c` | 一致 | 一致 |
| `crates/daemon-server/tests/lifecycle.rs` | `92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a` | 一致 | 一致 |
| `crates/daemon-server/src/tests.rs` | `11c2139d3436aba438573b0b756174a9f9b89ef575911b17e347f2e6bf23f75a` | 一致 | 一致 |

## 二、包级格式检查与四条 `--exact` 独立单跑

均通过虚机端 `run-pgid-bounded.py`（`subprocess.Popen(..., start_new_session=True)`，独立 `PGID`、限时与 `-pgid` 回收核验）执行：

| 项目 | 命令 | `PGID` / `pgid_alive_after` | 退出码 | 结果 / 耗时 |
|---|---|---|---:|---|
| 包级 fmt | `cargo fmt -p pcryoxy-daemon -- --check`（`--timeout 60`） | `83947` / `0` | 0 | 通过（215 ms） |
| 离线预编译 | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle --no-run`（`--timeout 180`） | `83951` / `0` | 0 | 通过（25348 ms） |
| `EXACT_1` | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- another_process_cannot_take_or_remove_the_writer_lock --exact --nocapture` | `87235` / `0` | 0 | `1/0/0/7`（315 ms / test 0.00s） |
| `EXACT_2` | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- writer_guard_and_std_try_lock_are_mutually_exclusive --exact --nocapture` | `87242` / `0` | 0 | `1/0/0/7`（114 ms / test 0.00s） |
| `EXACT_3` | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- linux_lock_gate_blocks_release_during_spawn_and_allows_unrelated_work --exact --nocapture` | `87248` / `0` | 0 | `1/0/0/7`（114 ms / test 0.00s） |
| `EXACT_4` | `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- linux_lock_gate_blocks_spawn_during_both_release_measurements --exact --nocapture` | `87259` / `0` | 0 | `1/0/0/7`（114 ms / test 0.01s） |

## 三、外层边界说明与受控失败清场演练（单列，不计产品通过）

- **`eca5089` 原执行说明**：`eca5089` 未在 VM 端部署独立 `setsid` 进程组包装，仅依赖工具默认外层超时与正常跑后清场核对；该补证边界已在本次通过同一 `run-pgid-bounded.py` 补齐。
- **受控失败清场演练**：在独立临时夹具 `$VM_ROOT/drill-root`（`0700`）运行 `drill-payload.py`（持有 `0600` `.writer.lock` `flock`、监听 `0600` `control.sock`、派生同 `PGID` 且忽略 `SIGTERM` 的子进程含 2 线程），由 `run-pgid-bounded.py --timeout 2` 包装执行：

```text
DRILL_READY parent_pid=87276 child_pid=87277 pgid=87276
BOUNDED_META status=timed_out_failed rc=124 pgid=87276 elapsed_ms=2000
PRE_KILL_PGID_PS:
PID    PPID    PGID NLWP COMMAND
  87276   87275   87276    1 python3
  87277   87276   87276    2 python3
AFTER_SIGTERM_PGID_PS:
PID    PPID    PGID NLWP COMMAND
  87276   87275   87276    1 python3
  87277       1   87276    2 python3
BOUNDED_CLEANUP sigkill_sent=1 pgid_alive_after=0
=== DRILL_RC=124 ===
DRILL_LOCK_RELEASED=yes
DRILL_SOCK_CLEAN=yes
DRILL_PROCS_CLEAN=yes
DRILL_ROOT_REMOVED=yes
```

实证：先判败（`rc=124`）、`SIGTERM` 后子进程仍存活并被 `SIGKILL -pgid` 终止收取（`pgid_alive_after=0`）、`.writer.lock` 立即可重取、`ss -xl` 与 `ps` 核空、仅清理 `$DRILL_ROOT`。

## 四、共享仓记录纠偏说明（`f8f40e3` / `eca5089`，append-only）

- **时间与归属**：`eca5089` 提交前本会话向 `memory/projects/pCryoxy.md` 追加 `L989` 时手填了 `10:01 UTC+8`（实际写入约 `09:58 UTC+8`），属估填时间戳疏漏；未改历史行，特此更正。
- **并发带入与暂存范围**：本会话写完 `L989` 后尚未加锁提交，同机 `#pc08a-linux1` 于 `09:58:16` 追加 `L990` 并 `git add memory/projects/pCryoxy.md` 提交 `f8f40e3`，一并带入 `L989`；本会话 `09:58:37` 提交 `eca5089` 时仅含两份 09 文档。后续改进：将记忆追加至 `git commit` + `env/git-sync.sh` 全程纳入 `~/.agent-tools/run/git.lock` 临界区、改用实时系统时钟、严控摘要 `<= 2048 B` 且全文件保末尾 LF。

## 五、清理与既有边界

- VM `~/pc09-linux-verify` 与宿主临时目录已清空，`/tmp`、`ps -u zhn-vu`、`ss -xl` 与 `~/source/pCryoxy` 均零残留、零改动。
- 统一门禁沿用「工作树缺本地前端依赖，宿主工具缺失未核」；原 Linux P1 交 `#g-review` 裁定，Windows（154/0/2）不变，带核心生产矩阵与更新重放待另批，`H` 未交还、`06` 冻结。
