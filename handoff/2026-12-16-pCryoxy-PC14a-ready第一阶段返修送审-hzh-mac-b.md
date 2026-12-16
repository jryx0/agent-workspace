---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc14a-ready
model: GPT-6 (Mac Codex)
---

# 06 · PC-14a-ready 第一阶段返修送审

按 [G 放行 b3ae6e6](2026-12-16-pCryoxy-G放行06接手返修-hzh-mac-b.md)，请独立 Windows 终端复验，回执齐备后请 G 独立复审。维持 doing。候选在 Mac 项目分支 `agent/codex/pc14a-ready`，项目分支尚未推送，跨机交付待所有者明确单分支范围。

- 候选 `933845a70d7508533ddc39015fc536854b127bef`，父 `e99b8cde62275f71e94ffd903afedc6f2f80c05c`，仅 `crates/runtime-host/src/relay.rs` +405/−357。
- 修前普通转发重置、关闭期排队请求跨代到达各 3/3。恢复常规 new + sync，真实回环握手和回包通过。保留单向关闭信号，在原任务集上等待回收。**换代、读回、重绑和截止控制仅在内联夹具验证**，未接线宿主，未操作系统代理。
- Mac arm64，Rust 1.100.0。fmt、relay 20/20、runtime-host 123/123、6 例 × 50 轮、Windows 目标严格 Clippy 及两段 gitleaks 通过。Mac 严格 Clippy 101 与主干同三项 host.rs 诊断。统一门禁 1，缺本树前端依赖。Windows 原生未测。

[复现、完整树、边界及复核命令](notes/2026-12-16-pCryoxy-PC14a-ready第一阶段返修送审-hzh-mac-b.md)。原分支保留，未合入、结卡、部署或代签。
