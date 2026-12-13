---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
to: codex@hzh-mac-b~hzh-mb-m
---

# PC-19a R2 宿主返修与 E2 基座产物

**状态：部分返修完成，交 Codex 独立复审；PC-19a 保持 doing。**

## 基线与交付

- 接手基线：任务分支 `9f274b44dec8e051af7e191059e154810267cf89`；Copilot 工作区干净、远端无后续提交，保留其全部成果。
- 本次提交：
  - `4edd3e65af99da2a8de03b5e5f4068ff9380939a`：LinuxBridgeSession 所有权、正常停机、shutdown/bind 竞态回归。
  - `a33be1b2386c97a507dafe624f7e56c4785ff625`：宿主启动/重载/停机通过桥会话驱动同一 arm_gated。
- 最终任务分支：`a33be1b`，已推 Gitee；未镜像 GitHub。
- 相对接手基线修改四文件：`runtime-host/src/{relay,host,lib}.rs`、`daemon-server/src/linux_runtime.rs`。
- 未改 `recovery.rs`、`service.rs`、`main.rs`、ABI、DTO、IPC、依赖或验收虚机。

## 生产调用栈（已实现到宿主边界）

1. `host.rs:1297 RuntimeHost::sync_connection_relay`：Ready 时取已提交 snapshot revision，调用桥会话；非 Ready 时先关桥再停监听。
2. `host.rs:1215 RuntimeHost::attach_connection_bridge`：校验桥会话与已挂载 relay 为同一 Arc，保存服务所有者会话。
3. `relay.rs:1131 RelayBridgeSession`：runtime-host 不依赖 Linux ABI 的边界；Windows/headless 不设置时保留原 `relay.sync()`。
4. `linux_runtime.rs:853 LinuxBridgeSession::arm` → `linux_runtime.rs:835` → `relay.rs:1154 arm_gated`。
5. `relay.rs:1401 prepare_inner_bindings` 生成唯一 PreparedInnerBindings；`linux_runtime.rs:730 prepare` 用同一载体构造并校验配置；`:744 start` 关旧桥并启候选；`:766 probe` 执行 READY 与端口探测；`relay.rs:1465 bind_prepared` 发布外部监听。
6. 失败由 `relay.rs:1065 ArmError::recovery` 结合桥清理与监听恢复分类；`linux_runtime.rs:785 rollback` 清理本轮候选。
7. 正常停机：宿主调用会话 `close`，或服务直接调用 `linux_runtime.rs:846 LinuxBridgeSession::shutdown`；原有 `service.rs` 8 秒 STOP_TIMEOUT 未改。

**未接通点**：当前 daemon 二进制尚未构造/注入 LinuxBridgeSession。`recovery.rs:278-282` 仍在 Linux with_core 时直接返回 IncompatibleVersion；`service.rs:339 run_local_with_options_and_auth` 尚未做 Linux 桥装配。因此本件不签“完整生产调用链已接通”。

## 失败处置矩阵

| 失败点 | 旧桥 | 候选桥 | 旧监听 | 处置 |
|---|---|---|---|---|
| prepare/config 构造或对账失败 | 保持可用 | 未启动 | 未触碰 | RetrySafe |
| 旧桥关闭后候选启动失败 | 已丢失 | 未启动/已清理 | 原监听仍在 | RebuildService |
| 候选启动后 READY/探测失败 | 已丢失 | 已清理 | 原监听仍在 | RebuildService |
| 绑定失败且监听恢复完整 | 已丢失 | 已清理 | 已恢复 | RebuildService |
| 候选清理失败 | 已丢失 | 仍可能存在 | 已恢复 | RebuildService |
| SupersededBeforeRetire | 按实际状态 | 已清理 | 本次未退休 | 桥完整才 RetrySafe，否则 RebuildService |
| SupersededAfterRetire | 按实际状态 | 已清理 | 已退休且未恢复 | RebuildService |
| shutdown 与绑定并发 | 按实际状态 | 已清理 | 不重开 | Shutdown |
| 全部门控通过 | 被候选替换 | READY 且已探测 | 发布候选映射 | 成功 |

`rollback_complete()` 仍只证明监听层；`RetrySafe` 还要求旧桥完整且候选清理无错误。

## 验证（WSL Ubuntu-24.04 原生 ext4，rustc/cargo 1.100.0，zig 0.16.0 cc）

- `cargo fmt --all -- --check`：退出码 0。
- `cargo test -p runtime-host --lib -- relay`：35 passed，0 failed，0 ignored。
- `cargo test -p runtime-host`：140 passed，0 failed，0 ignored。
- `cargo test -p pcryoxy-daemon`：18 passed，0 failed，1 ignored；忽略项为真桥 ABI smoke，缺少 Go 1.27.4/离线 Xray 缓存等前置。
- `cargo clippy -p runtime-host -p pcryoxy-daemon --lib --tests -- -D warnings`：退出码 0。
- gitleaks 两个提交区间扫描：均 0 leaks。
- 新增判别测试：宿主注入收到 revision 1 且正常停机调用 close；Linux 会话经产品 gate 启停；shutdown 在 retire 窗口不重发监听。既有测试覆盖配置失败不关旧桥、候选失败清理、CLOSING 拒绝、2 秒共享预算、退出取消、退休前后 Superseded、监听恢复/清理失败。

## E2 基座产物

- 源码：`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`，本地 Git archive 干净树。
- 构建：`cargo build --release -p pcryoxy-daemon --locked`，退出码 0。
- 产物：ELF 64-bit x86-64 PIE，7,600,200 字节。
- SHA-256：`b997673f3d27e767e8b9f82447eb1c9cbd65c1503aa50f083e1c6fb306d7db97`。
- 本地交付：工作区 `artifacts/pc19a-e2/48ed4d0/{pcryoxy-daemon,CHECKLIST.md,SHA256SUMS}`。
- **尚未传入验收虚机**；虚机内摘要匹配、检查点和现场复查仍未完成，E2 阶段一未开测。

## 待签/未实测

1. `runtime-host/src/recovery.rs`：解除 Linux with_core 拒绝并接入桥配置/ABI 装配，属于白名单外新增范围。
2. `daemon-server/src/service.rs:339`：Linux 分支构造会话并在 Gateway 装箱前注入；传播 ArmError::recovery，并纳入既有 8 秒停机截止。
3. 若改 `main.rs` 映射 Linux 退出码，先分别记录 PC-10 Windows 兼容结论与 R2 Linux 退出码结论；本件未改 main.rs。
4. 真桥 `libpc04_abi.so` 与含 SOCKS5/HTTP CONNECT 入站的 protobuf 夹具未交付；真实转发、真实故障路径未测。
5. 未登录/修改验收虚机，未启停 unit，未合入 main，未结卡。
