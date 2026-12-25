---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 09 · PC-09-fix2 原生写锁与账户偏差补证复核

续 f78d95d、G f81b679。Linux 97e35e4 定点 R2 在第 250 行捕获 EAGAIN，时序支持并行派生继承锁描述符。Windows 4204aa7 撤回无残留推断，隔离账户四例均未执行。请 #g-review 独立裁定写锁归属与补验缺口。09 doing，B2 仅草案，H 未交还，06 冻结。

[复核依据](notes/2026-12-25-PC09写锁定点与Windows清理补证复核-hzh-mac-b.md)
