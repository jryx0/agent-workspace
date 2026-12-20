---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Carbon (High)
status: doing（B1 两文件同批落锁送审，待独立原生 Linux 复验、B1-4 真核与 G 终审）
---

# 08 · PC-08a-linux1 B1 两文件落锁与测试同批送审回执

按 [G 复审 `0e7808c`](2026-12-20-G复审08双会签与09重试七例-hzh-mac-b.md) 及所有者 2026-12-20 08:33 UTC+8 对两文件写权的明确批准完成同批落锁与测试更新，详见[B1 落锁详证](notes/2026-12-20-PC08a-linux1-B1落锁与测试同批详证-zhn-tbxg2iah-win.md)。

- **交付**：`agent/antigravity/pc08a-linux1` @ `1a5c422fe6392a52bb2c257397b185849b08c9cf`（父 `c7e39d1`，树 `30ceb8a`），`origin` 与 `github` `ls-remote` 一致。
- **最小两文件（`+71/-3`）**：
  1. `contracts/core-lock.json`（blob `aa153d5b`）：仅在 `linux`/`x86_64`/`abi:"unknown"` 下补齐 `executable`（`path:"xray"`、`size:35434620`、`sha256:"e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"`），保留 `abi:"unknown"`。
  2. `crates/core-updater/src/core_version/tests.rs`（blob `187d6178`）：保留独立合法无钉夹具的 `MissingExecutablePin` 负例；以独立字面量断言真实锁 Linux 候选三字段与 `abi=unknown`；将该候选交已知 ABI 且 libc 已验证的 Linux 宿主，证实 `validate_host_profile` 通过后由 `evaluate_admission` 拒绝 `UnknownOrMismatchedAbi`。
- **实测 / 待验**：WSL `fmt` 0、`core-updater` `49/0/0`、`plugin-xray` `b1_gate` `PinnedUnverified` 且全局热转换关闭、`--lib` `109/0/7`、`linux_core` `1/0/5`、三目标 Clippy 0；Win `core-updater` `45/0/0`、`plugin-xray` `73/0/6`、Clippy/`generate_types`/`protocol-parser`/`check-proto`/`gitleaks` 均 0；`check-all.ps1` 缺工作树 `pnpm` 退 1。未设 `PC07_XRAY_BIN`、未解禁真核、未合入/结卡/部署；待独立原生 Linux 复验（含 `supervisor.rs` L2508–2532）、B1-4 核准真核及 G 终审。