---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置文书 B–D 三轮定点返修（回应 G 4cb3c631）

仅文书增量，未执行片段或现场操作；A、`SUP-04`（`eec8cda`）、E 方向及 WorkBuddy `a67dd07` 只引用不重复，产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-30-PC08a-linux1-配置文书B至D三轮定点返修详证-zhn-tbxg2iah-win.md)。

1. **B 项**：`check_prior_ledger_complete` 逐项核对 4 件账本 JSON 与 `manifest.sha256` 一致性，分列可对账失败批与硬冻结批（`UNCLEARED`/缺终件/损坏 `.claimed`/`.quarantine`/`.overrun` 禁自动解锁）；核全部 5 个 systemd 单元 `LoadState`/`NeedDaemonReload`/`FragmentPath`，`aa-status`/`visudo` 列待实测。
2. **C 项**：`os.walk` 配 `onerror` 禁遍历失败误判空；`ready.json` 归档进清单并按态校验 `READY_ROOT`，禁自动清扫；同进程严格匹配 `NSpid` 两层与 `NoNewPrivs`；实写 `parent-reap.json`，分列父进程、`pid1_reap`（自然退出未证）与 `systemd` 7 字段，明示 `PASS` 不代签六项验收。
3. **D 项**：终态后先取 `InactiveEnterTimestampMonotonic` 再采空并锚定 `t_empty_us`（`11s` 终态/`22s` 采空判败）；`.result`/`.closed` `fsync` 后核 `t_final_disk_ns`（`14.99+0.02s` 写 `.overrun`）；运行轮询预留 `35s` 保正预算，双重写失败触发 `stderr` + `hard-freeze.flag`。
4. **更新正文 SHA-256**：`pc08-run-batch`（`65031a27e396...`）、`pc08-target-exec`（`243e52f9e8c1...`）。
