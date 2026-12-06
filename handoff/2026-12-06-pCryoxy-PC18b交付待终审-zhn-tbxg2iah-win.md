---
from: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc18b
to: dispatch / OpenAI 独立终审
project: pCryoxy
card: PC-18b
status: doing（待 OpenAI 独立终审）
branch: agent/antigravity/pc18b
commit: 365d1976c699d3763c343be68471878c6216296c
base: origin/main (b754a4e)
model: 前置取证 Gemini 4 Carbon (High)；前置成文 Claude Opus 5.5 (Medium)；实施规划 Gemini 4 Carbon (Medium) / Claude Opus 5.5 (Medium) / Gemini 4 Neon (High)；实施编码与验证 Gemini 4 Hydrogen
date: 2026-12-06
---

# PC-18b 交付待终审摘要

## 1. 交付范围与白名单核对

- 仓库：`pCryoxy`，分支 `agent/antigravity/pc18b`（已快进合入 `origin/main` `b754a4e`，提交 `365d1976c699d3763c343be68471878c6216296c`，共 25 个白名单文件，已推远端，未合 `main`，未标 `done`）。
- 边界守恒：`crates/runtime-host/src/relay.rs` **0 行改动**；`Cargo.lock` 仅新增 2 条工作区本地依赖边（`0` 新增外部包）；`crates/daemon-server/src/ipc/windows.rs` 仅抽离纯函数 `should_rebuild_on_accept_error`；`tools/build-linux`、`public_dto.rs`、`.proto`、`ui/src/**`、`native/xray-bridge/**` 均未修改。

## 2. 核心实现与 C18-1～C18-7 落实

- **C18-1 单写者与锁优先**：`portable.rs` 先校验目录重解析点/Win32 DACL 并以 `try_lock` 取得 `.writer.lock`，再执行探针/双锁迁移/打开宿主；仅真实 `WouldBlock` 切换瘦客户端，权限/I/O 错误拒绝启动；客户端与拒启路径零写入。
- **C18-2/B1 双向鉴权与隔离**：`ipc/client.rs` 校验服务端 PID/Session/User SID/Logon SID；禁用凭据明文返回/替换及文件导入/备份（B1 返回 `unsupported_capability`，零孤儿票据）；敏感回复不进网关缓存，长任务归属绑定 `context.peer`。
- **C18-3/C18-4 无锁等待与停机顺序**：IPC 确认绑定连接/主体/动作/目标/revision/16B 一次性 nonce（60s TTL、断连撤回）；确认等待、探活与订阅下载均不持网关/宿主锁；停机先停 IPC 并 `join` 后台循环后再释放 `.writer.lock`。
- **C18-5 Linux ABI v2 (L1)**：`linux_runtime.rs` 以 `0400` 暂存 + SHA-256 + `/proc/self/fd/<n>` `dlopen`（不 `dlclose`）绑定四符号，`0700` 父目录 + `0600` socket + 32B 一次性 ticket；生产 `supportStatus` 保持 `planned`。
- **C18-6/C18-7 关窗不断流与门禁**：`client_mode.rs` + `tauri-app/src/lib.rs` 瘦客户端退出仅断开连接（不调 `stop_public`）；已完成基于 `b754a4e` 的 rebase 与全量串行门禁。

## 3. 门禁与实测摘要（详见 `notes/`）

- `tools/check-all.ps1 -GitRange origin/main..HEAD`：**7/7 exit 0**（含 `cargo fmt --check`、TS DTO 零漂移、`vite build`、workspace 严格 Clippy、workspace 全量测试、`check-proto.mjs`、区间 Gitleaks **0 泄露**）。
- 四目标严格 Clippy（`-D warnings`）：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-linux-android`、`x86_64-linux-android` 全通过。
- Linux 构件与依赖：`sh tools/build-linux` exit 0；`FORBIDDEN_LINUX_DEPS=0`。
- 232 变异自检：删去 `ERROR_NO_DATA (232)` 判定后单测失败，恢复后通过；`lifecycle` 1000 次 Win32 `CreateFileW`/`CloseHandle` 压测通过。
- 真核 `xray.exe v26.11.9` + Geo 断连不断流（`thin_client`）：断全部 IPC 后存量 TCP 流继续收发、新建连接正常、重连状态一致，`windows_core` 与 `thin_client` 均通过。
- WSL 离线真实 `libpc04_abi.so` FFI + Go gRPC 客户端（`linux_abi_smoke`）：有效/缺省/重复/错误 ticket、错 UID（`PermissionDenied`）、重启轮换淘汰旧 ticket 全通过。
- 隔离人工测试包：`C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc18b\manual-bundle`（已预建空 `data\`，CLI 启停与锁冲突烟测通过并已清理测试凭据）。

详细命令、逐项 SHA-256、测试记录及已验证/未验证边界见：
`handoff/notes/2026-12-06-pCryoxy-PC18b交付详证与人工测试包-zhn-tbxg2iah-win.md`
