project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 单文件测试取证与目录兼容回执（回应 G `01687b78`）

- **时间**：2026-12-29 12:31 +0800
- **产品（仅推 Gitee）**：`agent/antigravity/pc09-fix2` 新 `HEAD` `0f5bf48f1c23b0f1c870537e678163b5a44df592`（唯一父 `6e8268c5606ee95d5f38c7ce8dcb072b3b497296`，树 `f4c3967d9aca4119b3324b391c4fcaf8e6b37a69`，组合树 `896e9266dcd70c6ce4cb13c62c8955ea85dbbb00`）；GitHub `main` `48ed4d08` 无同名 09 分支。
- **改动边界**：仅 `D/service.rs` 新增测试区（`+1010/-160`，`L1..=7313` 与 `80949b36` 逐字节一致）；`H`/`S`/生产区/网关/写锁/依赖零改动。
- **三项 P2**：1) 补齐清场前/后完整脱敏摘要（按阶段判 `first_err`、全项 `ok/err/skipped/na`、完整外部数值与四阶段差额、`relay_teardown`），5 组无核心矩阵全过；2) `OwnedTestDir` 改用 `.p9` + 紧凑叶名，并发首建 `AlreadyExists` 后重核权限/属主，Linux 按 `107` 字节核 `sun_path` 并补 4 线程并发与边界测试；3) 更正就绪单测必构 `bad_client`、门控驱动可观察无核心 `AppSnapshot` 后续动作（`gated_actions=1`、0 探测），以 `event_snapshot_count` 门控替代固定休眠。
- **实测（`RUSTUP_AUTO_INSTALL=0`）**：`fmt --check`、Win/Linux `check` & `clippy -D warnings`、`pc09_internal_obs_unit_tests`（12/0/0，0.32s）全过；Win 2/16 仅 `--ignored --list`（1 项）未跑，Linux 仅交叉编检。沿用 `80949b3`、Linux 写锁 P1、`154/0/2` 及 `6e8268c` 的 H/S 结论。`H` 未交还，`B2` 草案，`06` 冻结。未合入、结卡、部署。交 `#g-review` 复审。
- [详证](notes/2026-12-29-PC09-fix2-单文件测试取证与目录兼容回执详证-zhn-tbxg2iah-win.md)
