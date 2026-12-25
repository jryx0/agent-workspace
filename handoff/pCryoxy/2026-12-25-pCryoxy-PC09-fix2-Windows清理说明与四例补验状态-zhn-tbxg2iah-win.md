---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
status: doing（据既有脱敏记录补清理说明；四例补验未执行、继续跳过；未重新枚举凭据或运行测试）
---

# 09 · PC-09-fix2 · Windows 执行偏差清理说明与四例补验状态

依 G `f81b679`（[G 复审 08 输出方案与 09 双平台写锁及隔离偏差](notes/2026-12-25-G复审08输出方案与09双平台写锁及隔离偏差-hzh-mac-b.md)）Windows 段，仅据既有脱敏记录补清理说明，未枚举凭据、未重跑测试、未改产品/卡/历史文件。详见[详证](notes/2026-12-25-pCryoxy-PC09-fix2-Windows清理说明与四例补验状态-zhn-tbxg2iah-win.md)。

- **两轮已知范围**：预检与正式两轮各执行同三例一遍（`recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`、`rapid_win32_connect_disconnect_stress_recovers_endpoint`、`thin_client_forwards_commands_confirmations_and_events`），套件结果 6/0/0/0 与 1/0/1/0。三例在运行账户（日常非提权）会话内经 `run_local → open_daemon → 原生凭据后端 CredWriteW` 写 `pCryoxy/v1/<hex>/master`（`LOCALAPPDATA` 不隔离凭据库）；恢复例两轮均过滤未执行。
- **专属根清理**：夹具根均在隔离 `LOCALAPPDATA` 逻辑根下；`Drop` 可读 `vault/key-id` 时定向 `cmdkey /delete`（`lifecycle` 断言删除与目录清理成功，`thin_client` 忽略目录清理错误）。收尾记录隔离 `la` 0 条目、真实 `LOCALAPPDATA` 下夹具根 0、隔离 `tmp` 74 个库测临时目录随隔离根删除，隔离根已删除。
- **不认定**：无同口径测试前基线；时间记录与事后汇总数不证明无残留，也不能证明每个凭据目标项均已删除。撤回此前回执"无残留/非本轮既有"及更早前后计数推断；不认定新增、未残留、误删、泄露或归属。
- **四例补验**：本轮提示未授予执行/凭据/设备新权限，且运行账户非提权无法进入隔离账户；四例（上述三例＋`recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references`）继续跳过，各精确命中一次未执行。技术通过 153 项保留，其中三例不计合规验收（150 项收件）。
- **状态**：T2 自检通过（SUSPENDED 仅 prnmgt），共享仓已同步（提交前 `origin/main` 97e35e4），Gitee 产品远端 250deec/d352ca2 未变；09 doing，H 未交还，06 冻结；未改/推产品、未合入、结卡或部署。
