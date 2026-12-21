---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
status: doing（B1-4 真核 5+1 独立复验未全过：linux_core 5/0/0 通过，sigpipe 1 项失败退出 101；送 G 裁定）
---

# 08 · PC-08a-linux1 · B1-4 真核 5+1 原生 Linux 独立复验回执

按 [G 复审 `1ed8ccb`](2026-12-20-G复审08原生复验与09重启修复-hzh-mac-b.md) 及所有者 2026-12-21 13:01 UTC+8 显式批准（`仅跑上述 5+1 项测试`）执行，未改 `#pc08a-linux1` 认领、产品代码、锁、测试或 `#[ignore]`，详见[详证](notes/2026-12-21-pCryoxy-PC08a-linux1-B1-4真核5加1原生Linux独立复验详证-zhn-tbxg2iah-win.md)。

- **对象与环境**：`agent/antigravity/pc08a-linux1` @ `1a5c422fe6392a52bb2c257397b185849b08c9cf`，Hyper-V `ubuntu-24045-server`（Linux `6.8.0-155-generic x86_64`、glibc `2.39`、`vm.memfd_noexec=0`），离线 `rustc 1.100.0` + `zig 0.16.0`。转运 `Xray-linux-64.zip`（`16754078 B`）解包 `xray`（`35434620 B`，`0700`，`e87bce58...6a66d`），4 仓库文件与实物跑前后 `sha256sum` 一致。仅对两条测试命令内联 `PC07_XRAY_BIN`，前后均 `UNSET`。
- **实测（5 过 1 败）**：
  1. `plugin-xray --test linux_core -- --ignored --nocapture`：**rc=0**，`5 passed; 0 failed; 0 ignored; 1 filtered out`（2.23s）。
  2. `plugin-xray --lib supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue -- --ignored --exact --nocapture`：**rc=101**，`0 passed; 1 failed; 0 ignored; 115 filtered out`（6.62s），`supervisor.rs:3161:17` panic：`child hung and was force-killed (signal Some(9)), not SIGPIPE`。
- **清理与边界**：VM 与 Win 临时目录已删、`vm.memfd_noexec=0`、零残留进程与 `/tmp/pc08a*`。未跑 `xray version`（不证来源签名）与其余 6 项库内忽略，未开热转换，未合入/结卡/部署；待 G 裁定 `sigpipe` 失败及后段门禁。
