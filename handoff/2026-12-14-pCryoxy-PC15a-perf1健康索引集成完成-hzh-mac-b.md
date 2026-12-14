---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc15a-integration
model: GPT-6 (Mac Codex)
---

# PC-15a-perf1 UI 健康索引已合入

2026-12-14 09:07 UTC+8 核验完成，doing → done。实施 #audit，独立终审 #g-review，本会话按所有者单次授权执行集成。

- 推前 git ls-remote origin 核实 main 为 48ed4d081bc85d4fad689adf0be4d3f709cb5d55，agent/codex/pc15a-perf1 为 60d5e50afa838354b187359e3d148775a651b08e。唯一父提交相符。仅以原 SHA 普通快进 main，推后复查两引用均为 60d5e50afa838354b187359e3d148775a651b08e，git merge-base --is-ancestor 退出 0。
- 仅 ui/src/state/health-index.ts、ui/src/state/store.ts、tests/contracts/health-index.test.mjs。git diff --check 与 gitleaks git --log-opts=48ed4d0..60d5e50 均退出 0，1 提交零命中。未改写提交、切原作者工作树或部署。
- 复用 [D 平台详证](notes/2026-12-13-pCryoxy-D段Win与Linux独立验证详证-zhn-tbxg2iah-win.md) 的 Windows check-all.ps1 -GitRange 48ed4d0..60d5e50，7/7 退出 0，386 过、37 忽略，专项 2/2。[G 终审](notes/2026-12-14-pCryoxy-G三候选终审-hzh-mac-b.md) 仅放行此 SHA。Mac 直接从 Git 对象用 Node 24.22.3 复跑专项 2/2，14,641 组等价，Solid 1.9.19 对照 100 批轨迹一致，组刷新计数各 100，均退出 0。
- Mac 原有 E0004，WSL 全门禁缺前端依赖退出 1。未验真机、DOM、IPC 及整端性能。两条小批开销交 PC-15b-events。其他候选不随本卡合入，后续按新基座验证组合树，变化交 G 重审。本次授权随收尾完成失效。
