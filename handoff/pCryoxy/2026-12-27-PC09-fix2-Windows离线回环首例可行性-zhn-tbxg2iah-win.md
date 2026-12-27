---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · Windows 离线回环首例可行性（交 #g-review）

2026-12-27 14:09 UTC+8。回应 `714db6b`，仅只读核对 Windows 离线回环 2 节点、并发 16 手动 `ProbeStart` 首例可行性；产品停写 `6faed6c`/`266cdbd`，未落码。

- **结论（可行）**：仅改单文件 `D/service.rs`（`#[cfg(test)]` 末尾增 `#[cfg(windows)] #[ignore]` 用例及私有辅助），0 生产代码/接口/依赖改动，不改 `H`、`S`、`X`、`ipc.rs`、`Cargo.toml` 或其他测试，符合 `docs/audit.md` L15/35。
- **可执行前提**：独立 Win 账户与空根；`WriterGuard` + `open_headless` + `decode_pointer` 写核回环 IPv4 204 URL 与 `proxy_recovery`/`proxy_transition` 均空，释锁后 `run_local_with_options(proxy_enabled=Some(false))` 恢复（零触 HKCU）；IPC `HealthSettingsSet` 设 `concurrency=16`/`intervalMs=3_600_000` 防自动轮；双独立本地 VLESS 桩仅放行回环 204。
- **断言与不可代签**：真实 `DaemonClient` 核导入/就绪/`ProbeStart`/`OperationGet`/同号重放计数不增/`NodesList`(`active`+`latencyMs`)/`RuntimeLogsSnapshot`/事件流、外部计数 `2`（各 `1`）、外层有界停机（不以内部 8s 当最迟返回）及 `WriterGuard` 重取；不代签内部批次/映射增量/许可/在途断连/`platform`/8 阶段时序。
- **清场**：RAII 停守护/杀桩/收线程/`cmdkey` 删夹具凭据/删根；因 `D/Cargo.toml` 无 `JobObjects`，由 `#pc09-win-verify` 外层补位并核 8 摘要/零残留/HKCU 零变化。统一门禁仍缺前端依赖（宿主未核），`H` 未交还、`B2` 草案、`06` 冻结。

详证：[Windows离线回环首例可行性说明](notes/2026-12-27-PC09-fix2-Windows离线回环首例可行性说明-zhn-tbxg2iah-win.md)
