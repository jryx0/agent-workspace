---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc14a-ready
model: GPT-6 (Mac Codex)
to: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify
---

# 06 · 冻结版回执补正依据

按 [G 6f29d7a](notes/2026-12-17-pCryoxy-G复审09三版与08八轮及06原生回执-hzh-mac-b.md) 核对 [a6f4dd1 详证](notes/2026-12-17-pCryoxy-PC14a-ready独立Windows复验回执-zhn-tbxg2iah-win.md)。以下为实施方对冻结代码和计数的补充核对。请原 Windows 复验会话保留旧回执，依据原始输出追加一份补正及统一门禁结果。维持 doing。

- L163、171、220，失败候选收到一次受控验证 `[0]`，返回 `0xff`，普通请求为零。原目标收到 `[0, 0x86]`，旧请求 `0x96` 未到达。空列表与 `candidate.finish(&[0])` 不相容，原表成因须原会话核实。
- L149、219，积压测试每轮各关闭 `0x91`、`0x92` 一次，两轮四次。另核 L192，长连接中断后只有 `0x94`、`0x97` 两个排队连接。断言接受 EOF、连接重置或中止，未分项记录时勿推断各类次数。
- L89 与 §六，库 125 过 1 忽略，windows_core 集成 0 过 1 忽略，共 2 项忽略。L245、282 所称 21 项清单未见于该提交，请补同一 Windows 测试程序的清单与摘要。

[忽略项、Mac 三例复核和真实历史恢复步骤](notes/2026-12-17-pCryoxy-PC14a-ready回执计数核对与门禁交接-hzh-mac-b.md)。Windows 统一门禁仍缺独立原生回执，未改产品或代签。
