---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux7
model: gpt-6.2-astra
---

## 开工与输入

`bash ~/.agent-shared/env/startup-check.sh --project pCryoxy` 0（v3.0.12，clean、unlocked，工具基线通过，pCryoxy 无挂起）；共享仓 `git pull --rebase origin main` 0。认领与人类契约授权提交 `e34bd7d`，`env/git-sync.sh` 0，两远端 0/0。项目 `git fetch origin`、`git worktree add --no-track -b agent/copilot/pc15a-ux7 <本卡目录> <基座>` 各 0。基座 `ec9c9abb8ae34e5123ded51955f6e7ff90aee556`。新增认领行的首次定位未命中，不涉及历史修改。

在主树 `git diff --binary --output=<仓外临时文件>` 0，`git apply --numstat` 对应恰好 8 个文件；SHA-256 见主交接。本卡树 `git apply --3way <补丁>` 1，仅 relay.rs 冲突；`git restore --source=<基座> --staged --worktree -- crates/plugin-xray/proto.lock ui/src/api/generated.ts` 0。未对主树执行 restore、stash、checkout 或 merge。

## 串行命令

各门禁开始前检查 Windows 构建进程及 WSL cargo/rustc，未发现其他 worktree 门禁；本卡不并行跑门禁。Windows 使用 env/toolchain.md 的隔离工具链和进程 PATH；`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`。WSL 从同一 Windows worktree 运行，Rust 1.100.0，已有 registry 与 Zig 0.16.0 cc wrapper，单独 target 目录。未安装工具链。下表中 `BASE` 为上列完整 SHA。

| 命令 | 实际结果 |
|---|---|
| `cargo test --locked --offline -p runtime-host --lib lan_relay_keeps_core_listeners_private_without_changing_auth_or_probe` | 基座仅加测试；首次因夹具对无 Debug 错误调用 unwrap 编译 101，修夹具后断言失败 101（实际 `0.0.0.0`）；套补丁后同一断言 0。验证生成配置、业务端口与账号、完整探针配置，未开通配监听。 |
| `cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --write ui/src/api/generated.ts`，再同命令 `--check` | 各 0。按实际字节对 `proto.lock` 的 `typescript.files` 重算 SHA-256，仅两项变化；`node tools/check-proto.mjs <protoc-29.5>` 0（9 proto、3 TS 相关摘要、descriptor 与 31 RPC）。 |
| `corepack pnpm install --frozen-lockfile --offline --reporter=append-only` | 0，仅本卡 worktree；80 resolved、80 reused、0 downloaded、80 added。工具版本 12.21.0。 |
| `cargo test --locked --offline -p runtime-host -p plugin-xray` | Win/WSL 各 0。runtime-host 102/100，plugin-xray 各 69。首次 Windows 套件中断：新测试的模拟核心未关闭上游导致等待；修为 accept 后关闭、relay 限时 5s，单测 0，完整双端均过。WSL 首次临时 runner 因 CRLF 返回 127，修 LF 后通过。 |
| `cargo test --locked --offline -p runtime-host --test windows_core -- --ignored` | 0，1 passed。仅给该进程指定 `PC07_XRAY_BIN`；`xray.exe version` 为 26.11.9 / 676eaf6，文件 SHA-256 `1ca7a2cf61ba2c5d20b21a80d405b57933939751081cb289f07bd8ddf7cc3185`。 |
| `node --experimental-strip-types --test --test-concurrency=1 <ui/src 下全部 6 个 *.test.mjs>` | 0，14 passed、0 skipped。 |
| `cargo clippy --locked --offline -p runtime-host -p plugin-xray -p plugin-sdk --all-targets --all-features --target T -- -D warnings` | Windows MSVC x64 / WSL Linux GNU x64 / Android arm64 / Android x64，均 0，Android 使用已有 NDK r29。 |
| `tools/check-all.ps1 -GitRange BASE..HEAD` | 0。7/7：fmt、TS 零漂移、前端类型与 Vite build、workspace Clippy、workspace 测试（294 passed、34 既有 ignored）、proto、Gitleaks。 |
| `gitleaks git --log-opts=BASE..HEAD --no-banner --redact .` | 0，提交后区间为 1 commit / 11,039 bytes / no leaks。提交前也扫描了实际暂存改动。 |
| `git push -u origin HEAD:refs/heads/agent/copilot/pc15a-ux7`；`git ls-remote`；`git rev-list --left-right --count HEAD...@{u}` | 各 0；远端作者 SHA `cf69ec8416cb848f9c1557ee6dbfb6dbda65ee12`，0/0；main SHA 未变。Git 旧 credential-manager 路径提示未改，不影响退出码。 |

## 验证边界

- `windows.rs:43` 与 `host.rs:932` 都对 `core_inbound_configuration` 的结果调用 `rewrite_inbounds`。本卡验证生成配置，而非通过 LAN 接入探测内部端口。
- TCP 使用真实回环套接字和注入的文档保留地址；UDP 用关联的对端驱动按目标建流/落盘；原有真实回环 SOCKS5 UDP 转发与 PC-18a shutdown/drain 测试也通过。未借用本机 LAN 地址，不宣称跨设备联通、真实远端来源或物理网卡监听实测。
- 既有 ignored 除单独执行的 `windows_core` 外未强制运行；Android 仅编译检查。未做 APK/真机、生产部署、人工 GUI 点验。
- 原始测试日志在本机会话 `49a343e7-ae8e-4e73-99cd-5c4e34e159d0` 的 `files/`。主工作树与他人 worktree 不动；作者树 `~/source/pCryoxy.wt/copilot-pc15a-ux7` 保留供本卡交接，不得复作其他卡。
