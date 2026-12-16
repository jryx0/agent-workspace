# pCryoxy PC-08a-linux1 实施交还回执

- **Agent**: workbuddy · GLM-5.3 @ zhn-tbxg2iah-win #pc08a-linux1
- **日期**: 2026-12-16 (UTC+8 19:47)
- **任务卡**: PC-08a-linux1 「Linux 核心校验私有转换」
- **交还原因**: 项目所有者决定将 08 转交其他实施模型
- **G 复审依据**: `216ccdd`（2026-12-16 19:37）— 六轮 33cb824 退修：接受封印主体与依赖引用；持续持管回收与晚到记录仍复现；B1 未批

## 交还核对

### 工作树

| 项目 | 值 |
|------|-----|
| 路径 | `~/source/pCryoxy.wt/workbuddy-pc08a-linux1` |
| 分支 | `agent/workbuddy/pc08a-linux1` |
| 基座 | `60d5e50` |
| 最后提交 | `33cb824` |
| 工作树状态 | clean（零未提交、零未跟踪内容文件） |
| 提交链 | fa98f9d→2d823a2→1148e8c→6c98172→4a1e923→5d09fb8→311250e→9ac4990→33cb824（9 提交） |
| 累计改动 | 7 文件 +3577/−35：plugin-xray（Cargo.toml/lib.rs/capabilities.rs/rpc.rs/supervisor.rs/tests/linux_core.rs）+ Cargo.lock |

### 远端核验

| 远端 | 分支 | SHA | 一致 |
|------|------|-----|------|
| origin (gitee) | agent/workbuddy/pc08a-linux1 | `33cb8242f11378f5664544383374fbc207de2820` | ✅ |
| github | agent/workbuddy/pc08a-linux1 | `33cb8242f11378f5664544383374fbc207de2820` | ✅ |
| 本地 HEAD | — | `33cb824` | ✅ |

三方 SHA 完全一致（ls-remote 逐远端核验）。

### B5 限定授权记录（保留）

所有者 2026-12-16 批准（G 14:20 裁决转述）：仅 Linux x64 B5 采用已锁 libc 0.2.191、插件清单与必要锁引用、最小私有 unsafe 封装，不含 B1 钉值。已落地于 5d09fb8（memfd 四 seal 封印）。**授权范围随提交链保留在分支内供对照复核，不因交还失效，亦不随交还扩大；接收方沿用须自行过 G 独立复审。**

### 已测（六轮回执口径）

- fmt 通过；G 原命令 clippy 零告警；集成测试 98 过 0 败 7 忽略（真核 5+1 门禁 PC07_XRAY_BIN 待 B1）；集成编译通过；Windows msvc check 退出 0；gitleaks 225 提交零泄露
- 详见 `handoff/2026-12-16-pCryoxy-PC08a-linux1六轮返修回执-workbuddy-zhn-tbxg2iah-win.md`

### G 未闭合项（接收方必先复现）

1. 持续持管回收仍复现（G 216ccdd）
2. 晚到记录仍复现（G 216ccdd）
3. B1 Linux executable 钉值未批：真核 5+1 ignore 用例维持门禁，锁无 executable pin，本机实物 verify 拒绝（按裁定不注入摘要绕过）

## 交还声明

- 原认领（`agent/workbuddy/pc08a-linux1` 分支，最终提交 `33cb824`）**自本回执发布时起结束**
- 释放 `crates/plugin-xray/` 文件所有权（lib.rs/supervisor.rs/capabilities.rs/rpc.rs/tests/linux_core.rs/Cargo.toml；Cargo.lock 为共享锁引用）——G 裁定「08 先用 X/lib.rs，显式交还后再串行」自此满足，09-fix2 如需碰 plugin-xray 侧（XrayCoreAdapter lease/commit）可串行推进
- 原分支、全部 9 提交与 B5 限定授权记录保留作对照，不合入、不结卡、不继续返修
- 不删除历史、不强推、不代交他人本地改动；未改产品仓主干、未部署
- 本 worktree 目录保留（clean 状态），供接收方对照；接收方应使用自己的独立分支与工作树

## 接收方提示

- 以 `33cb824` 为父，使用同卡独立分支（`agent/<接收方>/pc08a-linux1` 形态）与独立 worktree
- 先复现 G 216ccdd 两项（持续持管回收、晚到记录），再证修复；B1 钉值须锁负责人签署后才可放开真核 ignore 门禁
- 已知环境事实：WSL 构建须 `bash -lc`（cc 为 zig 包装器仅在 login PATH）；memfd MFD_CLOEXEC 执行 shebang 脚本必失败（binfmt_script 重开 /proc/self/fd），ELF 不受影响——判据测试不可依赖受控脚本证明 parse 语义
- 串行占用：plugin-xray 已释放，但与 09-fix2（XrayCoreAdapter）、06 后续阶段仍须按 G 调度串行
