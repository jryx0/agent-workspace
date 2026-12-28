---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
status: doing（内存矩阵 1/1 通过；双节点手动回环首例 1 项失败于收尾计数断言 teardown_counts，其余门均 ok，清场已执行且外层核空；未重试，送 G 复审裁定）
---

# 09 · PC-09-fix2 · Windows 双节点手动回环首例独立验证详证

2026-12-28 10:33–11:00 UTC+8。执行独立验证会话 `#pc09-win-verify`（登记终端验证账户）。对象为 G 签署 `595263e` 指向的 Gitee `agent/antigravity/pc09-fix2` 提交 `98b01de56750b88b45ac96e0ad49f2e8e611f17a`（唯一父 `46c41ccc44eb866227667f4d7e4c8d0971987c5c`、树 `fe0919f1846ac56626a94152ca5cfb785b88a013`）与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 的只读组合树 `248cd35c346b65cc39fa4cc065856afe9c70b541`（`service.rs` SHA-256 `49f93d93154ca1f5f6ffd5a56c49514af35865b9a7d6898a834d365d0df54a31`）。未改认领、产品、锁文件、测试、`#[ignore]` 或依赖。

## 一、授权与对象/归档核对

- **授权**：所有者经裁定明确「批准，按上批方式进入」；前置核对发现本机无既有的「仅回环」独立出站限出（三 Profile 出站默认允许、启用态出站 Block 规则 0 条、两账户均无建规则权限），按提示词「先核前置，任一缺失即停报」停报后，所有者另行授权「授权我提权建规则」，并在本机管理员会话执行本批准备的临时规则脚本两次（创建与撤销）。提交/推送授权仅限本人在认领范围内的脱敏回执、项目记忆与 handoff，不扩大执行范围。
- **只读组合树与归档**：临时裸仓仅只读引用源仓对象库，复算 `git merge-tree --write-tree 98b01de d352ca2` = `248cd35c346b65cc39fa4cc065856afe9c70b541`，`rev-list --merges` 0 条；`git archive 248cd35` 原样展开 338 个文件到本批独立工作根，未改任何源码。
- **10 项输入 SHA-256（跑前 10:56 与跑后 10:57 两次复算逐项一致）**：
  - `Cargo.lock` `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78`
  - `crates/daemon-server/src/tests.rs` `11c2139d3436aba438573b0b756174a9f9b89ef575911b17e347f2e6bf23f75a`
  - `crates/daemon-server/src/gateway.rs` `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9`
  - `crates/daemon-server/tests/lifecycle.rs` `92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a`
  - `crates/daemon-server/tests/thin_client.rs` `341da7e2678816658941f9667ac8adad8a43ec12888924d9bfc1503d0f67f4f9`
  - `crates/runtime-host/src/host.rs` `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7`
  - `crates/runtime-host/src/recovery.rs` `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c`
  - `crates/daemon-server/src/service.rs` `49f93d93154ca1f5f6ffd5a56c49514af35865b9a7d6898a834d365d0df54a31`
  - `contracts/core-lock.json` `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`
  - `contracts/geo-lock.json` `14ee514b9803ad74663f2d29172e2a3706f28ff32b0b7dca7d92e4cb5d0d5147`

## 二、资产锁定与来源核对

- **锁文件**：`contracts/core-lock.json` 的 Windows `x86_64-msvc`（ABI none）记录归档 `Xray-windows-64.zip` 16697596 B / `1262522266337b824f07beb8e1375786b437683b3890105469088f8e17e0a69d`，可执行 `xray.exe` 34864640 B / `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`。`contracts/geo-lock.json`：数据集 `geo-20261129235146-ae3b02e85eb67a54`（上游 tag `20261129235146` / commit `0f8082e3b11bbe8ee65f26de86cbd2e0d510c983` / 发布 `2026-11-29T23:52:49Z`，`cnMeaning=in-cn`、`geoipFlavor=lite`、`adsCategory=category-ads-all`）；`geoip.dat` unpacked 2155495 B / `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`（压缩包 `geoip-lite.dat.gz` 549453 B / `c645efc9c90f28bf285c9f7a1b5d91d038a191491a4de97f615a6b341f46f372`；必需标签 `[private, cn]`，核验标签数 22 / `ae54ceb8…`）；`geosite.dat` unpacked 7729108 B / `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`（压缩包 `geosite.dat.gz` 2401051 B / `ede00a7f…`；必需标签 `[cn, geolocation-!cn, category-ads-all, category-ads]`，核验标签数 1573 / `9140ca82…`）。
- **实物来源与核对**：依 `docs/BUILD.md` 第 32–51 行，对锁定离线缓存逐件复算大小与 SHA-256，与锁一致（含两个压缩包）；未下载、未改锁、未从待验文件反填。因测试要求 `core_dir` 内同时具备三件实物且隔离账户需可读，将三件实物原样复制到本批自建资产目录（本批工作根下新建，源与目标摘要一致，非下载），目录及三文件路径链均无重解析属性；隔离账户侧以 `certutil -hashfile SHA256` 复算三件摘要一致。
- **持有与补位**：外层自编 `pc09runner` 在子进程创建前对三件实物以只读共享打开、对资产目录以不共享删除方式打开，共持 4 个句柄至子进程退出后（`hold_ok=true`、`held_handle_count=4`）；测试内部 `verify_pinned_windows_xray()` 另持同一实物与目录句柄至结束后经报告行回报两 Geo SHA-256（`0763120a…`/`808ec374…`），两处均确认。

## 三、隔离前置与临时限出（披露）

- **身份**：专属隔离账户为登记验证账户，仅属 `Users` 组、非管理员；身份探针与运行结果均回报 `USERNAME` 为隔离账户、`USERPROFILE`/`LOCALAPPDATA`/`TEMP` 指向其独立档案；运行账户为非管理员交互账户。
- **夹具基址基线**：隔离账户 `LOCALAPPDATA` 列表跑前/跑后均仅含一个既有旧目录 `pcryoxy-xacct`（属性时间 2026-11-23 08:22，早于本批，成因为既往往期测试命名；本批未创建、未写入、未删除、未遍历其中内容）。本批目标专属根模式 `.pc09-win-loopback-first-<pid>-<nanos>` 跑前不存在，测试自报 `setup=ok`；跑后不存在。`TEMP` 中本批相关条目 0；`cmdkey /list` 中 `pCryoxy` 目标 0。
- **临时出站阻断规则（本批唯一系统策略改动，已披露并撤销）**：
  - 原因：本机三防火墙 Profile 出站默认 `NotConfigured`（允许），启用态出站 Block 规则 0 条，运行账户与隔离账户均无权建规则，而本批禁止改系统代理、禁止外连且需限出覆盖整棵后代树；按警示停报后获所有者明确授权。
  - 创建：所有者于 10:49 在本机管理员 PowerShell 执行准备脚本。规则 `pc09-verify-egress-block-pcx-t2`（GUID `{09afca5e-71c9-44c3-916d-bcb924f29acd}`），`Direction=Outbound`、`Action=Block`、`Profile=Any`、`Enabled=True`，`LocalUser` 仅绑定隔离账户 SID 的 SDDL，`RemoteUser`/`Program`/`Protocol`/`Port`/`Interface` 均 Any。踩坑记录：`New-NetFirewallRule -LocalUser` 不接受 SID/账户名，必须用 SDDL `O:LSD:(A;;CC;;;<SID>)`；首版脚本因 ASCII 编码记录乱码后改 UTF-8。
  - 限出实证（隔离账户内 `probe-egress`，10:54）：本机回环 TCP 收发正常 `LOOPBACK_TCP_OK=true`（动态端口）；对两个 TEST-NET 文档保留地址（非真实主机、非内网地址）的非回环连接，自身两次均失败 `PermissionDenied / WSAEACCES(10013)`（0 ms、15 ms）；由同一隔离账户派生的子进程连接同样 `WSAEACCES(10013)`（子进程总计 18 ms，连接 3 ms），证明规则按账户生效并覆盖后代树，且不误伤回环。
  - 撤销：所有者于 11:00:09 在管理员 PowerShell 执行撤销脚本，脚本记录 `BEFORE_RULE_COUNT=1`、`REMOVING name={09afca5e-...}`、`AFTER_RULE_COUNT=0`、`OUTBOUND_BLOCK_ENABLED_RULES_REMAINING=0`、`OK`；独立复核同名规则 0 条、启用态出站 Block 规则 0 条、三 Profile 出站恢复 `NotConfigured`。除该规则外未安装系统服务、未改系统代理、未改防火墙 Profile 配置。

## 四、外层 runner 与构建（含执行差异）

- **外层 runner**：自编 `pc09runner`（本批工作根 `tools/` 下，源码本地保留，未入共享仓/产品仓；rustc 1.100.0 `--edition 2021 -C opt-level=2 -C panic=abort` 编译，376832 B，SHA-256 `89c0a2a54b5ff792b1cef47cbe437707b06285d104708b24096324d7462ffa4a`）。能力：①`CreateJobObjectW` + `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` + 挂起创建/加入 Job 后恢复，`WaitForSingleObject` 有界等待，超时/失败即 `TerminateJobObject`（124/125）并轮询 `JobObjectBasicAccountingInformation` 至活跃进程 0；②子进程环境净化（删 `HTTP(S)_PROXY`/`ALL_PROXY`/`NO_PROXY`/`PC07_XRAY_BIN`/`PC09_APPROVED_*`/`PC09_ALLOW_FIXTURE_CRED_CLEANUP`/`RUSTC_WRAPPER`/`RUSTUP_TOOLCHAIN`，仅按配置注入白名单）；③校验运行身份 `USERNAME` 匹配隔离账户，否则拒启；④资产与目录句柄持有；⑤`inspect`、`probe-egress`、`connect-nonloop` 子命令；⑥配置经文件传参，避免命令行引号与环境变量泄露。
- **构建命令与结果**：在归档工作根 `crates/daemon-server` 对应工作区下，限定 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`RUSTC_WRAPPER=`、离线 `CARGO_HOME`（497 crates 覆盖锁）、工具链 `1.100.0-x86_64-pc-windows-msvc`、本批独立 `CARGO_TARGET_DIR`/`TMP`/`TEMP`，执行 `cargo test --locked --offline -p pcryoxy-daemon --lib --no-run`，`rc=0`，耗时 51.67 s，日志见本批 `logs/build-lib.log`。
- **产物**：唯一库测试二进制，21470720 B，SHA-256 `6d04c428c2da4532dd72e49356dbdeec403443c2ae80976076f6e82fafd69631`；`--list` 共 17 tests，其中模块前缀 `service::tests::windows_loopback_first_case::` 精确列出 2 项：`windows_cleanup_and_ipc_decision_matrix_in_memory` 与 `windows_offline_loopback_two_node_manual_probe_first_case`。
- **执行差异（沿用上批方式并披露）**：构建在交互运行账户（非隔离账户）下以限定离线环境完成，随后由隔离账户经 `runas /savecred` 启动 `pc09runner`，后者在 Job Object 内直接以 `<完整测试名> --exact [--ignored] --nocapture --test-threads=1` 运行同树该库测试二进制单例（工作目录为 `crates/daemon-server`）。未在隔离账户内以 `cargo test -- --exact ...` 包装执行；`--nocapture` 保留、无 `--test-threads` 并行（单例）。故结果以直接 harness 单例执行记录为准，构建来源与摘要已单列。
- **前置复核顺序**：身份/`LOCALAPPDATA`/`TEMP`/`cmdkey`/代理注册表标志/相关进程/命名管道基线 → 临时规则创建与独立复核 → `post-rule-inspect`（与基线一致）→ `probe-egress`（回环通、非回环阻）→ 三资产来源/大小/摘要/不可替换核对 → 跑前 10 项哈希与构建产物哈希 → 编译外层 runner → 构建库测试二进制并 `--list` → 仅此时才启动测试。任一缺失即停的条件在每步均满足后才推进。

## 五、测试 1：默认内存矩阵（唯一命中、通过）

- **精确目标**：`service::tests::windows_loopback_first_case::windows_cleanup_and_ipc_decision_matrix_in_memory`。
- **实际命令（隔离账户内，经 runner）**：`<库测试二进制> <完整名> --exact --nocapture --test-threads=1`（根命令等价于 `cargo test --locked --offline -p pcryoxy-daemon --lib -- --exact <完整名> --nocapture`；因上节执行差异，实际为直接 harness 单例）。
- **环境**：显式清除并拒绝注入 `PC07_XRAY_BIN`、`PC09_APPROVED_GEOIP_SHA256`、`PC09_APPROVED_GEOSITE_SHA256`、`PC09_ALLOW_FIXTURE_CRED_CLEANUP`（`child_env_overrides` 为空），未给该项任何核心或清场许可；`require_user=pcx-t2` 校验通过。
- **结果**：`runner_exit=0`，子进程退出码 `exit_code=0`，`timed_out=false`，耗时 82 ms（起点 10:56:48.223），`job_active_after=0`（Job 统计总进程 2、被终止 0）。日志原文：`running 1 test` → `test service::tests::windows_loopback_first_case::windows_cleanup_and_ipc_decision_matrix_in_memory ... ok` → `test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 16 filtered out; finished in 0.00s`。唯一命中（17 总数中其余 16 被过滤），无首败。

## 六、测试 2：被忽略的双节点手动回环首例（原样失败，未重试）

- **精确目标**：`service::tests::windows_loopback_first_case::windows_offline_loopback_two_node_manual_probe_first_case`。
- **实际命令（隔离账户内，经 runner）**：`<库测试二进制> <完整名> --exact --ignored --nocapture --test-threads=1`（保留 `--exact`、增加 `--ignored`，仅此项，未全量忽略）。
- **仅该次进程树注入**（`child_env_overrides`）：`RUST_BACKTRACE=1`、`PC07_XRAY_BIN`=本批资产目录内锁定 `xray.exe`、`PC09_APPROVED_GEOIP_SHA256=0763120a…`、`PC09_APPROVED_GEOSITE_SHA256=808ec374…`、`PC09_ALLOW_FIXTURE_CRED_CLEANUP=1`；其余核心/清场/代理变量均被删除（`child_env_removed_keys` 记录）。`require_user` 校验通过；4 个资产/目录句柄自子进程启动前持有至退出。
- **运行结果**：`runner_exit=0`（外层 runner 正常收取），子进程 `exit_code=101`，**0 passed; 1 failed; 0 ignored; 0 measured; 16 filtered out; finished in 3.84s**；起点 10:57:06.301，外层耗时 3878 ms，`timed_out=false`，`job_active_after=0`（Job 统计总进程 10、被终止 0）。**禁自动重试：本次仅执行一次，未重跑、未补跑、未改参数重试。**
- **测试自报行（原样，脱敏）**：
  `pc09-win-loopback-first-case: setup=ok ownership=key_id_recorded business=ok(t_204=2,p1_rt=1,p2_rt=1,peak=1,replay_eq=true,final_eq=true) daemon_started=true daemon_join_ms=82 ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(ok,ok,ok,ok) clean_counts=err cleanup=Ok("cred_deleted_and_root_removed") geoip_sha256=0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab geosite_sha256=808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16e0cc21ebb platform=None pipe_port_descendant_audit=outer_verifier scope=external_only`
- **首败原始断言（脱敏摘录）**：`panicked at crates\daemon-server\src\service.rs:3890:13: clean_counts failed: Some("teardown_counts:bad(p1_clean=0,p1_err=1,p2_clean=0,p2_err=1,h_204=2,h_err=0)")`；失败栈顶位于该用例入口（`service.rs:3890`，`clean_counts_res.is_ok()` 断言处）。
- **按提示词逐项对照**：
  - 两节点/并发 16/真实 IPC 手动探测：测试自报 `business=ok(...)`、`ipc_probe=ok`、`peak=1`，未触发失败。
  - 同命令会话查回执与原样重放、事件与健康变化、重放前靶点恰两次 204/两独立路径各一次、重放及最终快照不变：`t_204=2, p1_rt=1, p2_rt=1, replay_eq=true, final_eq=true`，业务门通过。
  - 停机、管道消失、写锁重取、最终指针、四路收取：`daemon_started=true, daemon_join_ms=82, ipc_probe=ok, writer_reacquire=ok, final_pointer=ok, reap=(ok,ok,ok,ok)`，门通过。
  - 错误计数：测试要求在业务与停机均成功后，两中继各自 `clean=1` 且 `errors=0`、靶点 `h_204=2` 且 `h_err=0`；实测 `p1_clean=0,p1_err=1,p2_clean=0,p2_err=1,h_204=2,h_err=0`，故该项失败。可观察事实是：两个 `CountingForwarder` 的各自唯一业务连接在收尾被记为 error（未达 `up_bytes>0 && down_bytes>0` 的 clean 分支），靶点 204 服务器计数正常；外层不代签内部批次/许可，亦未修改源码或再次运行以定位根因。
  - 清场：测试内收尾按批准执行并回报 `cleanup=Ok("cred_deleted_and_root_removed")`（凭据条目删除且专属根移除）；外层跑后复核未发现该根、凭据或管道残留。因失败断言发生在清理前，测试仍按无条件显式收尾执行清理（非短路）。
  - 归属、指针、退出、清场均明确（`ownership=key_id_recorded`、`final_pointer=ok`、`exit_code=101`、`cleanup=Ok`），不满足“不确定即保留现场”的触发条件；原败与日志原样保留，未补删、未遍查凭据。

## 七、跑后外层核验

- **隔离账户 `inspect`（10:57）**：身份四项/环境变量指向隔离档案；`LA_BASE_FIXTURE_ENTRIES=1` 仅为既有 `pcryoxy-xacct`（与跑前/规则后一致，本批专属根不存在）；`TEMP_PCRYOXY_ENTRIES_COUNT=0`；`CMDKEY_PCRYOXY_TARGETS_COUNT=0` 且 `cmdkey` 退出 0；代理注册表四项标志 `PROXY_ENABLE=absent`/`PROXY_SERVER=absent`/`AUTOCONFIG_URL=absent`/`AUTO_DETECT=absent`，与规则后基线一致（未改系统代理）；`PROC_COUNT[xray.exe]=1`、`[pcryoxy-daemon.exe]=0`、`[cmdkey.exe]=0`；`PC_PIPES_COUNT=0`。
- **进程/端口核对**：系统 CIM 仅见 1 个 `xray.exe`（PID 4376，父进程为桌面代理客户端，创建时间 2026-12-26 22:48:50，会话 1，属运行账户既有桌面代理，非本批启动，未触及；其既有 1 个监听端口保持）；`pcryoxy-daemon.exe`、`cmdkey.exe`、本次测试 harness 进程均 0；本批测试子进程树已退出（外层 Job 活跃 0，桩/子进程无残留）。隔离账户下无本批命名管道、无本批专属根。
- **哈希复核**：10 项输入与三件实物、库测试二进制跑后 SHA-256 与跑前逐项一致（见第一、二、四节与 `logs/post-run-hashes-*.txt`）。
- **临时规则撤销复核**：见第三节，`rule_count=0`、启用态出站 Block 0 条、三 Profile 出站恢复 `NotConfigured`。
- **说明**：外层仅在测试退出后检查端口/管道/进程/目录/凭据与摘要；测试运行期间端口与后代的逐秒审计由测试内 `pipe_port_descendant_audit=external_only` 声明由外层承担，外层以 Job Object 整棵进程树收取（活跃 0）与跑后零残留核对，不对测试内部运行期端口做旁路抓包（批次未授权抓包/改系统代理）。未登录、未运行任何其他用例或构建项。

## 八、未执行项与边界沿用

- 未执行：首例重试、矩阵复跑、其他任何测试、全量 `--ignored`、17/33 节点多批/三轮自动赢家、统一门禁、生产矩阵、更新重放、平台会话 `stop`（`platform=None`，不代签）、Linux 侧任何操作（Linux 写锁 P1 与 Windows 154 过 2 忽略沿用，证据不重跑）。
- 未做：产品/测试/锁文件/依赖修改；改推产品、接管认领、合入、结卡、部署；下载、外连（除隔离账户 `probe-egress` 对 TEST-NET 文档保留地址的受控失败连接，以及其被判阻的实证外无任何外连），未安装系统服务、未改系统代理、未触用户数据/旧现场其他条目/其他凭据、未复用旧登录授权。
- 沿用边界：`H` 未交还，`B2` 仍草案，`06` 冻结。
- 待复审：本批唯一失败为测试收尾计数断言；是否为首例设计期望或产品收尾关闭语义问题由 `#g-review` 独立复审并裁定，独立验证侧不擅自修补或重试。

## 九、本批本地留痕清单（逻辑位置）

- 本批工作根 `logs/`：`probe-who.txt`、`pre-inspect.txt`、`post-rule-inspect.txt`、`egress-probe.txt`、`xacct-dir.txt`、`xacct-assets.txt`、`fw-rule.txt`、`fw-rule-removed.txt`、`build-lib.log`、`pre-run-hashes-inputs.txt`、`pre-run-hashes-build.txt`、`post-run-hashes-inputs.txt`、`post-run-hashes-assets.txt`、`t-matrix.log`/`t-matrix.result`、`t-first.log`/`t-first.result`、`post-inspect.txt`。
- 本批工作根 `tools/`：`pc09runner.exe`（`89c0a54b…`）、`pc09runner-src/`、`fw-add.ps1`、`fw-del.ps1`、`cfg-matrix.cfg`、`cfg-first.cfg`。
- 测试二进制与 build 目录在本批独立 `target/`；归档源码在 `src/`；只读裸仓在 `gitobj/`；资产副本在 `assets/`。
