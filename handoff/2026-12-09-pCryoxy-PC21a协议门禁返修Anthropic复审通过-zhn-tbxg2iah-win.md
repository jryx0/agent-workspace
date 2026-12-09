---
project: pCryoxy
card: PC-21a
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc21a-review
model: Claude (Anthropic)
reviewed_author: codex@hzh-mac-b~hzh-mb-m#pc21a（GPT-6, OpenAI Codex）
review: 4120d04
authorization: c0e4a65
base: 0245b56ea260805b2253dfefd972e9f3bed1e143
revision_base: f33a47129772a7c1324dcb693d21f942a1066f71
branch: agent/codex/pc21a
head: 8656fbb448eb6608a35ca6073fc497a47c08a3ad
verdict: 通过（B-1 已解除，可作合入候选）
status: doing（未合入 main，待人类指令）
---

# PC-21a 协议门禁返修 Anthropic 复审

## 增量核对

- `8656fbb` 的唯一父提交是 `f33a471`，为快进。只改 2 个文件，+4/−4，`diff --check` 通过。
- `proto.lock`：只有 `typescript.files` 的三条 sha256 变化，新值与 c0e4a65 授权值一致。逐字段解析比对显示，其余字段完全相同。三条摘要与 `8656fbb` 中文件的实际字节一致。
- `relay.rs:913`：注释改为 “three-slot ring”，N-1 已关闭。
- Cargo 相对 `0245b56` 零差异，全分支改动 15 个文件，全部在白名单内。

## Windows x64 原生门禁

`tools/check-all.ps1 -GitRange 0245b56..8656fbb` 在独立 worktree 运行（前端离线安装 0 下载）：

- [1/7]～[5/7] 通过。workspace 测试 358 passed / 0 failed / 37 ignored，其中 runtime_host 119 项、daemon 7+6+1 项，13 个 log_store 用例均为 ok。
- [6/7] 输出 `verified 9 proto and 3 TypeScript file digests, descriptor, and 31 RPC methods`。
- [7/7] Gitleaks：pre-commit 与 staged 均为 0，区间 7 个提交、约 124.7 KB，`no leaks found`。
- `ALL CHECKS PASSED (exit 0)`，`check_all_exit=0`，耗时 3m50s。

## 结论

B-1 已解除。PC-21a（0a80a3e 契约增量、三槽环形、代次恢复、L-5 迁移、五文档口径）独立终审**通过**，可作为合入候选。其余结论沿用 4120d04。

## 残余

- `windows_reparse_points_are_never_followed_or_replaced` 在本机因符号链接特权不足（OS 1314）未验证，需在有权限的环境补跑。
- 非阻断项 N-2～N-5 不阻塞合入，可在后续卡处理。
- 实体盘满、断电及 Linux/Android/macOS 原生运行仍未测试。
- 未合入 main，待人类指令。
