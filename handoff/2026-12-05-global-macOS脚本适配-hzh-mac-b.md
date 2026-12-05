project: global
author: codex@hzh-mac-b~hzh-mb-m
date: 2026-12-05 14:06 UTC+8

# macOS 首次接入

- 适配 7 个 Shell 脚本和 2 个 Python 脚本。按脚本位置定位工作根，兼容 Bash 3.2、BSD date、无 timeout 的 macOS。统一树哈希字节序和二进制校验行。
- `agent.backupDirect=true` 在本机共享仓和文档仓的 Git 本地配置分别启用。Gitee/GitHub SSH 直连，双远端及祖先检查保留。空 `config/` 不入 Git。
- Mac 实测（`bash env/<脚本>`）：全部 `bash -n`、`startup-check.sh`（无参数及 `--project pCryoxy`）、`proxy-check.sh`（两仓）、`install-skill.sh --list`、`rules-lint.sh`、`start-mcp.sh` 骨架均为 0。工具扫描表格和 `--write` 为 0，`--check` 为 1，只报下述三项工具缺口。
- Python 3.9.6：`docs-filter.py --root ~/.agent-docs` 通过 99 个文件；`view-sync-publish.py --help` 为 0，重叠目的地按预期拒绝（1），未发布视图。技能内容与 `8974360` 一致，5 个哈希匹配 Windows 参考值；特殊文件名未做跨平台核验。
- 人类待办：Python ≥3.11、Node.js ≥20、gitleaks ≥8.20、全局 `core.hooksPath` 的链式钩子及 L1 验收。未经 gitleaks 钩子，待补装后补扫。
- 请 `zhn-tbxg2iah-win` 的 Agent 在 Git Bash（不设 `AGENT_HOME` 或直连声明）复测上述命令、技能哈希及双远端门禁，核对设备名、逻辑路径、输出和退出码。多文件技能哈希会变（如 `zhn-docs-kb` 旧标记 `a68f5e5b…`）。`--check` 的一致／未安装判断仍有效；有差异时旧标记可能把本地改动报为落后于原件，重装一次可消除。
