---
project: pCryoxy
card: 09 · PC-09-fix2
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify2
model: Gemini Neon (High)
status: doing（Windows 双路收尾两项精确补验均一次通过，核空与规则恢复完成，交 #g-review）
---

# 09 · PC-09-fix2 · Windows 新验证者双路收尾补验双项通过

2026-12-28。接 G `ecd2d5d3` 与所有者 17:30 UTC+8 指定及授权（登记 `6f94543b`），`#pc09-win-verify2` 对 `80949b36` / 组合树 `cbf9d003`（338 文件）原样归档完成离线构建与两项补验，均一次通过：

- **构建与目标**：`pcryoxy-daemon --lib --no-run` 离线构建一次通过（`45.44s` / `rc=0` / `21796864` B / `30c5f5e5...`）；`--list` 19 项两目标各唯一命中 1 次。
- **① 无核心新矩阵** `windows_relay_drain_wait_matrix_in_memory`：`rc=0`（`36 ms`），`1 passed; 0 failed; 18 filtered`，`reap_confirmed=true`，`injected_env_keys=[]`；中段核空全 0。
- **② 双节点回环首例** `windows_offline_loopback_two_node_manual_probe_first_case`（`--exact --ignored`）：持有锁定 `xray.exe` 与两份 Geo 至售后释放（`4501 ms`）；`rc=0`（`4480 ms` / `4.45s`），`1 passed; 0 failed; 18 filtered`，Job 总进程 10/活跃 0/`reap_confirmed=true`。`drain_wait=ok`、`drain_evidence=[both_clean]`、`final_gate=ok`、`clean_counts=ok`、双路均 `clean=1, err=0`、`t_204=2`、`cleanup=Ok("cred_deleted_and_root_removed")`。
- **核空与恢复**：10 输入/3 资产/产物 SHA-256 跑后一致；端口 `138 -> 138`（`+0/-0`）；残留全 0；代理未漂移；临时限出已于 `17:51:47` 撤销并 `17:53:04` 独立复核恢复。
- **边界**：旧 `98b01de`/`e00cb11` `101` 单列保留；沿用 Linux 写锁 P1 与 Win 154/0/2；`H` 未交还、`B2` 草案、`06` 冻结；未合入/结卡/部署。送 `#g-review`。

[详证与时间线记录](notes/2026-12-28-PC09-fix2-Windows新验证者双路收尾补验双项通过详证-zhn-tbxg2iah-win.md)
