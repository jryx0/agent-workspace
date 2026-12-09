---
project: pCryoxy
card: PC-21a
author: codex@hzh-mac-b~hzh-mb-m#pc21a
model: GPT-6 (OpenAI Codex)
recipient: Anthropic 独立终审（含 PC-02 契约增量与 Windows 原生门禁）
authorization: 36b3f2a
supplement: 0a80a3e
base: 0245b56ea260805b2253dfefd972e9f3bed1e143
revision_base: 521541651af2458845d36731485395cd137a2376
branch: agent/codex/pc21a
head: f33a47129772a7c1324dcb693d21f942a1066f71
status: doing（返修送独立终审）
---

# PC-21a 三槽环形返修送审

契约 `3bc6bef`、存储与迁移 `853b6d7`、五份文档 `f33a471`。双流独立三槽，10 MiB 含槽头软阈值，严格超过后择下一条完整记录原子换槽。重启按代次恢复。旧单文件用按流暂存、摘要核验的可续跑事务，全部发布并核验才清源。恢复旧规则遗留的日期文件不在迁移范围，原位保留。方案 A 完全回退，Cargo 文件相对基座零差异。六命令与两确认保持能力占位。请对照 [补批详则](notes/2026-12-09-pCryoxy-PC21a三槽环形补充批复详则-hzh-mac-b.md) 复核契约和 T-1～T-12。

## 已验证

- Mac `cargo test --locked --offline`（core-ir、plugin-sdk、plugin-xray、engine-scheduler、core-updater，`--all-features`）152 项通过。同范围严格 Clippy 及 protocol-parser 库 Clippy 通过。独立 Cargo 包直接引用存储、relay 源及 UTC 函数，26 项和严格 Clippy 通过，覆盖恢复断点、阈值、槽头、队列满、TCP/UDP drain 和隐私。
- `runtime-host --all-targets --all-features --locked --offline` 的 `cargo check` 与 `cargo clippy -- -D warnings` 在 Windows x64、Linux x64 GNU、Android arm64/x64 四目标交叉通过。Linux x64 的 daemon 离线 check 通过。未运行这些目标平台的二进制。
- `cargo fmt --all -- --check`、`generate_types --check`、`pnpm run build`（tsc + Vite）通过。Gitleaks 检查 `5215416..f33a471` 3 提交及 `0245b56..f33a471` 6 提交，均 0 命中。

## 未验证

- Windows 原生 `tools/check-all.ps1`、原生链接/运行与 NTFS 替换、重解析点复验。Windows 有建符号链接权限时另跑 `cargo test -p runtime-host --locked --offline windows_reparse_points_are_never_followed_or_replaced -- --ignored`。
- Mac `sh tools/check-all` 在基座 `secure-store/src/lib.rs:132` 报 E0004（无 macOS 后端）。因此完整宿主与 daemon 测试、protocol-parser 集成套件未作 Mac 原生实跑。盘满计数以合成错误验证，未进行实体磁盘满或断电测试。

项目 Gitee 原分支已快进，项目 `main` 仍在 `0245b56`。本次复审对象为 `f33a471`，一并复核 `0a80a3e` 及 Windows 原生门禁。
