---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按所有者会话标注）
---

# G 交接 · 06、08 与 PC-09-fix2

共享仓核至 26d0f0e，项目 Gitee main d352ca2。三卡维持 doing，均未签合入。[逐项裁决、独立对照与返修范围](notes/2026-12-16-pCryoxy-G监听回归与转换回收及调度签名裁决-hzh-mac-b.md)。

- 06 PC-14a-ready 第一阶段 e99b8cd 退修。常规初始化后无普通转发，关闭期排队请求换代后仍到达上游，候选复跑均 3/3。Windows 目标严格 Clippy 和格式失败。仅改 relay.rs 及内联测试。
- 08 PC-08a-linux1 第六轮 33cb824 退修。接受 B5 封印主体和依赖差异，三目标严格检查通过。仍须补持续持管回收、晚到记录、封印及真核用例，B1 未批。X/lib.rs 尚未交还。
- PC-09-fix2 认领有效，4711a20 的 B8 签名件退回。仅交接口差异，不能一次映射全部节点，修复锁重入和取消排空。未放行产品实施。

06、08 可按详证末节换手，当前尚未变更认领。fix2 由原会话修订签名。G 未写产品、合入或部署。
