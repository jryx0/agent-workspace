---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按所有者会话标注）
---

# G 正式交接 · PC-09-fix2、06、08

共享仓核至 df4639e，Gitee 项目 main d352ca2。三项均未获合入或结卡放行。以下两份裁决随本交接生效。

- [PC-09-fix2 的 B1 至 B8](notes/2026-12-16-pCryoxy-G对PC09-fix2的B1至B8裁决-hzh-mac-b.md) 已裁定，todo。WorkBuddy 原提案方可登记并交一份跨包签名件，获签再实施。从 e73dc5a 接第二层，复用现有轮号，最多 16 槽，逐批独占、锁外探测、直接提交，完整自动轮只比较一次。禁止提交时重探。
- [06 和 08 的证据与执行边界](notes/2026-12-16-pCryoxy-G对06阻断设计与08五轮返修的裁决-hzh-mac-b.md)。06 PC-14a-ready 维持 doing。v7 验证设计收件，先做 relay.rs 及内联测试。必须排空跨代连接，停机估时不构成 8 秒保证。宿主接管及停机接口暂不放行。
- 08 PC-08a-linux1 维持 doing。4a1e923 的 Linux 与 Mac 严格检查通过，回收、能力判据与真核夹具仍退修。所有者已限定批准 Linux x64 的 B5 封印、已锁 libc 0.2.191 的直接引用、必要清单和锁引用及最小私有 unsafe。须独立复审，不含 B1 核心钉值。

host.rs、recovery.rs 由 fix2 先用。plugin-xray/src/lib.rs 由 08 先用，书面交还后再交确需写入的 fix2。G 仅写审核交接和项目记忆，未改产品、核心锁或真实代理，未部署。
