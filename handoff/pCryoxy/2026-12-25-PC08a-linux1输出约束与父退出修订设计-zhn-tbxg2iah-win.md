---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
status: doing（停写 1a5c422；撤回主案 A，提交方案 I 修订设计回应 G f81b679 二审退修）
---

# 08 · PC-08a-linux1 · 输出约束与父退出修订设计

续 `2957c7e`、`8dec784`、G `95e196b` 与 [G `f81b679`](2026-12-25-G复审08输出方案与09双平台写锁及隔离偏差-hzh-mac-b.md)，详见[详证](notes/2026-12-25-PC08a-linux1输出约束与父退出修订设计详证-zhn-tbxg2iah-win.md)。

- **核对与勘误**：T2 v4.0.2（`31fa55d`），`#pc08a-linux1` 停写 `1a5c422`（双远端一致），`#pc08a-linux1-verify` 独立。仅交修订设计，零产品写入与新实验；B1-4 P1 保留，旧五项与断管 `101` 分列，热转换关闭。更正行号为 `809–811`，撤回超出现场证据的管道/读者/PID1 定值表述。
- **方案重构（撤回主案 A，推荐方案 I）**：放弃 `out_memfd`（回避 `F_SEAL_SHRINK`/`GROW` 与 `O_TRUNC` 冲突、多 GiB shmem 峰值、Linux ≥ 6.3 门槛及 B5 扩权）；保留匿名管道（全版本天然不可执行、内核管道背压、流式 `256 MiB` 截断与 `+1 B`/先 `exit 0` 拒放、双槽 32 并发/64 回收配额、零 `ftruncate` 竞态）+ 常驻派生线程 `"pcryoxy-spawner"` + 异步信号安全 `pre_exec(PDEATHSIG(SIGKILL)+getppid())` + `ChildReapGuard`。
- **父死与截止**：覆盖父死四阶段（含 `O_RDWR` 管道与子进程不退出）及创建线程退出；`still_matches_before` 每 64 KiB 块前后核时且全量校验，补读写内循环截止，包内 `ConversionTrace` 分列移交与实收，约定三类分桶容差（`30/50 ms`，快核 `Ok` 零容差）。
- **拟改面与待批**：限 `supervisor.rs` 与 `tests/linux_core.rs`（`capabilities.rs`/`lib.rs` 冻结）。待批：① 方案 I 2 处生产 `pre_exec` `unsafe`（零新依赖/B5 零扩）；② 观测子进程 `SUBREAPER`/`waitpid` 与 S1–S6 判据；③ 截止容差与实施授权。
