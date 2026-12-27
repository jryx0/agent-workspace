---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# 08 · PC-08a-linux1 · c39e229 双端推送回执与行号索引

- **授权与推送**：依所有者 10:23 UTC+8「确认授权提交」，`refs/heads/agent/antigravity/pc08a-linux1` 从 `c275981` 快进推至 `c39e2290119d790ccd6aeba7f25289821539eacc`（树 `84a0080fd43335929bf6b092cc322e21556130cc`）。
  - `origin` (`https://gitee.com/ParvaUltra/pCryoxy.git`) `ls-remote`：`c39e2290119d790ccd6aeba7f25289821539eacc`
  - `github` (`https://github.com/jryx0/pCryoxy.git`) `ls-remote`：`c39e2290119d790ccd6aeba7f25289821539eacc`
- **`c39e229` `supervisor.rs` 行号**：
  - `PreWaitDeadlineExpired` L1089；`return_exec_stage`/`record_return_indeterminate` L1146, L1180, L1217
  - `REAPER_SPAWN_FAILURE_TOTAL`/`SPAWNER_ENQUEUE_COUNT`/`SPAWNER_SPAWN_COUNT` L1815, L1819, L1821
  - `consume_reaper_spawn_fail_count`/`maybe_pause_reader_for_test`/`maybe_pause_parse_for_test` L1830, L1853, L1879
  - `wait_for_reaper_recovery_backoff` L2482；缓冲/恢复单测 L7441, L7603, L8063
  - `reap_all_adopted_bounded` L8452、`ObserverChildGuard` L8522、`spawn_via_spawner` L8566、`parent_death...s1_to_s6` L8658、`real_core_s3...` L9145、`real_core_phase_trace...` L9313、`cancel_spawn_indeterminate...` L9445
- **`f8f40e3` 说明（S3.1b/S3.1c/S3.5a/R5）**：`f8f40e3`（09:58:16 UTC+8）本会话写 08 摘要/详证与 `09:58` 记忆行；同期 `#pc09-linux-verify` 写入 `10:01` 行，因未先核 `git diff` 即整文件暂存而一并提交，非伪造亦不改历史；后续先核 `git diff` 并保留末尾 LF。
- **边界**：详证见 `notes/2026-12-27-PC08a-linux1-c275981定点返修送审详证-zhn-tbxg2iah-win.md`；零测试/VM/真核；B1-4 P1 保留；热转换关闭；`#pc08a-linux1-verify` 独立；`8dec784` 分列；卡 `doing`。
