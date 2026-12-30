---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
status: doing（所有者指定并书面豁免独立性；Windows 内部观测 2/16 唯一忽略用例一次通过，核空与临时限出恢复完成，交 #g-review 独立复核）
---

# 09 · PC-09-fix2 · Windows 内部观测 2/16 独验通过详证

2026-12-29 17:07 – 2026-12-30 08:22 UTC+8。验证会话 `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify` 依所有者 2026-12-29 明确指定及豁免独立性、并依 G 共享签署 `07a5b05a045545868c77dfcbab7db496f92d4561` 所述「供所有者决定的独验范围」，对 Gitee `agent/antigravity/pc09-fix2` 提交 `d72c01180a6fc52d64023e5766927ec61ba78d3d` 与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 的只读组合树 `19b61ff9be90b82b48a2496e149369415c8426c0` 原样归档，完成一次锁定离线库测试构建、唯一忽略用例精确执行一次，一次通过。未改认领、产品、锁文件、依赖或测试。

## 一、授权、独立性豁免披露与批前记录

- **独立性豁免（如实披露，交 G 复核裁定）**：G `07a5b05` 明确「参与过实施的 WorkBuddy `#pc09-win-verify` 与 G 均不兼任独验」「建议所有者重新指定未参与本次实施的 `antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify2` 独立会话」。本会话此前曾参与 `0ed479a` 阶段实施。2026-12-29 本人向所有者报告该冲突后，所有者经明确询问答复：**「豁免并指定我执行」**（知悉并书面豁免独立性限制）；同时要求 **「由你来进行验证，将签名改成你的」**，把申请签名由 `antigravity…#pc09-win-verify2` 改为本人；推进方向为 **「改签名并进入执行准备」**。
- **接续登记**：2026-12-29 17:07 UTC+8 在 `memory/projects/pCryoxy.md` 如实登记豁免来源、本人身份、批准范围与边界，提交 `8355c65d2797c52675653acdf7cb44fe3c4b4d3f`（双推 origin/backup 回读一致，`gitleaks` 0，`diff --cached --check` 0）。申请草案原件（G 详证所列转交文件名）本机不存在，未臆造；以该登记与本草案逐项为执行口径。
- **T2 前置**：读 `~/.agent-shared/global/rules.md` v4.0.2、`AGENTS.md`、设备登记与挂起表；`startup-check.sh --project pCryoxy` 全通过（unlocked、clean、TOOLS ✅、SUSPENDED 仅 prnmgt S2/S3、PROJECT_HOOK OK）；核挂起、认领、所有者授权、双端与独占，基线变化先核增量。
- **批准边界（逐项遵守）**：仅本次 `d72c011` / `19b61ff9` 原样组合树；仅唯一默认忽略项一次；专属隔离账户进入、一次锁定离线库测试构建、只列清单、仅本机回环的现有锁定核心及两份 Geo、专属管道/宿主/桩/夹具、本批脱敏留证与条件清场；无现成隔离先停报，临时系统规则创建与撤销另行报批并明确范围/执行人/恢复/复核；首败即停不重试；不扩至旧首例、旧矩阵、已跑无核心组、其他忽略项、Linux、全库、系统代理、外网、产品改动、合入、结卡、部署。

## 二、对象、原样归档与 11 项输入

- **两端与父树**：`d72c0118…` 唯一父 `0f5bf48f1c23b0f1c870537e678163b5a44df592`、提交树 `c2dc04231a90629c1dba4f707e45246772c98702`；Gitee main `d352ca21…`；GitHub main `48ed4d081bc85d4fad689adf0be4d3f709cb5d55` 且无同名分支；本地产品仓 `~/source/pCryoxy` 位于 `agent/antigravity/pc18b-fix1`（`2efc3994…`），清洁未触碰。
- **组合树独立复算**：在专属根建独立 bare 对象库 `objdb`（`objects/info/alternates` 指向 `~/source/pCryoxy/.git/objects`），`git merge-tree --write-tree d352ca21 d72c011` 得 `19b61ff9be90b82b48a2496e149369415c8426c0`，与 G 表一致；`git archive` 原样展开至独占根 `C:\tmp\pC09-2of16-20261229\tree`（`338` 个文件）；链上无 `ReparsePoint`。
- **11 项输入 SHA-256（跑前 `pre_audit.json`，跑后 `post_audit.json` 逐项一致；`pre_audit` 摘要 `4db7a723…`，`post_audit` 摘要 `93f59b70…`）**：

| 组合树输入 | SHA-256 | 字节 |
|---|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` | 122387 |
| `crates/daemon-server/src/tests.rs` | `11c2139d3436aba438573b0b756174a9f9b89ef575911b17e347f2e6bf23f75a` | 22539 |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` | 83984 |
| `crates/daemon-server/tests/lifecycle.rs` | `92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a` | 47953 |
| `crates/daemon-server/tests/thin_client.rs` | `341da7e2678816658941f9667ac8adad8a43ec12888924d9bfc1503d0f67f4f9` | 22366 |
| `crates/runtime-host/src/host.rs` | `0e6194866ad5c29d97a93e752ef408f2c76d3f6e978168fd097394c4196853b2` | 528150 |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` | 19144 |
| `crates/daemon-server/src/service.rs` | `5f6bab5153dbd4730f1b7705ed4e02cb86416a9b76298d185b42b822d696e0d3` | 544756（12431 行） |
| `contracts/core-lock.json` | `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588` | 1788 |
| `contracts/geo-lock.json` | `14ee514b9803ad74663f2d29172e2a3706f28ff32b0b7dca7d92e4cb5d0d5147` | 4364 |
| `crates/engine-scheduler/src/scheduler.rs` | `e90a153a52de32bec685ae3bd3d5f7ac86134be9d8dbbc3599433986a25358f2` | 131420 |

## 三、锁原文、离线资产、标签复算与全周期持有

- **程序化读锁**：直接解析组合树 `contracts/core-lock.json` 与 `contracts/geo-lock.json` 原文并校 64 位小写十六进制后取得期望（未从会话摘要手抄、未从实物反填）。
- **离线实物**（来自 `~/.agent-tools/cache/pCryoxy/`，按 `docs/BUILD.md` 原样复制到 `C:\tmp\pC09-2of16-20261229\assets`，未下载）：
  - `xray.exe`：`34864640` B / `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`。
  - `geoip.dat`：`2155495` B / `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`（标签 `22` 个 / `ae54ceb8…`，与锁一致）。
  - `geosite.dat`：`7729108` B / `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`（标签 `1573` 个 / `9140ca82…`，与锁一致）。
  - 跑后三件实物摘要与跑前一致；`assets` 目录及三件均无重解析。
- **全周期持有**：执行器子进程创建前以只读共享打开 3 个资产文件、以禁删方式打开资产目录（`hold_files_requested=3/acquired=3`、`hold_dirs_requested=1/acquired=1`、`hold_ok=true`），持有至 Job 活跃进程归零后释放（`hold_span_ms=4893`、`hold_released_after_reap=true`）；测试内 `verify_pinned_windows_xray()` 再校核 `PC07_XRAY_BIN` 规范化路径、大小、核心摘要与两份 Geo 的批准摘要。

## 四、隔离前置、停报、临时限出与恢复核验

- **跑前现状（无现成隔离，按草案停报）**：2026-12-29 17:15–17:16 UTC+8 实测启用态出站 Block 规则 `0` 条、三 Profile `DefaultOutboundAction=NotConfigured`、本批规则不存在；`pcx-t2` 下 `probe-net`：回环成功、对外 `192.0.2.1:80` 与 `198.51.100.1:443` 均 `ok=false os=-1`（1.5 秒超时，**不是 10013 拦截**），子进程同。据此停止并报告所有者，请求另行明确临时规则的**范围、执行人、恢复与复核**；未自行创建。
- **批准与执行人**：所有者在 AskUserQuestion 选择「批准，授权我以提权方式执行」。本会话 `ZHN-TBXG2IAH\Zhn_X` 为 Medium IL 非提权，且本机无管理员保存凭据；尝试 `Start-Process -Verb RunAs` 拉起 `powershell.exe` 被本机安全策略以「绕过 PowerShell 校验」拒绝，本人未用其他途径绕过，改请所有者本人在管理员 PowerShell 执行。
- **临时规则（范围）**：`PC09-Obs2of16-OutboundBlock-20261229`，Direction `Outbound`、Action `Block`、Profile `Any`、Enabled `True`、`-LocalUser "O:LSD:(A;;CC;;;<pcx-t2 SID>)"`；脚本 `tools\fw-enable.ps1` 预检已存在即中止。
- **启用回显**：所有者 2026-12-30 08:12:16 UTC+8 输出 `RULE_COUNT=1`、`OUTBOUND_BLOCK_ENABLED_TOTAL=1`、`RULE_ENTRY=PC09-Obs2of16-OutboundBlock-20261229|Outbound|Block|Any|True`、三 Profile `NotConfigured`。
- **独立只读复核（08:12:34 UTC+8）**：`RULE_COUNT=1`、`OUTBOUND_BLOCK_ENABLED_TOTAL=1`；注册表规则值 `LUAuth=O:LSD:(A;;CC;;;S-1-5-21-155457669-4072508151-1813346089-1003)`（仅 `pcx-t2` 的 SID，不影响其他账户出站）；三 Profile `NotConfigured`。
- **限出生效探针（08:12:54）**：`loopback_tcp_ok=true`；`192.0.2.1:80`、`198.51.100.1:443` 均 `ok=false os=10013`；子进程 `rc=0`、`CHILD_PROBE ok=false os=10013 ; ok=false os=10013`，覆盖后代。
- **隔离账户与进入方式**：本机 `pcx-t2` 存在、Enabled、仅属 `Users` 组；以既有本机凭据目标 `Domain:interactive=ZHN-TBXG2IAH\pcx-t2` 经 `runas /savecred` 进入（仅列目标名，未读值、未改凭据、未删旧凭据）。
- **跑前基线（`pre_run_inspect.json`，08:13:09）**：`identity_ok=true`、`is_elevated=false`、`reparse_precondition_ok=true`；`fixture_localappdata_total=7/related=0`、`temp_total=3/related=0`、`cred_total=0`、`pipe_total=376/related=0`、`proc_total=380`（`proc_pcryoxy_daemon=0`、`proc_cmdkey=0`、`proc_xray=1` 系本机既有代理进程，未触碰）、监听 `53` 条 / FNV `a8a1a386b8d5e252`；`pcx-t2` HKCU 代理 4 项均 `present=false`。
- **撤销与独立复核**：测后所有者在管理员 PowerShell 运行 `tools\fw-disable.ps1`。该脚本第 5–6 行先 `Remove-NetFirewallRule`，随后第 8 行在 `$ErrorActionPreference='Stop'` 下用 `Get-NetFirewallRule -Direction Outbound -Action Block -Enabled True` 计数，因命中 0 条抛 `ObjectNotFound` 而中止输出——属脚本健壮性缺陷（计数查询遇零命中会抛异常），删除动作已在此之前完成。**08:21:43 UTC+8 独立复核**：目标规则 `0` 条、`OUTBOUND_BLOCK_ENABLED_TOTAL=0`、三 Profile 均 `NotConfigured`、防火墙规则注册表值中无该规则残留（`0`）。**08:21:54 复探**：回环成功、对外两目标及子进程均回到 `ok=false os=-1`（超时未拦截），限出已完全恢复。

## 五、离线构建、清单唯一命中、外层限时与执行口径

- **离线构建一次**（交互账户，独立 `CARGO_TARGET_DIR=C:\tmp\pC09-2of16-20261229\target`、`TMP/TEMP=C:\tmp\pC09-2of16-20261229\buildtmp`、`CARGO_HOME/RUSTUP_HOME` 指向 `~/.agent-tools/runtimes/rust/…`、`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`RUSTC_WRAPPER=` 置空）：`cargo 1.100.0 (3acc79c0c 2026-11-05)`、`rustc 1.100.0 (0ef1bc386 2026-11-09)`；命令 `cargo test --locked --offline -p pcryoxy-daemon --lib --no-run`；`rc=0`，Cargo `Finished … in 32.04s`，墙钟 `32204 ms`（`build_stdout.log` 摘要 `d8b50ab5…`）；生成唯一库测试产物 `target\debug\build\pcryoxy-daemon\cfd905e74701fb7f\out\daemon_server-cfd905e74701fb7f.exe`，`23469056` B，SHA-256 `8fcd2e958cabf38144201b747586bb6f623dc81b0a896bed3de43cbf14b06305`（跑后一致）。未下载、未装依赖或工具链。
- **清单唯一命中**（专属隔离账户经同一外层执行器，08:13:58.933 起，`--timeout-ms 30000`、调用方轮询 45s）：`rc=0`、`duration_ms=163`、`job_total_processes=2`、`job_active_processes=0`、`reaped` 正常、`injected_env_keys=[]`；完整列表 `32` 项（原始 stdout 未换行 `fac429ad…`），目标完整名
  `service::tests::windows_loopback_first_case::pc09_windows_internal_obs::windows_offline_loopback_two_node_manual_probe_internal_obs`
  精确命中 **1 次**（零多命中、零漏命中）；对应源码 `tree/crates/daemon-server/src/service.rs` L8009–8011 已核 `#[test]` 与 `#[ignore = "requires pinned PC07_XRAY_BIN + approved Geo SHA-256 in an isolated Windows account"]`。
- **外层独立总限（事前记录，`outer_timeout_plan.json`，08:14:38）**：`runner_timeout_ms=300000`、`caller_wait_deadline_ms=330000`、`reap_margin_ms=30000`，超限即败、`TerminateJobObject` 强制终止。该值系本批独立设定的固定总限，**未照抄上轮结果，也未由用例内部 150s 常量推算**。
- **执行口径**：专属隔离账户经外层执行器 `tools\pc09obsrunner.exe`（Win32 Job Object `KILL_ON_JOB_CLOSE`、`CREATE_SUSPENDED` 入 Job 后 `ResumeThread`、轮询至 `ActiveProcesses==0`；环境块白名单剥离；stdout 落盘；资产持有至收空后释放）执行：工作目录 `tree\crates\daemon-server`，参数 `<完整名> --exact --ignored --nocapture --test-threads=1`，注入 5 键 `PC07_XRAY_BIN`、`PC09_APPROVED_GEOIP_SHA256`、`PC09_APPROVED_GEOSITE_SHA256`、`PC09_ALLOW_FIXTURE_CRED_CLEANUP=1`、`RUST_BACKTRACE=1`（只记键名不记原值以外的额外项）。
- **启动方式说明（如实披露）**：08:14:42 首次以 `runas` 直接传递整条长引号命令行时，`runas.exe` 报 `-2147024809 参数错误`（`0x80070057`），**未创建任何子进程、未生成结果文件、未执行用例**；随即改为固定参数包装脚本 `tools\run_internal_obs.cmd`，于 08:20:25.085 UTC+8 启动，即唯一一次执行，非测试重试。

## 六、逐项外部核验、脱敏摘要与时间线

- **执行结果**：`rc=0`，runner `duration_ms=4893`；Rust 测试输出 `test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 31 filtered out; finished in 4.71s`；`timed_out=false`、`forced_terminate=false`、`root_exited=true`、`exit_code=0`、`job_total_processes=10`、`job_active_processes=0`、`job_terminated_processes=0`、`active_at_root_exit=0`、`accounting_ok=true`；`hold_ok=true`（3 文件 + 1 目录）、`hold_span_ms=4893`、`hold_released_after_reap=true`；`log_bytes=1283`。
- **清场前脱敏摘要（stdout 原文，`1553419d…`）**：
  `pc09-win-loopback-internal-obs-precleanup: first_err=none setup=ok ownership=key_id_recorded business=ok drain=ok daemon_join=ok ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(fwd1:ok,fwd2:ok,http:ok,stub:ok) constructed=1 dropped=1 adapter_release=ok pre_stop=ok post_stop_internal=ok final_gate=ok clean_counts=ok cleanup_precond=Ok(()) ext_base=t(2/2/0/1) p1(1/1/1/0) p2(1/1/1/0) ext_stages=first:base,replay:eq,biz_end:eq,post_stop:eq relay_teardown=p1(clean=1/err=0),p2(clean=1/err=0) batch=b1 g=(2/2/2) l=(2/2/2) t=(2/0/2) ht=(2/0/2) map=(1, 1, 0, 0, 0, 0, 0) json=true ext=true live=true host_win=true pipe_port_descendant_audit=outer_verifier milestones=[first=#3(2915ms),replay=#4(2916ms),final=#5(2917ms),disc=#6(2917ms),drain_start=#7(2917ms),drain_done=#20(3916ms),drain_cut=none,stop=#21(3916ms),stop_res=ok@#22(3979ms),reap_fwd=#23(3981ms),fwd_res=ok@#24(4003ms),reap_other=#25(4003ms),other_res=ok@#26(4029ms)]`
- **清场后脱敏摘要**：
  `pc09-win-loopback-internal-obs-postcleanup: final_first_err=none cleanup=ok final_empty=ok`
- **按草案第 6 点逐维度对照**（摘要原样 token；摘要未单列者按草案标「由断言覆盖」，不臆造实测值）：

| 草案维度 | 摘要实测 / 标注 |
|---|---|
| 清场前后两段脱敏摘要与实际退出码 | 两段原文如上；`exit_code=0`、`1 passed; 0 failed` |
| 双节点逆序输入 | 摘要未单列 → 由断言覆盖（`business=ok`） |
| 并发设置 16 | 摘要未单列 → 由断言覆盖 |
| 真实 IPC 手动一轮 | `ipc_probe=ok` |
| 恰一批 | `batch=b1` |
| 各一成功 | `constructed=1`、`dropped=1`、`adapter_release=ok` |
| 两层许可各取 2 还 2 | `g=(2/2/2)`、`l=(2/2/2)` |
| 传输实发 2、在途 0 | `t=(2/0/2)`、`ht=(2/0/2)` |
| 峰值分别为 1 或 2 | 摘要未单列 → 由断言覆盖（`business=ok`） |
| 启动映射正对照 1；稳定期、提交、重放不增加映射或探测 | `map=(1, 1, 0, 0, 0, 0, 0)` |
| 两层代次、实例关联、轮次与命令各完成一次 | 摘要未单列 → 由断言覆盖 |
| 两路各回传一次、目标两次 204、零错 | `ext_base=t(2/2/0/1) p1(1/1/1/0) p2(1/1/1/0)`；`relay_teardown=p1(clean=1/err=0),p2(clean=1/err=0)` |
| 断开后按既有期限双路 clean=1、err=0 | `relay_teardown=p1(clean=1/err=0),p2(clean=1/err=0)` |
| 逐段断言与外部四阶段数值或差额 | `ext_stages=first:base,replay:eq,biz_end:eq,post_stop:eq`；`json=true ext=true live=true host_win=true` |
| 收取、适配器构造与释放各一 | `reap=(fwd1:ok,fwd2:ok,http:ok,stub:ok)`、`constructed=1`、`dropped=1`、`adapter_release=ok` |
| 写锁复取 | `writer_reacquire=ok` |
| 最终指针 | `final_pointer=ok` |
| IPC | `ipc_probe=ok` |
| 清场与核空 | `cleanup=ok`、`final_empty=ok`；`cleanup_precond=Ok(())`、`clean_counts=ok`、`pre_stop=ok`、`post_stop_internal=ok`、`final_gate=ok`、`first_err=none`、`final_first_err=none`、`setup=ok`、`ownership=key_id_recorded`、`drain=ok`、`daemon_join=ok`、`pipe_port_descendant_audit=outer_verifier` |
| 未输出的内部量 | 如实标「由断言覆盖」；无「未取得」项（本用例未失败，全部阶段有断言覆盖） |

- **时间线（摘要原样）**：`first=#3(2915ms)` → `replay=#4(2916ms)` → `final=#5(2917ms)` → `disc=#6(2917ms)` → `drain_start=#7(2917ms)` → `drain_done=#20(3916ms)`（`drain_cut=none`）→ `stop=#21(3916ms)` → `stop_res=ok@#22(3979ms)` → `reap_fwd=#23(3981ms)` → `fwd_res=ok@#24(4003ms)` → `reap_other=#25(4003ms)` → `other_res=ok@#26(4029ms)`。

## 七、跑后外部核对、核空与证据留存

- **跑后 inspect（`post_inspect.json`，08:20:38 UTC+8）**：`fixture_localappdata_total=7/related=0`、`temp_total=3/related=0`、`cred_total=0`、`pipe_related=0`、`proc_pcryoxy_daemon=0`、`proc_cmdkey=0`、`proc_xray=1`（既有进程未受影响）、`proc_total=364`（系统后台自然波动，相关项均 0）；监听端口跑前 `53` / `a8a1a386b8d5e252` → 跑后 `53` / 同一 FNV，差额 `0`（`added_ports=[]`、`removed_ports=[]`）；`pcx-t2` HKCU 代理 4 项保持 `present=false` 无漂移。
- **跑后审计（`post_audit.json`，08:20:44）**：11 项输入全部与跑前一致；三件资产摘要不变；测试产物摘要与大小不变；`tree`、`assets`、`target` 链无重解析。
- **证据文件**（均位于 `C:\tmp\pC09-2of16-20261229\evidence\`，工作根保留待 G 复核，未经指示不清理）：`pre_audit.json`（`4db7a723…`）、`pre_inspect.json`（`d44202e0…`，12-29 规则前）、`pre_probe_net.json`（`eb11c6c6…`）、`id_probe.txt`（`4fce5368…`）、`post_rule_probe_net.json`（`0db07e21…`）、`pre_run_inspect.json`（`0ef79243…`）、`build_versions.txt`（`b9e165b6…`）、`build_stdout.log`（`d8b50ab5…`）、`build_artifact_sha256.txt`（`12a58eb5…`）、`list_run\pc09_runner_stdout.log`（`fac429ad…`）、`list_run\pc09_runner_result.json`（`dd90da46…`）、`outer_timeout_plan.json`（`63a656eb…`）、`main_run\pc09_runner_stdout.log`（`1553419d…`）、`main_run\pc09_runner_result.json`（`2baa3f5c…`）、`post_inspect.json`（`c5b52341…`）、`post_audit.json`（`93f59b70…`）、`post_disable_probe_net.json`（`eb11c6c6…`）。
- **工具与外层执行器**：`tools\pc09obsrunner.exe`（`405504` B / `9C6E5A51…`，源码 `tools\src\runner.rs` 纯 std + Win32 FFI）；`tools\fw-enable.ps1`、`tools\fw-disable.ps1`、`tools\run_internal_obs.cmd`、`tools\run-elevated.ps1`（未使用）。

## 八、未执行项、边界与交接

- **未执行**：未重试用例（唯一测试进程 1 个）；未跑旧外部首例、旧等待矩阵、已过无核心组、`pc09_internal_obs_unit_tests` 其余 31 项、其他忽略项、Linux 或全库；未改产品、锁、依赖或测试；未动系统代理、未测外网；未下载；未合入、结卡、部署。
- **真实性与豁免边界**：独立性豁免来自所有者，本详证如实记载「本会话曾参与实施、所有者豁免并指定」事实与经 `8355c65` 登记的来源，**不自行签通过**，交 `#g-review` 独立复核裁定。
- **遗留说明**：`fw-disable.ps1` 在目标规则为 0 时的计数查询会抛 `ObjectNotFound`（健壮性缺陷），本次撤销动作已由独立复核确认完成，后续如需复用须先修脚本（本批未改）。临时系统规则当前已撤销并恢复原状。
- `H` 未交还、`B2` 草案、`06` 冻结；本批仅交本人脱敏回执，未代签、未代实施、未代 G。
