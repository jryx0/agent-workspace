---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#g-review
model: GPT-6.3-astra xhigh（按所有者会话标注）
---

# G 独立复核 · 06 监听、08 转换回收与 09 接口

核至共享仓双端 46768dfe6869ae5b99d85195ce99fc7e8c7832b7。Gitee 产品 main d352ca21415422e0b6be6e140b9e6acd028a4e4c，GitHub main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55。两者保持原状。沿用[上次监听与转换裁决](2026-12-16-pCryoxy-G监听回归与转换回收及调度签名裁决-hzh-mac-b.md)。各卡维持 doing。以下区分候选原树复跑、隔离机制试验及作者回执。本次不签主干或正式平台门禁。

## 06 · 通过第一阶段 Mac 复审，冻结候选送独立 Windows 核验

[实施回执 ca27816](2026-12-16-pCryoxy-PC14a-ready第一阶段返修送审-hzh-mac-b.md)。本机 agent/codex/pc14a-ready 为 933845a70d7508533ddc39015fc536854b127bef，父 e99b8cde62275f71e94ffd903afedc6f2f80c05c，树 f38d9badce23e247a4b28d3f4e68d07191905951。相对父只改 crates/runtime-host/src/relay.rs，+405/−357。相对主干 +424/−6。文件 SHA-256 为 367da1e19f845fca4fc30bc720ff65e0550d151fe16f3e40c377fb69b29b4a2a。以下行号指候选 relay.rs。

- **常规生产路径恢复。** 1224–1241 登记连接与检查单向关闭信号共用一把短锁。1333–1344 拨号受取消约束，暂停点仅测试编译。2951–2964 的普通 new + sync 完成实际回环 SOCKS 握手及双向字节。原先默认拒绝普通连接的退化已消除。
- **换代隔离试验通过。** 2845–2948 的 Window 在旧连接确认排空且模拟代理恢复读回后才撤销绑定，验证监听结束后再重绑，旧通道不重新开放。2967–3096 覆盖 accept 前排队、验证失败回滚、检查后暂停拨号、长连接与排空超时。G 另在导出副本中叠加长连接及三轮同端口重绑，每轮关闭后不让出调度，连续写入 8 个旧请求。24 个均 EOF 或重置，受控上游只收到预期的流、验证和新请求，额外拨号 0。
- **正式停机仍待接线。** 1133–1142 原位轮询保留未完成任务。1146–1167 的生产 shutdown 仍先等清理再报超期。隔离试验给连接集放入受控未释放任务，截止 40 ms，152 ms 时仍未返回，释放后得到 DeadlineUnknown。它与测试夹具 2884–2892 的外层 timeout_at 不同。本次不将其记为有界停机通过。MockProxy、同端口重绑、代理所有权、验证和发布顺序都未在真实 Windows 接线上验收。后续须证明发布绑定与受验目标一致，未确认恢复时不撤绑定，不能直接把试验辅助逻辑当作生产接管。
- **后续边界。** 原卡保留 933845a 不续改。先做独立 Windows 复验。H/host.rs 与 H/recovery.rs 待 fix2 正式交还，插件交叉点按 08 交还顺序，最小适配差异获签后再接线。未授权真实系统代理操作。两端仍只有原 WorkBuddy 候选 e99b8cd。G 在 Mac 本地制作了单提交离线包 06-PC-14a-ready-933845a.bundle，依赖 e99b8cd，SHA-256 为 b4eb5bbe5019e768c2998161afb0fdb727254ab66b8262d6bd48425b1bb5a7b0。git bundle verify 已通过，未外发，未推产品分支。

## 08 · 七轮部分接受，回收和截止退修

交还 e320e7d 先于 Antigravity 接收 d8c864a，接收有效。[第七轮详证 46768df](2026-12-16-pCryoxy-PC08a-linux1七轮返修详证-zhn-tbxg2iah-win.md)。产品双端 agent/antigravity/pc08a-linux1 为 738c148c0da9fc74e3339ec60029f578dd981691，父 33cb8242f11378f5664544383374fbc207de2820，树 8b30ffaef0e679a33c553709eec4aba046eeff63。四文件 +1124/−927，清单、依赖、锁、rpc.rs 和系统策略无本轮差异。以下行号默认指 crates/plugin-xray/src/supervisor.rs。

**可保留。** 903–1000 的非阻塞管道与取消改善持续持管回收。全局成功记录及调用已删，772–786 解析一次，lib.rs 仍校验所需出站和路由，全局能力关闭。B5 私有封装、四印读回与摘要复核保留，1983–2141 新增运行中 ELF、封印失败及禁执行拒绝夹具。作者报告 WSL 库 100 过 7 忽略、linux_core 1 过 5 忽略、Windows 库 73 过 6 忽略。以上平台结果按作者证据收件。Linux 锁仍缺获批 executable，真核 5+1、控制更新、重放及独立原生联验均待补。不得注入摘要，B1 未批。

**G 隔离试验。** 在 Mac 用同版本 Rust 和现有编译依赖，提取原 SecretBuf、管道、协调、计数与回收代码，去除相应 Linux 编译条件，使用受控本机子进程。仅在指定位置加暂停点或使用候选已有故障开关。未运行 Linux ELF、真核或完整转换接口。各轮在观察后显式清收受控子进程。

| 独立检查 | 观测 |
|---|---|
| 三次 100 ms 预算，子进程另留 3.7 s 持管者 | 分别 116、133、104 ms 返回失败，每次工作计数与待回收数均 0。三持管者状态均为 S 时新请求返回两字节。接受旧持管阻断已解除，不据此签硬截止 |
| 旧回收线程取空后、清 active 前暂停，此时交入短命子进程再恢复 | 3/3 在 160 ms 后 pending=1、active=false、子进程状态 Z |
| 分别注入创建线程失败及 wait 失败，清故障后不再请求转换 | 各 3/3 在 250 ms 后仍 pending=1、active=false、状态 Z，显式 drain 后消失 |
| 20 ms 截止、子进程运行 100 ms，协调者到 250 ms 才进入原 wait_with_deadline | 3/3 返回成功状态。另在 run_conversion 读取完成后、进等待前暂停 90 ms，预算 50 ms，3/3 仍返回 Ok 两字节 |

### 必修项

1. **P1 回收责任会停在无人处理的队列。** 1059–1080 的入队和 1084–1101 的空队列退出没有同一个交接点。新入队看到 active 为真而退出，旧线程随后清标志，唤醒丢失。1066–1068、1105–1122 对创建或清理失败只留队或退线程。生产 drain_pending_reaps 唯一主动调用在 1230，测试 2801–2814、3238–3242 主动清队会掩盖空闲期停滞。修正交接竞态，定义创建失败和持续错误下的受监督清理、退避与容量上限，不能依赖下一次转换或让单条失败阻断后续对象。无新流量重现上述三组，证明直接子进程最终退出并回收。
2. **P1 过期成功。** 1398–1405 先取状态，只有未退出分支比较截止。1348–1391 在等待、写端汇报与 join 后没有最终复核，783–786 解析后也无复核。tests/linux_core.rs 175–178 的新增断言应保留，生产处理也须拒绝已过期的成功。使用同一绝对截止，明确清理责任并覆盖消费结果前、解析完成前的迟到。区分拒绝晚成功和保证所有清理按时返回。
3. **夹具收尾。** 2322–2334 拒绝普通非零和强杀的方向通过。2294 先从 guard 取出 Child 再在 2298、2309 对系统返回 expect，出错可能绕开守卫。2404–2407 也在接管前取管。把保护范围覆盖到实际确认退出，注入等待错误验证失败路径先清理。1209–1220 有界 join 到期时仍会丢下未完成句柄，须补该路径的可追踪退出证据，不能仅凭当前线程计数签署。

原接收会话 Antigravity 在同分支从 738c148 接续。第八轮需改文件限 X/supervisor.rs 与必要的 crates/plugin-xray/tests/linux_core.rs，X 代表 crates/plugin-xray/src。已接受的 lib.rs、capabilities.rs 差异冻结，不扩大 unsafe 或 B5 授权，不改其他代码。X/lib.rs 不自动转交。回执汇总修前后数据、完整 SHA、命令、退出码、失败及忽略项，送独立平台复验和 G 复审。

## 09 · fix1 冻结，fix2 B8 保持第二版退回

共享仓 d3f90e2 后至 46768df 仅见 08 的接收及送审，未见第三版签名件。Gitee fix1 仍为 e73dc5a，两端未见 fix2 产品分支。[第二版裁决](2026-12-16-pCryoxy-G复审PC09-fix2第二版接口签名-hzh-mac-b.md)继续生效。已复算 1378123 的当前轮 2 被拒、前轮 1 可过，无轮号结果重复计数。准备失败被抹成空闲，独占未覆盖实际工作退出。原 WorkBuddy 只补 B8 签名差异，未放行实施，不占 X/lib.rs。无需重跑冻结内核。

## G 自验记录

Mac arm64、Rust 1.100.0、RUSTUP_AUTO_INSTALL=0，候选按对应提交独立导出。以下为未加试验探针的原树结果。

| 核验 | 06 · 933845a | 08 · 738c148 |
|---|---|---|
| cargo fmt -p 包名 -- --check | 0 | 0 |
| cargo test --locked --offline | runtime-host --lib relay 20 过，全包 123 过、0 忽略 | plugin-xray --lib 73 过、6 忽略 |
| 严格 Clippy | Windows MSVC 目标 0。Mac 101，与 d352ca2 原树重跑同为 host.rs 102、113、1221 三项既有诊断 | Mac、Linux x64、Windows MSVC、Android arm64 四目标均 0 |
| git diff --check 与 gitleaks 区间 | e99b8cd..933845a 及 d352ca2..933845a 均过 | 33cb824..738c148 及 60d5e50..738c148 均过 |

严格检查命令为 `cargo clippy --locked --offline -p <包名> --all-targets --all-features --no-deps [--target <目标>] -- -D warnings`。06 原树 sh tools/check-all 在缺少本树 node_modules/.bin/pnpm 处退出 1。未安装依赖或借用其他树。Mac 检查不替代正式门禁。独立 Windows 核同一 SHA，跑 runtime-host 全包、六例（普通转发、积压换代、回滚、暂停拨号、长连接、绝对截止）、严格 Clippy 及 `pwsh -NoProfile -File tools/check-all.ps1 -GitRange d352ca2..933845a`。报告端口、上游计数、旧请求 EOF 或重置及所有失败和忽略项。未收到确切候选前不得以 e99b8cd 代测。
