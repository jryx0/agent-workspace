---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · 带核心联验前置差额核对（交 #g-review）

2026-12-27 11:16 UTC+8。依 `09a3c56`、`6eb9949` L58–72、`438f458`、`415ec5f` 及所有者授权，对冻结基线 `6faed6c`（树 `c4602f2` / 组合树 `266cdbd`，7 核心文件 SHA-256 一致）只读核对。保留 `eca5089` 默认超时与 `415ec5f` 专属 PGID 差别；未重跑写锁组或 Windows，不接管独立验证。

## 新增代码与观测差额

1. **Linux 缺口**：`service.rs:290`、`recovery.rs:265` 非 Win 返 `IncompatibleVersion`，`linux_runtime` 未接入。
2. **外网 `probe_url`**：`service.rs:369` 硬编码 `gstatic` 且无选项/命令覆盖，离线须预写隔离指针或批改注入。
3. **HKCU 风险**：Win `has_core` 默认注 `WindowsRegistryProxy`（`service.rs:396`），联验须 `proxy_enabled=false`。
4. **双路径分离**：IPC 走 `Gateway` 租约分批，`Host` `direct_probe` 属直调，需分列核验。
5. **撤权时序**：`ipc.rs:487` 在途 `dispatch` 不随断连即刻触发 `Revoke::drop`，缺真实 IPC 撤权/TTL 实证。
6. **观测缺口**：缺轮号、代次、批号、峰值、`set_probe_nodes`/`reconcile` 映射增量、`Http204Prober` 实发、`BlockingTracker` 许可、`retry_safety` 明细及停机 8 阶段时序。

## 待验矩阵与边界

- 并发 16 对 2/17/33 节点（1/2/3 批、实发 2/17/33 次）及 17/3、2/1、赢家、安全重试、重启/撤权/排空、更新重放均**待验**。
- 统一门禁缺本地前端依赖（宿主未核）；未装依赖/启服务/触真核/发外网；不跨用 08/06/旧权限；`H` 未交还、`B2` 仍草案、`06` 冻结。待所有者裁定分期、`probe_url`/观测、Win 真核隔离与门禁授权。

详证：[带核心联验前置差额核对详证](notes/2026-12-27-PC09-fix2带核心联验前置差额核对详证-zhn-tbxg2iah-win.md)
