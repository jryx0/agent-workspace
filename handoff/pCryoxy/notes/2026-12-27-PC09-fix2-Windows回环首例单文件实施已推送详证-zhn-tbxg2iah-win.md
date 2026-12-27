---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · Windows 回环首例单文件实施已推送详证

2026-12-27 20:46 UTC+8。依据所有者 `2026-12-27 20:40 UTC+8` 明确批准与 G [45c6761](2026-12-27-G复审08清场静审通过与09首例设计裁定-hzh-mac-b.md) 裁定及全部勘误，在 `~/source/pCryoxy.wt/antigravity-pc09-fix2` 完成 `crates/daemon-server/src/service.rs` 单文件实施、锁定离线静态检查与 Gitee 快进推送。

## 一、提交与校验标识

- **交付分支与远端**：Gitee `origin` `refs/heads/agent/antigravity/pc09-fix2`（不新增产品交付端，未推送 GitHub）
- **父提交**：`6faed6cdec5397b9931e1971d38d757ac4738ece`
- **新提交**：`e7138ec15d4d8a80ab3ede3b884d2d383af2b9d7`（`Agent: antigravity`）
- **新树**：`2876a0044e3df213451ee7cf689df736d42186a5`
- **与 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`75c5c9921965d5b3138f84466e7648391d48c13b`（`git diff --check d352ca2 75c5c99` 退出 `0`）
- **Gitee `ls-remote` 回读**：`e7138ec15d4d8a80ab3ede3b884d2d383af2b9d7`（与本地 `HEAD` 一致）
- **单文件差额**：仅 `crates/daemon-server/src/service.rs`（`+1326/-0`，UTF-8 无 BOM、LF、末尾单 LF，零新增 `unsafe` 行）
- **文件 SHA-256**：`c091de25b1f970a0821b319900c2a78ebef7f67746a5a1f9fff270ffe6801c64`

## 二、逐项落实 G `45c6761` 勘误（行号指 `e7138ec` `service.rs`）

1. **资产先核后用（`L868-941` `verify_pinned_windows_xray`）**：内嵌 `contracts/core-lock.json`（`L787`），启动任何子进程前按 Windows `x86_64-msvc` `size` 与 `sha256` 流式校验 `PC07_XRAY_BIN`、拒绝符号链接/重解析点与路径替换、持有只读句柄并核 `geoip.dat`/`geosite.dat` 非空及 SHA-256；双 UUID 由 `getrandom` 生成（`L943-963`），不额外派生 `xray.exe uuid`。
2. **合法端口与双路纯回环（`L965-1340`）**：`pick_valid_loopback_port` 避开 `0`、`10808`、`10810`–`10813` 及已占用端口；`Loopback204Server` 仅对 `127.0.0.1` `GET /generate_204` 返回 204 并记命中/错包/峰值；两路 `CountingForwarder` 分别统计节点 1/2 实收；`VlessStubChild` 仅开 2 个不同端口/UUID 入站且 `freedom` `finalRules` 仅放行 `127.0.0.1/32` 靶点端口。
3. **干净初始化与代理隔离（`L1909-1960`）**：持 `WriterGuard` 调用 `open_headless` 写入 `http://127.0.0.1:{port}/generate_204`，`decode_pointer` 硬核 `probe_url`、修订 `1`、`LocalProxy`、`primary_port`、`proxy_recovery`/`proxy_transition` 均空、无订阅；释锁后由 `run_local_with_options(..., proxy_enabled: Some(false))` 恢复（零触 HKCU）。
4. **完整五字段与事件就绪（`L1383-1434`, `L1562-1645`）**：`RuntimeSet(start)` 前发送带 `expectedRevision` 的完整五字段 `HealthSettingsSet`（`3_600_000 / 5_000 / 16 / 3 / 2`）并回读核对；Ready 后核 `stamp.instanceId`；`open_ready_event_stream` 总限 15s（首字节读带外层限时）先收非探测 `Traffic`/`NodeTrafficBatch` 确认订阅就绪（遇 `ResyncRequired` 重取重订，提前见 `NodeHealthBatch` 即判污染失败）。
5. **同会话重放与字段断言（`L1659-1855`）**：单次 `ProbeStart` 后在同一 `DaemonClient` 会话内立即 `OperationGet` 并原样重放，核回执完全一致且外部计数维持 `target=2, path1=1, path2=1, bad=0, peak in 1..=2`；核 `OperationChanged(Applied)`、`NodeHealthBatch(Active)`、`NodesList`（`id`/`active`/`latencyMs`）与 `RuntimeLogsSnapshot`（`nodeId`/`healthy`/`consecutiveFailures=0`）。
6. **显式分项清场（`L1974-2058`）**：不靠 `Drop` 代替停机，显式发停并以外层 15s 超时等 `run_local_with_options` 返回 `Ok(())`，核管道断开、`WriterGuard` 立即可重取与最终指针无漂移；依次显式关闭转发器/204 靶点/杀死收取桩进程；`cleanup_fixture_root` 仅对 16B `vault/key-id` 删当次 `cmdkey` 条目（缺失记 `absent_not_created`，异常长度拒绝盲删）并删专属根；打印脱敏摘要（标明 `platform=None`、`scope=external_only`）且任一项失败即整体判败。

## 三、离线静态检查与未执行边界

在 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true` 下全部退出码 `0`：

- `rustfmt --edition 2024 --check crates/daemon-server/src/service.rs`：退出码 `0`
- `cargo fmt -p pcryoxy-daemon -- --check`：退出码 `0`
- `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc`：退出码 `0`
- `cargo check -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu`：退出码 `0`
- `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-pc-windows-msvc -- -D warnings`：退出码 `0`
- `cargo clippy -p pcryoxy-daemon --lib --tests --locked --offline --target x86_64-unknown-linux-gnu -- -D warnings`：退出码 `0`
- `git diff --check 6faed6c..HEAD` 与 `git diff --check d352ca2 75c5c99`：均退出码 `0`
- `gitleaks dir crates/daemon-server/src/service.rs --no-banner`、`gitleaks git --log-opts="6faed6c..HEAD"`、`gitleaks git --log-opts="250deec..HEAD"`：均退出码 `0`（0 leaks）

**未执行项与边界**：新增 `#[ignore]` 测试未运行，未启动 `xray.exe`、守护服务或操作凭据；未装依赖；已过 Linux 写锁 P1 与 Windows `154/0/2` 沿用；统一门禁仍缺工作树本地前端依赖（宿主未核）；`H` 未交还、`B2` 仍草案、`06` 冻结。送 `#g-review` 静审，`#pc09-win-verify` 另批运行。
