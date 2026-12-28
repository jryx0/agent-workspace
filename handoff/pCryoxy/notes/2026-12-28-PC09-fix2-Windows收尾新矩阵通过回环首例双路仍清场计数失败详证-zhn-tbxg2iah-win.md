---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
status: doing（收尾新矩阵 1/1 通过；双节点手动回环首例经所有者批准的输入更正后一次实跑仍失败于收尾计数断言 teardown_counts，其余门均 ok，清场与核空完成；送 G 复审裁定）
---

# 09 · PC-09-fix2 · Windows 收尾新矩阵通过、回环首例双路仍清场计数失败详证

2026-12-28 15:01–15:22 UTC+8。执行独立验证会话 `#pc09-win-verify`（登记终端验证账户）。对象为 G 签署 `e84594e2a2d92c0616d69ed4cca0b80dcff659ed`（下称 `e84594e`）指向的 Gitee `agent/antigravity/pc09-fix2` 提交 `e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`（唯一父 `f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`、树 `8bfda38a2f8c6a5324bd6fa37f782b76f61aa7d8`）与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 的只读组合树 `31c1dcd9e3bfd20af91bc12954b658d7084154d9`（`crates/daemon-server/src/service.rs` SHA-256 `c52faf36d929055a3a73273571a2f283526aa0ba3ff919d39e1e514a8093171e`）。未改认领、产品、锁文件、测试、`#[ignore]` 或依赖。

## 一、授权、对象与归档核对

- **授权**：所有者经裁定明确「批准本批全部范围」（含专属隔离账户进入、两项各一次、门限内清场），并另裁定临时出站规则「授权创建与撤销（您执行脚本）」。提交/推送授权仅限本人在认领范围内的脱敏回执、项目记忆与 handoff，不扩大执行范围。T2 首次预验因输入转写错误中止后（见第五节），本人停住核空并另请所有者裁定，所有者明确「授权更正后重跑一次（推荐）」。
- **对象/父/树/组合树**：以只读裸仓引用源仓对象库复算，`e00cb11^{tree}`=`8bfda38a…`、唯一父=`f9fce2f8…`、`git merge-tree --write-tree e00cb11 d352ca2`=`31c1dcd9e3bfd20af91bc12954b658d7084154d9`，`rev-list --merges f9fce2f..e00cb11` 为 0；`git archive 31c1dcd` 原样展开 338 文件到本批独立工作根，未改源码。
- **10 项输入 SHA-256（跑前 15:0x 与 15:10 后两次复算逐项一致）**：
  - `Cargo.lock` `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78`
  - `crates/daemon-server/src/tests.rs` `11c2139d3436aba438573b0b756174a9f9b89ef575911b17e347f2e6bf23f75a`
  - `crates/daemon-server/src/gateway.rs` `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9`
  - `crates/daemon-server/tests/lifecycle.rs` `92e0e2d4e15a1be35219b218924c228cba44ab4ded419f303e730ba29213da0a`
  - `crates/daemon-server/tests/thin_client.rs` `341da7e2678816658941f9667ac8adad8a43ec12888924d9bfc1503d0f67f4f9`
  - `crates/runtime-host/src/host.rs` `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7`
  - `crates/runtime-host/src/recovery.rs` `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c`
  - `crates/daemon-server/src/service.rs` `c52faf36d929055a3a73273571a2f283526aa0ba3ff919d39e1e514a8093171e`
  - `contracts/core-lock.json` `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`
  - `contracts/geo-lock.json` `14ee514b9803ad74663f2d29172e2a3706f28ff32b0b7dca7d92e4cb5d0d5147`
- **期间增量**：开批后共享仓前进至 `59114ff`（antigravity 08 线 Linux 静态返修，仅 supervisor.rs 与 08 文档），与 09 对象/裁定无关；送交前已持锁 `pull --rebase` 至最新，未按旧版重做。

## 二、锁、资产与标签核对

- **core-lock**：Windows `x86_64-msvc`（ABI none）归档 `Xray-windows-64.zip` 16697596 B / `1262522266337b824f07beb8e1375786b437683b3890105469088f8e17e0a69d`，可执行 `xray.exe` 34864640 B / `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`。
- **geo-lock**（依 `docs/BUILD.md` 32–51 行）：数据集 `geo-20261129235146-ae3b02e85eb67a54`，上游 tag `20261129235146` / commit `0f8082e3b11bbe8ee65f26de86cbd2e0d510c983`；`semantics`：lite GeoIP、`cn`=`in-cn`、广告类目 `category-ads-all`。`geoip.dat` 2155495 B / `0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab`（归档 `geoip-lite.dat.gz` 549453 B / `c645efc9…`，必需标签 `[private, cn]`，核验标签 22 / `ae54ceb8…`）。`geosite.dat` 7729108 B / `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`（归档 `geosite.dat.gz` 2401051 B / `ede00a7f…`，必需标签 `[cn, geolocation-!cn, category-ads-all, category-ads]`，核验标签 1573 / `9140ca82…`）。解包基总 9,884,603 B。
- **离线来源与实物**：锁定离线缓存内两份压缩包、两份校验文件和 `.dat` 逐件复算与锁及上游 `.sha256sum` 一致；未下载。按 `docs/BUILD.md` 要求，将三件实物从该缓存原样复制到本批自建资产目录（新复制、非下载），源/目标大小摘要一致；路径链、资产目录与三文件均无重解析属性。
- **标签独立复算**：以只读方式独立解析两份 `.dat` 的顶层类目表，按 `{kind}:{tag}` 小写排序并以换行拼接计算 SHA-256，得到 22 / `ae54ceb8…` 与 1573 / `9140ca82…`，与锁内 `verifiedTags` 完全一致，锁内全部必需标签均存在。
- **持有与同一实物**：自编外层 `pc09runner` 在子进程创建前以只读共享打开三件实物、以不共享删除方式打开资产目录（`hold_files_requested=3/acquired=3`、`hold_dirs_requested=1/acquired=1`、`hold_ok=true`），持有至子进程退出且 Job 活跃进程归零后才释放（实跑 `hold_span_ms=3706`、`hold_released_after_reap=true`）；测试内部 `verify_pinned_windows_xray()` 另行验证同一 `PC07_XRAY_BIN` 及同目录两份 Geo（`core_dir` 与 `xray.exe` 规范路径一致、大小/摘要匹配 core-lock，两 Geo 摘要匹配锁内批准值），桩与宿主均从该同一实物路径启动，符合「桩与宿主同一实物，从首次使用前持有到停止」。

## 三、隔离前置与临时限出（披露并已恢复）

- **无现成限出**：开批只读核查本机无启用态出站 Block 规则、三 Profile 出站 `NotConfigured`、既有同名规则 0 条；专属隔离账户存在、已启用、仅属 `Users` 组。按提示词先停报，所有者裁定「授权创建与撤销（您执行脚本）」。
- **规则创建**：所有者 15:01:42 在管理员会话执行本批创建脚本；规则仅出站 Block、Profile Any、启用，安全筛选仅绑定专属隔离账户 SID 的 SDDL（`O:LSD:(A;;CC;;;<SID>)`），方向 Outbound / 动作 Block / 本地与远程地址、程序、协议、端口均 Any；创建后独立复核 `RULE_COUNT=1`、`OUTBOUND_BLOCK_ENABLED_TOTAL=1`。本批未在脚本外创建或改动任何系统规则、未装服务、未改代理。
- **隔离探测（15:02:29）**：以隔离账户身份运行自编 runner：身份为本账户且非系统；回环自连 TCP 成功（`LOOPBACK_TCP_OK=true`）；非回环自身目标（文档保留地址 `192.0.2.1:80`、`198.51.100.1:443`）均 `ok=false os_code=10013 PermissionDenied`；派生子进程同目标亦 `ok=false os_code=10013`（覆盖后代）。基线 inspect：本批专属根 0、TEMP 中 pcryoxy 项 0、`cmdkey` 中 pcryoxy 目标 0、本批相关命名管道 0、代理注册表标志缺失/无值、无 `pcryoxy-daemon`；仅存在运行账户桌面既有 `xray.exe`（非本批，未触及）。
- **规则撤销与复核**：所有者 15:21:53 执行本批撤销脚本；独立复核 15:22:12：目标规则 0 条、启用态出站 Block 规则 0 条、三 Profile 出站恢复 `NotConfigured`。临时变更已完全恢复。

## 四、构建、工具与执行口径

- **外层工具**：本批新写并编译自编 `pc09runner`（354304 B / `806ceaef072a9c909f99995421836d86be6a5283e938f79af521db2b56a270a6`，源码 `79209340…`）：Windows 原生 Job Object（`KILL_ON_JOB_CLOSE`、挂起创建后入 Job 再恢复）、环境块净化（剥离代理/核心/Geo/清场/工具链注入变量后仅叠加 cfg 注入）、std/err 落盘、身份与重解析前置校验、资产与目录 4 句柄持有、退出后强制收取整棵后代并轮询活跃进程至 0。未读取或修改旧批现场与证据。
- **离线构建一次**：`RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true RUSTC_WRAPPER=` 下执行 `cargo test --locked --offline -p pcryoxy-daemon --lib --no-run`，Cargo 29.24 s（墙钟 30 s），`rc=0`，仅生成库测试二进制 21636096 B / `25f96539a307e37a93c2e67e7df9f4b330beb142314cf415c383721481e049de`；未下载、未安装工具链或依赖。
- **目标唯一命中**：隔离账户经 runner 直接以 `--list --format=terse` 运行同树库测试二进制，共 18 项目标；两个完整目标各唯一命中 1 次：
  - `service::tests::windows_loopback_first_case::windows_relay_teardown_evidence_matrix_in_memory`（1）
  - `service::tests::windows_loopback_first_case::windows_offline_loopback_two_node_manual_probe_first_case`（1）
  - 旧 `windows_cleanup_and_ipc_decision_matrix_in_memory` 亦命中（1），但对应旧矩阵段与旧树逐字节相同（摘要 `2ab173b1b072af128b980bf7f793a6ed04dd90cf7ee2406ce4af96b9e7db615d`），按提示不重跑。
- **执行差异（如实记录）**：与上批一致，锁定离线构建在交互运行账户完成；测试由隔离账户经 `runas` 启动外层 `pc09runner`，直接运行同树预构建库测试二进制单例（参数 `<完整测试名> --exact [--ignored] --nocapture --test-threads=1`，cwd 为归档树 `crates/daemon-server`），未在隔离账户内以 `cargo test` 包装复现；runner 启动后先核身份与重解析，再以挂起方式创建子进程、加入 Job、恢复线程并限时等待，退出后终止并轮询 Job 活跃进程至 0。

## 五、逐项实测

### 1）无核心：收尾新矩阵 `windows_relay_teardown_evidence_matrix_in_memory`

- 命令口径：`cargo test --locked --offline -p pcryoxy-daemon --lib -- --exact <新矩阵完整名> --nocapture` 对应参数（runner 直接运行同树测试二进制，补 `--test-threads=1`）。
- 执行身份类别：专属隔离账户（经 runner 核 `identity_ok=true`）；未注入任何核心、Geo 或清场许可；环境剥离生效（父环境无敏感项）。开始 15:03:39。
- 结果：**通过**，`rc=0`，runner 耗时 27 ms；`1 passed; 0 failed; 0 ignored; 0 measured; 17 filtered out; finished in 0.00s`。Job 总进程 2、活跃 0、零等待 0，`reap_confirmed=true`。
- 中段核空（15:03:51）：专属根 0、TEMP pcryoxy 0、cmdkey 0、管道 0、守护进程 0、既有 xray 基线未变、代理标志未漂移、三资产摘要未变。

### 2）带核心：手动回环双节点首例（两次进程启动，均如实披露）

**2a）首次执行（预验阶段中止，未建任何资源）**

- 15:04:08 runner 启动，`rc=101`，runner 耗时 194 ms；测试耗时 0.16 s；`0 passed; 1 failed; 0 ignored; 0 measured; 17 filtered out`。
- 脱敏断言：panic at `service.rs:4910:55`，`pre-verify pinned PC07_XRAY_BIN: "PC09_APPROVED_GEOSITE_SHA256:approved_geo_sha256_invalid_hex"`。
- 原因（本人操作差错）：写入配置时误从会话压缩摘要转写 Geo 批准摘要，传入 65 位串；原提示表格、`contracts/geo-lock.json` 与缓存内上游 `.sha256sum` 均为 64 位 `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`，且实物摘要与之一致。此为输入环境值长度非法，在 `verify_pinned_windows_xray()` 即失败，尚未进入夹具创建/首例主体。
- 现场状态：Job 活跃 0、总进程 2、持有 3 文件+1 目录后释放（`hold_span_ms=203`）；15:04:58 inspect 复核专属根 0、TEMP pcryoxy 0、cmdkey 0、管道 0、无守护进程、既有 xray 基线未变、三资产与十项输入摘要未变。
- 处置：按「仅一次、首败即停、不重试、不从实物反填期望」立即停住并保留现场证据，未自行重跑；另请所有者裁定。所有者明确「授权更正后重跑一次（推荐）」。该次证据保留为 `t2-attempt1-preverify-fail` 系列日志。

**2b）经所有者批准的更正后实跑（首例主体唯一一次）**

- 环境更正：仅将 `PC09_APPROVED_GEOSITE_SHA256` 换为锁内 64 位值 `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`（`PC09_APPROVED_GEOIP_SHA256`=`0763120a…`），与提示表格、geo-lock、上游校验及实物一致；其余参数、失败门槛与测试对象未改。
- 开始 15:10:17，隔离账户经 runner 启动同树库测试二进制，参数 `<完整首例名> --exact --ignored --nocapture --test-threads=1`；仅该次进程树注入 `PC07_XRAY_BIN`（本批资产内 xray.exe）、`PC09_APPROVED_GEOIP_SHA256`、`PC09_APPROVED_GEOSITE_SHA256`、`PC09_ALLOW_FIXTURE_CRED_CLEANUP=1`，另加 `RUST_BACKTRACE=1` 用于首败留证；runner 剥离代理/核心/Geo/清场等变量后按 cfg 注入，核 `identity_ok=true`、`reparse_precondition=ok`、`hold_ok=true`（3 文件+1 目录自启动前持有至售后）。
- 结果：**失败（`rc=101`）**，runner 耗时 3631 ms，测试 finished 3.60 s，`0 passed; 1 failed; 0 ignored; 0 measured; 17 filtered out`；超时未触发；Job 总进程 10、强杀终止 0（自然退出）、活跃 0、零等待 0，`reap_confirmed=true`；`hold_span_ms=3706`，持有至售后归零后释放。
- 测试自报脱敏摘要（完整）：`setup=ok ownership=key_id_recorded business=ok(t_204=2,p1_rt=1,p2_rt=1,peak=1,replay_eq=true,final_eq=true) daemon_started=true daemon_join_ms=65 ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(ok,ok,ok,ok) clean_counts=err cleanup=Ok("cred_deleted_and_root_removed") geoip_sha256=0763120a… geosite_sha256=808ec374… platform=None pipe_port_descendant_audit=outer_verifier scope=external_only`。
- 唯一首败断言（`service.rs:5357:13`，脱敏完整）：`clean_counts failed: Some("teardown_counts:bad(p1_clean=0,p1_err=1,p2_clean=0,p2_err=1,h_204=2,h_err=0,milestones=[first=#3(2781ms),replay=#4(2781ms),final=#5(2782ms),disc=#6(2782ms),stop=#7(2782ms),stop_res=ok@#20(2847ms),reap_fwd=#21(2849ms),fwd_res=ok@#22(2871ms),reap_other=#23(2871ms),other_res=ok@#24(2898ms)],p1=[acc=1,conn=1,rt=1,clean=0,err=1;conns=[c1:verdict=up_read_err,setup=nonenone,join=ok@daemon_stopping#18(2785ms),up=up(r=116,w=116,term=read_err@daemon_stopping#14(2784ms),err=read/conn_reset/os=10054@daemon_stopping#14(2784ms),hc=ok@daemon_stopping#15(2784ms)),down=down(r=67,w=67,term=eof@daemon_stopping#16(2784ms),err=nonenone,hc=ok@daemon_stopping#17(2785ms)),done=@daemon_stopping#19(2785ms)]],p2=[acc=1,conn=1,rt=1,clean=0,err=1;conns=[c1:verdict=up_read_err,setup=nonenone,join=ok@daemon_stopping#12(2784ms),up=up(r=116,w=116,term=read_err@daemon_stopping#8(2784ms),err=read/conn_reset/os=10054@daemon_stopping#8(2784ms),hc=ok@daemon_stopping#9(2784ms)),down=down(r=67,w=67,term=eof@daemon_stopping#10(2784ms),err=nonenone,hc=ok@daemon_stopping#11(2784ms)),done=@daemon_stopping#13(2784ms)]])")`。

**按序号对齐（序号是记录顺序，毫秒仅供相对参考，不能从单个标签推定因果）**

| 维度 | p1（第一路） | p2（第二路） |
|---|---|---|
| 连接/接受/回传 | acc=1, conn=1, rt=1 | acc=1, conn=1, rt=1 |
| 上行读写量 | r=116, w=116 | r=116, w=116 |
| 上行终点 | `read_err@daemon_stopping` #14（2784 ms） | `read_err@daemon_stopping` #8（2784 ms） |
| 上行首错 | `read/conn_reset/os=10054@daemon_stopping` #14 | `read/conn_reset/os=10054@daemon_stopping` #8 |
| 上行半关闭 | `hc=ok@daemon_stopping` #15 | `hc=ok@daemon_stopping` #9 |
| 下行读写量 | r=67, w=67 | r=67, w=67 |
| 下行终点 | `eof@daemon_stopping` #16（2784 ms） | `eof@daemon_stopping` #10（2784 ms） |
| 下行首错 | `none` | `none` |
| 下行半关闭 | `hc=ok@daemon_stopping` #17 | `hc=ok@daemon_stopping` #11 |
| join | `ok@daemon_stopping` #18（2785 ms） | `ok@daemon_stopping` #12（2784 ms） |
| 收集完成 | `done@daemon_stopping` #19（2785 ms） | `done@daemon_stopping` #13（2784 ms） |
| 计数 | clean=0, err=1 | clean=0, err=1 |
| 判定标签 | verdict=up_read_err, setup=nonenone | verdict=up_read_err, setup=nonenone |

- 时间线里程碑：`first` #3(2781)、`replay` #4(2781)、`final` #5(2782)、`disc` #6(2782)、`stop` #7(2782)；两路 done 之后 `stop_res=ok@#20(2847)`、`reap_fwd=#21(2849)`、`fwd_res=ok@#22(2871)`、`reap_other=#23(2871)`、`other_res=ok@#24(2898)`。停机确认、转发生收与另一助手收取均记 ok。
- 归因边界：两路上行均在 daemon 停机阶段记录到读取错误且带数值系统码 `10054`（连接重置），下行均以 EOF 结束、无错误，半关闭与 join 均 ok；因两路上行被判 err，故 clean=0/err=1，靶点两次 204 且零错（`h_204=2,h_err=0`）符合预期，唯一未过门槛为双路收尾计数（要求各 clean=1/err=0）。本次仅记录观测与序号对齐，不推断唯一根因、不改阈值、不重试。

**旧首例单列（上批 `98b01de` 验证，不混入本次）**：旧首例双路同样各 0 净完成、1 错误，`h_204=2,h_err=0`，退出 101（`service.rs:3890:13`，耗时 3878 ms）；本次新树 `e00cb11` 经四项返修后新增带序号与阶段的证据标签，但实测计数结果仍为 `p1_clean=0/err=1、p2_clean=0/err=1`，失败断言同为 `teardown_counts`。

## 六、第 6 步外部核验与收尾

- **测试内已断言通过的门**（由 `business=ok` 与各状态字段证明）：双节点与并发设置 16（测试设置健康并发 `16` 并核对快照 `healthSettings.concurrency=16`；健康先为 unknown，手动探测后两节点健康为 active 且新增 2 条 distinct healthy 日志）、真实 IPC 手动探测（`ipc_probe=ok`）、同会话查回执与原样重放（`replay_eq=true`）、两路各一次回传（`p1_rt=1,p2_rt=1`）及重放后与最终快照不变（`final_eq=true`）、事件与健康变化、守护进程退出（`daemon_join_ms=65`、`reap=(ok,ok,ok,ok)`）、写入锁重取（`writer_reacquire=ok`）、最终指针（`final_pointer=ok`）、四路收取 ok。
- **外部核验（跑后 15:10:33 inspect，隔离账户侧）**：本批专属夹具根 0（清场 `cred_deleted_and_root_removed`）、TEMP 中 pcryoxy 项 0、`cmdkey` 中 pcryoxy 目标 0（夹具凭据已删除）、`pcryoxy-daemon.exe` 进程 0、`cmdkey.exe` 进程 0、pcryoxy/pc09 命名管道 0、`xray.exe` 仅余运行账户桌面既有基线 1 个（PID 与跑前相同，非本批，未触及）、代理注册表四项标志与基线完全一致（无启用/无服务器/无自动配置/无自动检测值）、三资产摘要与大小一致、目录与文件无重解析；隔离账户侧复核三资产摘要与锁一致。
- **跑后摘要**：十项输入与跑前逐项 diff 为空；三资产与测试二进制 SHA-256 不变；runner 记录 Job 活跃 0、自然退出无强杀、持有至售后；临时规则已撤销并复核恢复。
- **清理与归属**：清场仅在测试内部全部门满足时执行（`cleanup=Ok("cred_deleted_and_root_removed")`），外部二次确认无归属不明资源；未补删、未遍查凭据、未触日常用户数据、旧现场或他账户凭据。

## 七、未执行与边界

- 第一项矩阵仅执行 1 次；第二项共 2 次进程启动：首次预验阶段因本人输入转写错误中止（零资源），经所有者明确授权后更正实跑 1 次；失败后未重试、未复跑第一项、未改失败门槛、未从实物反填期望、未运行已过旧矩阵或其他用例、未全量忽略。
- 未下载、未外连（探针仅文档保留地址且被拒）、未装服务、未改系统代理、未改产品/测试/锁/依赖、未改推产品、未接管认领、未合入/结卡/部署。
- Linux 写锁 P1 与 Windows 154 过 2 忽略沿用；未扩至 17/33 节点、其他生产矩阵、更新重放或统一门禁；H 未交还，B2 仍草案，06 冻结。送 `#g-review` 独立复审裁定本批两项实测结果。
