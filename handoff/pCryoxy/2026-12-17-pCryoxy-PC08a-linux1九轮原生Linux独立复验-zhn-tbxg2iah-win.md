---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
status: doing（九轮原生 Linux 独立复验完成，待 G 终审；B1 真核/生产更新/重放/组合树门禁仍待验）
---

# 08 · PC-08a-linux1 第九轮原生 Linux 独立复验回执

按 [G 终审](2026-12-17-G终审06七项门禁与08九轮及09四版-hzh-mac-b.md) 在本机 Hyper-V 原生 Ubuntu 24.04.5 x86_64 虚机（`ubuntu-24045-server`，内核 `6.8.0-155-generic`，glibc `2.39`，`vm.memfd_noexec = 0`）对冻结候选 `144764339b94685a41084f77d4f1480bc012fd1f`（父 `d3ea196`，树 `101142d`）完成独立离线复验。全程未改候选、未装系统包、未设 `PC07_XRAY_BIN`、未动 `core-lock.json` 与原实施认领。详证见[复验详证](notes/2026-12-17-pCryoxy-PC08a-linux1九轮原生Linux独立复验详证-zhn-tbxg2iah-win.md)。

## 结论摘要（按实测区分通过与失败）

- **通过项（机制、时延、残留、封印、静态门禁）**：
  - `cargo fmt`（0）、严格 Clippy `x86_64-unknown-linux-gnu`（0）、`linux_core`（1 过 5 忽略，0）、6 项 `sealed_memfd`（6/6 过，`vm.memfd_noexec = 0` 未改）。
  - 第九轮 3 项确定性屏障用例 **5 轮连跑 15/15 通过**，全零归位（`pending=0 joins=0 outstanding=0 active=0 in_flight=0 stopped=true`），退避 `[10, 20, 40, 80, 160, 160]`。
  - **时延核验（消除 Mac 80 ms 超时疑点）**：原生 Linux 6.8 空白 `Condvar::wait_timeout` 为 `50 ms: 50.08–50.34 ms`（中位 `50.18 ms`）、`80 ms: 80.08–80.25 ms`（中位 `80.11 ms`）；实测 `run_conversion` 在 `Starting` 阻塞等待中 10/10 按预算超时拒接且零启动：`50 ms: 50.12–50.21 ms`（中位 `50.15 ms`）、`80 ms: 80.13–80.55 ms`（中位 `80.17 ms`）；63/64 并发 80 ms 5/5 过（拒接 `0.014–0.070 ms`，准入 `66.7–67.0 ms`）。
  - 复验前后虚机进程、僵尸与 `/tmp/pc08a*` 均零残留，临时目录已清理；宿主 `gitleaks` 双区间 0 泄漏。
- **失败项（原样 `1447643` 测试夹具问题）**：
  1. `cargo test --locked --offline -p plugin-xray --lib` 退出 `101`（`107 passed; 1 failed; 7 ignored`）：`a_sustained_holder_still_admits_and_recovers_later` 在全量跑（`L4111`）与单跑（`L4082`）均失败。隔离诊断确认 `L4080/L4109` 使用 `controlled("printf 'x' >&2; exit 0")` 未排空 stdin（`cat >/dev/null;`），快速 Linux 下先退出触发 `BrokenPipe`；隔离副本仅补 `cat >/dev/null;` 后 5/5 通过。
  2. 前序 `reaper_recovers_after_wait_and_kill_faults_without_new_traffic_and_without_blocking_peers` 全量跑通过、单跑在 `L4345` 失败（`pending_reaps_len() >= 1` 未计入第九轮新增的 `in_flight_reaps`）。
- **未覆盖 / 保留**：B1 未批（`lib` 7 项 + `linux_core` 5 项真核测试保持 `ignored`）、生产更新与重放、组合树门禁及最终裁决交 G。
