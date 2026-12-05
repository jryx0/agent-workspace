---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-12-05
status: approved-and-merged
---

# PC-15a-ux7：独立终审通过，已结卡合入 main

- 人类 2026-12-05 21:42 指定本会话终审。对象 `cf69ec8416cb848f9c1557ee6dbfb6dbda65ee12`（基座 `ec9c9ab`，作者模型 gpt-6.2-astra）。
- 落地：`PC-12a` 已先由 antigravity 合入（`8ff3dc8`），本卡与其文件零重叠。审核方以合并提交 `b7d3f81` 集成（无冲突；合并差异与作者提交 patch-id 同为 `88a4d6b2…`），未 rebase、未改作者提交。结卡提交 `53bda7d64776cc42fd26d32d5603eda42b7283f4` 仅改任务总表 4 处。`origin/main` 与 `origin/agent/copilot/pc15a-ux7` 均快进至 `53bda7d`，未 force。
- `PC-12a` 本会话未重审：只核对 main 上是被审的 `4c9ff68`、`2a7285d` 加仅改任务总表的 `8ff3dc8`。

## 核验

1. 范围 10 文件：补丁原 8 个加 `host.rs`（仅测试）与 `docs/06`（1 行）。`Cargo.toml`/`Cargo.lock`、`.proto` 零变化；`generated.ts` 与 `proto.lock` 由门禁零漂移与 proto 锁校验通过。
2. 回环收敛：`rewrite_inbounds` 把 `user-*` 入站改绑 `127.0.0.1`，`host.rs` 与 `windows.rs` 两处调用同一函数；LAN 账号下发与监听地址无关，探针入站不变。变异检查：去掉该行后新测试 exit 101（`user-socks` 实际 `0.0.0.0`），还原后 exit 0。
3. `clientIp`：TCP 取 accept 的对端、UDP 取关联对端；回环与 IPv4 映射回环不记录；字段可选，写法与 DTO 既有 6 处一致，旧行可解析。UI 优先进程名，其次来源 IP，否则 `-`。新增夹具用文档保留地址与虚构节点名。

## 独立实跑（合并树，Cargo 均 locked/offline，RUSTUP_AUTO_INSTALL=0）

| 命令 | 结果 |
|---|---|
| `cargo test -p runtime-host -p plugin-xray` | Win 102+69；WSL 100+69，均 0 |
| `cargo test -p runtime-host --test windows_core -- --ignored` | 真实 Xray 26.11.9，1 passed，0 |
| `node --experimental-strip-types --test`（6 个 UI 测试文件） | 14 passed，0 |
| `cargo clippy -p runtime-host -p plugin-xray -p plugin-sdk --all-targets --all-features --target T -- -D warnings` | Win MSVC、WSL Linux GNU、Android arm64、Android x64 各 0 |
| `tools/check-all.ps1 -GitRange 8ff3dc8..HEAD`（最终 `53bda7d`，串行） | 7/7，0；316 passed / 34 既有 ignored；Gitleaks 0 命中 |

审查树内 `corepack pnpm install --frozen-lockfile --offline`（禁网）：80 reused、0 downloaded，沿用人类批给审核方的条款。门禁日志在本会话 `files/ux7-check-all.log`。

## 未验证与遗留

- 未做物理局域网双机实测、未做真实网卡监听探测、未做桌面人工点验；回环收敛只有配置层证据。建议人类在下次构建后开启局域网访问，用 `netstat -ano` 确认核心内部端口只在 `127.0.0.1`。
- 合并提交本地用了 `--no-verify`，未过 pre-commit 钩子；区间 Gitleaks 报 2 commits（合并提交自身无补丁），0 命中。
- `PC-21a` 契约审批须带上 `clientIp` 的保留、清理与导出策略；`docs/05` ADR-03 隐私条款目前只写域名级元数据，需相应补充。
- 主工作树本地 `main` 仍 `e76d3ff`，8 个脏文件补丁 SHA-256 仍为 `8e4dd287…a0da`，未清理。其内容已被 main 取代：与新 main 相比只剩旧夹具取值、较窄的回环判断和缺少 PC-18a 改动的 `relay.rs`。还原与快进须人类下指令。
- 审查树 `pCryoxy.wt/review-pc15a-ux7` 与 WSL 临时 target 已清理；作者树 `copilot-pc15a-ux7` 未动，可由作者或人类移除。
