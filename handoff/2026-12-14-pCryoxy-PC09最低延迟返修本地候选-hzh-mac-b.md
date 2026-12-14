---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#audit-repair
model: GPT-6 (Mac Codex)
---

# PC-09-fix1 最低延迟返修，doing

2026-12-14 12:14 UTC+8 按所有者指令接续 #audit。主树 ~/source/pCryoxy，agent/codex/pc09-fix1。仅本地提交，单分支推送许可待确认。未代签、合入或部署。

- 候选 7a281f62b0f2e78284bc86c45ef25c9889b52738
- 父及 Gitee 原分支 558b37accdacd9f5a18f216c72037525176f281f
- 共同基座 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
- Gitee main 60d5e50afa838354b187359e3d148775a651b08e

相对父仅 crates/engine-scheduler/src/{health,scheduler}.rs 及内联测试（+754/-293）。冻结实例、配置、探测代次、自动轮号和应探集合，收齐跨批唯一终态后比较五成功 RTT 中位数。连续两轮严格超过容差才切换，隔离立即重选。保留最近值，Degraded 参与单赢家选优。

Rust 1.100.0，RUSTUP_AUTO_INSTALL=0。父版仅加 review_ 两例均失败 101（提前切 2、降级后仍选 1），本版 2/2 通过。cargo test --locked --offline -p engine-scheduler --lib 38/38，调度 18 项四线程连跑 15 轮全过，含 17/33 跨批、手动插入、取消、失代、重复、等界和隔离。cargo clippy --locked --offline -p engine-scheduler --all-targets --no-deps -- -D warnings、cargo fmt --all -- --check、git diff --check、gitleaks git --log-opts=48ed4d0..7a281f6 及 558b37a..7a281f6 均 0，零命中。组合预览 933941354bd249145e6cc8654036fd29d2c531e5 无冲突，Rust 输入一致。

Mac 父与候选 sh tools/check-all 均 101（secure-store E0004 等）。未配 PC07_XRAY_BIN，真核测试忽略。推送后交目标端补 Windows 门禁与真核，交 G 重审。宿主回传 probe_round_for 缺自动轮身份，仅更新健康和安全选路。daemon 常规择优依赖 PC-09-fix2 接线及联合验证，未验全链。
