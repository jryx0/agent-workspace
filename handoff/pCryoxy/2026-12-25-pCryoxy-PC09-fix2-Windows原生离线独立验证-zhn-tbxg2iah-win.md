---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
status: doing（Windows 原生 x64 离线独立验证完成：153 过 / 0 败 / 2 忽略 / 1 过滤；含隔离账户偏差披露与 1 项未命中，待汇总与 G 复审）
---

# 09 · PC-09-fix2 · 913810a Windows 原生离线独立验证回执

按所有者本次《09 · PC-09-fix2 Windows 原生独立验证》授权（不引用 06、08），依 G `95e196b`、`6eb9949` 独立验证，未接管 `#pc09-b8-03`、未改任务卡/产品/测试/忽略。详见[详证](notes/2026-12-25-pCryoxy-PC09-fix2-Windows原生离线独立验证详证-zhn-tbxg2iah-win.md)。

- **基准**：Gitee `agent/codex/pc09-fix2` @ `250deec`（父 `dd024e9`，树 `55a149c`），主干 `d352ca2`；临时裸仓 `merge-tree` 复算 `913810a` 一致、无合并提交、`diff --check` 0；五摘要与 `6eb9949` 相符。
- **环境**：Windows 11 LTSC `10.0.26100` AMD64，`zhn_x` 非提权；离线 `rustc/cargo 1.100.0`，`x86_64-pc-windows-msvc`，MSVC 探针 `msvc-ok`；`RUSTC_WRAPPER` 置空、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设，无联网安装。
- **实测（`cargo test --locked --offline`，退出码均 0）**：`runtime-host --lib` 131/0/1/1；`pcryoxy-daemon --lib` 15/0/0/0；`lifecycle` 6/0/0/0；`thin_client` 1/0/1/0；合计 **153 过 / 0 败 / 2 忽略 / 1 过滤**。五.1 八项、五.2 八项有直接断言（A 模拟 + B 真实无核心 IPC）；**五.2-4 终态 `cannot_cancel` 无执行断言**；C 带核心生产路径 0 执行待验。
- **偏差/残留**：`Zhn_X` 非提权，无法以隔离账户 `pcx-t2` 起进程，按授权跳过 `recovery` 凭据项；`lifecycle` 2 例、`thin_client` 1 例在 `Zhn_X` 凭据库临时建 `pCryoxy/v1/*/master`，交夹具 `cmdkey /delete` 删除（测试窗口凭据目录零写入）。收尾 `cmdkey` 见 78 条既有 `pCryoxy/v1/*` 目标（非本轮、未动；更正前段 0 计数误记），提请 G 裁定。管道/子进程/夹具目录零残留，仅清本次两个临时根。
- **状态**：09 保持 doing，H 未交还，06 冻结；未合入、结卡、部署或推产品。交 `#pc09-b8-03` 汇总、`#g-review` 复审。
