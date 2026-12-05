---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: Claude（Anthropic；会话内读不到具体版本号，请人类按模型选择器补记）
date: 2026-12-05
status: pc13a-partially-approved-awaiting-human-rulings
---

# PC-13a 前置批复详证、待裁定清单与首轮调度建议

对应摘要：[PC-13a 前置批复与首轮调度](../2026-12-05-pCryoxy-PC13a前置批复与首轮调度-zhn-tbxg2iah-win.md)。
被批复申请：[PC-13a 前置申请](../2026-12-05-pCryoxy-PC13a前置申请-hzh-mac-b.md) 及其[详证](2026-12-05-pCryoxy-PC13a前置申请详证-hzh-mac-b.md)，作者 `codex@hzh-mac-b~hzh-mb-m#pc13a`，模型 GPT-6 (Codex)。审核方与作者厂商不同。

## 1. PC-13a 逐项批复

基座 `origin/main 53bda7d`。结论：第 1、2、3、5、6、7、8 项附条件批准；第 4 项（G-03）待人类裁定。**在 §3.1 与 §3.2 裁定并由本会话出补充批复之前，不建分支、不编码。**

| 项 | 结论 | 条件 |
|---|---|---|
| 1 文件与依赖 | 批准基线方案 | C1-1 白名单恰为 3 个文件：`crates/core-updater/src/lib.rs`（只加 `pub mod core_version;` 和文档注释）、`src/core_version.rs`、`src/core_version/tests.rs`。`storage.rs`、`integrity.rs`、`geo.rs`、`geo/tests.rs`、两级 `Cargo.toml`、`Cargo.lock`、`contracts/**` 零 diff，新增外部包 0。<br>C1-2 备选「`core-lock.json` 增 `compatibility` 区块」本卡不批准。该文件被 `plugin-xray/src/supervisor.rs:21` 编译期嵌入，属跨模块契约，须另案申请并附各目标真实证据。<br>C1-3 备选「`storage.rs` 新增清理入口」不批准。`Store::remove`（`storage.rs:227`）已能按名清理；`core_version` 不得调用写死 Geo 文件名的 `Store::clear_pending`（`storage.rs:220`）。<br>C1-4 稳定基线只读自 `contracts/core-lock.json`，Rust 里不再抄一份钉值。须有一条用真实锁文件的测试：Windows `x86_64-msvc` 通过；Linux `x86_64`（abi `unknown`、无 executable 钉）被拒；桥模式（`baseline-declared`）被拒；tag 与 commit 同 `plugin_xray::supervisor::pinned_upstream()` 一致。 |
| 2 复用 | 批准 | C2-1 `Store::open` 的既有布局是 `<root>/{writer.lock,control/,versions/,staging/}`，所以指针实际落在 `core/control/current.json`。蓝图 v0.3 第 406 行字面是 `core/current.json`。沿用 PC-12a 先例（`geo/control/active.json`），交付说明里写明实际路径，不得另建第二个指针文件，PC-13b 沿用。<br>C2-2 `versionId` 必须通过 `storage::valid_id`（ASCII 字母数字、`-`、`_`，不超过 96）。原始 tag `v26.11.9` 含 `.`，过不了。须给出由 tag、commit、目标确定性派生的规则并写入交付说明，PC-13b 会把它放进 `CoreRollbackRequest.versionId`。<br>C2-3 core 与 geo 各用独立根和各自的 `writer.lock`。core 引擎不读写 `geo/` 下任何文件，Geo 版本只以注入引用出现。 |
| 3 兼容清单与错误 | 批准 | C3-1 未知或缺证一律拒绝，不留默认放行分支。<br>C3-2 所列错误码在 `public_dto.rs:125-130` 均已存在；`RolledBack` 是 `OperationState`，按状态用。「预发布关闭」与路径安全拒绝都落到 `PermissionDenied`，内部须另设不公开的固定原因枚举加以区分，映射表写入交付说明供 PC-13b、PC-15b 继承。<br>C3-3 Android 只保证编译与 lint。引擎在 Android 运行模式下不得给出「可独立替换核心」的通过结果（REQ-19），默认 `UnsupportedCapability`，策略归 PC-12c。<br>C3-4 内部类型不泛用 `Debug`/`Serialize`；错误和记录不含配置正文、凭据、URL、绝对路径。 |
| 4 G-03 | 待人类裁定 | 见 §3.1。裁定前不写预发布策略相关类型。 |
| 5 持久化与回退 | 批准 | C5-1 提交顺序与蓝图 v0.3 §4 流程图字面不同：蓝图是「切 current 指针 → 验收 → 提交 last-good」，申请是「journal 记候选 → 验收 → 替换 `current.json`」。审核接受申请的顺序，理由是任意时刻崩溃 `current.json` 都指向已验证配对。作者须在交付说明里给出两者的对应关系，并补一条重启对账测试：候选已切换运行而 `current.json` 未提交时崩溃，重启后不得把候选当已提交，按旧配对恢复或报 `DiskMemoryDiverged`/`RepairRequired`。<br>C5-2 回退自身验证失败时保持拒绝、停止自动重试、保留事务记录并阻断下一事务（蓝图节点 M），要有测试。<br>C5-3 核心记录只存快照 ID、revision、schema、摘要、Geo 引用，不存配置正文和任何秘密。<br>C5-4 清理永不触及 current、previous、journal 所引用的版本目录和快照（REQ-18）。<br>C5-5 终审会做变异检查，至少覆盖：验证通过前就替换 current、previous 赋值时机、journal 退役时机、摘要一致但真实性缺失仍放行。 |
| 6 PC-13b 边界 | 批准 | PC-13a 拥有平台无关的持久化状态机（版本目录、`current.json`、journal），用替身验证。PC-13b 卡面的「不可变版本目录与 `current.json` 原子切指针……实测」指真实 Windows/Linux 上的接线和实测，不另建第二套指针机制。本卡不联网、不下载或解包真实资产、不拉起核心，测试夹具不含真实二进制。 |
| 7 公开契约零变更 | 批准，硬约束 | `public_dto.rs`、`.proto`、`generated.ts`、`proto.lock` 任一变化即退回。 |
| 8 L-CI | 批准 | C8-1 送审前作者实跑并在交接里附命令与结果：Win 与 WSL 的 `cargo test -p core-updater -p engine-scheduler --locked --offline`、四目标 check 与严格 Clippy、`tools/check-all.ps1 -GitRange 53bda7d..HEAD` 7/7 exit 0。未实测不得送审。实施环境见 §3.2。<br>C8-2 完整门禁串行，开跑前确认本机含 WSL 没有其他 cargo/rustc 进程。<br>C8-3 送审时 `git diff --stat 53bda7d..HEAD` 恰为 3 个白名单文件；UTF-8 无 BOM、LF；提交带 `Agent: codex` trailer，用 `git -c user.name=… -c user.email=…` 指定身份。<br>C8-4 主干推进后，与本卡文件零重叠由审核方合并集成，有重叠由作者 rebase。 |

## 2. 独立核实记录

已对照 `53bda7d` 源码核实，与申请一致：

- `core-updater/src/lib.rs:3` 预留 `core_version`；`Cargo.toml` 已有 serde、serde_json、sha2。
- `storage.rs`：`Store::open` 取 `writer.lock` 排他锁并建 `control/versions/staging`；`write` 走 `.pending` → sync → replace → 目录同步，四个故障点名为 `<name>:write|sync|replace|directory`；`clear_pending` 写死 `active.json.pending` 与 `transaction.json.pending`；`publish_directory` 目标已存在时拒绝。
- `integrity.rs`：`DigestPin`、`verify`、`copy_hash`、`create_new`、`open_regular` 存在，`MAX_ASSET_BYTES` 为 64 MiB，锁内最大资产 `xray.exe` 34,864,640 B 在上限内。
- `contracts/core-lock.json`：Xray `v26.11.9` / `676eaf66…`；Windows 有归档和 `xray.exe` 两层钉；Linux `x86_64` 只有归档、abi `unknown`；桥 `0.0.1` / `pcryoxy.bridge.v1` / `baseline-declared`。
- `docs/BUILD.md:120-122`：最低 glibc 待实测，Linux 资产 libc 兼容性未验证。
- `engine-scheduler/src/lib.rs:13` 只导出 `download_geo`，`transfer` 为 `pub(crate)`。
- `public_dto.rs`：`UpdatesCheck`、`UpdateApply`、`CoreRollback` 命令和 `UpdateOfferDto`、`CoreRollbackRequest` 已存在；`CapabilitySummary` 含 coreVersion、coreCommit、bridgeVersion、bridgeProtocol、libc。
- 需求基线 v1.3 第 95、97、99、181 行即 REQ-17、REQ-18、REQ-19、G-03；`docs/02` 第 102-105 行卡面与依赖状态如申请所述。
- 2026-11-30 批复 A4 确为 PC-13a 预留 `core_version`。

申请里没写、由本次核对补出的三点：指针实际路径（C2-1）、`valid_id` 对原始 tag 的限制（C2-2）、与蓝图流程图的顺序差异（C5-1）。

未验证：

- 上游 Xray-core 发行是否提供签名或证明材料。申请人自述未验证，本会话也没有联网核对。
- hzh-mac-b 上是否有 pCryoxy 克隆。该设备的工具清单（2026-12-05 14:16 扫描）没有 Rust，pnpm 未安装；申请称只在临时裸仓做了只读核对。
- 本轮没有运行任何构建或测试，批复只依据读代码和文档。

## 3. 待人类裁定

### 3.1 G-03 预发布渠道准入与兼容门槛（PC-13a 第 4 项）

蓝图和 API Spec 里没有预发布的既有设计，蓝图 v0.3 第 424 行只说「签名/可信发布清单为供应链方案提案，审核批准后实现」。五个子项都要定，**建议**一栏是调度方意见，不是结论。

| 子项 | 选项 | 影响 | 建议 |
|---|---|---|---|
| ① 开启范围 | A 按安装持久开启，直到用户关闭<br>B 只对当前已审 offer 开启 | A 的策略状态只有一个布尔值，将来的公开设置字段也最简单。B 要把开关绑到 offer，状态和 DTO 都更复杂；安装本来就另有一次确认，B 的额外保护有限。两者都是默认关、读不到设置按关闭处理。 | A |
| ② 候选来源 | A 只允许固定官方仓库的 RC，逐个钉 tag、commit、目标<br>B 在 A 之上加逐个审批的 beta | 移动 tag、nightly、未审来源两种方案都拒绝。B 多一类要审的候选，没有现实需求时只增加审查面。 | A |
| ③ 信任证明 | A 只认已验证的上游签名或证明<br>B 也认审核团队签署的固定发行清单<br>C 与 stable 同机制：候选的 tag、commit、逐目标大小和 SHA-256 经评审入库，评审合入即批准 | A：上游有无签名未验证，若没有则永远没有可安装的预发布，等同功能关闭。B：要新建签名密钥、保管与轮换流程，很可能要新增验签依赖，需另走密钥与依赖审批。C：现在就能落地，stable 目前也是这个信任根；它只证明「审核人核对过摘要」，不是发布者身份认证，对外说明时必须照实写。申请人只列了 A、B，C 是本会话补的。 | P0 仅内部使用阶段选 C，对外发布前复审时再评估 A 或 B |
| ④ 兼容门槛 | A 按目标单独批准<br>B 桌面支持目标全部验证后才开放 | 两者都与 stable 共用版本、ABI、桥、快照硬门槛，并额外要求同目标的预检、启动、连通、回退证据。Linux 目前连 stable 的 ABI 证据都没有，选 B 则 Windows 的预发布要一直等 Linux。 | A |
| ⑤ 关闭后处置 | A 停止提供新候选，在跑的预发布保留，提示用户确认回到最近的合格稳定版<br>B 在维护窗口内按事先授权自动回稳 | 切换核心会中断存量连接。REQ-18 的口径是「用户确认后安装」，B 需要一份事先授权的定义和界面。两者都要求没有合格稳定版时显示需处置，不猜替代版本。 | A |

关联提醒：`CoreSettingsDto`、`UpdatesCheckRequest`、`UpdateOfferDto` 现在都没有渠道或预发布字段。用户可见的开关以后要走公开契约增量，落在 PC-13b 或 PC-15b，届时另案交 PC-02 所有者和人类审批。PC-13a 只用内部注入策略表达，不动契约。①选 A 还是 B 会决定那次增量的形状。

### 3.2 PC-13a 在哪台设备上实施

卡面 L-CI 要求 Win 与 WSL 测试、四目标 Clippy 和统一门禁。上一份调度交接写明实施和门禁只能在 zhn-tbxg2iah-win 上做。

| 选项 | 影响 |
|---|---|
| A 改派到 zhn-tbxg2iah-win 上的 Agent 实施，codex 的申请作为设计输入 | 作者能自己跑全部 L-CI。需要 codex 追加放弃行或人类下改派指令，新作者重新认领。 |
| B 批准在 hzh-mac-b 的 `~/.agent-tools` 装 Rust 工具链和离线依赖缓存，codex 继续实施 | 属安装依赖，需人类批准并走工具链分卷。Mac 上只能跑 unix 路径的测试和交叉 check，Windows 专有路径（`MoveFileExW`、reparse 检查）作者测不到，Win 与 WSL 测试和统一门禁只能等终审时第一次跑，返修轮次大概率增加。 |
| C codex 只写代码不实测 | 违反 S7.2b「禁止目测过关」，不建议。 |

建议 A。

### 3.3 clientIp 与新日志 DTO（PC-21a，申请未到，先收裁定）

现状：`ConnectionLogEntry.clientIp`（可选，仅非回环对端）已由 PC-15a-ux7 进入公开 DTO 并写入 `access.jsonl`，人类 2026-12-05 批准。API v1.3 的 `AccessLogDto` 没有来源地址字段，`SourceAppKind` 只有 `windows_process`、`linux_process`、`linux_uid`、`unknown`。ADR-03 隐私条款和 REQ-35 都没有提到来源地址。

**① clientIp 是否进新 DTO、以什么形态进**

| 选项 | 影响 |
|---|---|
| A `AccessLogDto` 加独立可选字段 `clientIp` | 语义与 ux7 一致，旧行可直接迁移。查询和统计要不要支持按来源地址筛选、聚合须另定。 |
| B `SourceAppKind` 加一个局域网来源取值，地址放进 `sourceApp.value` | 不加字段，现有 `sourceApp` 筛选和 `groupBy: "app"` 自动覆盖。代价是把「来源设备」和「来源应用」混在一个维度里，同一连接不能同时表达两者。 |
| C 不进新 DTO，只留在旧的内存快照 | 落盘历史里不再有来源地址，局域网共享场景无法事后按设备归因；旧 `access.jsonl` 里已有的 `clientIp` 迁移时要丢弃。 |

**② 保留与清理**

| 选项 | 影响 |
|---|---|
| A 随日志行同寿命（7 天 / 1 GiB / 启动清理 `expired`） | 不需要单独机制。 |
| B 地址字段比日志行更早抹除 | 要对已封口日志段做改写或二次投影，与「清理不碰当前文件、封口段只删不改」的设计冲突，实现和验证成本高。 |

**③ 导出**

| 选项 | 影响 |
|---|---|
| A 导出默认不含来源地址，用户在确认时显式勾选才包含 | 默认最小暴露。确认界面和 `logs_export` 请求要多一个选项，属契约内容。 |
| B 导出照常包含 | 最简单。导出文件离开受 ACL 保护的日志目录后，内网地址随之流出。 |
| C 导出时掩码（如只留网段） | 保留粗粒度归因。掩码规则要冻结，IPv6 规则需另定。 |
| D 导出一律不含 | 导出文件里无法按设备归因。 |

建议：①A、②A、③A。无论选哪项，ADR-03 都要补一句：来源地址属本地敏感数据，只记非回环对端，不进 AI 上下文、遥测、崩溃上报和通用错误响应。ADR 修订和 DTO 冻结按 ADR-03 第 225 行还要 PC-02 所有者批准。

### 3.4 知悉项（不阻塞，有异议请指出）

- C5-1：PC-13a 的提交顺序与蓝图流程图字面不同，本会话按「保证更强」接受。若要求照蓝图字面实现，请告知。
- C2-1：指针路径用 `core/control/current.json`，与蓝图字面 `core/current.json` 不同，沿用 PC-12a 先例。

## 4. PC-18b 与 PC-21a：`runtime-host` 分界预案

两份申请都还没提交（项目记忆无认领行，`handoff/` 无文件），所以没有可对照的内容，下面只是预案，申请到了再定。

- PC-18a 已在 `relay.rs` 里加了 `shutdown`、drain、join（约第 286、391、1154 行）。PC-18b 需要的是接线，理论上可以不改 `relay.rs` 的写盘段。
- PC-21a 的落点是 `relay.rs` 的 `ConnectionLog`、`LogState`、`write_access_log`（约第 39-60、151-391 行），以及按 ADR-03 允许抽出的共享日志存储模块。日志命令归 PC-21b，PC-21a 理论上不需要动 `host.rs`。
- 预案分界：PC-18b 拥有 `host.rs`、`recovery.rs`、`windows.rs`、`persistence.rs` 和 `daemon-server`、`tauri-app`；PC-21a 拥有 `relay.rs` 写盘段、新日志存储模块、`public_dto.rs` 日志增量及生成物。`lib.rs` 双方各限一两行。
- 先后：PC-18b 在关键路径上（解锁 PC-10、PC-19a、PC-20），PC-21a 只解锁 PC-21b，而 PC-21b 还要等 PC-10、PC-19a、PC-20。所以 PC-18b 先合入；PC-21a 若与它有文件重叠，由 PC-21a 作者 rebase。
- PC-21a 可以分两步：先做契约审批（DTO 冻结与生成，要等 §3.3 裁定，不碰 `runtime-host`），与 PC-18b 并行；`runtime-host` 内的实现等 PC-18b 的 `runtime-host` 改动定型后再开始。

## 5. 实施顺序与 Agent、模型建议

可比数据很少：有模型标注的只有 PC-15a-ux7（作者 gpt-6.2-astra，一轮通过）和 PC-12a 复验（Gemini 4 Carbon (High)）。下表是在这点数据上的建议。

| 顺序 | 卡 | 建议 Agent | 模型 | 说明 |
|---|---|---|---|---|
| 1 | 门禁小卡（若立卡，见 §6） | zhn-tbxg2iah-win 上任一 Agent | 中档即可 | 改动小；先做能减少后面几张卡的门禁互相干扰。 |
| 2 | PC-18b | copilot@zhn-tbxg2iah-win 新会话 | OpenAI 最高推理档，可沿用 gpt-6.2-astra | 关键路径，跨 `daemon-server`、`runtime-host`、`tauri-app`，要 Win、WSL 和真实 Xray。 |
| 2（并行） | PC-13a | 待 §3.2 裁定；选 A 时建议 copilot@zhn-tbxg2iah-win 另一会话 | OpenAI 高档 | 只动 `core-updater`，与其他卡文件零重叠。 |
| 2（并行，仅契约步） | PC-21a | antigravity@zhn-tbxg2iah-win | Gemini 4 Carbon (High) | 契约步等 §3.3 裁定；实现步排在 PC-18b 之后。 |
| 终审 | 三张卡 | 本会话 | Claude（Anthropic） | 三张卡作者都不用 Anthropic 模型即满足不同厂商。 |

同一台机器上完整门禁必须串行，三张卡的作者和终审都在 zhn-tbxg2iah-win 上跑，建议同时在实施的卡不超过两张。

## 6. 门禁小卡提议（只提建议，是否立卡由人类定）

建议编号 `PC-00b-gate1`（PC-00b 是统一门禁卡），不新增依赖。

| 问题 | 证据 | 建议改法 |
|---|---|---|
| `secure-store` 测试夹具锁只在单个 worktree 内有效 | `crates/secure-store/src/tests.rs:17-25` 把锁文件放在 `CARGO_MANIFEST_DIR/target/pc03-native-fixture.lock`，每个 worktree 各一份；被保护的资源是当前用户的 Windows 凭据管理器条目（前缀 `pCryoxy/pc03-test/`，第 6 行），全用户共享。两个 worktree 同时跑测试时互不排斥，一方的清理会删掉另一方的凭据。 | 锁文件移到按用户唯一的固定位置（如用户临时目录下的固定文件名），与凭据管理器的作用域一致。 |
| `check-all.ps1` 缺前端依赖时自行安装 | `tools/check-all.ps1:76-78`：`node_modules\.bin\pnpm.cmd` 不存在就执行 `corepack pnpm install --frozen-lockfile --prefer-offline`，缓存不全时会联网下载。门禁脚本不该替调用者做需要授权的安装。 | 改为报错退出，提示先在获授权后执行 `corepack pnpm install --frozen-lockfile --offline`。 |
| （可选）`tools/check-all` 缺工具时静默跳过 | `tools/check-all:33-46`：没有 pnpm、`PROTOC`、gitleaks 时对应步骤直接跳过，脚本仍可 exit 0。 | 跳过时明确打印 SKIPPED，并提供严格模式，缺工具即失败。 |

预计改动文件：`crates/secure-store/src/tests.rs`、`tools/check-all.ps1`、`tools/check-all`、`docs/BUILD.md`。改完后两个 worktree 能否同时跑完整门禁，需要在卡内实测，现在不能预先保证。

## 7. 可粘贴提示词

### 7.1 追加给 PC-18b、PC-21a 前置申请人的一段

```text
【调度补充要求，2026-12-05】你的前置申请必须包含一张 crates/runtime-host 逐文件改动表：
文件 / 改动的函数或行段 / 改动目的 / 是否可以不改。
另一张卡（PC-18b 与 PC-21a 互为对方）也会动 runtime-host，批复时两张表会对照着看。
预设分界：PC-18b 拥有 host.rs、recovery.rs、windows.rs、persistence.rs 及 daemon-server、tauri-app；
PC-21a 拥有 relay.rs 的日志写盘段（ConnectionLog / LogState / write_access_log）、新抽出的日志存储模块、
public_dto.rs 的日志增量及其生成物；lib.rs 各限一两行。
要越过这条分界的，在表里单列并说明理由。PC-18b 先合入，PC-21a 如有文件重叠由 PC-21a 作者 rebase。
PC-21a 另须把申请拆成两步：契约步（DTO 冻结与生成，不碰 runtime-host）和实现步。
clientIp 是否进新日志 DTO、保留与导出策略由人类裁定，申请里只列选项和影响，不要自行假定结论。
申请阶段只读取证，不编码、不装依赖、不跑完整门禁。
```

### 7.2 给 PC-13a 申请人（codex）的回执

```text
PC-13a 前置申请已分项批复，见
~/.agent-shared/handoff/2026-12-05-pCryoxy-PC13a前置批复与首轮调度-zhn-tbxg2iah-win.md 及其 notes 详证。
第 1、2、3、5、6、7、8 项附条件批准，第 4 项（G-03）和实施设备待人类裁定。
裁定并出补充批复之前：不建分支、不建 worktree、不编码。
请先读批复条件 C1-1 至 C8-4，尤其 C2-1（指针实际路径）、C2-2（versionId 须过 valid_id）、
C5-1（与蓝图流程图的顺序对应关系），有异议在项目记忆追加一行说明。
```
