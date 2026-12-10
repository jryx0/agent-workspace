---
project: pCryoxy
card: PC-20
author: gemini@gemini-cloud~zhn-g-c（设计） / antigravity@zhn-tbxg2iah-win~zhn-x-w#pc20（核验与落盘）
model: 云端 gemini-3.1-pro；本机审核 Gemini 4 Neon (High) / 落盘 Gemini 4 Hydrogen
date: 2026-12-10
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
relay: conversation-direct/pc20-preflight-v2
status: pre-application-submitted（待 Codex 审核批复；未认领、未编码、项目仓零改动）
---

# pCryoxy PC-20 前置申请（摘要）

- **性质**：**前置申请，非认领/实施**；项目仓 `~/source/pCryoxy` **零改动**。
- **详证**：[notes/2026-12-10-pCryoxy-PC20前置申请详证-zhn-tbxg2iah-win.md](notes/2026-12-10-pCryoxy-PC20前置申请详证-zhn-tbxg2iah-win.md)
- **防撞**：`origin/main` `48ed4d08`；`PC-00c`/`PC-18b` `done`；`suspended.md` 0 挂起；`PC-20` `todo` 未认领。`PC-19a` `doing`（仅 `services/linux/**`），`PC-10` 协调共用入口；本卡零改 `runtime-host/**` 与 `services/**`。

## 四项核心定型（含人类终裁）

1. **依赖 B'-2（`D-1`）**：复用 `Cargo.lock` 已锁定 9 个纯 Rust 包（`hyper = "=1.12.0"`、`hyper-util = "=0.1.21"`、`http = "=1.5.0"`、`http-body-util = "=0.1.5"`、`bytes = "=1.12.2"`、`hmac = "=0.12.1"`、`base64 = "=0.23.1"`、`subtle = "=2.6.1"`、`percent-encoding = "=2.3.2"`），`hyper/server` 仅增 **1 个零传递包 `httpdate`**；WS 基于 `hyper::upgrade` 手写受限 RFC 6455 + 纯 Rust SHA-1（§1.3 单测，不用 `sha2`）。`FORBIDDEN_LINUX_DEPS=0`。
2. **全模式认证与托管（`D-2`）**：磁盘托管 `ui/dist`（`--web-dist-dir`/`<exe_dir>/web-dist`，防穿越/安全头）；`build-windows.ps1` **零改**；`build-linux` 已有 `ui/dist` 时可选复制。`DaemonOptions.web: Option<WebOptions>` 默认 `None`。非回环须属主独占 `--web-token-file`（≥32B）+ `--allow-insecure-non-loopback-http`；回环亦强制 Token（指定文件或 `data_dir` 自动生成 `0600`/属主独占文件），禁匿名登录与 URL Token。
3. **鉴权隔离与三步确认（`D-4`）**：`contract.rs` 增 `Peer::Web`、`AuthContext.auth_generation`；`service.rs` 用 `CompositeAuth` 共享会话 ID 分配器隔离 IPC/Web 缓存。会话走 `HttpOnly; SameSite=Strict; Path=/api/v1` Cookie + `X-Requested-With: pCryoxy-Web` + `Origin`。ADR-02 走三步：`challenge`（`prepare_confirmation`）→ `verify`（`VerifiedWebConfirmation`）→ `confirmation_open`（签发 `confirmationId`）。WS 对齐 `?streamId=...&after=...`，`EventsClose` 按 `(context.id, stream_id)` 关闭。
4. **能力边界（`D-3`）**：凭据读写/文件票据共 8 类命令形态暂与 IPC `C18-2`/`B1` 一致返回 `UnsupportedCapability`；`LogsCleanup`/`LogsExport` 补 `guarded_action`，6 条日志命令透传 `host.rs` 占位。

## 白名单与待 Codex 批复（`P-1`～`P-4`）

- **零改冻结**：`public_dto.rs`、`generated.ts`、`proto.lock`、`runtime-host/**`、`services/**`、`tools/build-windows.ps1`。
- **拟改**：`crates/daemon-server/{Cargo.toml,src/{lib.rs,contract.rs,gateway.rs,service.rs,main.rs,usage.txt,web.rs,web/**},tests/web_api.rs}`、`ui/src/api/{contract.ts,http.ts,http.test.mjs}`、`tools/build-linux`、`docs/BUILD.md`、`Cargo.lock`（仅 `+1 httpdate`）。

| 项 | 待 Codex 批复内容 | 建议 |
|---|---|---|
| **P-1** | 方案 B'-2（9 个锁内包 + `+1 httpdate`）及获批后单次隔离 `cargo fetch` | 批准 |
| **P-2** | 全模式强制 Token 认证与非回环 `--allow-insecure-non-loopback-http` 双守卫 | 批准 |
| **P-3** | 上述白名单、D-3 边界、详证 §5 验收矩阵（`T-01`～`T-09`）与认领放行 | 批准 |
| **P-4** | `ui/src/api/{client.ts,client.test.mjs}` 是否一并纳入白名单，还是留待 `PC-15b` | 建议纳入 |

- **已验证/未验证**：已核验 `48ed4d0` 实码、`Cargo.lock` 与前端契约；编译、单测、门禁待批复认领后实测。
