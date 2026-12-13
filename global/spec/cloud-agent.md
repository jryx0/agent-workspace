> **Source**: `global/rules.md` spec volume (v3.0.14, synced with `rules.md`)
> **Section**: `S5.4` (`S5.4a`, `S5.4b`, `S5.4c`, `S5.4f`)
> **Trigger**: 云端 Agent 参与项目开发、提交特性分支/PR、读取 Drive 视图、写收件箱批次或核验闭环时
> **Authority**: 与 `rules.md` 同等效力，受 `R4` 保护；修订见 `[spec/governance.md#S9]`。

## S5.4 Cloud Agent Drive Relay

> Git 为唯一权威，Drive 为受控交换视图。支持双交付通道：1) 经授权的 GitHub/云端编码工具向项目 `agent/<agent>/*` 特性分支或 PR 提交；2) Drive `cloud-inbox/` 批次或对话直出交接。四阶段：云端产出 -> 终端实测审核与同步 -> Git 回写 Drive -> 云端核验闭环。`R1-R5` 不可豁免；非云端/接力会话不加载本卷。本卷只含云端必读的 `S5.4a`-`S5.4c` 与 `S5.4f`；终端接力、Git -> Drive 回写与故障恢复（`S5.4d`、`S5.4e`、`S5.4g`）在 `[spec/cloud-relay.md#S5.4d]`，云端不必加载，接力机两卷都读。

### S5.4a Identity, Mapping & Ownership
- 云端 Agent 可参与项目开发（产出源码、单测、项目文档、`handoff/` 草稿与 `memory/` 拟追加行），使用两类经人类授权的工具通道：1) 经授权的 GitHub/云端编码工具在项目 `agent/<agent>/<task>` 特性分支提交或发起 PR（严禁直推或改写默认分支 `main`/`master`，禁对他人分支强推，仍须经终端本机实测与独立终审）；2) 已授权的 Google Drive（`<drive-root>/cloud-inbox/`）或对话直出，用于共享仓 `handoff/`/`memory/` 草稿、`agent-docs` 及未开通 GitHub 写权限的项目。设备、账号三段式及 Agent 名须先登记于 `memory/devices/_devices.md` 与 `env/agents.md` 并通过启用验收，才可写入产出（`[spec/accounts.md#S3.8]`）。
- `<drive-root>/` 对应 `~/.agent-shared/` 根目录，**不是**其中的 `global/`；故规则入口为 `<drive-root>/global/rules.md`，本卷为 `<drive-root>/global/spec/cloud-agent.md`。Drive 根实例在设备表登记；映射文件读不到时按 `S0.1b` 停写，不自建原件。
- 已启用的云端 Gemini 可将获委派的项目产出按 S5.4c 写入 Google Drive，交指定终端拉取同步。Drive 唯一云端可写区是 `<drive-root>/cloud-inbox/`，`.view-sync.txt` 由终端接力或人类授权的 Colab 发布（`S5.4e`），二者不入 Git。Drive 挂载必须独立于共享仓与项目仓。设备表中以 `cloud-relay=yes`、`drive-mount`、允许清单（`S5.4e` 第 6 条）、验收状态登记接力能力，可有多台。
- **docs 视图**：文档仓 `agent-docs` 在 Drive 有独立的只读视图根（对应 `~/.agent-docs/`，自带 `repo: agent-docs` 的 `.view-sync.txt`，不设收件箱）。云端不得写入 docs 视图；对文档的任何修改一律投递到共享根的 `cloud-inbox/`（`S5.4c`），由接力机应用。
- **项目视图**：经人类批准发布源码的项目仓在 Drive 各有独立的只读视图根（自带 `repo: <项目名>` 的 `.view-sync.txt`，不设收件箱；清单与过滤见 `[spec/cloud-relay.md#S5.4e]`）。云端不得写入项目视图；已授权 GitHub/云端编码写权限的项目，云端可直接向 `agent/<agent>/<task>` 分支提交或发起 PR（禁直推默认分支）；未开通 GitHub 写权限的项目，改动以补丁或完整拟替换副本投递到共享根的 `cloud-inbox/`（`target_repo: <项目名>`，`base` 取该项目视图的 `HEAD`）或对话直出。视图不含二进制、超 1 MB 文件与清单排除的路径，视图中没有不代表仓内不存在。
- 每个 Drive 根同一时刻仅有**一个人类指定的活跃接力会话**处理批次或回写；换机先停原会话、核实未完成操作并等待同步。`CLAIM` 与 15 秒观察窗口不是分布式锁，`git.lock` 也只保护同机 Git。未确认排他执行不得落地。
- 首次启用按序验收：Drive 权限与独立目录 -> 允许清单批准 -> 首次标准回写且云端可见 -> Gemini 只读自检简报 -> 指针注入；全部通过后由人类确认，再将 `_devices.md`（`cloud-relay`/验收状态）与 `env/agents.md`（云端身份）改为已启用并在 `memory/org.md` 留痕。未留痕即视为未启用。身份登记仍不授予独立认领任务、标 `done`/解挂、部署、宿主机本地命令或修改 `global/` 规范权限（`R4`）。**显式委派豁免（`S3.5c`）**：当认领方终端在 `memory/projects/<项目>.md` 认领行中显式写明委派已启用云端协同产出（或由人类在会话中明确指令云端接入该已认领任务）且任务不在 `memory/suspended.md` 挂起表中时，云端不受 `S3.5c`「已有 `doing` 禁开工」限制，可在委派范围与文件白名单内产出代码、单测、项目文档、`handoff/` 草稿与 `memory/` 拟追加行。

### S5.4b Compact View Header
`.view-sync.txt` 是发布方生成的 UTF-8（无 BOM、LF）状态快照：第 1 行为单行状态行，其后为 YAML 状态头，文件清单在末尾；不复制规范、历史时间线、凭据或锁文件内容。字段契约如下（占位值必须替换为实测值）：

```yaml
# view-sync commit=<40 位 commit> time=<ISO-8601，含 +08:00> by=<terminal|colab> state=<ready|updating|blocked>
state: ready
HEAD: <完整 origin/main commit>
sync_time: <ISO-8601 时间，含 UTC+08:00>
by: <terminal|colab>
repo: <env/repos.md 登记仓名，本 Drive 根唯一>
rules_version: <实际规范版本>
compact_lock: clear
suspended:
  source: memory/suspended.md
  sha256: <该 commit 中源文件的 SHA-256>
  count: <Active Suspended Tasks 行数>
  ids: [<project/task-id>, ...]
publisher: <agent@device~account#session>
files:
  - path: <仓内相对路径>
    sha256: <发布内容的 SHA-256>
```

- 状态行以 `# view-sync ` 开头，字段为空格分隔的 `key=value`，顺序固定为 `commit` / `time` / `by` / `state`，值不含空格，且必须与 YAML 的 `HEAD` / `sync_time` / `by` / `state` 逐值一致；不一致或缺字段按 `state=blocked` 处理。云端可只读第 1 行做预检，`ready` 前仍按本节校验完整头。旧版键值快照（无状态行）一律视为 `blocked`，须按 `S5.4e` 由人类确认首次初始化后重发。
- `files` 列出本次发布的全部文件：`path` 为相对 `<drive-root>/` 的 POSIX 路径（`/` 分隔，无 `./`、绝对路径或 `..`），按 `path` 字节序升序、不重复；`sha256` 为 64 位小写十六进制。`.view-sync.txt` 自身和 `cloud-inbox/` 不入清单。终端与 Colab 必须按同一格式生成。
- `state` 仅 `ready` / `updating` / `blocked`；`compact_lock` 仅 `clear` / `locked` / `unknown`。锁状态由本机发布前实时检查 `.compact-lock` **是否存在**得出，非 Git 文件；`clear` 仅代表 `sync_time` 当时无锁，不是云端实时锁保证。
- `suspended` 只含活跃挂起防撞键与计数，不能解释成解挂授权；无法解析或与源文件 hash/计数不符即阻断发布。身份表、规范与相关记忆均须在允许清单中且可读取，核心文件缺失不能靠摘要替代。
- 此头支持**单文件快速预检**，不替代首次读取 `rules.md`、本卷和身份登记；任务上下文仍按 `S3.1d` 按需加载。同一会话只在版本/commit 变化时重载规则；切任务只补相关项目记忆及最近 1 份 handoff，不加载归档或扫描全部批次。

### S5.4c Stage 1: Cloud Produce & Handoff
1. 先读状态头（若使用 Drive 视图）：仅 `state=ready`、`compact_lock=clear`、身份已登记启用、任务未挂起且具备有效终端委派（`S5.4a`）即可继续；**取消 24 小时视图时效硬阻断**。状态非 `ready`、有锁、状态未知、身份未启用、未获委派或目标任务已挂起时降级只读；报告阻塞，不写批次或特性分支。视图中若另见 `.compact-lock`，无条件停写。云端仍须在交接信息中如实记录所见 `HEAD` 与 `sync_time`，供终端落盘前核对最新基线。
2. 按状态头或目标仓库基线核对规范版本和目标文件清单，读取所需分卷与任务上下文。云端只做受限 T2 自检，不能运行本机 `startup-check.sh` 或 `tools-scan.sh`；若云端编码沙箱运行了部分编译/单测，须如实注明沙箱命令与覆盖范围，不得替代终端本机实测与独立终审（`[spec/projects.md#S7.2b]`）。
3. 按授权通道交付产出（均严禁修改、覆盖、重命名或删除 Drive 只读视图，遵守 `R1-R5`）：
   - **Git 特性分支 / PR**：从最新确认基线切出 `agent/<agent>/<task>` 分支（严禁直推默认分支），严格遵守任务卡文件白名单，并在提交说明或 PR 描述中注明 `project`、任务 ID、`author`、`base` commit、改动摘要与未验证项。
   - **Drive `cloud-inbox/` 批次与对话直出**：仅在 `cloud-inbox/cr-YYYYMMDD-HHmm-<device>/`（UTC+8）**新建**文件（同分钟多批次加独立后缀防撞，旧批次名不复用）；Markdown、配置、中小文件优先给完整拟替换副本，记忆只给拟追加行。若 Drive 将纯文本自动转为 Google Docs（`.gdoc`），须在 `HANDOFF.md` 注明由接力机按纯文本导出。当前会话无 Drive 写入权限时，可直接在对话输出完整载荷、`handoff` 与记忆拟追加行。
4. 写完 `cloud-inbox/` 载荷后，最后新建 `HANDOFF.md`，首行严格为 `pending-git-sync`。其后按 `S3.4a` 记录 `project` / `author`，列批次 ID、创建时间、目标仓、目标仓基线 commit、每个载荷与目标的相对路径、操作（`add`/`append`/`replace`/`patch`）、改动摘要与未验证项；**SHA-256 为云端可选项，改由接力机在 `S5.4d` 实算核验**。项目基线须独立确认，不能使用共享仓 HEAD 代替。目标仓与基线在文件头写作 `target_repo: <登记仓名>` 与 `base: <commit>`。
   - **`target_repo: agent-docs`**：统一复用共享根 `cloud-inbox/`，不另设投递箱；`base` 取 docs 视图 `.view-sync.txt` 的 `HEAD`（该头须 `ready`）。载荷只能是完整拟替换或新建的文本文件（白名单中的文本与脚本类后缀），投递前按 `[spec/layout.md#S2.3c]` 自查：单文件不超过 1 MB、不含敏感内容、目标路径不在 `.docs-sync-ignore` 所列范围；附件只写 `nas://` 引用（`[spec/layout.md#S2.3d]`），不投递图片、Office 文档等二进制。
5. 每次批次或分支/PR 产出后，回复末尾写 `Relay: <batch-id | branch/PR> | pending-git-sync | target: <repo> | base: <commit>`，并列路径及摘要。这只是交接提示，不等于已通过本机门禁或已合入默认分支。

首条简报：
`Tier: T2 (cloud, <依据>) | Rules: <实际版本> | Identity: <身份或未启用>`
`View/Lock: <ready|blocked|unknown>@<HEAD> (<sync_time>) / <快照状态> | Suspended: <相关防撞键>`
`Unverified: local-git-status, remote-freshness, live-locks, tools-scan, config, proxy | Alerts: <异常或none>`

### S5.4f Stage 4: Cloud Verify & Close
- 云端收到接力提示后，只读核验最新回执、状态头、HEAD、版本与本批文件 hash；`applied` 回执和已发布新视图均确认才宣告四阶段闭环。经 `agent/<agent>/<task>` 分支或 PR 交付的项目开发，须待终端完成本机实测门禁、同步登记远端及共享仓 `handoff/`/`memory/`，并由人类/审核方合并至默认分支后宣告闭环。项目批次另核对项目分支 commit，不能以共享仓视图替代项目验证；`agent-docs` 批次另核对 docs 视图的 `HEAD` 与本批文件 hash。
- `pending-git-sync` 超过 24h 时，在下次本任务会话中告警；不得声称可离线持续监控。只读取本任务已知批次及其回执，不扫描全部历史收件箱。
- 已闭环批次、旧副本和 Drive 删除均由人类 UI 处理（`R3`）；被拒修正另开新批次，不改原批次。
- 回执结果取值为 `applied` / `partial` / `rejected` / `duplicate` / `partial-sync` / `blocked`；只有 `applied` 表示完整落地并已同步，其余一律视为未闭环，定义见 `[spec/cloud-relay.md#S5.4g]`。
