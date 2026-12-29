project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (Medium) / Hydrogen

# 09 · PC-09-fix2 · 内部观测定点再返修回执（回应 G `12f32d69`）

- **时间**：2026-12-29 12:13 +0800
- **产品（仅推 Gitee）**：`agent/antigravity/pc09-fix2` 新 `HEAD` `6e8268c5606ee95d5f38c7ce8dcb072b3b497296`（父 `bbe52c0d1b25ceb5849655865e6ee48a13c165b6`，树 `d1847179c002673af32ff64dda4d3617a558b762`，组合树 `8c91a3576d923c98901df15d61d7f5a76ef37d2d`）；GitHub `main` `48ed4d08` 无同名 09 分支。
- **改动与核正**：仅 `D/service.rs`（`+2479/-1183`，`L1..=7313` 不变）与 `H/host.rs`（`+196/-52`，仅 `#[cfg(test)]`）；`S/scheduler.rs` 0 改动；无公开接口/普通构建新增开销。核正 `H:281-292` 先 `ticket.take()` 后扣计数。
- **返修摘要**：`P1-A` 分列 `finish_calls`/`finish_probe_command_calls`（`0/2` 判败）；`P1-B` 固定各段来源、区分即时 `live` 零增量与扩展宿主窗口 `[OperationGet..RuntimeLogsSnapshot(after)]`、补跨 `stop()` 跃迁与少变/多变/非法漂移反例；`P1-C` 独立核双传输峰（覆 `2/1`、`1/2`、`0/3`）；`P1-D` 拆分中立测试区与合规 `0o700` `OwnedTestDir`；`P2` 补双跟踪器三阶段取消、已连通无核心事件门控、同装配边界预失败、有界 `Condvar` 与清场前脱敏摘要及适配器释放前提。
- **实测（`RUSTUP_AUTO_INSTALL=0`）**：`fmt --check`、Win/Linux `check` & `clippy -D warnings`、`engine-scheduler`（67/0/0）、`runtime-host`（134/0/1）、`pc09_internal_obs_unit_tests`（10/0/0）全过；Win 2/16 仅 `--ignored --list`（1 项）未跑，Linux 仅交叉编检。沿用 `80949b3`、Linux 写锁 P1 与 Win `154/0/2`。`H` 未交还，`B2` 草案，`06` 冻结。未合入、结卡、部署。交 `#g-review` 复审。
- [详证](notes/2026-12-29-PC09-fix2-内部观测定点再返修回执详证-zhn-tbxg2iah-win.md)
