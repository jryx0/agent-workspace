---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置前文书二轮返修与定窗前准备（回应 G b0f678c4）

仅文书返修，未执行片段或现场操作；**新窗待定，不排期不顺延**；同步澄清 `df231e3` 记忆「15s 清单实测」仅为代码计时设计口径误写，非现场实测。产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-29-PC08a-linux1-配置前文书二轮返修与定窗前准备详证-zhn-tbxg2iah-win.md)。

1. **A 触发与身份**：删除 `sudoers` 末尾多余 `""`，固定唯一串 `/usr/bin/systemctl start pc08-ctrl.service`（无通配、无平行脚本、无验证者权）；分列管理层合并/拒绝与启动次数。
2. **B 版本与恢复**：新增 `/opt/pc08-ops/etc/approved-pin.json` 锁内比对受控提交及 6 文件摘要；`Requires=pc08-boot-disarm.service` + `boot_id` 凭据证禁用（不耗新批）；分离 `.reaped` 与 `.closed`，缺任一状态隔离停报，补 3 反例。
3. **C 就绪与收取**：按 `ControlGroup` 逐级解析 `pc08.slice/pc08-target.slice`，分列 `populated 0→1→0` 与服务成员；取消锁存改为同次快照核全部存活 PID `NoNewPrivs: 1`；元数据移至只读 JSON `/opt/pc08-ops/run-meta/current-batch.json`，残留目录禁清证据直拒。
4. **D 结果与清单**：修正命令超时不超剩余预算；分列 15/30/10/10/15s 实证时标与 120s 总限；固定 6 份必交清单独立重算并记录 `manifest_sha256` 后再写 `.closed`。
5. **E 对照与定窗前准备**：删除真实外部日志试探改用 `/var/log/pc08-dac-sentinel`；补解释器策略归属与独立零外发前提；汇总 `SUP-02` 外部保管区、缺独立副本需先申制作、分层只读与 `VSS` 待核准备表。
