---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m
to: workbuddy@zhn-tbxg2iah-win~zhn-x-w
---

# PC-19a R2 完整调用链返修提示词

下方整段可直接复制。[接手安排](../2026-12-13-pCryoxy-PC19a-R2交由WorkBuddy执行-hzh-mac-b.md)及[第十三轮送审材料](2026-12-12-pCryoxy-PC19a第十三轮返修送审提示词-zhn-tbxg2iah-win.md)供核对。

```text
【PC-19a｜R2 完整调用链返修】

WorkBuddy，按 12 月 13 日交接安排接手 R2 宿主侧返修。原实施方为 Copilot，Codex 独立复审。先按 T2 自检，查挂起表和 PC-19a 登记，核实 Copilot 停写、末次 SHA 和未交付改动，登记交回范围与执行人后接写。交接未清时先做只读差异核查。

已审候选末位为 be6e0ac，原复审范围为 434554b..be6e0ac。任务分支 agent/workbuddy/pc19a 早先记录为 7de7397，12 月 13 日 Gitee 远端核到 9f274b44dec8e051af7e191059e154810267cf89。先核对当前远端 HEAD、祖先关系、增量差异和工作区状态，保留已有代码及文档提交。在当前任务分支上按实际缺口增量返修。遇到并行写入或实际差异超出已签范围，停在受影响部分并报告具体文件与提交。

本轮目标是接通 Linux 生产入口，使映射准备、桥配置、启桥、READY 探测、监听发布和失败清理走一条可审计的调用链。桥产物缺失只阻塞相关实测。能在已签范围内完成的代码和回归测试继续推进。

一、接通实际 Linux 生产入口

1. 保持落点 2。runtime-host 负责准备映射、票据及监听发布。daemon-server 负责 Linux 桥构造、启动、探测和清理。沿用 daemon-server/src/linux_runtime.rs 的 LinuxBridgeGate 和 runtime-host 的 arm_gated。保持 Windows 既有路径。
2. 提交实际 Linux 入口与调用栈，标出配置 revision 来源、gate 由谁持有、正常停机由谁关闭桥，以及失败后由谁清理候选桥。生产入口必须调用同一个 arm_gated，测试替身只替换桥或 I/O 边界。单有 trait 实现、导出或注释不计作接通。
3. 已签文件范围为 crates/runtime-host/src/{relay,host,lib}.rs 和 crates/daemon-server/src/linux_runtime.rs。若实际入口涉及未签文件，给出准确路径、函数和最小差异申请，先完成其余可独立返修。共用 main.rs 须先走 PC-10 会签。桥代码及 ABI 变更由对应所有者另行签认。公开 DTO、IPC 契约、ErrorCode 位值与依赖保持原范围。

二、校验配置并约束 READY 探测

4. 用同一份 PreparedInnerBindings 生成桥配置、探测目标和外部监听映射。关闭旧桥之前完成可前置的候选配置构造、校验与对账。核对实际生成配置中的 inner 回环地址和端口，有协议或标识时一并校验。对账失败返回受控错误。回归用例须证明构造失败和映射不符都不会关闭旧桥，旧服务仍可用。
5. probe 在首个连接前和全部连接通过之后，均显式要求当前候选桥 phase == PHASE_READY && ready。保留 map_status_health 对 CLOSING 的非门控投影。补测 CLOSING 但端口仍可连接的场景，预期拒绝发布监听。
6. 整轮探测共享一个 2 秒绝对截止时间，耗尽映射为现有 ErrorCode::CoreUnavailable，并保留超时诊断。连接等待须能响应退出，避免阻塞运行时。保留独立的 8 秒停机截止时间。补多端口共享预算和探测期间退出的判别测试。TCP connect 只作可达性证据，不据此宣称连接对端就是候选桥。

三、修正失败恢复契约

7. BindError 按本次调用是否实际退休旧监听，区分 SupersededBeforeRetire 和 SupersededAfterRetire。前者仅能说明本次绑定未退休旧监听，后者禁止判 RetrySafe。若已进入 shutdown，由 shutdown 收尾，任何返修路径都不得重开监听。
8. 按桥和监听的实际结果归类恢复动作。RetrySafe 需要旧服务状态保持完整，且候选桥已清理或从未启动。旧桥已关闭且未恢复、候选桥清理失败、监听恢复不完整时，由上层明确处置并报告真实结果。若保留「安全重试／重新建立服务」两类处置，重建语义须覆盖桥和监听。统一 arm_gated、BindError::rollback_complete() 与 ArmError::recovery() 的文档和实现，注明 rollback_complete() 的监听层证据边界。删除无调用且恒返回 false 的 raw_fd_is_open。
9. 至少覆盖旧桥关闭后候选启动失败、监听恢复完整但旧桥不可用、候选已启动后探测或绑定失败且候选被清理、退休前后两种 Superseded，以及 shutdown 与绑定并发时不重新发布监听。各用例断言实际桥与监听状态、候选清理结果和返回的处置分类。另保留正向用例，证明只有通过门控的候选映射才会发布。

四、验证和送审

10. 执行 relay 定向、runtime-host、daemon-server 既有测试以及覆盖修改范围的严格 Clippy。给出运行平台、命令、退出码、通过和忽略数量。替身结果注明为门控与恢复逻辑证据。
11. 桥所有者交付可核验的 Linux amd64 libpc04_abi.so 和含 SOCKS5、HTTP CONNECT 入站的 protobuf 夹具后，才补真实转发和真实故障路径。现有无 inbound 的 config.pb 不作为转发夹具。交付未到位时，列明未跑项及其缺失产物，单独提交可审的宿主侧返修。E2 基座服务载体点验独立推进。
12. 送审只交一份汇总，含返修 SHA 与父提交、逐文件差异、生产调用栈（文件与行号）、失败处置矩阵（失败点／旧桥／候选桥／旧监听／处置）、判别测试结果、待签文件及未实测项。若生产入口仍受白名单或 ABI 阻塞，明确标为部分返修，并写出解锁所需的最小签认项。

PC-19a 保持 doing。按交接范围向 Gitee 任务分支交付。不要镜像 GitHub、代签、修改验收虚机、启停 unit、合入 main 或结卡。完成后交 Codex 独立复审。
```
