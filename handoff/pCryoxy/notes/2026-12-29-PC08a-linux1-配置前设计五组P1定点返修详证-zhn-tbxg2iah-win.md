---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · 配置前设计五组 P1 定点返修详证（回应 G `0181cb38`）

> **文书声明**：本文件严格回应 G 裁定 `0181cb38fc50b095600df82fd57aa87083b224a8`（`2026-12-29 12:14 UTC+8`）之五组 P1（A–E），并同步吸收 F `ff3f22548e0709668d55cd72c50e3478f442931e` 已签收的四项决定。**仅作文书返修，未访问验证机、未开机、未下载任何包、未改动 KVP/VSS/检查点或产品仓；不开 `#pc08a-vm-ops`，原实施停写，独验停验。**

---

## 1. 定位、承接与 A–E 总改项对照表

- **上游引用**：G `0181cb38fc50b095600df82fd57aa87083b224a8`、D `dd5cd8a919e630c059ccbe6d165de4ebdaa8acd3`（详证 `46d620fe...`）、F `ff3f22548e0709668d55cd72c50e3478f442931e`（详证 `1d6d3f41...`）。产品双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014` 仅作只读引用。
- **有效基线保留**：保留 D 锁内复核、排他 `.claimed` 占用、文件及目录 `fsync`、原六场景并发闭环、F 四项决定及 D:426 全部历史保留项。

| 组别 | D 原行号 | 核心改动 | 规范 / 手册依据 | 纸面验收反例 | 未实测缺口 |
|---|---|---|---|---|---|
| **A 入口与权限** | `D:113–181, 369, 378, 382` | 消除平行脚本直调路径；唯一触发 `sudo /usr/bin/systemctl start pc08-ctrl.service`；`pc08-ctrl.service` 显式 `User=root`/`Group=root`；`<ext-log-root>` 恢复 `0700`；验证者零 `sudo` | [systemd.exec(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.exec.5.html)、[sudoers(5)](https://manpages.ubuntu.com/manpages/noble/man5/sudoers.5.html) | 传参被 `sudo` 拒（exit 1）≠ 脚本 `64`；并发合并 ≠ 脚本 `73` | 实际 `sudoers` 语法检查与权限实测 |
| **B 批次与恢复** | `D:28–47, 203–245, 310–325` | 改静态 JSON 白名单；锁内核环境/版本/窗口/`>=120s` 余量/无未清旧批；`write_all_and_fsync` 核完整字节；新增重启默认禁用服务；限定仅可还原至无入口/已禁用点 | [write(2)](https://man7.org/linux/man-pages/man2/write.2.html)、[fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html) | 短写/掉电/重启重放/旧批未清均拒启；`FAILED`/`REVOKED` 永不复用 | 断电模拟与真实文件长度回读实测 |
| **C 就绪与活动期** | `D:149–165, 247–267, 285–292, 328–347` | `pc08-ctrl.service` 显式 `Wants/After=pc08-target.slice`；每批随机 `RUN_NONCE` + `${BATCH_ID}.ready` 拒收旧标记；`bwrap` 内起真实后台子进程配合 `wait`；以 `cgroup.events` `populated 0→1→0` 区分 `TasksCurrent` 并列三层收取 | [systemd.resource-control(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.resource-control.5.html)、[cgroup-v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)、[dash(1)](https://manpages.ubuntu.com/manpages/noble/man1/dash.1.html) | 陈旧 `.ready`、无活动期瞬退、`slice` 消失均判败 | 实机 `cgroup.events` 与 `NoNewPrivs: 1` 采样 |
| **D 结果与时限** | `D:230–325` | 单一 `T_ACCEPT_NS`；`failed`+`0` 必记首败；业务/回收/证据三项分判；`systemctl` 全带 `timeout`；15/30/10/10/15s 与 120s 严格覆盖阻塞、跳过 `deactivating` 及信号中断 | [systemd.service(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.service.5.html)、[systemctl(1)](https://manpages.ubuntu.com/manpages/noble/man1/systemctl.1.html) | 缺中段、`deactivating` 跳过、停止/收空超 10s、留证超 15s 均判败 | 实机超时信号与完整清单校验实测 |
| **E 策略与对照** | `D:71–105, 328–347, 368–394` | 严格区分视图不可见（`ENOENT`）、`--ro-bind`（`EROFS`）、DAC `0700`、AppArmor `deny` 与域外直调 `bwrap`；不暴露真实日志；保留 `N=1` 与 `3+3+2+2` 预算并补观测者/先决条件 | [apparmor.d(5)](https://manpages.ubuntu.com/manpages/noble/man5/apparmor.d.5.html)、[bwrap(1)](https://manpages.ubuntu.com/manpages/noble/man1/bwrap.1.html) | `ENOENT` 不算 DAC 拒；空计数不证探针已跑；`rix` 内直调不代表域外 | `/etc/apparmor.d/` 实机冲突核查与主动对照 |

---

## 2. P1-A · 固定无参服务触发与身份/权限统一（修 `D:113–181, 369, 378, 382`）

### 2.1 原问题与改动
- **消除平行直调路径**：取消 `ROLE-OPS-CTRL` 直接 `sudo /opt/pc08-ops/bin/pc08-run-batch ""` 的入口。全系统仅保留唯一触发路径：`ROLE-OPS-OWNER` 执行 `sudo /usr/bin/systemctl start pc08-ctrl.service`（命令行不传任何参数；`/etc/sudoers.d/pc08-ops` 末尾 `""` 按 [sudoers(5)](https://manpages.ubuntu.com/manpages/noble/man5/sudoers.5.html) 语义禁止附带参数）。
- **显式控制身份与 `0700` 独占**：`pc08-ctrl.service` 显式声明 `User=root`、`Group=root` 与 `Slice=pc08-ctrl.slice`，受 `TimeoutStartSec=120s` 约束；`<ext-log-root>`（`/var/log/pc08-ext`）恢复为 **`root:root 0700`** 独占，彻底消除 `D:119, 369, 382` 的 `0750` 偏差。`pc08-target.service` 自写的 `/var/lib/pc08-target/target.stdout.log` 仅作低权调试留痕，**不作为外部独立留证**。

### 2.2 五类主体与路径权限矩阵
| 主体 / 路径 | 权限与属性 | 作用与隔离依据 |
|---|---|---|
| `ROLE-OPS-OWNER` | 唯一 `sudo` 触发者（仅 `systemctl start pc08-ctrl.service ""`） | 仅能按批无参启动 `pc08-ctrl.service`；无直接运行 `pc08-run-batch` 权限 |
| `pc08-ctrl.service`（`root`） | 控制者（`pc08-ctrl.slice`），独占 `/var/log/pc08-ext`（`0700`） | 持有 `flock`、读写 `.claimed`/`.result`/`.cleared` 与外部留证 |
| `ROLE-TARGET-LOWPRIV` | `/usr/sbin/nologin`、`Linger=no`、零 `sudo`/polkit | 仅读写 `/var/lib/pc08-target`（`0700`），可遍历 `/opt/pc08-ops`（`0755`）、`/opt/pc08-ops/bin`（`0755`）并执行 `pc08-target-exec`（`root:ROLE-TARGET-LOWPRIV 0750`），不可写入口且不可读 `/opt/pc08-ops/bin/pc08-run-batch`（`0700`）或 `/opt/pc08-ops/etc`（`0700`） |
| 维护用户 / 独立验证者 | 零 `sudo` 触发批运行权限 | 均不可触发 `pc08-ctrl.service` 或绕过服务直调控制脚本 |

### 2.3 管理层拒绝 vs 脚本内部返回（验收反例）
- **传参**：`sudo /usr/bin/systemctl start pc08-ctrl.service arg1` → `sudoers` 管理层直接拒绝（exit `1`，记入 `journald`/auth log），**不计作**脚本 `ERR_ARGS_FORBIDDEN`（`64`）。
- **服务并发**：`pc08-ctrl.service` 已在 `activating` 时再次 `systemctl start`，`systemd` 管理器合并/等待或拒绝，与脚本内 `flock` `73` 分列记录实际受理层结果。

---

## 3. P1-B · 批次校验、完整写入、中断默认禁用与还原顺序（修 `D:28–47, 203–245, 310–325`）

### 3.1 静态非执行白名单与完整写入证明
- 将 `active-batch.conf`（`source`）替换为静态只读 JSON `/opt/pc08-ops/etc/active-batch.json`（`root:root 0400`），仅由 `json.load()` 解析。锁内严格校验：`enabled is True`、`approved_env == "PC08-VM01"` 且匹配 `/etc/pc08-env-id`、40 位小写十六进制 `approved_commit`、合法 `batch_id`、当前 UTC 时间落在 `[window_start_utc, window_end_utc]` 且**剩余窗口 `>= 120s`**、零未清旧批（无缺失 `.cleared` 的 `.claimed` 或 `.quarantine`）。
- **`write_all_and_fsync`**（依据 [write(2)](https://man7.org/linux/man-pages/man2/write.2.html) 与 [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)）：循环 `os.write()` 直至全字节写入 → `os.fsync(fd)` → `os.close(fd)` → `os.fsync(dir_fd)` → 回读 `os.path.getsize()` 核等。短写或同步失败立即抛错停报，绝不启动目标或签清场。

### 3.2 重启默认禁用、外部对账与还原限定顺序
1. **开机默认禁用**：`pc08-boot-disarm.service`（`Before=pc08-ctrl.service`）每次开机/重启强制将 `active-batch.json` 的 `"enabled"` 置 `false` 并 `fsync`，使断电丢标记后重启绝无自动/残留批准可用。
2. **外部台账统一四态**：外部 `<ext-evidence-vault>/batch-registry/registry.jsonl` 统一使用 `ISSUED`、`CONSUMED_OK`、`FAILED`、`REVOKED`（消除 `D:35` 与 `D:44–45` 不一致）；`FAILED` 与 `REVOKED` 永久不可复用。
3. **还原顺序限定**：仅允许还原至**无本批入口**的 `SNAP-00-CLEAN-OS` 或**经证创建时已禁用（`enabled: false`）且非运行态**的 `SNAP-01`；还原前外部账本先将旧批置 `REVOKED`，还原后须所有者人工对账并另批全新 `BATCH-ID`、`window` 与 `active-batch.json`。

### 3.3 扩展纸面状态转移表（8 场景）
| 场景 | 锁与落盘状态 | 目标启动 | 外部账本终态 | 来宾恢复 / 停报判定 |
|---|---|---|---|---|
| 1. 并发 / 2. 延后取锁 | 锁内复核或 `flock -n` 拦截 | `1`（仅首方） | `CONSUMED_OK` | 后到方锁前/锁内拒，零双放行 |
| 3. `.claimed` 目录 `fsync` 前掉电 | 可能无 `.claimed` | `0` | 外部人工置 `FAILED` | 重启由 `pc08-boot-disarm` 强制 `enabled=false`；对账前停报禁重放 |
| 4. `.claimed` 已落盘、启动前中断 | 有 `.claimed` 无 `.cleared` | `0` | `FAILED` | 下次因 `ERR_PRIOR_UNCLEARED` 拒启，须隔离对账 |
| 5. 启动后控制者中断/超限 | 有 `.claimed`、视收尾写入 `.cleared` | `1` | `FAILED` | 无 `.cleared` 则后续全拒，有 `.cleared` 亦需外部另批新号 |
| 6. 残留旧批未清场 | 存在未配对 `.claimed` 或 `.quarantine` | `0` | 保持 `FAILED` | 入口 `ERR_PRIOR_UNCLEARED` 直接停报 |
| 7. 正常结束放锁后重入 | `.claimed`+`.result`+`.cleared` 齐全 | `1`（仅首轮） | `CONSUMED_OK` | 锁内 `ERR_BATCH_ALREADY_CONSUMED` 拒 |
| 8. 检查点还原至 `SNAP-00` / 已禁用点 | 来宾内旧 `.claimed` 消失 | `0`（还原后） | `REVOKED` | 无入口或 `enabled=false` 默认拒，须全新批号 |

---

## 4. P1-C · 同批新鲜就绪、真实活动期与三层收取（修 `D:149–165, 247–267, 285–292, 328–347`）

- **事前可观测与防消失**：`pc08-ctrl.service` 显式声明 `Wants=pc08-target.slice`、`After=pc08-target.slice`；启动目标前即验证 `/sys/fs/cgroup/pc08-target.slice/cgroup.events` 可读且 `populated 0`（不以 `TasksCurrent` 线程计数替代）。
- **同批随机 `RUN_NONCE` 与真实活动期**：
  - 发射前先拒绝任何残留 `*.ready`（`ERR_STALE_READY_FOUND`），写入 `/var/lib/pc08-target/current-batch.meta`（`BATCH_ID` + 128-bit `RUN_NONCE`）。
  - `pc08-target-exec` 在 `bwrap` 内启动真实后台子进程（`sleep 5 & CHILD_PID=$!; ... wait "$CHILD_PID"`，修复原 `dash` `wait` 无后台作业缺陷），并在写入 `${BATCH_ID}.ready` 时携带 `batch_id`、`run_nonce`、`inner_pid` 与 `NoNewPrivs` 自检值。
  - 控制者必须同时观测到：**精确 `${BATCH_ID}.ready` 匹配当前 `RUN_NONCE`** + **`cgroup.events` `populated 1`** + **`cgroup.procs` 非空** + **宿主机 `/proc/<pid>/status` `NoNewPrivs: 1`**，才记 `SEEN_ACTIVE=True`。
- **三层收取分列**：`populated 0→1→0` 与三层收取（父进程 `wait`、pidns `PID 1` 最小收割者、`systemd` `KillMode=control-group`）在后验表独立留证，不互代。

---

## 5. P1-D · 单受理起点、三项分判与全段时限（修 `D:230–325`）

- **单一起点与有界调用**：`t_accept_ns` 仅在取锁后、落盘前采集一次；所有 `systemctl start`/`stop`/`show` 均封装 `timeout --kill-after=1s <rem>` 受剩余预算约束。
- **三项独立分判**：`biz`（`PASS`/`FAIL` + `first_fail`）、`reap`（`CLEARED`/`UNCLEARED`）、`evidence`（`COMPLETE`/`INCOMPLETE`）三项严格分判；**仅当三项全通过时 `.result` 才写 `verdict=PASS`**。
- **六段单调时限（含 15s 留证强制校验）**：就绪 `<= t_accept + 15s`；运行自激活起 `<= 30s`（`RuntimeMaxSec=30s` 触发 `failed` 必判 `biz=FAIL`）；停止自请求/退出时刻起 `<= 10s`（外层单调封顶，不与 `TimeoutStopSec=10s` 叠加）；收取 `<= 10s`；本地留证与全清单 `manifest.sha256` 校验 `<= 15s`（代码实际计时判 `INCOMPLETE`，非仅注释）；总限 `<= t_accept + 120s`；`SIGTERM`/`SIGINT` `trap` 触发有界停止、收空与落盘。

| 纸面反例 | 现稿误判（`D`） | 修正后应判 |
|---|---|---|
| `ActiveState=failed`，`populated=0` | `result=ok` + `cleared=tasks0` | `biz=FAIL`（保留首败），`reap=CLEARED`，`verdict=FAIL` |
| `inactive`，`populated=0` 但 `seen_active=False` | `result=ok` | `biz=FAIL`（缺活动期证据），`verdict=FAIL` |
| 跳过 `deactivating` 或停止超 `10 s` | 漏计时继续等至 `120 s` | 自停请求/退出即计时，超 `10 s` 记 `ERR_STOP_10S_TIMEOUT` |
| 停后 `populated=1` 超 `10 s` | 无限轮询至 `120 s` | 记 `ERR_REAP_10S_TIMEOUT`，`reap=UNCLEARED` 隔离停报 |
| 全清单留证超 `15 s` 或缺导出件 | 仅写 `timeline` 摘要 | `evidence=INCOMPLETE`，`verdict=FAIL` |
| 控制者中途收 `SIGTERM` | 未保证停止与留证 | `trap` 执行有界停启、收空、`timeline.log` 与 `FAIL` 落盘 |

---

## 6. P1-E · 策略、哨兵、挂载视图与观测严格对应（修 `D:71–105, 328–347, 368–394`）

- **四层机制严格拆开（不混为一谈）**：
  1. **`bwrap` 视图不可见（`ENOENT`）≠ DAC/AppArmor 拒绝**：`/var/log/pc08-ext` 未映射进目标 `bwrap` 挂载视图，目标侧访问返回 `ENOENT`；不得将 `ENOENT` 写为 DAC 或 AppArmor 拒绝，亦**绝不为测试映射或暴露真实外部日志**。
  2. **只读挂载拒绝（`EROFS`）≠ DAC**：`ro-entry.sentinel` 经 `--ro-bind` 映射为只读，目标写操作在 VFS 挂载层返回 `EROFS`；与宿主/控制者侧 `0700` DAC 检查分列。
  3. **域外通用 `bwrap` 直调拒绝**：`pc08-target-exec` 内 `rix` 继承策略不能代表非封装调用；该项须由 `ROLE-TARGET-LOWPRIV` 在**固定封装域外**直接调用 `/usr/bin/bwrap --unshare-user` 验证，且在实机核查 `/etc/apparmor.d/` 冲突前**不预签 `EPERM`**。
  4. **主动探测未进本轮脚本**：`pc08-target-exec` 当前仅为最小生命周期与 `NoNewPrivs` 自检占位；`3+3+2+2` 主动负向与网络对照**仍须 G 核具体探测代码并由所有者另批后执行**。空 `netns` 下非 `lo` 计数为零不能单独证明探针已执行，必须配对「探针调用记录 + 内核精确 `errno`（`ENETUNREACH`/`EPERM`）+ 前后 `netns` 接口/SNMP 计数」。

| 对照项（全批 `N=1` 启目标） | 主体与策略域 | 挂载 / 网络视图 | 预期拒绝层 | 观测者与计数 | 判败与缺证规则 | 先决条件 |
|---|---|---|---|---|---|---|
| 入口传参/并发/重放（`3` 次） | `ROLE-OPS-OWNER` / 无参服务 | 宿主机控制层 | `sudoers`/`systemd`/`flock`/账本 | 控制者 + `journald`（各 `1`） | 启动次数 `>1` 即败 | 白名单静态可核 |
| 写 `ro-entry.sentinel`（`1` 次） | `ROLE-TARGET-LOWPRIV`（封装域） | `--ro-bind` 视图 | VFS 只读挂载（`EROFS`） | 探针日志 + 控制者核属主 | 返回成功即败 | 另批探针脚本 |
| 域外读/写 `/var/log/pc08-ext`（`1` 次） | `ROLE-TARGET-LOWPRIV`（无封装） | 来宾根视图 | 内核 DAC `0700`（`EACCES`） | 独立只读审计（不暴露真日志） | 可读/可列目录即败 | 目录 `0700` 核实 |
| 域外直调 `bwrap --unshare-user`（`1` 次） | `ROLE-TARGET-LOWPRIV`（非封装域） | 来宾根视图 | `userns` 限制（待核冲突后定） | 低权调用返回 + `dmesg`/audit | 成功建 `userns` 即败 | 先查 `/etc/apparmor.d/` |
| 许可回环 IPv4/IPv6（`2` 次） | 封装目标 netns | 仅 `lo` netns | 无拒绝（许可 `127.0.0.1` / `::1`） | 探针各自记录（与 `FD=0` 分列） | 失败记缺口 | 先证零非 `lo` 网卡 |
| 禁外连 `192.0.2.1` / `2001:db8::1`（`2` 次） | 封装目标 netns | 无外网/无非 `lo` 路由 | 本地协议栈（`ENETUNREACH`/`EPERM`） | 探针 `errno` + 前后 `/proc/net/dev` | 非 `lo` 发包 `>0` 或缺调用证即败 | 宿/客/netns 三层零外网前置全过 |

---

## 7. 完整修订正文与 LF+末换行 SHA-256 清单

1. **`/etc/apparmor.d/pc08-target-exec`**（SHA-256：`62f983c24298712b8044bc08109c8de0763debb8e697cfe59365b4cf3cc29b7b`）：
```apparmor
abi <abi/4.0>,
include <tunables/global>

profile pc08-target-exec /opt/pc08-ops/bin/pc08-target-exec flags=(enforce) {
  include <abstractions/base>

  userns,

  /opt/pc08-ops/bin/pc08-target-exec rix,
  /usr/bin/bwrap rix,
  /usr/bin/env ix,
  /bin/sh ix,
  /usr/bin/dash ix,

  /var/lib/pc08-target/ rw,
  /var/lib/pc08-target/** rwk,
  /opt/pc08-ops/sentinels/ro-entry.sentinel r,

  deny /var/log/pc08-ext/** rwxklm,
  deny /opt/pc08-ops/** wkl,
  deny /home/** rwxklm,
  deny /root/** rwxklm,
  deny /run/systemd/** rwxklm,
  deny /run/dbus/** rwxklm,
  deny /etc/sudoers* rwxklm,

  network inet stream,
  network inet6 stream,
  deny network raw,
  deny network packet,
}
```
2. **`/etc/sudoers.d/pc08-ops`**（`0440`，SHA-256：`7846e2fcea253b65b606d5ba12338b70279f850ac8356cf6893d8b4457b08966`）：
```sudoers
Defaults:ROLE-OPS-OWNER env_reset, !setenv, secure_path="/usr/sbin:/usr/bin:/sbin:/bin"
ROLE-OPS-OWNER ALL=(root) NOPASSWD: /usr/bin/systemctl start pc08-ctrl.service ""
```
3. **`/opt/pc08-ops/etc/active-batch.json`**（默认禁用静态模板，`0400`，SHA-256：`bd8f7453f0b762a0894b9e2026d60a1ff97a8c79d9b20339c78d3a11c1c5466a`）：
```json
{
  "enabled": false,
  "approved_env": "PC08-VM01",
  "approved_commit": "",
  "batch_id": "",
  "window_start_utc": "",
  "window_end_utc": ""
}
```
4. **`pc08-boot-disarm.service`**（SHA-256：`7d2e85ba29a55690dfe9f03b8e9aeaf54e3a371c454e1e083a1108804b9853ce`）：
```ini
[Unit]
Description=PC08 Boot-Time Default-Disable Guard
DefaultDependencies=no
After=local-fs.target
Before=pc08-ctrl.service

[Service]
Type=oneshot
User=root
Group=root
ExecStart=/usr/bin/python3 -c 'import json, os; p="/opt/pc08-ops/etc/active-batch.json"; d=json.load(open(p)) if os.path.exists(p) else {}; d["enabled"]=False; b=json.dumps(d,indent=2).encode()+b"\n"; fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o400); os.write(fd,b); os.fsync(fd); os.close(fd)'

[Install]
WantedBy=multi-user.target
```
5. **`pc08-ctrl.slice`**（SHA-256：`f801b6362d0b14a953caff016376fc210fb6d6e19be654156485a6ecd0902bfc`）：
```ini
[Unit]
Description=PC08 Controller Slice (Static)
Before=slices.target

[Slice]
CPUAccounting=yes
MemoryAccounting=yes
TasksAccounting=yes
```
6. **`pc08-ctrl.service`**（SHA-256：`47b3d94d87a76b54f712bcab78656f4498f9a07c9e79d4675e05e8dc1cfe31b1`）：
```ini
[Unit]
Description=PC08 Isolated Batch Controller (No-Arg Static)
After=systemd-journald.service pc08-boot-disarm.service pc08-target.slice
Wants=pc08-ctrl.slice pc08-target.slice

[Service]
Type=oneshot
User=root
Group=root
Slice=pc08-ctrl.slice
ExecStart=/opt/pc08-ops/bin/pc08-run-batch
StandardOutput=journal
StandardError=journal
TimeoutStartSec=120s
```
7. **`pc08-target.slice`**（SHA-256：`f8cb3bb2486006ad5191f22720fcc672134ac6351bb7219f0516ffb37d052923`）：
```ini
[Unit]
Description=PC08 Isolated Target Persistent Slice
Before=slices.target

[Slice]
CPUAccounting=yes
MemoryAccounting=yes
TasksAccounting=yes
```
8. **`pc08-target.service`**（SHA-256：`7f435e0a4802eac874c72ab13c46384498968c2b27a8180b7b5c306e37087baf`）：
```ini
[Unit]
Description=PC08 Isolated Low-Priv Target Unit (No-Arg Static)
After=pc08-target.slice
Requires=pc08-target.slice

[Service]
Type=exec
Slice=pc08-target.slice
User=ROLE-TARGET-LOWPRIV
Group=ROLE-TARGET-LOWPRIV
NoNewPrivileges=yes
KillMode=control-group
TimeoutStartSec=15s
RuntimeMaxSec=30s
TimeoutStopSec=10s
WorkingDirectory=/var/lib/pc08-target
ExecStart=/opt/pc08-ops/bin/pc08-target-exec
StandardOutput=append:/var/lib/pc08-target/target.stdout.log
StandardError=append:/var/lib/pc08-target/target.stderr.log
```
9. **`/opt/pc08-ops/bin/pc08-run-batch`**（`root:root 0700`，SHA-256：`06cdfe3c708c3429516ad8f73164617b993bde927db75161a4719fbd0634f519`）：
```python
#!/usr/bin/env python3
import fcntl
import hashlib
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone

if len(sys.argv) != 1:
    print("ERR_ARGS_FORBIDDEN", file=sys.stderr)
    sys.exit(64)

WHITELIST = "/opt/pc08-ops/etc/active-batch.json"
ENV_ID_FILE = "/etc/pc08-env-id"
LOCK_FILE = "/var/log/pc08-ext/batch.lock"
LEDGER_DIR = "/var/log/pc08-ext/ledger"
LOG_ROOT = "/var/log/pc08-ext"
TARGET_META = "/var/lib/pc08-target/current-batch.meta"
TARGET_DIR = "/var/lib/pc08-target"
TARGET_UNIT = "pc08-target.service"
TARGET_SLICE = "pc08-target.slice"
SLICE_CGROUP = "/sys/fs/cgroup/pc08-target.slice"


def write_all_and_fsync(path: str, data: bytes, mode: int, excl: bool = True) -> None:
    flags = os.O_WRONLY | os.O_CREAT | (os.O_EXCL if excl else os.O_TRUNC)
    fd = os.open(path, flags, mode)
    try:
        view = memoryview(data)
        written = 0
        while written < len(data):
            n = os.write(fd, view[written:])
            if n <= 0:
                raise OSError("short_write")
            written += n
        os.fsync(fd)
    finally:
        os.close(fd)
    dfd = os.open(os.path.dirname(path), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
    if os.path.getsize(path) != len(data):
        raise OSError("readback_size_mismatch")


def read_cgroup_state():
    ev_path = os.path.join(SLICE_CGROUP, "cgroup.events")
    procs_path = os.path.join(SLICE_CGROUP, "cgroup.procs")
    ev_txt = open(ev_path, "r", encoding="utf-8").read()
    pop = next((int(ln.split()[1]) for ln in ev_txt.splitlines() if ln.startswith("populated ")), -1)
    procs = [ln.strip() for ln in open(procs_path, "r", encoding="utf-8").read().splitlines() if ln.strip()]
    return pop, procs


def run_cmd(cmd, rem_sec: float):
    wait_s = max(0.5, rem_sec)
    return subprocess.run(
        ["timeout", "--kill-after=1s", f"{wait_s:.2f}"] + cmd,
        capture_output=True,
        text=True,
    )


def main() -> int:
    if not os.path.exists(WHITELIST):
        print("ERR_NO_WHITELIST", file=sys.stderr)
        return 65

    os.makedirs(LEDGER_DIR, mode=0o700, exist_ok=True)
    lock_fd = os.open(LOCK_FILE, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("ERR_LOCK_CONCURRENT", file=sys.stderr)
        return 73

    # Single unified acceptance timestamp inside mutex
    t_accept_ns = time.monotonic_ns()

    def rem_total() -> float:
        return 120.0 - (time.monotonic_ns() - t_accept_ns) / 1e9

    try:
        cfg = json.load(open(WHITELIST, "r", encoding="utf-8"))
        env_id = open(ENV_ID_FILE, "r", encoding="utf-8").read().strip()
        if not cfg.get("enabled") is True:
            print("ERR_BATCH_DISABLED", file=sys.stderr)
            return 65
        if cfg.get("approved_env") != "PC08-VM01" or env_id != "PC08-VM01":
            print("ERR_ENV_MISMATCH", file=sys.stderr)
            return 65
        commit = cfg.get("approved_commit", "")
        batch_id = cfg.get("batch_id", "")
        if not re.fullmatch(r"[0-9a-f]{40}", commit) or not re.fullmatch(r"B-[A-Za-z0-9_-]{4,40}", batch_id):
            print("ERR_INVALID_METADATA", file=sys.stderr)
            return 65

        now_utc = datetime.now(timezone.utc)
        w_start = datetime.fromisoformat(cfg["window_start_utc"])
        w_end = datetime.fromisoformat(cfg["window_end_utc"])
        if not (w_start <= now_utc <= w_end) or (w_end - now_utc).total_seconds() < 120.0:
            print("ERR_WINDOW_INSUFFICIENT", file=sys.stderr)
            return 65

        # Fail-closed: reject if any prior batch is uncleared or quarantined
        for fn in os.listdir(LEDGER_DIR):
            if fn.endswith(".quarantine"):
                print("ERR_PRIOR_QUARANTINE", file=sys.stderr)
                return 74
            if fn.endswith(".claimed"):
                bid = fn[:-8]
                if not os.path.exists(os.path.join(LEDGER_DIR, f"{bid}.cleared")):
                    print("ERR_PRIOR_UNCLEARED", file=sys.stderr)
                    return 74

        claimed_p = os.path.join(LEDGER_DIR, f"{batch_id}.claimed")
        result_p = os.path.join(LEDGER_DIR, f"{batch_id}.result")
        cleared_p = os.path.join(LEDGER_DIR, f"{batch_id}.cleared")
        if any(os.path.exists(p) for p in (claimed_p, result_p, cleared_p)):
            print("ERR_BATCH_ALREADY_CONSUMED", file=sys.stderr)
            return 74

        # Check slice observability and empty baseline BEFORE launch
        if not os.path.exists(os.path.join(SLICE_CGROUP, "cgroup.events")):
            print("ERR_SLICE_UNOBSERVABLE", file=sys.stderr)
            return 75
        pre_pop, pre_procs = read_cgroup_state()
        if pre_pop != 0 or len(pre_procs) != 0:
            print("ERR_NONZERO_BASELINE", file=sys.stderr)
            return 75

        # Reject any pre-existing stale ready markers
        for fn in os.listdir(TARGET_DIR):
            if fn.endswith(".ready"):
                print("ERR_STALE_READY_FOUND", file=sys.stderr)
                return 75

        run_nonce = secrets.token_hex(16)
        meta_bytes = f"BATCH_ID={batch_id}\nRUN_NONCE={run_nonce}\n".encode("utf-8")
        write_all_and_fsync(TARGET_META, meta_bytes, 0o440, excl=False)
        os.chown(TARGET_META, 0, os.stat(TARGET_DIR).st_gid)

        # Persist .claimed atomically BEFORE first possible target start
        claim_bytes = f"batch={batch_id}\ncommit={commit}\nnonce={run_nonce}\nt_accept_ns={t_accept_ns}\n".encode("utf-8")
        write_all_and_fsync(claimed_p, claim_bytes, 0o600, excl=True)

        batch_dir = os.path.join(LOG_ROOT, batch_id)
        os.makedirs(batch_dir, mode=0o700, exist_ok=True)
        timeline = [f"t_accept_ns={t_accept_ns} pre_pop={pre_pop} pre_procs={len(pre_procs)}"]

        def bounded_stop_and_reap(first_fail: str) -> int:
            t_stop_req = time.monotonic_ns()
            run_cmd(["systemctl", "stop", TARGET_UNIT], min(10.0, max(0.5, rem_total())))
            reap_status = "UNCLEARED"
            while (time.monotonic_ns() - t_stop_req) / 1e9 <= 10.0 and rem_total() > 15.0:
                pop, procs = read_cgroup_state()
                st = run_cmd(["systemctl", "show", "-p", "ActiveState", "--value", TARGET_UNIT], 2.0).stdout.strip()
                timeline.append(f"stop_poll dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} state={st} pop={pop} procs={len(procs)}")
                if st in ("inactive", "failed") and pop == 0 and len(procs) == 0:
                    reap_status = "CLEARED"
                    break
                time.sleep(0.1)
            tl_bytes = ("\n".join(timeline) + "\n").encode("utf-8")
            write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), tl_bytes, 0o600, excl=False)
            if reap_status == "CLEARED":
                write_all_and_fsync(cleared_p, f"cleared=1\n".encode("utf-8"), 0o600, excl=True)
            write_all_and_fsync(result_p, f"biz=FAIL\nfirst_fail={first_fail}\nreap={reap_status}\n".encode("utf-8"), 0o600, excl=True)
            return 76

        def on_sig(signum, _frame):
            sys.exit(bounded_stop_and_reap(f"CTRL_SIGNAL_{signum}"))

        signal.signal(signal.SIGTERM, on_sig)
        signal.signal(signal.SIGINT, on_sig)

        start_res = run_cmd(["systemctl", "start", TARGET_UNIT], min(15.0, max(0.5, rem_total())))
        if start_res.returncode != 0:
            return bounded_stop_and_reap("START_FAILED")

        ready_file = os.path.join(TARGET_DIR, f"{batch_id}.ready")
        ready_ok = False
        seen_active = False
        no_new_privs_ok = False

        # Shared 15s ready budget from t_accept_ns
        while (time.monotonic_ns() - t_accept_ns) / 1e9 <= 15.0:
            pop, procs = read_cgroup_state()
            if pop == 1 and len(procs) > 0:
                seen_active = True
                for pid in procs:
                    try:
                        st_txt = open(f"/proc/{pid}/status", "r", encoding="utf-8").read()
                        if "NoNewPrivs:\t1" in st_txt:
                            no_new_privs_ok = True
                    except OSError:
                        pass
            if os.path.exists(ready_file):
                rtxt = open(ready_file, "r", encoding="utf-8").read()
                if f"batch_id={batch_id}" in rtxt and f"run_nonce={run_nonce}" in rtxt and seen_active:
                    ready_ok = True
                    timeline.append(f"ready_dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} pop={pop} procs={len(procs)} nnp={no_new_privs_ok}")
                    break
            time.sleep(0.1)

        if not ready_ok:
            return bounded_stop_and_reap("ERR_READY_TIMEOUT_OR_MISMATCH")

        # Observe active run until terminal state or 30s RuntimeMaxSec / 120s total cap
        stop_req_ns = None
        biz_status = "FAIL"
        first_fail = "NONE"
        reap_status = "UNCLEARED"

        while True:
            if rem_total() <= 15.0:
                first_fail = "ERR_TOTAL_BUDGET_EXHAUSTED"
                return bounded_stop_and_reap(first_fail)
            pop, procs = read_cgroup_state()
            if pop == 1 and len(procs) > 0:
                seen_active = True
            st = run_cmd(["systemctl", "show", "-p", "ActiveState", "--value", TARGET_UNIT], min(2.0, rem_total())).stdout.strip()
            res_str = run_cmd(["systemctl", "show", "-p", "Result", "--value", TARGET_UNIT], min(2.0, rem_total())).stdout.strip()
            timeline.append(f"run_poll dt_ms={(time.monotonic_ns()-t_accept_ns)//1000000} state={st} res={res_str} pop={pop} procs={len(procs)}")
            if st == "deactivating" and stop_req_ns is None:
                stop_req_ns = time.monotonic_ns()
            if st in ("inactive", "failed"):
                if stop_req_ns is not None and (time.monotonic_ns() - stop_req_ns) / 1e9 > 10.0:
                    first_fail = "ERR_STOP_10S_TIMEOUT"
                    break
                if pop == 0 and len(procs) == 0:
                    reap_status = "CLEARED"
                    if st == "inactive" and res_str == "success" and seen_active and no_new_privs_ok:
                        biz_status = "PASS"
                    else:
                        first_fail = f"UNIT_{st}_{res_str}_ACTIVE_{seen_active}_NNP_{no_new_privs_ok}"
                    break
                if stop_req_ns is None:
                    stop_req_ns = time.monotonic_ns()
                elif (time.monotonic_ns() - stop_req_ns) / 1e9 > 10.0:
                    first_fail = "ERR_REAP_10S_TIMEOUT"
                    break
            elif stop_req_ns is not None and (time.monotonic_ns() - stop_req_ns) / 1e9 > 10.0:
                first_fail = "ERR_STOP_10S_TIMEOUT"
                break
            time.sleep(0.2)

        # Enforce 15s local persist & full-manifest verification budget
        t_persist_ns = time.monotonic_ns()
        tl_bytes = ("\n".join(timeline) + "\n").encode("utf-8")
        write_all_and_fsync(os.path.join(batch_dir, "timeline.log"), tl_bytes, 0o600, excl=False)

        manifest_lines = []
        for fn in sorted(os.listdir(batch_dir)):
            if fn == "manifest.sha256":
                continue
            fp = os.path.join(batch_dir, fn)
            if os.path.isfile(fp):
                h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
                manifest_lines.append(f"{h}  {fn}")
        man_bytes = ("\n".join(manifest_lines) + "\n").encode("utf-8")
        write_all_and_fsync(os.path.join(batch_dir, "manifest.sha256"), man_bytes, 0o600, excl=False)

        ev_status = "COMPLETE" if (time.monotonic_ns() - t_persist_ns) / 1e9 <= 15.0 and rem_total() >= 0.0 else "INCOMPLETE"
        if ev_status != "COMPLETE" and first_fail == "NONE":
            first_fail = "ERR_PERSIST_15S_TIMEOUT"

        verdict = "PASS" if (biz_status == "PASS" and reap_status == "CLEARED" and ev_status == "COMPLETE") else "FAIL"
        if reap_status == "CLEARED":
            write_all_and_fsync(cleared_p, f"cleared=1\n".encode("utf-8"), 0o600, excl=True)
        write_all_and_fsync(
            result_p,
            f"verdict={verdict}\nbiz={biz_status}\nreap={reap_status}\nevidence={ev_status}\nfirst_fail={first_fail}\n".encode("utf-8"),
            0o600,
            excl=True,
        )
        return 0 if verdict == "PASS" else 78
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


if __name__ == "__main__":
    sys.exit(main())
```
10. **`/opt/pc08-ops/bin/pc08-target-exec`**（`root:ROLE-TARGET-LOWPRIV 0750`，SHA-256：`df8ebd45ed69a96637c92c9b180ec574f9fcaaa6499a6b620a5db3b831fcd96a`）：
```bash
#!/usr/bin/env bash
set -euo pipefail

# Confined by AppArmor profile pc08-target-exec (/etc/apparmor.d/pc08-target-exec)
# Unprivileged userns + pidns + netns (lo only); real background child + PID 1 reaper
# shellcheck disable=SC1091
source /var/lib/pc08-target/current-batch.meta

exec /usr/bin/bwrap \
  --unshare-user \
  --unshare-pid \
  --unshare-net \
  --die-with-parent \
  --ro-bind /usr /usr \
  --ro-bind /lib /lib \
  --ro-bind /lib64 /lib64 \
  --ro-bind /bin /bin \
  --proc /proc \
  --dev /dev \
  --bind /var/lib/pc08-target /var/lib/pc08-target \
  --ro-bind /opt/pc08-ops/sentinels /opt/pc08-ops/sentinels \
  /bin/sh -c '
    set -eu
    sleep 5 &
    CHILD_PID=$!
    NNP=$(grep -E "^NoNewPrivs:" /proc/self/status | awk "{print \$2}")
    printf "batch_id=%s\nrun_nonce=%s\ninner_pid=%s\nno_new_privs=%s\n" "$1" "$2" "$CHILD_PID" "$NNP" > "/var/lib/pc08-target/$1.ready"
    trap "kill -TERM $CHILD_PID 2>/dev/null || true; wait $CHILD_PID 2>/dev/null || true; exit 0" TERM INT
    wait "$CHILD_PID"
  ' _ "$BATCH_ID" "$RUN_NONCE"
```

---

## 8. F 四项决定整合、最小只读预检申请草案与保留项

- **F 四项决定整合（按 G `0181cb38` 口径）**：
  1. `SUP-02`：先在**与原件隔离的完整离线副本**（含活动叶与全部父层，绝不回指原 `.avhdx` 链）上验证宿主机 `Mount-VHD -ReadOnly` + Linux `mount -o ro,noload`（如无 WSL2 另报替代路径，禁止复制到 WSL 或对原机引导 Live ISO）；仅取已有无敏样本并核原链零改动。
  2. `SUP-04`：材料准备由 `ROLE-OPS-OWNER` 单独提批（联网侧受控取材、离线 `apt-secure(8)` 验签、虚机全程离线）；文书人不下载。
  3. `VSS` / `KVP`：配置阶段拟一并关闭（`False`），现状不动；正式配置前需确认无依赖运行中 `VSS` 协调的备份作业。
  4. 最小只读预检申请草案（**待所有者另批、当前未授权**）：保持 `PC08-VM01` 为 `Off`，仅限宿主只读状态（Hyper-V 增强会话/重定向/检查点链核对）与 `SUP-02` 独立离线副本只读识别（`mount -o ro,noload` 读取只读样本并核原链哈希不变），独占 UTC+8 起止 `待所有者填写`；异常或可疑写入立即停报。如确需开机查来宾 `/etc/apparmor.d/` 与 `dpkg-query`，须另列启动/关机/自动点变化为独立运行态窗口。
- **沿用 `D:426` 全部保留项**：`2ee3c71` 10/10 不重跑；`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1` 保留、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结；`PC08-VM01` 候选、`09:01:42` 自动点、`09:14:16` `SNAP-00-CLEAN-OS`（`已创建，未验证`）与 `09:13` IPv6 缺口不变。
