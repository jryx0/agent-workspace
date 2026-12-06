---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b
model: 取证阶段 Gemini 4 Carbon (High)；成文阶段 Claude Opus 5.5 (Medium)
date: 2026-12-05
status: pre-application-awaiting-dispatch-review
base: origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# PC-18b 前置申请（daemon 运行编排 + tauri 瘦客户端）

人类 22:58 批准由本会话以 antigravity 身份认领，分支 `agent/antigravity/pc18b`，worktree `~/source/pCryoxy.wt/antigravity-pc18b`，均在批复后再建。本轮只读：未编码、未建 worktree、未跑构建/测试/门禁、未装依赖、主工作树未动。逐项证据、行号、测试矩阵见[详证](notes/2026-12-05-pCryoxy-PC18b前置申请详证-zhn-tbxg2iah-win.md)。

## 结论

1. **白名单**：`daemon-server` 的 service/main/usage/gateway/ipc/lib/tests，新增 `ipc/client.rs`、`linux_runtime.rs`、`tests/thin_client.rs`；`runtime-host` 的 `host.rs`、`recovery.rs`、`windows.rs`、`lib.rs`（≤2 行）；`tauri-app/src/lib.rs` 与新增 `client_mode.rs`；`docs/BUILD.md`；`tools/build-linux` 视 L1 而定。外部包新增 0；`daemon-server/Cargo.toml` 加已锁 `getrandom`，`tauri-app/Cargo.toml` 加 path 依赖 `pcryoxy-daemon`；`Cargo.lock` 只应改两个本地包的依赖列表，有任何新包即停手。
2. **公开契约不改**：`public_dto.rs`、`.proto`、生成物、`contracts/**` 都不动。确认回传等只用 daemon 本机 IPC 内部帧，ADR §3 冻结签名不变。
3. **Linux ABI v2**：在 `linux_runtime.rs` 里用 `libc::dlopen` 加载校验过哈希的桥 `.so`；UID 取 daemon 自身 euid，ticket 用 256-bit 随机数加 43 字节 base64url，只交出 SHA-256 verifier。ABI 码和 gRPC 拒绝统一映射到现有 `ErrorCode`（详证 §3.3）。Linux 禁入依赖保持 0。
   **阻塞**：Linux 核心没有 executable 钉，桥产物也未锁定，而且受限桥按 G6 不接受业务节点出站。所以本卡建议 L1：只证明绑定、鉴权和生命周期，生产路径保持 `UnsupportedCapability`/`planned`；Linux 钉和桥产物锁另立契约卡。
4. **瘦客户端**：桌面启动时对 `<root>/.writer.lock` 做 `try_lock`，这和 daemon 的 `WriterGuard` 用的是同一把 OS 锁。拿到锁就进便携模式，行为不变；拿不到就经 PC-18a 管道/socket 走客户端模式；拿不到又连不上就拒绝启动，不写目录。traffic/probe/订阅三个循环迁入 daemon。客户端退出只断开连接，不停 daemon。验收用真实 Xray 的 `#[ignore]` 集成测试：断开全部 IPC 后，经代理的长连接要继续收发。
5. **PC-21a 分界**：本卡独占 `host.rs`、`recovery.rs`、`windows.rs`；`relay.rs` 改 0 行，只调用现有公开方法；`lib.rs` 双方各 ≤2 行。PC-18b 先合入。
6. **测试**：每条验收对应的 L-CI 测试见详证 §6.1。Session 0/SCM、HKCU 代写、真实关窗点验移交 PC-10；systemd 账户和 Linux 真实数据面移交 PC-19a。
7. **232 路径**：本卡不改 `accept`，但客户端模式会更频繁地经过它。计划抽出纯判断函数做单测和变异检查，另加 1000 次裸 `CreateFileW` 开关压力测试。交付时会写明：OS 层能否经 Tokio 实际返回 232 仍未证实。

## 待裁定

L1/L2/L3；认证 RPC 证明用 (a) 已锁 h2 还是 (b) Go 测试旁证；客户端模式下文件/备份字节选 B1 或 B2；能否在 `ipc/windows.rs` 抽出纯函数；`--core-dir` 命名；作者与审核方模型厂商重叠（成文阶段与调度审核都是 Claude）。详见详证 §8。

## 未验证

WSL 能否离线构建桥 `.so`；`Cargo.lock` 实际差异；所有测试均未运行。
