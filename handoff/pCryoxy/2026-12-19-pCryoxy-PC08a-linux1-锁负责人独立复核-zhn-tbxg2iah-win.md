---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-lock-review
model: Gemini 4 Neon (Medium)
status: doing（锁负责人独立实物复核签署完成，待测试维护者会签与所有者另批写权）
---

# 08 · PC-08a-linux1 · B1 锁负责人独立复核回执

按所有者 `2026-12-19 08:45 UTC+8` 指定担任**锁负责人**并授权（「同意」），`#pc08a-lock-review` 在 `zhn-tbxg2iah-win` 离线只读复核 `Xray-linux-64.zip` 与包内 `xray`（不兼任测试维护者；原 `#pc08a-linux1` 与 `#pc08a-linux1-verify` 不变）。未下载、未解包、未执行核心、未改产品/锁/测试、未设 `PC07_XRAY_BIN` 或解除忽略。详证：[锁负责人独立复核详证](notes/2026-12-19-pCryoxy-PC08a-linux1-锁负责人独立复核详证-zhn-tbxg2iah-win.md)。

## 独立复核结论

- **Git 基线**：三端 `agent/antigravity/pc08a-linux1`=`c7e39d19`，`origin/main`=`d352ca21`；`contracts/core-lock.json` 同 blob `f8349df3`（SHA-256 `ce035473...`）。
- **原包**：`Xray-linux-64.zip` 双通道 `16,754,078` B、SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`，`testzip()==None`，5 成员无重名/软链/穿越，匹配 `core-lock.json`。
- **唯一可执行 `xray`**：唯一 ELF（`0o100755`），双通道 **`35,434,620` B**、SHA-256 **`e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`**；ELF64 LE `ET_EXEC` `x86_64`，无 `PT_INTERP`/`PT_DYNAMIC`/`.note.ABI-tag`；`.go.buildinfo` 证 `go1.27.3`、`CGO_ENABLED=0`、`linux/amd64`。
- **缺失**：无 `.dgst`/下载日志及 `26.11.9`/`676eaf66` 明文；保留 `abi: "unknown"`，不追认旧 WSL。

## 签署意见与后续门禁

1. **锁负责人同意拟落锁（待批写权）**：仅在 `contracts/core-lock.json` `linux/x86_64` 增补 `executable`（`xray`、`35434620`、`e87bce58...6a66d`），保留 `abi: "unknown"`。
2. **待测试维护者会签**：`core_version/tests.rs` L589–601 最小调整（保留无钉负例与 `abi=unknown` 拒绝，生产校验不变），会签后报所有者批写权。
