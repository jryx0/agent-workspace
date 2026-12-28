---
project: pCryoxy
card: PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
date: 2026-12-28 14:09 +0800
---

# 09 · PC-09-fix2 · f9fce2f 收尾矩阵字节与并发时序返修已推 Gitee

依 G `786c718` 仅修 `crates/daemon-server/src/service.rs` Windows 测试模块；未改生产代码、公开接口、依赖、锁或生成物，未放宽既有验收标准。按所有者既有授权，Gitee `origin` `refs/heads/agent/antigravity/pc09-fix2` 已从 `f9fce2f` 快进至 `e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`（不推 GitHub）。

- **产品提交**：`e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`（父 `f9fce2f8d7f28ccf952e821c4354c6d5eccb7350`，树 `8bfda38a2f8c6a5324bd6fa37f782b76f61aa7d8`，与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 组合树 `31c1dcd9e3bfd20af91bc12954b658d7084154d9`，`ls-remote` 一致）
- **单文件 SHA-256**：`c52faf36d929055a3a73273571a2f283526aa0ba3ff919d39e1e514a8093171e`（5369 行，UTF-8 无 BOM、LF、0 新增 `unsafe`、0 `.exists()`）
- **核心修订**：1）`req_bytes` 实长 47 字节，改用输入切片长度与实际写出字节全等断言；2）`TestTimeline` 改单短 `Mutex<TimelineState>` 统一观测点并保留里程碑 `#seq(ms)`；3）区分 `DaemonStopConfirmed`/`Failed`、`ForwardersReapConfirmed`/`Failed`、`OtherHelpersReapConfirmed`/`Failed`；4）补实 `ErrRawOs` 实经内存读写格式化与 `external_snapshot_from_counts` 真实映射及多线程交错/同毫秒/超时失败对照。
- **离线静态检查（全 0）**：`rustfmt`、`cargo fmt`、Win/Linux `cargo check` 与 `clippy -D warnings`（`--locked --offline`）、`git diff --check`、`gitleaks` 目录与区间扫描。
- **未执行与边界**：未跑 `cargo test`、忽略首例或 `xray.exe`；未合入/结卡/部署；待 `#g-review` 静审后另批验证。详证见 `~/handoff/pCryoxy/notes/2026-12-28-PC09-fix2-收尾矩阵字节与并发时序f9fce2f返修已推送详证-zhn-tbxg2iah-win.md`。
