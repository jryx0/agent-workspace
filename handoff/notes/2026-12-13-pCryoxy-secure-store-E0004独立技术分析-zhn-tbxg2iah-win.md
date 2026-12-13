---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc-c-e0004
model: GLM-5.3（WorkBuddy 不限量）
---

# secure-store macOS E0004 独立技术分析与平台边界报告（C 段）

2026-12-13 22:41 UTC+8。按《阻塞排查与分工》C 段执行，只读取证，未改任何源码/依赖/工具链/平台门禁。供 Mac VS Code GPT-6.3-astra 裁定。

## 1. macOS E0004 根本原因（已核对，含本机最小复现）

**定位**：`crates/secure-store/src/lib.rs:104-124`。`PlatformKind` 三个变体 `Windows/Linux/Android` 各带 `#[cfg]`；macOS（`target_os = "macos"`）下三 cfg 全为 false，枚举退化为**零变体**。`impl Platform::backend()` 的 `match &self.0 { …三臂全被 cfg 消除… }` 剩空 match。rustc 对零变体枚举的**引用**仍视为 inhabited（`&T` 恒 inhabited），空 match 报 **E0004 non-exhaustive patterns: type &PlatformKind is non-empty**。

**复现实验（Windows 本机，rustc 1.100.0 MSVC，agent-tools 隔离工具链，`RUSTUP_AUTO_INSTALL=0`）**：用同一 `match` 结构+逐臂 cfg 的最小样例，在无任何平台 cfg 激活的编译条件下编译 → `error[E0004]: non-exhaustive patterns`，exit 1。这是**语义复现**（证明该代码形态在非 Win/Linux/Android 平台必然编译失败），非 Mac 原生实测，遵守 C 段边界声明。

**触发路径**：`tools/check-all`（sh 版）无平台跳过分支 → `[2/6] cargo clippy --workspace --exclude pcryoxy-app` 编译 `secure-store` → E0004，门禁在 fmt 之后、clippy 阶段即阻断（step 2/6）。E0004 是 rustc 编译错误编号（非本仓 ErrorCode；本仓错误码无 E 数字编码，`UnsupportedPlatform → UnsupportedCapability`，HTTP 501）。

## 2. 归因判定：基线既有，与三候选无关

- `git diff 48ed4d0 {2b6b635,558b37a,60d5e50} -- crates/secure-store/` **三组差异均为空**：三候选文件范围分别为 docs/01+02+audit+check-cards（2b6b635）、engine-scheduler health/scheduler（558b37a）、ui state+tests（60d5e50），均未触碰 `crates/secure-store/`。
- E0004 代码形态（逐臂 cfg 的 PlatformKind）在 48ed4d0 基线即存在。**结论：基线既有问题，任一候选检出均会同样阻断；Mac 门禁失败不能作为候选质量信号，也不影响候选本身（它们的目标平台是 Windows/Linux）。**
- 佐证：Linux/Windows 门禁（check-all.ps1 与 sh 版在 Linux）历史上曾通过（PC-19a R2 记录：runtime-host 140 passed、daemon-server 18 passed；matrix.md 记录 secure-store Windows 90+4 passed），说明该 cfg 结构在受支持平台正常。

## 3. 四平台条件编译边界分析

| 平台 | secure-store 编译 | 依据 |
|---|---|---|
| Windows | ✅ 正常 | `windows` mod + `windows-sys` dep 激活；PlatformKind::Windows 存在；`tests.rs` 门控 `#[cfg(all(test, windows))]`；实测记录见 matrix.md |
| Linux | ✅ 正常 | `linux` mod + `libc` dep（any(linux,android)）激活；`linux_tests.rs` 门控 `#[cfg(all(test, target_os="linux"))]`；recovery.rs `Backend = Linux` |
| Android | ⚠️ crate 编译但门禁不可达 | `android` mod + `jni` dep 激活（需 NDK/JVM 装配，cargo check 走 `aarch64-linux-android` 专用命令，见 BUILD.md PC-06）；**不在 tools/check-all 工作区门禁内**，由 build-android.ps1 单独验证 |
| macOS | ❌ 必然 E0004 | 详见 §1；`log_store.rs:236` 的 `cfg!(target_os="macos")` 常量分支说明代码作者考虑过 Darwin，但 secure-store 主装配从未为 macOS 定义后端 |

关键结构：daemon-server 用 `#![cfg(any(windows, target_os="linux"))]` 整 crate 门控（macOS 编译为空），main.rs 有 not(windows||linux) 的 fallback main（打印 `unsupported_capability` 退出）——**daemon-server 在 macOS 语义正确**。runtime-host 的 `recovery` 模块门控 `#[cfg(any(windows, target_os="linux"))]`（macOS 不编译），但其 `mod secret_store/backup/persistence` 无门控，仍依赖 secure-store 的类型（`Vault/VaultVersion`）——**这些类型本身在 macOS 可编译**（零变体枚举合法），失败点仅在 `backend()` 的空 match。

## 4. 三方案比较

| 方案 | 内容 | 优点 | 缺点/风险 |
|---|---|---|---|
| A. 修复条件编译 | `backend()` 的 match 后臂加 `#[cfg(not(any(windows, target_os="linux", target_os="android")))] _ => unreachable!()` 或将 `PlatformKind` 整体 `#[cfg(any(win,linux,android))]` 包裹并给 `Platform` 一个 not-any 的空壳形态 | 改动最小（1 处，~3 行）；不动平台支持范围；P0 边界不变；Mac 上 clippy/编译可通过 | `unreachable!()` 引入理论上不可达路径；若后续有人当真在 macOS 构造 Platform 会 panic（可改为编译期 `compile_error!` 或返回 UnsupportedPlatform 的空后端，更保守） |
| B. 调整平台门禁 | `tools/check-all`（sh）增加平台检测：非 Win/Linux 跳过 cargo 步骤或显式 fail-fast 并提示 | 不改产品代码；明确「Mac 不是目标平台」 | 门禁语义弱化；跳过则 Mac 无任何 Rust 检查，fail-fast 则 Mac 无法做 docs/tools 类候选的本地全量门禁（**这正是本轮三候选在 Mac 被阻断的原因**——2b6b635 是纯 docs+tools 改动，却因 secure-store 无法过门禁） |
| C. 增加 Mac 后端 | 实现 `secure-store/src/macos.rs`（Keychain + 文件持久化）+ PlatformKind::MacOS 变体 | Mac 成为一等支持平台 | **超出 P0 平台边界**（REQ-03：P0 平台为 Windows/Android/Linux）；工作量最大；需新安全审计（Keychain 语义 vs Credential Manager/0600 文件）；需改 docs/01 需求总表 |

**推荐：方案 A（修复条件编译）+ 可选 A'（门禁注释）**。理由：三候选送审需要 Mac 门禁可跑（Astra 终审在 Mac）；A 不改变平台支持范围、不降安全门禁、改动最小。C 需人类裁定需求变更，不在本轮范围。B 不解决「Mac 上无法验证候选」的根本需求。

## 5. 最小改动建议与文件白名单

**唯一文件**：`crates/secure-store/src/lib.rs`（改动点：`Platform::backend()` 方法，行 116-124 附近；或 `PlatformKind` 定义处）。建议形态（二选一，供 Astra 裁定）：

- **A1（推荐）**：match 末臂加
  ```rust
  #[cfg(not(any(windows, target_os = "linux", target_os = "android")))]
  _ => unreachable!("secure-store has no backend on this platform"),
  ```
- **A2（更保守）**：not-any 平台下 `impl Platform { fn backend(&self) -> ! { … } }` 或将 `Platform/PlatformKind` 整体 `#[cfg]` 包裹，配合 `Vault::empty/reopen` 的 `impl Into<Platform>` 泛型边界在 not-any 平台编译为不含后端的降级形态。

**回归测试矩阵**（方案 A 实施后必跑）：

| 环境 | 命令 | 预期 |
|---|---|---|
| Windows x64 | `pwsh tools/check-all.ps1` | 全过（基线行为不变） |
| Linux x64 | `sh tools/check-all` | 全过（基线行为不变） |
| macOS（aarch64） | `sh tools/check-all` | clippy/编译过 secure-store；测试中 secure-store 相关 native 测试因 cfg 自然不编译；docs/tools 类候选可过完整门禁 |
| Android cross-check | `cargo check -p secure-store --target aarch64-linux-android --locked --offline`（NDK 环境变量按 BUILD.md） | 编译通过（现有 android mod 不受影响） |
| 四 SHA 复测 | 三候选分支各跑 `node tools/check-cards.mjs`（2b6b635）等各自验收命令 | 与 Mac 侧现有结果一致 |

**风险**：A1 的 `unreachable!` 在理论路径 panic——但该路径只在 macOS 主动构造 `Platform` 时可达，而构造函数 `From<Windows>/From<Linux>/From<Android>` 全被 cfg 排除，macOS 上无任何方式构造非空 Platform，风险≈0。gitleaks 区间无新增风险（纯 cfg 改动）。

## 6. 其他同类平台编译问题评估（全仓扫描）

- **daemon-server**：lib `#![cfg(any(win,linux))]` + main.rs not-any fallback ✅ 语义正确，macOS 编译为空壳 bin（打印 unsupported 退出）。
- **runtime-host**：`recovery/windows` 模块已 cfg 门控；`log_store.rs:236` 有 macOS 专用 `cfg!(target_os="macos")` 分支（O_NOFOLLOW|O_NONBLOCK 常量）——说明 runtime-host **部分考虑了 Darwin**，但 `recovery` 在 macOS 不编译，`log_store` 在 macOS 编译且该分支可用（unix cfg 激活）。`mod log_store` 是 `pub(crate)` 无平台门控，`persistence/secret_store/backup` 同样无门控但仅依赖可编译类型 → **无新的 E0004 类问题**（backend() 是唯一空 match）。
- **tauri-app**：`run()` 按 `cfg(windows)`/`not(windows)` 分派，not-windows 走 `run_non_windows`（空 Tauri 窗口）✅。**但 `portable.rs:276-297` 的 not-windows `open_lock_file` 使用 `libc::O_NOFOLLOW`，而 tauri-app 的 Cargo.toml 无任何 `libc` 依赖**（linux/android 有间接 libc 可用，macOS 也有，但这是**未声明依赖**，cargo 会报 unresolved import 或依赖传递脆弱——若 macOS 上 clippy 编译 tauri-app（check-all 排除了它，`--exclude pcryoxy-app`，故门禁不受影响）则会暴露。标记为**潜在问题 #2**，非门禁阻断项。
- **其余 crate**（core-ir/plugin-sdk/protocol-parser/plugin-xray/engine-scheduler/core-updater）：cfg 使用均为 `cfg!(...)` 常量分支或 `#[cfg(unix)]` 双平台兼容（unix 含 macos），无逐臂 cfg 消除后剩空 match 的形态。plugin-xray supervisor.rs 的平台分发用 `cfg!` 运行时分支+错误返回，✅ 安全。
- **结论**：E0004 类（cfg 消除致空 match/未定义符号）问题**仅 secure-store backend() 一处**；portable.rs libc 未声明为低风险潜在项（不影响统一门禁）。

## 7. 边界与未测项

- 本机为 Windows，**未在 macOS 原生实测**（遵守「Windows 或 Linux 上的结果不得声称为 Mac 原生复现」）；E0004 结论基于代码语义+最小样例复现，置信度高（rustc 行为确定）。
- 未跑 tools/check-all 全量（本任务只读，不建工作树）；三候选与基线的 diff 已用 git 对象核对。
- 《gpt-6.3-完整检查报告.md》原件在本机不可见（仅在 Mac，B 段已核 SHA-256 一致）。
- 未登录虚机、未改卡、未认领、未部署；守 R1-R5。
