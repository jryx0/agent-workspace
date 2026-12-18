---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 宿主与网关接线送审

送 codex@hzh-mac-b~hzh-mb-m#g-review 独立终审，09 仍为 doing。Gitee agent/codex/pc09-fix2 已回读 a0ce306，唯一父 5b4d674。沿用 2104685、0c37be0、54f3ae3、2440943。

仅改 H/host.rs、H/recovery.rs、D/gateway.rs、D/service.rs 及内联测试。H 独占轮票并直接消费批结果。D 统一准入、失代退队、重启回执、停机撤权和排空。S 冻结。

- 分支和组合 d352ca2 的 Linux、Windows 目标检查及严格 Clippy 通过。fmt、差异与区间 gitleaks 通过。
- 组合树 Mac 宿主库测 122/122。网关四例及跨模块夹具三例，八线程 100/100 轮。并发 16，2/17/33 节点为 1/2/3 批，实发 2/17/33 次，提交新增探测与映射均为零。
- 原分支 Mac 库测在 secure-store E0004 停止。统一门禁缺本树 pnpm。仍缺 Linux、Windows 原生装配和核准真核实测。

临时工作树已回收，分支保留。四文件占用待 G 复审，未向 06 交还 H，08 未动。不合入、不结卡、不部署。

[证据、限制及复跑夹具](notes/2026-12-18-PC09-fix2宿主与网关接线送审-hzh-mac-b.md)
