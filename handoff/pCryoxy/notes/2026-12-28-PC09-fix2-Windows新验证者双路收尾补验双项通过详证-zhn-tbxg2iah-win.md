---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify2
model: Gemini Neon (High)
status: doing（新验证者 Windows 双路收尾两项精确补验均一次通过，核空与临时限出恢复完成，交 #g-review 独立复审）
---

# 09 · PC-09-fix2 · Windows 新验证者双路收尾补验双项通过详证

2026-12-28 17:30–17:53 UTC+8。独立验证会话 `#pc09-win-verify2`（已登记 Windows 验证终端及专属隔离账户）依 G 签署 `ecd2d5d321e0b4fc535e55820a231d37b2ba0bfc` 与所有者 17:30 UTC+8 明确指定及全批授权，对 Gitee `agent/antigravity/pc09-fix2` 提交 `80949b36fd68e6b2f0d449fd13b9d832350cbca0` 与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 的只读组合树 `cbf9d00365bf5fa150d2d51e4482791558ee39ae` 原样归档完成锁定离线构建与两项精确核验。未改认领、产品、锁文件、依赖或测试。

## 一、授权、接续登记、对象与归档核对

- **授权与登记**：17:25–17:30 UTC+8 完成 T2 只读核对并报告身份确认后，所有者明确「指定本会话为验证者。其他都批准」（包含专属隔离账户进入、两项各一次、首例执行、门限内清场及临时限出规则创建与撤销）。17:34 UTC+8 已在 `memory/projects/pCryoxy.md` 追加独立验证接续登记并双推（commit `6f94543b195825a5d0f1c7d32d2c2856ee897f4f`）。
- **对象与原样归档**：从本地 `~/source/pCryoxy` 核验 `80949b36fd68e6b2f0d449fd13b9d832350cbca0`（唯一父 `0ed479add748f6d1cc5b15222d45bb888e4cec21`、提交树 `d87e2b49d36024f1d222c2eb43ff417aa4176202`、组合树 `cbf9d00365bf5fa150d2d51e4482791558ee39ae`），以 `git archive` 原样展开 `338` 个文件至本批独立工作根；产品主仓与 worktree 全程清洁未触碰。
- **10 项输入 SHA-256（跑前 `pre_audit.json` 与跑后 `post_audit.json` 逐项一致）**：
  - `Cargo.lock`：`e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78`
  - `crates/daemon-server/src/tests.rs`：`11c2139d3436aba438573b0b756174a9f9b89ef575911b17e347f2e6bf23f75a`
  - `crates/daemon-server/src/gateway.rs`：`bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9`
  - `crates/daemon-server/tests/lifecycle.rs`：`92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a`
  - `crates/daemon-server/tests/thin_client.rs`：`341da7e2678816658941f9667ac8adad8a43ec12888924d9bfc1503d0f67f4f9`
  - `crates/runtime-host/src/host.rs`：`6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7`
  - `crates/runtime-host/src/recovery.rs`：`715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c`
  - `crates/daemon-server/src/service.rs`：`6b3e31516dbb4b1aac9d710af640d2c1ffacbd15468533b84a5f0271e6e5ee41`（`7315` 行、`308343` 字节、blob `d311aa7a11d92e354fca15b51e0eccdf8043243a`）
  - `contracts/core-lock.json`：`ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`
  - `contracts/geo-lock.json`：`14ee514b9803ad74663f2d29172e2a3706f28ff32b0b7dca7d92e4cb5d0d5147`

## 二、锁原文、离线资产、标签复算与持有

- **程序化读锁**：直接解析组合树 `cbf9d003` 内 `contracts/core-lock.json` 与 `contracts/geo-lock.json` 原文并校验 64 位小写十六进制格式后生成 `lock_expectations.json` 与第二项配置（未从会话摘要手抄、未从实物反填）。
- **离线来源与复算**（来自 `~/.agent-tools/cache/pCryoxy/`，按 `docs/BUILD.md` 第 32–51 行原样复制到本批资产目录，未下载）：
  - `xray.exe`：`34864640` B / `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`（离线压缩包 `Xray-windows-64.zip` `16697596` B / `1262522266337b824f07beb8e1375786b437683b3890105469088f8e17e0a69d`）。
  - `geoip.dat`：`2155495` B / `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`（压缩包 `geoip-lite.dat.gz` `549453` B / `c645efc9c90f28bf285c9f7a1b5d91d038a191491a4de97f615a6b341f46f372`；必需标签 `[private, cn]`；独立解析 protobuf 顶层类目按 `{kind}:{tag}\n` 排序计算得 `22` / `ae54ceb83c1ca1cff95df614fbde7be0f3d2e66bcf1fed8f040595b91305c7b9`，与锁一致）。
  - `geosite.dat`：`7729108` B / `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`（压缩包 `geosite.dat.gz` `2401051` B / `ede00a7fd33a5dba1afbb5628bad1ca5b30964f25b0aadef13f5de83de85c0f6`；必需标签 `[cn, geolocation-!cn, category-ads-all, category-ads]`；独立解析得 `1573` / `9140ca82793e868f37d33f734de9b1cbbbaa3b38c8422149d56a05a54c092f04`，与锁一致）。
- **无重解析与全周期持有**：本批独立工作根、资产目录及三件实物链均无 `ReparsePoint` 属性。外层执行器在子进程创建前以只读共享打开 3 个资产文件、以禁止删除方式打开资产目录（`hold_files_requested=3/acquired=3`、`hold_dirs_requested=1/acquired=1`、`hold_ok=true`），持有至子进程退出且 Job 活跃进程归零后才释放（`hold_span_ms=4501`、`hold_released_after_reap=true`）；测试内 `verify_pinned_windows_xray()` 再次校核同一资产路径与摘要，宿主与桩共用该实物。

## 三、隔离前置、临时限出与恢复核验

- **跑前前置核查**：初始检测启用态出站 Block 规则为 `0`，Domain/Private/Public 三 Profile 出站默认动作均为 `NotConfigured`；专属隔离账户存在、已启用、仅属 `Users` 组。
- **临时限出创建与独立复核**：所有者在管理员会话执行本批 `fw-enable.ps1`（`2026-12-28T17:48:11+08:00`），仅针对专属隔离账户 SID 创建出站 Block 规则 `PC09-Verify2-OutboundBlock-20261228`（`Profile=Any`、`Enabled=True`）；独立只读复核 `RULE_COUNT=1`、`OUTBOUND_BLOCK_ENABLED_TOTAL=1`。
- **隔离账户内联探针（`pre_inspect.json`）**：以专属隔离账户运行外层执行器 `inspect --probe-net`，核 `identity_ok=true`、`is_elevated=false`、`is_system=false`、`reparse_precondition_ok=true`；回环 TCP 成功（`loopback_tcp_ok=true`），文档保留地址 `192.0.2.1:80` 与 `198.51.100.1:443` 均 `ok=false`、`os=10013`，子进程 `child-net-probe` 亦返回 `child_rc=0`（两目标均 `os=10013`，覆盖后代）。
- **跑前基线**：专属夹具根 `0`、TEMP 相关项 `0`、`cmdkey` 相关目标 `0`、命名管道 `0`、`pcryoxy-daemon.exe` `0`、`cmdkey.exe` `0`、HKCU 代理 4 项均 `ABSENT`、监听端口 `138` 条、仅存在交互运行侧既有 `xray.exe` `1` 个（未触碰）。
- **临时限出撤销与独立复核**：测后所有者执行 `fw-disable.ps1`（`2026-12-28T17:51:47+08:00`），输出 `TARGET_RULE_COUNT=0`、`OUTBOUND_BLOCK_ENABLED_TOTAL=0`；`2026-12-28T17:53:04+08:00` 独立复核确认目标规则 `0` 条、启用态出站 Block 规则 `0` 条、三 Profile 均恢复 `NotConfigured`。

## 四、构建、外层执行器、外层限时与执行口径

- **离线构建一次**：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`RUSTC_WRAPPER=` 下于交互构建账户执行 `cargo test --locked --offline -p pcryoxy-daemon --lib --no-run`（`rustc/cargo 1.100.0`），Cargo 耗时 `45.44s`（墙钟 `45569 ms`），`rc=0`，生成唯一库测试产物（`21796864` B、SHA-256 `30c5f5e5639dc26963065a29bad223dcbfbce9f8eafa6648e3139fb9e5eaa377`）。未下载、未安装依赖或工具链。
- **外层受控执行器**：纯 `std` + Win32 FFI 编译 `pc09v2runner`（`382976` B / `296cbd52bb044ca3e6a274d9d0c05b5f747ca9f79ecdca154ef027084b94c393`，源码 `9515c8a326ef4443cbe6e0499ced2b9c69920ded5b327b81ebfc8b6f010125d2`），采用 Win32 Job Object（`KILL_ON_JOB_CLOSE`、挂起创建入 Job 后恢复）、环境变量白名单剥离、stdout/stderr 落盘、4 句柄资产持有及退出后强制收取至 `active_processes=0`。
- **外层限时配置（独立于用例内部 `150s` 等待预算）**：
  - `--list`：runner `OUTER_TIMEOUT_MS=30000` / 调用方轮询 `45s`；
  - 第一项：runner `OUTER_TIMEOUT_MS=60000` / 调用方轮询 `90s`；
  - 第二项：runner `OUTER_TIMEOUT_MS=240000`（远高于 `150s` 内部预算并覆盖 `40s` 停机收取预留与 Job 收取窗口）/ 调用方轮询 `270s`；未触发超时。
- **目标唯一命中与执行口径差异**：经专属隔离账户运行同树库测试产物 `--list --format=terse`（`rc=0`，`216 ms`，`reap_confirmed=true`），共 `19` 项，两目标均精确命中 `1` 次；测试由专属隔离账户直接运行同树预构建二进制（参数 `<完整测试名> --exact [--ignored] --nocapture --test-threads=1`，工作目录为归档树 `crates/daemon-server`），未在隔离账户内以 `cargo test` 包装复现。旧 `windows_cleanup_and_ipc_decision_matrix_in_memory` 与 `windows_relay_teardown_evidence_matrix_in_memory` 函数体未变，未重跑。

## 五、逐项实测与时间线对齐

### 1）无核心新矩阵：`windows_relay_drain_wait_matrix_in_memory`

- **执行口径**：专属隔离账户，未传 `--ignored`，未传核心/Geo/清场许可（`injected_env_keys=[]`），开始 `17:50:44.548+08:00`。
- **结果**：`rc=0`，runner `36 ms`（测试 `0.00s`），`1 passed; 0 failed; 0 ignored; 0 measured; 18 filtered out`，`timed_out=false`，`job_total_processes=2`，`job_active_processes=0`，`reap_confirmed=true`。
- **中段核空（`mid_inspect.json`）**：夹具根 `0`、TEMP `0`、`cmdkey` `0`、命名管道 `0`、`pcryoxy-daemon.exe` `0`、监听端口 `138`、既有 `xray.exe` 与代理状态无变化。

### 2）双节点本机回环首例：`windows_offline_loopback_two_node_manual_probe_first_case`（`--exact --ignored`）

- **执行口径**：专属隔离账户，注入 `PC07_XRAY_BIN`、两项锁内批准 Geo SHA-256、`PC09_ALLOW_FIXTURE_CRED_CLEANUP=1`、`RUST_BACKTRACE=1`，持有 3 文件 + 1 目录句柄，开始 `17:50:59.729+08:00`。
- **结果**：**通过（`rc=0`）**，runner `4480 ms`（测试 `4.45s`），`1 passed; 0 failed; 0 ignored; 0 measured; 18 filtered out`，`timed_out=false`，`job_total_processes=10`，`job_active_processes=0`，`job_terminated_processes=0`，`forced_terminate=false`，`reap_confirmed=true`，`hold_ok=true`，`hold_span_ms=4501`，`hold_released_after_reap=true`。
- **完整脱敏自报原文**：
  `pc09-win-loopback-first-case: setup=ok ownership=key_id_recorded business=ok(t_204=2,p1_rt=1,p2_rt=1,peak=1,replay_eq=true,final_eq=true) daemon_started=true daemon_join_ms=64 ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(ok,ok,ok,ok) clean_counts=ok drain_wait=ok drain_evidence=[both_clean] final_gate=ok final_gate_evidence=[ok] cleanup=Ok("cred_deleted_and_root_removed") geoip_sha256=0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab geosite_sha256=808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb platform=None pipe_port_descendant_audit=outer_verifier scope=external_only relay_milestones=[first=#3(2761ms),replay=#4(2762ms),final=#5(2763ms),disc=#6(2763ms),drain_start=#7(2763ms),drain_done=#20(3774ms),drain_cut=none,stop=#21(3774ms),stop_res=ok@#22(3838ms),reap_fwd=#23(3840ms),fwd_res=ok@#24(3862ms),reap_other=#25(3862ms),other_res=ok@#26(3888ms)] p1_evidence=[acc=1,conn=1,rt=1,clean=1,err=0;conns=[c1:verdict=clean,setup=nonenone,join=ok@relay_drain_start#18(3760ms),up=up(r=116,w=116,term=eof@relay_drain_start#14(3760ms),err=nonenone,hc=ok@relay_drain_start#15(3760ms)),down=down(r=67,w=67,term=eof@relay_drain_start#16(3760ms),err=nonenone,hc=ok@relay_drain_start#17(3760ms)),done=@relay_drain_start#19(3760ms)]] p2_evidence=[acc=1,conn=1,rt=1,clean=1,err=0;conns=[c1:verdict=clean,setup=nonenone,join=ok@relay_drain_start#12(3760ms),up=up(r=116,w=116,term=eof@relay_drain_start#10(3760ms),err=nonenone,hc=ok@relay_drain_start#11(3760ms)),down=down(r=67,w=67,term=eof@relay_drain_start#8(3759ms),err=nonenone,hc=ok@relay_drain_start#9(3759ms)),done=@relay_drain_start#13(3760ms)]]`

| 维度 | `p1`（第一路） | `p2`（第二路） |
|---|---|---|
| 连接/接受/回传 | `acc=1, conn=1, rt=1` | `acc=1, conn=1, rt=1` |
| 上行读写与终点 | `r=116, w=116`, `eof@relay_drain_start` #14 (`3760ms`) | `r=116, w=116`, `eof@relay_drain_start` #10 (`3760ms`) |
| 上行首错与半关闭 | `err=none`, `hc=ok` #15 | `err=none`, `hc=ok` #11 |
| 下行读写与终点 | `r=67, w=67`, `eof@relay_drain_start` #16 (`3760ms`) | `r=67, w=67`, `eof@relay_drain_start` #8 (`3759ms`) |
| 下行首错与半关闭 | `err=none`, `hc=ok` #17 | `err=none`, `hc=ok` #9 |
| `join` / 收集完成 | `ok@relay_drain_start` #18 / `done` #19 (`3760ms`) | `ok@relay_drain_start` #12 / `done` #13 (`3760ms`) |
| 计数与判定 | `clean=1, err=0, verdict=clean, setup=none` | `clean=1, err=0, verdict=clean, setup=none` |

- **时间线对齐**：`first=#3(2761ms)` → `replay=#4(2762ms)` → `final=#5(2763ms)` → `disc=#6(2763ms)` → `drain_start=#7(2763ms)` → 双路完成 `#8..#19(3759–3760ms)` → `drain_done=#20(3774ms)`（`drain_cut=none`）→ `stop=#21(3774ms)` → `stop_res=ok@#22(3838ms)` → `reap_fwd=#23(3840ms)` → `fwd_res=ok@#24(3862ms)` → `reap_other=#25(3862ms)` → `other_res=ok@#26(3888ms)`。注：`drain_evidence=[both_clean]`（未触发失败分支，故无 `p1_obs/p2_obs` 报错后缀；该字段语义为各路终态发布时间而非轮询观测时间）。
- **旧 `101` 单列保留（不混入本次）**：上轮 `98b01de` 与 `e00cb11`（`96d7b47`）均在停机阶段上行重置 `os=10054` 致 `clean=0, err=1` 退出 `101`；本版 `80949b3` 在停机前等待双路自然收尾后，双路于 `relay_drain_start` 阶段均以 `eof` 洁净结束，零错误。

## 六、第 6 步外部核验、监听端口差额与清场

- **测试内业务与状态闭环**：双节点、并发设置 `16`、真实 IPC 手动探测（`ipc_probe=ok`）、同会话查询回执与原样重放（`replay_eq=true`、`final_eq=true`）、事件与健康变化、两路各一次回传（`p1_rt=1, p2_rt=1`）且靶点两次 `204` 零错、业务总数不增；守护进程 `64 ms` 退出、写锁重取 `ok`、最终指针 `ok`、四路收取 `(ok,ok,ok,ok)`。
- **外部核空与差额（`post_inspect.json` / `post_audit.json`）**：
  - 专属夹具根 `0`（`cleanup=Ok("cred_deleted_and_root_removed")`）、TEMP 相关项 `0`、`cmdkey` 相关目标 `0`、命名管道 `0`、`pcryoxy-daemon.exe` `0`、`cmdkey.exe` `0`、Job 活跃进程 `0`、既有 `xray.exe` 未受影响。
  - 监听端口跑前 `138` → 跑后 `138`（`added_ports=[]`、`removed_ports=[]`）；HKCU 代理 4 项保持 `ABSENT` 无漂移。
  - 10 项输入、3 件资产与测试二进制跑后 SHA-256 与跑前完全一致，零重解析属性。

## 七、未执行项与边界

- **未执行**：未重试、未复跑已过旧矩阵、未修改失败门槛或锁文件、未扩跑至整库、`17/33` 节点、其他生产矩阵、更新重放或统一门禁。
- **保留与交接**：Linux 写锁 P1 已通过与 Windows `154` 过 `2` 忽略沿用；`H` 未交还、`B2` 草案、`06` 冻结；未代签、合入、结卡或部署。送 `#g-review` 独立复审。
