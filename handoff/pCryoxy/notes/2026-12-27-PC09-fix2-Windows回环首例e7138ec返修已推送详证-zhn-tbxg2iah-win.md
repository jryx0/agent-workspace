---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · Windows 回环首例 `e7138ec` 定点返修已推送详证

2026-12-27 22:01 UTC+8。依据 G [e768783](2026-12-27-G复审08父死观测与09回环首例退修-hzh-mac-b.md)（`21:37 UTC+8`）与所有者 `21:55 UTC+8` 确认（停用旧版 `45c6761` 提示词，直接从 `e7138ec` 续接返修并授权提交推送），完成 `crates/daemon-server/src/service.rs` 单文件定点返修、锁定离线双目标静态检查与 Gitee 快进推送。

## 一、提交与校验标识

- **交付分支与远端**：Gitee `origin` `refs/heads/agent/antigravity/pc09-fix2`（不推 GitHub）
- **父提交**：`e7138ec15d4d8a80ab3ede3b884d2d383af2b9d7`（`6faed6c` 为上代基线）
- **新提交**：`8d9f7eb640dca28de119a4df5e1b72fe6fc0ebba`（`Agent: antigravity`）
- **新树**：`d699d1839a1c7ee2e016edc8b6aa3e15b28dba27`
- **与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`f1fdfdb4ccdae28c819064cd31e7ba3826cf6733`（`git diff --check d352ca2 f1fdfdb` 退出 `0`）
- **Gitee `ls-remote` 回读**：`8d9f7eb640dca28de119a4df5e1b72fe6fc0ebba`（与本地 `HEAD` 一致）
- **单文件差额**：仅 `crates/daemon-server/src/service.rs`（对 `e7138ec`：`+988/-428`；对 `6faed6c`：`+1886/-0`；UTF-8 无 BOM、LF、末尾单 LF，零新增 `unsafe`）
- **文件 SHA-256**：`623ef277ac5d478ad2fa31cdf82e8224a562813aa65e11fbd6f31e33e1c8fe8f`

## 二、逐项落实 G `e768783` 返修点（行号指 `8d9f7eb` `service.rs`）

1. **P1 · 资产从校验到启用保持一致（`L837-980`）**：
   - `open_readonly_share_read`（`L837`）对 `xray.exe`、`geoip.dat`、`geosite.dat` 均设 `share_mode(FILE_SHARE_READ)`（禁写禁删，对齐 `supervisor.rs:92-101`）；`open_dir_no_delete`（`L845`）持 `core_dir` 无 `FILE_SHARE_DELETE` 句柄；`ensure_ancestors_non_reparse`（`L822`）检查父链符号链接/重解析点。
   - `verify_pinned_windows_xray`（`L918`）在启动任何进程前要求 `PC09_APPROVED_GEOIP_SHA256` 与 `PC09_APPROVED_GEOSITE_SHA256` 为合法 64 位 hex 并严格核对两份 Geo 摘要，同时核对 `contracts/core-lock.json` Windows `x86_64-msvc` 大小与 SHA-256；`VerifiedPinnedAssets` 持四句柄直至 `shutdown_res` 与全部 `reap_*` 结束后才 `drop(assets)`（`L2597`）。
2. **P1 · 异常清场与归属核实（`L1487-1635`, `L1781-1848`, `L2390-2642`）**：
   - `read_verified_key_id`（`L1781`）在 `open_headless` 后立即核取并固定 `expected_key_id`（`L2416`）。`cleanup_fixture_root`（`L1792`）仅在 `safe_to_remove_root` 为真、复核 `key-id` 与 `expected_key_id` 一致且 `PC09_ALLOW_FIXTURE_CRED_CLEANUP=1` 时删当次夹具凭据并删根；缺失、变化、长度错、未批凭据清理或存在未核 `vault` 一律报未确认并**保留现场**，不盲删或报干净。
   - `VlessStubChild`（`L1487`）在 `spawn` 后立即入守卫，配置写入或就绪失败时同步调 `reap` 并保留双错误；`reap` 仅在 `try_wait()` 返回 `Ok(Some(_))` 时清空句柄；主测试清场四路 `reap_fwd1`/`reap_fwd2`/`reap_http`/`reap_stub` 全部独立执行不短路。
3. **P1 · 路径实收与重放计数直接证据（`L1097-1485`, `L1637-1667`, `L2136-2204`）**：
   - `Loopback204Server` 用 `read_http_head_bounded`（`L1097`）在总时限与 8 KiB 上限内循环读至 `\r\n\r\n`（消除短读误拒/提前计数），校验 `GET /generate_204 HTTP/1.(0, 1)` 与 `Host` 头，并在 `write_all` + `flush` 均 `Ok` 后才计 `completed_204`；工作线程均由 `join_workers_bounded`（`L1077`）汇总 panic/超时。
   - `CountingForwarder` 分列 `accepted`、`connected`、`roundtrips`（仅在双向均有字节且 `saw_up` 为真时于回传前记一次）、`completed_clean`（双向 `Ok(>0)`）与 `errors`。
   - `ExternalSnapshot`（`L1637`）纯原子非阻塞采样：`snap_pre`（探测前全 0）→ `snap_after_first`（`ProbeStart` 返回后、**`OperationGet` 与重放前**即刻采样核 `t_204=2, p1_rt=1, p2_rt=1, peak in 1..=2, errors=0`）→ `snap_after_replay`（重放后相等）→ `snap_final`（收尾相等）。
4. **P2 · 总期限、服务窗、新增日志基线与脱敏输出（`L1690-1779`, `L2069-2114`, `L2263-2305`, `L2599-2619`）**：
   - `send_cmd_bounded`（`L1690`）与 `open_ready_event_stream`（`L1724`）把 `tokio::time::timeout` 覆盖到 `EventsOpen`、`subscribe_events`、每次命令（兜住 30s `COMMAND_WAIT_TIMEOUT`）与每次 `next_event()` 首字节等待。
   - `daemon_spawned_at` 在 `tokio::spawn(run_local_with_options)` 前采集（早于 `service.rs:524`）；探测前拉取 `RuntimeLogsSnapshot(pre)` 核无 `health` 纪录并记 `pre_log_len`，探测后仅核 `&log_items[pre_log_len..]` 恰新增 2 条分属两 `nodeId` 的 `healthy` 日志；所有报错与末尾摘要仅输出固定阶段标签、错误码与脱敏计数，不回显原始 JSON、路径或节点对象。

## 三、五类最小反例路径推演（静态推演，当前不执行）

1. **初始化后 `vault/key-id` 缺失**：`open_headless` 返回后 `read_verified_key_id` 返回 `Err("key_id_unverified")` → `setup_res = Err("init:key_id_unconfirmed(key_id_unverified)")`、`expected_key_id = None` → 跳过守护启动直接进入全清场 → `cleanup_fixture_root` 因 `root.join("vault").exists()` 返回 `Err("cleanup:preserved_partial_vault_unconfirmed")`，保留现场且 `assert!(setup_res.is_ok())` 保留原败。
2. **VLESS 桩配置写入失败**：`VlessStubChild::start` 在 `spawn` 后立即封装 `Self(Some(child))`，`stdin.write_all` 失败后立即 `stub.reap(5s)` 并返回 `Err("vless_stub:stdin_write_failed;reap=...")` → `setup_res = Err(...)` → 全清场回收网络线程并在 `expected_key_id=None`（无 `vault`）时仅删空根，保留原 `setup_res` 失败。
3. **首路转发器关闭失败**：`reap_fwd1` 返回 `Err("forwarder:join_timeout")` → 无 `?` 短路，继续独立执行 `reap_fwd2`、`reap_http`、`reap_stub` → `safe_to_remove_root` 为 `false` → `cleanup_fixture_root` 返回 `Err("cleanup:preserved_unconfirmed_process_or_thread_exit")` 保留现场 → `assert!(reap_fwd1.is_ok())` 保留原败。
4. **工作线程异常或超时**：`Loopback204Server` 或 `CountingForwarder` 工作线程 panic 或超 4s 未结束 → `join_workers_bounded` 返回 `Err("...:worker_panicked" | "...:worker_unfinished_timeout")` → `reap_http` / `reap_fwd*` 判 `Err` → 不短路其余 `reap_*`、`safe_to_remove_root = false` 保留现场，不把未知折算成功。
5. **守护停机到期未退出**：`tokio::time::timeout(15s, daemon)` 超期 → `shutdown_res = Err("shutdown:outer_15s_timeout")` → 跳过 `WriterGuard` 重取与指针复核，继续不短路执行四路 `reap_*` → `safe_to_remove_root = false` → `cleanup_fixture_root` 拒绝删根与删凭据并保留现场 → `assert!(shutdown_res.is_ok())` 保留原败。

## 四、离线静态检查与边界

在 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true` 下全部退出码 `0`：
- `rustfmt --edition 2024 --check crates/daemon-server/src/service.rs` 与 `cargo fmt -p pcryoxy-daemon -- --check`：`0`
- `cargo check -p pcryoxy-daemon --lib --tests --locked --offline`（`x86_64-pc-windows-msvc` 与 `x86_64-unknown-linux-gnu`）：均 `0`
- `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline -- -D warnings`（`x86_64-pc-windows-msvc` 与 `x86_64-unknown-linux-gnu`）：均 `0`
- `git diff --check e7138ec..HEAD`、`6faed6c..HEAD`、`d352ca2..f1fdfdb`：`0`
- `gitleaks dir crates/daemon-server/src/service.rs`、`gitleaks git --log-opts="e7138ec..HEAD"`、`--log-opts="6faed6c..HEAD"`：均 `0`（0 leaks）

**未执行项与既有边界**：新增 `#[ignore]` 用例未运行；未启动核心/守护/服务或操作凭据；未装依赖；Linux 写锁 P1 与 Windows `154/0/2` 沿用；统一门禁仍缺工作树本地前端依赖（宿主未核）；`H` 未交还、`B2` 草案、`06` 冻结；交 `#g-review` 静审，`#pc09-win-verify` 独立运行另批。
