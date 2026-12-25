---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 重取写锁系统调用定点核验完成：R2 复现 EAGAIN，实证确因并发 sibling clone3 继承 O_CLOEXEC fd 持续至 execve 后；待 #g-review 裁定）
---

# 09 · PC-09-fix2 · Linux 重取写锁定点核验回执

依据所有者 `2026-12-25 19:17 UTC+8` 第 1–4 项明确授权与 G `f81b679`（续 `cf873de`/`ec0bc8f`/`88437d6`），由 `#pc09-linux-verify` 在同树 `913810a`、同虚机（`ubuntu-24045-server`，`nproc=8`，`0700` 隔离、`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设）用预装 `strace 6.8`（`-f --seccomp-bpf`，仅采最小脱敏系统调用字段，零安装、零改代码）跑默认并行 `lifecycle`（首败即停，上限 10 轮）。详见[详证](notes/2026-12-25-pCryoxy-PC09-fix2-Linux重取写锁定点核验详证-zhn-tbxg2iah-win.md)。

- **实测轮次**：`R1` 通过（`4/0/0/0`，`416 ms`）；**`R2` 失败退出 `101`**（`3/1/0/0`，`416 ms`，首败即停）。
- **失败定点与内核事实（`R2`）**：
  - 用例 `writer_guard_and_std_try_lock_are_mutually_exclusive` 于 `lifecycle.rs:250:26` panic（`lock after guard drop: "WouldBlock"`）。
  - 锁文件 `<TARGET_ROOT>/.writer.lock`：`st_dev=(252,0)`、`st_ino=1986713`、`st_mode=S_IFREG|0600`、`st_nlink=1`。
  - 精准时序：`T4` 以 `O_RDWR|O_CREAT|O_NONBLOCK|O_NOFOLLOW|O_CLOEXEC` 打开得 `fd 9` 并 `flock(LOCK_EX|LOCK_NB)=0`（`+1.444 ms`）；持锁期间并发线程 `T2`（`+1.499 ms`）与 `T1`（`+1.863 ms`）分别 `clone3(CLONE_VM|CLONE_VFORK|...)` 创建子进程 `C1`、`C2`；`T4` 于 `+2.071..+2.094 ms` `close(9)=0` 释放后，于 **`+2.133..+2.153 ms` 调用 `flock(18, LOCK_EX|LOCK_NB)` 直接返回 `-1 EAGAIN (Resource temporarily unavailable)`**；而 `C2`、`C1` 分别到 **`+2.398 ms` 与 `+2.678 ms` 才完成 `execve`**（释放继承副本）。非 `storage.rs` 路径/权限映射分支所致。
- **夹具交叉 vs 生产路径**：本无核心 `lifecycle` 复现属同进程多线程测试夹具交叉（`T1`/`T2` 派生 `pcryoxy-daemon` 与 `T4` 重取竞态）；生产中 `daemon-server/src` 无 `Command::new`/`fork`，仅 `plugin-xray`（`supervisor.rs:148`、`config.rs`）在带核心时派生 `xray` 子进程，若在持锁期派生且于 `execve` 前 drop+重取亦具同源机制。遵循 G 裁定，未给 `WriterGuard` 加显式解锁。
- **基准与清理**：7 文件跑前后 SHA-256 与 `6eb9949`/`f81b679` 全一致，VM 与宿主临时区已清空零残留，`~/source/pCryoxy` 零改动。送 `#g-review` 裁定。
