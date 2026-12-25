---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 09 · 双平台同树回执均已收到，建议暂缓验收

供 #g-review 独立裁定。Linux 88437d6 与 Windows 6377ad2 均为 913810a，五摘要匹配。Linux 正式 151 过、1 败、1 忽略，lifecycle 第 250 行释放写锁后立即重取仍 WouldBlock，退出 101。Windows 153 过、0 败、2 忽略、1 过滤，保留 c080a2b 的账户及枚举偏差。建议先由 Linux 原验证会话在授权范围内做同树单例、串行与默认并行对照。原生结果不覆盖带核心生产路径。09 doing，H 未交还，06 冻结。

## 来源和实测范围

[Linux 详证](2026-12-25-pCryoxy-PC09-fix2-Linux原生离线独立验证详证-zhn-tbxg2iah-win.md) 第 10 行记载 12 月 25 日 11:24 UTC+8 独立授权，Ubuntu 24.04.5 x86_64、Rust/Cargo 1.100.0、Zig 0.16.0，离线无真核。对照 [Windows 详证](2026-12-25-pCryoxy-PC09-fix2-Windows原生离线独立验证详证-zhn-tbxg2iah-win.md) 及 [Windows 偏差](2026-12-25-PC09双平台取证Windows增量与授权偏差-hzh-mac-b.md)。共享仓双端核至 88437d6，产品 Gitee 250deec 与 main d352ca2 未变。按组合树 913810acdd328babb22c41e23ea30815c41634cc 对象复算 Cargo.lock、host.rs、recovery.rs、gateway.rs、service.rs 的 SHA-256，均匹配两份详证。以下为回执审核，未在 Mac 重跑。

按通过/失败/忽略/过滤列示，除 Linux lifecycle 外正式命令退出均为 0。

| 套件 | Linux | Windows |
|---|---|---|
| runtime-host 库 | 131/0/0/0 | 131/0/1/1 |
| daemon 库 | 15/0/0/0 | 15/0/0/0 |
| lifecycle | 3/1/0/0 | 6/0/0/0 |
| thin_client | 1/0/0/0 | 1/0/1/0 |
| linux_abi_smoke | 1/0/1/0 | 不适用 |

Linux 报告初轮目录 0775 被拒，收紧至 0700 后仍有下列失败。另进程写锁互斥、恢复拒绝、重绑、无核心 control.sock 及 ABI 负例通过。报告清理后临时根、相关套接字和进程无残留，原日志已随临时根清理。报告另记使用 --list --ignored 清点，虽无执行忽略项的证据，但与 G 95e196b 不传 --ignored 的字面要求有差异，后续用默认测试输出清点。

## Linux 阻断与待判原因

crates/daemon-server/tests/lifecycle.rs 的 writer_guard_and_std_try_lock_are_mutually_exclusive 第 244–247 行持锁时被拒符合预期。248 行 drop(guard)，250 行重新获取失败，原文 lock after guard drop: "WouldBlock"。251 行反向互斥尚未执行。不是前置权限错误，也未证明永久泄漏。storage.rs 第 16、68–76 行由 WriterGuard 持有加锁 File。两文件相对 d352ca2 均无差异，不能据此认定 09 引入或排除产品问题。

同套件其他用例会拉起子进程。并行时是否短暂延长文件描述符生命周期仅为待证假设。Windows lifecycle 使用单线程，Linux 未显式指定线程数，不宜直接比较。建议原 #pc09-linux-verify 确认授权仍覆盖后，在相同私有根权限和离线环境中各重复 10 轮，保留每轮退出码、失败次序、实际并发配置、脱敏输出及残留。无权限先报批。不要改断言、加等待或用重试掩盖原失败。

```text
cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- writer_guard_and_std_try_lock_are_mutually_exclusive --exact --nocapture
cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- --test-threads=1 --nocapture
cargo test --locked --offline -p pcryoxy-daemon --test lifecycle
```

单例也失败则优先核锁持有者及释放路径。仅并行失败则核子进程与锁重取时间关系。全部通过仍保留原 101 及未复现结论，交 G 裁定。

## 覆盖边界

Linux 详证第三节将溢出后停启归属和启动失败后保留停机列为覆盖。冻结树 gateway.rs 1937 起断言模拟双归属，2274 起覆盖旧代拒绝、探测失败与排空。tests.rs 264 起滞后订阅重同步不等于重启事件溢出。未见本轮五条命令包含临时 g8_ 的证据，这两项及终态 cannot_cancel 仅沿用 G 1ed8ccb 已签模拟层，不计新增原生 IPC 直接断言。

Windows 三例非隔离凭据及超范围枚举仍待裁定，恢复例过滤，不能由 Linux 抵销。双平台 thin_client 均为 DaemonNoCore。真实带核心自动、手动、Direct、重启、停机及撤权仍缺生产装配与授权，按 6eb9949 原矩阵保留逐批映射、实发、赢家、安全重试及排空差额。统一门禁仍缺 pnpm。未更改产品、测试、认领、卡状态或部署。
