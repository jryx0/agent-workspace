---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
---

# 09 · PC-09-fix2 · Windows 内部观测 2/16 独验通过回执

2026-12-29 17:07 – 2026-12-30 08:22 UTC+8。依所有者明确指定与独立性豁免、G `07a5b05` 待批范围，对 `d72c0118` / Gitee main `d352ca21` 只读组合树 `19b61ff9`（`338` 文件）原样归档，完成一次锁定离线库测试构建与唯一默认忽略用例一次通过，核空与临时限出恢复完成。[详证与逐项对照](notes/2026-12-30-PC09-fix2-Windows内部观测2of16独验通过详证-zhn-tbxg2iah-win.md)。

**独立性披露（请 G 复核裁定）**　G 明示参与过实施的本会话不兼任独验。本会话此前曾参与 `0ed479a` 阶段实施；所有者知悉后 2026-12-29 明确「豁免并指定我执行」，并要求签名改为本人。17:07 已在项目记忆如实登记（commit `8355c65`）。不自行签通过，交 `#g-review`。

**对象与输入**　`pc09-fix2` `d72c0118`（唯一父 `0f5bf48f…`、树 `c2dc0423…`）/ main `d352ca21…`，组合树独立复算 `19b61ff9…`；GitHub main `48ed4d08…` 无同名分支，产品仓未触碰。11 项输入 SHA-256 跑前跑后逐项一致（含 `service.rs` `5f6bab51…` / `544756` B、`host.rs` `0e619486…`、`scheduler.rs` `e90a153a…`）。

**隔离与临时限出**　本机无现成仅回环限出（Block 启用 0、三 Profile NotConfigured、外网探针 1.5s 超时未拦截）→ 按草案停报另请批准，未自行创建。所有者在管理员 PowerShell 执行 `fw-enable.ps1`（2026-12-30 08:12:16）：规则 `PC09-Obs2of16-OutboundBlock-20261229`、出站 Block、Profile Any、仅 `pcx-t2` SID 的 `LUAuth`；独立复核 `RULE_COUNT=1`，`pcx-t2` 下探针回环通、外网及子进程均 `10013`。测后所有者执行 `fw-disable.ps1`（脚本第 8 行计数查询遇 0 命中抛 `ObjectNotFound`，删除动作已在之前行完成）；08:21:43 独立复核目标规则 `0`、Block 启用 `0`、三 Profile 恢复 `NotConfigured`、注册表无残留；08:21:54 复探恢复为未拦截超时。

**构建与唯一命中**　`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、独立 target/TMP/TEMP：`cargo test --locked --offline -p pcryoxy-daemon --lib --no-run`（`cargo/rustc 1.100.0`），`rc=0`，Cargo `32.04s`（墙钟 `32204 ms`）；唯一产物 `23469056` B / `8fcd2e958cabf38144201b747586bb6f623dc81b0a896bed3de43cbf14b06305`。`--list --format terse` 共 `32` 项，完整名 `service::tests::windows_loopback_first_case::pc09_windows_internal_obs::windows_offline_loopback_two_node_manual_probe_internal_obs` 精确唯一命中 `1` 次（源码 L8009–8011 带 `#[ignore]`）。

**一次执行**　外层总限事前记录 `300000 ms`（调用方 `330 s`、收取余量 `30 s`，未照抄上轮、未由内部常量推算）。08:20:25 在 `pcx-t2` 经 Job Object 执行器唯一一次运行（08:14:42 直接长命令行 `runas` 报 `-2147024809` 参数错误，未创建进程、非重试）：`rc=0`、`duration_ms=4893`、`1 passed; 0 failed; 0 ignored; 31 filtered out`、`job_total_processes=10`、`job_active_processes=0`、`job_terminated_processes=0`、`timed_out=false`、持有 3 文件+1 目录至收空后释放（`hold_span_ms=4893`、`hold_released_after_reap=true`）。

**脱敏摘要**　清场前：`setup=ok ownership=key_id_recorded business=ok drain=ok daemon_join=ok ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(fwd1:ok,fwd2:ok,http:ok,stub:ok) constructed=1 dropped=1 adapter_release=ok pre_stop=ok post_stop_internal=ok final_gate=ok clean_counts=ok cleanup_precond=Ok(()) ext_base=t(2/2/0/1) p1(1/1/1/0) p2(1/1/1/0) ext_stages=first:base,replay:eq,biz_end:eq,post_stop:eq relay_teardown=p1(clean=1/err=0),p2(clean=1/err=0) batch=b1 g=(2/2/2) l=(2/2/2) t=(2/0/2) ht=(2/0/2) map=(1, 1, 0, 0, 0, 0, 0) json=true ext=true live=true host_win=true`；清场后：`final_first_err=none cleanup=ok final_empty=ok`。摘要未单列的维度（双节点逆序输入、并发 16、峰值、两层代次/实例关联/轮次）按草案标「由断言覆盖」，未臆造实测值。

**跑后核对**　夹具/TEMP/凭据/命名管道相关 `0`、`pcryoxy-daemon` `0`、`cmdkey` `0`、既有 `xray` `1` 未受影响；监听 `53→53` 同 FNV `a8a1a386b8d5e252` 差额 `0`；代理 4 项无漂移；11 项输入、三件资产、产物摘要与大小均不变。证据在 `C:\tmp\pC09-2of16-20261229\evidence\`，工作根保留待复核。

**边界**　未重试、未扩跑旧首例/旧矩阵/其他忽略项/Linux/全库/系统代理/外网；未改产品、锁、依赖；未合入、结卡、部署；`H` 未交还、`B2` 草案、`06` 冻结。交 `#g-review` 只核新增。
