# PC-08a-linux1 返修落码回执（workbuddy）

- 卡：PC-08a-linux1 · Linux 核心校验与私有转换（返修落码）
- 执行者：workbuddy @ zhn-tbxg2iah-win（GLM-5.3）
- 基座：Gitee main `60d5e50`（分支基点）
- 分支：`agent/workbuddy/pc08a-linux1` @ **`fa98f9d`**（已推 Gitee origin + GitHub 备份，工作树干净）
- 范围：G 白名单 `crates/plugin-xray/src/{supervisor,capabilities}.rs` + `crates/plugin-xray/tests/linux_core.rs`；`contracts/core-lock.json` 未动（B1 executable 钉未写，待锁负责人复核签署）

## G 返修五项对照

| 项 | 落码 |
|---|---|
| B2 截止机制 | `convert_to_protobuf`（Linux）三线程 scope：写线程借用栈上 JSON（`thread::scope`，零拷贝）、读线程 `drain_capped`（256 MiB 限额，超限即停）、协调线程 `recv_timeout` 唯一截止（不被读写阻塞）。超时 → kill+wait 收束。`ReadOutcome` 三态：Done/OverLimit(→InvalidConfig)/Failed(→Unavailable)。子进程退出带同一截止轮询（`wait_with_deadline`）后才 join 写线程，防满管道永久阻塞。 |
| 往返判据修正 | tests/linux_core.rs `conversion_semantics_for_the_four_request_classes`：空请求（parse 成功但无 outbounds 无 router）、仅出站（tag 往返+协议 TypedMessage 类型核验）、仅路由（router 存在且类型正确、零新增出站）、两者均有。截断注入必被 parse 拒绝。不假定长度前缀；跨平台 SHA 未用作门禁。 |
| B5 未闭合 | Unix 专属 `still_matches`：每次 spawn 前对持有句柄全量 re-hash（`read_at` 位置无关读，并发零游标竞态；**禁 mtime/size 跳过**，G 指定档位）。执行经 `/proc/self/fd/N`（已验 inode，抗路径替换）；/proc 不可用即拒绝不回退。就地改写双层防御：执行期内核 ETXTBSY + 非执行窗口 re-hash 拒绝（测试矩阵实证）。**代价如实列明：35 MB 全量哈希每次 spawn ~0.3 s**，测试实测 6 路并发×多次转换全部按期完成。Windows 侧 share_mode 不可变语义保留，跳过 re-hash，spawn 路径字节级零变化。 |
| B3/B4 撤回 | 零 unsafe、零新依赖、零清单变化（`thread::scope`/`recv_timeout`/`read_at` 均为 std 稳定 API）。孤儿处置维持移交 19a-R2 申报边界。 |
| 范围裁定 | lib.rs 零改动（`convert_to_protobuf` 调用点与签名兼容）。capabilities.rs 仅 `HOT_CONVERSION` 常量+注释。 |

## 关键实测更正（v2 详证错误修正）

**`-o /dev/stdout` 通道不纯**：core 的用法提示（37 B "Output ProtoBuf file is..."）与 `[Info] Reading config` 日志**均写 stdout**，混在产物前；protobuf 与文本无可靠边界（空配置产物以可打印字符开头）。**v2 详证「stdout 288 B 纯 protobuf 与文件模式 cmp 一致」表述错误**——G 复审时点名的「stderr 0 B 与提示写 stderr 的文字仍需统一」由此坐实。

**替代通道（已验证）**：`convert pb -o /proc/self/fd/2`——protobuf 写子进程自身 fd2（我们的私有 stderr 管道），提示与日志走 stdout（丢弃）。实测：正常 207 B 纯 protobuf 与文件模式逐字节一致；坏 JSON exit 1（fd2 是错误文本，被 exit 门禁拒绝）；空配置 exit 0 + 130 B 纯 protobuf；未知协议 exit 1。**exit 码为唯一门禁**，fd2 内容仅在 exit 0 时作为产物。

## 验证矩阵

| 检查 | Windows | Linux (WSL Ubuntu 24.04, copilot 1.100.0 + zig cc) |
|---|---|---|
| cargo fmt --check | 0 diff | 0 diff |
| cargo clippy --tests | 0 告警 | 0 告警 |
| cargo check --tests | 0/0 | 0/0 |
| lib 单测（含真核） | 75 过 0 挂 | 79 过 0 挂 |
| 集成测试 | core_control 11 + local_interop 11 全过 | linux_core 6/6 全过 |
| gitleaks | 0 leaks | — |

Linux 真核测试运行方式：WSL 原生路径（~/pc08a-check，tar 拷贝排除 target），`PC07_XRAY_BIN` 指向缓存 Linux 核（v26.11.9，ZIP 钉已核验）。**B1 说明**：项目仓 core-lock.json 无 Linux executable 钉，真核测试在 WSL 副本注入待批值 `{path:"xray", size:35434620, sha256:"e87bce58…66d"}` 验证通过；B1 会签落钉后测试即原生通过，无需改代码。

## 遗留

- B1 executable 钉：待锁负责人独立复核签署（获准终端从已锁 ZIP 复算五步算子）后写入 core-lock.json；写入后 Linux 侧门禁测试为回归项。
- 19a-R2 / PC-19a 联合验收：常驻核心跨进程归属、崩溃清理、重启前核验（本卡不签常驻恢复）。
