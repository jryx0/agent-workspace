---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
status: doing（Windows 首例停机前双路自然收尾定点返修：仅静态修订与内存对照源码，未跑测试/服务/核心；交 G 复审）
---

# 09 · PC-09-fix2 · Windows 首例停机前双路自然收尾定点返修详证

2026-12-28 16:05 UTC+8。依 G 签署 [`3348b80`](2026-12-28-G复审08组清场静审通过与09停机前双路收尾退修-hzh-mac-b.md) 与所有者本批授权，仅改产品 `crates/daemon-server/src/service.rs` 内既有 Windows 测试模块及同文件私有辅助，不触生产路径。

## 0. T2、身份披露与增量

- **T2**：`startup-check.sh --project pCryoxy` 输出 `RULES: v4.0.2`、`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`CONFIG_DIR: present (8 files)`、`TOOLS_CHECK: ✅`、`SUSPENDED: 2 active`、`PROJECT_HOOK(pCryoxy): OK`。持 `~/.agent-tools/run/git.lock` 拉取共享仓；G 签署 `3348b80c804efe0dfda32f9b0f251b171aecba8f` 已读。
- **增量**：本次交付前再次持锁 `git pull --rebase origin main`，共享 `main` 已从 `3348b80` 前进到 `2ee3c716ca8a75f8adb02cbd6ac214ed1865f3dc`（`antigravity` 的 `PC-08a-linux1` 提交，只增 08 摘要/notes 与 `memory/projects/pCryoxy.md` 一行）。逐文件核差额：未触及 09 的 G 摘要、notes、回执或产品期望，本批按 09 原裁定执行，未按旧版重做。
- **身份披露（请 G 裁定）**：本批提示标题写「交 Antigravity 原实施 `#pc09-ag-impl`」「独立验证者停验」，但消息实际投递到本会话 `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify`。本人按所有者「认领者提交并推送本人认领范围内全部产出」的授权，以及 worktree 分支约定（作者 `zhn-antigravity <antigravity@zhn-tbxg2iah-win>` + `Agent: antigravity` trailer），在 `~/source/pCryoxy.wt/antigravity-pc09-fix2`（分支 `agent/antigravity/pc09-fix2`）完成修订、提交并快进推送。**实际执行与提交身份为上述 WorkBuddy 会话/分支约定，并非独立 Antigravity 会话**；未代签 G 复审、未合入、未结卡、未部署、未触碰其他工作线或主仓 config。若 G 认为该执行路径不符合 `#pc09-ag-impl` 指派或须由 Antigravity 会话重做/补记，以 G 与所有者裁定为准。
- **对 G 上批三点意见的回应**：
  1. 上批回执第 79 行称「完整摘要」却省略末尾三字段：本批回执与 notes 按实测输出逐项列全，不再省略字段；上批原文保留不改写历史。
  2. 监听端口前后核对：上批同期本机脱敏记录（`logs/` 内各 txt/log）未含监听端口清单，本批未访问验证机、账户、凭据或旧现场，故该上批项目如实记为**未观测**，不为补文重进现场；下次独立验证在运行前后补列监听端口核对（从已审锁原文核期望）。
  3. G 用摘取 `service.rs` 判定/格式化函数逐字节匹配失败文本（1,092 字节，SHA-256 `d0371f4023676994d6cd5fa497041a84c45ecbe2114f3cb4ea5526295361d718`）的方法与「两路都自然结束且无首错才通过」的判据保留：既有 `evaluate_teardown_counts`（1978–2003 行）及其 `teardown_counts:bad(...)` 文本/字段顺序未改，新门槛只在其外补充更严格的终态报告与停机后快照复核。

## 1. 产品对象与归档

- 分支：Gitee `agent/antigravity/pc09-fix2`，唯一父 `e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`。
- 候选提交：**`0ed479add748f6d1cc5b15222d45bb888e4cec21`**，树 `6c7584e2c5a4a7e10576a7449cd357034c239f88`，作者 `zhn-antigravity <antigravity@zhn-tbxg2iah-win>`，trailer `Agent: antigravity`。
- 与最新 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 的只读组合树：`23eef34c2a83993af05da11a70dafe1065d05af6`（临时对象区 `git merge-tree --write-tree`，`rc=0`、无冲突；未改产品 ref/树）。
- 远端回读：`origin` 的 `refs/heads/agent/antigravity/pc09-fix2` = `0ed479add748f6d1cc5b15222d45bb888e4cec21`，`refs/heads/main` = `d352ca21415422e0b6be6e140b9e6acd028a4e4c`；`github` `main` = `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（未推，符合范围）。
- 单文件摘要：`crates/daemon-server/src/service.rs` 6481 行 / 273038 字节，SHA-256 `2064e962571d091b779073ab567eba81422901fe33bbe661a6ad506c0037c640`，Git blob `c7dd5d8c5f27b03095123ddad38807821a1aa58c`（与提交内 blob 一致）。
- 变更规模：`1 file changed`，相对父提交两个提交合并为 `+1148 / -28`；无 `Cargo.lock`、依赖、生成物、其他文件改动，无新增 `unsafe`。

### 1.1 中间提交披露

分支上本批先推过 `1b505b41fbf0c24b8b09ce839bd869d484a8af6d`（树 `ac0150f2…`，同步 `Mutex+Condvar` 等待）。提交后静态复核发现：`crates/daemon-server/src/tests.rs:18-22` 的测试运行时为 `Builder::new_current_thread().enable_all().build()`，`rt.block_on(async { ... })` 在同一执行线程驱动被 `tokio::spawn` 的守护进程任务；在 async 块内做阻塞式 `Condvar::wait_timeout` 会饿死运行时，守护进程无法响应客户端断开，两路中继无法自然收尾，只会等到截止后误报 `DeadlineIncomplete`。遂追加提交 `0ed479a`（父 `1b505b4`，树 `6c7584e2…`），将等待改为 `async fn` 并以 `tokio::time::sleep(剩余截止与 5 ms 取小).await` 让出当前线程运行时；不放宽任何判据。按规则不 `--amend`、不强推，故 `1b505b4` 保留在分支历史；**送审候选为 `0ed479a`**，其树已含前提交全部改动。

## 2. 修订内容与行号（候选 `0ed479a` 行号）

- `794-795`：`LOOPBACK_DRAIN_WAIT_CAP = 2s`、`LOOPBACK_DRAIN_POLL_INTERVAL = 5ms`；`793` 沿用 `LOOPBACK_TEST_SERVICE_WINDOW = 3000s`（`run_business_flow` 原 3_000 s 常量抽出，3982 行同值使用）。
- `1300-1324`：`TestPhase` 由 16 扩为 20 变体，原 `DaemonStopping=7…OtherHelpersReapFailed=15` 顺延为 `11…19`，新增 `RelayDrainStarted=7`、`RelayDrainBothDone=8`、`RelayDrainFailed=9`、`RelayDrainDeadline=10`；`label()` 新增 `relay_drain_start/done/failed/deadline`（其余 label 不变）。
- `1444-1500`：`format_milestones()` 末尾保留 `stop`、`stop_res` 等既有字段，新增 `drain_start=…`（等待开始）、`drain_done=…`（两路完成）、`drain_cut=…`（`failed@#seq(ms)` 优先，否则 `deadline@#seq(ms)`，两者皆无则 `none`），与 `disc`、`stop`、`stop_res`、四路收取共用 `#seq(rel_ms)` 单列。
- `2005-2455`：纯函数与门控块（全部 OS-API-free，供默认内存矩阵直接调用）：
  - `2005 drain_wait_deadline(now, daemon_spawned_at) = min(now+2s, daemon_spawned_at+3000s)`；
  - `2016 RelayCompletionSnapshot{published_reports,published_clean,published_errors}` 与 `ZERO`；
  - `2031 RelayDrainObservation{completion:Option<…>, reports:Option<Vec<RelayConnReport>>, snap:(accepted,connected,roundtrips,clean,errors)}`（`None` 表示锁取失败/poison）；
  - `2038 RelayPathDrainVerdict::{Pending(String),Clean,Failed(String)}`、`2045 RelayDrainVerdict::{Waiting,BothClean,FirstFailure,DeadlineIncomplete}`、`2053 RelayDrainOutcome::{Skipped,Clean,Failed(String)}`、`2060 RelayDrainEntry::{Skip,Wait}`、`2065 evaluate_relay_drain_entry(setup_ok,business_ok)`（仅两者皆真才 `Wait`）；
  - `2073 relay_report_drain_clean_requirements`：依次拒 `setup_error_present`、`up_join_not_ok`、`not_natural_eof`（上/下行必须 `Eof`）、`half_close_not_ok`、`first_error_present`、`read_write_mismatch`、`zero_bytes`（上下行均须读写 >0 且 read==written）；
  - `2110 evaluate_relay_path_drain`：`completion None→Failed(completion_lock_failed)`、`reports None→Failed(reports_lock_failed)`、`published_reports != clean+errors→Failed(completion_publish_inconsistent)`、未发布且无进展→`Pending(awaiting_completion)`、有报告/计数进展但未完成→`Pending(awaiting_publish)`（**不放行分步视图**）、报告数与已发布数不符→`Failed(report_count_mismatch)`、原子计数与已发布计数不符→`Failed(count_not_published_or_mismatch)`、报告/接受数 >1→`Failed(extra_connection)`、有错或 clean==0→`Failed(terminal_failure)`（含全部报告格式化与 `verdict`/`os=10054` 文本）、connected/roundtrips !=1→`Failed(unexpected_totals)`、conn_index!=1→`Failed(conn_index_mismatch)`、终态报告不满足洁净要求→`Failed(terminal_report_not_clean)`、`!verdict.is_clean()`→`Failed`、否则 `Clean`；
  - `2209 relay_drain_failure_order_key`：双路同时失败时按该路非洁净报告最小 `finished_at.seq` 决定顺序，平手取 p1（保留更早首败）；
  - `2237 evaluate_relay_drain`：任一 `Failed` → `FirstFailure("{p1|p2}:detail")`（失败优先于截止）；双路 `Clean` → `BothClean`（即使恰到截止）；否则截止已到→`DeadlineIncomplete("p1=…,p2=…")`，未到→`Waiting`；
  - `2275 evaluate_relay_path_clean_after_stop`：停机后逐路复核 `accepted=connected=roundtrips=clean=1,errors=0`、报告唯一、`conn_index=1`、清洁要求、`verdict.is_clean()`；
  - `2316 FirstCaseFinalGateInputs` 与 `2331 evaluate_first_case_final_gate`：初始化/业务任一失败→`Ok(())`（不误判、跳过门槛）；否则汇总 `first_failure=relay_drain:{detail}`（`drain_outcome` 在停机前固定，**迟到 clean 不能覆盖**）、既有 `evaluate_teardown_counts` 结果、两路停机后洁净复核、以及 `post_stop_snapshot` 与 `business_final_snapshot` 均存在且逐字段相等（`post_stop_snapshot_changed`/`missing`、`business_final_snapshot_missing`），全部通过才 `Ok(())`；
  - `2380-2455`：`RelayDrainLane::{Path1,Path2}`、`RelayDrainGateState{p1,p2}`、`RelayDrainGate{state: Mutex<…>}`、`record_relay_terminal`：判定 `is_clean` 后**先 push 报告、再以 `AcqRel` 递增 clean/errors、最后才在 gate 锁内递增 `published_reports` 及 `published_clean/published_errors`**；锁 poison 时静默不发布（等待方以锁失败/未完成失败，不放行）。
- `2457-2672`：`CountingForwarder::start` 新参 `Arc<RelayDrainGate>`、`RelayDrainLane`；worker 的 setup 错误（`record_setup_err`，2515 行）与原正常收尾的「先 push 报告再递增计数」（原 2152–2159 行）**统一改走 `record_relay_terminal`**（2632 行），消除分步中间态被等待方观测到的可能；setup 错误也立即发布非洁净终态，使等待方首败而非空等到截止。
- `2688 evidence_reports_if_readable`：报告锁可读时返回副本，poison 返回 `None`。
- `2720-2767 async fn wait_for_relay_drain`：每轮在 gate 锁内只复制两路已发布计数（锁随即释放），再分别同步取报告副本与原子快照，调用 `evaluate_relay_drain`；`Waiting` 分支以 `tokio::time::sleep(remaining.min(5ms)).await` 让出当前线程运行时（**任何互斥锁都不跨 await/I/O/join 持有**），截止前循环复核；`BothClean` 记 `RelayDrainBothDone` 返回 `Clean`；`FirstFailure` 记 `RelayDrainFailed` 返回失败原文；`DeadlineIncomplete` 记 `RelayDrainDeadline` 返回 `Failed("deadline_incomplete(…)")`；gate 锁/等待失败均记 `RelayDrainFailed` 并返回失败。5 ms 只是观测粒度，绝不以固定睡眠充当成功：任一路未同时发布报告与计数、或未通过全部洁净要求，均不放行。
- `5946-6475` 首例：
  - `5953` 创建 `drain_gate`，`5965/5976` 分别以 `Path1/Path2` 启动两路计数中继；其余初始化、核心/桩/靶点启动、`open_headless` 与 `finalize_init_ownership` 不变。
  - `6133-6147` 等待块严格位于 `run_business_flow` 返回 `Ok`（最终快照已在 `run_business_flow` 内核对）且 `ClientDisconnecting`（`outcome.stream.take()`、`outcome.client.disconnect().await`，6127 行）完成之后、`timeline.enter(DaemonStopping)`（6151 行）与 `stop_tx.send(())` 之前；入口再判 `evaluate_relay_drain_entry(true, business_res.is_ok()) == Wait`，仅此时进入 `RelayDrainStarted` 并计算单一截止时间 `drain_wait_deadline(Instant::now(), daemon_spawned_at)`（6138），随后 `.await` 等待（6146）。
  - 首轮 `ProbeStart` 回执、原样重放、事件与健康、首个与最终快照的顺序与超时**未改**，首轮与重放之间无任何等待；未追加探测、未主动关断数据连接、未提前收取助手、未延长既有超时、未改生产停机语义；等待期间服务、核心、中继、桩与靶点均存活。
  - 等待结果只存 `drain_outcome`（`Skipped/ok/err`）；失败或到期**不提前 panic、不返回跳过清场**：仍依次走 `DaemonStopping`+停机请求、15 s join 超时、停机后 IPC 探针、`WriterGuard::acquire`、final pointer 核对、四路收取（`fwd_1/fwd_2/http_204/stub`，各自 5 s 超时）、归属 gates 与 `cleanup_fixture_root`（`evaluate_cleanup_decision` 与条件清场逻辑未改）。
  - `6257-6272`：reap 后构造 `post_stop_snapshot`（`external_snapshot_from_counts` 沿用其丢弃净完成计数的口径，故「业务总数不增」包含在快照相等判定内）与 `final_gate_res = evaluate_first_case_final_gate(...)`；`clean_counts_res` 保留既有 `evaluate_teardown_counts`（6274 起）；`6396-6415` 首例自报行保留全部原字段，并在 `clean_counts={}` 后新增 `drain_wait={}`、`drain_evidence=[{}]`（`skipped`/`both_clean`/失败原文）、`final_gate={}`、`final_gate_evidence=[{}]`，其余字段（含 `cleanup`、Geo 摘要、`platform=None pipe_port_descendant_audit=outer_verifier scope=external_only`、`relay_milestones`、`p1_evidence`、`p2_evidence`）逐项保留；断言顺序 `setup→business→shutdown 各门→reap 四路→final_gate→clean_counts→cleanup`（6464 行新增 `final_gate_res` 断言）。
- **保留未删**：既有 9 段矩阵 `windows_relay_teardown_evidence_matrix_in_memory`（4763 行）、旧 `windows_cleanup_and_ipc_decision_matrix_in_memory`、原 16 相位语义、既有 `#[ignore]` 标记与全部原门槛断言。

## 3. 截止时间与预算依据

- 所选：**等待上限 2 s**（`LOOPBACK_DRAIN_WAIT_CAP`），且以 `min(瞬时开始+2s, daemon_spawned_at+3000s)` 取较早者；**同一个单调 `Instant` 覆盖两路**。
- 依据：（1）外部 runner 配置 `timeout_ms=300000`（300 s），现有测试单例总预算 300 s；（2）上批实测（回执 96d7b47）首例整进程 3631 ms，停机请求里程碑 #7 在 2782 ms、两路中继自然收尾发布约 2784–2785 ms（毫秒级），故 2 s 相对正常自然收尾有三个数量级余量；（3）`run_business_flow` 已有 3000 s 服务窗口检查（`post_probe:service_window_exceeded_3000s`，现 3982 行），等待截止受该窗口约束，不会把测试预算延长到 3000 s 之外，也不缩减既有 `post_probe` 判定；（4）2 s 相对 300 s runner 超时占比小，超时路径仍留足后续停机/四路收取/IPC/清场时间。

## 4. 默认纯内存对照源码与预期

新增 `#[test] fn windows_relay_drain_wait_matrix_in_memory()`（5451–5945 行，默认运行、不需要核心/Geo/清场 env；辅助 `clean_direction`/`clean_report(base_seq,rel_ms,up,down)`/`reset_report(base_seq,rel_ms)`/`clean_completion`/`clean_obs`/`pending_obs`/`failed_obs`/`external_clean`），9 组预期：

1. **两路先后互换与同毫秒**：p1 先、p2 先、双方同毫秒（`p1_same_ms`/`p2_same_ms`）在 `deadline_reached=false/true` 均 `BothClean`；时间线里程碑断言 `disc=#1(99ms),drain_start=#2(100ms),drain_done=#3(100ms),drain_cut=none,stop=#4(101ms),stop_res=ok@#5(160ms)`；失败时间线 `drain_cut=failed@#3(120ms),drain_done=none,stop=#4(121ms)`；截止时间线 `drain_start=#1(200ms),drain_cut=deadline@#2(2200ms),drain_done=none`。
2. **报告与计数分步发布**：报告已 push 但完成计数仍 `ZERO`、快照 (1,1,1,0,0) → `Waiting` 且明细含 `p1=pending(awaiting_publish`；计数已到但 gate 未发布（snap clean=1）仍 `Waiting`；该分步态在 `deadline_reached=true` 时 → `DeadlineIncomplete`（绝不放行）；gate 已发布 clean=1 但原子计数 clean=0 → `FirstFailure`（`count_not_published_or_mismatch`）；缺报告（reports 空而 completion=1）→ `report_count_mismatch`；`reports:None` → `reports_lock_failed`；`completion:None` → `completion_lock_failed`。
3. **单路或双路重置**：p1 `reset_report`（上行 116/67 字节读写完成后 `ReadError`、首错 `read/conn_reset/os=10054`）+ p2 洁净 → `FirstFailure` 以 `p1:failed(terminal_failure` 开头，含 `verdict=up_read_err`、`read/conn_reset/os=10054`，不含 `verdict=clean` 或 `up(r=116,w=116,term=eof`（10054 不当 EOF/成功）；双路重置 `base 50` 早于 `base 70` 时无论传入次序均保留更早者（p1 早→`p1:failed(`；p2 早→`p2:failed(`）。
4. **恰到截止**：一路 clean、一路 pending，`deadline_reached=false` → `Waiting` 含 `p2=pending(awaiting_completion)`；`true` → `DeadlineIncomplete` 含 `p1=clean`、`p2=pending(awaiting_completion)`；一路失败+一路 pending 在截止仍 `FirstFailure`（失败优先于截止）且含 `os=10054`。
5. **超时后迟到成功**：`RelayDrainOutcome::Failed("deadline_incomplete(p1=clean,p2=pending(awaiting_completion))")` 叠加停机后看似两路全 clean（p1/p2 snap=(1,1,1,1,0)、h_204=2、报告洁净、`post_stop_snapshot == external_clean == business_final_snapshot`）→ `evaluate_first_case_final_gate` 仍 `Err` 且以 `first_failure=relay_drain:deadline_incomplete(` 开头（迟到成功不覆盖原败）；同等条件改为 `Clean` → `Ok(())`（正常路径通过）。
6. **额外连接**：`published_reports=2,published_clean=2,2 条报告,snap=(2,2,2,2,0)` → `p1:failed(extra_connection`；仅多一条 accepted/pending（snap=(2,2,2,1,0)）同样 `extra_connection`；停机后 p1 报告 2 条 → final gate `Err` 含 `post_stop_path_reports_not_unique(p1:reports=2)`；停机后快照变化 → `Err` 含 `post_stop_snapshot_changed`。
7. **严格洁净终端**：零字节报告（上行读写 0、下行 67）即便 clean=1/err=0 也 → `FirstFailure` 含 `terminal_report_not_clean`、`reason=zero_bytes`、`verdict=zero_bytes`；读写不等（上行写 100）→ `reason=read_write_mismatch`、`verdict=partial_write_unflushed`。
8. **初始化/业务失败跳过等待**：`evaluate_relay_drain_entry` 四组合仅 `(true,true)` 为 `Wait`，其余 `Skip`；(false,true)/(true,false)/(false,false) 下全零快照、空报告、`None` 快照与 `Skipped` 均使 final gate `Ok(())`（不误判）。
9. **等待失败仍完成收取且不改判**：`Failed("p1:failed(terminal_failure(…os=10054…))")` + p1 snap=(1,1,1,0,1)、p2 snap=(1,1,1,1,0)、报告 `[reset_p1]/[p2_clean_a]`、快照相等、里程碑含 `stop_res=ok@#5(182ms),fwd_res=ok@#7(190ms),other_res=ok@#9(200ms)` → final gate 同时含 `first_failure=relay_drain:p1:failed(`、`os=10054`、`teardown_counts:bad`、`post_stop_path_verdict_not_clean(p1`；`evaluate_cleanup_decision` 在 `ownership=KeyIdRecorded([7;16])`、八门全确认、root/vault Present、`KeyIdRecheck::Matched([7;16])`、`cred_cleanup_approved=true` 时仍返回 `CleanupDecision::DeleteVerifiedCredAndRoot([7u8;16])`（清场门槛未因等待失败被改写或跳过）。

## 5. 静态命令与退出码

均在 `~/source/pCryoxy.wt/antigravity-pc09-fix2`，环境 `RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true RUSTC_WRAPPER= CARGO_HOME=~/.agent-tools/runtimes/rust/cargo`，工具链 `rustc 1.100.0 / cargo 1.100.0`（PATH 指向工具链 `bin` 与 `cargo/bin`）：

| 命令 | 退出码/结果 |
|---|---|
| `cargo fmt --all -- --check`（修后） | 0（首轮修订曾 1，`cargo fmt --all` 后连续两次 0） |
| `cargo check --locked --offline -p pcryoxy-daemon --lib --tests` | 0（2.49 s） |
| `cargo check --locked --offline -p pcryoxy-daemon --lib --tests --target x86_64-unknown-linux-gnu` | 0（2.36 s） |
| `cargo clippy --locked --offline -p pcryoxy-daemon --all-targets --all-features -- -D warnings` | 0（2.60 s） |
| 同上加 `--target x86_64-unknown-linux-gnu` | 0（2.42 s） |
| `git diff --check` / `git diff --cached --check` | 0 / 0 |
| `gitleaks protect --staged`（第二次提交暂存，1,538 B；首次 53,337 B） | 0 / 0，no leaks |
| `gitleaks git --log-opts=e00cb11..0ed479a`（2 commits，54,875 B） | 0，no leaks |
| 编码行尾（Python 只读校验） | 273038 B，UTF-8 合法、无 BOM、LF 6481、CRLF 0、CR 0、NUL 0 |
| `unsafe` 增量（`git diff` 检索） | 无（改动不含 `unsafe`） |

## 6. 未执行项与边界

- **未运行** `cargo test`、任何测试二进制、守护进程、xray 核心、验证机、隔离账户、凭据、旧现场或系统策略脚本；未重建旧版产物/测试二进制；未下载/上传资产；未改 `Cargo.lock`、依赖、生成物或其他文件；未新增 `unsafe`；未扩 17/33 节点/生产矩阵/统一门禁；Linux 写锁 P1、Windows 154 过 2 忽略沿用；H 未交还、B2 草案、06 冻结；未代签、合入、结卡或部署。
- 以上全部为静态修订与纯内存对照源码及预期；实际行为（自然收尾、截止、清场）待平台另批独立验证确认，若仍超时或重置按停机前后证据重新裁定，不自动放宽。

## 7. 下次独立验证提示

- 从已审锁原文核对期望值与输入摘要，不从实物或压缩摘要反填；补列**监听端口前后核对**（本批未运行、上批该口径未观测，下次须在运行前后记录）；不为补文重进旧现场。
- 验证实例需覆盖默认新矩阵（无核心/Geo/清场 env）与带核心首例分列；首例输出新增 `drain_wait/drain_evidence/final_gate/final_gate_evidence` 与 `drain_start/drain_done/drain_cut` 里程碑，失败文本保留 `first_failure=relay_drain:…` 与既有 `teardown_counts:bad(…)` 供比对。
