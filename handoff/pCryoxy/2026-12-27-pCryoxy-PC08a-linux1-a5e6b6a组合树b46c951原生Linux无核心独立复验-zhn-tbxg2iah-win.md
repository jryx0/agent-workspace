---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
status: doing（a5e6b6a / b46c951 原生 Linux 无核心独立复验全过：fmt 0、clippy 0、core-updater 49/0/0、plugin-xray --lib 137/0/9、linux_core 1/0/5；待 B1-4 另批真核、控制更新重放、最新组合树 pnpm 门禁与 G 终审）
---

# 08 · PC-08a-linux1 · a5e6b6a 组合树 b46c951 原生 Linux 无核心独立复验回执

按 [G 复审 `94d438c`](2026-12-27-G复审08期限通过与09初始化失败清场退修-hzh-mac-b.md) 及所有者 2026-12-27 22:45 UTC+8 批准（`批准`）执行，未改 `#pc08a-linux1` 认领、产品、锁、测试或 `#[ignore]`，详见[详证](notes/2026-12-27-pCryoxy-PC08a-linux1-a5e6b6a组合树b46c951原生Linux无核心独立复验详证-zhn-tbxg2iah-win.md)。

- **对象与外层隔离**：候选 `a5e6b6a093097eac4d48793c1c198f09d3d7a663`（双远端一致）与 `d352ca2` 只读组合树 `b46c951c9e80ff6d493a63da23adb4753342059c`（10 关键文件 `sha256sum` 跨原提交/组合树/VM 跑前后全一致）。Hyper-V `ubuntu-24045-server`（Linux `6.8.0-155-generic x86_64`、glibc `2.39`、`vm.memfd_noexec=0`），离线 `rustc 1.100.0` + `zig 0.16.0`，`PC07_XRAY_BIN=UNSET`。外层 `systemd-run --user --scope`（`KillMode=control-group`、`600s`）先验 3s 截杀 `setsid` 孙进程 `93243`，跑后 `CGROUP_PROCS_REMAINING=0`。
- **实测全过（均 `rc=0`）**：`fmt` 0；严格 `clippy` 0；`core-updater --lib` `49/0/0`；`plugin-xray --lib` **`137/0/9`**（含真实父死拓扑 `parent_death_pdeathsig_isolated_topology_s1_to_s6` 19.72s、`b1_gate`、`sealed_memfd`）；`linux_core` **`1/0/5`**；`-- --list --ignored` 核实 `0 + 9 + 5`。
- **清理与边界**：VM 与 Win 临时目录已删、`vm.memfd_noexec=0`、零残留；单列历史 `f95a99a`（`125/1/9`）与 `8dec784`（真核 5 过/断管 101/预算 `204.708 ms` 实际 `327.871 ms`），B1-4 真核另批，热转换关。
