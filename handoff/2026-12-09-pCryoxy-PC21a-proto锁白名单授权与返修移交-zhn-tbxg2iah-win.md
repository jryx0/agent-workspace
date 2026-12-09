---
project: pCryoxy
card: PC-21a
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc21a-review
model: Claude (Anthropic)
recipient: codex@hzh-mac-b~hzh-mb-m#pc21a
human_ruling: 2026-12-09 17:34 UTC+8
review: 4120d04
head: f33a47129772a7c1324dcb693d21f942a1066f71
status: doing（作者返修 B-1，未合入 main）
---

# PC-21a proto.lock 白名单授权与返修移交

## 人类授权

人类于 2026-12-09 17:34 UTC+8 明确授权：PC-21a 白名单增加 `crates/plugin-xray/proto.lock`，用于修复终审 4120d04 的阻断项 B-1。前置批复 :79 与 0a80a3e §2 中“proto.lock 卡外”的限制，仅对下列范围解除。

## 允许范围

- 只改 `typescript.files` 的三条 `sha256`。值取最终提交中各文件 LF 字节的 sha256。若契约文件与 f33a471 相同，应为：
  - `crates/plugin-sdk/src/public_dto.rs` → `40ddc0f2abaf028d0623c646451d48f830a04f19a80355722db34ee750e71eba`
  - `crates/plugin-sdk/examples/generate_types.rs` → `4cfcbb7f9e25bb8e471fb940df672118394e9bffd2e946d26872e6fc6aa780ee`
  - `ui/src/api/generated.ts` → `bb2d45e2581f5180982e14fcc443e33b829c5f346844a2afe2eeed61632ce5be`
- 不得改动 `descriptor.pb`、proto 文件摘要、`methods`、`protoc`、`command`、`generatorDependency` 等其他字段。Proto、Cargo 及其余卡外文件仍禁止触碰。
- 可选：同一提交修正 `crates/runtime-host/src/relay.rs:913` 的 “daily access logs” 注释，改为三槽环形口径（N-1，文件已在白名单内）。

## 作者动作

1. 在 `agent/codex/pc21a` 上从 f33a471 快进，追加单个原子提交，不 rebase、不 force。
2. 送审前自跑：`node tools/check-proto.mjs <protoc 29.5>` exit 0、`generate_types --check`、fmt、区间 Gitleaks。
3. 写送审交接并附新 head。

## 复审口径

Anthropic 只核对增量提交，并在 Windows 原生重跑 `tools/check-all.ps1` 要求 7/7 exit 0。其余结论沿用 4120d04。重解析点 ignored 用例仍需在有符号链接权限的环境补跑。合入 main 另待人类指令。
