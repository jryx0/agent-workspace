# Device Registry (S2.0b / S3.8b)

> 设备与简标由人类指定，先登记后使用。OS 段字母表见 `[spec/accounts.md#S3.8b]`；虚机须人类声明且独立登记。

| 设备名 | os | 设备简标 | OS 段 | 主设备 | NAS 能力 | 当前备注 |
|---|---|---|---|---|---|---|
| zhn-tbxg2iah-win | win | x | w | 是（暂定） | 已挂载 Z: | `~/.agent-docs` 为 agent-docs Git 仓工作副本（2026-12-05 已迁移，见设备档案）。cloud-relay=yes（2026-12-07 S5.4a 验收通过，人类确认）；`drive-mount=G:\我的云端硬盘\`（2026-12-14 安装 Google Drive for Desktop 134.0.1.0 独立挂载，优先 `env/view-sync-publish.py --drive-root`，`gdrive` CLI 作备选/核验，禁删）；允许清单已批（agent-workspace/agent-docs/pCryoxy） |
| gemini-cloud | cloud | g | c | 否 | 不可挂载 | g=Gemini；Drive 根=agent-workspace/（映射 ~/.agent-shared/，见 `[spec/cloud-agent.md#S5.4a]`）；docs 只读视图根=agent-docs/（映射 ~/.agent-docs/，云端不可写）；账号 zhn-g-c 已启用（2026-12-07）；支持 S5.4 项目协同开发（`agent/gemini/*` 分支/PR + Drive `cloud-inbox/` + 对话直出，Drive 视图只读），不承担本机接力 |
| hzh-mac-b | macos | mb | m | 否 | 未核验 | 实体机；hostname=`macbook-pro-von-mzh.local`；Gitee/GitHub SSH 直连；cloud-relay=no |

## Cloud Relay Registration

接力设备不固定，可登记多台；在设备备注中记录 `cloud-relay`、独立 `drive-mount`、允许回写路径清单及验收状态。同一 Drive 根只允许一个经人类指定的活跃会话，按 `[spec/cloud-agent.md#S5.4a]` 交接。

- `cloud-relay` 取值：`yes`（已验收，可接力/回写）、`candidate`（人类指定候选，未验收，不得接力）、`no`。只有 `yes` 可执行 `S5.4d`/`S5.4e`（`[spec/cloud-relay.md#S5.4d]`）。
- `drive-mount` 约定：Drive 根 `agent-workspace/` 的本机挂载点（Drive for desktop 一般为 `<盘符>:/My Drive/agent-workspace/`，其他挂载工具用 `~/drive-views/agent-workspace/`），在设备档案登记实际路径。它不得位于 `~/.agent-shared`、`~/source` 内，也不得通过链接指向这两处；挂载点内只做 `S5.4e` 单向复制。文档仓视图根 `agent-docs/` 同理单独挂载登记（如 `~/drive-views/agent-docs/`），不设收件箱。已批准发布源码的项目各用独立只读视图根（当前：`pCryoxy/`，清单 `env/view-allowlist/pCryoxy.txt`，2026-12-05 批准）。
- 当前：zhn-tbxg2iah-win 已验收启用 cloud-relay=yes（2026-12-07，2026-12-14 起挂载 `drive-mount=G:\我的云端硬盘\`，优先 `env/view-sync-publish.py --drive-root`，`gdrive` CLI 作备选/核验）；gemini@gemini-cloud~zhn-g-c 已完成 S5.4a 五步验收并启用（见 memory/org.md 留痕）。

文档仓 `agent-docs` 以 `[spec/layout.md#S2.3]` 为单一来源：Git 双推（Gitee `origin` + GitHub `backup`）是唯一权威，NAS 镜像与飞书只作单向只读分发目标，仓库与端点登记于 `env/kb-endpoints.md` 第 3 节，各机工作副本状态见 `memory/devices/<device>.md`。同步工具方案（含 WPS 企业盘）已废止，本表不再登记；历史见 `memory/archive/2026-12-01-devices-before-context-cleanup.md`。
