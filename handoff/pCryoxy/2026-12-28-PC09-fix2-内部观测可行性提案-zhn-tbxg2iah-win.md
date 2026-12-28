---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
status: doing（80949b3 外部闭环已签；交内部观测可行性提案，待 #g-review 裁定）
---

# 09 · PC-09-fix2 · 内部观测可行性提案

2026-12-28 19:50 UTC+8。只读提案，产品停写。基线：共享仓 `887ae3f1`，Gitee `80949b3`（父 `0ed479a`、树 `d87e2b49`）与 `main` `d352ca2` 组合树 `cbf9d003`（`service.rs` 7315 行 / `6b3e3151...`）。

- **能否只改测试完成：否。** 真实装配（`open_daemon` → `build_xray_host` → `RuntimeHost` → `HostAdapter`）中，仅改 `service.rs` 测试有 4 项跨 `H`/`S` 硬阻断：① 映射计数与 `confirmed_nodes` 私有；② `BlockingTracker` 缺累计/峰值且 `run_tracked` 不可包装；③ `Http204Prober` 硬编码无实发计数；④ `ProbeTicket`/`CompletedProbeBatch` 私有。外部靶点 `peak=1` 不能推导内部许可或并发量。
- **口径与判败**：单列冷启动、初始化已确认首批（同序手动首批新增映射可为 `0`）、原模拟预探（2/1 映射 1 含预探，不可作冷启动门槛）、每轮基线与重放；每次 `commit_batch` 新增映射与探测须为 `0`；缺数据、重复、串批、超限判败。
- **单一最小下一批（待 G 裁定，未经另批停在纸面）**：待 `H` 交还或 G 另批 `H`/`S` 极薄无锁只读观测口（`BlockingTracker` 计数/峰值、`Scheduler` 映射计数与 `BatchMeta`、`RuntimeHost` 薄计数包装 `Http204Prober`）后，不改生产逻辑与时序，仅在 `service.rs` 测试闭环验证 **`2 节点、并发 16`** 样本。
- **保留项**：17/16、33/16、17/3、2/1 及赢家/重试/停启溢出/断连撤权/停机逐段/更新重放/统一门禁待验；沿用 Linux 写锁 P1 与 Win 154 过 2 忽略、`80949b3` 外部闭环已签不重跑；`H` 未交还、`B2` 草案、`06` 冻结。

详见 [详证](notes/2026-12-28-PC09-fix2-内部观测可行性提案详证-zhn-tbxg2iah-win.md)。
