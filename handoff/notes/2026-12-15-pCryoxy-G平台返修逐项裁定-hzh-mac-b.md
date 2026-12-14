---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按项目所有者会话标注）
---

# 04、06、08 · G 独立终审核对

承接[上轮裁定](2026-12-14-pCryoxy-G复核调度接力与平台返修-hzh-mac-b.md)及[Windows 接管设计 D-02](2026-12-14-pCryoxy-G正式设计裁定-hzh-mac-b.md)。共享仓从 71c48c5 核至 4591aa253e228600b173c5df37b0944c3b3b2b66。新增 06 设计 32d56a7、登记 c883869 和 08 回执 4591aa2。项目 Gitee main 仍为 60d5e50afa838354b187359e3d148775a651b08e，GitHub main 仍为 48ed4d081bc85d4fad689adf0be4d3f709cb5d55。两端 08 分支一致。以下均为原卡，认领及 doing 不变。

## 04 · PC-00b-mac1 尚未结卡

Gitee agent/codex/pc00b-mac1 仍为 1ff40abd8f21282abe992c44aac359c54a1b5ece。相对 Gitee main 仅 crates/secure-store/src/lib.rs，+27/-8。候选不是主干祖先。按卡号及 SHA 复核登记与交接，未见新增独立验收。沿用[上次专项签署](2026-12-14-pCryoxy-G返修五项裁定与对照试验-hzh-mac-b.md)的 4/4 与五目标严格 Clippy 通过。Mac 统一检查仍记录为 101，首个后继问题位于 runtime-host/src/host.rs:102。Mac 为开发支持，原作者冻结候选，不为此扩改 host.rs。

**接力给 Antigravity 独立终端。** 按 T2 核验上述 SHA 与当前基座，设置 RUSTUP_AUTO_INSTALL=0。Windows 原生跑 cargo test --locked --offline -p secure-store 和 tools/check-all.ps1 -GitRange 60d5e50..1ff40ab。核 Linux x86_64 GNU、Android arm64 及 x64 对应编译，标明交叉和原生。若主干变化，另核组合树。仅回报该版本、实际目标、命令、退出码、首错及未测项。02 的 Windows 报告不能替代本卡。齐备后送 G 终签，再由所有者决定集成。

## 06 · PC-14a-ready 设计 v4 部分采纳，暂不进入实施

[摘要](../2026-12-14-pCryoxy-PC14a-ready返修件v4-zhn-tbxg2iah-win.md)与[详证](2026-12-14-pCryoxy-PC14a-ready返修件v4详证-zhn-tbxg2iah-win.md)均声明尚未开工。远端也未见对应候选分支。以下以 60d5e50 为准。

**保留** 生产禁止外发验证流量、回环取证限测试、按真实凭据协商、探测入口独立、W24 切本地模式保留服务与 W25 旧链回滚后再停机恢复原值。采纳磁盘与注册表分别回读、失权不覆盖、主路径 25 秒加回滚预留 5 秒和停机取更早截止的设计目标。尚无计时或 Windows 实测签署。

### 三处必须修正的调用路径

1. **首次启动有循环依赖。** v4 详证 §2 以 scheduler.running()、拉取内核入站快照、status == Ready 和端口试绑为据。engine-scheduler/src/scheduler.rs:45–91、177–185 实际提供 core()、configure_inbounds 和 current_stamp，未提供所述运行及配置查询。plugin-xray/src/lib.rs:563–577 的 stamp 只读取实例，不能独证存活。host.rs:4975 先置 Starting，:5004 才置 Ready。:1268–1282 在非 Ready 时会停监听，:1970 在命令结束后才对账。按 v4 上述步骤，冷启无法先验链再发布。禁止临时发布 Ready 来通过检查。
   - 以 host.rs:1247–1263、recovery.rs:154–162 实际送入核心的配置为依据，逐代绑定外部地址、relay.rs:989–1010 重写后的内部端口、协议、凭据引用和启动回执。用独立的候选监听验证步骤，持有实际绑定的监听资源，核任务存活、转发目标、核心代次和协议应答。无法验证即不接管。不得保留凭据明文。不能将上一轮 sync 成功或通配地址 bind 失败当作证据。[Winsock bind](https://learn.microsoft.com/en-us/windows/win32/api/winsock2/nf-winsock2-bind) 还会因权限、网络等原因失败，relay.rs:1167–1186 也有只绑定回环的入口。
   - 生产 SOCKS 只做本地协商及所需认证，明确在哪一步中止以避免业务外发。HTTP 需要单列无外发的真实协议判据，无法证明时拒绝接管。v4 §3 将所有入口都发 SOCKS，与 HTTP 副入口冲突。受控测试按实际协议穿过业务入口，核 Mock 实际经手的核心代次、回显和零外发。覆盖 system_proxy.rs:24–31 向系统声明的主端口用途。HTTP CONNECT 依据 [RFC 9110 §9.3.6](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.6) 识别 2xx，不固定原因短语。W17 的 [SOCKS 01](https://www.rfc-editor.org/rfc/rfc1928.html#section-6) 是一般失败。测试中应同时证明本次实际命中的拒绝路径，仅有静态规则不足。
2. **旧端口保护与 S3 时序相冲突。** 摘要要求确认前不释放被指向的旧监听，S3 却写先拆旧再起新。relay.rs:1057–1076 会撤销目标不同的监听。host.rs:4608–4635 仅在运行中、系统代理、主端口改变时落 transition。同端口重建不能借此证明已经记录。旧外部端口须一直持有，切换间隙仅拒绝或由已验证旧链服务。若无法保留，先安全恢复并读回用户代理值，失败则停止破坏性动作。不得让新链未确认时接收被指向的流量。
   - W18 按 persistence.rs:150–160、265–285、336–343 的实际结构，用指针版本、配置、transition 和 recovery 共同辨认已提交、过渡中、缺失或不可读。注册表还可能为用户原值、外部值或不可读。同端口时新旧注册表值相同，不能仅按端口定方向。用同端口改认证、落盘报错但实际已写、过渡未清、用户抢改及不可读作反例。未决时撤就绪、保留必要恢复依据和端口保护、不猜方向。回旧链继续接管时只清过渡标记。
3. **停止请求被同一把锁挡住。** tauri-app/src/lib.rs:215–217 在持锁期间等待 dispatch，:536–537 先取同一把锁才能执行 stop_public。正在 S3 内部的代码无法直接看到另一个排队的 Stop。recovery.rs:166–167 和 plugin-xray/src/lib.rs:255–256 的 RPC、启动配置分别为 5 秒、20 秒，v4 所写 4 秒、15 秒只能是拟定上限。:860–891 还分为校验、拉起和控制就绪等待。仅在持锁函数内计算 min 不会让外部停机抢占，也不能保证后台任务已停止。
   - W22 应从请求到达时计时，证明阻塞阶段可接收取消、旧代不能晚到提交、停机与切换取更早截止、超时后保全依据。RollbackExhausted 可作内部原因，plugin-sdk/src/public_dto.rs:128–135 没有此公开错误码，使用现有固定错误映射。跨锁入口与 PC-18b-lock 对齐。

**原 06 会话下一步** 仅交一份短的接口差异和上述反例的预期结果，注明现有符号与拟新增符号。若四文件内无法覆盖，单列最小跨文件接口交 G 定界。无需重写 W1–W25。维持 host、relay、system_proxy、recovery 四文件及内联测试的原定边界，未批准实施或真实代理写入，与 PC-09-fix2 串行。

## 08 · PC-08a-linux1 二轮候选退修

[执行回执](../2026-12-14-pCryoxy-PC08a-linux1二轮返修回执-workbuddy-zhn-tbxg2iah-win.md)。两端 agent/workbuddy/pc08a-linux1 均为 2d823a2b65590d2bc0d2a73c60c0af6944dd41d2，树 986365f0267575bc918b9c0b11bffc9fcc92292e，直接父 fa98f9d9f02062d631eb728551c7dc05863e2512。相对父版 +771/-229，相对 60d5e50 +1333/-27。仅 crates/plugin-xray/src/{supervisor,capabilities}.rs 和 tests/linux_core.rs，未改 lib.rs、清单或核心锁。以下行号相对候选。

### 独立检查和对照

G 在 Mac arm64 用原始 git archive、Rust 1.100.0、RUSTUP_AUTO_INSTALL=0，未设置 PC07_XRAY_BIN。cargo fmt --all --check 返回 0。cargo test --locked --offline -p plugin-xray --lib 为 70 过、0 败、6 忽略。cargo clippy --locked --offline -p plugin-xray --all-targets --all-features --no-deps --target TARGET -- -D warnings 在 x86_64-unknown-linux-gnu、x86_64-pc-windows-msvc、aarch64-linux-android、x86_64-linux-android、aarch64-apple-darwin 均返回 0。git diff --check 60d5e50..2d823a2 及 gitleaks git --log-opts=60d5e50..2d823a2 --no-banner --redact . 均返回 0，区间两提交零命中。

以下使用第二份临时归档，抽取候选中的快照、run_conversion、读写辅助、载荷及路由解码函数，去掉测试所需的平台条件并适配模块路径。仅用本机管道和合成数据，无真实核心、锁值注入或系统代理操作。结果只说明所测函数在 Mac 夹具中的行为。两份归档均已清理。

| 对照 | 观察和裁定 |
|---|---|
| 4 MiB 输入，子进程不读、向 fd 2 写 1 字节后退出 0 | 返回 InvalidConfig。上轮误接收已修 |
| 退出 0 且输出无效字节 | 通道运送原字节，同份输出交给真实 ConvertedConfig::parse 返回 RpcError::Protocol。认可该样本的上层拒绝 |
| 4000 个出站 | 170905 字节，反序列化后数组长度 4000。上轮无效 JSON 已修 |
| 静默进程 450 ms，预算 40 ms | 三次观察约 42、154、180 ms，均返回 Unavailable，均早于自然退出。不能签署硬截止 |
| 连续 3 次超时，每次 60 ms，后代持有管道 1 秒 | 两次稳定对照中，进程线程数从 2 变为 5，最后一次返回再等 70 ms 仍为 5，持管者自然退出后回到 2 |
| 合成文件权限 0700，umask 022 | 快照为 0644，执行位 000。仅检查元数据 |
| 按锁定上游编码 user-socks 到 sys/reject | 原测试解码得到正确入站，但出站为空字符串 |

### 阻断项和接收条件

1. **快照不可执行，内容不可变性也未证明。** supervisor.rs:216–292 创建新文件，只复制内容，没有复制或设置执行位。[Rust 文件创建默认权限](https://doc.rust-lang.org/std/os/unix/fs/trait.OpenOptionsExt.html#tymethod.mode) 为 0666，[建目录](https://doc.rust-lang.org/std/os/unix/fs/trait.DirBuilderExt.html#tymethod.mode) 默认 0777，受 umask 限制。代码没有落实声称的 0700。标准 Linux 下[缺少执行权限会拒绝执行](https://man7.org/linux/man-pages/man2/execve.2.html)。即使后续批准 B1，正常启动、校验和转换也共用这个对象。
   - 认可 :362–375 对摘要错误和 proc 不可用直接返回类型化错误。删除文件名和关闭本进程写端无法证明校验至执行期间没有其他写入能力，参见 [Linux 内容封印与校验时序](https://man7.org/linux/man-pages/man2/memfd_create.2.html)。须证明最终执行对象的身份、可执行性及不可写边界，无法证明则拒绝。只补执行位不能结案。先用无敏感内容的原生 Linux 受控程序证明合法启动和拒绝时零创建。涉及依赖、unsafe 或公共接口先交最小选择与审批项。
2. **超时返回仍会留下工作线程。** :663–665 在 command 全量复核后才开始计时。:685–707 声称有在途计数，:728–749 实际丢弃两个线程句柄，未见计数实现。:754–757 忽略 kill 和 wait 结果。持管者未退出时，线程以及所持数据仍可留存。不能用接口提前返回替代回收完成。入口锚定总截止，覆盖校验、创建、输入、产物、等待和清理。验证持续持管、断管、静默、超限及等待失败下的回收结果、剩余在途数和重复调用上界。保留 :426–438 的既有同步输入风险单列。
3. **两类重要测试无法按预期取证。**
   - linux_core.rs:33–52、233–235、261–263 的测试镜像把出站字段设为 9。[锁定版本 RoutingRule 定义](https://raw.githubusercontent.com/XTLS/Xray-core/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/app/router/config.proto#L14-L43) 明确 tag 为 1，inbound_tag 为 8，protocol 为 9。复合及仅路由测试都会误读。按锁定定义修正并加独立线格式对照，不手改生成物。
   - :467–512 虽已 verify，仍按原路径直接启动。写完后 stdin 在本作用域仍打开，随后同步等待 stderr。锁定版[转换命令](https://raw.githubusercontent.com/XTLS/Xray-core/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/main/commands/all/convert/protobuf.go#L71-L98) 经[配置构建器](https://raw.githubusercontent.com/XTLS/Xray-core/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/infra/conf/serial/builder.go#L32-L38) 走 [stdin 读至 EOF](https://raw.githubusercontent.com/XTLS/Xray-core/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/main/confloader/external/external.go#L20-L36)。这会在主动断管前相互等待。本机受控读至 EOF 的对照中，保留输入端 250 ms 无应答，关闭后立即收到 1 字节并退出 0。须复用已验证的执行对象，明确关闭输入，限定全过程并保证失败清理。先用同载荷成功产物作对照，再证实进入写阶段、主动关闭、真实退出原因和回收。:101–125 仅靠 4000 节点无法保证耗时超过 500 ms，立即启动失败也能满足当前断言。
4. **核锁与能力门禁仍未齐。** 接受目标已收窄到 Linux x86_64、现有 capabilities() 在无 executable 时不列热转换。capabilities.rs:41–75 的公开常量仍在该目标为真，运行时只查钉值，落钉就会开放。supervisor.rs:1157–1167 又硬断言当前锁没有钉。须区分平台实现与已验收可用性，覆盖无钉、已钉未验、已验三种状态。未获批准前保持关闭。contracts/core-lock.json 当前只有 Linux ZIP 信息。独立终端核准实物并获批准后，在同一树上完成原生 Linux 全门禁、显式 linux_core、真实控制、更新、重放及 Windows 回归，再由 G 签署。回执称 8 个忽略项，本文件实际为 6 个，均有 ignore。作者 WSL 单测 79 过、6 忽略另计。

**原 08 会话下一步** 保留 2d823a2，先报 B5 可行边界和回收方案。按已授权范围定点修正，测试区分无锁机制、已批准同树真核和跨目标编译。不复制 WSL 工程、不临时注入钉值、不改真实代理。本次复审不新增产品推送、锁变更、主干写入或部署授权。

## 收尾

G 只写本轮交接、详证和项目记忆，未改产品工作树、全局规范或任务归属。04 的平台接力、06 的接口补正及 08 的机制验证相互独立。未获得原生证据的事项均保留待验证。
