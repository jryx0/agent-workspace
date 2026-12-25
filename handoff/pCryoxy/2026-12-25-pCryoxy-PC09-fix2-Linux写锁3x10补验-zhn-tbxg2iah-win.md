---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 写锁 3×10 对照补验完成：单例 10/10 过、单线程 10/10 过、默认并行 9 过 1 败，证实为并行干扰而非稳定缺陷；待 #g-review 裁定）
---

# 09 · PC-09-fix2 · Linux 写锁 3×10 对照补验回执

依据所有者 `2026-12-25 11:41 UTC+8` 补验指令与双平台审核汇总 `0592385`（续 `88437d6`、`95e196b`、`6eb9949`、`1ed8ccb`），由原 `#pc09-linux-verify` 在同树 `913810a`、同虚机（`ubuntu-24045-server`，`nproc=8`，隔离 `0700` `HOME`、`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设）完成 3 组各 10 轮对照。未修改产品、测试或任务卡，未接管 `#pc09-b8-03`。详见[详证](notes/2026-12-25-pCryoxy-PC09-fix2-Linux写锁3x10补验详证-zhn-tbxg2iah-win.md)。

- **对照结果（先离线 `--no-run` 编译 `rc=0`，27.83s）**：
  - **A 组（单例 `--exact` × 10）**：**10/10 通过**（每轮 `rc=0`，`1 passed; 0 failed; 3 filtered`）。
  - **B 组（单线程整组 `--test-threads=1` × 10）**：**10/10 通过**（每轮 `rc=0`，`4 passed; 0 failed`）。
  - **C 组（默认并行整组 `nproc=8` × 10）**：**9/10 通过，1/10 失败**（`C_R2` `rc=101`，`3 passed; 1 failed`——`another_process_cannot_take_or_remove_the_writer_lock` 于 `crates/daemon-server/tests/lifecycle.rs:28:13` panic：`fixture writer lock` / `pcryoxy-daemon: errors.permission_denied`）。
- **结论边界**：实测区分「稳定缺陷」与「并发干扰」——`writer_guard_and_std_try_lock_are_mutually_exclusive` 在单例与单线程整组均 10/10 通过；失败仅在默认并行整组出现（`88437d6` 命中 `lifecycle.rs:250:26` `WouldBlock`，本次 `C_R2` 命中 `lifecycle.rs:28:13` `permission_denied`），**属于并发干扰现象**（具体根因待核，不越界定性）。保留原 `88437d6` 退出 `101` 记录。
- **对齐与清理**：五文件跑前后 SHA-256 与 `6eb9949` 一致；采纳 `0592385` 覆盖边界勘正（`g8_` 溢出与终态 `cannot_cancel` 维持 G `1ed8ccb` 模拟层证据，带核心生产联验与 `pnpm` 统一门禁待另批）。VM 与宿主临时区已清空零残留。送 `#g-review` 独立复审。
