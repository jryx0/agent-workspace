---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
status: doing（十一轮回收测试同步送审，待独立原生 Linux 复验与 G 终审）
---

# 08 · PC-08a-linux1 第十一轮仅修回收测试同步送审回执

按 [G 复审 `bf1e5f3`](2026-12-17-G复审08十轮与09交还-hzh-mac-b.md) 仅修 `supervisor.rs` 内联测试同步与测试辅助函数，详见[十一轮同步详证](notes/2026-12-17-PC08a-linux1十一轮回收测试同步详证-zhn-tbxg2iah-win.md)。

- **交付**：`agent/antigravity/pc08a-linux1` @ `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`（父 `1ddd5c9`，基座 `33cb824`，树 `eac3488`，`supervisor.rs` SHA-256 `bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0`），双远端一致。
- **零生产行为改动**：仅改 `crates/plugin-xray/src/supervisor.rs` 测试辅助/测试钩子/内联测试（`+426/-62`）；`controlled()` 与 4 MiB EPIPE 反例保留；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 0 `unsafe`。
- **修复要点**：1) 新增 `wait_for_peer_reaped_and_target_sole_managed`（先查对端消失、再取同锁快照核验唯一受管与零预留）；2) 新增有界 `BoundedPauseGate` 与 `GateReleaseGuard`，替换全部易卡死 `Barrier` 与睡眠估算，断言前先释放门控；3) 新增 `REAP_AFTER_SUCCESS_PID` / `REAPER_AFTER_REAP_HOOK` 与 `reaper_sync_waits_for_post_reap_accounting_without_false_failure_or_deadlock` 覆盖两种收尾交错及超时/unwind 不卡死。
- **实测 / 待验**：WSL `fmt` 0、`--lib` `109/0/7`、`linux_core` `1/0/5`、三目标 Clippy 0、Win 原生 Clippy 0 / `--lib` `73/0/6`、`gitleaks` 三区间 0 泄漏。新冻结 SHA `c7e39d1` 交独立原生 Linux 复验方与 G 终审；B1 未批，未合入、结卡或部署。