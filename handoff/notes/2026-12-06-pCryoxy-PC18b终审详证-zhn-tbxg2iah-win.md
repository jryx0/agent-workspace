---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra (OpenAI)
date: 2026-12-06
status: rejected-for-rework
reviewed: 365d1976c699d3763c343be68471878c6216296c
---

# PC-18b 独立终审详证与返修要求

以下行号均指被审提交 `365d197`，不是返修后的行号。R1 有独立实测；R2～R5 基于代码核验，动态攻击或 GUI 场景未实测，不以其作者测试替代独立证据。

## R1 — 锁文件不验证权限和身份（C18-1，阻断）

`crates/tauri-app/src/portable.rs:112` 只检查目录 DACL；`:205-225` 先按路径取元数据，再普通打开已有锁文件，不检查锁文件自身 owner/DACL、硬链接、打开句柄与路径的身份或替换竞态。目录可信并不意味着锁文件自身的 DACL 不允许他人写入或删除。

独立 Windows 夹具直接 `include!` 被审源码，创建受该实现检查的受信 `data` 目录、给其中 `.writer.lock` 的 Everyone 组授予修改权限后调用实际 `acquire_data_root`。结果 `OTHER_WRITABLE_LOCK_ACCEPTED=true`；不替换文件时 `SAME_LOCK_BLOCKS_SECOND_WRITER=true`；持有首个 guard 时重命名锁并再次调用，`REPLACED_LOCK_SECOND_ACQUIRED=true`。两次 guard 均在同一测试进程保持存活；此为同进程身份替换证据，不声称已用第二账户攻击。

修补：桌面与 daemon 共用的锁协议需在使用前验证锁文件句柄的身份、类型、链接与安全描述符，拒绝不可信写/删权限与替换；消除先检查路径再普通打开的竞态，不能只校验目录。补可信目录内不安全锁文件、硬链接/重解析点、替换竞争、同一锁阻挡第二写者和两个进程对照，并验证客户端/拒启不产生新文件。若需修改超白名单文件，先申请。

## R2 — Linux 校验对象与加载对象可不一致（C18-5，阻断）

`crates/daemon-server/src/linux_runtime.rs:330-363` 对写入的字节算摘要后关闭写句柄；`:371-402` 再按可变路径重开，只检查类型、属主、权限和长度，即对重开句柄 `dlopen`。它没有把重开对象的设备/inode 与已校验对象核对，也没有对该句柄重新校验摘要；`0400` 文件的所有者仍可修改权限，`0700` 目录所有者可替换目录项。同 UID 或其他有权操作 staging 的进程在重开窗口替换同长度文件时，缺少校验与加载对象一致的证明。

修补：将摘要验证、不可变保障和加载绑定到同一对象/句柄，覆盖写入后替换与原位修改；不得仅增加路径检查。增加可控注入的替换/篡改测试，证明校验到加载对象不漂移；正常真实 ABI、UID 与 ticket 烟测仍须通过。此竞争本次未动态复现。

## R3 — 事件流失联后静默停止（C18-4，阻断）

`crates/daemon-server/src/gateway.rs:26,1026` 的订阅认证上下文 30 分钟到期后返回错误；`crates/tauri-app/src/client_mode.rs:105-117` 的读取循环在错误或 EOF 时直接结束，不发 resync、不重连也不向 UI 报错。即使连接期间无异常，过期后桌面可能停留在旧流量/状态而无提示；现有服务端过期测试只证明断开，不证明桌面恢复。

修补：对非主动关闭的 EOF、鉴权过期、连接错误实现可观察的重连或 `resync_required` 路径，并避免主动关闭时错误重连；测试短 TTL/注入断连、慢订阅、重连后的完整快照与后续事件，涵盖多次打开关闭。实际 GUI 30 分钟运行未实测。

## R4 — 流量网络等待仍在网关锁内，阻塞任务停机未 join（C18-4，阻断）

`crates/daemon-server/src/gateway.rs:258-260` 持有 `state` 锁等待 `traffic_tick`；`crates/runtime-host/src/host.rs:1486-1516` 其中等待 `get_traffic_stats` 和 `outbound_traffic`；`crates/plugin-xray/src/lib.rs:594-600,1087-1097` 进一步等待核心 `query_stats` RPC。核心慢或卡住时其他管理命令、事件泵等也等待该锁，与批复明确要求的流量网络等待不持锁不符。

另 `crates/runtime-host/src/host.rs:180-201,886-890` 探活与订阅使用 `spawn_blocking`；`crates/daemon-server/src/service.rs:541-548` 超时只 abort 并 join 外层 async 任务，不能保证已运行的 blocking 闭包结束。不能将外层 JoinHandle 完成当作所有后台工作已回收的证据；本次未实测其超时存续，亦未认定闭包会写入。

修补：对流量使用可取消的 prepare/complete，解锁后做网络等待并复核实例、代次和 revision；让停机能够真正跟踪并等待所有子工作结束，再释放 writer lock。补延迟核心 RPC 时管理命令不被阻塞、状态漂移拒绝、阻塞探活/下载停机后的任务存活与锁释放顺序测试。

## R5 — 测试含本机绝对路径（工程底线，阻断）

`crates/daemon-server/tests/linux_abi_smoke.rs:70-82,135-138` 把某设备用户目录和另一个会话的临时缓存路径硬编码为测试默认值，违反项目禁止本机绝对路径规则，也使复审依赖其他会话临时文件。

修补：使用显式环境变量或可移植的受控路径；依赖缺失时清晰报错，不下载、不静默跳过。真实 ABI 离线复测仍要求保留固定内容的完整性验证。

## 独立运行记录

- `pwsh -NoProfile -File tools/check-all.ps1 -GitRange b754a4e..HEAD`：7/7 exit 0；Gitleaks 范围扫描 1 提交、0 泄漏。之前无依赖的首次检查按设计 exit 1；随后按人类授权 `corepack pnpm install --frozen-lockfile --offline`，80 reused、0 downloaded。
- `cargo test -p runtime-host --test windows_core --locked --offline -- --ignored`、`cargo test -p pcryoxy-daemon --test thin_client --locked --offline -- --ignored`：各 1 通过；Xray SHA-256 `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`。
- WSL `cargo test -p pcryoxy-daemon -p runtime-host --target x86_64-unknown-linux-gnu --locked --offline`：daemon 5、lifecycle 4、thin_client 1、ABI 普通 1、runtime-host 100 通过。`linux_abi_smoke -- --ignored` 真实构建及 Go 客户端 1 通过（68.15s）。
- Windows workspace 严格 Clippy 包含于 7/7；Linux daemon/runtime-host、Android aarch64 与 x86_64 严格 Clippy 分别 exit 0。WSL `sh tools/build-linux` exit 0（9 项哈希核验，链接器有一条 deprecated 优化设置警告），Linux 禁入依赖 0。
- 未进行 GUI 人工操作、第二账户锁测试或上述 R2～R4 故障注入；以上绿色结果不代表这些问题已验证安全。
