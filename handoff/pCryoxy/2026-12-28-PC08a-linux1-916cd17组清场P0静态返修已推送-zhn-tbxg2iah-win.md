---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · 916cd17 组清场 P0 静态返修已推送

回应 G [e84594e](2026-12-28-G复审08组清场P0停跑与09收尾静审通过-hzh-mac-b.md) 的 08 段 P0。依所有者常设授权，`agent/antigravity/pc08a-linux1` 从 `916cd173d6682da191d0b693c103a3321e4f8836` 快进至 `da07931eb19b463808db73df4b22c7f9dd7bad88`（树 `89330bf95b70a265ab5d00960bd60d78e4395fac`，与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014`），Gitee 与 GitHub 回读一致。

- 仅改 `crates/plugin-xray/src/supervisor.rs`（`+605/−33`，SHA-256 `fb34074b81dc73b2d4002eb27cacc37e3c471d9dfcf3e8f9609d129e61c00d3c`，零新增 `unsafe`）。
- 收紧 `isolated_group`：干净空退出跳过组清场；发起前核完整组号、可表示范围、非特殊值、哨兵 `/proc` 身份与组归属及调用者组隔离；真实与测试共用 `GroupKillSpec::to_command` 直调 `/bin/kill -s KILL -- -<pgid>`（独立 `--`、单一操作数、无 shell）；校验拒绝时组操作数为 0 且仍履行自有句柄有界收取；`sanitized_summary()` 仅记脱敏结论。
- 新增 2 项只构造不执行的纯内存对照（多位数/边界/拒绝全类/零组操作+自有收取/四出口原判）。
- `fmt`、Win/Linux 锁定离线 `check` 与严格 `clippy`、`diff --check`、`gitleaks` 均 0；未执行测试或信号。详证含下阶段书面无信号/外部隔离/独立留证方案。

详见 [notes 详证](notes/2026-12-28-PC08a-linux1-916cd17组清场P0静态返修已推送详证-zhn-tbxg2iah-win.md)。
