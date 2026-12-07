---
title: pCryoxy 设立 PC-15a-ux6-fix1 修复卡 + 日志需求缺口裁定与 PC-21a 范围修订
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-opus-5.5
date: 2026-12-07 15:30 UTC+8
project: pCryoxy
base: origin/main 659839e
status: 修复卡已设立（todo，未认领）；PC-21a 卡面范围按人类 15:05 指令修订（todo，未认领）
---

# 1. 人类指令（2026-12-07 15:05）

> 1. 增加修复卡
> 2. 判断现有任务卡是否有：日志文件，包括系统本身的日志，以及访问网络日志分开，需要存放到本地 log 目录下。每日一个日志文件，默认保存 3 天。3 天前的日志启动时自动删除。

# 2. 设立修复卡 `PC-15a-ux6-fix1`（子卡，不计入主卡，不改主卡拓扑）

- 名称：便携数据迁移排除 WebView2 缓存、暂存原子落地与启动失败即退出
- 依赖：`PC-15a-ux6`、`PC-18b`（均 done）；状态 todo，未认领。
- 根因（已验证，详见 `2026-12-07-pCryoxy-Windows人工测试缺陷-便携迁移EBWebView-zhn-tbxg2iah-win.md`）：
  - `crates/tauri-app/src/portable.rs:157` 迁移 → `:306` `copy_tree_without_pointer` 整树复制，含 legacy `EBWebView`；
  - Tauri 2.12.7 `app.rs:2691-2693` 先按配置建窗口（WebView2 已启动并占用 `app_local_data_dir()\EBWebView`），`app.rs:2698` 才运行 `setup` → 复制时 os error 32；
  - `portable.rs:159` 仅 `created_portable` 时清理，预建 `data\` 失败留半截；`lib.rs:692` 失败后窗口仍在、State 未注册。
- 白名单：`crates/tauri-app/src/portable.rs`、`crates/tauri-app/src/lib.rs`、`crates/tauri-app/tauri.conf.json`（仅当改为 setup 内建窗以固定 WebView2 数据目录时）、`docs/BUILD.md`（便携迁移说明段）、`docs/02-任务卡总表.md`（仅在 PC-15a-ux 子卡表增本卡一行）。依赖、锁文件、公开 DTO、生成物、`runtime-host` 零改动。
- 验收要求：
  1. 迁移改白名单：仅 `state.pointer.json`、vault、`snapshots/`、`import-tickets/`、config DB 等状态项（作者列出精确清单并说明 `logs/` 是否迁移）；`EBWebView` 及任何浏览器缓存永不复制。
  2. 先复制到 `data\.migrating-<随机>`，校验后原子改名落位；任一失败无论 `data\` 是否预建都删除暂存，不留半截状态；不删除、不修改 legacy 源目录。
  3. WebView2 数据目录固定到便携根下独立子目录（如 `data\webview\`），不再落 `%LOCALAPPDATA%`；不得早于数据目录锁获取前写入 `data\` 其他位置（守住 C18 先锁后写）。
  4. 数据目录获取失败：弹框后进程以非零码退出，不留下无 State 的窗口。
  5. 回归测试：legacy 含被独占打开（share none）的 `EBWebView\lockfile` 时迁移成功且目标无 `EBWebView`；预建空 `data\` 下迁移失败后无残留；已有残留半截 `EBWebView` 的 `data\` 可正常迁移；原有 portable 测试全过。
  6. 门禁：`tools/check-all.ps1` 7/7 exit 0、区间 Gitleaks 0；`tools/build-windows.ps1` 产包后由作者在**隔离账户数据**（合成 legacy 目录，不复制人类真实配置）实跑首启，记录结果。
- 作者 / 审核：作者非 Anthropic（建议 antigravity 新会话，Gemini 4 Carbon (High)）；终审本调度（Anthropic）。优先级：最高，先于 PC-21a 运行时步，二者文件零重叠可并行。

# 3. 日志需求现状判定

| 需求项 | 现状（main 659839e） | 现有卡覆盖 |
|---|---|---|
| 系统日志与访问日志分开 | 已分开：`logs/runtime.log`（`persistence.rs:47`）与 `logs/access.jsonl`（`relay.rs:40`） | 已满足 |
| 存放本地 log 目录 | 便携形态 `data\logs\`（`persistence.rs:24,127`）；服务形态由 PC-10/19a 注入 | 已满足（目录名 `data\logs`） |
| 每日一个文件 | 否：`runtime.log` 单文件超 1 MiB 直接截断清空（`persistence.rs:25,58-60`）；`access.jsonl` 超 8 MiB 滚到单个 `.1` | 访问日志：PC-21a 有"按日期/大小滚动"；**系统日志：无任何卡覆盖** |
| 默认保留 3 天 | 否 | PC-21a 为 **7 天 / 1 GiB**（基线 v1.3 G-06）；系统日志无卡 |
| 启动删除过期日志 | 否 | PC-21a 有启动 `expired` 清理（仅访问日志）；系统日志无卡 |

结论：**部分覆盖**。访问日志由 PC-21a 承接但默认值与本指令冲突（7 天 → 3 天）；系统运行日志的按日落盘、保留与启动清理不在任何卡内。

# 4. 裁定登记与 PC-21a 范围修订

人类 15:05 指令视为对基线 v1.3 G-06 保留默认值的修订裁定（L-1）。调度按以下默认落实，人类可随时改：

- **L-1 保留**：两类日志默认保留 **3 个自然日（含当天，本地时区）**；启动时删除日期早于"今天−2"的日志文件；常驻进程跨日切换时同样执行一次。
- **L-2 每日一文件**：`logs/runtime-YYYY-MM-DD.log`、`logs/access-YYYY-MM-DD.jsonl`；不再按大小切段。
- **L-3 容量护栏（调度默认，待人类确认）**：保留 G-06 的 1 GiB 总上限作磁盘护栏；达到上限先删最旧的非当日文件，仍不足则当日停写并计入可见丢弃计数，不阻塞数据面。系统日志单条仍限 512 B。
- **L-4 不变项**：`core-access.log` 仍为中转文件，规则不变；`metadata` 模式、无实时 tail、`127.0.0.1`、clientIp 三项裁定（12-05 23:13）不变，clientIp 随行同寿命即改为 3 天。
- **L-5 旧文件**：首次启动时旧 `runtime.log`、`access.jsonl`、`access.jsonl.1` 按 mtime 归入对应日期或按保留期删除，具体方案由 PC-21a 申请提出并经批复。

PC-21a 卡面修订（作者在其分支更新 docs/02 第 101 行）：名称改为"本地结构化日志域与按日滚动存储引擎（系统运行日志 + 访问日志）"；范围增加 `runtime-host/src/persistence.rs` 的 `append_runtime_log` 与 `open_log_file`（PC-18b 已结卡，无冲突），两类日志共用同一按日滚动/保留/启动清理组件，但仍为两条独立文件流，访问日志管线保持 ADR-03 唯一有界异步队列；同步修订 `docs/05` ADR-03 §4 的"7 天"、`docs/BUILD.md:111,116`、`docs/01` G-06 备注。

# 5. 分发提示词

## A. 给 antigravity 新会话：PC-15a-ux6-fix1 实施

```text
【角色】PC-15a-ux6-fix1 作者 antigravity@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux6-fix1；模型 Gemini 4 Carbon (High)（终审是 Anthropic）；handoff 头写实际模型。
【背景】人类实测 main 659839e 的 Windows 便携包首启报"无法安全访问数据目录 (os error 32)"，UI 报 state not managed。根因与验收见 ~/.agent-shared/handoff/2026-12-07-pCryoxy-修复卡ux6-fix1与日志需求裁定-zhn-tbxg2iah-win.md §2 和 2026-12-07-pCryoxy-Windows人工测试缺陷-便携迁移EBWebView-zhn-tbxg2iah-win.md。
1. T2 开工：git.lock → git pull --rebase → bash ~/.agent-shared/env/startup-check.sh --project pCryoxy；查 suspended 与项目记忆无他人认领后追加认领行 doing。分支 agent/antigravity/pc15a-ux6-fix1，worktree ~/source/pCryoxy.wt/antigravity-pc15a-ux6-fix1，基座 origin/main。
2. 白名单严格按 §2；新增依赖、改锁文件/DTO/生成物/runtime-host 一律禁止，确需先申请。
3. 实现 §2 验收 1～5；固定 WebView2 数据目录若需改 tauri.conf.json（窗口改 setup 内创建），须保证数据目录锁先于任何 data\ 写入。
4. 测试只用合成临时目录，不读写人类真实 %LOCALAPPDATA%\com.pcryoxy.app 与 dist\ 下数据。
5. 门禁串行：开跑前确认本机含 WSL 无其他 cargo/rustc；RUSTUP_AUTO_INSTALL=0、离线；check-all.ps1 7/7 exit 0、区间 Gitleaks 0；build-windows.ps1（PC07_XRAY_BIN 指向 ~/.agent-tools/cache/pCryoxy/xray-v26.11.9-windows-64/xray.exe）产包，并在合成 legacy 下实跑首启两次（有/无预建 data\）记录结果。
6. 提交作者分支、写送审 handoff、追加记忆行、双远端同步；不自行合 main。回报 HEAD SHA；已验证/未验证分开写。
```

## B. 给 antigravity 新会话：PC-21a 前置申请（替换 12-05 版提示词 E）

```text
【角色】PC-21a 作者 antigravity@zhn-tbxg2iah-win~zhn-x-w#pc21a；模型 Gemini 4 Carbon (High)（终审是 Anthropic）；handoff 头写实际模型。
【人类裁定】(1) 12-05 23:13 clientIp：AccessLogDto 独立可选字段，仅非回环对端；随日志行同寿命；导出默认不含、确认时显式勾选才含；ADR-03 补来源地址隐私句。(2) 12-07 15:05 日志 L-1～L-5（见 ~/.agent-shared/handoff/2026-12-07-pCryoxy-修复卡ux6-fix1与日志需求裁定-zhn-tbxg2iah-win.md §4）：系统运行日志与访问日志分文件、logs/ 下每日一个文件、默认保留 3 个自然日、启动及跨日删除过期文件、1 GiB 总护栏。精确 DTO 由本调度代行 PC-02 所有者审批。
1. T2 开工：git.lock → pull --rebase → startup-check --project pCryoxy；查无他人认领后追加认领行 doing（仅前置申请）。计划分支 agent/antigravity/pc21a，worktree ~/source/pCryoxy.wt/antigravity-pc21a，批复后再建。
2. 读：上述 handoff §3/§4；docs/02 第 101 行；docs/05 ADR-03（约 212-227 行）；API Spec v1.3 日志契约增量 handoff；现状 persistence.rs:20-80、relay.rs:40 与写盘段、public_dto.rs:1071 附近、ui/src 的 connectionLog.ts。
3. 本轮只交前置申请，不编码。两步：
   契约步：public_dto.rs 精确增量（clientIp 字段名/类型/可选性/serde 名/IPv4、IPv6、IPv4 映射回环处理；保留天数默认 3 的配置表达）、两类日志磁盘格式与版本号、文件命名、旧 runtime.log/access.jsonl(.1) 兼容或迁移方案（L-5）、logs_export 含来源地址选项的契约形状（实现属 PC-21b）、docs/05/BUILD/docs/01 修订原文、生成物重生成命令与零漂移检查。
   运行时步：relay.rs 写盘段 + persistence.rs 的 append_runtime_log/open_log_file + 新的按日滚动/保留/清理共用组件；访问日志保持唯一有界队列、单 writer、PC-18a shutdown/drain/join；不得建第二套采集；清理只匹配本程序命名模式、不跟随链接、不删当前打开文件、失败可见不阻塞数据面。
4. 给出精确白名单、逐函数分界、测试矩阵：注入时钟覆盖跨日切换、保留 3 天边界（今天−2 保留/今天−3 删除）、启动清理、1 GiB 护栏下/等于/上、坏尾行与未知版本、磁盘满/权限失败/丢弃计数可见、旧 clear 不删磁盘历史、clientIp 回环不记/LAN 记、两类日志互不串写。
5. 不改 global/ 与共享仓历史权威正文；不手改 generated.ts/proto.lock；不新增依赖（需要就单列申请）。与 PC-15a-ux6-fix1 文件零重叠，可并行。
6. 提交申请 handoff 与记忆行，双远端同步。回报路径与 SHA；已验证/未验证分开写。
```

# 6. 已验证 / 未验证

- 已验证：Tauri 2.12.7 `app.rs:2691-2698` 窗口先于 setup；现有日志代码位置与行为（`persistence.rs:24-60`、`relay.rs:40-41`、`docs/BUILD.md:111,116`、`docs/05:216-227`）；PC-21a 无申请、无认领；修复卡编号在项目记忆中无冲突。
- 未验证：修复方案可行性（待作者实现与终审）；L-3 1 GiB 护栏与 L-1 计数口径为调度默认，待人类确认。

# 7. 增补（2026-12-07 15:15 UTC+8，调度）：任务卡索引已登记

- 调度已在主干登记：提交 `4f0e3d3`（父 `659839e`，仅 `docs/02-任务卡总表.md`，+7/-1），统一门禁 `check-all.ps1` 7/7 exit 0、Gitleaks 0；git.lock 内核对 `origin/main` 仍为 `659839e` 后普通快进推送，无 force。
  - 新增"人工测试修复子卡"表与 `PC-15a-ux6-fix1` 行（todo）。
  - `PC-21a` 行改名并改范围：系统运行日志 + 访问日志、每日一文件、默认 3 自然日、启动及跨日清理、1 GiB 护栏（待人类确认）。
- 修正 §2 白名单与 §4 末段、§5 A/B：两卡作者**基座改为 `origin/main` `4f0e3d3`**；`docs/02` 中本卡行已由调度登记，作者只改该行"状态"列（doing/done），不再新增行或改写 PC-21a 名称范围。