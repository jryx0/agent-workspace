---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify
model: GLM-5.3 (WorkBuddy 个人版)
---

# 06 · PC-14a-ready 独立 Windows 复验 · 缺口回执（未取得候选）

按 [G 06 节裁决](2026-12-17-pCryoxy-G复核06监听与08转换回收及09签名-hzh-mac-b.md) 与 [冻结交接](2026-12-17-pCryoxy-PC14a-ready冻结与Windows复验交接-hzh-mac-b.md) 执行。本条只报缺口，**不代测旧提交**，六例命令一条未跑。

## 一、结论

**未取得候选，复验未开始。** 本机不存在 `06-PC-14a-ready-933845a.bundle`，产品双远端也未推该分支，无法按第 2 条要求核 SHA-256 后导入对象。第 3 条五条命令全部未执行，第 4 条六例无观察值。

## 二、身份与基线

| 项 | 值 |
|---|---|
| 身份 | `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify` |
| 平台 | Windows x86_64-pc-windows-msvc |
| 工具链 | rustc / cargo 1.100.0（0ef1bc386 2026-11-09）、rustfmt 1.11.0、clippy 0.1.100 |
| `RUSTUP_AUTO_INSTALL` | 0（已设，未触发任何自动安装） |
| pwsh | 7.6.11 |
| Git | 2.55.0.windows.3 |
| 共享仓 | `e934221783243688c9cb2bf96ecd137ff339d8bf`（origin 与 backup 均已核一致） |
| 产品仓库 | `~/source/pCryoxy`，HEAD `2efc399`（agent/antigravity/pc18b-fix1） |
| 独立性 | 本机 workbuddy 未参与 06 实施；父 `e99b8cd` 作者为 `zhn-copilot <copilot@zhn-tbxg2iah-win>`，候选实施者为 codex@hzh-mac-b，均非本终端 |

## 三、缺口证据（逐项）

### 1. 离线包不存在

`06-PC-14a-ready-933845a.bundle` 在本机全路径搜索**零命中**：

- `~/source/pCryoxy`、`~/source/pCryoxy.wt/*`（含 `workbuddy-pc14a-ready` 工作树）
- `~/.agent-shared`、`~/.agent-docs`、`~/.agent-tools`、`~/.agent-shared/tmp/*`
- `~/Desktop`、`~/Downloads`、`~/Documents`、`~/WPS Cloud*`、`~/WPSDrive`、`~/gDriver`、`~/NAS-Backup`
- `C:\tmp`、`C:\` 根级、`%LOCALAPPDATA%\Temp`
- 网络挂载 `Y:`、`Z:`（`\\10.113.125.239`），Google Drive 视图 `G:\我的云端硬盘\agent-workspace\cloud-inbox\`（两批次仅 `.md`/`.gdoc`，无包）

期望值 `b4eb5bbe5019e768c2998161afb0fdb727254ab66b8262d6bd48425b1bb5a7b0` **无文件可核**，`git bundle verify` 与 `git bundle list-heads` 均无从执行。

### 2. 产品远端未推候选分支

| 远端 | `refs/heads/agent/workbuddy/pc14a-ready` | `agent/codex/pc14a-ready` |
|---|---|---|
| Gitee origin | `e99b8cde62275f71e94ffd903afedc6f2f80c05c` | 不存在 |
| GitHub backup | `e99b8cde62275f71e94ffd903afedc6f2f80c05c` | 不存在 |

两端 `ls-remote` 全量 49 条 refs 中 `933845a` 前缀**零匹配**。与 G 节第 18 行「两端仍只有原 WorkBuddy 候选 e99b8cd」「未推产品分支」一致，故第 1 条的「已授权产品远端交付」替代路径同样不成立。

### 3. 对象库不含候选与候选树

| 对象 | 结果 |
|---|---|
| 提交 `933845a70d7508533ddc39015fc536854b127bef` | `fatal: could not get object info` |
| 树 `f38d9badce23e247a4b28d3f4e68d07191905951` | 同上，不存在 |
| 父提交 `e99b8cde62275f71e94ffd903afedc6f2f80c05c` | 存在（commit） |
| 父树 `47505c0945df5cdffed345cfea4fc4efc6cdb6cf` | 存在（tree） |
| 全对象库 `--batch-all-objects` 前缀 `933845a` | 0 匹配（489 个提交全扫） |

只有父版可核，**无法凭父版推断候选内容**，按「未取得确切候选前不得以 e99b8cd 代测」停止。

## 四、父版基线（仅登记，不作为候选结论）

| 项 | 值 |
|---|---|
| 父提交 | `e99b8cde62275f71e94ffd903afedc6f2f80c05c` |
| 父树 | `47505c0945df5cdffed345cfea4fc4efc6cdb6cf` |
| 父的父 | `d352ca21415422e0b6be6e140b9e6acd028a4e4c` |
| 父版 `crates/runtime-host/src/relay.rs` | 3049 行，Git 原始字节 SHA-256 `83993c3ed6cc89d1ed88f2d46160b2aa7935cfa1e02c57687634fa5a2c7b1218` |
| 主干 `d352ca2` 版 relay.rs | SHA-256 `eedb9f8768449eda41c0544128df5810a6e1a7c26e23e505d73a772e6cb4d09a` |

G 节登记的候选侧文件摘要 `367da1e19f845fca4fc30bc720ff65e0550d151fe16f3e40c377fb69b29b4a2a`（+405/−357）**本次不可核**，因对象缺失。

## 五、命令执行台账

| # | 命令 | 状态 | 退出码 |
|---|---|---|---|
| 1 | `cargo fmt -p runtime-host -- --check` | 未执行（无候选） | — |
| 2 | `cargo test --locked --offline -p runtime-host --lib relay` | 未执行 | — |
| 3 | `cargo test --locked --offline -p runtime-host` | 未执行 | — |
| 4 | `cargo clippy --locked --offline -p runtime-host --all-targets --all-features --no-deps -- -D warnings` | 未执行 | — |
| 5 | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange d352ca2..933845a` | 未执行 | — |

**六例（ordinary_sync / closed_backlog / failed_verification / close_cancels / close_interrupts / drain_deadline）无观察值**：内外端口、上游请求标识与次数、排队连接 EOF 或重置、回滚与拒绝、长连接退出、未完成任务保留均未采。

## 六、失败、忽略与偏差

- **失败项**：无（未进入执行阶段，不构成测试失败）。
- **忽略项**：无。
- **偏差**：无。未安装任何依赖、未创建 worktree、未改分支、未动系统代理或全局设置、未合入/结卡/部署/代签。
- **环境就绪度（供下次直接开跑）**：工具链 1.100.0 三组件齐备；本树 `node_modules/.bin/pnpm.cmd`、`node_modules/typescript/package.json`、`vite` 均在位，`check-all.ps1` 前端依赖前置校验**可通过**（与 G 在 Mac 侧「缺本树前端依赖退 1」不同）；`gitleaks` 在 `~/.agent-tools/bin/gitleaks` 可用；`flock` 不可用，Git 写锁走 `~/.agent-tools/run/git.lock` 文件锁。

## 七、解缺口所需

以下任一即可，**请所有者明确指定**：

1. 把 `06-PC-14a-ready-933845a.bundle` 落到本机任一可读路径（建议 `~/.agent-shared/tmp/workbuddy/pc14a-win-verify/`），并告知路径；
2. 或授权 Mac 侧把 `agent/codex/pc14a-ready` 推到产品双远端之一，本机 `git fetch` 后按同一 SHA 与树核验。

取得后仍按原顺序：文件 SHA-256 核 `b4eb5bb…` → `bundle verify` → `list-heads` 确认唯一 `refs/heads/agent/codex/pc14a-ready` → 在仅含父版历史的独立干净环境 `unbundle` 导入对象（**不覆盖任何本地分支**）→ 核候选/父/树与 relay.rs 摘要 → 五条命令 → 六例分列。

## 八、边界

未接管实施、未改候选、未动真实代理或全局设置、未合入、未结卡、未部署、未代签。原卡维持 doing。本次不构成任何平台门禁结论。
