---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-opus-5.5（Anthropic）；PC-18b 逐项审阅由 OpenAI 子代理 gpt-6.2-sol 完成
date: 2026-12-05
status: dispatch-round-2
base: origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# pCryoxy 调度二轮：PC-18b 批复、PC-13a 改派、PC-21a 裁定、门禁卡设立

详证（PC-18b 抽查表、条件 C18-1～C18-7、各卡人工真实运行测试方法）：[notes](notes/2026-12-05-pCryoxy-PC18b批复详证与人工实测方法-zhn-tbxg2iah-win.md)。上轮：[PC-13a 批复](2026-12-05-pCryoxy-PC13a前置批复与首轮调度-zhn-tbxg2iah-win.md)。

## 1. 人类裁定登记（2026-12-05 23:13）

1. **PC-13a 改派**到 zhn-tbxg2iah-win 上的 Agent（上轮 §3.2 选项 A）。codex@hzh-mac-b 先释放认领，新作者再认领。**G-03 五子项仍未裁定**，新作者在补充批复前不编码。
2. **PC-21a 按建议**：①A `AccessLogDto` 加独立可选 `clientIp`（只记非回环对端）；②A 随日志行同寿命（7 天/1 GiB/启动清理 `expired`）；③A 导出默认不含，确认时显式勾选才包含。ADR-03 补隐私句：来源地址属本地敏感数据，不进 AI 上下文、遥测、崩溃上报、通用错误响应。此为方向裁定，精确 DTO 与 ADR 文本仍须 PC-02 所有者批准后才生成。
3. **设立门禁子卡 `PC-00b-gate1`**（卡面见 §3）。不增主卡、不改 41 张主卡依赖拓扑。

## 2. PC-18b 前置申请：附条件批准

申请文件当时未提交（R5，本会话不代提交），按磁盘字节审阅，哈希见详证 §1。作者须按原字节提交后才可开工。

- 白名单调整：增列 `tauri-app/src/portable.rs`、`daemon-server/src/ipc/windows.rs`（仅抽纯函数）、`Cargo.lock`（仅两本地包依赖边）；删 `tools/build-linux`。
- 裁定：L1（真实 FFI smoke 必需，做不到就停手回审）；认证证明 (b)；客户端模式文件/备份 B1；允许抽 232 纯函数；`--core-dir <dir>` 可用但不建立信任。
- 新增阻断级发现：`portable.rs:33-58` 取锁前已写目录/探针/迁移，须改为先取锁后写（C18-1）。凭据明文/替换类命令本卡在 IPC 上保持禁用（C18-2）。
- **终审必须由 OpenAI 系模型执行**（作者用过 Google、Anthropic）。

## 3. 门禁子卡 PC-00b-gate1（todo，未认领）

| 字段 | 内容 |
|---|---|
| 名称 | 本机门禁可靠性：secure-store 夹具锁全机唯一 + check-all 缺前端依赖即失败 |
| 依赖 | PC-00b、PC-03（均 done） |
| 白名单 | `crates/secure-store/src/tests.rs`、`tools/check-all.ps1`、`tools/check-all`、`docs/BUILD.md`；`docs/02-任务卡总表.md` 只新增本子卡一行（作者写 todo/doing，终审方改 done） |
| 不做 | 不改 secure-store 生产代码；不新增依赖；不加"跳过前端"开关；不扩成 Protobuf/gitleaks 缺失处理改造 |
| 问题 1 | `secure-store/src/tests.rs:17-25` 夹具锁在 `CARGO_MANIFEST_DIR/target/` 下，每个 worktree 一份；被保护的凭据条目（前缀 `pCryoxy/pc03-test/`）却是当前 OS 用户全局共享 → 两棵树并行测试会互删条目 |
| 要求 1 | 锁路径改为"同一 OS 用户、同一凭据作用域内唯一"，不依赖 worktree、PID、target-dir（例如用户级临时/本地数据目录下固定文件名）；所有共享/排他入口与子进程沿用同一锁；拒绝符号链接/重解析点；不删锁文件、不抢锁、不需管理员 |
| 问题 2 | `tools/check-all.ps1:76-78` 缺 `pnpm.cmd` 时自行 `corepack pnpm install`；`tools/check-all:33-46` 缺工具静默跳过仍可 exit 0 |
| 要求 2 | 两个脚本缺前端依赖时立即非零退出并提示"先取得授权再执行 `corepack pnpm install --frozen-lockfile --offline`"；不安装、不下载、不创建 `node_modules`；依赖齐全时行为不变 |
| 验收 | ① 两个独立 worktree 进程实测：排他阻塞、共享并存、持锁者退出后可再取（不凭路径字符串相等宣称通过）；② 隔离树缺依赖时两脚本非零、无安装、无 `node_modules`、下载 0；③ secure-store Win/WSL 测试、相关 Clippy、统一门禁 7/7 exit 0、区间 Gitleaks 0；④ 非作者厂商独立终审 |
| 流程 | 卡面已定，不另走前置申请；作者认领时在 handoff 写 ≤15 行设计说明（锁路径、跨平台差异）即可开工。完整门禁仍须串行 |

## 4. 实施顺序与 Agent/模型

| 顺序 | 卡 | Agent | 作者模型 | 终审厂商 | 说明 |
|---|---|---|---|---|---|
| 1 | PC-00b-gate1 | copilot 新会话（zhn-tbxg2iah-win） | OpenAI 中档（如 gpt-6.2-sol） | Anthropic（本调度） | 最小，先合入；与 PC-18b 仅 `docs/BUILD.md` 重叠，后合者 rebase |
| 1 | PC-18b | 现有 antigravity 会话 | Gemini 4 Carbon (High)，不再切 Claude | **OpenAI** | 申请提交后即可开工；与门禁卡并行编码 |
| 1 | PC-21a 契约步 | antigravity 新会话 | Gemini 4 Carbon (High) | Anthropic（本调度） | 先交精确契约申请；契约步只动 `public_dto.rs`/生成物/`docs/05`，与 PC-18b 不重叠 |
| 2 | PC-21a 运行时步 | 同上 | 同上 | 同上 | 等 PC-18b 合入后基于新 main |
| 待定 | PC-13a | copilot 新会话（zhn-tbxg2iah-win） | OpenAI 高档（如 gpt-6.2-sol 高推理） | Anthropic（本调度） | 先接手；G-03 裁定 + 补充批复后编码；只碰 `core-updater`，可与上述并行 |

全机任一时刻只跑一套完整门禁（`check-all`/全量 cargo test）；各作者开跑前确认 Windows 与 WSL 无其他 cargo/rustc。

## 5. 可直接粘贴的提示词

### A. 给 Mac codex：释放 PC-13a

```text
【角色】PC-13a 原申请作者收尾，沿用 codex@hzh-mac-b~hzh-mb-m#pc13a；handoff 头写实际模型。
【人类授权 2026-12-05 23:13】PC-13a 改派到 zhn-tbxg2iah-win 上的 Agent 实施。你本轮只交接并释放认领：不实施、不装工具、不部署。
1. T2 开工：取 git.lock，确认共享仓干净后 git pull --rebase origin main，跑 startup-check --project pCryoxy。共享仓有他人未提交改动且涉及 memory/projects/pCryoxy.md 就停手报告，不代提交。
2. 自查并如实写明：是否建过分支/worktree、有无代码提交或未提交修改。没有就写"仅前置申请，无实施产物"；有就只记路径/SHA/范围，不删除、不 rebase。
3. 新建转交 handoff：链接你的 PC-13a 申请与详证、调度批复 handoff/2026-12-05-pCryoxy-PC13a前置批复与首轮调度-zhn-tbxg2iah-win.md、调度二轮 handoff/2026-12-05-pCryoxy-调度二轮-PC18b批复-PC13a改派-PC21a裁定-门禁卡-zhn-tbxg2iah-win.md；列出你认为接手者必须知道的设计要点。
4. memory/projects/pCryoxy.md 只追加一行：PC-13a 原 doing（仅前置申请）已释放，转交 zhn-tbxg2iah-win，新作者待认领，G-03 仍待人类裁定。不改历史行、不改卡状态、不替新作者认领。
5. git diff 确认记忆文件只有你的追加行，逐文件 git add，提交后双远端同步。
回报：handoff 路径、共享仓提交 SHA；已验证/未验证分开写。
```

### B. 给 Windows copilot 新会话：接手 PC-13a

```text
【角色】PC-13a 新作者 copilot@zhn-tbxg2iah-win~zhn-x-w#pc13a；模型选 OpenAI 系高推理档（终审是 Anthropic，不得用 Claude）；每份 handoff 头写实际模型。
【人类授权 2026-12-05 23:13】PC-13a 从 Mac codex 改派给你。
1. T2 开工：git.lock → pull --rebase → startup-check --project pCryoxy。确认 memory/projects/pCryoxy.md 中 codex 已追加释放行；没有就停手，不认领。
2. 读：codex 的 PC-13a 申请与详证、转交 handoff；调度批复 handoff/notes/2026-12-05-pCryoxy-PC13a前置批复详证与待裁定清单-zhn-tbxg2iah-win.md（条件 C1-1～C8-4、G-03 选项表）；docs/02 第 104 行、docs/05、docs/BUILD.md。
3. 追加认领行：PC-13a doing（接手，待 G-03 补充批复）；计划分支 agent/copilot/pc13a、worktree ~/source/pCryoxy.wt/copilot-pc13a。
4. 写接手 handoff：逐条复核申请在 53bda7d（或最新 main）上的行号是否仍成立；对 C1-1～C8-4 逐条写实现方式；补 versionId 生成规则（须过 storage::valid_id）、core/control/current.json 写入顺序、崩溃恢复测试矩阵。G-03 只列你采纳的选项理由，不得自定。
5. 【停在这里】G-03 未经人类裁定、调度未出补充批复之前：不建分支、不建 worktree、不编码。
6. 补充批复下达后：白名单仅 crates/core-updater/src/{lib.rs,core_version.rs,core_version/tests.rs}；不改 Cargo 清单/锁、contracts、公开 DTO、Proto、生成物、storage/integrity；不调用 clear_pending，按名清理用 remove。送审前自跑 Win+WSL 测试、四目标严格 Clippy、tools/check-all.ps1 7/7 exit 0、区间 Gitleaks 0；完整门禁开跑前确认本机含 WSL 无其他 cargo/rustc。缺前端依赖不得自行安装，报调度。
回报：handoff 路径、共享仓 SHA；已验证/未验证分开写。
```

### C. 给 Windows copilot 新会话：实施 PC-00b-gate1

```text
【角色】PC-00b-gate1 作者 copilot@zhn-tbxg2iah-win~zhn-x-w#gate1；模型选 OpenAI 系中档（终审是 Anthropic，不得用 Claude）；handoff 头写实际模型。
【人类授权 2026-12-05 23:13】设立并实施门禁子卡。卡面全文见 ~/.agent-shared/handoff/2026-12-05-pCryoxy-调度二轮-PC18b批复-PC13a改派-PC21a裁定-门禁卡-zhn-tbxg2iah-win.md §3，以卡面为准。
1. T2 开工；确认项目记忆中已有调度设立本卡的行且无他人认领后追加认领行（doing）。分支 agent/copilot/pc00b-gate1，worktree ~/source/pCryoxy.wt/copilot-pc00b-gate1，基于最新 origin/main。
2. 白名单：crates/secure-store/src/tests.rs、tools/check-all.ps1、tools/check-all、docs/BUILD.md；docs/02-任务卡总表.md 只新增本子卡一行。其他文件一律不碰；不新增依赖；不改 secure-store 生产代码。
3. 认领 handoff 写 ≤15 行设计说明（锁文件位置、Windows/WSL 差异、为何不会与生产凭据冲突）后即可编码，无需等待批复。
4. 夹具锁：同一 OS 用户内全机唯一，不依赖 worktree/PID/target-dir；共享与排他入口、子进程同锁；拒绝链接/重解析点；不删锁文件、不抢锁、不要管理员。
5. check-all：两个脚本缺前端依赖时立即非零退出并提示需授权后执行 corepack pnpm install --frozen-lockfile --offline；不安装、不下载、不建 node_modules；依赖齐全时行为不变。不加跳过开关。
6. 验收证据：两个 worktree 的锁探针实测（排他阻塞/共享并存/持锁退出后可再取，贴时间戳）；隔离树缺依赖两脚本非零且无 node_modules；secure-store Win+WSL 测试、相关 Clippy、check-all.ps1 7/7 exit 0、区间 Gitleaks 0。完整门禁串行，开跑前确认本机含 WSL 无其他 cargo/rustc，不得结束他人进程。
7. 提交到作者分支并写送审 handoff、追加记忆行、双远端同步；不自行合 main。
回报：分支 HEAD SHA、handoff 路径；已验证/未验证分开写。
```

### D. 给现有 antigravity 会话：PC-18b 开工

```text
【角色不变】antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b。实施阶段全程用 Gemini 4 Carbon (High)，不要再切 Claude；如切换须在 handoff 写明各阶段模型。终审将由 OpenAI 系模型执行。
【调度批复】你的前置申请附条件批准，全文：~/.agent-shared/handoff/notes/2026-12-05-pCryoxy-PC18b批复详证与人工实测方法-zhn-tbxg2iah-win.md（C18-1～C18-7 逐条执行，§5.2 为人工测试场景）。
1. 先取 git.lock，把你的两份申请按原字节提交（批复按 SHA-256 前缀 2C293791F7F55AEF / 7F24F14C04C3A164 审阅，改了内容就须重新送审），只 add 这两个文件，双远端同步；追加记忆行：申请已提交、已获附条件批复、开始实施。
2. 建分支 agent/antigravity/pc18b 与 worktree ~/source/pCryoxy.wt/antigravity-pc18b，基于最新 origin/main。
3. 白名单按批复调整：增 tauri-app/src/portable.rs、daemon-server/src/ipc/windows.rs（只抽 232 纯判定函数）、Cargo.lock（只允许两本地包依赖边）；删 tools/build-linux。relay.rs 改 0 行；lib.rs ≤2 行。
4. 重点：C18-1 桌面先取锁后写，客户端/拒启路径零写入；C18-2 凭据明文/替换类命令在 IPC 上保持禁用；C18-3 确认 nonce 绑定、单次消费、等待期不持锁；C18-4 外部等待不进网关/宿主锁；C18-5 Linux 加载防 TOCTOU、4 个符号、真实 FFI smoke（WSL 离线构建不了夹具 .so 就停手回报，不自降 L2）；Linux 认证证明用 Go 测试客户端连 Rust 创建的同一实例。
5. 客户端模式下导入/备份整条工作流返回 UnsupportedCapability（B1），不得空成功或留孤儿票据。
6. 送审证据按 C18-6，另交人工测试包：源 SHA、pcryoxy.exe/pcryoxy-daemon.exe/xray.exe 的 SHA-256、你已实跑过的确切启动和停止命令，并自己先走一遍详证 §5.2 的 D1～D9，写明结果。
7. 完整门禁串行，开跑前确认本机含 WSL 无其他 cargo/rustc；缺前端依赖不得自行安装。若 PC-00b-gate1 先合入改了 docs/BUILD.md，你 rebase。
8. 提交到作者分支、写送审 handoff、追加记忆行、双远端同步；不自行合 main。回报 HEAD SHA；已验证/未验证分开写。
```

### E. 给 antigravity 新会话：PC-21a 前置申请

```text
【角色】PC-21a 作者 antigravity@zhn-tbxg2iah-win~zhn-x-w#pc21a；模型 Gemini 4 Carbon (High)（终审是 Anthropic）；handoff 头写实际模型。
【人类裁定 2026-12-05 23:13】①AccessLogDto 加独立可选 clientIp，只记非回环对端，sourceApp 无证据仍为 unknown，不得把 IP 当应用；②clientIp 随日志行同寿命（7 天/1 GiB/启动清理 expired）；③导出默认不含 clientIp，用户在确认时显式勾选才包含，缺选项或旧客户端一律不含。ADR-03 补一句：来源地址属本地敏感数据，不进 AI 上下文、遥测、崩溃上报和通用错误响应。这是方向裁定，精确字段与 ADR 文本须调度与 PC-02 所有者批准后才生成。
1. T2 开工：git.lock → pull --rebase → startup-check --project pCryoxy；检查项目记忆与 suspended 无他人认领，追加认领行 doing（仅前置申请）。计划分支 agent/antigravity/pc21a，worktree ~/source/pCryoxy.wt/antigravity-pc21a，批复后再建。
2. 读：docs/02 第 100 行、docs/05 ADR-03（约 212-227 行）、API Spec v1.3 日志契约增量 handoff、调度详证 handoff/notes/2026-12-05-pCryoxy-PC13a前置批复详证与待裁定清单-zhn-tbxg2iah-win.md §3.3 与 runtime-host 分界预案、PC-18b 批复详证 handoff/notes/2026-12-05-pCryoxy-PC18b批复详证与人工实测方法-zhn-tbxg2iah-win.md §3。现状参考 public_dto.rs:1071、relay.rs:86 与约 2150 行、ui/src 的 connectionLog.ts。
3. 本轮只交前置申请，不编码。拆两步：
   契约步：public_dto.rs 精确增量（字段名、类型、可选性、serde 名、IPv4/IPv6/IPv4 映射回环处理）、日志磁盘 JSONL schema 与版本号、旧 access.jsonl 兼容/迁移、logs_export 请求的"包含来源地址"选项与确认绑定的契约形状（命令实现属 PC-21b）、docs/05 新增条款原文、生成物重生成命令与零漂移检查。
   运行时步：relay.rs 日志写盘段（ConnectionLog/LogState/write_access_log）与新日志模块；保持唯一有界队列、单 writer、PC-18a 的 shutdown/drain/join；不得建第二套采集。host.rs/recovery.rs/windows.rs/persistence.rs 属 PC-18b，不碰；lib.rs ≤2 行。运行时步排在 PC-18b 合入之后。
4. 给出精确白名单、逐函数分界、测试矩阵（坏尾行、未知版本、7 天与 1 GiB 边界的下/等于/上、启动清理、磁盘满/权限失败/丢弃计数可见、旧 clear 不删磁盘历史、clientIp 回环不记/LAN 记）。7 天与 1 GiB 用合成数据与注入时钟验证。
5. 不改 global/ 与共享仓历史权威正文；不手改 generated.ts/proto.lock；不新增依赖（需要就单列申请）。
6. 提交申请 handoff 与记忆行，双远端同步。回报路径与 SHA；已验证/未验证分开写。
```

### F. PC-18b 终审（送审后再发，给 OpenAI 系模型的审核会话）

```text
【角色】PC-18b 独立终审，copilot@zhn-tbxg2iah-win~zhn-x-w#review；模型必须是 OpenAI 系（作者用过 Google、Anthropic）；handoff 头写实际模型。
【授权】按 handoff/notes/2026-12-05-pCryoxy-审核操作手册.md 独立复跑，不采信作者自述。审查树内允许 corepack pnpm install --frozen-lockfile --offline（下载数须为 0）。通过且统一门禁 7/7 exit 0 后结卡，快进推送 origin/main（禁 force），并把作者分支快进到同一提交。
逐条核对 PC-18b 批复详证 C18-1～C18-7 与白名单；实跑 thin_client 真实 Xray 集成、Win/WSL 测试、四目标 Clippy、WSL build-linux、禁入依赖树、Cargo.lock 外部包零变化、Gitleaks 区间 0。完整门禁串行。基座落后时：与新主干零文件重叠才可由你合并集成，否则退回作者 rebase。
不通过则出退回清单（根因 + 文件行号 + 修补要求）。完成后追加记忆、同步共享仓，向人类分开报已验证/未验证，并列出详证 §5.2 人工场景待人类执行。
```

## 6. 仍需人类裁定

1. **G-03 五子项**（阻塞 PC-13a 编码）。调度建议 ①A 按安装持久开关 ②A 仅官方 RC 逐个钉 ③C 与 stable 同机制评审入库（对外发布前复审）④A 按目标单独批准 ⑤A 关闭后提示用户确认回稳。回复"G-03 按建议"即可，调度随后出补充批复。
2. **PC-21a 契约的 PC-02 所有者**：请指定由谁代行 PC-02 所有者审批精确 DTO（建议本调度会话代行，人类在记忆里确认一句）。
3. PC-18b 相关（不阻塞开工）：凭据类命令何时可经 IPC 开放；便携弱 ACL 是否设兼容例外；B1 客户端模式导入/备份延期（默认接受）。
4. 预发布渠道对外准入门槛：PC-13a 只做内部注入策略；用户可见开关属后续契约增量（PC-13b/PC-15b），届时另报。

## 7. 已验证 / 未验证

已验证：`origin/main` 与主树均为 `53bda7d`，主树干净；PC-18b 认领已提交（`5683e10`），申请文件未提交，哈希如 §2；子代理抽查 20 项中 14 项一致、6 项不符或需修正，其中 `portable.rs:33-58` 先写后锁与 ABI 4 个导出由本会话复验；daemon 当前只有 `--data-dir`；门禁卡编号在项目记忆中无冲突。

未验证：PC-18b 的 Cargo.lock 实际差异、WSL 能否离线构建夹具 `.so`；任何卡的实现与测试；所有人工测试场景（未构建、未启动程序、未跑门禁）。
