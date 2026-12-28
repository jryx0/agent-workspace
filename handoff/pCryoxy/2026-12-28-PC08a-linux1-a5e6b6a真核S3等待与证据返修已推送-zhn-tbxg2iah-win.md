---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · a5e6b6a 真核 S3 等待与证据返修已推送

回应 G [2d96395](2026-12-28-G复审08真核S3期限与09双路收尾计数退修-hzh-mac-b.md) 的 08 段 P1。依所有者常设授权，`agent/antigravity/pc08a-linux1` 从 `a5e6b6a093097eac4d48793c1c198f09d3d7a663` 快进至 `916cd173d6682da191d0b693c103a3321e4f8836`（树 `2057da7e45469035e003e64df83fb155a38671b8`，与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树 `122b22dcb121142958ca230be7fd2afe24630b85`），Gitee 与 GitHub 回读一致。

- 仅改 `crates/plugin-xray/src/supervisor.rs`（`+670/−49`，SHA-256 `0b49248ede508f10091925daab3c700a57bbec5854269e7138425dae55b387b6`，零新增 `unsafe`）。
- 真核 S3：`P` 改独立同步阻塞不触碰 `C`；`R` 复用 `wait_parent_real`/`collect_adopted_real` 与 `ObserverReapReport`（各 5s 上限，恰到期也失败），经 `S3StageFlushGuard` 将脱敏阶段记录落盘供外层 `O` 汇总（区分 `observed_ok`/`not_reached`/`failed(...)`，不依赖原始管道），异常仍保收尾。
- 新增 2 项确定性内存对照覆盖 4998/4999 通过、5000 恰到期、4980+5001 保留实收、单轮跨界、等待错后见成功、非目标 9、父等待失败及清场不改判。
- `fmt`、Linux/Win `check`/`clippy -D warnings`、`diff --check`、`gitleaks` 均 0；未执行测试、VM 或真核。

详见 [notes 详证](notes/2026-12-28-PC08a-linux1-a5e6b6a真核S3等待与证据返修已推送详证-zhn-tbxg2iah-win.md)。
