---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc13a
model: 规划 Gemini 4 Neon (High)；执行与实测 Gemini 4 Hydrogen
date: 2026-12-09
status: ready-for-final-review
---

# PC-13a 交付详证（2026-12-09）

- **项目 / 卡号**：`pCryoxy` / `PC-13a`（状态 `doing`，待非 Google 独立终审；未合 `main`，未标 `done`）
- **分支 / 基座 / 提交**：`agent/antigravity/pc13a` @ `e19021dba7d4a6ba247f3e1f4fc818f319af526e`（基座 `origin/main` `0245b56ea260805b2253dfefd972e9f3bed1e143`）
- **实施背景**：云端 `gemini@gemini-cloud~zhn-g-c` 按 S5.4c 能力核查后因无 Drive 写工具及字节哈希工具而 fail-closed 停写，经人类批准改由本机 `antigravity` 在独立 worktree `~/source/pCryoxy.wt/antigravity-pc13a` 直接实施并完成全量门禁。

---

## 1. 严格 3 文件白名单（C1-1～C1-4，C7）

`git diff --stat 0245b56..HEAD`：
```text
 crates/core-updater/src/core_version.rs       | 2438 +++++++++++++++++++++++++
 crates/core-updater/src/core_version/tests.rs | 2093 +++++++++++++++++++++
 crates/core-updater/src/lib.rs                |    4 +-
 3 files changed, 4533 insertions(+), 2 deletions(-)
```
- `Cargo.toml`、`Cargo.lock`、`storage.rs`、`integrity.rs`、`geo.rs`、`geo/tests.rs`、`contracts/**`、`public_dto.rs`、`.proto`、`generated.ts`、`proto.lock` **全部零 diff**，新增外部包 **0**。
- **C1-3**：`CoreVersionManager::clear_core_pending` 仅调用 `self.store.remove("current.json.pending")` 与 `self.store.remove("transaction.json.pending")`，不调用写死 Geo 文件名的 `Store::clear_pending`。
- **C1-4**：`CoreLock::pinned_stable()` 通过 `include_str!("../../../contracts/core-lock.json")` 直接解析静态稳定基线，不在 Rust 中抄写钉值。

---

## 2. 批复条件与架构对照

### 2.1 指针路径与布局（C2-1 / C2-3）
- 沿用 `Store::open(private_core_root)` 既有布局 `<root>/{writer.lock, control/, versions/, staging/}`。
- 实际单指针路径为 **`core/control/current.json`**，事务日志为 **`core/control/transaction.json`**（供 `PC-13b` 继承，未建第二个指针文件）。
- `core/` 与 `geo/` 各自独立持锁；`core_version` 不读写 `geo/` 下任何文件，仅通过 `SnapshotRef.geo_version` 与 `SnapshotStore` 校验引用一致性。

### 2.2 `versionId` 确定性派生规则（C2-2）
- 入口：`core_version::derive_version_id(channel, tag, commit, target)`。
- 规则：
  1. 校验 `tag`（非空、`<= 64`、ASCII `[A-Za-z0-9._-]`、拒绝 `latest`/`nightly`/`main`/`master`/含 `beta`/`alpha`/`dev`/`snapshot`）、`commit`（40 位小写十六进制）、`target.architecture` 非空、`target.abi` 非空且非 `"unknown"`。
  2. 将 `tag` 小写并把 `.` 替换为 `_`（例如 `v26.11.9` → `v26_11_9`）。
  3. 对 `"{channel}\n{tag}\n{commit}\n{platform}\n{arch}\n{abi}\n{libc}"` 计算 SHA-256 取前 8 位十六进制作消歧后缀（确保 `v26.11.9` 与 `v26_11_9` 永不碰撞）。
  4. 拼接为 `<stable|rc>_<norm_tag>_<commit[..12]>_<platform>_<norm_arch>_<disambig8>`；若超 96 字符则截断 `<norm_tag>` 段，并经 `storage::valid_id` 复验。
  5. 任何外部传入含 `.` 或不满足 `storage::valid_id` 的 `versionId`（如直接传 `"v26.11.9"`）经 `validate_external_version_id` 统一以 `ErrorCode::InvalidInput`（`RejectionReason::InvalidVersionId`）拒绝。

### 2.3 内部固定原因枚举映射（C3-2 / C3-4）
`public_dto.rs` 零改动；`CoreError { code: ErrorCode, reason: RejectionReason }` 在不外泄配置正文、凭据、URL、绝对路径的前提下区分同 `ErrorCode` 下的不同内部原因（供 `PC-13b` / `PC-15b` 继承）：

| `RejectionReason` | `ErrorCode` | 说明 |
|---|---|---|
| `PrereleaseDisabled` | `PermissionDenied` | G-03 预发布关闭或设置不可读 |
| `PathSafetyViolation` | `PermissionDenied` | 路径穿越、重解析点/符号链接或非法单文件名 |
| `DigestMismatch` | `IntegrityFailed` | 归档或可执行文件长度/SHA-256 不匹配 |
| `AuthenticityMissingOrRejected` | `IntegrityFailed` | 评审/来源真实性缺失、拒绝、绑定篡改或越权对外分发 |
| `AndroidIndependentUpgradeUnsupported` | `UnsupportedCapability` | Android 宿主独立核心升级拒绝（REQ-19 / C3-3） |
| `UnsupportedControlMode` / `MissingRequiredCapability` | `UnsupportedCapability` | 不支持的直连/桥控制模式或缺失必需服务/能力 |
| `MalformedInput` / `InvalidVersionId` / `InvalidOperationId` / `InvalidSnapshotRef` / `DuplicateTarget` | `InvalidInput` | 畸形 JSON、非法 ID、重复目标 |
| `ConfirmationMissing` | `ConfirmationRequired` | 缺少显式确认或 `operation_id`/`version_id`/`snapshot_id` 不匹配 |
| `UnsupportedPlatformOrArch` / `UnknownOrMismatchedAbi` / `UnverifiedLibc` / `MissingExecutablePin` / `BridgeNotVerified` / `BridgeContractMismatch` / `ControlApiMismatch` / `ConfigSchemaMismatch` / `GeoCompatibilityMismatch` / `PrereleaseSourceNotAllowed` / `PrereleaseEvidenceIncomplete` | `IncompatibleVersion` | 平台/ABI/libc/可执行钉/桥状态/控制API/Schema/Geo/RC来源或证据门禁拒绝 |
| `VersionConflict` | `RequestIdConflict` | 同版本同快照同 revision 重复应用或暂存/目录冲突 |
| `RevisionOrEpochConflict` | `RevisionConflict` | 写锁竞争或运行时 `config_revision`/`epoch`/`core_version` 竞态 |
| `PreflightOrProbeFailed` | `PreflightFailed` | 预检、回执或连通性校验失败（触发自动回退） |
| `RuntimeTimeoutUnknown` | `DeadlineUnknown` | 激活超时且状态不明 |
| `DiskRuntimeDiverged` | `DiskMemoryDiverged` | 磁盘与运行态分歧或回退失败（C5-2 阻断下一事务） |
| `CorruptOrBlockedState` | `RepairRequired` | 控制记录损坏、存在未解挂事务或阻塞状态 |
| `OperationCancelled` | `Cancelled` | 提交区前取消 |
| `InternalIo` | `InternalError` | 底层受控 I/O 错误 |

### 2.4 提交顺序与蓝图 v0.3 §4 对照（C5-1 / C5-2 / C5-4 / C5-5）

| 步骤 | 蓝图 v0.3 §4 流程图字面表述 | PC-13a 实际实现顺序 | 崩溃安全性说明 |
|---|---|---|---|
| 1 | 准入校验 & 隔离暂存 | `evaluate_admission` + `stage_and_preflight` | 失败仅清理 `staging/<op>/`，不碰 `versions/` 与 `current.json` |
| 2 | 发布不可变版本目录 | `storage::publish_directory` → `versions/<version_id>/` | 已存在时重验单一可执行文件与 SHA-256；失败不留半成品 |
| 3 | 记录意图并切指针 | 先写并 `sync_all` `control/transaction.json`（进入不可取消区） | 若写前 `transaction.json` 未落盘，自动清理未引用候选目录与 `.pending` |
| 4 | 启动并验收 | `runtime.activate` → 核验回执（`instance_id`/`config_revision`/`epoch+1`/`core_version`）→ `runtime.verify_connectivity` → 复核 `observe()` | 失败时调用 `runtime.rollback` + 旧版本连通校验，清理未引用候选目录；若回退自身失败则保持阻断并报 `DiskMemoryDiverged`（C5-2） |
| 5 | 提交 `last-good` | 验收全部通过后原子替换 `control/current.json`（成功时才将旧 `current` 写入 `previous`） | 任意时刻崩溃 `current.json` 均指向已验证配对；`c5_1_crash_with_candidate_running_and_uncommitted_current_recovers_to_before` 实证未提交时重启按 `before` 恢复，绝不把候选当已提交 |
| 6 | 释放与清理 | 读回 `current.json` 一致性核验 → `runtime.release` → 清核心 `.pending` → 删除 `transaction.json` | 若退役前崩溃，重启 `recover()` 对账；永不删除 `current`/`previous`/`transaction` 引用目录（C5-4） |

### 2.5 G-03 五子项落实（2026-12-06 人类裁定）
- **①A 开启范围**：`PrereleaseSetting::{Disabled, Enabled, Unreadable}`，默认关闭且不可读按关闭处理；确认后、发布前会再次调用 `policy_check` 防止确认后策略翻转。
- **②A 候选来源**：仅允许 `https://github.com/XTLS/Xray-core` 逐个审批的 RC tag（`valid_rc_tag`）+ 40 位精确 commit，拒绝 `latest`/移动 tag/`nightly`/`beta`/`alpha`。
- **③C 信任方式**：`TrustBasis { review_ref, internal_use_only: true, external_distribution_approved: false }` + `AuthenticityVerifier` 绑定校验（文件哈希一致但真实性缺失/拒绝/绑定篡改仍报 `IntegrityFailed`）。
- **④A 逐目标准入**：`PrereleaseTargetEvidence` 要求同目标/tag/commit 的预检、启动、连通、回退四项均为 `true`；各目标独立判定。
- **⑤A 关闭后处置**：`evaluate_prerelease_disabled_state` 保持运行中的 RC 不中断，若存在保留且仍合格的稳定版返回 `KeepRunningPromptReturnToStable`，否则返回 `KeepRunningActionRequired`（不猜测替代）。

---

## 3. 全量实测结果（全部在最终提交 `e19021dba7d4a6ba247f3e1f4fc818f319af526e` 上执行，`RUSTUP_AUTO_INSTALL=0`）

1. **格式与文件卫生**：
   - `cargo fmt --all -- --check`：exit 0。
   - 3 个白名单文件 UTF-8 无 BOM + LF 校验：`HYGIENE_OK`。
2. **Windows 单测**：
   - `cargo test -p core-updater -p engine-scheduler --locked --offline`：
     - `core-updater`：**31 passed, 0 failed**（14 项 `core_version::tests::*` + 17 项 `geo::tests::*`）。
     - `engine-scheduler`：**26 passed, 0 failed, 1 ignored**（`real_scheduler` 需 `PC07_XRAY_BIN`）。
3. **WSL Linux 单测与 Clippy（`x86_64-unknown-linux-gnu`，隔离 Rust 1.100.0 + Zig 0.16.0 `cc` wrapper）**：
   - `cargo check -p core-updater -p engine-scheduler --all-targets --target x86_64-unknown-linux-gnu --locked --offline`：exit 0。
   - `cargo clippy -p core-updater -p engine-scheduler --all-targets --target x86_64-unknown-linux-gnu --locked --offline -- -D warnings`：exit 0（0 warnings）。
   - `cargo test -p core-updater -p engine-scheduler --locked --offline`：
     - `core-updater`：**32 passed, 0 failed**（14 项 `core_version::tests::*` + 18 项 `geo::tests::*`）。
     - `engine-scheduler`：**26 passed, 0 failed, 1 ignored**。
4. **Windows 与 Android 双 ABI `check` / 严格 `clippy`**：
   - `x86_64-pc-windows-msvc`：`cargo check` + `cargo clippy --all-targets --locked --offline -- -D warnings`：0 warnings。
   - `aarch64-linux-android`（NDK `29.0.14206865`）：`cargo check` + `cargo clippy --all-targets --locked --offline -- -D warnings`：0 warnings。
   - `x86_64-linux-android`（NDK `29.0.14206865`）：`cargo check` + `cargo clippy --all-targets --locked --offline -- -D warnings`：0 warnings。
5. **前端离线缓存复用 & 统一门禁 `tools/check-all.ps1`**：
   - 经人类授权执行 `corepack pnpm install --frozen-lockfile --offline`：`resolved 80, reused 80, downloaded 0, added 80`（exit 0）。
   - `pwsh -NoProfile -File tools/check-all.ps1 -GitRange 0245b56..HEAD`：**`ALL CHECKS PASSED (exit 0).`**（7/7 通过，含 `[1/7]` fmt、`[2/7]` `generate_types --check`、`[3/7]` `tsc --noEmit && vite build`、`[4/7]` 全仓 `clippy --all-targets --all-features -- -D warnings`、`[5/7]` `protocol-parser` 解耦 + 全仓测试含 `secure-store` 21 passed/5 ignored、`[6/7]` `check-proto.mjs` 9 proto + 3 TS + 31 RPC、`[7/7]` Gitleaks working-tree/staged/commit `0245b56..HEAD` 均 0 泄漏）。
6. **远端推送**：
   - `git push -u origin agent/antigravity/pc13a` 成功，`ls-remote` 确认 `e19021dba7d4a6ba247f3e1f4fc818f319af526e`。

---

## 4. 未验证项（诚实声明）
- 真实网络下载、ZIP 解包、真实 Xray 二进制进程拉起与 Windows/Linux 维护窗口切换实测（卡面边界归 **PC-13b**）。
- Android 随包/APK 高 `versionCode` 升级与真机验收（卡面边界归 **PC-12c**）。
- 上游 Xray-core 官方发布签名/证明材料未联网核实；本卡信任根按 G-03 `③C` 仅限内部使用，对外发布前须另行复审。
