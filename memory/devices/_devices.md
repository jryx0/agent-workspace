# Device Registry (S2.0b / S3.8b)

> 设备与简标由人类指定，先登记后使用。OS 段字母表见 `[spec/accounts.md#S3.8b]`；虚机须人类声明且独立登记。

| 设备名 | os | 设备简标 | OS 段 | 主设备 | NAS 能力 | 当前备注 |
|---|---|---|---|---|---|---|
| zhn-tbxg2iah-win | win | x | w | 是（暂定） | 已挂载 Z: | 文档原件在 ~/.agent-docs；本期用飞书拉取式对齐，不启用实时同步。cloud-relay=no；Drive 未配置 |
| gemini-cloud | cloud | g | c | 否 | 不可挂载 | g=Gemini；Drive 根=agent-workspace/global；账号 zhn-g-c 待验收；不承担本机接力 |

## Cloud Relay Registration

接力设备不固定，可登记多台；在设备备注中记录 `cloud-relay=yes`、独立 `drive-mount`、允许回写路径清单及验收状态。同一 Drive 根只允许一个经人类指定的活跃会话，按 `[spec/cloud-agent.md#S10.1]` 交接。

当前：无已验收的 cloud-relay；无独立 Drive 挂载。此状态不得解释为云端已启用。

## Document Sync Decision

- 现行本机文档方案仍是人类 2026-11-13 裁定的受控例外：飞书索引与按需拉取，不以网盘反向覆盖本地原件。它与 S10 的规范视图是两个独立通道。
- 对外交付副本走百度网盘；NAS 自带云同步独占冷备，不新增 Agent 直连备份任务。
- 历史方案及原始裁定归档于 `memory/archive/2026-12-01-devices-before-context-cleanup.md`；不得再执行旧 WPS 同步方案。
