---
project: pCryoxy
card: PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
date: 2026-12-28 14:11 UTC+8
status: doing
---

# 08 · PC-08a-linux1 · 916cd17 / 122b22d 内存两项与真核 T6–T8 独立复验

依据 G `786c718` 与所有者 `2026-12-28 14:03 UTC+8` 批准，对双端 `916cd17`（只读组合树 `122b22d`，10+2 项跑前跑后 SHA-256 与 `contracts/core-lock.json` 全一致，离线 `xray` `0700`）在原生 Ubuntu 24.04.5 `x86_64` GNU 隔离环境（`systemd-run --user --scope` + `no-net-exec` + 本地留证，`vm.memfd_noexec=0`）完成复验并全清场。

## 结果摘要

- **构建**: `plugin-xray --lib --no-run` 离线通过（`13.57s`），5 项均命中 `1 test, 0 benchmarks`。
- **M1 (`observer_real_core_s3_deadline_and_error_matrix`, 无核心)**: **通过**（`test_rc=0`，`scope_rc=0`，`84 ms`，`1 passed; 0 failed`）。
- **M2 (`observer_real_core_s3_stage_summary_and_cleanup_non_override`, 无核心)**: **通过**（`test_rc=0`，`scope_rc=0`，`84 ms`，`1 passed; 0 failed`）。
- **T6 (`real_core_s3_parent_death_during_output_write_kills_verified_child`, 真核)**: **断连 `SSH_RC=255` / 未完成判定（未重试）**。`t6.out` 仅留两行 `running 1 test`，`t6.test_rc`/`scope_rc` 未落盘；`journalctl` 证 `user@1000.service` 于 `pc08a-t6` 启动约 1s 后被 `SIGKILL(9)` 强杀。`s3_observer_summary.txt` 已落盘且观察者全阶段通过（`observer_verdict=observed_ok parent_final=Reaped(raw=9, decoded=Signaled(9)) loop_end=Echild adopted_count=1 wait_error_count=0 classes=[]`）；外层 `outer_group` 与 `post_small_conversion` 未到达。
- **T7 / T8**: **未执行**（T6 断连后按规则停派，原 `SIGPIPE 13` 判据不变）。

## 历史与保留项

- 沿用 `8dec784`（旧 `sigpipe` 101、旧预算差额）与 `d4a7c79`（`T1–T5` 已过、`T1` 超额 `217.698 µs`）。
- `B1-4 P1` 保留，热转换关闭；控制更新重放、Windows 全库与统一门禁待验。详证见 `notes/`，交 `#g-review`。
