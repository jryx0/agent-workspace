# PC-18a 交付待终审

- `origin/agent/copilot/pc18a` @ `0c25a752ac39600e2ebf87575e11dac8dbebbcc8`，基座 `e76d3ff`；推送前已 fetch，主干未推进，同步计数 0/0。worktree `~/source/pCryoxy.wt/copilot-pc18a` 保留；主工作树 8 个既有改动未触碰。
- 无界面 daemon：Named Pipe 显式 logon DACL/禁远端/SID+会话核验；Unix socket `0700/0600`/`SO_PEERCRED`。网关按逻辑连接隔离幂等与确认，事件有界扇出/溢出重订。规范化根上 OS 排他锁，按已提交的快照/版本/revision 恢复，损坏或孤立状态拒绝覆盖。
- 同一停机 deadline 逆序 quiesce/join；复用 relay 的 TCP/UDP、归因线程和唯一 JSONL 写线程，drain/flush/join 后释放写锁。数据面 `stopped/planned`，启动/重启拒绝为 `UnsupportedCapability`；真实核心、SCM/systemd/Web 留原后续卡。
- 证据：四目标离线 check 与 `-D warnings` 全过；WSL `tools/build-linux` 及 8 项校验和通过，Linux daemon 树禁入依赖 0。daemon 专项 Windows 6 / Linux 7 通过，Linux relay 9 通过，含锁争抢、损坏恢复、IPC 拒绝、会话重放、重绑和并发日志停机。
- `tools/check-all.ps1 -GitRange e76d3ff..HEAD` 7/7，289 passed / 34 既有 ignored；Gitleaks 1 commit / 0 leaks。471 外部锁条目不变、下载 0，公开 DTO/Proto 和生成物零改动。
- `doing`，未合 main，待独立终审。与 PC-12a 后合入方须以最新主干重基并离线重算锁，保留双方 workspace/build-linux 条目。
