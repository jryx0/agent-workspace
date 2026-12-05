# hzh-mac-b

- 实体机，macOS，设备简标 `mb`，主机名 `macbook-pro-von-mzh.local`。账号 `hzh-mb-m`，Agent `codex`。
- 非主设备；NAS 挂载能力未核验，cloud-relay=no。
- Gitee 与 GitHub 均用 SSH 直连。两仓各自设置 `git config --local agent.backupDirect true`，配置仅对本机对应克隆生效。
- `~/.agent-shared/config/` 保持空目录，本机暂不分发密钥。

## 路径映射

| 逻辑路径 | 本机位置 |
|---|---|
| `~/.agent-shared` | `/Users/hzh/zhanghao/.agent-shared` |
| `~/.agent-tools` | `/Users/hzh/zhanghao/.agent-tools` |
| `~/.agent-docs` | `/Users/hzh/zhanghao/.agent-docs` |
| `~/source` | `/Users/hzh/zhanghao/source` |
| `~/.agent-shared/tmp/codex/` | `/Users/hzh/zhanghao/.agent-shared/tmp/codex` |

## 端口段

- Codex 专属 `9500-9599`。启动服务前核对端口占用。
- `9101/9102` 为 MCP 保留，Codex 不占用。

## 本机限制与待办

- 不在真实用户主目录下新增目录或符号链接。四个工作根内按规范使用已有结构，记录沿用逻辑路径。
- 工具区已安装 Python 3.11.18、Node.js 24.22.3 LTS（npm 11.19.1）和 gitleaks 8.30.1。工具清单见 `tools-hzh-mac-b.md`。全局 `core.hooksPath` 指向 `~/.agent-tools/hooks`，先扫描暂存区，再委托仓库原有的默认 pre-commit 钩子。
- L1 前置说明由人类在平台配置并验收。
