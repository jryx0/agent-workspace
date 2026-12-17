---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
status: doing（九轮返修送审，待独立平台复验与 G 复审）
---

# 08 · PC-08a-linux1 第九轮返修送审回执

按 [G 第八轮复审](2026-12-17-pCryoxy-G复审09三版与08八轮及06原生回执-hzh-mac-b.md)（`6f29d7a`）限修完成定点返修，详见[九轮返修详证](notes/2026-12-17-pCryoxy-PC08a-linux1九轮返修详证-zhn-tbxg2iah-win.md)。

- **交付**：`agent/antigravity/pc08a-linux1` @ `144764339b94685a41084f77d4f1480bc012fd1f`（父 `d3ea196`，基座 `33cb824`，树 `101142d`），`origin` 与 `github` 一致。
- **边界**：仅改 `crates/plugin-xray/src/supervisor.rs`（`+810/-79`）；冻结文件、依赖、锁与系统策略未动；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 0 `unsafe`。
- **三项修复**：
  1. **受控三态握手**：`ReaperStatus::{Stopped, Starting, Running}` + `reaper_gen` 校验，并发请求阻塞等待确认或截止，spawn 前复核截止。
  2. **非阻塞回收**：删除 `wait_child`，改用非阻塞 `reaper_try_wait_child`（`try_wait`），更正退避间隔为 `10, 20, 40, 80, 160, 160 ms`。
  3. **容量预留**：`outstanding_children() = reserved_children + pending.len() + in_flight_reaps <= 64`，准入预留、移交原子转交、确认退出后释放。
- **实测 / 交叉 / 待验**：WSL `fmt` 0、`--lib` `108/0/7`、`linux_core` `1/0/5`、三目标 Clippy 0、Win 原生 Clippy 0 / `--lib` `73/0/6`、`gitleaks` 三区间 0 泄漏。B1 未批（真核 5+1 ignore）、生产更新、重放及 Mac `aarch64-apple-darwin` 待验。未合入、结卡或部署。