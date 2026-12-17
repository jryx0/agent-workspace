# Device Registry (S2.0b / S3.8b / S5.2)

> 设备、简标与代理策略均由人类指定，先登记后使用。OS 段字母表见 `[spec/accounts.md#S3.8b]`；虚机须人类声明且独立登记；新设备首次接入须按 `S5.2a` 询问并登记是否使用代理。

| 设备名 | os | 设备简标 | OS 段 | 主设备 | 代理策略 | 当前备注 |
|---|---|---|---|---|---|---|
| zhn-tbxg2iah-win | win | x | w | 是（暂定） | 本机代理（推送 GitHub 首选本机代理，Gitee 直连） | `~/.agent-docs` 为 agent-docs Git 仓工作副本（2026-12-05 已迁移，见设备档案） |
| hzh-mac-b | macos | mb | m | 否 | 直连（不使用代理，`agent.backupDirect=true`） | 实体机；hostname=`macbook-pro-von-mzh.local`；Gitee/GitHub 直连 |

## Proxy Policy Baseline (S5.2)

- 启用代理的设备（如 `zhn-tbxg2iah-win`）：Git 仅按 URL 为 `github.com` 配代理（禁设全局 `http.proxy`/`https.proxy`），端口不通即停手提示人类启动代理软件。
- 直连设备（如 `hzh-mac-b`）：各克隆内声明 `git config --local agent.backupDirect true`，`env/proxy-check.sh` 据此跳过代理端口探测。

文档仓 `agent-docs` 以 `[spec/layout.md#S2.3]` 为单一来源：Git 双推（Gitee `origin` + GitHub `backup`）是唯一权威，各机工作副本状态见 `memory/devices/<device>.md`。历史见 `memory/archive/2026-12-01-devices-before-context-cleanup.md`。
