---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
model: GLM-5.3
---

# PC-08a-linux1 提案 v2 补正 · 详证（回应 G 裁定 5520f49 §08）

实验环境：WSL2 Ubuntu-24.04（宿主 zhn-tbxg2iah-win），二进制为缓存 `~/.agent-tools/cache/pCryoxy/xray-v26.11.9-linux-64/xray`（ZIP b651f7e1…95f82 与 core-lock.json 逐字节一致；解压 xray e87bce58…66d；自报 26.11.9 676eaf6）。所有命令与退出码为实测记录；探测临时文件已清理并 wsl --shutdown。

## 1. v1 提案错误更正（诚实更正，不掩饰）

1. **「无 -outpbfile 时 protobuf 直写 stdout」不成立**。实测：`xray convert pb stdin:`（无输出标志）→ exit 1，stderr 仅 `-outpbfile not specified`，stdout 0 字节。v1 把「提示进 stderr」的观察错误外推成了「字节进 stdout」。正确结论：**必须显式给输出标志，stdout 才有数据**。
2. **「只读核对」表述未区分工具区下载与 WSL 执行**。G 指出正确，v2 §0 已补正。
3. v1 §4 的 `Command::Fd` 表述：该 API（`std::os::fd::CommandFd`）在工具链 1.100.0 **不存在**（E0432 unresolved import）；但等效机制 `Command::new("/proc/self/fd/N")` 存在且实测可用（见 §5），故 B5 方向不受影响，只是 API 名称需更正。

## 2. B2 分流实证（G 指定要求：固定输入、分流记录、文件对照、拒绝矩阵）

固定输入（无敏感内容）：
`{"log":{"loglevel":"warning"},"outbounds":[{"tag":"pool/1/7/3","protocol":"freedom"},{"tag":"sys/reject","protocol":"blackhole"}]}`

| 通道 | 命令 | 退出码 | stdout | stderr | 与文件模式对照 |
|---|---|---|---|---|---|
| 文件模式（基准） | `convert pb -outpbfile F stdin:` | 0 | —（288 B 落盘） | 0 B | — |
| **管道模式（B2 主案）** | `convert pb -o /dev/stdout stdin:` | 0 | **288 B 纯 protobuf** | **0 B** | `cmp` **逐字节一致** |
| 无输出标志 | `convert pb stdin:` | 1 | 0 B | `-outpbfile not specified` | 拒绝 |
| 坏 JSON | `convert pb -o /dev/stdout stdin:`（`not json`） | 1 | 0 B | — | 拒绝 |
| 未知协议 | `…outbounds:[{protocol:"nope"}]` | 1 | 0 B | — | 拒绝 |
| **空配置 `{}`** | 同上 | **0** | 非 0 B（空 Config 消息） | — | **解析层须拒绝**（见 §4） |

结论：`-o /dev/stdout` 模式 stdout **零混入**（stderr 0 B，文件模式提示行 `Output ProtoBuf file is /dev/stdout` 也进 stderr 且 stderr 被丢弃/置 null）。protobuf 首字节 0x0a（field 1 in/outbound 列表）与手写 wire 语义吻合；tag 字段（0x12）标记计数与 outbound 数量吻合。

Rust std 复刻（std::process Command，stdin piped → write → drop → wait_with_output）：exit 0，stdout 字节与 shell 管道模式一致（写入 /tmp 后 sha256 与文件模式相同）。实现将采用：stdin piped + stdout piped + stderr null。

## 3. 补件一：stdin/stdout 并发写读与单截止（G 指定要求）

supervisor.rs 现状缺陷（G 已指出，v1 未识别）：`spawn`（:180–202）在返回前同步写 stdin 且 `let _ =` 吞掉写错误；大配置+子进程提前退出时 write 阻塞或错误被忽略；:213 `wait_success` 只轮询退出不读数据。

v2 设计（全 std，改 supervisor.rs，不碰 Cargo）：
- spawn 后取 `ChildStdin`/`ChildStdout`；
- **写线程**：`std::thread::spawn` 持 `ChildStdin`（Send）执行 `write_all(json)`，完成或错误后返回 Result；写完立即 drop 句柄（EOF 给子进程）。写线程 EPIPE → 归一化为 `InvalidConfig`（子进程拒绝配置的合法表现）。
- **读路径**：协调线程同步循环读 stdout 至 `Zeroizing<Vec<u8>>`（读满 256 MiB → `InvalidConfig`）；EOF 即停止。
- **单截止**：deadline = Instant::now()+timeout 贯穿：写线程 join（`join_timeout` 模式：轮询 join_handle.is_finished() + sleep POLL）、读循环超时退出、`wait_success` 超时退出；任一超时 → kill+reap（`terminate()`）→ `Unavailable`。
- **收尸**：`Supervised::Drop`（kill+wait）不变；读端 drop 后子进程若仍在写，Go 默认 SIGPIPE 行为实测自毙（见 §6）。
- 秘密处理：JSON 输入已由调用方 Zeroizing 持有；输出 Zeroizing；线程间不复制明文；错误值不含字节内容。

## 4. 补件二：语义校验（G 指定要求）

G 裁定依据：rpc.rs:90 `ConvertedConfig::parse` 接受空输入、跳过未知字段 → 解析成功不能证明纯净。实测佐证：空配置 `{}` 转换 exit 0（退出码不可单独作门）。

v2 断言链（tests/linux_core.rs 及 Windows 对照）：
1. 输出长度 == 消息长度前缀语义（parse 消耗全部字节，无尾随垃圾）；
2. **往返语义**：输出 outbounds 的 tag 集合 == 输入 JSON 的 tag 集合（顺序、逐项、多节点含 sys/reject）；协议类型与 freedom/blackhole 匹配；
3. 空输出（0 B）/空 Config（无 outbounds）→ `InvalidConfig`；
4. 拒绝矩阵：坏 JSON / 未知协议 / 无输出标志的 exit 1 三类 → `InvalidConfig`；
5. 截断注入：合法输出截半 → parse 失败 → `InvalidConfig`；
6. 对照用例（Windows 真核同输入）：两平台输出 sha256 相等（字节级等价，锁定 -o /dev/stdout 与命名管道产出同构）。
7. 若输入含路由/规则（RoutingStep），往返断言对应字段（tag/规则条数）非空且一一对应——覆盖 G 要求的「路由语义」。

## 5. B5 证据五项（G 指定要求，全部实测）

| G 要求 | 实测结果 |
|---|---|
| ① 句柄生命周期 | `File::open("xray")` 后 `Command::new("/proc/self/fd/3")` → exec 成功（exit 0，Rust std 复刻 `fdexec-rust-std-ok`）。std 默认 CLOEXEC fd **可以**经 /proc/self/fd/N exec：execve 内核从 /proc 链接**重新打开**真实文件，不依赖 CLOEXEC 位（与 G 引用的老 issue 不同场景：那是直接继承 fd0 风格的 fdexec；路径 exec 无此限制）。持有期跨 spawn 全程 → VerifiedCore `_held` 语义成立 |
| ② 路径替换免疫 | unlink+重写垃圾内容后，fd 路径 exec 仍 `26.11.9 676eaf6`（旧 inode 未受影响）；垃圾路径 exec 被拒 |
| ③ 就地改写 | **G 警告成立**：对持打开句柄的可执行文件 dd 覆写前 16 字节成功（ETXTBSY 只拦 mmap 后的写，打开未执行时 conv=notrunc 可写）；覆写后 fd-exec 报 `Exec format error`。**结论：fd-exec 仅消除「替换为不同文件」窗口（②），不提供内容完整性**——内容完整性由验证时的一次性 sha256 + 本卡新增「持续读核验」缓解：VerifiedCore 每次 spawn 前 re-hash（35 MB 哈希 ~0.1–0.3 s，启动频率下可接受；或 spawn 前 fstat mtime/size 变化才全量 re-hash，mtime 未变跳过）。具体档位交 G 选 |
| ④ proc 不可用 | `/proc` 未挂载时 `Command::new("/proc/self/fd/N")` spawn 失败（No such file）→ 归一化 `Unavailable`，fail-closed，不回退未验证路径（G 明令禁止） |
| ⑤ 失败拒绝 | 路径变垃圾后 path-exec 拒绝；fd-exec 成功但新内容非核心时（若发生②+覆写叠加）由 run -test/gRPC 握手在验收层拦截 |

## 6. B3 撤回后的孤儿缓解（std-only 组合，替代 PDEATHSIG）

G 否决理由（正确）：PDEATHSIG 关联「创建子进程的线程」，该线程退出即触发，即使父进程活着；fork 竞态窗口（登记前父死则漏信号）。

撤回 unsafe/prctl/libc。替代组合（全部 std，全零 unsafe）：
1. **转换子进程（短命）**：实测 Go 默认 SIGPIPE 自毙——4000 节点 payload、读端 read 10 字节后 drop：PIPESTATUS 141、无残留进程。父（本卡调用方）持 `Supervised` Drop kill+reap；父 abort 场景转换子进程写已死管道 → SIGPIPE 自毙或成孤儿但短命（转换在超时内自然结束）。
2. **核心子进程（长命）**：G 裁定「父宿主崩溃后孤儿核心」问题本身由 19a-R2/PC-19a 的 daemon 接管路径处置（单写者恢复状态机+核心生命周期归属）。本卡不越界处置宿主死后的核心，如实声明：**主机 std-only 方案下父 abort 时核心子进程可能存续，移交 19a-R2 按「已确认快照 RebuildService」处置**——与其「恢复态重启」语义一致。
3. 若 G 坚持本卡内闭合孤儿处置，唯一安全路线是 pidfd（`Command::pidfd` 型 API 或 set_parent 风格），1.100.0 实测 `linux_pidfd` unstable（E0658）不可用；升级工具链属全局变更，不在本卡申请。**此为能力边界如实申报，不假装闭合**。

## 7. B4 撤回：零依赖验证

v2 全部设计仅用 std（thread/process/io/os::fd::AsRawFd/path::Path）；grep 实测 `std::os::fd::CommandFd` 不存在（E0432）但 `AsRawFd` + 字符串路径足够。Cargo.toml/Cargo.lock **零改动**。`[target.'cfg(unix)'.dependencies] libc` 请求撤回。

## 8. B1 独立复核协议（G 指定：独立终端、从已核 ZIP 离线复算）

复核算子（供独立终端在自有授权下执行，建议 Mac Codex 或 Antigravity）：
1. `sha256sum` 缓存 ZIP == `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`（与 G 裁定一致）；
2. `unzip -l` 清点成员；解压至私有临时目录；
3. 复算成员 `xray`：35,434,620 B / `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`；ELF、执行位；
4. 目标三元组 `x86_64-unknown-linux-gnu`（`file` 输出 ELF 64-bit x86-64）；
5. 真机执行 `xray version` → `26.11.9 676eaf6`。
复核报告交锁负责人/所有者核准后，由锁所有者写入 executable 钉（本卡不写入）。Windows/Android 钉格式先例：`{path, size, sha256}`。

## 9. capabilities.rs 增补请求（补件三）

G 接受把 `crates/plugin-xray/src/capabilities.rs` 中 HOT_CONVERSION 常量（:32 `cfg!(windows)` → Linux 真值）与能力断言列为下一版提案最小增补。v2 正式请求：卡面白名单从 `X/{supervisor,lib}.rs` 增补 `X/capabilities.rs`（仅该常量与 `capabilities()` 内对应条目+测试断言；不扩其他 Unix/Android；不在 lib.rs 造第二份能力表——见 §11）。能力声明与证据绑定：只有已验证 Linux x86_64 的转换、真实 gRPC 控制、热更新、故障重放全部有证据才声明，缺证不声明。

## 10. 验收与限制（G 尾段对齐）

- WSL 定位：开发检查环境（与 PC-08a 当时 WSL 检查同地位）；正式验收为 Linux 目标 `sh tools/check-all`（含本卡 tests/linux_core.rs 真核用例，`PC07_XRAY_BIN`/等价 env 指向钉核）+ 区间 gitleaks；19a systemd 双形态、19a-R2 宿主就绪不在本卡。
- 保留用例：真核往返、并发转换不丢输出（6×40）、超限（256 MiB）、泄漏（错误/日志无配置字节）、崩溃（kill 后 replay 重建新流）、替换（§5 矩阵）。标 `#[ignore]` 显式启用，缺二进制如实标缺。
- 串行纪律：与 PC-09-fix2 的 `X/lib.rs` 无重叠（本卡不改 lib.rs）；capabilities.rs 仅 08a-linux1 认领范围（09-fix2 白名单无此文件）。

## 11. lib.rs 不改声明

v1 的 L1-R6 曾涉及 lib.rs 上层路径激活；v2 收窄：热转换在 Linux 的激活仅由 capabilities.rs 的 `HOT_CONVERSION` 常量翻转驱动（该常量是唯一 `cfg!(windows)` 源，capabilities.rs:32）。lib.rs 及 replay.rs 的调用分支全部是平台无关逻辑（已经由 Windows 全量测试覆盖），**卡面不再请求 lib.rs**（若 G 复审认为 replay 路径需 Linux 专项断言，按其指示另行最小增补）。文件白名单 v2 请求汇总：`X/{supervisor,capabilities}.rs` + `tests/linux_core.rs` + `contracts/core-lock.json`（待批，锁所有者写入）。

## 12. 本轮操作边界重申

零项目仓改动、零分支/worktree、零 Cargo 变更、零 unsafe。共享仓仅提交本提案两文件与项目记忆追加行。缓存实物保留待处置（§0）。全部 WSL 探测临时文件已清理，wsl --shutdown 已执行。
