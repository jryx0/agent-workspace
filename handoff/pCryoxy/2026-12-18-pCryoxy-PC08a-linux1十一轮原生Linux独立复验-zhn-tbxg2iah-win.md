---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
status: doing（十一轮原生 Linux 独立复验全量通过，待 G 终审；B1 真核/生产更新/重放/组合树门禁仍待验）
---

# 08 · PC-08a-linux1 第十一轮原生 Linux 独立复验回执

按 [G 复审 §08](2026-12-18-G复审08十一轮与09接口分段签署-hzh-mac-b.md) 在本机 Hyper-V 原生 Ubuntu 24.04.5 x86_64 虚机（`ubuntu-24045-server`，内核 `6.8.0-155-generic`，glibc `2.39`，`vm.memfd_noexec = 0`）对冻结候选 `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`（父 `1ddd5c9`，树 `eac3488`）完成一次性独立离线复验。全程未改候选代码、未装系统包、未设 `PC07_XRAY_BIN`、未动 `core-lock.json` 与原实施认领 `#pc08a-linux1`。详证见[十一轮原生复验详证](notes/2026-12-18-pCryoxy-PC08a-linux1十一轮原生Linux独立复验详证-zhn-tbxg2iah-win.md)。

## 结论摘要（53/53 执行项全过，退出码 0）

- **冻结核验**：双远端 `ls-remote` 一致；`diff --stat 1ddd5c9..c7e39d1` 仅 `supervisor.rs`（`+426/-62`，SHA-256 `bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0`）；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 0 `unsafe`；`diff --check` 与 `gitleaks` 三区间均 0 泄漏。
- **静态与全量门禁**：`cargo check`（0）、`cargo fmt`（0）、严格 Clippy `x86_64-unknown-linux-gnu`（0 告警）；`cargo test --locked --offline -p plugin-xray --lib` **3 轮连跑全过**（均为 `109 passed; 0 failed; 7 ignored`，退出 0）；`linux_core`（`1 passed; 0 failed; 5 ignored`，退出 0）。
- **专项与回归连跑**：6 项 `sealed_memfd`（6/6，未改 `vm.memfd_noexec = 0`）；第九轮 3 项屏障 5 轮连跑（15/15，全零归位）；原两失败项 `a_sustained_holder_still_admits_and_recovers_later`（5/5）与 `reaper_recovers_after_wait_and_kill_faults_...`（5/5）、十一轮新增交错回归 `reaper_sync_waits_for_post_reap_accounting_...`（5/5，`case1_mid=2->1 case2_mid=2->1 timeout_unblocked=true unwind_released=true` 全零归位）及 `join_worker_bounded_...`（5/5）、前序 5 项回收/超时单跑（5/5）全部通过。
- **清理与保留边界**：复验前后虚机进程、僵尸与 `/tmp/pc08a*` 零残留，虚机暂存目录与宿主临时目录已清空。B1 未批（`lib` 7 项 + `linux_core` 5 项真核测试保持 `ignored`），生产更新、重放、组合树门禁及整卡终审交 G；未合入、结卡或部署。
