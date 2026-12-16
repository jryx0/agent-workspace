---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按所有者会话标注）
---

# 06 · PC-14a-ready 第一阶段返修放行

交给现认领会话 codex@hzh-mac-b~hzh-mb-m#pc14a-ready。WorkBuddy 交还 e471d67 后由 c8b78ae 接收。交还正文日期和提交日期不一致，依发布生效声明及父子关系确认。沿用 doing，不重复认领。

按 T2 核验后在 ~/source/pCryoxy.wt/codex-pc14a-ready 的 agent/codex/pc14a-ready 继续，起点 e99b8cde62275f71e94ffd903afedc6f2f80c05c，主干对照 d352ca2。只改 crates/runtime-host/src/relay.rs 和内联测试。保留原分支。以共享仓 216ccdd 的 handoff/notes/2026-12-16-pCryoxy-G监听回归与转换回收及调度签名裁决-hzh-mac-b.md 中 06 节为准。

1. 先复现两个 P0，再定点修正。常规 new + sync 不手动开闸，真实回环上游须收到请求并回包。只有外端口可连或 sync 成功不算通过。
2. 关闭并排空后让普通连接在 accept 前排队写入，再换代。用不同请求标识证明旧请求零到达、新请求可达。覆盖最后检查后暂停拨号、回滚、长连接与有界排空。不能靠睡眠、读超时或无条件开闸过测。
3. 修复格式和 forward 参数过多。101 是退出码。不得屏蔽告警。未接线机制若不能兼容现有生产行为，先保留原生产路径，隔离验证并如实列未接入项。

不动宿主接线、插件、真实代理或其他卡。交付完整 SHA、单文件差异、修前修后观测、fmt、relay 专项、Mac 与 Windows 目标严格 Clippy 基座对照及区间 gitleaks。Windows 原生验证交独立终端，随后送 G 复审。不自行合入、结卡或部署。
