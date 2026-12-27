---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 · G 9c93a5b 定点返修送审回执

- **边界**：仅完成静态返修与离线门禁，**未推送产品远端**（待授权）；未执行测试/VM/真核；零新增 `unsafe`；B1-4 P1 保留；热转换关闭；`#pc08a-linux1-verify` 独立；卡 `doing`。
- **产品提交**：`agent/antigravity/pc08a-linux1` 基线 `c275981` -> 本地 `c39e2290119d790ccd6aeba7f25289821539eacc`（树 `84a0080fd43335929bf6b092cc322e21556130cc`），仅改 `crates/plugin-xray/src/supervisor.rs`（SHA-256 `88590813048D568FD6239AA1451758576A89F3C4009959052BAE90CD79D19F9D`）。
- **返修摘要**：
  - **P1-4**：`consume_reaper_spawn_fail_count` 改 `checked_sub(1)` 并补 `0`/`2->1->0->false` 回归；`park_worker_join`/`reap` 不忽略启动错误；`wait_for_reaper_recovery_backoff` 与计数/代次同步；Case 7 精确校验 `==1`。
  - **P1-2**：32 真实超时暂停读者跨返回持槽（零复核/入队/派生），恰释 1 至 31 后放行；128 KiB 写者早退；真实 `convert_parsed_traced` 经 `PARSE_PAUSE_GATE` 核 `concurrent=1`/`buffers=1`；10s 有界暂停与 `GateSendersGuard`。
  - **P1-3/P1-5**：S1 实写部分 JSON+零输入负对照；S2b-1 走 `pcryoxy-spawner`；`ObserverChildGuard`+`reap_all_adopted_bounded`+`run_child_bounded`；S5 握手；S6 活动期三路重叠；`PreWaitDeadlineExpired` 与断管/超时分列。
  - **P2**：`return_exec_stage` 永不覆写 `FinallyReaped`/`ForkedNotExeced` 并补双交错回归；白盒真核核 4000 去重标签及派生后实收/`ECHILD`。
- **门禁**：`fmt`/`check`/Linux+Win `clippy -D warnings`/`diff --check`/`gitleaks` 全 0。
- **详证**：[详证](notes/2026-12-27-PC08a-linux1-c275981定点返修送审详证-zhn-tbxg2iah-win.md)。