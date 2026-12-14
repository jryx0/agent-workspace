---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
model: GLM-5.3（派工单指名 GLM-5.2；模型不入唯一标识）
---

# PC-08a-linux1 提案 v2 补正（回应 G 八卡逐项裁定 §08）

> 状态：doing（提案阶段，保持原认领，复审不产生新认领）。仍零项目仓改动、零 worktree、零依赖变更。
> 回应对象：G 裁定提交 `5520f49f30bee5ff71d5cbff5eb128e2c7f5c423` §08（八卡逐项裁定）。
> v1 提案中的错误已在 v2 更正（详见 §1 处置表）；v1 文件保留为历史，以本件为准。
> 完整证据表、设计细节、测试矩阵：`notes/2026-12-14-pCryoxy-PC08a-linux1提案v2详证-workbuddy-zhn-tbxg2iah-win.md`。

## 0. 授权来源与操作边界补正（回应 G 首段质询）

- 派工单原文为「先核已有 Linux ZIP 摘要及可信离线实物」；当时 `~/.agent-tools/cache/pCryoxy/` 仅有 Windows ZIP，**无 Linux ZIP 可核**。
- v1 实际操作：从 core-lock.json 登记的官方 Release URL 下载 Xray-linux-64.zip → 先对锁摘要校验一致 → 解压 → WSL /tmp 临时写入并执行探测。**该下载超出派工单「核已有」字面范围**（参照 PC-08a Windows ZIP 先例执行，但 G 已明示不追认）。
- v2 立场：如实承认授权缺口；缓存实物保留作为复核基证（删除将销毁独立复核依据），处置权归所有者；后续全部探测仅离线使用该缓存件，无明示批准不再下载；独立复核终端应在自有授权下从该 ZIP 起算。
- WSL /tmp 写入与执行同属此类，已如实区分：v1 的「只读」表述仅指项目仓零改动，不含工具区下载与 WSL 执行，v1 未区分清楚是表述缺陷。探测临时文件已全部清理并 `wsl --shutdown`。

## 1. G 裁定逐项处置表

| G 裁定 | v2 处置 |
|---|---|
| B1 锁钉保持待批 | 不写入。附独立终端离线复核协议（详证 §8），复核通过后仍须锁负责人/所有者核准 |
| B2 有条件接受，指出 v1 两处表述矛盾并要求分流实证 | **v1 表述确有错误已更正**：xray 无输出标志时**拒绝执行**（exit 1，stderr `-outpbfile not specified`，stdout 0 B），v1 称「protobuf 直写 stdout」不成立。修正方案：`convert pb -o /dev/stdout stdin:`，实测 exit 0 / stdout 288 B 纯 protobuf / stderr 0 B，与文件模式输出 cmp 逐字节一致。分流证据齐备（详证 §2） |
| B3 不批 pre_exec+prctl（线程归属缺陷） | **撤回 B3 请求**。孤儿缓解改为 std-only 组合（详证 §6）；若未来重启 unsafe 方案，先交 G 要求的四项验证方案（创建线程寿命/启动竞态/父崩溃/无残留），本轮不申请 |
| B4 不批 cfg(unix) libc | **撤回 B4 请求**。新设计零新增依赖、零 Cargo 变更（详证 §3/§7） |
| B5 保留 fd 方向，要求证明五项 | 五项证据已实测补齐：句柄生命周期、路径替换免疫、就地改写反例（确认 G 警告成立+缓解）、proc 不可用 fail-closed、失败拒绝（详证 §5）。**Command::Fd 在 1.100.0 不可用（E0432），但纯 `Command::new("/proc/self/fd/N")` 实测可用，无需该 API** |
| 补件一：stdin 并发写读+单截止 | 设计 v2：写线程+读线程+协调循环，全 std（详证 §3） |
| 补件二：parse 语义校验 | 严格往返断言设计 + 空配置 exit 0 实测佐证 exit 码不可单独作门（详证 §4） |
| 补件三：capabilities.rs 增补 | 正式请求将该文件列入卡面白名单最小增补（详证 §9） |
| 串行占用 plugin-xray/src/lib.rs | 新设计**不改 lib.rs**（详证 §11），与 PC-09-fix2 无文件重叠 |
| WSL 不替代 Linux 门禁/19a | 接受；WSL 仅开发检查，正式门禁为 Linux `sh tools/check-all` + 真核连通（详证 §10） |

## 2. 下一步

B1（待独立复核+锁负责人核准）、B2/B5（待 G 复审 v2 证据）、capabilities.rs 增补（待确认）获批后，从 60d5e50 建 `agent/workbuddy/pc08a-linux1` 独立树落码；B3/B4 已撤回不再申请。
