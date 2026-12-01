# Device Registry Archive (before v3.0.3)

> 原文来自 `memory/devices/_devices.md` 的 v3.0.2 状态；已废弃方案只供追溯，不作为现行同步指令。当前登记见 `memory/devices/_devices.md`。

# 设备总登记表（规范 二-0.5）
# 格式：设备名 | os | 设备简标 | OS段 | 是否主设备 | nas 挂载能力 | 备注
# 新设备接入时先登记，后使用。主设备负责月度记忆压缩（规范 三-2）。
# 设备简标与 OS段 是三段式账号标识第二、三段的权威来源（v2.4 三-8 ②），均由人类指定；
# OS 段字母表以 global/spec/accounts.md 的 S3.8b 为准。
# 虚机＝v+OS字母（如 vw=Windows虚机，1-3位），v 仅由人类声明、agent 不得自行探测。
# 【接入即提示】新设备/新账号/新 agent 首次接入，agent 第一个输出提示人类按三段式生成账号标识并询问是否虚机（三-8 ②-补1）。
# 【虚机独立设备】虚机须单独登记本表、分配独立设备简标（不与宿主共用），凭据边界与宿主分开，config/ 由人类按六节单独分发。
设备名 | os | 设备简标 | OS段 | 是否主设备 | nas 挂载能力 | 备注
zhn-tbxg2iah-win | win | x | w | 是（暂定，后续会改） | 已挂载 Z:\（22T，2026-11-04 验证） | 首台接入设备；文档同步工具=WPS网盘企业版（共享文件夹单独同步 agent-docs）；百度网盘冷备走 NAS 自带云同步工具，不用 rclone
gemini-cloud | cloud | g | c | 否 | 不可挂载 | g 代表 Gemini 云端设备；Drive 根：agent-workspace/global；接力设备待人类登记与指定（S5.4）

# 【更正 2026-11-13 16:55 UTC+8｜workbuddy@zhn-tbxg2iah-win~zhn-x-w】上表备注中「文档同步工具=WPS网盘企业版（共享文件夹单独同步 agent-docs）」为 11-04 已废弃方案的过时记录，按三-2 append-only **不改原文**，以本行为准：
# `~/.agent-docs` 本期**不启用实时同步工具**；跨设备对齐走**飞书拉取式**——飞书多维表格为唯一权威索引（查表）、飞书云空间按需下载，**飞书为唯一同步载体**；
# 原件仅存本地 `~/.agent-docs`，云端（飞书/网盘/NAS）均为副本；百度网盘只承担「对外交付」，**异地冷备由 NAS 自带云同步工具独占**；
# 与 `global/spec/layout.md` 二-3「第三方同步工具／多设备实时一致」的字面差异，按人类裁决登记为受控例外，分卷措辞修订须人类单独批准（见 `handoff/2026-11-13-zhn-docs-kb裁决落地v0.8.0-zhn-tbxg2iah-win.md` 第二节）。

## Removed from _devices.md in v3.0.4 (2026-12-01)

> 以下段落已被 `[spec/layout.md#S2.3]` 指针替代；现行本机例外改记于 `memory/devices/zhn-tbxg2iah-win.md`。

## Document Sync Decision

- 现行本机文档方案仍是人类 2026-11-13 裁定的受控例外：飞书索引与按需拉取，不以网盘反向覆盖本地原件。它与 S10 的规范视图是两个独立通道。
- 对外交付副本走百度网盘；NAS 自带云同步独占冷备，不新增 Agent 直连备份任务。
- 历史方案及原始裁定归档于 `memory/archive/2026-12-01-devices-before-context-cleanup.md`；不得再执行旧 WPS 同步方案。
