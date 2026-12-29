---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置前书面差额与 SUP-04~07 实定设计（回应 G 12f32d69）

仅文书，未执行现场操作。承接 G `12f32d69`（`09:13` `SUP-03`→关机→断光驱核 `Off`→`09:14:16` `SNAP-00-CLEAN-OS` 已创建未验证，`09:01:42` 自动点单列），保留缺口与 `PC08-VM01` 候选；产品 `da07931`/`84d778e` 仅引用。详见[详证](notes/2026-12-29-PC08a-linux1-配置前书面差额与SUP04至07实定设计详证-zhn-tbxg2iah-win.md)。

1. **P1 · SUP-06 同批单启**：预查仅早拒；`flock -x -n` 锁内复核白名单/账本，首启前 `O_CREAT|O_EXCL` 建 `.claimed` 并 `fsync` 文件与目录；分离 `.claimed`/`.result`/`.cleared`；异常即停不重发。快照外 `<ext-evidence-vault>` 建外部账本，还原禁旧批且来宾白名单置空直至新批。含 6 场景时序表。
2. **SUP-04**：固定 `Ubuntu 24.04.5` `amd64` `bubblewrap` `0.9.0-1ubuntu0.3`（`libc6`/`libcap2`/`libselinux1`），按 `apt-secure(8)` 串接索引与逐包 SHA-256（待离线补齐），非 `setuid` 等列后验。
3. **SUP-05**：附 `/etc/apparmor.d/pc08-target-exec` 正文（`883962913a07...`），仅绑封装入口并 `rix` 至 `bwrap`；保持 `unprivileged_userns=1` 拒直调；冲突待核。
4. **SUP-06**：附 `sudoers` 无参授权、双单元与两入口文本及 SHA-256；映射 `t_accept` `15 s`、`Type=exec`、激活 `30 s`、外层 `10 s` 停封顶、总限 `120 s`、`NoNewPrivileges`/`NoNewPrivs`、`0→1→0` 三层收取、`15 s` 留证与 `SNAP-01` 非运行态。
5. **SUP-07**：附 3 哨兵等效依据、全批定数（目标启 `1`、入口拒 `3`、DAC/AA 拒 `3`、回环 IPv4/IPv6 各 `1`、禁外连 `192.0.2.1`/`2001:db8::1` 各 `1`）及零外发安全前提（RFC 地址不证隔离）。
6. **待所有者决策**：`SUP-02` `ext4` 只读工具、`SUP-04` 离线验签、`VSS` 留/关、是否单批只读预检。
