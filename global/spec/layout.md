> **Source**: `global/rules.md` spec volume (v3.1.0, synced with `rules.md`)
> **Section**: `S2` (`S2.0`, `S2.0a`, `S2.0b`, `S2.1`, `S2.2`, `S2.3`)
> **Trigger**: 新建目录、判断文件落点、接入新设备、重定位逻辑根、写入/提交 `~/.agent-docs` 或处理 `docs://` 引用时
> **Authority**: 与 `rules.md` 同等效力，受 `R4` 保护；修订见 `[spec/governance.md#S9]`。

## S2. Directory Layout

### S2.0 Path Mapping Baseline
所有规范与脚本一律使用 `~/` 逻辑路径，**禁止写死绝对路径**：

| Logical Path | Linux / Termux | macOS | Windows (Git Bash) | Windows (Native) |
|---|---|---|---|---|
| `~/` | `$HOME` (`/home/<user>`) | `$HOME` (`/Users/<user>`) | `/c/Users/<user>` | `C:\Users\<user>\` |
| `~/.agent-shared` | `/home/<user>/.agent-shared` | `/Users/<user>/.agent-shared` | `/c/Users/<user>/.agent-shared` | `C:\Users\<user>\.agent-shared` |
| `~/.agent-tools` | `/home/<user>/.agent-tools` | `/Users/<user>/.agent-tools` | `/c/Users/<user>/.agent-tools` | `C:\Users\<user>\.agent-tools` |
| `~/.agent-docs` | `/home/<user>/.agent-docs` | `/Users/<user>/.agent-docs` | `/c/Users/<user>/.agent-docs` | `C:\Users\<user>\.agent-docs` |

- PowerShell 中 `~/` 等价 `$HOME`；移动端不落本地工作区，只读边界见 `[spec/toolchain.md#S4.3]`。
- 上表是默认映射；逻辑根经重定位的设备按 `S2.0a` 解析，以设备档案的路径映射为准。

### S2.0a Relocatable Logical Root
- **适用与权限**：`~/` 默认即 `$HOME`。设备不允许在 `$HOME` 下新建目录时，**仅仓库所有者**可为该设备指定一个已存在的目录作逻辑根（记作 `AGENT_HOME`）。Agent 不得自行重定位；读不到规范时仍按 `S0.1b` 停手报告。
- **整体迁移**：四个工作根（`.agent-shared`、`.agent-tools`、`.agent-docs`、`source`）须位于同一逻辑根下并保持原名，不得拆到不同位置，也不得在真实 `$HOME` 下新建目录或符号链接作跳板。各 Agent 软件自身的配置目录不随之迁移。
- **记录写法不变**：记忆、交接、登记表与提交信息仍写 `~/` 逻辑路径；实际位置只登记在 `memory/devices/<device>.md` 的路径映射一节。
- **脚本定位**：`env/` 脚本以「脚本所在共享仓的上一级目录」为逻辑根，环境变量 `AGENT_HOME` 可显式覆盖；新增或修改脚本不得用 `$HOME` 定位四个工作根。
- **注入**：该设备的平台全局指令在 L1 原文之前另加一段本机路径映射说明（见 `env/execution-enforcement.md`），L1 正文不改。

### S2.0b Device Naming
- 格式：`<hostname>-<os>`，**全小写**，无空格与非 ASCII 字符；`os` 枚举：`win` / `linux` / `macos` / `android` / `termux` / `harmony` / `ios` / `cloud`，对应账号 OS 段（`[spec/accounts.md#S3.8b]`）：`win→w`、`linux→l`、`macos→m`、`android/termux→a`、`harmony→h`、`ios→i`、`cloud→c`；WSL 沿用宿主 `win` 设备、OS 段取 `wl`。已登记设备名不改；重名追加序号。
- 用于三处：`memory/devices/<device>.md`、handoff 后缀（`S3.4a`）、署名 `@<device>`（`S3.1c`）。
- **设备总登记表** `memory/devices/_devices.md` 字段：`设备名 | os | 设备简标 | OS段 | 是否主设备 | 备注`。**新设备先登记，后使用**。

### S2.1 Shared Workspace (`~/.agent-shared`)
**只存放文本、代码、配置和记忆，严禁存放大型二进制包和依赖环境。**
- `global/`：`rules.md` 常驻总规范 + `spec/` 按需分卷。
- `memory/`：`suspended.md`（挂起任务唯一权威表）、`org.md`、`projects/`（append-only）、`devices/`（设备与工具清单）、`archive/`（只读归档）。
- `skills/`：共享技能唯一权威原件（通过 `env/install-skill.sh` 分发与校验）。
- `handoff/`：交接摘要（≤2KB）与 `notes/`（长篇详证）、`archive/`。
- `env/`：自检/同步/校验/发布脚本（`startup-check.sh`、`git-sync.sh`、`proxy-check.sh`、`tools-scan.sh`、`rules-lint.sh`、`docs-filter.py`、`view-sync-publish.py` 等）、登记表（`agents.md`、`repos.md`、`toolchain.md`）与模板。
- `keys-checklist.md`：本机 `config/` 密钥存在性清单（不含密钥值）。
- `tmp/`：本机临时区（不入 Git，按 `agent/account/session` 隔离）。
- `config/`：本机密钥与凭据（不入 Git，人类手动分发）。

### S2.2 Local Tools (`~/.agent-tools`)
本机物理执行环境根，不入 Git：
- `bin/`：工具区单文件二进制（加入 `PATH`，如 `gitleaks`、`jq`）
- `venvs/<agent>/`：按 Agent 隔离的 Python 虚拟环境
- `hooks/`：全局 `core.hooksPath`（链式委托 gitleaks）
- `mcp/`：本机定制 MCP 源码与安装目录
- `cache/`：包管理器缓存（`pip/`、`npm/`）
- `run/`：运行态文件（`git.lock`、`tools-scan.stamp`、`self-check/`、PID/日志）
- `backups/`：技能覆盖前自动备份目录

### S2.3 Active Documents (`~/.agent-docs`)
- **定位与权威源**：`~/.agent-docs` 是独立私有 Git 仓 `agent-docs` 的工作副本，存放跨设备查看/编辑的文档原件（文本为主，白名单格式见 `S2.3c`）。唯一权威源：`origin` = Gitee（主库、唯一拉取源），`backup` = GitHub（备份库），坐标见 `env/repos.md`。禁止用第三方同步客户端或符号链接承载原件。
- **S2.3a 写入与提交（T2）**：遵循 `S5.1`（取 `git.lock` → `git pull --rebase origin main` → 落盘并过 `S2.3c` → 逐文件 `git add` 署名提交 → 仓内跑 `env/git-sync.sh` 双推）。禁 worktree、`git add -f`、`--no-verify` 与强推；发现他人改动按 `R5` 停手。
- **S2.3c 三层过滤与附件边界**：本机提交、Drive 视图发布与云端接力均统一调用 `env/docs-filter.py` 校验；**精确后缀白名单与敏感模式以 `env/docs-filter.py` 为唯一权威**，命中即阻断并报告路径与规则名（禁回显命中内容）：
  1. **用户指定不同步**：仓根 `.docs-sync-ignore`（不用 `!` 反选）列出仅留本机的路径，默认含 `local-private/`；其每行须原样同步写入 `.gitignore`。敏感文件统一放 `local-private/`，并在引用它的主文件标注 `私密文件位置：docs://local-private/<相对路径>（仅本机，不同步）`（只标位置、不摘录内容）。
  2. **敏感拦截（`R1`）**：拦截常见密钥文件名模式及私钥/平台令牌特征；Office 文档解包检查，`.pdf`/`.png`/`.jpg` 无法扫描内容，入仓前由提交者确认不含凭据。
  3. **格式白名单与体积硬限**：仅放行白名单文本、代码、图片、`.pdf` 与 Office 文档且单文件 ≤ 1 MB（1,048,576 字节），文本含空字节或点文件一律拦截；白名单外或超 1 MB 附件留本机非 Git 目录由人类管理，禁入仓。
- **S2.3e 引用与删除**：记忆/交接中统一写 `docs://<相对 ~/.agent-docs 路径>`（不写本机绝对路径）。仓内删除或改名仅按人类明确指令独立提交；`local-private/` 与 Drive 物理删除一律交人类 UI（`R3`）。
- **S2.3f 云端修改**：云端 Agent 只读 Drive 中的 docs 视图；修改经 `[spec/cloud-agent.md#S5.4]` `cloud-inbox/` 投递（`target_repo: agent-docs`），由接力机过 `S2.3c` 后应用。
