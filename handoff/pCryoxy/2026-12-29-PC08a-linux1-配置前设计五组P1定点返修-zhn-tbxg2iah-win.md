---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置前设计五组 P1 定点返修（回应 G 0181cb38）

仅文书返修，未执行现场操作；同步采用 F `ff3f225` 四项决定并保留 `D:426` 历史保留项，产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-29-PC08a-linux1-配置前设计五组P1定点返修详证-zhn-tbxg2iah-win.md)。

1. **P1-A 入口与权限**：取消直接脚本路径，唯一入口 `sudo /usr/bin/systemctl start pc08-ctrl.service`（无参，`sudoers` 用 `""` 禁参）；`pc08-ctrl.service` 显式 `User=root`/`Group=root`；`<ext-log-root>` 恢复 `0700`；验证者零 `sudo`；分列管理层拒绝与脚本返回。
2. **P1-B 批次与恢复**：改静态 JSON `/opt/pc08-ops/etc/active-batch.json`；锁内核环境、版本、窗口余量 `>=120s` 与无未清旧批；`write_all_and_fsync` 核完整字节；新增 `pc08-boot-disarm.service` 开机默认禁用；统一 `ISSUED`/`CONSUMED_OK`/`FAILED`/`REVOKED`；限定仅还原至 `SNAP-00` 或已禁用 `SNAP-01`，附 8 场景转移表。
3. **P1-C 就绪与活动期**：`pc08-ctrl.service` 显式 `Wants/After=pc08-target.slice`；每批随机 `RUN_NONCE` + `${BATCH_ID}.ready` 拒旧标记；`bwrap` 内起后台子进程配合 `wait`；以 `populated 0→1→0` 区分 `TasksCurrent` 并列三层收取。
4. **P1-D 结果与时限**：单 `T_ACCEPT_NS`；`failed`+`0` 必记首败；`biz`/`reap`/`evidence` 三项分判；`systemctl` 全带 `timeout`；强制 15/30/10/10/15s（含全清单）与 120s 总限及 `trap` 收尾，附 6 反例表。
5. **P1-E 策略与对照**：拆开 `ENOENT` 视图不可见、`--ro-bind` `EROFS`、DAC `0700`、AppArmor `deny` 与域外直调 `bwrap`，保留 `N=1` 与 `3+3+2+2` 预算及观测/先决条件；附 `PC08-VM01` 保持 `Off` 之最小只读预检草案与 10 份 LF SHA-256。
