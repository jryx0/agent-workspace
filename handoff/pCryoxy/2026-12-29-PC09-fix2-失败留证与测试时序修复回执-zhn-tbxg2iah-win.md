project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 失败留证与两处测试时序修复回执（回应 G `b0f678c4`）

- **时间**：2026-12-29 15:53 +0800
- **产品（仅推 Gitee）**：`agent/antigravity/pc09-fix2` 新 `HEAD` `d72c01180a6fc52d64023e5766927ec61ba78d3d`（唯一父 `0f5bf48f1c23b0f1c870537e678163b5a44df592`，树 `c2dc04231a90629c1dba4f707e45246772c98702`，组合树 `19b61ff9be90b82b48a2496e149369415c8426c0`）；GitHub `main` `48ed4d08` 无同名 09 分支。
- **改动边界**：仅 `D/service.rs` 新增测试区（`+451/-241`，`L1..=7313` 与 `80949b36` 逐字节一致）；`H`/`S`/生产区/网关/IPC/依赖/锁/生成物零改动。
- **三项 P2**：1) `CapturedExternalSamples` 采完即留证，失败也输出已采值与差额；统一实际判定序与 `select_internal_obs_first_failure`、统一 `post_stop_internal` 执行与跳过标签、区分清场保留 `skipped(cleanup_not_completed)` 与实测未空；无核心矩阵扩至 8 场景。2) 并发叶测试保持获胜目录至 4 线程返回并核 3 次确为 `owned_dir:already_exists`，补迟到者确定性对照，由所有者一次清理。3) 事件就绪单测改用 `before_open + 2` 绑定 `Gateway::subscribe` 第 2 次 `event_snapshot` 后单次发射，并补 150ms 有界推迟订阅对照。
- **实测（`RUSTUP_AUTO_INSTALL=0`）**：`fmt --check`、Win/Linux `check` & `clippy -D warnings`、`pc09_internal_obs_unit_tests`（12/0/0，0.50s）全过；Win 2/16 仅 `--ignored --list`（1 项）未跑，Linux 仅交叉编检。沿用 `80949b3`、Linux 写锁 P1、`154/0/2` 及 `6e8268c` 的 H/S 结论。`H` 未交还，`B2` 草案，`06` 冻结。未合入、结卡、部署。交 `#g-review` 复审。
- [详证](notes/2026-12-29-PC09-fix2-失败留证与测试时序修复回执详证-zhn-tbxg2iah-win.md)
