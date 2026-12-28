---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
status: doing（80949b3 外部闭环已签；回应 G 87178f75 交书面定点返修，待 #g-review 裁定）
---

# 09 · PC-09-fix2 · 内部观测可行性提案定点返修

2026-12-28 22:15 UTC+8。只读书面返修，产品停写。基线：G `87178f75`、`7d5522a`、`80949b3`（父 `0ed479a`/树 `d87e2b49`）与 `main` `d352ca2` 组合树 `cbf9d003`（`service.rs` 7315 行/`6b3e3151...`）。

- **P1-1 排序**：`NodeId` 按 `u64` 升序入 `BTreeSet`，成员不变且确认有效、实例不变时逆序不触发映射（`Δmapping==0`）；删第二轮探测，改以启动期 `RuntimeSet` 映射作正对照，本批仅一次手动 `ProbeStart`（逆序验规范化），子集留纯数据对照，区分缓存清空与恢复换代。
- **P1-2 归属**：`D/service.rs` 测试用 `run_local_with_options_observed` 对齐真实工厂并薄包 `ObservingHostAdapter`，经 `gateway_slot`、`begin_probe_round` 与单批独占计数闭合宿主、全局/本地跟踪器、批回执与重放快照；列同累计不同批峰（`1` vs `2`）反例，逐批核对准备/提交同一身份。
- **P1-3 分列**：默认剔除 `H/recovery.rs`，传输计数限于 `H/host.rs:L1188` 并证 `S/scheduler.rs:L884-L911` 零进入；分列映射调用、X 确认（标缺口）、传输调用、靶点收到与回传成功；删"不足 1 ms"推论。
- **P2-1/2**：独立判定回复 JSON 值、外部快照与内部零增量；严守 `S/scheduler.rs`、`H/host.rs`、`D/service.rs` 测试三文件最小差额，无阻塞/不改锁序与期限，诚实列明不改 `lib.rs`/`Cargo.toml` 缺口。
- **保留**：沿用 `80949b3` 首例、Linux 写锁 P1 与 Win `154` 过 `2` 忽略；余项待验；`H` 未交还、`B2` 草案、`06` 冻结。

详见 [详证](notes/2026-12-28-PC09-fix2-内部观测可行性提案定点返修详证-zhn-tbxg2iah-win.md)。
