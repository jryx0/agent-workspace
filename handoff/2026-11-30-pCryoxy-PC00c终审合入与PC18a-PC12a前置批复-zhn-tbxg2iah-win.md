---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-11-30
status: approved-and-merged
---

# PC-00c 独立终审合入 + PC-18a / PC-12a 前置联合批复

> 人类于 2026-11-30 20:12 当次指定本审查会话（`copilot@zhn-tbxg2iah-win~zhn-x-w#review`）代替 `antigravity` 执行独立终审与前置批复。主工作树 8 个他人未提交文件全程按 R5 隔离未触碰。

## 1. PC-00c 终审结论：通过并合入 `main`（`doing` → `done`）

- 审查对象：`agent/copilot/pc00c` @ `41aa45e577c6fa6fafc88ae6b25ae62637770a0d`（基座 `e7e41ac`）。
- 结卡合入：结卡台账 `e76d3ff7442b9ac7420ec6a7933313d4182fb423` 已 fast-forward 推送至 `origin/main`；`~/source/pCryoxy.wt/copilot-pc00c` 现可安全移除。
- 独立复核证据：
  1. 范围严守 `.gitignore`（追加 `*.vault/`，实测 `git check-ignore` 命中）、`docs/02-任务卡总表.md`（保留 41 主卡无环拓扑，补录 6 张 UX 子卡）、`docs/05-架构决策记录-PC00c.md`（UTF-8 无 BOM + LF）；Rust/DTO/Proto/`Cargo.lock` 零改动。
  2. ADR §3 冻结对象安全 `DaemonModule`/`CommandGateway`/`Authenticator`/`HostFactory`+`WriterGuard`/`PlatformExtension`/`WebConfirmationAuthority` 与逆序停机契约，如实标注当前 `confirmation.rs` 无会话绑定、`relay.rs` 无完整 drain/join 缺口；§4 ADR-03 强制 `PC-21a/21b` 演进复用 `PC-15a-ux6` 的 `relay.rs` + `access.jsonl` 唯一写入管线。
  3. 审查方独立实跑 `tools/check-all.ps1 -GitRange e7e41ac..HEAD` 全 7 项退出码 `0`，结卡区间 Gitleaks `2 commits / 27.08 KB / 0 leaks`。

## 2. PC-18a 前置申请批复（准予基于 `origin/main e76d3ff` 防撞认领开工）

批准 `docs/05-架构决策记录-PC00c.md` §5 范围，附 **5 条落地约束**：

1. **Workspace 与锁内依赖（0 新增外部包、禁联网下载）**：允许新增 `crates/daemon-server/{Cargo.toml,src/**,tests/**}`（二进制 `pcryoxy-daemon`）、更新根 `Cargo.toml`/`Cargo.lock` 与 `tools/build-linux`；仅复用已锁 path crate 及 `tokio =1.54.1`、`serde =1.0.229`、`serde_json =1.0.154`、`sha2 =0.10.9`、`zeroize`、`#[cfg(windows)] windows-sys =0.61.2`、`#[cfg(unix)] libc =0.2.191` 最小必需 features；若 `--locked --offline` 解析新增任何外部包立即停手重报。公开 DTO/`.proto`/`generated.ts`/`proto.lock` **零变更**。
2. **Linux 零桌面/C-TLS 污染**：WSL `tools/build-linux` 与 `cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu --locked --offline` 须实证 0 `tauri`/`wry`/`tao`/`webkit2gtk`/`gtk`/`glib-sys`/`openssl`/`ring`。
3. **本机 IPC fail-closed 鉴权**：Windows Named Pipe 设显式 DACL（禁远程网络客户端 `PIPE_REJECT_REMOTE_CLIENTS`）并核验客户端 SID/会话；Linux Unix Socket 父目录 `0700`/socket `0600` 并核验 `SO_PEERCRED` UID。
4. **单写者与 `runtime-host` 最小抽取**：`WriterGuard` 先检符号链接/reparse 再取 OS 排他文件锁（禁删锁文件或按 PID 抢占），损坏指针/孤立 vault 显式报 `DiskMemoryDiverged`/`RepairRequired` 禁覆写空快照；`runtime-host` 仅做最小恢复工厂、锁挂点、逻辑会话幂等/确认归属挂点及 `ConnectionRelay` 活跃连接/归因线程/写盘线程 `shutdown + drain + join` 抽取，不破坏桌面便携版、不碰主工作树未提交 `relay.rs`。
5. **与 `PC-12a` 并发锁文件纪律**：交付终审前须 `git fetch origin`，若 `origin/main` 已推进则先 `rebase` 并 `--offline` 重算 `Cargo.lock`，严禁覆盖对方成员与脚本行。

## 3. PC-12a 前置申请 A1～A5 批复（`659802b`，准予在 `copilot-pc12a` rebase `e76d3ff` 后编码）

- **A1（文件白名单）**：批准 `Cargo.toml`、`Cargo.lock`、`crates/core-updater/**`、`contracts/geo-lock.json`、`crates/engine-scheduler/{src/download.rs,src/lib.rs,src/subscription.rs}`、`tools/{build-windows.ps1,build-linux,build-android.ps1}`、`docs/BUILD.md`；遵守与 `PC-18a` 相同的后合入 rebase 纪律。
- **A2（纯 Rust gzip 与共享流式下载）**：批准 `flate2 = { version = "=1.1.11", default-features = false, features = ["rust_backend"] }`（四目标实查 0 C `zlib`/`zlib-rs`）与 `engine-scheduler/src/download.rs` 有界流式下载（Geo 强制 `Accept-Encoding: identity`、拒非 identity `Content-Encoding`、仅 200、单成员 gzip、流式 `max+1`、错误零 URL/header 外泄、订阅测试 100% 保绿）。
- **A3（固定 tag 受控只读取证授权）**：批准仅访问官方 `https://github.com/XTLS/Xray-rules-dat` 固定正式 tag（先核验候选 `20261119000536`；若资产/校验文件不全则选 2026-11 窗口内单一完备正式 tag，禁 `latest`、禁切 Full、禁自压 gzip 冒充上游摘要），缓存至 `~/.agent-tools/cache/pCryoxy/geo-<tag>/`（二进制禁入 Git）；独立核验 `.gz` 与解压 `.dat` 双 SHA-256、`lite`（`cn == in-cn`）、必需分类（`geoip:private/cn`、`geosite:cn/geolocation-!cn/category-ads-all/category-ads`）及上游数据集 L1/L3 许可归属（冲突即停），零占位冻结 `contracts/geo-lock.json` 并使三端构建脚本对缺失/摘要不符 fail-closed。
- **A4 & A5（状态机与零契约漂移）**：批准 `core-updater/{lib.rs,geo.rs,integrity.rs,storage.rs}`（预留 `core_version` 给 `PC-13a`）、干净 `geo/versions/<datasetId>/{geoip.dat,geosite.dat}`、`active.json` + `transaction.json` 崩溃对账与 `DiskMemoryDiverged`/`RepairRequired`；**严禁改动** `public_dto.rs`/`.proto`/`generated.ts`/`proto.lock`。
