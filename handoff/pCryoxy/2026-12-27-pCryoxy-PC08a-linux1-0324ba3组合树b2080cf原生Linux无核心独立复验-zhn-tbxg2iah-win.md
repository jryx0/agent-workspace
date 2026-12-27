---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
status: doing（0324ba3 / b2080cf 原生 Linux 无核心独立复验未全过：fmt 0、clippy 0、core-updater 49/0/0、plugin-xray --lib 125/1/9 退出 101，失败场景 s2b_1；linux_core 未达；送 G 裁定）
---

# 08 · PC-08a-linux1 · 0324ba3 组合树 b2080cf 原生 Linux 无核心独立复验回执

按 [G 复审 `45c6761`](2026-12-27-G复审08清场静审通过与09首例设计裁定-hzh-mac-b.md) 及所有者 2026-12-27 20:40 UTC+8 批准执行，未改 `#pc08a-linux1` 认领、产品、锁、测试或 `#[ignore]`，详见[详证](notes/2026-12-27-pCryoxy-PC08a-linux1-0324ba3组合树b2080cf原生Linux无核心独立复验详证-zhn-tbxg2iah-win.md)。

- **对象与隔离**：候选 `0324ba3ce6e47cc16fd7dd39b65972de71ad48da`（`origin` 一致，`github` 代理 `127.0.0.1` 不可达）与 `d352ca2` 只读组合树 `b2080cf670f0156e20ebc2a74e2b2f18057faa73`（9 文件 `sha256sum` 全一致）。Hyper-V `ubuntu-24045-server`（Linux `6.8.0-155-generic x86_64`、glibc `2.39`、`vm.memfd_noexec=0`），离线 `rustc 1.100.0` + `zig 0.16.0`，`PC07_XRAY_BIN` 未设。外层 `systemd-run --user --scope`（`KillMode=control-group`、`600s`），先验 3s 截杀 `setsid` 孙进程 `88283`。
- **实测**：`fmt` 0；严格 `clippy` 0；`core-updater --lib` `49/0/0`（0）；`plugin-xray --lib` **`125 passed; 1 failed; 9 ignored`**（`rc=101`）：9 项 `isolated_group::*`、`b1_gate`、`sealed_memfd` 通过，唯一失败 `parent_death_pdeathsig_isolated_topology_s1_to_s6` 于 `supervisor.rs:9801:17`（`s2b_1 must reap >=1 child killed by SIGKILL(9)`）及 `L9845:13`（`before_cleanup/after: Empty`）。`linux_core` 未达。
- **清理与边界**：VM 与 Win 临时目录已删、`vm.memfd_noexec=0`、零残留；单列历史 `8dec784` 真核 5 过/断管 101/预算 `204.708 ms` 实际 `327.871 ms`，B1-4 P1 及真核保留，热转换关。
