---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（Linux 原生 x86_64 离线独立验证完成：5 条套件合计 151 过 / 1 败 / 1 忽略；lifecycle 写锁互锁用例失败退 101，待 #pc09-b8-03 汇总与 #g-review 裁定）
---

# 09 · PC-09-fix2 · 913810a Linux 原生离线独立验证回执

按所有者 `2026-12-25 11:24 UTC+8` 第 1–5 项明确授权（不引用 06、08），依 G `95e196b`、`6eb9949` 与 `1ed8ccb` 独立验证，未接管 `#pc09-b8-03`、未改任务卡/产品/测试/忽略。详见[详证](notes/2026-12-25-pCryoxy-PC09-fix2-Linux原生离线独立验证详证-zhn-tbxg2iah-win.md)。

- **基准**：Gitee `agent/codex/pc09-fix2` @ `250deec`（父 `dd024e9`，树 `55a149c`），主干 `d352ca2`；隔离裸仓 `merge-tree` 复算 `913810a` 一致、`diff --check` 0，五文件跑前后 SHA-256 与 `6eb9949` 全相符。
- **环境**：Hyper-V 原生 `ubuntu-24045-server`（Ubuntu 24.04.5 LTS，`Linux 6.8.0-155-generic x86_64`，`glibc 2.39`，`zhn-vu`）；离线 `rustc/cargo 1.100.0` + `zig 0.16.0`（`-target x86_64-linux-gnu.2.39`），`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设，隔离 `0700` `HOME`/`TMPDIR`/`XDG_*`。
- **实测（`cargo test --locked --offline`）**：`runtime-host --lib` 131/0/0（rc=0）；`pcryoxy-daemon --lib` 15/0/0（rc=0）；`lifecycle` **3/1/0（rc=101）**；`thin_client` 1/0/0（rc=0）；`linux_abi_smoke` 1/0/1（rc=0）。合计 **151 过 / 1 败 / 1 忽略**（保留 `rust_loads_offline_abi_v2_and_go_client_verifies_uid_and_tickets`）。
- **失败定位**：`lifecycle` 的 `writer_guard_and_std_try_lock_are_mutually_exclusive` 于 `crates/daemon-server/tests/lifecycle.rs:250:26` panic：`lock after guard drop: "WouldBlock"`（先因默认 `umask 0002` 致隔离 `HOME` 为 `0775` 被 `storage.rs:113` 拒绝，收紧为 `0700` 后其余 4 套件全过，唯该例复现失败）。
- **覆盖与差额**：覆盖 A 模拟 + B 原生无核心 Linux IPC（`control.sock` 权限/对端身份/空连接/重绑/另进程写锁/损坏指针与孤立保险库拒绝、`linux_abi_smoke` 摘要不符与非普通文件拒绝）；五.2-4 终态 `cannot_cancel` 无直接执行断言；C 带核心生产路径 0 执行待另批；统一门禁缺 `pnpm` 沿用未通过。
- **清理**：VM `~/pc09-linux-verify` 与宿主临时目录已清空，`/tmp`、进程、Unix 套接字零残留，`~/source/pCryoxy` 零改动。交 `#pc09-b8-03` 汇总、`#g-review` 复审。
