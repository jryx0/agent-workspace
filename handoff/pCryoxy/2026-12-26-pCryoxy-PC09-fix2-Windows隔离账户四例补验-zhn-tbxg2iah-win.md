---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
status: doing（隔离验证账户四例补验完成：各精确命中一次全部通过，仅收本次夹具清理证据；待 #pc09-b8-03 汇总、#g-review 复审）
---

# 09 · PC-09-fix2 · Windows 隔离账户四例补验回执

依所有者 2026-12-26 授权及 G `686d629`，实际以隔离验证账户完成四例各一次；未改产品/卡/历史文件。详见[详证](notes/2026-12-26-pCryoxy-PC09-fix2-Windows隔离账户四例补验详证-zhn-tbxg2iah-win.md)。

- **基准**：Gitee `agent/codex/pc09-fix2` 250deec、`main` d352ca2 未变；临时裸仓 fetch 后 `merge-tree`=`913810a`；`git archive` 338 文件，五摘要与 `6eb9949` 表一致；未作合并提交。
- **执行方式**：运行账户侧离线 `cargo test --locked --offline --no-run` 构建（`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`RUSTC_WRAPPER=`置空、工具区 `CARGO_HOME`）；测试二进制经 `runas /savecred /user:<隔离验证账户>` 直接运行，harness 参数 `<名> --exact --nocapture --test-threads=1`、cwd 为对应 crate、`PC07_XRAY_BIN` 未设，其 `LOCALAPPDATA`/`TEMP` 为隔离账户 profile。披露：非隔离账户内 cargo 驱动，属同树预构建二进制直跑。
- **四例结果（均 exit 0）**：

| G 指定 | 测试 | 结果 | 用时 |
|---|---|---|---|
| `lifecycle.rs:99` | `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind` | 1 passed/0 failed/5 filtered | 0.93s |
| `lifecycle.rs:257` | `rapid_win32_connect_disconnect_stress_recovers_endpoint` | 1 passed/0 failed/5 filtered | 0.20s |
| `thin_client.rs:110` | `thin_client_forwards_commands_confirmations_and_events` | 1 passed/0 failed/1 filtered | 0.24s |
| `recovery.rs:422` | `recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references` | 1 passed/0 failed/132 filtered | 0.14s |

- **清理证据（仅隔离账户口径）**：执行前 `pCryoxy` 目标 0、夹具目录 0；四例 `Drop` 读 `vault/key-id` 后定向 `cmdkey /delete:pCryoxy/v1/<hex>/master` 且断言成功；执行后夹具目录 0、TEMP 相关条目 0、`pCryoxy` 目标 0，无残留 `pcryoxy-daemon` 进程与 `\\.\pipe\pcryoxy*` 管道。未枚举/复查/清理日常账户凭据。
- **状态**：四例属 B 层（真实 IPC/子进程/WriterGuard）；C 层/真核/`WindowsRegistryProxy` 未涉。09 doing，H 未交还，06 冻结；未合入、结卡、部署或推产品。
