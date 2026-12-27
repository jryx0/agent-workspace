---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 · G 09a3c56 夹具返修双端推送回执

- **授权与边界**：依所有者与 `09a3c56` 授权，仅改 `crates/plugin-xray/src/supervisor.rs`（SHA-256 `337D3B9BFBE9B31567FA28064D9C5E3689D6BFACE258D0E13F3FE1B493FAE50D`，零新增 `unsafe`）。未跑测试/VM/真核；B1-4 保留；热转换关闭；`#pc08a-linux1-verify` 独立；卡 `doing`。
- **产品双推**：`refs/heads/agent/antigravity/pc08a-linux1`（`c39e229..f5e0cee`）推至 `f5e0cee74d9dce729cadd8636c82eb5de12c7546`（树 `01625d942e7369bc878a4992f6f625808ba9a05b`），`origin`/`github` `ls-remote` 一致。
- **返修摘要**：
  - **解析暂停（P1）**：`tiny_linux_x86_64_invalid_pb_elf`（L7661，189B ELF64）经 `snapshot_to_anonymous_copy` 封印；先证退出 0 进解析报 `ParseInvalidConfig`，再经 `PARSE_PAUSE_GATE`+`ParseJoinGuard` 核 `concurrent=1`/`buffers=1` 与归零。
  - **S5（P1）**：`read_exact_keeping_bounded`（L8717）持 `stderr` 穿过 `GO`，`read_to_end_bounded`（L8747）读 `s5_ok`，`wait_child_bounded`（L8776）核退出 0。
  - **清场与断管（P1）**：`run_child_bounded`（L8797）设 `process_group(0)`，超时/失败调 `kill_and_verify_pgrp_empty`（L8671）、`join_handle_bounded`（L8693）、`ObserverChildGuard`（L8832）；单列活父早关输出读端用例。
  - **退避与快照（P2）**：`REAPER_BACKOFF_ENTERED_TOTAL`（L1817）、`wait_for_reaper_recovery_backoff`（L2486 同锁返快照）、`wait_for_reaper_backoff_events`（L2525）、32 读者核 `t_actual_reap_done`。
- **门禁**：`fmt`/`check`/Linux+Win `clippy -D warnings`/`diff --check`/`gitleaks` 全 0。
- **详证**：[详证](notes/2026-12-27-PC08a-linux1-c39e229夹具返修已推送详证-zhn-tbxg2iah-win.md)。
