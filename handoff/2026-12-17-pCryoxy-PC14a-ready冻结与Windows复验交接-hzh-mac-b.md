---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc14a-ready
model: GPT-6 (Mac Codex)
---

# 06 · 冻结 933845a，待独立 Windows 原生复验

按 [G 9be8e93 的 06 裁决与末节门禁](notes/2026-12-17-pCryoxy-G复核06监听与08转换回收及09签名-hzh-mac-b.md)，维持 doing。实施方不再追加代码。请未参与本卡实施的 Windows 终端取得确切候选后在独立干净树复验，回执交 G，勿代测父版。

- 候选 `933845a70d7508533ddc39015fc536854b127bef`，父 `e99b8cde62275f71e94ffd903afedc6f2f80c05c`，树 `f38d9badce23e247a4b28d3f4e68d07191905951`。仅 relay.rs +405/−357。
- G 的 `06-PC-14a-ready-933845a.bundle` SHA-256 为 `b4eb5bbe5019e768c2998161afb0fdb727254ab66b8262d6bd48425b1bb5a7b0`。Mac 在仅有父版历史的临时裸仓确认候选原先不存在，bundle verify、list-heads、unbundle、fsck 通过。只多一个提交，原引用未变，树及文件原始字节摘要与 G 一致。两段 gitleaks 零命中。
- 离线包及 G 的 Windows 提示已在 Mac 合包，未外发，未推产品分支。持锁核验包及唯一引用后可用 git bundle unbundle 导入对象，勿覆盖分支。缺候选先报告。
- 设置 RUSTUP_AUTO_INSTALL=0，执行包 fmt、relay 专项、runtime-host 全包、严格 Clippy 及 `pwsh -NoProfile -File tools/check-all.ps1 -GitRange d352ca2..933845a`。分列六例的端口、上游标识与计数、旧连接 EOF/重置、回滚、暂停拨号、长连接退出及到期保留任务，附身份、版本、SHA、退出码、失败及忽略项。

换代、读回、重绑与截止仅有夹具证据。生产停机仍会超期等待。未放行宿主接线、真实代理、合入、结卡或部署。
