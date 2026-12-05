> **Source**: `global/rules.md` spec volume (v3.0.12, synced with `rules.md`)
> **Section**: `S2` (`S2.0`, `S2.0a`, `S2.0b`, `S2.1`, `S2.2`, `S2.3`)
> **Trigger**: 新建目录、判断文件落点、接入新设备、重定位逻辑根、写入/提交/分发 `~/.agent-docs` 或处理 `docs://` 引用时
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
| NAS Mount | `/mnt/nas` | 见设备档案 | `/z` (`Z:\`) | `Z:\` |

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
- **设备总登记表** `memory/devices/_devices.md` 字段：`设备名 | os | 设备简标 | OS段 | 是否主设备 | nas 挂载能力 | 备注`。**新设备先登记，后使用**。

### S2.1 Shared Workspace (`~/.agent-shared`)
**只存放文本、代码、配置和记忆，严禁存放大型二进制包和依赖环境。**

```text
~/.agent-shared/
├── global/
│   ├── rules.md                     # 常驻总规范 (v3.0)
│   └── spec/                        # 按需分卷 (S2/S3.2/S3.6/S3.7/S3.8/S4/S5.2/S5.4/S6/S7/S9)
├── memory/                          # 长期记忆
│   ├── suspended.md                 # 全项目挂起任务唯一权威状态表 (S3.4b)
│   ├── org.md                       # 组织级记忆 (append-only)
│   ├── projects/                    # 各项目独立记忆 (append-only)
│   ├── devices/                     # 设备档案 + _devices.md + tools-<device>.md
│   └── archive/                     # 只读归档与变更历史
├── skills/                          # 共享技能唯一权威原件
├── handoff/                         # 交接摘要 (≤2KB)
│   ├── notes/                       # 超长核查/裁定/设计过程文档
│   └── archive/                     # 只读归档
├── env/                             # 脚本、登记表、模板
│   ├── startup-check.sh             # T2 一键只读自检脚本 (S8.1)
│   ├── git-sync.sh                  # 内置 proxy-check 的双远端推送 (S5.1b)
│   ├── proxy-check.sh               # 代理与双远端只读核对
│   ├── tools-scan.sh                # 工具链探测与基线核对 (--check / --write)
│   ├── install-skill.sh             # 共享技能一键分发与漂移校验
│   ├── rules-lint.sh                # 规范一致性只读校验 (S9)
│   ├── docs-filter.py               # agent-docs 三层过滤校验 (S2.3c)
│   ├── view-sync-publish.py         # Git -> Drive 视图 / NAS 镜像单向发布 (S5.4e / S2.3b)
│   ├── view-allowlist/              # 各仓视图允许清单（人类批准后生效）
│   ├── agents.md                    # Agent 与账号登记表
│   ├── repos.md                     # 项目仓库与属性登记表
│   ├── toolchain.md                 # 工具链基线与变更日志
│   ├── kb-endpoints.md              # 文档知识库外部端点/索引表坐标配置
│   ├── requirements.txt             # 通用 Python 依赖清单
│   ├── mcp-config.json / mcp-registry.md
│   ├── execution-enforcement.md     # L1/L2/L3 执行保障方案与 L1 原件
│   ├── project-AGENTS-hook.md       # 项目挂接块与验证模板
│   ├── new-agent-bootstrap.md       # 新 Agent 接入短提示词
│   ├── handoff-suspended-template.md # 挂起/解挂操作模板
│   ├── human-setup-checklist.md     # 人类初始化清单（非 Agent 必读）
│   ├── start-mcp.sh / start-mcp.bat
│   └── .gitignore.template
├── keys-checklist.md                # 本机 config/ 密钥存在性清单（不含密钥值）
├── tmp/                             # 本机临时区（不入 Git，按 agent/account/session 隔离）
└── config/                          # 本机密钥与凭据（不入 Git，人类手动分发）
```

### S2.2 Local Tools (`~/.agent-tools`)
本机物理执行环境根，不入 Git：
- `bin/`：工具区单文件二进制（加入 `PATH`，如 `gitleaks`、`lark-cli`）
- `venvs/<agent>/`：按 Agent 隔离的 Python 虚拟环境
- `hooks/`：全局 `core.hooksPath`（链式委托 gitleaks）
- `mcp/`：本机定制 MCP 源码与安装目录
- `cache/`：包管理器缓存（`pip/`、`npm/`）
- `run/`：运行态文件（`git.lock`、`tools-scan.stamp`、`self-check/`、PID/日志）
- `backups/`：技能覆盖前自动备份目录

### S2.3 Active Documents (`~/.agent-docs`)
- **定位与权威源**：`~/.agent-docs` 是独立私有 Git 仓 `agent-docs` 的工作副本，存放跨设备查看/编辑的**文档原件**（文本为主，允许格式见 `S2.3c`）。该仓是唯一权威源：`origin` = Gitee（主库、唯一拉取源），`backup` = GitHub（备份库）；仓库坐标登记于 `env/repos.md` 与 `env/kb-endpoints.md`。第三方同步工具（含原 WPS 企业盘）方案自 v3.0.7 废止，不得再用网盘、同步客户端或符号链接承载原件。
- **S2.3a 写入与提交（T2）**：修改一律走 Git，纪律同 `S5.1`：取 `git.lock`（`S3.5a`）→ `git pull --rebase origin main` → 落盘并过 `S2.3c` → 按 `S5.1c` 逐文件 `git add`、署名提交 → 在该仓内执行 `env/git-sync.sh` 双推并核对两个远端。禁 worktree、禁 `git add -f` 与 `--no-verify`、禁强推；发现他人未提交改动按 `R5` 停手。
- **S2.3b 单向只读分发**：NAS 镜像与飞书（云空间预览副本 + 多维表格索引）是 Git 的**单向只读分发目标**，只允许 `Git -> NAS / 飞书`：内容取自已推送的 `origin/main` 且先过 `S2.3c`。禁止在镜像或飞书内编辑，禁止任何反向回写或覆盖仓内文件。分发不传播删除、不用镜像删除参数，残留副本交人类 UI 清理（`R3`）。NAS 镜像用 `env/view-sync-publish.py` 发布；对外交付副本同为派生副本。实例端点见 `env/kb-endpoints.md`，操作细则见 `skills/official-doc/zhn-docs-kb/SKILL.md`，命名细则见 `skills/official-doc/zhn-docs-std/SKILL.md`。
- **S2.3c 三层过滤**：适用于本机提交、NAS/飞书分发、Git -> Drive 视图发布与云端接力审核，统一用 `env/docs-filter.py` 校验；任一层命中即阻断并报告人类，不得绕过，报告只列路径与规则名、不回显命中内容。
  1. **用户指定不同步**：仓根 `.docs-sync-ignore`（语法同 `.gitignore`，不用 `!` 反选）列出仅留本机的路径，默认内置 `local-private/`（本地私密文档专用目录）。含口令、凭据等敏感文件统一放入该目录，不以逐文件忽略行散落在各目录；放入或移入后，须在引用它的主文件中写一行 `私密文件位置：docs://local-private/<相对路径>（仅本机，不同步）`，只标位置、不摘录内容，文件再次移动时同步更新这一行。其每一行必须原样出现在该仓 `.gitignore`，所有分发脚本以它为准；命中路径不得进入 Git、镜像或云端。
  2. **敏感拦截（`R1`）**：文件名命中 `.env*`、`*.pem`、`*.key`、`*.p12`、`*.pfx`、`*secret*`、`*token*`、`*credential*`、`*password*`、`id_rsa*`（不分大小写），或内容命中私钥头、常见 Git/云平台令牌特征。
  3. **格式白名单与体积硬限**：允许文本与结构化格式（`.md` `.txt` `.json` `.ndjson` `.yaml` `.yml` `.toml` `.csv` `.svg` `.mmd` `.html` `.htm` `.conf` `.ini`）、脚本与代码（`.sh` `.py` `.ps1` `.bat` `.cmd` `.js` `.sql` `.kt` `.rs`，以及无后缀的脚本/配置文本）、图片 `.jpg` `.jpeg` `.png`、`.pdf` 与 Office 文档（`.docx` `.xlsx` `.pptx` `.doc` `.xls` `.ppt`）；单文件不超过 1 MB（1,048,576 字节）。文本类含空字节即拦截；Office 文件解包后同样过第 2 层，无法解包的拦截；`.pdf` 与图片内容无法扫描，入仓前由提交者确认不含凭据。其余后缀（`.zip`、`.7z`、`.mp4`、可执行文件等）与点文件一律拦截。`env/docs-filter.py` 内的清单须与本条一致。
- **S2.3d 附件外置**：白名单外的文件与超 1 MB 文件统一存 NAS 附件归档目录（`[spec/backup.md#S5.2]`），Markdown 中只写一行标准引用 `附件位置：nas://docs-assets/<相对路径>`，不内嵌、不入仓。
- **S2.3e 引用与删除**：记忆/交接中统一写 `docs://<相对 ~/.agent-docs 路径>`（文本约定，不写本机绝对路径）。仓内删除或改名只按人类明确指令以独立提交完成；`local-private/`、NAS、飞书与 Drive 上的物理删除一律交人类 UI（`R3`）。移动端读飞书只读副本或 Git 托管页面。
- **S2.3f 云端修改**：云端 Agent 只读 Drive 中的 docs 视图；修改经 `[spec/cloud-agent.md#S5.4]` 收件箱投递（`target_repo: agent-docs`），由接力机过 `S2.3c` 后应用。
