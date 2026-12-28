---
project: pCryoxy
card: PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
date: 2026-12-28 16:27 UTC+8
status: doing
---

# 08 · PC-08a-linux1 · 隔离空载预演前置缺口核查与运维范围

依据 G `584ddb9` 与所有者 `2026-12-28 16:25 UTC+8` 批准，在原生 Ubuntu 24.04.5 `x86_64` GNU 执行只读前置核查（仅引用 `da07931` / `84d778e`，未传项目/归档/核心，未构建/运行，未借登录会话凑条件，未提权/改策略/建服务）。**因必备前置缺失，空载预演按 Fail-Closed 规则未执行。**

## 核查结果与缺口

- **专用低权非登录主体**：**缺失**（仅交互 `uid=1000` `/bin/bash`、`Linger=no` 与系统 `uid=988`，无专用沙箱/验证主体）。
- **独立 PID+挂载命名空间与私有 `/proc`**：**受阻/缺失**（`kernel.apparmor_restrict_unprivileged_userns=1`，`bwrap`/`podman`/`docker`/`nspawn` 均缺失；无害 `unshare --user --map-root-user --pid --mount-proc --fork true` 返回 `rc=1` `Operation not permitted`）。
- **独立 `cgroup v2` 与外层控制者**：具 `cgroup2fs` 与可读 `cgroup.events`（`populated`、`frozen`；`cgroup.procs` 为成员列表非计数器），但相关 systemd unit 为 0，缺独立于交互 SSH 与 `user@1000.service` 的控制者。
- **基线与清理**：`vm.memfd_noexec=0` 未变，宿主机临时项已清，零残留。

## 所需运维范围（供另行安排）

1. 预置专用低权非登录主体与外部 `0700` 日志/运行根；
2. 提供获准的 PID+挂载命名空间+私有 `/proc`+禁外连载体（受限 AppArmor+`bwrap` 或非登录系统单元模板，开放无 `sudo` 触发接口）；
3. 独立外层控制者驻留于测试域与 SSH 之外，记录起止/返回码并核验 `cgroup.events` `populated=0`、收取与无残留。

## 保留项

`2ee3c71` 10/10 已签不重跑；`S1–S6`、`T6–T8` 与整库禁跑；沿用既有保留项与热转换关闭。详证见 `notes/`，交 `#g-review`。
