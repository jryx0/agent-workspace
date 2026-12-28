---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
status: doing（原实施接续 0ed479a 静态返修已推 Gitee，送 #g-review 静审）
---

# 09 · PC-09-fix2 · 原实施接续 0ed479a 静态返修已推送详证

2026-12-28 16:49 UTC+8。依据 G 签署 `91b6e96c4bfa4b1fe1c05caaf405cff2d37335bf`（及 `584ddb911350b34f7c6b30eedd6b0d18f8c6706a`）与 WorkBuddy 交还勘误 `b5058b046b299c63380235a0b6618c08082e51e3`，原认领会话 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl` 核对独享工作树 `~/source/pCryoxy.wt/antigravity-pc09-fix2`（`0ed479add748f6d1cc5b15222d45bb888e4cec21` 清洁、无其他会话写入）后，仅在 `crates/daemon-server/src/service.rs` 的 `#[cfg(windows)] mod windows_loopback_first_case` 完成最小静态返修，并在所有者既定授权内快进推送 Gitee `agent/antigravity/pc09-fix2`。

## 1. T2 核查与产品对象回读

- **T2 与规则**：`global/rules.md` v4.0.2、`spec/worktree.md`、`spec/projects.md`、`pCryoxy/AGENTS.md` 已读；`startup-check.sh --project pCryoxy` 通过（`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK: OK`、`SUSPENDED: 2 active` 均属 `prnmgt`、`PROJECT_HOOK(pCryoxy): OK`）。
- **产品分支（仅 Gitee `origin`，未推 GitHub）**：
  - 新 HEAD：**`80949b36fd68e6b2f0d449fd13b9d832350cbca0`**
  - 直接父：`0ed479add748f6d1cc5b15222d45bb888e4cec21`（前链：`1b505b41fbf0c24b8b09ce839bd869d484a8af6d` → `e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`）
  - 提交树：`d87e2b49d36024f1d222c2eb43ff417aa4176202`
  - 与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树：`cbf9d00365bf5fa150d2d51e4482791558ee39ae`（`git merge-tree --write-tree` 无冲突）
  - `crates/daemon-server/src/service.rs`：`7315` 行、`308343` 字节、SHA-256 `6b3e31516dbb4b1aac9d710af640d2c1ffacbd15468533b84a5f0271e6e5ee41`、blob `d311aa7a11d92e354fca15b51e0eccdf8043243a`
  - 作者 / 提交者：`zhn-antigravity <antigravity@zhn-tbxg2iah-win>`，trailer `Agent: antigravity`，`AuthorDate/CommitDate: Mon Dec 28 16:47:46 2026 +0800`
  - 远端回读（`git ls-remote origin`）：`refs/heads/agent/antigravity/pc09-fix2 = 80949b36fd68e6b2f0d449fd13b9d832350cbca0`，`refs/heads/main = d352ca21415422e0b6be6e140b9e6acd028a4e4c`
  - 逐段与全区间 `git diff --numstat`（均仅 `crates/daemon-server/src/service.rs`）：
    - `e00cb11..1b505b4`：`+1148 / -28`
    - `1b505b4..0ed479a`：`+24 / -32`
    - `0ed479a..80949b3`：`+980 / -146`
    - `e00cb11..80949b3`：`+1988 / -42`
    - `6faed6c..80949b3`：`+6556 / -0`

## 2. 返修位置与设计依据（`80949b3` 行号）

1. **预算与停机收取常量（`L793–809`、`L3726`、`L6989–7075`）**：
   - `LOOPBACK_TEST_SERVICE_WINDOW = 3_000s` 仅保留给 `L4275` 处的反自动探测轮窗口核查，不再作为等待预算来源。
   - 显式声明停机与收取上限：`LOOPBACK_DAEMON_STOP_TIMEOUT = 15s`、`LOOPBACK_IPC_PROBE_TIMEOUT = 2s`、`LOOPBACK_HELPER_REAP_TIMEOUT = 5s`、清场余量 `LOOPBACK_CLEANUP_RESERVE_MARGIN = 3s`，合计 `LOOPBACK_POST_DRAIN_TEARDOWN_RESERVE = 40s`（`15 + 2 + 5*4 + 3`）。
   - `LOOPBACK_IN_TEST_TOTAL_BUDGET = 150s`（基于用例内既有上限 `10s stub + 60s pre_probe + 15s probe + 10s events + 10s post = 105s` 加 `2s` 等待上限与 `40s` 停机收取预留 = `147s`，取整 `150s`，严格低于外部 runner `300s` 窗且独立于 `3000s`）。
   - `drain_wait_deadline_elapsed(wait_started_elapsed, total_budget, teardown_reserve, wait_cap)`（`L2033`）以单调相对时间同时约束两路；`LOOPBACK_DRAIN_WAIT_CAP = 2s` 与 `LOOPBACK_DRAIN_POLL_INTERVAL = 5ms` 不放宽。
2. **终态发布时刻裁定（`L1401`、`L1462`、`L2055–2274`、`L2601–2661`、`L2928–3025`）**：
   - 新增 OS-API-free `trait DrainClock { fn elapsed(&self) -> Duration; }`，`TestTimeline::monotonic_elapsed` 实现该 trait。
   - `RelayCompletionSnapshot` 新增 `published_at: Option<Duration>`；`RelayDrainGate::publish_with_clock` 与 `observe_with_clock` 均在短互斥锁内采样同一时钟，拒绝 `published_reports == 0 && published_at.is_some()` 或缺时间戳的发布。
   - `RelayPathDrainVerdict` 区分 `Clean { published_at }`（`published_at <= deadline_elapsed`）与 `CleanAfterDeadline { published_at, deadline }`。即使观测发生在截止之后（如 `1999 ms` 发布、`2002 ms` 观测）仍判 `BothClean`；`2001 ms` 才发布或报告先推而计数/gate 越界发布均被判 `DeadlineIncomplete`。
   - `wait_for_relay_drain_with`（`L2928`）为纯函数/无 tokio 依赖的异步轮询器，供内存矩阵直驱验证。
3. **最早错误与最早完成分离（`L2275–2504`）**：
   - `relay_report_earliest_error_stamp` 取 `setup_error_at`、`up/down.first_error_at`、`up/down.half_close_at(Err)`、`up_join_at(Panicked)` 中可核 `seq` 最小者。
   - `evaluate_relay_drain`（`L2362`）在双路均败时优先按 `earliest_error.seq` 选首因（平手按 `finished_at.seq`），缺失可核错误 `seq` 时显式输出 `order=unknown(missing_error_seq,fallback=finished_seq)` 或 `order=unknown(missing_error_and_finish_seq,fallback=...)`，并在返回串同步附 `p1_err/p1_done/p1_obs`、`p2_err/p2_done/p2_obs` 与 `secondary=`。
4. **正常路径 `Skipped` 拒绝（`L2519–2538`）**：
   - `evaluate_first_case_final_gate` 在 `setup_ok && business_ok` 时用穷举 `match input.drain` 拒绝 `RelayDrainOutcome::Skipped`（`first_failure=relay_drain:skipped_unexpectedly_on_normal_path`），同时保留初始化/业务失败跳过等待的既有路径。
5. **第 9 组一致性与内存反例矩阵（`L5697–6774`）**：
   - 以 `Waker::noop()`、`YieldOnce` 与 `ScriptedDrainClock` 在默认单线程纯内存测试中实驱 `wait_for_relay_drain_with` + `record_relay_terminal` + `RelayDrainGate`。
   - 第 9 组改用单一一致重置输入：`reset_p1`、`p1_snap=(1,1,1,0,1)`、`p2_snap=(1,1,1,1,0)`，由 `evaluate_relay_drain` 实算 `reset_outcome`、由 `external_snapshot_from_counts` 实算 `post_stop_reset_snapshot`（断言与 `external_clean` 不等），验证完整实际报错链并保留纵深防御 `evaluate_relay_path_clean_after_stop` 与 `CleanupDecision::DeleteVerifiedCredAndRoot` 断言。

## 3. 默认纯内存反例矩阵预期表

| 编号 | 场景与输入 | 预期结果 |
|---|---|---|
| 1 | `p1/p2` 互换顺序、同毫秒完成、及 `1995/1999 ms` 发布而 `2002 ms` 观测（截止 `2000 ms`） | `BothClean` |
| 2 | 报告先推/计数先加但 gate 未发布、gate 缺时间戳、锁失败、原子计数不匹配 | `Waiting`（截止前） / `DeadlineIncomplete`（到期） / `FirstFailure`（不一致或锁失败） |
| 3a | 单路 `10054` 重置；对齐双路重置 | `FirstFailure`，含 `os=10054`、`order=single_failed_path` / `earliest_error_seq` |
| 3b | 顺序交叉同毫秒：`p1` 错 `#11 @ 100ms` 完 `#36 @ 120ms` vs `p2` 错 `#21 @ 100ms` 完 `#26 @ 110ms`（含互换） | 按 `earliest_error_seq` 选先错方（`p1` / 互换后 `p2`），含 `secondary=` |
| 3c | 缺错误 `seq`（零字节无 `first_error_at` / 双锁失败） | `order=unknown(missing_error_seq,fallback=finished_seq)` / `observation_order_p1`，`err=unknown` |
| 4a–4d | 受控时间线 `1995/2000/2002 ms`：`p2` 于 `1999`、`2000`、`2001`、未发布 | 依次为 `Clean`、`Clean`、`Failed(deadline_incomplete(published_after_deadline))`、`Failed(deadline_incomplete(pending))` |
| 4e–4g | `p2` 报告于 `1999` 推入但计数/gate 于 `2001` 发布；仅计数缺 gate；仅 gate 缺计数 | 均 `Failed`（`published_after_deadline` / `awaiting_publish` / `count_not_published_or_mismatch`） |
| 4h | 预算公式：`3s` / `109s` / `112s` 已用（`150s` 总预算、`40s` 预留、`2s` 上限） | 截止分别 `5s`（`2s`）、`110s`（`1s`）、`112s`（`0s`） |
| 5 | 确定 `deadline_incomplete` 后迟到洁净完成进入 `evaluate_first_case_final_gate` | 仍 `Err`（`first_failure=relay_drain:deadline_incomplete(`） |
| 6–7 | 额外连接、停机后非唯一报告、快照变更、零字节、读写不等 | 全部按既有严格门控拒绝 |
| 8 | 异常跳过等待（`setup/business` 失败）vs 正常路径注入 `Skipped` | 异常路径 `Ok(())`；正常路径 `Err(first_failure=relay_drain:skipped_unexpectedly_on_normal_path)` |
| 9 | 一致 `10054` 重置输入 + `post_stop_reset_snapshot` + 清场八门通过 | 全部实际错误链可达、快照差成立、清场仍判 `DeleteVerifiedCredAndRoot` |

## 4. 离线静态检查（均退出 `0`，未运行任何测试）

环境：`RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true RUSTC_WRAPPER= CARGO_HOME=~/.agent-tools/runtimes/rust/cargo`（`rustc/cargo 1.100.0`）。

| 检查命令 | 结果 |
|---|---|
| `rustfmt --edition 2024 --check crates/daemon-server/src/service.rs` | `0` |
| `cargo fmt -p pcryoxy-daemon -- --check` | `0` |
| `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc` | `0` |
| `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu` | `0` |
| `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc -- -D warnings` | `0` |
| `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings` | `0` |
| `git status --porcelain` / `git diff --check` / `git diff --cached --check` | 仅 `service.rs` / `0` / `0` |
| Python 编码与约束校验 | UTF-8 无 BOM、LF、`7315` 行/`308343` B、0 新增 `unsafe`、0 `.exists()` |
| `gitleaks dir` / `protect --staged` / `git 0ed479a..80949b3` / `git e00cb11..80949b3` | 均 `0`（no leaks） |

## 5. 未执行项与边界

- **未执行**：`cargo test`（含默认内存矩阵与 `#[ignore]` 双节点回环首例）、守护进程/核心运行、验证机操作、凭据/HKCU/旧现场读取、依赖安装、生产路径/锁/生成物修改。
- **沿用与冻结**：Linux 写锁 P1 已通过、Windows `154` 过 `2` 忽略、旧 Windows 首例 `101` 保留；2/17/33 节点矩阵、内部许可/自动手动/Direct/撤权/在途停机/更新重放与统一门禁待验；`H` 未交还、`B2` 草案、`06` 冻结；未代签、合入、结卡或部署。
- **后续**：交 `#g-review` 独立静态复审；通过后由未参与本次实施的独立验证者另批执行（从锁原文核期望并补跑前后端口记录）。
