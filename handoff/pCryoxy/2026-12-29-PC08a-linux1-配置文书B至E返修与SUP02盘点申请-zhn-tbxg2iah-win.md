---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置文书 B–E 返修与 SUP-02 盘点申请（回应 G 07a5b05）

仅文书返修与盘点申请草稿，未执行片段或现场操作；A 项沿用 G `07a5b05` 书面通过，产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-29-PC08a-linux1-配置文书B至E返修与SUP02盘点申请详证-zhn-tbxg2iah-win.md)。

1. **B 项**：`check_prior_ledger_complete` 遍历账本全文件名，非 `PASS`/缺项须有含 `prior_result_sha256` 之 `.reconciled`（保留原失败件）；`approved-pin.json` 扩至全部 10 件受控文件并核 `NeedDaemonReload=no`，附 4 条纸面判定。
2. **C 项**：冷启动前仅查父 `slice_cg` 可读且空，退出后允许 `svc_cg` 消失并靠 `slice_cg` 独立核空（附 3 例）；校验 `/opt/pc08-ops/run-meta` 属主权限并扫描 `READY_ROOT` 全部残留目录；同次快照末复核 `<=15s`、全成员 `NoNewPrivs: 1` 与 `NSpid` 关联，三层收取分列。
3. **D 项（修阻断）**：修复 `st_r.stdout.encode("utf-8")` 消除 `TypeError`；解析并强制判定 `ActiveEnter`/`ActiveExit`/`InactiveEnter` 单调时标（Run `<=30s`、Stop `<=10s`、Reap `<=10s`）；`bounded_fail_close` 核 `stop` 返回、不夹紧预算；重读 `manifest.sha256` 核精确 6 件集合与独立复算，并在 `.result` 前完成 `15s` 计时；附 9 条反例。
4. **E 项**：`pc08-target-exec` 策略更新纳入 `env`/`python3*`/`sleep`/库/元数据读权限，零外发标明宿/客/netns 独立观测与 IPv4/IPv6 分列（不做主动对照）。
5. **SUP-02 宿主只读盘点申请草稿**：`PC08-VM01` 全程 `Off`，仅查只读元数据/通道/检查点/容量与工具可用性，不开机/不启 WSL/不挂盘/不复制，不授予盘点权限，完整副本制作另案。
