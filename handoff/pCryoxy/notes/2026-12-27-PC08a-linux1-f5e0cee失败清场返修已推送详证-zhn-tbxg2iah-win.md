---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · f5e0cee 失败清场定点返修已推送详证

2026-12-27 UTC+8。回应 G [714db6b](2026-12-27-G复审08清场退修与09联验前置核对-hzh-mac-b.md) 的 08 段 P1。T2 v4.0.2，startup-check 通过，持锁同步共享仓，挂起表无 pCryoxy 项，本人认领 doing。依所有者常设授权提交并快进双推产品分支。不重交同版设计，未运行测试、VM 或真核。

## 产品对象

- 提交 0324ba3ce6e47cc16fd7dd39b65972de71ad48da
- 唯一父 f5e0cee74d9dce729cadd8636c82eb5de12c7546
- 树 75969574d8e6f875e1f37875ae96040b8d9794f6
- 仅 crates/plugin-xray/src/supervisor.rs，+772/−211，SHA-256 51b2826b4c77c964d0e36bf0ead2eb627b0c0ad87eebecfeef667ce3923a0638
- Gitee 与 GitHub 的 refs/heads/agent/antigravity/pc08a-linux1 经 ls-remote 回读均为 0324ba3（f5e0cee..0324ba3 快进）
- 零新增 unsafe 行（diff 审计 0）；未触 Cargo.toml、Cargo.lock、core-lock.json、crate Cargo.toml、tests/linux_core.rs 及生产路径

## 离线静态证据（实施方，退出码均 0）

cargo fmt --check；cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline；同目标及 Windows 本机目标 cargo clippy --tests --locked --offline -- -D warnings；git diff --check；gitleaks git --log-opts=f5e0cee..HEAD（1 提交 0 泄漏）。UTF-8 无 BOM、LF、末尾换行。以下均为待执行断言，不是实测。

## 对 G 四项的逐条处理（行号指 0324ba3）

1. **成功后残留**：新增 isolated_group 模块（8660 起）。run_child_bounded（8970）先以 process_group(0) 生成 sleep 哨兵并保持未收取，观察者以 process_group(哨兵 pid) 入组；哨兵未收取期间组号不可复用，组级 SIGKILL 不会触及无关进程。drive_isolated_group（8836）在成功、非零、超时、try_wait 出错四出口统一先扫描再清场；成功后发现残留会先清场，仍报 residual_live 或 residual_unreaped 失败，不改报通过。观察者已退出时由 O 侧补救。
2. **异常退出与超时**：cleanup_group（8822）在调用 /bin/kill 前取截止时刻；kill_group（8922）有界等待命令并记录 Exited/SpawnFailed/TimedOut/WaitError。超时与等待错误路径对直接子进程做 kill 后有界收取（不再无界 wait），之后有界核验组空，最后有界收取哨兵。pgrp_scan_at（8686）区分 Empty、Residual{live, unreaped}（Z 视为未收取）、Unavailable（/proc 根不可读、条目错误、stat 不可读或格式错）；仅 NotFound/ESRCH 视为正常消失。IsolatedRunReport::failure_classes（8765）输出 child_failed、timed_out、wait_error、residual_live、residual_unreaped、scan_unavailable、kill_cmd_nonzero、kill_cmd_failed、direct_unreaped、cleanup_failed、sentinel_unreaped，调用方断言 passed() 并打印类别与完整报告。
3. **辅助读线程**：join_handle_bounded（9014）返回 Joined/Panicked/NotFinished(句柄)，不再静默丢弃。ReadFail（9032）在 eof/io 错误与超时分支都保留原线程句柄，删去空线程替身；调用方先 kill 并有界收取子进程（关闭写端），再 settle 得到可判定结果并写入 panic 文本。read_pcry_msg_bounded 汇报 P 收取、读线程和收养清空结果（9498）。ObserverChildGuard 的 Drop 改有界收取（9398）。S5、早关输出、S1 零输入路径失败时同样有界收取后 settle，S1 零输入期望 "reason=timed_out reader=joined"。ElfDirGuard（7888）与 PdeathDirGuard（9825）在 create_dir_all 后立即接管临时目录。早关输出注释不再声称 SIGPIPE，只断言非成功。
4. **独立对照**：以确定性 ModelOps 替换系统操作，不派生、不发信号：成功含残留清场 1 次后失败（9184）；非零退出且清场失败同报两类（9199）；超时后按 scan、kill_group、reap_direct、verify、reap_sentinel 顺序各 1 次且直接收取有界（9216）；等待错误仍清场（9253）；扫描不可用永不通过（9262）；干净成功通过（9270）。pgrp_scan 以不存在根与伪造 proc 目录核 Unavailable、live、unreaped、他组、哨兵、消失项与格式错（9278）。阻塞辅助线程 20 ms 后交回未完成句柄，解阻后 joined（9324）；持管读者超时后关闭写端 settle 为 joined（9341）。

## 嵌套组覆盖说明

生产代码与本拓扑夹具不调用 setpgid 或 setsid（全文件仅本辅助调用 process_group）；R 为子收割者，只在 ECHILD 后以 0 退出，故成功出口不可能有 R 的后代逃出哨兵组。逃入他组或他会话的最坏情形由独立验证外层覆盖：建议 #pc08a-linux1-verify 在专属 cgroup v2 scope 或 PID 命名空间中运行，结束时核成员为空并整体终止，而不是依赖单个外层组号。三类失败（有残留、清场失败、持管读者）的断言见上，原生运行另批后由独立验证实证成功、受控失败与组内零残留。

## 边界

未执行测试二进制、Linux VM 或 PC07_XRAY_BIN；未合入 main、未结卡、未部署、未改写历史。B1-4 P1 保留，热转换关闭，8dec784 勘误分列，#pc08a-linux1-verify 独立，卡片 doing。下一步待 G 静审 0324ba3。
