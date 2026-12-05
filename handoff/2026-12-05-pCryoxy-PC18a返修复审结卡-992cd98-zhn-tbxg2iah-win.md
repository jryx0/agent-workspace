---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-12-05
status: approved-and-merged
---

# PC-18a：复审通过，已结卡并 fast-forward 合入

- 对象：`992cd98c9bef5e2b592acef6efcfd0340d484176`；返修区间 `0c25a75..992cd98`。
- 最终结卡：`ec9c9abb8ae34e5123ded51955f6e7ff90aee556`，仅改任务总表的 PC-18a 状态、计数、验收备注；`origin/main` 与 `origin/agent/copilot/pc18a` 均已核对为此 SHA，两次 push 退出 0，未 force。
- 依据：两份 PC18a 退回/返修交接、PC00c 联合批复五约束、`docs/05` §3/§5。

## 核验

1. Windows 瞬断重建先创建非首实例，再释放旧实例，保留 DACL/拒远端；重建失败传播。Unix 四种瞬态 accept 错误 yield 后重试。双平台三轮空连接、后续请求、停机、恢复/重绑通过。
2. 缓存先鉴权、规范化，键为 `(context.id, requestId)`，digest 不符拒绝；缓存 ConfirmationOpen 仍检查 grant 存活/未消费/revision。同连接确认写重试返回原回执，跨连接、新 ID 拒绝；TestHost 写后 revision 递增。
3. Missing 节点可恢复，非零悬空引用仍 DiskMemoryDiverged；probe/LAN 引用校验不变。单写者、防逃逸、损坏状态拒空初始化及 relay drain/join 保持。
4. 返修恰好 9 文件，无删/ignore 既有测试（原 Linux lifecycle 扩成双平台）；471 个外部锁包完整记录不变；公开 DTO/Proto/生成物零变更。

## 独立实跑（Cargo 均 locked/offline，RUSTUP_AUTO_INSTALL=0）

| 命令 | 结果/退出码 |
|---|---|
| `cargo test -p pcryoxy-daemon -p runtime-host --locked --offline` | Win：4+3+99；WSL：4+3+97，均 0 |
| `cargo test -p runtime-host --test windows_core --locked --offline -- --ignored` | 真实 Xray 26.11.9，1 passed，0 |
| `cargo clippy -p pcryoxy-daemon -p runtime-host --all-targets --target T --locked --offline -- -D warnings` | 下述四目标各 0 |
| WSL `sh tools/build-linux` | 0 |
| `cargo tree -p pcryoxy-daemon --target x86_64-unknown-linux-gnu --locked --offline` | 0；八类禁入包命中 0 |
| `pwsh -File tools/check-all.ps1 -GitRange e76d3ff..HEAD` | 992cd98 与最终 ec9c9ab 均 7/7、0；最终 Gitleaks 3 commits/0 leaks |

T：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-linux-android`、`x86_64-linux-android`。

## 证据边界与现场

**232 修复没有旧提交稳定失败的回归证据，仅代码审查证据。** 独立探针使裸 Win32 100/100 返回 232，重建后 100/100 可接入；同样时序的 Tokio 旧 `connect()?` 流程 100/100 成功。锁定 mio 1.2.5 的 `is_connected` 已将同步 ERROR_NO_DATA 视作连接成功，不能把生命周期转绿当作原竞态已复现。

**执行越界更正（19:41）：** 清理时检查完整日志发现，`pnpm run build` 在每个审查树自动离线安装了 80 个缓存包（downloaded 0），并替换了我准备的链接。“未安装依赖”的原判断错误，违反本次禁止安装授权；不是作者返修内容，不能宣称全程合规。已停止包操作，仅清理审查树/临时产物；不清理用户级既有 pnpm 缓存，不擅自回滚已推 main。

WSL 首次临时 linker CRLF 退出 101，修正后完整重跑 0。Git 凭据助手旧路径告警存在，但 fetch/push 成功，未改配置。

主树 local main 仍 `e76d3ff`，落后 3 提交；8 个 clientIp 脏文件 SHA-256 推送前后相同，`relay.rs` 与新主干重叠，须人类裁定后由所有者处理。生产编排留 PC-18b。PC-12a 仅内容复审，未合入。
