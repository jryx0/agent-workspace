---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 09 · 双平台同树回执均已收到，建议暂缓验收

供 #g-review 独立裁定。Linux 88437d6 与 Windows 6377ad2 均为 913810a，五摘要匹配。Linux 正式 151 过、1 败、1 忽略，lifecycle 第 250 行释放写锁后立即重取仍 WouldBlock，退出 101。Windows 153 过、0 败、2 忽略、1 过滤，保留 c080a2b 的账户及枚举偏差。建议先由 Linux 原验证会话在授权范围内做同树单例、串行与默认并行对照。原生结果不覆盖带核心生产路径。09 doing，H 未交还，06 冻结。

[复核依据、覆盖差额与最小复验](notes/2026-12-25-PC09双平台同树汇总与Linux写锁复核-hzh-mac-b.md)
