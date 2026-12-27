---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 · G 09a3c56 夹具返修双端已推送详证

- **实施会话**：`#pc08a-linux1`（Antigravity `zhn-tbxg2iah-win`，设备策略 `zhn-tbxg2iah-win`）
- **授权依据**：所有者当轮明确授权 + G `09a3c56` 登记（认领者可直接提交并快进推送本人认领范围内产出至既定双端，不含平台测试/VM/真核/合入/结卡/部署）。
- **产品仓标识与双端回读**：
  - 分支：`refs/heads/agent/antigravity/pc08a-linux1`（快进 `c39e229..f5e0cee`）
  - 唯一父提交：`c39e2290119d790ccd6aeba7f25289821539eacc`
  - 新提交：`f5e0cee74d9dce729cadd8636c82eb5de12c7546`
  - 树对象：`01625d942e7369bc878a4992f6f625808ba9a05b`
  - `origin` (`https://gitee.com/ParvaUltra/pCryoxy.git`) `ls-remote`：`f5e0cee74d9dce729cadd8636c82eb5de12c7546`
  - `github` (`https://github.com/jryx0/pCryoxy.git`) `ls-remote`：`f5e0cee74d9dce729cadd8636c82eb5de12c7546`
  - `git diff --stat c39e229..f5e0cee`：`crates/plugin-xray/src/supervisor.rs | 549 ++++++++++++++++++++++++++++++-----`（`+474/-75`）

## 1. 六文件 SHA-256 核验

| 文件 | SHA-256 | 状态 |
| --- | --- | --- |
| `crates/plugin-xray/src/supervisor.rs` | `337D3B9BFBE9B31567FA28064D9C5E3689D6BFACE258D0E13F3FE1B493FAE50D` | 唯一返修文件 |
| `Cargo.toml` | `0B69D909F8DC1889ACA1B9511DA5F3BBF22AA8394BD5E7210F0059EF1616D701` | 未改 |
| `Cargo.lock` | `2F0C85DA6795D10E5C309FEF57B96BDF0A81A6D3CA38AA5FC888C8DC687E42CD` | 未改 |
| `contracts/core-lock.json` | `89BD7006F9E122F816D86112E9E09C05D610489ED21D4160543A450AAF6D33F6` | 未改 |
| `crates/plugin-xray/Cargo.toml` | `9D25E80D22469B1D5945867306BC2E14ECDE234A84B4FFC77D4B7F407D04A27D` | 未改 |
| `crates/plugin-xray/tests/linux_core.rs` | `536484851AAA6957D36A935B223920B563C53893C79B3707E0BBD36F3DA0D279` | 未改 |

## 2. 逐项返修明细与精确行号（对应 G `09a3c56`）

1. **P1 · 解析暂停夹具改用真封印静态 ELF64（L7661, L7715+）**：
   - 新增 `tiny_linux_x86_64_invalid_pb_elf()`（L7661），构造 189 字节 Linux x86_64 `ET_EXEC` ELF64（排空 stdin 并向 stderr 写 `0xff` 后 `exit_group(0)`），彻底消除 `#!/bin/sh` 在 `MFD_CLOEXEC` 下重开失败问题。
   - 经真实 `snapshot_to_anonymous_copy` 封印后构造 `VerifiedCore::from_parts_for_test`；先在无暂停门下运行 `convert_parsed_traced` 确认退出 `0` 且输出 `0xff` 进入解析并报 `ParseInvalidConfig`；再经 `PARSE_PAUSE_GATE` 与 `ParseJoinGuard`（Drop 保证清门、发信与 `join`）在暂停点同步校验 `concurrent_conversions_count() == 1` 与 `active_plaintext_buffers_count() == 1`，放行后 `ParseInvalidConfig` 且两计数归 `0`。
2. **P1 · S5 保持唯一 `stderr` 读端穿过 `GO` 并核自然退出 0（L8717, L8747, L8776, L8972+）**：
   - 新增 `read_exact_keeping_bounded`（L8717，返回 `(Vec<u8>, R)` 保持读端不关闭）、`read_to_end_bounded`（L8747）与 `wait_child_bounded`（L8776）。
   - S5 由短命线程经 `spawn_via_spawner` 启动并完全 `join()` 后，主线程用 `ChildKillGuard` 托管 `s5_child`，先读 `S5_READY\n` 并保持同一 `s5_stderr` 读端打开，确认 `/proc/<pid>` 存活后写 `GO\n` 并关 `stdin`，随后从同一 `s5_stderr` 读完 `s5_ok` 并等待自然退出 `0`。
3. **P1 · 异常清场覆盖全进程组与读线程，并单列活父早关输出读端（L8633, L8671, L8693, L8797, L8832）**：
   - 新增纯安全进程组辅助：`pgrp_live_pids`（L8633）、`kill_and_verify_pgrp_empty`（L8671，调用 `/bin/kill -9 -pgid` 后轮询 `/proc` 至空，零 `unsafe`）与 `join_handle_bounded`（L8693）。
   - `run_child_bounded`（L8797）通过 stdlib `CommandExt::process_group(0)` 为隔离拓扑建专属进程组；超时或非零退出时清理全组至空再判败，成功退出时断言 `pgrp_live_pids(pgid).is_empty()`（不把兜底清理计作通过）。
   - `ObserverChildGuard::drop`（L8832）、`read_pcry_msg_bounded` 与 `s2b_2` 超时路径均先杀并 `join_handle_bounded` 收读线程、再核 `reap_all_adopted_bounded`。
   - `buffer_lifetime_delayed_reader_holds_cap_across_return_and_recovers`（L7491）、超时延迟读者与 S6 `s_over` 改用 `exec sleep 5` / `exec head`，消除多余 shell 子进程；并在 `O` 中单列受控活父提前关闭输出读端触发 `SIGPIPE` 非零退出的检查（保留既有 L5058–5180 真核断管门禁）。
4. **P2 · 退避事件计数、单锁快照与原子收尸核对（L1817, L2486, L2525, L2908）**：
   - 新增 `REAPER_BACKOFF_ENTERED_TOTAL`（L1817，在 `reaper_recovery_loop` 进入 `RecoveryBackoff` 时递增）与 `wait_for_reaper_backoff_events`（L2525）。
   - 抽取 `reaper_snapshot_locked`（L2908），`wait_for_reaper_recovery_backoff`（L2486）在同一把状态锁内构造并返回 `ReaperSnapshot`，消除解锁后状态切换窗口；Case 1（L8216）改用 `wait_for_reaper_backoff_events`；32 延迟读者用例改用单锁 `reaper_snapshot_for(None)` 并对全部 32 条 trace 核 `t_actual_reap_done.is_some()`。

## 3. 离线静态门禁与边界

- `cargo fmt --check`、`cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline`：exit `0`
- `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings`：exit `0`
- `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings`：exit `0`
- `git diff --check`、`git diff c39e229` `unsafe` 审计（0 行新增 `unsafe`）：exit `0`
- `gitleaks git --log-opts="c39e229..HEAD" --no-banner`：1 commit scanned，0 leaks found，exit `0`
- 未运行任何测试二进制、Linux VM 或真核；B1-4 P1 保留；热转换关闭；`#pc08a-linux1-verify` 独立；`8dec784` 勘误分列；卡 `doing`。
