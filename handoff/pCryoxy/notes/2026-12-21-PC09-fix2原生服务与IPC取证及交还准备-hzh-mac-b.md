---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · 09 冻结树原生服务、IPC 与生产联验证据盘点

交 #g-review。依据 [G 1ed8ccb](2026-12-20-G复审08原生复验与09重启修复-hzh-mac-b.md)、[d9f6afe](2026-12-20-PC09-fix2重启双操作归属与事件溢出复验-hzh-mac-b.md)及[逐轮输出](2026-12-20-PC09-fix2重启归属与溢出逐轮输出-hzh-mac-b.md)。P1 三项及 P2 一项已通过，保持原签署范围。仅汇总及核门禁，未接管平台执行。09 doing，06 冻结，H 未交还。[B2 草案](2026-12-21-PC09-fix2宿主两文件B2交还草案-hzh-mac-b.md) 单列。

## 版本与本轮实测

12 月 21 日 Mac 直连，持锁同步前后共享仓两端 main 同为 1ed8ccbfb1c4cff2393811574838b4fe8e55941d。挂起仅 prnmgt S2、S3。核对项目认领、最新交接及两端提交，检索 250deec、913810a 仅见 09 原送审、输出、G 复审与项目记忆。未见本树平台回执。沿用 a5513e5，无认领变更。

- Gitee agent/codex/pc09-fix2 250deecfadb2354e54d512e56c542f1e030e65ad，唯一父 dd024e900dea8917831ae95d1b3c05e83b1b7ca4，树 55a149c91484453a2364a826cbe865c3e6a43d2e。main d352ca21415422e0b6be6e140b9e6acd028a4e4c。与 G 基线无差额。
- 在独立临时对象目录以本地产品对象只读供源，git merge-tree --write-tree 250deec d352ca2 退出 0，得 913810acdd328babb22c41e23ea30815c41634cc。git diff --check d352ca2 913810a 退出 0。用 git archive 解出临时树。相对纯分支共 8 文件 +482/−86，crates 内仅 secure-store/src/lib.rs，余为文档、卡检查及前端健康索引相关。没有合并提交。
- Darwin arm64，Git 2.54.0 (Apple Git-157)，rustc 1.100.0 (0ef1bc386)，cargo 1.100.0 (3acc79c0c)，Node v24.22.3。RUSTUP_AUTO_INSTALL=0，CARGO_NET_OFFLINE=true。本轮仅于全新组合树根执行 sh tools/check-all，退出 1。原始输出如下。

```text
缺少本工作树的前端依赖：node_modules/.bin/pnpm。先取得授权再执行 corepack pnpm install --frozen-lockfile --offline。若缺少 Node.js，也须先取得工具准备授权。
```

可由同树无 node_modules 的新归档复现。脚本在前端前置检查返回，后续构建、测试和 lint 未启动，无测试计数。前后文件清单相同，无 node_modules 或 target，临时归档与对象目录已回收。未安装、借用他树依赖、开启 IPC、执行核心、发出探测请求、部署或写产品。上轮纯分支 Mac secure-store/src/lib.rs 第 132 行 E0004 属历史阻断，本次未重跑。

供两平台核对的组合树 SHA-256，按 git show 913810a:相对路径的原始字节计算。换树时先报提交、父链和差额。

| 文件 | SHA-256 |
|---|---|
| Cargo.lock | e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78 |
| crates/runtime-host/src/host.rs | 6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7 |
| crates/runtime-host/src/recovery.rs | 715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c |
| crates/daemon-server/src/gateway.rs | bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9 |
| crates/daemon-server/src/service.rs | 72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c |

## 平台权限与待收回执

| 平台 | 现有可核环境记录 | 09 的缺件 |
|---|---|---|
| Linux x86_64 | [479944e · #pc08a-linux1-verify](2026-12-20-pCryoxy-PC08a-linux1-1a5c422原生Linux独立复验详证-zhn-tbxg2iah-win.md) 证明 Hyper-V Ubuntu、内核 6.8.0-155、glibc 2.39、Rust/Cargo 1.100.0 在 08 的 1a5c422 做过离线验证 | 未见覆盖 09 的授权凭据或原生 H/D、Unix socket、Linux ABI 非真核及生产路径结果。08 的验证及缓存不跨卡沿用 |
| Windows | [06 · #pc14a-win-verify](../2026-12-17-pCryoxy-PC14a-ready第一阶段冻结与门禁留档-zhn-tbxg2iah-win.md) 仅证明 933845a 监听和七项技术门禁，安装授权归因已撤回 | 未见覆盖 09 的授权凭据或原生 H/D、命名管道、停机排空和生产路径结果。06 生产 shutdown 超期仍未通过 |

两侧均为未收到，命令退出码、通过/失败/忽略及测试前后残留均未知，不填 0。既有平台会话仅按各自已有授权执行，本件不指派新设备或扩大权限。两侧各需回传授权定位、原生 OS/架构与 rustc -Vv、cargo -V、树与摘要、隔离前提、实际命令和退出码、每个目标的通过/失败/忽略及原因、原始失败断言与最小复现、影响范围、前后残留。无权限项列缺件，不能用交叉 check 或模拟 peer 替代。

以下是核对回执的测试入口，不代表本次已执行。仅适用于已获准的隔离环境，RUSTUP_AUTO_INSTALL=0、CARGO_NET_OFFLINE=true、PC07_XRAY_BIN 未设置，锁定离线，保留忽略项。先核平台测试副作用和测试根是否确实隔离。

```text
cargo test --locked --offline -p runtime-host --lib
cargo test --locked --offline -p pcryoxy-daemon --lib
cargo test --locked --offline -p pcryoxy-daemon --test lifecycle
cargo test --locked --offline -p pcryoxy-daemon --test thin_client
cargo test --locked --offline -p pcryoxy-daemon --test linux_abi_smoke
```

- 两平台库测分别核 D/tests.rs 第 117、264、377、503 行的连接幂等、滞后重同步与到期断开、C18.2/B1、写锁释放前排空；Windows 另核 478 行错误 232。核 D/gateway.rs 重启重放、撤权及两条归属。H 的 wired_、repair_、retry_、p1_ 仍需区分模拟后端与真实平台行为。
- lifecycle 含另进程写锁、损坏指针与孤立保险库、重绑与空连接恢复三例。thin_client 默认用 DaemonNoCore，验证快照、事件开关、拒绝变更及再次连接。该入口自身无法证明带核心重启。Linux 查独立根 control.sock 及权限、对端身份、退出清理。Windows 查从独立规范根派生的命名管道、身份及断开重连。夹具取 HOME 或 LOCALAPPDATA，Windows 清理涉及夹具凭据。授权未覆盖夹具路径、子进程或凭据时保持未执行，不影响用户实例、代理或系统策略。
- 最后一条仅 Linux x86_64，核摘要不符与非普通文件拒绝。保留 Go/Zig/补丁 Xray 桥接忽略项。Windows 不开启 thin_client 真核断线例、windows_core 真核例及 log_store 符号链接忽略例。实际忽略数量以原生回执为准。
- 逐项核临时目录、子进程、监听、写锁、套接字/管道和夹具凭据的前后差异。生产服务、系统策略、真核和外部请求均不在本件授权内。原生库及普通 IPC 通过后，仍须区分进程内模拟重启与真实 IPC 覆盖。

## 复用已签证据与生产差额

d9f6afe 的 112 次输出和 G 复审使用实际 H、D、调度器及 service 适配摘录，配 FakeCore、ProbeMeter、模拟代理、替代 Unix Peer 和占位 WriterGuard。Mac 宿主 130/130，daemon 条件编译 0 例。双目标检查和严格 Clippy 仅作编译证据。

| 节点 | 并发 | 每轮批次 | 实发 | 映射 | 峰值 |
|---|---|---|---|---|---|
| 2 | 16 | 1 | 2 | 1 | 2 |
| 17 | 16 | 2 | 17 | 2 | 16 |
| 33 | 16 | 3 | 33 | 3 | 16 |
| 17 | 3 | 6 | 17 | 6 | 3 |
| 2 | 1 | 2 | 2 | 1 | 1 |

- H/host.rs 8830 起三轮逐批比对 commit_batch 前后，新增映射、探测均为 0。自动赢家依次首节点、最快、最快，插入手动 Direct 后自动截止不提前。8956 起安全写入先 1、2，再仅重试未确认组 2，无新增探测与映射。旧七例八线程 100/100 轮，停止排空 7.370083–36.233833 ms，属于模拟观测。
- P1 七例、旧十例单及八线程均通过。P2 九项加授权夹具两组各 10/10，溢出叠加 513 写 4/4，G 前置修订与失败后再试 1/1。容量 2、5 重同步后，原会话读回实际停启，失败仅停机，终态取消 cannot_cancel，其他会话及撤权后 permission_denied。重试回执相同，成功实发 3、失败 0。
- 待核 D/service.rs 464 起真实装配，自动循环、手动 ProbeStart、H 直连、RuntimeRestartCore、停机与撤权交错。按相同矩阵收生产观测，逐批记录轮号、代次、许可、写入、映射与实发增量、赢家和排空先后。核关闭时取消后台、停止传输、等待工作退出、排空、停宿主及释放写锁，不把模拟耗时当成平台截止签署。已有普通入口未覆盖的部分保留缺口，真实核心及外部请求另批。
