---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-linux-verify
model: Gemini Neon (High)
status: doing（6faed6c / 266cdbd 原生 Linux x86_64 离线 lifecycle 独立复验全过：fmt/check/clippy 全 0、默认并行 10 轮全 7/0/1、精确双读 1/0/0/7；送 #g-review 裁定）
---

# 09 · PC-09-fix2 · 6faed6c Linux 独立复验回执

依据所有者 `2026-12-27 09:54 UTC+8` 明确授权（未套用旧版、08 或 06 授权，口令按 R1 脱敏）与 G `9c93a5b` §09 第 4 条，由 `#pc09-linux-verify` 在原生 Ubuntu 24.04.5 x86_64（`ubuntu-24045-server`，`nproc=8`，`zhn-vu`，`0700` 隔离 `HOME`/`TMPDIR`/`XDG_*`）完成 `6faed6c` / `266cdbd` 离线无核心 `lifecycle` 独立复验。未接管 `#pc09-ag-impl` / `#pc09-b8-03`，未改任务卡、产品、测试或 `#[ignore]`。详见[详证](notes/2026-12-27-pCryoxy-PC09-fix2-6faed6c-Linux独立复验详证-zhn-tbxg2iah-win.md)。

- **基准与六摘要**：Gitee `agent/antigravity/pc09-fix2` @ `6faed6cdec5397b9931e1971d38d757ac4738ece`（父 `c1612fb`、树 `c4602f2`）与 `main` `d352ca2` 只读 `merge-tree` 复算 `266cdbd24179434d16d4480f9b8261b842c997a2` 一致；相对 `913810a` 仅 `lifecycle.rs` 差异、`diff --check` 0；六文件跑前后 SHA-256 与 `9c93a5b` / `6eb9949` 全匹配。
- **静态与编译（离线锁定，`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`PC07_XRAY_BIN` 未设）**：`rustfmt --edition 2024 --check`、`cargo check -p pcryoxy-daemon --test lifecycle`、`cargo clippy ... -- -D warnings` 均退出 `0`。
- **默认并行 `lifecycle` 10 轮连跑（禁止 `--test-threads=1`）**：**10 / 10 全部通过**（每轮 `rc=0`，`7 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out`），首轮 `--nocapture` 实测 `pc09-dual-read-parallel: proved_concurrent`，覆盖两原锁用例、三轮重绑/错误/内容/快照及正反向交错握手。
- **独立精确双读忽略例**：`cargo test --locked --offline -p pcryoxy-daemon --test lifecycle -- linux_lock_gate_exact_uncontested_dual_read_and_unrelated_work --exact --ignored --nocapture` 退出 `0`，**`1 passed; 0 failed; 0 ignored; 0 measured; 7 filtered out`**；`--list --ignored` 仅此 1 项。
- **边界与清理**：原 Linux P1 交 `#g-review` 裁定；Windows（154/0/2）不重跑；带核心生产矩阵、更新重放与统一门禁（缺 `pnpm`）仍待另批；`H` 未交还、`06` 冻结。VM 与宿主机临时区已清空，进程/Unix 套接字/写锁零残留，`~/source/pCryoxy` 零改动。
