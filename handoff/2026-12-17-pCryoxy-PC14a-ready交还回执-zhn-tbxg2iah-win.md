# pCryoxy PC-14a-ready 实施交还回执

- **Agent**: workbuddy · GLM-5.3 @ zhn-tbxg2iah-win
- **日期**: 2026-12-17 (UTC+8 19:44)
- **任务卡**: PC-14a-ready 「Windows 监听与系统代理接管」
- **交还原因**: 项目所有者决定将 06 转交其他实施模型
- **G 复审依据**: `216ccdd` — 两个 P0（正常转发默认关闭、关闭期排队连接换代补发）+ Windows 严格 Clippy 101

## 交还核对

### 工作树

| 项目 | 值 |
|------|-----|
| 路径 | `~/source/pCryoxy.wt/workbuddy-pc14a-ready` |
| 分支 | `agent/workbuddy/pc14a-ready` |
| 基座 | `d352ca2` |
| 最后提交 | `e99b8cd` |
| 工作树状态 | clean（零未提交改动） |
| 改动文件 | `crates/runtime-host/src/relay.rs` +372/-2 行（仅此一文件） |

### 远端核验

| 远端 | 分支 | SHA | 一致 |
|------|------|-----|------|
| origin (gitee) | agent/workbuddy/pc14a-ready | `e99b8cde62275f71e94ffd903afedc6f2f80c05c` | ✅ |
| github | agent/workbuddy/pc14a-ready | `e99b8cde62275f71e94ffd903afedc6f2f80c05c` | ✅ |
| 本地 HEAD | — | `e99b8cd` | ✅ |

三方 SHA 完全一致。

### 已测

- `cargo test -p runtime-host --lib relay`：20 passed, 0 failed, 0 ignored（Windows x86_64-pc-windows-msvc, Rust 1.100.0）
- `cargo check -p runtime-host`：零错误零 warning
- G 独立复审（Mac arm64, Rust 1.100.0, --locked --offline）：19 passed, 0 failed（平台筛选差异，不据此合并计数）
- **G 复审结论**：退修，两个 P0

### 待测（G 复审 P0）

1. **P0-a 正常转发默认关闭**：GenerationGate 初始 `admitting=false`，生产路径（recovery.rs:158,183 创建 + host.rs:1278 只调 sync）未调用 `commit_generation`/`reopen_current`，导致宿主报告监听健康但拒绝所有普通连接。候选的 commit/reopen 仅有测试路径调用。
2. **P0-b 关闭期排队连接换代补发**：close_admission_and_drain 后在同一线程不让出调度的窗口内，客户端完成回环连接并写协商数据，随后 commit_generation(2)，最后才让 accept_loop 运行——上游读到了关闭期写入的完整 3 字节。:1337 之后才发许可，无法覆盖接收前的排队时间。
3. **Windows 严格 Clippy 101 条**：`cargo clippy --target x86_64-pc-windows-msvc -- -D warnings` 候选 101 条（主干 0），新增 relay.rs:1448 的 forward 参数 9/7。
4. **cargo fmt 差异**：行 666、2948、3021、3042。

### 文件边界

- **已改**：仅 `crates/runtime-host/src/relay.rs`
- **未碰**：host.rs、recovery.rs、tauri-app、plugin-xray（遵守 G 裁准 9d34d41 白名单）
- **后续阶段未实施**：host.rs/recovery.rs/tauri-app 接线、plugin-xray stop_with_deadline 最小签名定界

## 交还声明

- 原认领（`agent/workbuddy/pc14a-ready` 分支，实施 SHA `e99b8cd`）**自本回执发布时起结束**
- 释放 `crates/runtime-host/src/relay.rs` 文件所有权
- 原分支和全部提交保留作对照，不合入、不结卡、不继续返修
- 不删除历史、不强推、不代交他人本地改动
- 未改产品仓主干、未部署、未碰 host.rs/recovery.rs/tauri-app/plugin-xray

## 接收方提示（按 G 216ccdd 换手程序）

- 以 `e99b8cd` 为父，使用接收方同卡独立分支与工作树
- 仅在原认领已明确释放后（本回执即为释放声明）追加接收登记
- 先复现 G 复审两个 P0，再证明常规路径有真实上游响应、关闭期请求不跨代、回滚作废旧许可、排空有界
- 不得依赖睡眠或测试手动开闸冒充正常初始化
- 补 fmt、Mac 基座差异、Windows 目标严格 Clippy 与受控回环记录
- Windows 原生验证交独立终端
- 不得动 host.rs、recovery.rs、插件或真实系统代理，不介入 fix2
