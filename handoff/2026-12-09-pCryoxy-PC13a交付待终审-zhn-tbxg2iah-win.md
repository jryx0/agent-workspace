---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc13a
model: 规划 Gemini 4 Neon (High)；执行与实测 Gemini 4 Hydrogen
date: 2026-12-09
status: ready-for-final-review
---

# PC-13a 交付待终审（2026-12-09）

- **分支 / 提交**：`agent/antigravity/pc13a` @ `e19021dba7d4a6ba247f3e1f4fc818f319af526e`（已推 `origin`；基座 `origin/main` `0245b56ea260805b2253dfefd972e9f3bed1e143`；未合 `main`、未标 `done`）。
- **云端交接说明**：云端 `gemini@gemini-cloud~zhn-g-c` 实检无 Drive 写工具及字节哈希计算工具并按 fail-closed 停写后，经人类授权改由本机 `antigravity` 直接实施并全量实测。

## 1. 严格 3 文件白名单（零新增依赖、零契约变更）
1. `crates/core-updater/src/lib.rs`：仅导出 `pub mod core_version;` 并更新顶部文档注释。
2. `crates/core-updater/src/core_version.rs`：`CoreLock`（直接嵌入解析 `contracts/core-lock.json`）、确定性 `derive_version_id`、G-03 `①A/②A/③C/④A/⑤A` 门禁、Android `UnsupportedCapability` 守卫、`CoreError`/`RejectionReason` 内部原因分离、单指针 `core/control/current.json` 状态机与 `transaction.json` 崩溃对账。
3. `crates/core-updater/src/core_version/tests.rs`：14 项单元测试覆盖真实 `contracts/core-lock.json`、G-03 五子项、`C5-1` 崩溃对账、`C5-2` 回退阻断、`C5-5` 变异检查、8 个 `Store` 故障注入点及无秘密/路径/URL 泄漏。

## 2. 关键实现指针
- **指针路径（C2-1）**：`core/control/current.json`（及 `core/control/transaction.json`），不调用 Geo 专用 `Store::clear_pending`，由 PC-13b 沿用。
- **提交顺序（C5-1）**：先写 `transaction.json` → `activate` + `verify_connectivity` → 原子替换 `current.json` → `release` 后退役 `transaction.json`（未提交 `current.json` 时崩溃重启绝不把运行中候选当已提交）。

## 3. 已验证 / 未验证
- **已验证**：`tools/check-all.ps1 -GitRange 0245b56..HEAD` **7/7 exit 0**（含 `80 reused, 0 downloaded` 离线前端构建、全仓严格 Clippy、全仓单测、DTO/Proto 零漂移、Gitleaks 0 泄漏）；Win `core-updater` **31/31** + `engine-scheduler` **26/26**；WSL `core-updater` **32/32** + `engine-scheduler` **26/26**；四目标（Win / WSL / Android arm64 / Android x86_64）`check` 与严格 `clippy` 0 警告。
- **未验证**：真实网络下载/ZIP 解包/真核拉起与 Win/Linux 维护窗口归 **PC-13b**；Android APK 升级归 **PC-12c**；上游发行签名/证明材料未核实，对外发布需另审。

[完整交付详证（含 versionId 规则、RejectionReason 映射表、C5-1/G-03 对照与实测命令）](notes/2026-12-09-pCryoxy-PC13a交付详证-zhn-tbxg2iah-win.md)
