# Knowledge Base External Endpoints (`env/kb-endpoints.md`)

> 配套技能：`skills/official-doc/zhn-docs-kb/SKILL.md` (v1.1.2) 与 `references/feishu-cli.md`、`references/netdisk.md`。
> **安全红线（`rules.md#R1`）**：本文件**只登记非秘密坐标与约定路径**，严禁写入 `app_secret`、Access Token、密码、提取码或个人身份证件信息。密钥本体一律存本机 `~/.agent-shared/config/` 并登记于 `keys-checklist.md`。

## 1. Feishu (`lark-cli --profile parva`)

| Key | Value | Notes |
|---|---|---|
| CLI Profile | `parva` | 必传 `--profile parva`，缺省会落到旧租户并报 `21001` |
| CLI Binary | `~/.agent-tools/bin/lark-cli.exe` (v1.0.100) | 非全局安装；sha256 登记于 `env/toolchain.md` |
| Tenant Code | `P1499QMSJ` | 自建企业租户 |
| App ID | `cli_aa77a9fe69385c13` | 应用名 `agent-docs`；`app_secret` 仅存本机 `config/feishu-app-secret-parva.txt` |
| Index Base (`base_token`) | `KouDbtqSyamyHtsJZuKcNvNXnee` | 表名 `索引主表`，33 列，`doc_id` 主字段，`Asia/Shanghai` |
| Index Table (`table_id`) | `tblJRefSlsHuCwJn` | 枚举：`后端`=docs/feishu/pan/nas；`密级`=public/internal/confidential/secret；`status`=active/pending/pending_orphan/missing/deleted；`purpose`=delivery/preview/index；`channel`=cli/mcp/skill |
| Drive Root (`folder_token`) | `OU68fE99Tlr1SidQgMCcKmCYnog` | Git -> 飞书单向只读分发目标（禁在线编辑与回写）；镜像 `~/.agent-docs` 一级目录（`MySkill/工作/技术资料/模型使用/绿联NAS/股票研究`） |
| Base URL | `https://hcnr1wipkvsc.feishu.cn/base/KouDbtqSyamyHtsJZuKcNvNXnee` | 在线检索视图 |
| Drive Root URL | `https://hcnr1wipkvsc.feishu.cn/drive/folder/OU68fE99Tlr1SidQgMCcKmCYnog` | 在线预览根目录 |

## 2. Baidu Netdisk (External Delivery Only)

| Key | Value | Notes |
|---|---|---|
| Channel (Windows) | Official MCP (`baidu-netdisk/mcp`) | Token 仅存本机 `~/.workbuddy/mcp.json`，禁入 Git |
| Delivery Root | `/apps/bdpan/delivery/` *(suggested, confirm per batch)* | 仅 `purpose=delivery`，不做冷备 |
| Batch Packaging Threshold | `> 500` files | 默认逐文件，>500 建议打包分卷 |
| Verified Limits | Speed / quota / rate limit = `TBD` | 实测后回填本表 |

## 3. agent-docs Git Repo & Read-Only Distribution Targets

> Git 仓是唯一权威源；NAS 镜像、飞书、Drive 视图均为 Git 的单向只读分发目标，禁止反向回写，分发不传播删除（`[spec/layout.md#S2.3]`）。

| Layer | Endpoint / Mechanism | Status | Reference |
|---|---|---|---|
| `agent-docs` 主库（`origin`） | `https://gitee.com/ParvaUltra/agent-docs.git`（私有，`main`，唯一拉取源） | 2026-12-05 首推完成 | `[spec/layout.md#S2.3]` |
| `agent-docs` 备份库（`backup`） | `https://github.com/jryx0/agent-docs.git`（私有，`main`） | 2026-12-05 首推完成 | `[spec/layout.md#S2.3a]` |
| 本机工作副本 | `~/.agent-docs`（含仅本机的 `local-private/`） | 各设备状态见 `memory/devices/<device>.md`；仅本机路径以仓根 `.docs-sync-ignore` 为准 | `[spec/layout.md#S2.3c]` |
| NAS 只读镜像（Git -> NAS） | `nas://docs-mirror/agent-docs/`（建议路径，待人类确认并建目录） | 未发布；由人类在本机建计划任务执行，只由 `env/view-sync-publish.py --repo agent-docs --dest-root` 写入 | `[spec/layout.md#S2.3b]` |
| NAS 附件归档 | `nas://docs-assets/`（建议路径，待人类确认并建目录） | 白名单外文件与超 1 MB 附件原件；Markdown 写 `附件位置：nas://docs-assets/<相对路径>` | `[spec/layout.md#S2.3d]` |
| 飞书只读预览与索引（Git -> 飞书） | 见第 1 节 Drive Root 与 Index Base | 现有端点沿用，定位改为单向只读分发目标 | `[spec/layout.md#S2.3b]` |
| Drive docs 只读视图（Git -> Drive） | Drive 根 `agent-docs/`（独立于 `agent-workspace/`）；清单 `env/view-allowlist/agent-docs.txt` | 清单 2026-12-05 已批准，待人类在 Colab 首次发布；云端修改投递 `agent-workspace/cloud-inbox/` | `[spec/cloud-agent.md#S5.4]` |
| NAS 异地冷备 | NAS 自带云同步工具独占 | 不变 | `[spec/backup.md#S5.2]` |
