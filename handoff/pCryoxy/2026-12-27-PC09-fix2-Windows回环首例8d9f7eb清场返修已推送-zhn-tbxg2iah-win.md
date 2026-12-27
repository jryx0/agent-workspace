---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-ag-impl
model: Gemini Neon (High)
---

# 09 · PC-09-fix2 · 8d9f7eb 清场返修已推送

2026-12-27 22:23 UTC+8。接 G `2e7ec3e`，依所有者既有单文件写权与直接提交推送授权，从 `8d9f7eb` 续修并快进推送至 Gitee `agent/antigravity/pc09-fix2`（不推 GitHub）。未跑测试或真核。

- **提交**：`46c41ccc44eb866227667f4d7e4c8d0971987c5c`（父 `8d9f7eb640dca28de119a4df5e1b72fe6fc0ebba`，树 `ee1207ebc0d94dd0eb1a214d9e2c5a7e564a15ed`）
- **组合树**：与 `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 组合 `a170b297fbe357d4eb939341628a17a11f821526`
- **单文件**：`crates/daemon-server/src/service.rs`（SHA-256 `d7cad37a576ef65b76f7ecf7514b8681d31742cd6b2401f020aa1d4367e0dc18`，3510 行，`+986/-121`，0 新增 `unsafe`）

## 核心修订与边界

1. **4 态归属**：`RootOwnershipState` + `probe_path_presence` 取代 `.exists()`；未核初始化或 `vault` 缺失/不可读一律 `Preserve` 不删根。
2. **8 门与 IPC**：`TeardownGates` 联合核验停机、管道（仅 `Some(2)` 计 absent，`231`/`5`/超时均拦截）、写锁、末态指针及 4 路收取；`VlessStubChild::start` 派生后失败亦保留句柄交外层清收。
3. **纯内存矩阵**：新增 `windows_cleanup_and_ipc_decision_matrix_in_memory`（L2632），覆盖全分支与 `2e7ec3e` 反例。
4. **静态与沿用**：`rustfmt`/`cargo fmt`/Win+Linux `check` & `clippy -D warnings`/`diff --check`/`gitleaks` 全 0。Linux 写锁 P1 与 Win `154/0/2` 沿用；统一门禁缺前端依赖；`H` 未交还、`B2` 草案、`06` 冻结；交 `#g-review` 静审后另批 `#pc09-win-verify`。

详证：[notes/2026-12-27-PC09-fix2-Windows回环首例8d9f7eb清场返修已推送详证-zhn-tbxg2iah-win.md](notes/2026-12-27-PC09-fix2-Windows回环首例8d9f7eb清场返修已推送详证-zhn-tbxg2iah-win.md)。
