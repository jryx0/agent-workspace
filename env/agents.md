# Agent & Account Registry

> 仅保存当前登记。命名、凭据与启用规则见 `[spec/accounts.md#S3.8]`；署名见 `global/rules.md#S3.1c`。历史时间线及旧名映射见 `memory/archive/2026-11-agents-history.md`，不自动加载。

## Agent Names

| Agent | Device | Responsibility |
|---|---|---|
| workbuddy | zhn-tbxg2iah-win | 通用助手与审核 |
| trae | zhn-tbxg2iah-win | 项目开发与交接 |
| copilot | zhn-tbxg2iah-win | Copilot SDK in VS Code；开发、规范执行与交接 |
| antigravity | zhn-tbxg2iah-win | 架构、开发与交接 |
| gemini | gemini-cloud | 项目协同开发与交付（`agent/gemini/*` 分支/PR、Drive 批次或对话直出，S5.4）；已启用（2026-12-07） |
| codex | hzh-mac-b | macOS 协作、脚本适配与交接 |

## Accounts

| Account | Platform | Subject | Agents | Device | Injection | Credential Boundary | Status |
|---|---|---|---|---|---|---|---|
| zhn-x-w | WorkBuddy 个人版等终端平台 | zhn | workbuddy, trae, copilot, antigravity | zhn-tbxg2iah-win | L1 v3.0 模板；各平台新会话验收待核实 | 与 zhn3b-x-w 同一主体；只在同机同软件内共用 | 已启用；2026-11-04 |
| zhn3b-x-w | WorkBuddy 企业/团队版 | 与 zhn 同一信任域 | workbuddy, trae | zhn-tbxg2iah-win | L1 v3.0 模板；新会话验收待核实 | 人类已批准同机 WorkBuddy 两账号共用，不跨软件 | 已启用；2026-11-12 |
| zhn-g-c | Gemini Cloud | zhn | gemini | gemini-cloud | Gemini Skill (agent-workspace)，2026-12-07 新对话只读自检验收通过 | 不与终端共用凭据、登录态或连接器授权 | 已启用；2026-12-07（S5.4a 五步验收通过，人类确认） |
| hzh-mb-m | Codex macOS | hzh | codex | hzh-mac-b | L1 加本机路径映射前缀，置于 ~/.codex/AGENTS.md；T0、T2 已验收（2026-12-05），T1.5 待补验 | 本机同软件同主体；不跨设备或软件复制 | 已登记；2026-12-05 |

## Naming Summary

- `<主体>-<设备简标>-<OS段>` 由人类定名；先登记设备，再登记账号。`g` 代表 Gemini 云端设备，`c`=Cloud。
- Agent 名不进入三段式账号；身份用 `agent@device~account` 区分，防撞键仍为 `项目 + 任务ID`。
- 启用或变更须在 `memory/org.md` 追加留痕；登记不等于授予部署或接力权限。接力登记见 `memory/devices/_devices.md`。
