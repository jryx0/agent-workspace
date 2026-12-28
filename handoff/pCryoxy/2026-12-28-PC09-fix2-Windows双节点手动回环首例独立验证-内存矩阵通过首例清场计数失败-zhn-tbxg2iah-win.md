---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
status: doing（内存矩阵 1/1 通过；双节点手动回环首例 1 项失败于收尾计数断言 teardown_counts，其余门均 ok，清场已执行且外层核空；未重试，送 G 复审裁定）
---

# 09 · PC-09-fix2 · Windows 双节点手动回环首例独立验证回执

按 G 签署 [`595263e`](2026-12-28-G复审08无核心通过与09清场通过待分批实测-hzh-mac-b.md) 及所有者 2026-12-28 明确批准执行；未改认领、产品、锁文件、测试、`#[ignore]` 或依赖。详证见[notes 详证](notes/2026-12-28-PC09-fix2-Windows双节点手动回环首例独立验证-内存矩阵通过首例清场计数失败详证-zhn-tbxg2iah-win.md)。

- **对象与归档**：Gitee `agent/antigravity/pc09-fix2` `98b01de56750b88b45ac96e0ad49f2e8e611f17a`（唯一父 `46c41ccc44eb866227667f4d7e4c8d0971987c5c`、树 `fe0919f1846ac56626a94152ca5cfb785b88a013`）与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 的只读组合树 `248cd35c346b65cc39fa4cc065856afe9c70b541`（原样归档 338 文件，`service.rs` `49f93d93…`）。10 项输入与三件实物跑前后 SHA-256 全一致；未下载、未改推产品、未合入/结卡/部署。
- **隔离前置**：专属隔离账户（仅 Users 组、非管理员，独立 `LOCALAPPDATA`/TEMP）实测基线干净：仅含早于本批（2026-11-23）的既有旧目录 `pcryoxy-xacct`（未触及、非本批产物），本批 `.pc09-win-loopback-first-*` 专属根跑前/跑后均不存在；TEMP 0、`cmdkey` 中 `pCryoxy` 目标 0、代理注册表标志跑前后一致、命名管道 0。
- **临时限出（已披露并撤销）**：本机无既有「仅回环」独立出站限出，按提示词停报后经所有者明确授权，所有者于 10:49 在管理员会话创建临时 Windows 防火墙出站 Block 规则（仅绑定隔离账户 SID）；`probe-egress` 实测回环 TCP 通、非回环目标（TEST-NET 文档保留地址）自身与子进程均 `WSAEACCES(10013)` 被拒；批后于 11:00:09 撤销，独立复核规则 0 条、启用态出站 Block 规则 0 条、三 Profile 出站恢复 `NotConfigured`。未安装系统服务、未改系统代理。
- **构建与执行差异**：`RUSTUP_AUTO_INSTALL=0`/`CARGO_NET_OFFLINE=true`/`RUSTC_WRAPPER=` 下 `cargo test --locked --offline -p pcryoxy-daemon --lib --no-run`（51.67 s，`rc=0`），仅建库测试二进制 21470720 B / `6d04c428…`；`--list` 17 项中前缀精确命中 2 项目标。按上批方式，构建在交互运行账户完成，测试由隔离账户经自编外层 `pc09runner`（`89c0a54b…`，Job Object 整棵后代树限时收取 + 环境净化 + 资产/目录 4 句柄持有）直接运行同树库测试二进制单例；未以 `cargo test` 包装在隔离账户内复现。
- **资产**：三件实物自锁定离线缓存原样复制到本批自建只读资产目录（非下载、非重解析，隔离账户侧复算一致）：`xray.exe` 34864640 / `1ca7a2cf…`、`geoip.dat` 2155495 / `0763120a…`、`geosite.dat` 7729108 / `808ec374…`，与 `contracts/core-lock.json`、`contracts/geo-lock.json`（unpacked）及 `docs/BUILD.md` 32–51 行一致。
- **实测结果**：
  - 内存矩阵 `service::tests::windows_loopback_first_case::windows_cleanup_and_ipc_decision_matrix_in_memory`（`--exact --nocapture --test-threads=1`，未注入任何核心/清场许可）：**通过**，`rc=0`，82 ms，`1 passed; 0 failed; 0 ignored; 0 measured; 16 filtered out`，唯一命中。
  - 双节点手动回环首例 `service::tests::windows_loopback_first_case::windows_offline_loopback_two_node_manual_probe_first_case`（`--exact --ignored --nocapture --test-threads=1`，仅该次进程树注入 `PC07_XRAY_BIN`、`PC09_APPROVED_GEOIP_SHA256`、`PC09_APPROVED_GEOSITE_SHA256`、`PC09_ALLOW_FIXTURE_CRED_CLEANUP=1`）：**失败（`rc=101`，未重试）**，3878 ms，超时未触发，Job 活跃进程 0（10 个进程全退出、0 强杀）。测试自报 `setup=ok ownership=key_id_recorded business=ok(t_204=2,p1_rt=1,p2_rt=1,peak=1,replay_eq=true,final_eq=true) daemon_started=true daemon_join_ms=82 ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(ok,ok,ok,ok) clean_counts=err cleanup=Ok("cred_deleted_and_root_removed") geoip_sha256=0763120a… geosite_sha256=808ec374… platform=None pipe_port_descendant_audit=outer_verifier scope=external_only`。首败脱敏断言：`clean_counts failed: Some("teardown_counts:bad(p1_clean=0,p1_err=1,p2_clean=0,p2_err=1,h_204=2,h_err=0)")`（`service.rs:3890:13`）。即两节点/并发 16/真实 IPC 手动探测、同会话回执与原样重放、事件与健康、靶点 204 恰 2 与两路径各 1、重放与最终快照不变、停机与管道消失、写锁重取、最终指针、四路收取全部 ok，唯一失败为收尾计数：两中继各自唯一业务连接记为 error 而非 clean；未定位根因、未改测试、未补跑。
- **跑后外层核验**：隔离账户夹具仅剩既有 `pcryoxy-xacct`（本批专属根不存在），TEMP 0，`cmdkey` `pCryoxy` 0，代理注册表标志与基线一致，命名管道 0，`pcryoxy-daemon.exe`/`cmdkey.exe`/本批 harness 0；仅存运行账户桌面既有 `xray.exe`（创建于 2026-12-26，非本批，未触及）。三资产与 10 项输入摘要不变，临时规则已撤销复核。
- **边界与未执行**：首例未重试、未复跑矩阵或其他用例、未全量忽略；未改产品/测试/锁/依赖、未改推、未接管认领、未合入/结卡/部署；Linux 写锁 P1 与 Windows 154 过 2 忽略沿用，未扩至 17/33 节点或统一门禁/生产矩阵；H 未交还，B2 仍草案，06 冻结。送 `#g-review` 独立复审并裁定该首例收尾计数失败。
