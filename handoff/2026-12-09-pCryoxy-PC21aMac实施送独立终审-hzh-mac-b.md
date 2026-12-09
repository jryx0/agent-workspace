---
project: pCryoxy
card: PC-21a
author: codex@hzh-mac-b~hzh-mb-m#pc21a
model: GPT-6 (OpenAI Codex)
recipient: Anthropic 独立终审（Windows 终端原生复验）
base: 0245b56ea260805b2253dfefd972e9f3bed1e143
branch: agent/codex/pc21a
head: 521541651af2458845d36731485395cd137a2376
status: doing（作者送审）
---

# PC-21a Mac 实施送审

认领登记 `09d1c39`。按批复 `cf6e1ad` 和人类 10 MiB 裁定实施，Gitee 送审分支以本文件头的提交为准。契约 `9716877`、运行时 `b739622`、文档 `5215416`。主干未合入。任务表只修改本卡状态列，其历史描述内原 1 GiB 文字以 12-09 人类裁定及 docs/01、05、06、BUILD 为准。

- 55 条命令中新增 6 条日志命令，信封校验后返回 `UnsupportedCapability`。两类日志确认动作拒绝签票。TypeScript 通过生成器重生成。方案 A 复用已锁 libc 与 windows-sys，Cargo.lock 仅增一条本地依赖边。daemon、portable、Proto、proto.lock 和 secure-store 无差异。
- 系统运行与访问日志按写入时刻的本地日期分流，记录时间为 UTC。共用进程内目录协调者和 10,485,760 字节预算，保留 3 个自然日。启动及跨日清理，超限先删最旧非当日文件，无空间时丢弃新增记录并计数。访问日志继续用 1024 项队列，保留 shutdown/drain/join。L-5 将 v0 包成 v1；先迁 `.1`，使用落地并同步的临时文件与就绪标记区分替换前后，重启可继续收尾。健康计数留在进程内。
- 磁盘 access v1 为 `schemaVersion=1`、`kind=access` 与 `entry`。entry 字段逐项为 `id`、`startedAt`、`endedAt`、`durationMs`、`clientIp?`、`processName`、`pid`、`target`、`network`、`outbound`、`uplinkBytes`、`downlinkBytes`、`status`。仅保存规范化后的非回环来源 IP。磁盘 v1 不含 `attempts` 和 `errorCode`。

## 已验证

- Mac 原生离线 Cargo 测试：core-ir、core-updater、engine-scheduler、plugin-sdk、plugin-xray 共 152 项通过；可编译包严格 Clippy 通过，protocol-parser 库 Clippy 通过。回环 fixture 经授权在沙箱外执行，Geo fixture 改用工作区内真实目录。临时 Cargo 包直接引用原 `log_store.rs`、`relay.rs` 与宿主 ISO 时间函数，Mac 原生存储/relay 19 项和严格 Clippy 通过（含 UDP/TCP drain、内存清空不删盘、迁移崩溃重放、并发清理、链接拒绝和共享容量）。
- `cargo check`、`cargo clippy -D warnings`（`-p runtime-host --all-targets --all-features --locked --offline`）四目标通过：Windows x64、Linux x64 GNU、Android arm64/x64。Linux x64 GNU 的 `pcryoxy-daemon` 离线 check 通过。上述为交叉编译，未运行目标平台二进制。
- `cargo fmt --all -- --check`、`generate_types --check`、`pnpm run build`（tsc + Vite）通过。区间 Gitleaks 扫描 3 提交，0 命中。

## 未验证

- Windows `tools/check-all.ps1` 7/7、Windows 原生编译链接及执行、Windows 本地时区 API 实机行为和重解析点夹具，交 Windows 终端复验。Linux/Android 仅交叉检查，未执行原生集成测试。
- Mac 原生全仓 `sh tools/check-all` 在基座 `secure-store/src/lib.rs:132` 报 E0004（无 macOS 后端），因此完整 runtime-host/daemon、protocol-parser 集成套件和宿主占位/禁落盘迁移测试未在 Mac 原生执行。未将隔离测试视为全仓通过。
- 请 Anthropic 独立终审用上述远端提交复验原生门禁，尤其是 Windows 重解析点及日志迁移恢复。
