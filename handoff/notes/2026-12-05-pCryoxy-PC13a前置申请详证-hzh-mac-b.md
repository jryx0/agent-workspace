---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc13a
model: GPT-6 (Codex)
date: 2026-12-05
status: pending-dispatch-approval
---

# PC-13a 前置申请详证

## 证据基座

- 在临时裸仓只读核对 Gitee `origin/main`，确认为 `53bda7d64776cc42fd26d32d5603eda42b7283f4`。该提交的 `docs/02-任务卡总表.md:102–105` 中，PC-12a 已结卡，PC-13a 的依赖 PC-07、PC-14a 均完成，PC-13b 承接真实桌面集成。PC-12c 依赖 PC-13a 的平台无关能力，Android APK 签名、升级、回退和真机验收随 PC-12c。
- [《需求确认基线 v1.3》](../2026-11-23-pCryoxy-需求确认基线-v1.3-zhn-tbxg2iah-win.md) 第 95、97、99、181 行分别给出 REQ-17、REQ-18、REQ-19、G-03。[PC-12a 前置申请 A4](../2026-11-30-pCryoxy-PC12a依赖与边界前置申请-copilot-zhn-tbxg2iah-win.md) 及其 [详证 §6–7](2026-11-30-pCryoxy-PC12a依赖与边界前置申请-详证-copilot-zhn-tbxg2iah-win.md) 划分两域与原语复用。[PC00c/PC18a/PC12a 批复](../2026-11-30-pCryoxy-PC00c终审合入与PC18a-PC12a前置批复-zhn-tbxg2iah-win.md) 第 36 行批准 PC-12a 的 A4/A5，PC-13a 在此独立申请。
- [PC-12a 独立复验与合入](../2026-12-05-pCryoxy-PC12a复验结卡合入-2a7285d-zhn-tbxg2iah-win.md) 记录 Win/WSL 测试、四目标 Clippy，及生产热更待验范围。其结果作为回归基线。项目 `AGENTS.md`、`docs/BUILD.md`、`docs/05-架构决策记录-PC00c.md` 用于核对门禁、平台支持与运行模式。

## 1. 白名单、Cargo 和锁文件

默认白名单仅为 `crates/core-updater/src/{lib.rs,core_version.rs,core_version/tests.rs}`。当前 `lib.rs` 已明确预留 `core_version`，只申请添加模块声明和对应文档。采用现有 serde、serde_json、sha2、存储原语及标准库。根 `Cargo.toml`、crate `Cargo.toml`、`Cargo.lock` 均保持零 diff、外部包 0；若需新依赖或 feature 单独提交依赖及锁文件申请。

默认让 schema v1 锁继续提供静态稳定版基线，以独立的内部兼容输入表达已审组合。备选是在 `contracts/core-lock.json` 增加可选、带版本的 `compatibility` 区块，沿用已有字段及语义，记录目标 ABI/libc 证据、运行模式、所需控制协议/API、配置/IR 范围和来源证明引用。真要增加字段，须先核对 `plugin-xray/src/supervisor.rs`、Windows 打包脚本及其他消费者，并提交各目标的真实证据。缺项保持未批准，现有钉不得填占位值或被新候选覆盖。若需破坏性 schema 迁移，另案审查。

## 2. 与 PC-12a 共用原语

- `storage.rs` 中已有 Store 独占 OS 锁、私有目录、受限控制记录读写、临时文件 → flush → 同卷 replace → 父目录同步、不可覆盖目录发布、测试故障注入。核心自己的 root 为 `core/`，由宿主与 `geo/` 配置为同级独立根。宿主负责跨配置、Geo 和核心的串行化。
- 复用 `integrity::{DigestPin,verify,copy_hash,create_new,open_regular}`，用当前的长度与 SHA-256 原语约束输入，测试夹具按已有上限。现有 `unpack` 是 Geo 单成员 gzip 路径，Xray ZIP 和真实二进制暂存由 PC-13b 设计。若未来真实资产越过现有上限，先审批有界策略，Geo 默认值保持原样。
- `Store::clear_pending` 写死 `active.json.pending` 与 `transaction.json.pending`。本卡通过现有 `remove` 仅清核心自己的 `current.json.pending` / `transaction.json.pending`，对账后执行。首选无需改公共文件。若评审要求共用清理入口，备选仅在 `storage.rs` 新增按固定受控名称清理的内部方法，保留原入口与两个 Geo 名称和调用顺序，`geo.rs` 不动，Geo 全套及 scheduler 回归通过才送审。
- `core/` 不对 `geo/` 做清理。当前或上一可用快照需要的 Geo 版本通过注入引用由宿主持有，缺少持有能力时保留资产。核心本卡也只清理已证明由本次操作创建且无引用的暂存物。

## 3. 版本、ABI、桥与错误语义

| 数据来源 | 建议校验与证据缺口 |
|---|---|
| `contracts/core-lock.json` v1 | 稳定基线 Xray `v26.11.9` / `676eaf66f8f05d4d558ee7a74b4736623d3feeb9`，按仓库、渠道、tag、完整 commit、目标与资产钉匹配批准条目。版本按已审精确清单准入，避免按字符串序或硬把日期式 tag 当 SemVer。拒绝 latest、移动分支、重复目标或同一版本标识指向不同资产。回退只选受信且仍兼容的已保留项。 |
| 资产与宿主目标 | 用规范化 OS、arch、ABI 和 Linux libc 匹配宿主注入的能力。锁内 Windows `x86_64-msvc` 有归档和 `xray.exe` 两层钉；Linux `x86_64` 只有归档，ABI 为 `unknown`，`docs/BUILD.md:120–122` 未确认最低 libc。Linux 不据归档摘要放行可执行文件。拒绝缺目标、未知 ABI、必要 executable pin 或运行证据缺失。 |
| 桥和受控直连 | 核对运行模式后分开匹配。`docs/05-架构决策记录-PC00c.md` ADR-01 指定常规宿主直连官方 gRPC，使用 PC-07 支持矩阵与 PC-14a 宿主契约，核实必需服务、能力及 API。仅在受限桥模式核对 `bridge.name/version/protocol/xrayCommit/patchSet`、ABI 档位与实际能力，协议依据 `crates/plugin-xray/proto.lock`。现锁 `0.0.1/pcryoxy.bridge.v1`、`baseline-declared` 不能证明桥产物或运行兼容。 |
| 快照与运行观测 | 以已批准的 app/control API、配置/IR schema、Geo 版本与必需能力，匹配当前/回退快照和运行观测。现有 `CapabilitySummary` 已区分 coreVersion/coreCommit/bridgeVersion/bridgeProtocol/platform/arch/libc。切换前从已批准清单及宿主映射取证，启动之后仍检查运行报告与候选、配置 revision、操作标识一致。字段齐全、固定长度摘要、许可上限和路径隔离在任何变更之前验证。 |

对外复用 `plugin-sdk/src/public_dto.rs` 的既有 `ErrorCode`。畸形结构、越界或非法标识用 `InvalidInput`，明确不兼容或缺兼容证据用 `IncompatibleVersion`，预发布关闭用 `PermissionDenied`，未确认安装或回退用 `ConfirmationRequired`。摘要/长度或来源证明失败用 `IntegrityFailed`，运行模式无所需能力用 `UnsupportedCapability`，版本代次或快照 revision 竞态用 `RevisionConflict`。启动/连通性校验未通过、且已验证恢复旧状态时，记录 `RolledBack` 与 `PreflightFailed` 原因。回执超时先查询，未得到明确结果用 `DeadlineUnknown`，已发现或无法排除磁盘/运行态分歧时阻断并报 `DiskMemoryDiverged`；控制记录损坏、可用快照缺失或无法恢复用 `RepairRequired`。只返回固定原因，日志不含配置正文、凭据或发布 URL。

## 4. G-03 逐项请批

1. **范围**。建议按用户/安装范围显式开启，默认、设置缺失或读取失败时关闭。请选「一直开启至用户关闭」或「仅为当前已审 offer 开启」。开启只使候选可见和可选，安装另需一次明确确认，并在提交前重查开关及绑定的 offer。
2. **候选来源**。建议仅允固定、官方来源且由受信清单批准的 RC tag + commit + 目标钉；可选扩到命名明确、逐个审批的 beta。移动 tag、nightly、未审来源保持拒绝。新渠道证据缺失时没有可安装的预发布版本。
3. **信任证明**。请选「仅接受已验证的上游签名/证明」或「同时接受经审核团队签署的固定发行清单」。两种方案均需独立验证来源和密钥信任；仓库标签、HTTPS、单一 SHA-256 不等于证明。公开签名材料和可用性本轮未验证。
4. **兼容门槛**。建议预发布与 stable 共用版本、ABI、桥、快照硬门槛，并额外要求同目标预检、启动、连通与回退均有证据。请确认按目标单独批准，或桌面支持目标全部验证后开放；任何目标不允许绕过硬门槛。
5. **关闭后的行为**。建议立即停止提供/激活新预发布候选，现有运行暂保留，提示用户确认回到最近一套仍受信且兼容的稳定版本。备选是在维护窗口内按先前明确授权自动回稳。均保留可恢复快照并验证回退；没有合格稳定版本时显示需处置，不猜测替代版本。

以上均是审批选项，开关默认关闭与用户显式开启来自 REQ-17。实现前由人类逐项冻结策略。

## 5. 状态机与真实性边界

| 持久化或运行阶段 | 提案和失败处理 |
|---|---|
| 核对、暂存 | 私有 `core/staging/<operationId>/`，使用独占根与校验后的 ID，禁止越界、链接、reparse。分别要求已验证的来源证据，以及归档/可执行内容的精确大小和 SHA-256。PC-13a 只接收注入的来源验证器结果和有界文件输入，用测试夹具验证拒绝。快照由适配器持久化为受保护的对象，核心记录只保存快照 ID、revision、schema、摘要及 Geo 引用。 |
| 准备 | 同卷 flush 后发布 `core/versions/<versionId>/`，只允许全清单匹配且重新验真的同 ID 幂等复用。每次更新存版本与当次快照的配对，快照独立于二进制版本寿命。持久化 `transaction.json`，含操作 ID、基准代次、旧/候选配对、预期实例与验证范围。在任何运行变更前，确认回退资产、快照和引用均完整。 |
| 试运行 | 调用注入的预检、切换、查询和启动/连通性验证，核对实际加载版本、运行实例、配置 revision、快照及必需能力。候选验证期间磁盘 current 保持最后成功项。超时先查询实态，相同操作仅在能证实尚未应用时重试。事务写入后取消进入必须对账的区间。 |
| 成功落地 | 将 `current.json` 单次原子替换，记录 `current/lastGood` 和 `previous` 两代完整配对、代次与操作 ID。成功前 previous 保留原值，成功时 previous 才接收旧 current。验证持久化并复核 runtime 后退役 journal；清理失败保留事务，允许重启接续。对外成功仅在持久状态和 runtime 可证实一致后返回。 |
| 自动与手动回退 | 试运行或提交失败，用旧版本和它对应的已验证快照恢复，再验启动、连通性及运行观测，磁盘指针按实际提交结果恢复。手动回退使用同一事务路径、显式确认并复查当前兼容/信任策略。若无旧版本，首次安装失败保持未就绪且无 last-good；不能验证恢复时不报回退完成。 |
| 崩溃重启 | 验证 current/journal、版本文件、配对快照与代次。指针仍为旧值时以旧配对恢复；指针为完整提交的新值时核对运行态，必要时重新验证或用已验证的上一配对走恢复；首次未提交且无旧配对时只有证实无活跃候选才清理。读回不明、观测冲突或恢复失败时保留记录并阻止下一事务。按操作 ID 识别准确的所有权，保留 current、previous、journal 与活动读者的引用，重复对账结果一致。 |

原子性只覆盖同卷指针替换，进程和运行态靠事务对账。实际资产抽取、信任根分发、真实签名/证明验证、发布者密钥失效或吊销处理、平台权限与物理掉电实测，由 PC-13b 的适配器及其审批负责。PC-13a 将证明绑定至发行身份、目标、摘要及策略，真实证据未到时阻断真实候选，测试使用独立可控真实性结果。

## 6–7. 集成及公开契约边界

PC-13a 定义 crate 内部领域类型和注入的配置快照读取/持有、真实性、运行预检、切换、观察、验证和恢复接口。采用本地测试夹具，核心引擎不联网、不下载/解包/替换真实可执行程序、不拉起核心。PC-13b 接入 Windows/Linux 的维护窗口、用户确认、部署权限、真核生命周期和探测；现有 `plugin-xray/src/supervisor.rs` 仍以编译期锁查可执行钉，生产多版本接入需由 PC-13b 申请。

`engine-scheduler/src/download.rs` 的公开 `download_geo` 绑定 Xray-rules-dat、固定文件名与 Geo 策略，`transfer` 仍为 crate 私有。PC-13b 可另案申请受限的核心下载入口，内部复用 streaming size+1、总截止期、取消、重定向与内容编码控制。PC-13a 不调用或扩展它。REQ-19 的 APK 交付与真机验收归 PC-12c。

公共 `public_dto.rs`、ErrorCode、`.proto`、`generated.ts`、`proto.lock` 和描述符均零改动。现有 offer/确认/回退命令由 PC-13b 对接，无新增 RPC 或生成物。

## 8. 实施获批后的 L-CI

- 故障注入覆盖暂存创建、短写/超限、文件同步、内容发布 rename 和父目录同步、快照记录落盘、journal 的 write/sync/replace/directory、current 的同四点、journal retire 与清理/同步。每个失败点检查旧指针和快照可用性、是否阻断新事务、是否误删保留资产，并在新实例重启验证。
- 拒绝用例涵盖 version/tag/commit/架构/ABI/libc/桥/API/快照不匹配、未知/重复条目、包和可执行长度或哈希不同、哈希一致但真实性缺失、预发布默认关闭/显式关闭/开启后仍缺确认、确认后策略改变。
- 运行替身测试启动/连通失败、超时已生效/未生效/观测不明、旧快照回退验证失败、首次安装失败与重试、手动回退、同版本不同配置快照、并发写锁与 revision 竞态、journal 任一阶段中断后对账及重复对账。重启测试重新打开持久目录并重建/查询适配器状态。
- 在具备现有离线工具的 Win 与 WSL 执行 `cargo test -p core-updater -p engine-scheduler --locked --offline`。保留所有 PC-12a Geo 与下载回归，历史 Win 为 17+26、WSL 为 18+26，由这次实现重新实测。
- `RUSTUP_AUTO_INSTALL=0`。四目标 `x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-linux-android`、`x86_64-linux-android`，用既有 Win/WSL 及 NDK 配置，逐个运行 `cargo check -p core-updater -p engine-scheduler --all-targets --target <T> --locked --offline`、`cargo clippy -p core-updater -p engine-scheduler --all-targets --target <T> --locked --offline -- -D warnings`。Android 两项仅证明编译与 lint。正式实现送审再串行跑项目统一门禁与提交范围扫描，避免共享夹具冲突。
- 本轮实测仅为 T2 自检、主线读取、认领防撞和证据校核；未运行以上构建、测试与 check-all。
