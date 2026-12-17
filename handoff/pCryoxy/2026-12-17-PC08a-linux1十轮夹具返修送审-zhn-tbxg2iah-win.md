---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
status: doing（十轮夹具返修送审，待独立原生 Linux 复验与 G 终审）
---

# 08 · PC-08a-linux1 第十轮仅修测试夹具送审回执

按 [G 复审 `f0ed605`](2026-12-17-G复审08原生回执与09五版-hzh-mac-b.md) 仅修 `supervisor.rs` 内联测试与测试辅助函数，详见[十轮夹具返修详证](notes/2026-12-17-PC08a-linux1十轮夹具返修详证-zhn-tbxg2iah-win.md)。

- **交付**：`agent/antigravity/pc08a-linux1` @ `1ddd5c98f3627f1f7ff018ada2dd14cce82e2f8b`（父 `1447643`，基座 `33cb824`，树 `1d323e9`，`supervisor.rs` SHA-256 `e638f47882ff997493cd4e89762c9f756d4898168510a64dd705cde56e6eac82`），双远端一致。
- **零生产改动**：仅改 `crates/plugin-xray/src/supervisor.rs` 的 `#[cfg(all(test, target_os = "linux", target_arch = "x86_64"))]` 段（`+157/-38`）；保留 `controlled()` 与第 3517 行故意不读 4 MiB 反例；Linux `unsafe` 维持 4 处（仅 `mod sealed_memfd`），测试 0 `unsafe`。
- **两项修复**：1) 在 8 处成功/空输出/超期夹具显式加 `cat >/dev/null;` 排空 stdin；2) 新增同锁 `ReaperSnapshot` / `reaper_snapshot_for(target_pid)`，更新 4 组断言并在 `reaper_recovers_after_wait_and_kill_faults...` 加入 `set_reaper_in_poll_hook` + `Barrier` 确定性验证在途窗口。
- **实测 / 待验**：WSL `fmt` 0、`--lib` `108/0/7`、`linux_core` `1/0/5`、两原失败项单跑各 `1/0`、三目标 Clippy 0、Win 原生 Clippy 0 / `--lib` `73/0/6`、`gitleaks` 三区间 0 泄漏。新冻结 SHA `1ddd5c9` 交独立原生 Linux 复验方与 G 终审；B1 未批，未合入、结卡或部署。