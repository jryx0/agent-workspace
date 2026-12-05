---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: 调度成文 claude-opus-5.5（Anthropic）；PC-18b 逐项审阅子代理 gpt-6.2-sol（OpenAI，运行时标识；子代理自述 gpt-5.6-luna）
date: 2026-12-05
status: pc18b-conditionally-approved / human-test-methods
base: origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# PC-18b 前置申请批复详证 + 各卡人工真实运行测试方法

摘要与提示词见 [调度二轮交接](../2026-12-05-pCryoxy-调度二轮-PC18b批复-PC13a改派-PC21a裁定-门禁卡-zhn-tbxg2iah-win.md)。

## 1. PC-18b 审阅对象与厂商隔离

- 对象：作者 antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b 的两份申请。审阅时**两份文件仍未提交**（共享仓未跟踪），按 R5 本会话不代提交。审阅以磁盘字节为准，SHA-256 前 16 位：
  - 摘要 `2C293791F7F55AEF`（`handoff/2026-12-05-pCryoxy-PC18b前置申请-zhn-tbxg2iah-win.md`）
  - 详证 `7F24F14C04C3A164`（`handoff/notes/2026-12-05-pCryoxy-PC18b前置申请详证-zhn-tbxg2iah-win.md`）
  - 作者提交时须字节不变；若有改动，改动部分本批复不覆盖，须重新送审。
- 厂商：申请取证 Gemini 4 Carbon（Google），成文 Claude Opus 5.5（Anthropic）。本调度会话为 claude-opus-5.5，与成文同厂商，所以逐项审阅交 OpenAI 子代理独立完成，本会话只抽验并成文。**PC-18b 终审也必须由 OpenAI 系模型执行**（作者已用过 Google、Anthropic）。

## 2. 抽查结果（子代理逐项核对，本会话复验了标 ★ 的两项）

一致：`service.rs:165-208,256-262`、`host.rs:1302-1337,1464`、`windows.rs:21-99`、`gateway.rs:140-142,157-174`、`tauri-app/lib.rs:467-535,537-578,635-639`、`storage.rs:21-79`、`ipc/windows.rs:29-33,180-197`、`supervisor.rs:60-71` 与 `core-lock.json` Linux 无 executable 钉、`Cargo.lock` 已锁 `getrandom 0.4.3`/`h2 0.4.21`/`http 1.5.0`/`mio 1.2.5`、daemon 现只有 `--data-dir`（`main.rs:64`、`usage.txt:1`，本会话复验）。

不符或需修正：

| 申请说法 | 实际 | 处理 |
|---|---|---|
| 桌面先 `resolve_data_dir` 再对 `.writer.lock` `try_lock` | ★ `tauri-app/src/portable.rs:33-58`：`resolve_data_dir` 会 `create_dir_all`、写 `.write-probe-<pid>`、并可能执行 legacy 迁移。先调用再取锁，无法保证"客户端模式/拒启零写入" | 白名单增列 `portable.rs`；见 C18-1 |
| Linux 取 3 个符号 | ★ ABI 共 4 个导出：`PC04ABI_v2_version`、`_runtime_create_start`、`_runtime_status`、`_runtime_close`（`pc04_runtime_v2.h:95-113`） | 按 4 个实现并测 |
| L1 下 `tools/build-linux` staging 已锁 `.so` | L1 不产生已锁桥产物，无物可 stage | 从白名单删除 `tools/build-linux` |
| `recovery.rs` 无 relay | `service.rs:89-96` 已另挂一个 relay | 共享装配不得挂第二条 relay/第二个日志 writer |
| 同 SID+logon 会话 = 与桌面同一信任域 | 服务端核验对端 SID/会话，不证明对端是 Tauri，也不向桌面证明服务端身份 | 见 C18-2 |
| 64 KiB 请求上限解释 B1 | 导入 1 MiB/备份 4 MiB、响应上限另为 8 MiB；B1 实质是整条工作流在客户端模式延期 | 见裁定 3 |

## 3. 逐项结论

| 申请项 | 结论 |
|---|---|
| 1 白名单 | 附条件批准。增列 `crates/tauri-app/src/portable.rs`（含就地测试）、`crates/daemon-server/src/ipc/windows.rs`（仅限裁定 4 的纯函数抽取）、根 `Cargo.lock`（仅两本地包依赖边变化）；删除 `tools/build-linux`。`persistence.rs` 本卡不改但所有权仍归 PC-18b，不转授 PC-21a。`relay.rs` 0 行。 |
| 1.1 Cargo | 批准 0 外部包。`tauri-app → daemon-server` 不违反 ADR；建议只在 Windows 目标引入，只复用最小 IPC 客户端，不从桌面调用 daemon 装配。改 manifest 后离线刷新锁，再以 `--locked --offline` 对比：`Cargo.lock` 外部包条目与 checksum 零变化、Linux 禁入依赖 0；出现任何新包立即停手重报。 |
| 2 公开契约不改 | 批准。确认回传、文件分块等只作 daemon 本机 IPC 内部帧；ADR §3 冻结签名不变。 |
| 3 Linux | 裁定 1：**L1**。真实 Rust FFI smoke 是验收必需项；WSL 无法离线构建夹具 `.so` 时停手回审，不自动降为 L2 结卡。L3 与"Linux supported"属人类/契约所有者，本卡不做。 |
| 3.2 认证 RPC | 裁定 2：**(b)**，不在生产 daemon 加 gRPC 客户端。Go 测试客户端必须连 Rust 实际创建的同一 `.so` 实例的 socket；现成入口不能复用时补报仅测试白名单，不接受只贴 Go 单测结果。 |
| 4 瘦客户端 | 附条件批准（C18-1～C18-4）。 |
| 4.3 文件字节 | 裁定 3：**B1**。客户端模式下导入暂存、备份导出/导入整条工作流返回 `UnsupportedCapability`，关联命令同步阻断，不得产生孤儿票据或空成功。便携模式不受影响。 |
| 5 分界 | 批准，与调度预案一致：PC-18b 独占 `host.rs`/`recovery.rs`/`windows.rs`（及 `persistence.rs` 所有权）、`daemon-server`、`tauri-app`；`lib.rs` 各 ≤2 行；PC-18b 先合入，PC-21a 运行时实现在其后 rebase。 |
| 6 测试 | 附条件批准，补 C18-5、C18-6。 |
| 7 232 | 裁定 4：**允许**在 `ipc/windows.rs` 抽出纯判定函数，只移动判定，不改 accept 调度、鉴权和错误策略。压力测试只证明所测时序下不崩并可重连，交付照实写"OS 层经 Tokio 返回 232 无实证"。 |
| 8.5 命名 | 裁定 5：`--core-dir <dir>` 可用。指目录不指任意可执行；核心仍须过 `core-lock.json` executable 钉校验，参数本身不建立信任；缺省保持 stopped/planned；参数非法时显式报错，不静默回退。不借此开放 Linux 未钉 `.so`、预发布或可变版本目录。 |
| 8.6 厂商 | 实施阶段建议全程 Gemini 4 Carbon (High)；无论是否切换，终审交 OpenAI 系模型。 |

## 4. 批复条件（实施与终审逐条核对）

- **C18-1 单写者与零写入。** 桌面启动顺序改为：只读选根/探测 → 校验目录与锁文件身份（拒重解析点/替换）→ 取锁 → 之后才允许写探针、迁移、打开宿主。仅真实 `WouldBlock` 走客户端分支；权限/IO 错误按错误处理，不得伪装成"daemon 正在运行"。legacy 迁移须同时保护源与目标，不得复制正在被 daemon 持有的状态。便携模式可不套用 daemon 全量 DACL，但对他人可写的目录或锁文件必须保守拒绝；若需兼容例外，写明并交人类裁定。客户端/拒启路径测试断言数据根内无新文件。
- **C18-2 IPC 双向信任与命令授权。** 管道/socket 名不是凭据。桌面验证对端是预期 daemon（Windows 核对服务端进程 SID/会话或等价手段），服务端按逐命令策略授权。**凭据明文返回类命令（reveal 等）与凭据替换类命令本卡在 IPC 上保持禁用**，直至另行批准可信客户端证明与逐命令策略；敏感结果不进 `Cached.reply`、事件、日志、通用诊断。operation、票据、订阅的归属按连接/主体复核。
- **C18-3 确认绑定。** completion 由服务端保管；随机 nonce 绑定连接、主体、认证代次、规范化动作与目标、requestId、revision；≤60 s、原子单次消费；断连/超时/停机即撤销，重连不继承。等待弹窗期间不持网关/宿主锁；处理既有 5 s IPC I/O 期限与确认等待的区别。测试覆盖跨连接回传、重复/迟到回传、目标或 revision 变化；成功收据可幂等重取但不得重做动作。
- **C18-4 循环与停机。** traffic/probe 的网络等待、订阅下载都不得在网关/宿主锁内 await；采用可取消的 prepare/complete 并复核配置代次、核心实例与 revision。保持唯一事件 drain，覆盖无客户端、慢订阅、重连/过期与 resync。停机：停止接单 → 回收并 join 任务 → 收束数据面与日志 → 最后释放 writer lock；不留超时后仍可写的任务。
- **C18-5 Linux 加载。** 按路径校验后再 `dlopen` 存在 TOCTOU：加载对象必须与已校验对象绑定（如校验后复制到 daemon 自有 0700 目录内只读副本、或经已打开 fd 的 `/proc/self/fd/<n>` 加载），并保证校验到加载期间不可变。环境变量注入的路径/摘要只用于 `#[ignore]` 受控夹具，生产不得由环境变量或 CLI 建立信任。核对 4 个符号与固定布局；不假定 Go `.so` 可安全 `dlclose`。`ready=0` 按 phase 区分正常关闭与 `FAILED`；鉴权拒绝不污染核心故障态。真实 smoke 覆盖：正确 UID+ticket 成功；错 UID、错票、重启后旧票被拒且无明文泄露；无法区分文件权限拒绝与 RPC 拒绝的测试不计。
- **C18-6 交付证据。** 送审附：Windows 真实 `xray.exe v26.11.9`+配套 Geo 的 `thin_client` 集成实跑（断开全部 IPC 后存量连接持续收发、新连接可建、重连后 phase/configRevision 一致）；Win/WSL 测试、四目标严格 Clippy、WSL `sh tools/build-linux`、禁入依赖树、`tools/check-all.ps1` 7/7 exit 0、区间 Gitleaks 0。另附 §6 人工测试包（源 SHA、各可执行 SHA-256、作者已实跑的确切启动/停止命令）。Session 0/SCM/HKCU 代写归 PC-10，systemd 与 Linux 数据面归 PC-19a，不以生命周期测试替代。
- **C18-7 提交与流程。** 实施前先把两份申请按原字节提交并双远端同步（不得夹带他人文件）；分支 `agent/antigravity/pc18b`，worktree `~/source/pCryoxy.wt/antigravity-pc18b`。若 `PC-00b-gate1` 先合入并改了 `docs/BUILD.md`，由作者 rebase 解决。

需交人类（本批复不代定）：Linux executable/桥产物钉与支持状态变更；凭据类命令何时可在 IPC 上开放；便携弱 ACL 兼容例外；B1 造成的客户端模式功能延期是否接受（默认接受，因便携模式不受影响）。

## 5. 人工真实运行测试方法（分卡）

### 5.0 通用规则

- **测试包**：由作者或审核方在自有树按 `docs/BUILD.md` 执行 `pwsh -File tools/build-windows.ps1`（离线，`RUSTUP_AUTO_INSTALL=0`），产出 `dist/windows-x64/`。交给人类时附：源提交 SHA、`pcryoxy.exe`/`pcryoxy-daemon.exe`/`xray.exe` 的 SHA-256、构建日期。人类把整个目录复制到新的空目录（如 `D:\pcx-test\<短SHA>\`）运行，不覆盖日常使用的便携目录。
- **数据目录提醒**：`data/` 不存在或为空且系统应用数据目录已有 `state.pointer.json` 时，首次启动会把日常配置**复制**进测试目录（`BUILD.md:104`，原目录不动）。想用日常节点就接受；不想带入就先确认系统应用数据目录无 pCryoxy 配置。
- **验证代理一律用显式 SOCKS5h 的 curl**，不以"浏览器能打开"作证据：
  ```powershell
  $p = 10808   # 换成 UI 显示的本地 SOCKS 端口
  curl.exe --fail -sS --socks5-hostname "127.0.0.1:$p" --max-time 30 -o NUL -w "%{http_code} %{size_download}`n" https://www.example.com/
  ```
- **长连接测试**（PC-18b 用）：使用持续下载的大文件并限速，保证传输超过 60 秒：
  ```powershell
  curl.exe -sS --socks5-hostname "127.0.0.1:$p" --limit-rate 200k -o NUL -w "%{size_download} %{time_total}`n" <一个 ≥50 MB 的公共测速文件 URL>
  ```
  判据：`time_total` 远大于关客户端的时刻、`size_download` 等于文件大小、curl 退出码 0。
- **进程识别**：用路径确认 PID，不按进程名批量结束：
  ```powershell
  Get-CimInstance Win32_Process | ? { $_.ExecutablePath -like 'D:\pcx-test\*' } | select ProcessId,ParentProcessId,Name,ExecutablePath
  ```
- 不改防火墙、不装服务、不部署；节点、订阅 URL、真实日志不发给 AI、不入 Git。签收按 5.6 格式。

### 5.1 现在即可测：当前 main（53bda7d）便携版基线

| # | 操作 | 期望 |
|---|---|---|
| B1 | 启动 `pcryoxy.exe`，导入/选择节点，启动代理（系统代理保持关闭） | 状态 ready，非 Mock |
| B2 | 5.0 的 curl | HTTP 200；"连接明细"出现该连接：目标、节点名、TCP、上下行字节、时长 |
| B3 | 切换到另一节点后再 curl；可加 `https://ifconfig.me/ip` 看出口 IP | 出口随节点变化；明细里命中出口为新节点 |
| B4 | 停止代理后 curl | 失败（连接被拒），不会绕直连 |
| B5 | 启动长连接下载 → 点窗口 ✕ | 窗口消失、托盘仍在、下载继续完成 |
| B6 | 下载中托盘"彻底退出" | `pcryoxy.exe` 与其 `xray.exe` 都消失，下载中断（这是便携模式的正确行为，PC-18b 后 daemon 模式会不同） |
| B7 | 开启局域网端口，用第二台设备（手机/另一台电脑）配置该 SOCKS/HTTP 代理访问网页 | 明细里该条显示来源地址 = 第二台设备 IP；本机 curl 的条目**不**显示来源地址 |

B7 被防火墙拦截时记"未验证"，不要为此改防火墙。

### 5.2 PC-18b 合入后：daemon 常驻 + 桌面瘦客户端

前置：作者交付 C18-6 测试包与已实跑的确切命令（下面的 `--core-dir` 写法以作者交付为准）。

| # | 操作 | 期望 |
|---|---|---|
| D1 | 新建空数据目录；按作者命令启动 `pcryoxy-daemon.exe --data-dir <dir> --core-dir <dir>` | daemon 运行；**不带** `--core-dir` 时启动后 phase 为 stopped（兼容） |
| D2 | 启动 `pcryoxy.exe`（指向同一数据根） | 进入客户端模式：只有一个 `xray.exe`，其父进程是 daemon 而不是 pcryoxy.exe |
| D3 | 在 UI 选节点、启动代理，curl 成功 | 同 B2 |
| D4 | 开长连接下载 → 关窗 → 托盘彻底退出 | `pcryoxy.exe` 消失；daemon 与 `xray.exe` 的 PID 不变；下载**继续直至完成**；退出后新 curl 仍成功 |
| D5 | 重新打开 `pcryoxy.exe` | 直接连上 daemon，显示运行中与累计流量；进程表里没有第二个 `xray.exe` |
| D6 | 在客户端模式试"导入文件/备份导出" | 显示"不支持"类错误（B1 裁定），不出现空成功 |
| D7 | 先启动便携版 `pcryoxy.exe`，再启动 daemon 指向同一数据根 | daemon 拒绝启动（数据根被占用），不出现两个写者 |
| D8 | 用作者给出的正常停止方式停 daemon | 代理端口释放、`xray.exe` 退出；再启动 daemon 恢复原配置 |
| D9 | 再跑一次 5.1 的 B6（无 daemon 时） | 便携模式"彻底退出"仍会停核心——两种退出语义不能混 |

不在本卡人工范围：开机自启/Windows 服务（PC-10）、系统代理由服务代写（PC-10）、Linux（PC-19a）。

### 5.3 PC-21a 合入后：日志存储

| # | 操作 | 期望 |
|---|---|---|
| L1 | 跑若干 curl 与 B7 的局域网访问后，打开 `data/logs/` 下新版日志文件（作者交付时给出确切路径与格式说明） | 每行带版本号；局域网来源的行有 `clientIp`，本机回环来源的行没有；无请求头、Cookie、完整 URL 查询串、代理密码 |
| L2 | 用旧版本留下的 `access.jsonl` 启动 | 旧行可读或按规则迁移，不报错崩溃 |
| L3 | UI"清空连接明细" | 只清内存列表，磁盘历史仍在 |
| L4 | 7 天/1 GiB/过期清理/坏尾行/磁盘满 | **不做人工**；看审核方贴出的自动化测试名与结果（合成数据、注入时钟/空间） |

导出时 `clientIp` 默认不含、勾选确认才含：命令在 PC-21b 才接线，PC-21a 合入后不能人工点验，只看契约与投影单测。

### 5.4 PC-13a：无人工测试

纯库引擎，没有可执行入口。真实升级与自动回退在 PC-13b 接线后人工测（届时：换版本 → 启动失败 → 自动回退到上一版本且代理恢复）。PC-13a 只看审核方的故障注入测试结果。

### 5.5 PC-00b-gate1：人类可见证的两项

1. 审核方在两个 worktree 同时跑 secure-store 夹具测试，后启动者显示等待锁、前者结束后才继续（看时间戳）。
2. 在一个没有 `ui/node_modules` 的审查树里跑 `pwsh -File tools/check-all.ps1`：立即非零退出，提示"缺前端依赖，请先获得授权后执行 `corepack pnpm install --frozen-lockfile --offline`"，且目录里没有生成 `node_modules`。

### 5.6 签收格式

```text
卡号 / 源提交 SHA / 程序 SHA-256 / 场景编号（如 D4）
设备 / 时间 / 模式（便携 | daemon 客户端）
期望 / 实际 / PASS | FAIL | 未测
PID 前后、curl 退出码与 size_download、time_total（适用时）
未测原因 / 是否需要返修
```

人工 FAIL 不能被自动化全绿覆盖；证据不含真实节点、订阅地址、日志全文。
