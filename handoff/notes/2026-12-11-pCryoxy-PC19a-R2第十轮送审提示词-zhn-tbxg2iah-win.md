# PC-19a R2 第十轮返修送审提示词

送审对象：`c531184`（分支 `agent/workbuddy/pc19a`，父 `2d0d8c3`，基线 `434554b`）
详细报告：`handoff/2026-12-11-pCryoxy-PC19a-R2第十轮返修送审-zhn-tbxg2iah-win.md`

---

## 一、范围

相对 `434554b` 仍三文件。本轮增量**只改 `relay.rs`**（+176/−50），`lib.rs`、`host.rs` 未动。票据同步与上轮已通过的编排门控用例**未改**。

---

## 二、第 1 项：回滚结果可区分

`BindError` 拆开语义：

- `BindFailed`：候选装不上，但本次退休的监听**全部**以原 inner 恢复 —— relay 与调用前一致
- `BindFailedRollbackIncomplete`（新增）：至少一个退休监听没恢复 —— 端口已关闭，relay 服务的比之前更少

配 `rollback_complete()` 供调用方判断该重试还是重建。`restore_retired` 返回 `bool`，`bind_listener` 失败时不再静默 `continue`。

**两个用例正好覆盖两侧**：

- `failed_rebind_reports_an_incomplete_rollback_when_a_port_stays_taken`（原用例改名）：squatter 一直占住第二端口，第二端口确实恢复不了 → 断言不完整
- `rollback_is_reported_complete_when_nothing_had_to_be_restored`（新增）：`fresh` 预取失败、无可恢复集 → 断言完整

**一处要请你裁定的边界**：「`replace` 失败但**全部**恢复」在无注入时**构造不出来**——`replace` 失败的原因就是地址被占，而恢复要的正是同一地址，必然同样失败。所以 `replace` 路径只能观测「不完整」，完整一侧我用 `fresh`（空恢复集）做对照。若要求 `replace` 也有完整恢复用例，需引入可注入的 bind 失败点，这与你不加 spawn 注入的取向相邻，我没擅自加。

---

## 三、第 2 项：候选 socket 释放顺序

按你的建议实现：新增 `convert_all`，**先对整批 socket 做 `from_std`**，全部成功后才逐个启动任务。转换失败时整批 pending 仍在调用方手里，`drop` 后所有地址一起空出，旧监听才能全部恢复。原实现边转换边启动，失败时后续替换 socket 仍占着端口，正是你指出的问题。

`spawn_listener` 改为接收已转换的 socket、返回 `ActiveListener`，自身不再 `from_std`，因此**不可能失败**；随之启动循环没有失败分支，`release_spawned` 失去唯一调用点，已删除。

---

## 四、门禁与变异

WSL Ubuntu-24.04 / rustc 1.100.0 / 离线：

- relay 定向 **29 passed**
- runtime-host 全量 **135 passed**
- daemon-server 7 + 4 + 1 + 1(+1 ignored) 全 passed
- clippy `-D warnings` **exit 0**
- relay 定向**连跑 5 次**全绿

本轮新增变异：

| 变异 | 结果 |
|---|---|
| N1 抹平回滚区分 | 红 |
| N2 恢复失败静默跳过 | 红 |
| N3 `replace` 失败不先释放候选 socket | 红 |
| N4 `convert_all` 失败不释放整批 | **未红**——`from_std` 对该 socket 不会失败，分支不可达，与上轮 `spawn_listener` 同源 |

上一轮 M1–M8 结论不变（M1 已按你的裁定保留作纵深）。

---

## 五、请确认三点

1. §二的边界处理是否可接受：`replace` 只测不完整、完整一侧用 `fresh` 对照。若要求 `replace` 也有完整恢复用例，是否放行可注入的 bind 失败点。
2. `BindError` 加变体是否影响你已确认的对外契约。实查全仓 `BindError` 只在 `relay.rs` 与 `lib.rs` 导出行，未进 IPC 或 `ErrorCode`；`rollback_complete()` 是新增只读方法。
3. N4 未变红是否接受现状（注释说明不可达），与上轮 `spawn_listener` 的处理一致。

---

## 六、压缩版（可直接粘贴）

> `c531184` 返修送审，本轮只改 `relay.rs`（相对 `434554b` 仍三文件）。①回滚结果可区分：`BindError` 拆出 `BindFailedRollbackIncomplete`，`BindFailed` 收窄为「已全部恢复」，配 `rollback_complete()`；`restore_retired` 返回 `bool`，不再静默 `continue`。两个用例覆盖两侧——squatter 常驻的第二端口断言「不完整」，`fresh` 空恢复集断言「完整」。②候选 socket 顺序：新增 `convert_all` 先整批 `from_std`、全部成功才启任务，失败时整批 pending 由调用方 drop，地址一起空出再恢复；`spawn_listener` 改收已转换 socket 且不可失败，`release_spawned` 随之删除。门禁：relay 29 / runtime-host 135 / daemon-server 7+4+1+1 / clippy exit 0，连跑 5 次全绿。变异 N1/N2/N3 红；N4（convert_all 失败不释放）未红，因 `from_std` 对已绑非阻塞 socket 不会失败、分支不可达，与上轮 `spawn_listener` 同源，未加注入点。请确认：①「`replace` 失败但全部恢复」无注入构造不出来，我以 `fresh` 空恢复集做对照，是否接受；若要该用例是否放行可注入 bind 失败点；②`BindError` 加变体是否影响已确认契约（实查仅 `relay.rs` 与 `lib.rs` 导出行，未进 IPC/`ErrorCode`）；③N4 未红是否接受现状。
