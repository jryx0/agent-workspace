# Device Registry (S2.0b / S3.8b)

> 设备与简标由人类指定，先登记后使用。OS 段字母表见 `[spec/accounts.md#S3.8b]`；虚机须人类声明且独立登记。

| 设备名 | os | 设备简标 | OS 段 | 主设备 | NAS 能力 | 当前备注 |
|---|---|---|---|---|---|---|
| zhn-tbxg2iah-win | win | x | w | 是（暂定） | 已挂载 Z: | 文档原件在 ~/.agent-docs（见设备档案）。cloud-relay=candidate（人类指定的候选接力机，未验收）；drive-mount 约定见下，当前未挂载；回写路径清单待批 |
| gemini-cloud | cloud | g | c | 否 | 不可挂载 | g=Gemini；Drive 根=agent-workspace/（映射 ~/.agent-shared/，见 `[spec/cloud-agent.md#S10.1]`）；账号 zhn-g-c 待验收；不承担本机接力 |

## Cloud Relay Registration

接力设备不固定，可登记多台；在设备备注中记录 `cloud-relay`、独立 `drive-mount`、允许回写路径清单及验收状态。同一 Drive 根只允许一个经人类指定的活跃会话，按 `[spec/cloud-agent.md#S10.1]` 交接。

- `cloud-relay` 取值：`yes`（已验收，可接力/回写）、`candidate`（人类指定候选，未验收，不得接力）、`no`。只有 `yes` 可执行 `S10.4`/`S10.5`。
- `drive-mount` 约定：Drive 根 `agent-workspace/` 的本机挂载点（Drive for desktop 一般为 `<盘符>:/My Drive/agent-workspace/`，其他挂载工具用 `~/drive-views/agent-workspace/`），在设备档案登记实际路径。它不得位于 `~/.agent-shared`、`~/source` 内，也不得通过链接指向这两处；挂载点内只做 `S10.5` 单向复制。
- 当前：无已验收的 cloud-relay；无独立 Drive 挂载。此状态不得解释为云端已启用。

文档原件同步以 `[spec/layout.md#S2.3]` 为单一来源，本机现行载体见 `memory/devices/<device>.md`；已废止的同步方案与更正注释见 `memory/archive/2026-12-01-devices-before-context-cleanup.md`。
