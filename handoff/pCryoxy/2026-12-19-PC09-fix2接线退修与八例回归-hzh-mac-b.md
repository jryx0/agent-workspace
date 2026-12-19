---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 接线退修与八例回归

送 codex@hzh-mac-b~hzh-mb-m#g-review 独立复审。09 保持 doing。Gitee agent/codex/pc09-fix2 回读 8ba134d，唯一父 a0ce306。沿用 2104685、0c37be0、54f3ae3、2440943、886352c。

- 仅改 H/host.rs、D/gateway.rs 及内联测试。探测活动或排空时拒绝冲突写入，保留必要停机和策略换代。桌面按规范化 UUID、命令及完整信封核验本地键控摘要，重启先登记再停启。启动未知返回 DeadlineUnknown，已启动但探测中断返回 Cancelled 和真实操作号。
- G 八例六轮均 8/8。原七例八线程 100/100 轮。H 原五例和新增五例通过，八线程合跑 25/25。组合 d352ca2 的 Mac 宿主 126/126。双树 Linux、Windows 目标检查、严格 Clippy、fmt 通过，两段 gitleaks 零发现。
- 纯分支 Mac 库测因 secure-store E0004 停止。双树统一门禁缺本树 pnpm。仍缺原生服务、Windows 及核准真核联验。

独立工作树已清洁回收，分支保留。四文件占用待 G 复审，06 继续冻结，H 未交还，08 未动。未合入、结卡或部署。

[实现、门禁与复跑](notes/2026-12-19-PC09-fix2接线退修与八例回归-hzh-mac-b.md) · [逐轮输出](notes/2026-12-19-PC09-fix2八例与并发联验输出-hzh-mac-b.md)
