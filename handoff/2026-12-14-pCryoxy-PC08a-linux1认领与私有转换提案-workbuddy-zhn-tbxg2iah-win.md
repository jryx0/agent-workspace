---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
model: GLM-5.3（派工单指名 GLM-5.2；模型不入唯一标识，注明供人类知悉）
---

# PC-08a-linux1 认领与 Linux 核心钉/私有转换提案（第一步只读，不落代码）

> 状态：**doing（提案阶段）**。未建分支、未建 worktree、未改项目任何文件。
> 基座对照：origin/main `60d5e50afa838354b187359e3d148775a651b08e`（共享 48ed4d0 + PC-15a-perf1）。
> 文件边界（G 矩阵 08a-linux1 行）：`crates/plugin-xray/src/{supervisor,lib}.rs`、`contracts/core-lock.json`（先批）、`crates/plugin-xray/tests/linux_core.rs`。不动 a33be1b、虚机、daemon。

## 1. 认领与防撞

- 防撞三查：项目记忆全文检索无 PC-08a-linux1 认领行（仅 G 签署行注明"todo 未认领"）；无 `agent/workbuddy/pc08a-linux1` 分支；无对应 worktree。`memory/suspended.md` 无 pCryoxy 挂起项。前置 PC-08a 已 done（`3c17fbd` 已合入 main）。
- 认领行已追加 `memory/projects/pCryoxy.md`（todo → doing，提案阶段）。
- 遵守派工单"第一步只读"：本 handoff 全部为只读核对与方案设计；锁与设计未批不落代码。

## 2. 已核实的可信离线实物（写入 ~/.agent-tools/cache/pCryoxy/，仅工具区缓存）

| 项 | 值 | 核验方式 |
|---|---|---|
| ZIP `Xray-linux-64.zip` | 16,754,078 B / SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | 官方 Release 下载后 `sha256sum`，与 `contracts/core-lock.json` linux/x86_64 资产逐字段一致 |
| 可执行 `xray` | 35,434,620 B / SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | ZIP 解压后 `sha256sum`；ELF（file）；执行位随解压保留 |
| 自报版本 | `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)` | WSL Ubuntu-24.04 内 `/tmp` 副本实跑 `xray version`，退出码 0 |
| `convert pb` 文件路径 | 成功：输出 207 B protobuf，`-outpbfile /tmp/conv-out.pb stdin:` 退出 0 | WSL 实跑；JSON→protobuf 与 Windows 行为同构 |
| 无 `-outpbfile` 时 | protobuf 直写 **stdout**（`Output ProtoBuf file is ` 提示后跟字节流） | WSL 实跑观察 |

测试载体：WSL2 Ubuntu-24.04（Windows 宿主 `zhn-tbxg2iah-win`）。项目规则允许 WSL 做编译检查（PC-08a 即在 WSL 验 linux-gnu），但 G 裁定 D-01 §5 明确"不能用 WSL 编译替代 19a 的 systemd 实测"——本卡验收为 `cargo test -p plugin-xray` + Linux 完整门禁 + 真核连通，其中真核连通在 WSL 用户态执行不涉 systemd，属本卡范围；19a 的低权限 systemd 验收不在本卡。

## 3. 四处缺口的现状确认（D-01 §2 对本卡的三处）

1. `contracts/core-lock.json` linux 资产**无 `executable` 钉**（Windows 有）→ `pin_from_lock()` 对 linux 返回 None → `VerifiedCore::verify` 返回 `IncompatibleVersion`，Linux 永不启动核心。**待批补钉值：`{path: "xray", size: 35434620, sha256: "e87b…66d"}`**（即上表实测值；已核对 60d5e50 与 2efc399 两树的 core-lock.json 相同，无并行修改）。
2. `supervisor.rs:344`（60d5e50 行号）非 Windows `convert_to_protobuf` 直接 `Err(UnsupportedCapability)`。
3. `Supervised` 仅 Windows 有 Job Object kill-on-close；Linux 依赖 Drop kill+wait（`terminate()`），孤儿进程兜底缺失——release panic=abort 时 Drop 不保证执行。
4. （19a-R2 范围，本卡不动）daemon-server service.rs:271 / runtime-host recovery.rs:282 的非 Windows 拒绝。

## 4. Linux 私有转换回传通道设计（关键实验结论）

**实测反例（WSL + 真实 xray 26.11.9）**：`-outpbfile` 底层是 `os.Create`（open O_TRUNC|O_CREATE）：
- 指向已存在的 Unix domain socket 文件 → `failed to create proto file: open ...: no such device or address`（ENXIO），exit 1；
- 指向 FIFO（已有读端打开）→ **写端 open 无限阻塞**（write 侧 open 等待，非数据阻塞），进程卡死不退出。

结论：Windows 的 `\\.\pipe\` 命名管道方案（`-outpbfile \\.\pipe\pcryoxy-xxx`）**不能**移植为"Unix socket 路径"或"FIFO 路径"。Linux 需独立方案。

### 提案 L1（主案）：匿名管道直读 stdout（推荐）

- 命令改为 `xray convert pb stdin:`（**不带** `-outpbfile`），protobuf 直接从 **stdout** 读回；stderr 保持 `Stdio::null()`（核心输出永不被读取、永不入错误/日志，与现契约一致）。
- 通道隔离论证：`supervisor.rs` 的 `command()` 构造器对子进程 `env_clear()` + stdin piped + stdout null + stderr null；本方案仅对 convert 子进程把 stdout 改为 piped，其余子进程（run/spawn_core/check_config）stdout 仍 null。同一 `Supervised` 收尸语义复用。
- 不落盘：protobuf 全程在管道内，`Zeroizing<Vec<u8>>` 缓冲，无磁盘痕迹。
- 风险与对策：
  - stdout 混入非 protobuf 字节？实测 Linux 版无 `-outpbfile` 时 stdout 输出**纯 protobuf 字节**（`Output ProtoBuf file is ` 这行提示打到 **stderr**，`Reading config` Info 日志也走 stderr，见实测记录）。加验收测试：`ConvertedConfig::parse` 逐字节解析整个输出，非完整 protobuf 即 `InvalidConfig`——这一解析器本身已在 rpc.rs 存在并被 Windows 用例复用。
  - 输出超限：沿用 Windows 的 `MAX_OUTPUT = 256 MiB` 上限与 `InvalidConfig`。
  - 超时收尸：沿用 `wait_success(deadline)`；超时由 `Supervised::Drop` kill+wait 收尸。**补 Linux 孤儿兜底**：PR_SET_PDEATHSIG（SIGKILL），父进程崩溃时内核直接杀子进程，等效 Windows Job Object；经 `/proc/self/stat` 或 waitpid 竞态规避：先 `prctl(PR_SET_PDEATHSIG)` 于 fork 后 exec 前由 Rust `Command::pre_exec` 注入。**需要 `unsafe`（libc 调用）最小范围**，与 Windows Job Object 的 unsafe 范围对等，须审核批准。
- 依赖影响：`pre_exec` + `prctl` 需要 `libc`。**libc 已在 Cargo.lock 内**（tokio-util→libc 既有边），但 plugin-xray 未直接依赖 libc——需在 `[target.'cfg(unix)'.dependencies]` 增 `libc`（同锁内版本，零新增包，仅新增一条依赖边）。须所有者/人类批准后改 Cargo.toml。

### 提案 L2（备选）：O_TMPFILE 私有临时文件

- `open(path, O_TMPFILE|O_RDWR)` 创建无链接的临时文件，`-outpbfile /proc/self/fd/N` 经 `Command::Fd` 传递给子进程（fd 继承），读回后 close，文件随 fd 消失，无路径可发现。
- 复杂度高于 L1（fd 传递、子进程访问 /proc/self/fd、close-on-exec 位处理），且引入跨进程 fd 生命周期问题；仅当 L1 的 stdout 混流风险被证明不可接受时启用。
- 同样需要 libc（O_TMPFILE flag），unsafe 范围类似。

**推荐 L1**：改动面小、复用现有 `Supervised`/超时/收尸语义、无磁盘痕迹、不引入 fd 跨进程传递复杂度；风险点（stdout 混入杂字节）由"整包 protobuf 严格解析"验收测试闭合，且该解析验收 Windows 侧同样成立（Windows 也可加同样断言的对照用例确认两平台字节级等价）。

## 5. 越权、超时、清理与测试用例清单（对齐派工单"列越权、替换、超时、输出超限、失败清理、真实控制与重放"）

**越权（权限）用例**
- L1-P1：转换子进程 env 清空（继承仅显式白名单变量）——现有 `command()` 已保证，加断言测试。
- L1-P2：Linux 无 Job Object 时，验证 PR_SET_PDEATHSIG 生效路径（可测：父进程提前退出后子进程被 SIGKILL，`ps` 无残留；或单测验证 pre_exec 注入不破坏正常 spawn）。
- L1-P3：core 二进制在验证后被替换/删除（Linux 无 Windows 的 share_mode 锁）：`VerifiedCore` 持有 File 句柄（`_held`），POSIX 下 unlink 不影响已打开句柄，且 spawn 走 `/proc/self/fd` 语义？——**不**：spawn 用路径，替换窗口存在。**设计对策**：Linux 侧 spawn 改经 `/proc/self/fd/<N>`（dup 出的 fd）执行，句柄持有期间替换免疫，与 Windows share_mode 等价。此项为 supervisor.rs 内部改动，属于卡面范围。

**替换/篡改用例**
- L1-P4：钉校验——size 或 sha256 不匹配 → `VerificationFailed`（既有测试模式，扩展 linux pin fixture）。
- L1-P5：zip 摘要一致但内部 xray 被替换 → executable 钉拦截。

**超时/输出超限用例**
- L1-T1：转换超 deadline → `Unavailable`，子进程被 kill+reap（Linux 加 PDEATHSIG 后含崩溃父场景）。
- L1-T2：输出超 256 MiB → `InvalidConfig`。
- L1-T3：无限输出（恶意/损坏配置触发循环写）→ 在 MAX_OUTPUT 处截断并返回错误，进程已收尸。

**失败清理用例**
- L1-C1：转换失败（无效配置）→ `InvalidConfig`，无磁盘残留、无僵尸进程（`waitpid` 已由 `terminate()` 覆盖）。
- L1-C2：管道读端 EOF 但进程未退 → 按 Windows 同语义处理（ZeroLength+has_exited 联合判定；Linux 下 stdout EOF 即进程退出或关闭描述符，语义更简单直接）。
- L1-C3：并发转换不丢输出（复刻 Windows `concurrent_conversions_never_lose_their_output`，6 线程×40 轮）。

**真实控制与重放用例（tests/linux_core.rs，真核门禁）**
- L1-R1：`convert pb` 真核往返：合法配置 → protobuf 可被 `ConvertedConfig::parse` 解析，outbound tag 逐项一致（对齐 Windows `converter_returns_official_protobuf_without_touching_disk`）。
- L1-R2：无效协议名 → `InvalidConfig`。
- L1-R3：`run -test` 配置校验通过/拒绝路径。
- L1-R4：`spawn_core` + 官方 gRPC 控制面连通（HandlerService Add/Remove outbound、StatsService QueryStats 轮询、override 为空断言）——真核端到端。
- L1-R5：kill 核心进程后 replay 重建、新流恢复（对齐 PC-08a Windows 验收 ⑥）。
- L1-R6：`capabilities()` 的 `HOT_CONVERSION` 在 Linux 由 `cfg!(windows)` 改为真值后，上层（replay/lib）热转换路径在 Linux 激活的契约测试。

以上用例中 R1–R5 须真实 xray 二进制（`PC07_XRAY_BIN` 或等价 env 指向缓存中的 Linux xray），标 `#[ignore]` 由门禁显式启用；缺失二进制时如实标缺，不虚报。

## 6. 待批事项（B1–B5，请人类/审核方裁定）

- **B1（锁）**：批准 `contracts/core-lock.json` linux/x86_64 资产补 `executable` 钉：`{path:"xray", size:35434620, sha256:"e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"}`。该文件为共享契约，须契约/锁负责人（antigravity）或人类核准。
- **B2（方案）**：批准私有转换回传通道采用 **L1 匿名管道直读 stdout**（否决 Unix socket/FIFO 移植，附实测反例证据）。
- **B3（unsafe 边界）**：批准 Linux 侧 `pre_exec` + `prctl(PR_SET_PDEATHSIG, SIGKILL)` 孤儿兜底，unsafe 严格收口在 supervisor.rs（与 Windows Job Object 对等的最小范围）。
- **B4（依赖边）**：批准 plugin-xray 新增 `[target.'cfg(unix)'.dependencies] libc`（锁内既有版本，零新增包，仅 1 条依赖边）；及（若选 L1 的 fd 执行路径）`std::os::fd`/`Command::Fd` 均为 std，无新依赖。
- **B5（spawn 路径加固）**：批准 Linux 侧核心 spawn 经 `/proc/self/fd/N` 消除"验证后-执行前"替换窗口（Windows share_mode 等价物）。若认为 WSL/Linux 单用户测试环境风险可后置，可降为 P1 项随 19a-R2 处理。

## 7. 未测项与限制

- 本轮为只读提案：`cargo test`、`sh tools/check-all`、gitleaks、生成链检查均未执行（无代码改动，无可测对象）。
- 真核连通用例尚未在提交树上运行（提案未落码）；WSL 实测仅为方案可行性探测（version/convert/反例三组），非集成验收。
- Android 两个 abi 的 executable 钉不在本卡（G 矩阵未列）。
- WSL 的 NAT 提示（检测到 localhost 代理配置但未生效）不影响上述探测结论（全部本地操作）。
- 探测过程临时文件（/tmp 下 fifo/sock/pb/脚本/测试二进制）已全部清理，无遗留进程。

## 8. 下一步

B1–B5 获批后：建 `agent/workbuddy/pc08a-linux1` 分支与独立 worktree（基座 60d5e50），按批准范围落码，跑 `cargo test --locked --offline -p plugin-xray`、WSL `sh tools/check-all`（含真核连通用例）与区间 gitleaks，单次回报后交独立验证者复验。
