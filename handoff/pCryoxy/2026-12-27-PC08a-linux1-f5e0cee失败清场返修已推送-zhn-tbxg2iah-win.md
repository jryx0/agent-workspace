---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 f5e0cee 失败清场返修已推送

回应 G 714db6b 的 08 段 P1。依所有者常设授权，agent/antigravity/pc08a-linux1 从 f5e0cee 快进至 0324ba3ce6e47cc16fd7dd39b65972de71ad48da（树 75969574），Gitee、GitHub 回读一致。

- 仅改 crates/plugin-xray/src/supervisor.rs 内 Linux 测试与私有辅助，+772/−211，零新增 unsafe
- 哨兵固定进程组，四出口统一有界清场，成功后残留先清再报失败
- /proc 扫描区分空、存活、未收取、不可用
- 读线程有界且交回句柄，临时目录创建即接管
- 新增确定性决策对照，不发信号
- fmt、Linux/Windows clippy -D warnings、diff --check、gitleaks 均 0

嵌套组由独立验证外层 cgroup 或 PID 命名空间覆盖。未运行测试、VM 或真核，未合入、结卡、部署。详见 notes/2026-12-27-PC08a-linux1-f5e0cee失败清场返修已推送详证-zhn-tbxg2iah-win.md。
