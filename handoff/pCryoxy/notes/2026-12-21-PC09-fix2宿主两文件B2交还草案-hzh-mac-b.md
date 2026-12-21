---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# B2 · H 两文件交还草案，未生效

[12 月 16 日 B2](../../notes/2026-12-16-pCryoxy-G对PC09-fix2的B1至B8裁决-hzh-mac-b.md) · [G 1ed8ccb](2026-12-20-G复审08原生复验与09重启修复-hzh-mac-b.md) · [本轮证据](2026-12-21-PC09-fix2原生服务与IPC取证及交还准备-hzh-mac-b.md)

- 停写方为 codex@hzh-mac-b~hzh-mb-m#pc09-b8-03，PC-09-fix2 原分支 agent/codex/pc09-fix2 停在 250deecfadb2354e54d512e56c542f1e030e65ad。工作树已于 d9f6afe 送审时回收，仍保留原占用。未交还、未接收、未授权写入。
- 拟接收人为 06 PC-14a-ready 的 codex@hzh-mac-b~hzh-mb-m#pc14a-ready，原分支 agent/codex/pc14a-ready 冻结于 933845a70d7508533ddc39015fc536854b127bef。复审人 codex@hzh-mac-b~hzh-mb-m#g-review。接收确认及 G 下一阶段放行均待记录。旧监听技术通过不覆盖生产 shutdown、代理恢复或宿主。
- 下文 H 为 crates/runtime-host/src，X 为 crates/plugin-xray/src，S 为 crates/engine-scheduler/src，D 为 crates/daemon-server/src。候选与 main d352ca2 的临时组合树 913810acdd328babb22c41e23ea30815c41634cc 可供核对，非已合入基线。两个 H 文件在候选与组合树完全一致。

| 文件 | 最后改写提交 | d352ca2 及 933845a 的 blob | 250deec 及 913810a 的 blob | 对主干未合差异 |
|---|---|---|---|---|
| H/host.rs | 250deecfadb2354e54d512e56c542f1e030e65ad | 376b48588a07ece81bd4d37c2aaa0cb7d7054642 | 758ae94457f055101b5e237b5067c937e2643786 | +1796/−517 |
| H/recovery.rs | a0ce306919c5744c2032ee3727c87d7a2b0680aa | 2b368b6e14c2f8cb53367382fcd7a850a50e644c | 33af672df09e2e1707863138b55c744ba2496461 | +8/−22 |

## 接收方核对点

1. H/host.rs 的 new、enable_daemon_core_mode、stop_public、invalidate_probe、begin_probe_round、prepare_next_batch、commit_batch、finish_probe_round、abort_probe_round、probe_tick、direct_probe、decode_probe_nodes 涉及代次、租约、实发许可和排空。runtime_restart_core、restart_for_probe、restart_for_probe_with_receipts、restart_for_probe_inner、runtime_set 涉及真实回执和停启次序。保留 stop_public 中停止、恢复已有代理、失效探测、同步 relay 及持久化顺序，单独复核与 06 的停机截止、绑定及代理所有权的交点。
2. 同文件 dispatch、reply_from_cache、reserve_split、claim_split、finish_split、remember_reply、prepare_confirmation、complete_confirmation、scheduled_subscription_download、prepare_download、complete_subscription_download、complete_subscription_error、health_settings_set、core_settings_set 以及配置提交、备份恢复路径，保留重放、错宿主、晚到、忙态写入及回滚保护。含内联测试，不能用 933845a 旧宿主整体覆盖。
3. H/recovery.rs 的 build_xray_host 及导入，移除 BufferedProber 与 attach_probe_runtime 旧装配，调度器直接使用 Http204Prober 与 MonotonicClock。与 H/host.rs 成对核对，未扩展到更改恢复语义。
4. 组合树相对主干还有 S/{health,lib,scheduler}.rs 和 D/{gateway,service,tests}.rs，共八文件 +5692/−1084。D/tests.rs 仅前轮三键特批。06 相对 d352ca2 仅 H/relay.rs +424/−6，其 blob 15d97c6fa195f8adfe054e272b25d71b84913735，09 组合树仍为 ffbacafa76669bd6cf2ad6b79ac3a8661e2e0afa。913810a 未含 06 的监听改动，不能以两文件路径不冲突代替联合验证。

## 08 交叉点及生效条件

08 PC-08a-linux1 原实施方 antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1 按 G 停写在 1a5c422fe6392a52bb2c257397b185849b08c9cf。X/lib.rs 最后修改 738c148c0da9fc74e3339ec60029f578dd981691，blob 6ff9716bee8d7bd055a64a093e76e0557e2cf539，相对主干 +30/−5。涉及平台转换导入和 reconcile 的 Linux 单次解析。09、06 与 d352ca2 均为 0d9386ad89222285b6f330c887e1e06f1eccc8e0。09 未写 X，无后续 X 写入需求，不申请占用。08 的首写与交还仍由 08 及 G 确认。

后续核对以实际获准集成树为准，重点保留 probe_routes、set_probe_nodes 与 reconcile 交点、stop 及监督进程回收次序。08 已落钉不等于启用热转换。不得用 09 旧 X 覆盖 08，也不得用独立组合结果推断三卡已集成。

待原生与生产缺件回收并交 G 裁定后，由原停写方另行明确交还，06 接收方按实际可用树核对上述 SHA、差额及依赖，在项目记忆回填接收人、时间、接收树、未合项及冲突处理，再按 G 明示放行范围执行。此草案不变更任何认领、写权或卡状态。
