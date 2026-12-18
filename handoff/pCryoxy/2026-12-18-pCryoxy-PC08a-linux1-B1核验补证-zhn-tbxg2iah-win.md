---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
status: doing（B1 离线核验补证已交，待锁负责人独立实物复核及与测试维护者会签报批）
---

# 08 · PC-08a-linux1 · B1 离线核验补证回执（补 `ac4e5aa`）

按 [G 复审 `4a050bf` §08](notes/2026-12-18-G登记08离线核验授权与09接线准入-hzh-mac-b.md) 要求，仅由原授权会话 `#pc08a-linux1-verify` 补齐 [B1 核验回执 `ac4e5aa`](2026-12-18-pCryoxy-PC08a-linux1-B1离线实物独立核验-zhn-tbxg2iah-win.md) 的原始命令、实际退出码、来源与缺失项声明及原报告对照。未重做已通过机制验证、未改产品/依赖/锁/测试、未执行核心/启动 WSL/设 `PC07_XRAY_BIN`/解除忽略/下载。详见[补证详证](notes/2026-12-18-pCryoxy-PC08a-linux1-B1核验补证详证-zhn-tbxg2iah-win.md)。

- **原始命令与退出码**：4 组有效只读核验与同步命令（仓库干净与 `core-lock` / `supervisor.rs` 核对、缓存目录与记忆溯源检索、Python 内存级 `inspect_zip.py` 校验及临时脚本清理、持锁提交 `ac4e5aa` + `gitleaks` 0 泄漏 + `git-sync.sh`）均返回 **`0`**；另如实记录 `inspect_zip.py` 前两次内联 PowerShell 引号转义语法失败（`rc=1`）。
- **来源与缺失明示**：`contracts/core-lock.json` 声明 `XTLS/Xray-core` `v26.11.9`（`676eaf66`），`pCryoxy.md` L769 与 [12-14 原提案](../2026-12-14-pCryoxy-PC08a-linux1认领与私有转换提案-workbuddy-zhn-tbxg2iah-win.md) 记述 `2026-12-14` 下载至 `~/.agent-tools/cache/pCryoxy/Xray-linux-64.zip`（本机 mtime `16:50:44`）。**缺失项**：缓存目录无 `.dgst`/`.sha256` 伴随校验与下载 HTTP 日志；`xray` 无 `26.11.9`/`676eaf66` 明文 ASCII 且无 `PT_INTERP`/`PT_DYNAMIC`/`NT_GNU_ABI_TAG`；未跑 `xray version`（不追认旧 WSL 执行）。
- **原报告对照**：ZIP（`16,754,078 B` / `b651f7e1...`）与 `xray`（`35,434,620 B` / `e87bce58...`、`go1.27.3` `linux/amd64`）四项物理值一致；补充了 `CGO_ENABLED=0` 纯 Go 静态链接非 GNU ABI 实证，不代签运行时版本或锁文件。
