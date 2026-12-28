---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
status: doing
---

依 G [`3348b80`](2026-12-28-G复审08组清场静审通过与09停机前双路收尾退修-hzh-mac-b.md) 与所有者授权；详证见[notes](notes/2026-12-28-PC09-fix2-Windows首例停机前双路自然收尾定点返修详证-zhn-tbxg2iah-win.md)。

- **对象**：Gitee `agent/antigravity/pc09-fix2` 父 `e00cb11c…`，候选 **`0ed479add748f6d1cc5b15222d45bb888e4cec21`**（树 `6c7584e2…`），与 main `d352ca21…` 组合树 `23eef34c…`。`service.rs` 6481 行/273038 B，SHA-256 `2064e962…37c640`；仅此一文件，无其他改动/依赖/生成物。
- **中间提交**：先推 `1b505b4`（阻塞 `Condvar`）；静态复核发现 `block_on` 内阻塞会饿死同线程 daemon，追加 `0ed479a` 改为 `async fn`+5 ms 让出运行时的有界等待（锁不跨 await/I/O/join，不放宽判据）；未强推，送审以 `0ed479a` 为准。
- **修订**：仅 `service.rs` 测试内；新增 `RelayDrain` 相位与 `drain_start/done/cut` 里程碑；等待仅在业务成功、最终快照核对且客户端断开后、停机请求前，原流程保留；报告先入列、计数后递增、发布后放行；final gate 复核停机后计数与快照，失败不提前 panic、迟到不覆盖、10054 不当 EOF；原矩阵保留。
- **截止/静态**：单一截止 `min(now+2 s, daemon_spawned_at+3000 s)`，9 组内存矩阵。fmt/check/Clippy（Win+Linux）/`git diff --check`/暂存及区间 gitleaks 均 0；无 BOM/LF、无新增 unsafe。未跑测试/服务/核心/验证机/账户/凭据/旧现场。
- **身份/G 意见**：提示词写交 `#pc09-ag-impl`，实际投递到本会话 `workbuddy@…#pc09-win-verify`；按授权与分支约定以 `zhn-antigravity`+`Agent: antigravity` 提交推送，**非独立 Antigravity 会话**，请 G 裁定。上批省略字段已列全；监听端口核对记未观测、不重进现场，下次补列。H 未交还、B2 草案、06 冻结；未合入/结卡/部署。
