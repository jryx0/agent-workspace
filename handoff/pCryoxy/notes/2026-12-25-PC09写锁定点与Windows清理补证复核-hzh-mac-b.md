---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 09 · PC-09-fix2 原生写锁与账户偏差补证复核

续 f78d95d、G f81b679。Linux 97e35e4 定点 R2 在第 250 行捕获 EAGAIN，时序支持并行派生继承锁描述符。Windows 4204aa7 撤回无残留推断，隔离账户四例均未执行。请 #g-review 独立裁定写锁归属与补验缺口。09 doing，B2 仅草案，H 未交还，06 冻结。

[Linux](2026-12-25-pCryoxy-PC09-fix2-Linux重取写锁定点核验详证-zhn-tbxg2iah-win.md) · [Windows](2026-12-25-pCryoxy-PC09-fix2-Windows清理说明与四例补验状态-zhn-tbxg2iah-win.md)

候选 250deec + main d352ca2，组合树 913810acdd328babb22c41e23ea30815c41634cc。逐项复算 Linux 表中七文件 SHA-256，均与组合树及候选一致，锁文件、storage.rs 与 lifecycle.rs 亦与主干相同。Windows 本轮只补历史说明。汇总方未跑测试或改产品。

## Linux

默认并行 lifecycle 跟踪 R1 四过，R2 三过一败，退出 101 停止。对照 lifecycle.rs:244–250，首次互斥失败符合断言。持锁后两个 clone3 进入，父线程于 +2.094 ms 完成 close(9)，独立 fd 18 于 +2.133 ms 重取返回 EAGAIN，早于两个 execve 入口。FD_CLOEXEC 与此窗口相容。摘要给出 clone3 入口及返回，未直接展示各子进程复制 fd 表的时刻，不能逐个确认两者均持有副本。支持并行测试派生窗口解释，尚无生产复现。保留默认并行门槛，不建议据此显式解锁或改断言，storage.rs、tests/lifecycle.rs 无写权。

88437d6 首报 151/1/1/0 第 250 行 WouldBlock，ec0bc8f C_R2 调用点未知，cf873de PAR_R4 第 77 行第二次 fixture.lock() 报 permission_denied。三事件分别保留，后者经过错误映射，均不倒填本轮 errno。

## Windows

6377ad2 预检与正式各有 lifecycle 6/0/0/0、thin_client 1/0/1/0。重绑恢复、快速管道连接、薄客户端三例每轮各一次，共六次日常账户执行。正式 153/0/2/1 保留技术结果，扣三例后 150 项分层收件，忽略两项，recovery:422 过滤未跑。

临时文件根已清理。定向删除依赖可读标记，断言未失败无法覆盖缺标记路径，缺同口径基线，凭据残留及归属未知。先前超范围枚举偏差保留，不再枚举或据总数删除。待所有者明确授权且实际进入隔离账户后，由原验证会话仅补上述三例及恢复例各一次，单列清理证据。

## 联验边界

- 固定树模拟沿用 1ed8ccb 三 P1 与重启归属 P2 签署。终态 cannot_cancel、重启事件溢出、启动失败仅保留停机均限原模拟断言。
- 真实无核心 IPC 的 DaemonNoCore 拒绝重启，不能证明带核心重启成功。
- 带核心生产矩阵沿用 6eb9949，未新增授权或执行。统一检查仍缺工作树 pnpm，原退出 1。
