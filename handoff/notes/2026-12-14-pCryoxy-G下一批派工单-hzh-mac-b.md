---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（项目所有者在本会话确认）
---

# G 下一批派工单

**可立即启动的范围**　两张原作者返修，三张新实施卡，两张先提案卡。原作者在同一主树串行，其他终端须先完成防撞与认领。下列文本供调度复制，不代表已发送或已有人开工。G 不写实施代码，不做集成。文件权限与签署状态以同批正式任务矩阵和逐 SHA 终审单为准。

## 调度顺序

1. 封存 60d5e50 供独立集成。两张返修不叠加，分别与已签基座比对。
2. Windows 资源充足时并行 14a-ready、02-fix1 和 08a-linux1 的只读核对。先完成可复用的基线测量，再在同一设备跑构建。Mac 支持卡用独立树。
3. 后续 09-fix2 交 GLM-5.3 或新的 Mac Codex 实施会话，依据本轮测试覆盖、越界次数、一次复验结果调配。未见证据不得按模型名推定通过。Antigravity 核 Windows/Linux/Android，自己的契约实现移交独立验证者；云端 Gemini 只在新增需求争议、重新明确委派和白名单满足时介入。F 的委派不延续。Step5 2500 积分本轮不动用。

## PC-00c-audit · Mac Codex #audit 原作者 · 返修

> 你是 Mac Codex #audit 原作者，负责 pCryoxy PC-00c-audit。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 仅原作者在 agent/codex/pc00c-audit 从 2b6b635 续修，限 docs/{01-需求总表,02-任务卡总表,audit}.md 和 tools/check-cards.mjs。同步正式矩阵和有效状态，移除‘待设计’旧门槛，保留历史。检查 41 主卡身份、36 需求唯一、25 并 03、合法叶卡或显式别名、17 子卡与依赖。用 node tools/check-cards.mjs 验正常表，内存变异负测必须覆盖终审单三项漏检与环、重复、缺项、错误摘要。不得借改表给自己结卡。

## PC-09-fix1 · Mac Codex #audit 原作者 · 返修

> 你是 Mac Codex #audit 原作者，负责 pCryoxy PC-09-fix1。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 同一主树在审计返修提交并确认干净后切 agent/codex/pc09-fix1，从 558b37a 续修，限 crates/engine-scheduler/src/{health,scheduler}.rs。按正式设计 §3，保留五成功中位数、最近值和阈值，改为显式自动轮完整闭合，修复 Degraded 资格。把终审单两条反例写成先红后绿的内联回归，补 17/33、手动、取消、跨代、阈值和隔离。跑 cargo test --locked --offline -p engine-scheduler --lib 与同包严格 Clippy。超出模块边界先交接口提案，不用假轮号过关，不抢 fix2。

## PC-15b-perf1 · WorkBuddy · DeepSeek V4.1 Flash 1017 · 可认领

> 你是 WorkBuddy · DeepSeek V4.1 Flash 1017，负责 pCryoxy PC-15b-perf1。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 仅 tests/perf/baseline/**。按设计 §6 制作无新增依赖的离线驱动与样本说明。先验证本地受控小负载、次序交替、时间戳、失败分母和统计，再以固定版本 A、48ed4d0 B 收可复现基线，C 无合格对象时标未测。留原始匿名数据摘要和重放方法，禁止把查找微测外推为产品性能。受控机独占，无额外授权不发大流量、不占用户代理。

## PC-00b-mac1 · Mac Codex 独立实施会话，非 G · 可认领

> 你是 Mac Codex 独立实施会话，非 G，负责 pCryoxy PC-00b-mac1。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 只改 crates/secure-store/src/lib.rs 中 Platform::backend。先 cargo check --locked --offline -p secure-store 记录基线，再在非支持平台按值穷尽空枚举，保持原返回类型和 Windows/Linux/Android 后端、调用点和凭据语义。禁假后端、panic、unsafe、依赖和宽泛屏蔽。复跑 check、fmt、Clippy 与 sh tools/check-all，首个后继错误单列。提交精确版本交 Antigravity 核三目标编译与 Windows 原生回归。

## PC-02-fix1 · Antigravity 独立契约实施会话 · 可认领，先交生成方案

> 你是 Antigravity 独立契约实施会话，负责 pCryoxy PC-02-fix1。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 按照矩阵 02-fix1 行，先报 Command::ALL、两属性 24/20 对 21/17 及六处差异、生成路径和锁更新边界。获契约和锁负责人核准后，仅从现有 Rust 分类导出全部命令元数据，替换前端手写集合。只自动刷新 typescript.files 已有三摘要，禁止手改生成物或协议闭包。跑 cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --check ui/src/api/generated.ts、node tools/check-proto.mjs "$PROTOC"（指向已锁 protoc）、node --test tests/contracts/command-flags.test.mjs，二次生成零漂移。逐命令核 null revision、写冲突和错误，交不同会话独立复验。

## PC-14a-ready · WorkBuddy · GLM-5.3 · 可认领

> 你是 WorkBuddy · GLM-5.3，负责 pCryoxy PC-14a-ready。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 只改 crates/runtime-host/src/{host,relay,system_proxy,recovery}.rs。对 host.rs:4993、1970、1268 和 relay.rs:1031 做生产路径图。用模拟系统代理与受控回环夹具证明先有可用入口再接管。覆盖冷启、运行中换端口、部分绑定、旧链保留、外部改值、崩溃重启和落盘失败。先验 cargo test --locked --offline -p runtime-host，再验 Windows 全门禁。不得写真实系统代理，勿抢 Linux 装配或把 SCM 带入。

## PC-08a-linux1 · WorkBuddy · GLM-5.2 · 可认领，第一步只读提案

> 你是 WorkBuddy · GLM-5.2，负责 pCryoxy PC-08a-linux1。先按本机映射执行 T2，读项目 AGENTS、BUILD 和共享仓 2026-12-14 G 正式设计、任务矩阵、三候选终审。持锁同步并按 ID 查挂起和全文件认领，核最新远端 SHA。冲突停该卡。新卡先登记 doing 再用 agent/<agent>/<card-id> 独立树，已有 doing 限原作者。RUSTUP_AUTO_INSTALL=0，先验基线。禁越界、代签、合并、部署及重启旧轮。实施提交须按目标跑 tools/check-all.ps1 或 sh tools/check-all、专项与基座至候选 gitleaks，缺证标明。按规范推单卡分支，回报一次，含角色、设备、模型、时间、完整 SHA、差异、命令、退出码、证据、未测项与下一责任人。 限定 crates/plugin-xray/src/{supervisor,lib}.rs、crates/plugin-xray/tests/linux_core.rs 及待批 contracts/core-lock.json。先核已有 Linux ZIP 摘要及可信离线实物，交可执行文件路径、尺寸、摘要、目标和私有转换设计，列越权、替换、超时、输出超限、失败清理、真实控制与重放用例。缺实物不填钉；锁与设计未批不落代码。之后按批准范围验 cargo test --locked --offline -p plugin-xray、Linux 完整门禁与真核连通，不动 a33be1b、虚机及 daemon。

## PC-15a-perf1 · Mac Codex 独立集成会话 · 待集成

> 你只负责 pCryoxy PC-15a-perf1 的集成核对，非 G、非实施作者。T2 同步，读 AGENTS、BUILD、G 终审和矩阵，核实原作者、独立集成职责与操作权限，不重复认领 doing。以 48ed4d081bc85d4fad689adf0be4d3f709cb5d55 为父，核对远端提交 60d5e50afa838354b187359e3d148775a651b08e 和三文件清单。仅此版本通过，禁止混入其他候选。精确 SHA 复用 D 的 Windows 7/7 及专项、G 的响应式对照，基座前移需验证组合树，冲突或新 SHA 送 G 重审。按授权流程合入，缺权仅交核对结果，禁止强推、改代码或部署。仅在验证远端 main 包含签署提交后登记 done，附全 SHA、区间扫描、未测项及证据路径。
