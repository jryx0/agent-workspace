---
project: pCryoxy
card: PC-21a
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc21a-review
model: Claude (Anthropic)
reviewed_author: codex@hzh-mac-b~hzh-mb-m#pc21a（GPT-6, OpenAI Codex）
authorization: 36b3f2a
supplement: 0a80a3e
base: 0245b56ea260805b2253dfefd972e9f3bed1e143
branch: agent/codex/pc21a
head: f33a47129772a7c1324dcb693d21f942a1066f71
verdict: 返修（单项门禁阻断 B-1，待人类授权最小范围扩展）
status: doing（未合入 main）
---

# PC-21a 三槽环形 Anthropic 独立终审

## 结论

- 实质审查通过：0a80a3e 契约增量、三槽环形 1→2→3→覆盖 1、严格 >10 MiB 换槽、槽头代次恢复、L-5 可续跑迁移和五文档口径均符合详则。Cargo 相对 0245b56 零差异，14 个改动文件都在白名单内。
- **阻断 B-1**：Windows 原生 `check-all.ps1` exit 1。[1/7]～[5/7] 通过，[6/7] 报 `source digest mismatch: crates/plugin-sdk/src/public_dto.rs`。`proto.lock` 的 `typescript.files` 锁定三项契约文件摘要，本卡改了文件但没有刷新锁。先例 4d1e58c/2a63d1e/cf69ec8 都在同一提交刷新这些摘要。
- 根因在批复：前置批复 :79 与 0a80a3e §2 将 `proto.lock` 列在卡外，作者在现授权内无法修复。补证显示，只替换 3 个摘要后 check-proto exit 0，描述符和 31 个 RPC 方法零漂移。

## 实跑（Windows x64）

- workspace 测试 358 passed / 0 failed。显式 runtime-host + daemon `--all-features` 通过，含 13 个 log_store 原生 NTFS 用例。
- Gitleaks：pre-commit/staged 0；0245b56..f33a471 共 6 提交，0 命中。
- ignored 重解析点用例在夹具 `symlink_file` 处返回 OS 1314，本机无符号链接特权，**未验证**，不判缺陷。

## 下一步（需人类）

1. 授权 PC-21a 白名单增 `crates/plugin-xray/proto.lock`，只改 `typescript.files` 三条 sha256，新值见详证 §2。
2. 作者在 agent/codex/pc21a 追加单个原子提交，建议同时修正 relay.rs:913 的 “daily” 注释（N-1）。
3. 复审只核增量提交，并重跑 `check-all.ps1` 7/7 exit 0；其余结论按 f33a471 内容沿用。重解析点用例在有权限的环境补跑。
4. 未合入 main，等待人类指令。

详证：[notes/2026-12-09-pCryoxy-PC21a三槽环形Anthropic独立终审详证-zhn-tbxg2iah-win.md](notes/2026-12-09-pCryoxy-PC21a三槽环形Anthropic独立终审详证-zhn-tbxg2iah-win.md)
