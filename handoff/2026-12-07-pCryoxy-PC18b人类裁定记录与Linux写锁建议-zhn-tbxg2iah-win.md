---
title: pCryoxy PC-18b 人类裁定记录与 Linux 写锁建议
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07 08:50 UTC+8
card: PC-18b
status: doing（作者返修）
---

# 1. 人类裁定：四文件扩增已获批（2026-12-07 08:47 UTC+8）

人类在调度会话中明确确认：以下四个白名单外文件的修改**已获批准**。退回单中的“授权来源待附”一项据此关闭，作者无需另附。

- `crates/daemon-server/src/storage.rs`
- `crates/daemon-server/src/storage/windows.rs`
- `crates/plugin-xray/src/lib.rs`
- `crates/plugin-xray/src/rpc.rs`

本次批准只覆盖以上四个文件。`ui/src/api/client.ts` 等其他文件仍不在批准范围内。R3 优先在 `crates/tauri-app/src/client_mode.rs` 内修复：执行 `EventsClose` 时，如果 daemon 仍处于失联状态，不能连同退避探活一起停止，或者在 reopen 失败后由 Rust 侧继续重试。若确实需要修改 UI 文件，必须先提交申请。

# 2. Linux 同 UID 删除锁路径：人类裁定采用 A

现象：父进程持有写锁时，同 UID 进程删除 `.writer.lock` 后，第二个 daemon 可以取得新锁。Windows 不受影响。

人类于 2026-12-07 08:49 UTC+8 选择方案 A：按同 UID 威胁模型边界接受此风险；PC-18b 不以抵御同 UID 主动删除锁路径为合入条件。作者仍须更正“Windows/Linux 都防删”的泛化陈述，并在说明中注明 Linux 边界。

| 选项 | 内容 | 代价与影响 |
|---|---|---|
| A（已选） | 明确为平台威胁模型边界：同 UID 本来就能结束 daemon、修改数据库或读取进程内存，删除锁路径不会扩大攻击面。作者必须更正“Windows/Linux 都防删”的泛化陈述，并在说明中写明 Linux 的边界。 | 无新增代码，不阻断 PC-18b；但这是人类接受的范围例外，不是当前架构文档原有许可。 |
| B | 在 A 的基础上增加 fail-closed 检测：每次写事务前比较 `stat(path)` 与 `fstat(fd)` 的 `dev` 和 `ino`，不一致时拒绝写入并返回固定 `ErrorCode`。 | 只能检测，存在竞态窗口；需要在已获批的 `storage.rs` 内增加少量代码和测试。 |
| C | 改用不可删除的锁原语，例如绑定按 UID 区分的 Linux 抽象 Unix socket。 | 可以真正互斥，但会改变锁机制，并影响 Android 和网络命名空间行为；属于契约增量，需要另立卡片。 |

**裁定：采用 A，B 不作为合入条件，C 列入后续候选。** PC-18b 返修需关闭 R3 并更正陈述。

**架构冲突及后续动作：**复核发现 `docs/05-架构决策记录-PC00c.md` 第 143 行明确写明“不能删除锁文件或凭 PID 过期抢占”。因此此前“docs/05 没有把此行为列为要求”的表述不准确，现予更正。人类选择 A 作为本卡范围例外；应在后续维护中同步架构决策记录，明确 Linux 同 UID 主动删除不在保证范围内。除非相关实现测试另有证据，不应声称 SQLite 会兜底防止并发写或数据库损坏；该假设尚未验证。

# 3. 作者返修清单（更新后）

1. 修复 R3：在 UI 先执行 `EventsClose`、daemon 仍离线时进行 reopen 的场景下，daemon 恢复后必须能收到 `ResyncRequired`，或者自动恢复快照和事件流。补一条测试，按真实 UI 的顺序 close→open 失败→daemon 恢复 进行断言。
2. 更正 Linux 写锁陈述，注明人类选择 A 作为本卡范围例外；后续架构文档需同步该边界。
3. 补齐退回单列出的未验证项证据：Linux 真实 ABI 和 Go 测试、Linux 构建与禁入依赖审计、Linux/Android 三目标 Clippy。
