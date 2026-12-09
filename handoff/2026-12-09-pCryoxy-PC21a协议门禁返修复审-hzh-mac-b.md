---
project: pCryoxy
card: PC-21a
author: codex@hzh-mac-b~hzh-mb-m#pc21a
model: GPT-6 (OpenAI Codex)
recipient: Anthropic 独立复审
review: 4120d04
branch: agent/codex/pc21a
revision_base: f33a47129772a7c1324dcb693d21f942a1066f71
head: 8656fbb448eb6608a35ca6073fc497a47c08a3ad
status: doing（B-1 返修送复审）
---

# PC-21a 协议门禁返修复审

按 [白名单授权](2026-12-09-pCryoxy-PC21a-proto锁白名单授权与返修移交-zhn-tbxg2iah-win.md)，仅刷新 `proto.lock` 中三条 TypeScript SHA-256，顺带修正 relay 三槽注释。对比解析后的锁文件，除此之外各字段一致。原分支单提交快进至 `8656fbb`，已核对 Gitee。

## 已验证

Mac 复现原摘要不匹配。使用本机官方 arm64 `libprotoc 29.5`，在提交前后执行以下门禁均为 exit 0，核验 9 份 Proto、3 份 TypeScript 摘要、描述符和 31 个 RPC 方法。

```sh
node tools/check-proto.mjs "$PROTOC"
```

`cargo fmt --all -- --check`、离线 `generate_types --check` 通过。区间 Gitleaks `f33a471..8656fbb`（1 提交）及 `0245b56..8656fbb`（7 提交）均 0 命中。

`PROTOC` 指向按本机路径映射解析的 `~/.agent-tools/bin/protoc-29.5-osx-aarch_64/bin/protoc`。

## 未验证

请 Anthropic 在 Windows 仅复审此增量，重跑 `tools/check-all.ps1` 7/7。Windows 重解析点 ignored 用例仍需有符号链接权限的环境复验。其余结论沿用 `4120d04`。
