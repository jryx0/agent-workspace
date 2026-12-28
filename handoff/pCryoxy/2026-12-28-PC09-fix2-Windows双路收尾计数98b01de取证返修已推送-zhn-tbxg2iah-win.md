---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
date: 2026-12-28 11:59 +0800
---

# 09 · PC-09-fix2 · 98b01de 双路收尾取证返修已推 Gitee

依 G `2d96395` 仅修 `crates/daemon-server/src/service.rs` Windows 测试模块，补齐两路中继分向收尾取证与纯内存对照矩阵；未改生产代码、公开接口、依赖、锁或生成物，未放宽既有验收标准。按所有者既有授权，Gitee `origin` `refs/heads/agent/antigravity/pc09-fix2` 已从 `98b01de` 快进至 `f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`（不推 GitHub）。

- **产品提交**：`f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`（父 `98b01de56750b88b45ac96e0ad49f2e8e611f17a`，树 `81b833fa873fa432b7eadaad1b201c36630be363`，与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 组合树 `9e9e97ffaf89e3f51abdf7bda242fe22ba00f78a`，`ls-remote` 一致）
- **单文件 SHA-256**：`7ec0dc5a34812e68bf20622b93d26553b34fc18ecd1691a8c3a619f9bc45120f`（5104 行，UTF-8 无 BOM、LF、0 新增 `unsafe`、0 `.exists()`）
- **核心修订**：1）`TestTimeline`/`TestPhase`/`copy_counting_with_evidence`/`record_half_close`/`evaluate_relay_conn_verdict`/`evaluate_teardown_counts` 记录双方向读写字节、首次异常、终点、数值 `raw_os_error`、半关闭与 `join` 结果及阶段时序；2）保留 `ExternalSnapshot` 独立与原验收标准；3）新增 `windows_relay_teardown_evidence_matrix_in_memory`（L4139）覆盖 9 类对照场景。
- **离线静态检查（全 0）**：`rustfmt`、`cargo fmt`、Win/Linux `cargo check` 与 `clippy -D warnings`（`--locked --offline`）、`git diff --check`、`gitleaks` 目录与区间扫描。
- **未执行与边界**：未跑 `cargo test`、忽略首例或 `xray.exe`；未碰凭据/旧夹具；未合入/结卡/部署；待 `#g-review` 静审后另批验证。详证见 `~/handoff/pCryoxy/notes/2026-12-28-PC09-fix2-Windows双路收尾计数98b01de取证返修已推送详证-zhn-tbxg2iah-win.md`。
