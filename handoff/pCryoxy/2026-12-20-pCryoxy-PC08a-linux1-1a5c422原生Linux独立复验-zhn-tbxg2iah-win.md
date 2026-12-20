---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
status: doing（1a5c422 原生 Ubuntu x86_64 离线独立复验通过；未设 PC07_XRAY_BIN，保留 7+5 忽略项；待 B1-4 另批真核、控制更新重放、最新组合树门禁与 G 终审）
---

# 08 · PC-08a-linux1 · 1a5c422 原生 Linux 独立复验回执

按 [G 复审 `71e225d`](2026-12-20-G复审08落锁与09重启归属-hzh-mac-b.md)（续 `b5a2a22`/`ac4e5aa`/`bab892a`）独立验证，未改 `#pc08a-linux1` 认领、产品代码、锁、测试或忽略规则。详见[详证](notes/2026-12-20-pCryoxy-PC08a-linux1-1a5c422原生Linux独立复验详证-zhn-tbxg2iah-win.md)。

- **对象审计**：`agent/antigravity/pc08a-linux1` @ `1a5c422fe6392a52bb2c257397b185849b08c9cf`（双远端一致；主仓与工作树干净）。`c7e39d1..1a5c422` 两文件 `+71/-3`，`diff --check` 0，`gitleaks` 两区间均 0。
- **原生环境**：Hyper-V `ubuntu-24045-server`（Linux `6.8.0-155-generic x86_64`、glibc `2.39`、`vm.memfd_noexec=0`），离线 `rustc 1.100.0` + `zig 0.16.0`，未设 `PC07_XRAY_BIN`。4 关键文件跑前后 `sha256sum` 与宿主及 `71e225d` 一致。
- **实测（全 `rc=0`）**：`fmt` 0；严格 `clippy` 0；`real_core_lock_baseline...` `1/0/0`；`b1_gate...` `1/0/0`、`hot_conversion_gate...` `1/0/0`（核锁与 `plugin_xray-*` 二进制嵌入 `e87bce58...6a66d` 命中 `PinnedUnverified` 且 `BALANCER_OVERRIDE` 关）；`core-updater --lib` `49/0/0`；`plugin-xray --lib` `109/0/7`；`linux_core` `1/0/5`；`sealed_memfd` `1/0/0`。
- **清理与保留**：VM 与 Win 临时目录已清空零残留。`7+5` 为忽略总数（非 B1-4 真核 `5+1`），真核、控制更新重放、最新组合树（含 `pnpm`）及 G 终审仍待后段。
