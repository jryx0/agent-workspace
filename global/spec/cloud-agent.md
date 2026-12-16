> **Source**: `global/rules.md` spec volume (v3.1.0, synced with `rules.md`)
> **Section**: `S5.4` (`S5.4a`, `S5.4b`, `S5.4c`, `S5.4f`)
> **Trigger**: 云端 Agent 参与项目开发、提交特性分支/PR、读取 Drive 视图、写 `cloud-inbox/` 批次或核验闭环时
> **Authority**: 与 `rules.md` 同等效力，受 `R4` 保护；修订见 `[spec/governance.md#S9]`。

## S5.4 Cloud Agent Drive Relay

> Git 为唯一权威，Google Drive 为受控交换视图。并发防冲突由**人类保证单写串行**：云端工作期间无其他 Agent 并行修改目标 Git 仓或共享仓。本卷含云端必读的 `S5.4a`-`S5.4c` 与 `S5.4f`；终端接力与回写（`S5.4d`、`S5.4e`、`S5.4g`）在 `[spec/cloud-relay.md#S5.4d]`。`R1-R5` 不可豁免。

### S5.4a Identity, Channels & Mandatory Pre-Work Gate
- **开工前硬门禁（必执行，不可豁免）**：云端 Agent 在生成任何代码/文档/交接草稿、写入 `cloud-inbox/` 或推送 `agent/<agent>/*` 分支前，**必须先在回复中提醒人类并等待人类明确确认「当前无其他 Agent 并行修改目标 Git 仓或共享仓」**；未获明确确认前仅允许只读分析或规划，严禁继续任何写入或交付动作。
- **双交付通道**：
  1. **GitHub / 云端编码分支/PR**：在已授权项目仓的 `agent/<agent>/<task>` 特性分支提交或发起 PR（严禁直推默认分支 `main`/`master` 或强推他人分支）。
  2. **Drive `cloud-inbox/` 或对话直出**：共享仓 `handoff/`/`memory/` 草稿、`agent-docs` 或未开通 GitHub 写权限的项目，投递至 `<drive-root>/cloud-inbox/` 或在对话中直接输出完整载荷。
- **Drive 视图映射与权限边界**：`<drive-root>/` 对应 `~/.agent-shared/` 根目录，入口为 `<drive-root>/global/rules.md`。`agent-docs` 与经批准的项目仓各有独立 Drive 只读视图根（无 `cloud-inbox/`）。**严禁修改、覆盖或删除任何只读视图文件（`R3`）**；唯一可写区是共享根的 `cloud-inbox/`。
- **身份与委派**：设备、账号三段式及 Agent 名须先登记于 `memory/devices/_devices.md` 与 `env/agents.md` 并经人类验收留痕后方可启用（`[spec/accounts.md#S3.8]`）。云端不授予独立认领、标 `done`/解挂、部署、宿主机命令或改 `global/` 权限（`R4`）。**显式委派豁免（`S3.5c`）**：终端认领行或人类在会话中明确委派已启用云端协同、且任务不在 `memory/suspended.md` 时，云端可在委派范围与白名单内产出交付物。

### S5.4b View Header (`.view-sync.txt`)
- `.view-sync.txt` 由终端接力运行 `env/view-sync-publish.py` 统一生成，禁止手改。
- 云端每次读取 Drive 视图先核对头部字段（`state`、`HEAD`、`sync_time`、`repo`、`rules_version`、`compact_lock`、`suspended`）：仅当 `state=ready`、`compact_lock=clear`、目标任务未挂起、身份已启用、委派有效且**人类已确认无并行改 Git** 时方可继续（无 24 小时视图时效硬阻断）。
- 视图若出现 `.compact-lock` 或 `state != ready` 无条件降级只读并报告阻塞。云端须在交接信息中如实记录所见 `HEAD` 与 `sync_time`，供终端落盘前核对最新基线。

### S5.4c Stage 1: Cloud Produce & Handoff
1. **首条输出与并发确认**：先执行受限 T2 自检（不可运行本机脚本；若编码沙箱跑过部分编译/单测须如实注明范围，不得替代终端实测），输出紧凑简报，并**停下请求人类明确确认无其他 Agent 并行修改 Git**：
   `Tier: T2 (cloud, <依据>) | Rules: <实际版本> | Identity: <身份或未启用>`
   `View/Lock: <ready|blocked|unknown>@<HEAD> (<sync_time>) / <锁状态> | Suspended: <相关防撞键>`
   `Parallel-Check: pending-human-confirm | Unverified: local-git-status, remote-freshness, live-locks, tools-scan, config, proxy | Alerts: <异常或none>`
2. **确认后交付**（严守 `R1-R5`，不写只读视图）：
   - **Git 特性分支 / PR**：从确认基线切出 `agent/<agent>/<task>`，严守文件白名单，提交/PR 说明写清 `project`、任务 ID、`author`、`base` commit、改动摘要与未验证项。
   - **Drive `cloud-inbox/` 批次**：仅在 `cloud-inbox/cr-YYYYMMDD-HHmm-<device>/` 新建文件（不复用旧批次）；完成后新建 `HANDOFF.md`（首行 `pending-git-sync`，头写 `target_repo: <仓名>`、`base: <目标仓HEAD>`、`project`、`author`，列载荷路径、操作 `add`/`append`/`replace`/`patch`、摘要与未验证项；SHA-256 可选，由接力机实算；若 Drive 将纯文本转为 `.gdoc` 须注明）。`target_repo: agent-docs` 须自查 `[spec/layout.md#S2.3c]`（仅白名单文本/脚本 ≤1 MB，不含二进制与密钥）。
   - **对话直出**：无 Drive 写权限时直接输出完整载荷、`handoff` 与记忆拟追加行。
3. **交接尾注**：回复末尾写 `Relay: <batch-id | branch/PR> | pending-git-sync | target: <repo> | base: <commit>`。

### S5.4f Closeout
- 终端完成本机实测、审核、合入与远端同步并由人类/终端告知结果后，本次协同闭环；需返修时另开新分支或新批次，不覆盖旧批次。
- Drive 上旧批次与过期副本的物理删除一律交人类 UI（`R3`）。
