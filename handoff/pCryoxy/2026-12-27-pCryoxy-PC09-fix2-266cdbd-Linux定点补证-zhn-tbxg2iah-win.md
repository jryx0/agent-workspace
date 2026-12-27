---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（266cdbd 定点补证完成：7 摘要、cargo fmt、4 条 --exact 与受控失败清场演练全过；送 #g-review 裁定）
---

# 09 · PC-09-fix2 · 266cdbd Linux 定点补证回执

依所有者 `2026-12-27 10:12 UTC+8`「全部批准」及 G `438f458` 补齐差额（未重跑已过十轮/精确双读/Windows，未改产品/测试/卡，口令按 R1 脱敏）。详见[详证](notes/2026-12-27-pCryoxy-PC09-fix2-266cdbd-Linux定点补证详证-zhn-tbxg2iah-win.md)。

- **7 摘要与包级格式**：`266cdbd` 跑前后 `Cargo.lock`、`host.rs`、`recovery.rs`、`gateway.rs`、`service.rs`、`lifecycle.rs` 及第 7 项 `src/tests.rs`（`11c2139...`）全匹配 `438f458`；`cargo fmt -p pcryoxy-daemon -- --check` 在有界包装下退出 `0`（215 ms）。
- **4 条 `--exact` 单跑（`setsid` 有界 PGID 包装，`--timeout 60`）**：`another_process_cannot_take_or_remove_the_writer_lock`、`writer_guard_and_std_try_lock_are_mutually_exclusive`、`linux_lock_gate_blocks_release_during_spawn_and_allows_unrelated_work`、`linux_lock_gate_blocks_spawn_during_both_release_measurements` 均 **`rc=0`、`1 passed; 0 failed; 7 filtered out`**，`pgid_alive_after=0`。
- **受控失败清场演练（单列，不计产品通过）**：同包装 `--timeout 2` 运行含 `.writer.lock`、`control.sock` 及忽略 `SIGTERM` 子进程（2 线程）的隔离夹具，先判败 **`rc=124`**，经 `SIGTERM` 后发 `SIGKILL -pgid` 回收，`pgid_alive_after=0`，锁立即可重取，套接字/进程/演练根清零。
- **记录纠偏与边界**：`eca5089` 为工具默认外层超时；`L989` 手填 `10:01`（实写约 `09:58`）被同机 `#pc08a-linux1` 提交 `f8f40e3` 带入，`eca5089` 仅交两份 09 文档，后续已改锁内实时记账。统一门禁仍「工作树缺本地前端依赖，宿主工具缺失未核」；Linux P1 交 `#g-review`，`H` 未交还、`06` 冻结。
