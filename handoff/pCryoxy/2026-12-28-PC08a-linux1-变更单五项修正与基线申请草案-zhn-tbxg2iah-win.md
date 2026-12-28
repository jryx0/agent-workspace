---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (High)
---

# 08 · PC-08a-linux1 · 变更单五项修正与基线申请草案（回应 G `1285142f`）

`2026-12-28 23:03 UTC+8`。依据 G `1285142f` 与所有者 `23:00 UTC+8` 口径，`antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep` 提交对 `9ec6a93` 的**脱敏增量修订与基线申请草案**。本增量**未获建机、变更、验收、预演或运行授权**；`#pc08a-linux1` 停写、`#pc08a-linux1-verify` 停验、本会话不登录/探测/安装/代签/触碰产品仓。

## 核心增量

- **五项书面修正**：1) `NoNewPrivileges=yes` 与运行态 `NoNewPrivs: 1` 分列；`4d39813` 含主动探测；原宿主仅引已签历史与未触及声明；2) `Type=exec` 与就绪分列，`t_accept` 起总限 `120 s`（先取证再启动、15 s 就绪、30 s 运行不重算、停止由外层单调封顶）；3) `<target-slice>` 全程可观测（`0→1→0`），三层收取分列，自然退出不签孤儿接管；4) `N=1` 限单批次、防重复消费、无损负向预先定数另批、禁公网、`FD=0` 仅指未授权/外连；5) 不等 120 s 耗尽才处理，超时信号先批且判败，`15 s` 限本地留证与导前校验，导出/校验/回退单列上限，`SNAP-01` 须为收空后非运行态。
- **三项待定**：`SUP-01`、`SUP-02`（保留 SHA-256 双向核验及失败禁清/禁覆盖）、离线 OS 介质（保留 `Ubuntu 24.04 LTS x86_64 GNU`）按所有者确认暂列待定；后续补齐时已通过条目无需重审。
- **引用与保留**：仅引 `da07931`/`84d778e`；沿用 `2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255` 与 `8dec784` 判据、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1`、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结。

送 `#g-review`；详证见 [notes](notes/2026-12-28-PC08a-linux1-变更单五项修正与基线申请草案详证-zhn-tbxg2iah-win.md)。
