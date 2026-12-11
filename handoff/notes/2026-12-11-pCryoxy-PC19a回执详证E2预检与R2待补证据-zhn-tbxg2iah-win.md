---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
---

# PC-19a 回执详证：E2 预检实测值与 R2 待补证据

> 配套 `handoff/2026-12-11-pCryoxy-PC19a回执E2阻塞与R2双职责签认-zhn-tbxg2iah-win.md`。
> 项目分支完整文档：`docs/PC19a-E2阶段一预检记录.md`、`docs/PC19a-R2白名单签认与落点2接口会签清单.md`。

## 1. E2 预检实测值（只读，2026-12-11 21:41 UTC+8）

目标机 `ubuntu-24045-server`，按 MAC `00-15-5D-28-8A-0C` 定位。

### 1.1 身份与地址

| 项 | 实测 |
|---|---|
| 地址 | **`172.26.46.79/20`**（上次 `172.31.170.191`，**网段已变**） |
| 主机密钥 | 固定值 `AAAAC3Nza…Atn8EWk19X` 校验通过 |
| hostname | `ubuntu-24045-server` |
| eth0 MAC | `00:15:5d:28:8a:0c` |
| 系统 | Ubuntu 24.04.5 LTS / `6.8.0-155-generic` / systemd `255 (255.4-1ubuntu8.18)` |
| 客户机时间 | `2026-12-11 13:41:25 UTC` |
| `uptime -s` | `2026-12-11 12:43:38 UTC` = **20:43:38 UTC+8** |

旧地址 `172.31.170.191` 仍能 `ping`，但 SSH 报 `Remote side unexpectedly closed network connection` —— 判为陈旧项。

**重启判定**：`uptime -s` 晚于 E1/E4 执行（17:47 UTC+8），但 E1/E4 对象全部存活 → **普通重启，非恢复到 `clean-baseline`**（若恢复到 15:11:52 的检查点，账户、数据根、预置文件会全部消失）。

### 1.2 E1 账户

```
pcryoxy:x:988:988:pCryoxy local daemon:/var/lib/pcryoxy:/usr/sbin/nologin
pcryoxy:x:988:
uid=988(pcryoxy) gid=988(pcryoxy) groups=988(pcryoxy)
```

### 1.3 E4 数据根

```
pcryoxy:pcryoxy 700 /var/lib/pcryoxy
drwxr-xr-x root    root    /
drwxr-xr-x root    root    var
drwxr-xr-x root    root    lib
drwx------ pcryoxy pcryoxy pcryoxy
zhn-vu: ls: cannot open directory '/var/lib/pcryoxy': Permission denied
find /var/lib/pcryoxy -mindepth 1 | wc -l  →  0
```

### 1.4 预置文件 SHA-256（与 `7de7397` 记录一致）

| 文件 | SHA-256 |
|---|---|
| `pcryoxy.sysusers` | `db536c14ed3e3a67c6495c2d980c37681016affe92befd103213e550528f5b50` |
| `pcryoxy.tmpfiles` | `3bd25b2051bac1764e25fd98dc32ccd1bd7cc11166e25117a37dfd3d3443399d` |
| `services/linux/README.md` | `f3e6857f55711c952c52f8a34212a7f6bef6bcdc715a2f6859ba18138fbac1cd` |

权限均 `root:root 0644`，时间戳 `Dec 11 09:47`（客户机 UTC）= 17:47 UTC+8，与 E1 执行时刻吻合。

### 1.5 unit / 服务 / 端口 / 环境

| 项 | 实测 |
|---|---|
| pcryoxy unit | 无 |
| `systemctl is-active pcryoxy-daemon` | `inactive` |
| `/usr/local/lib/pcryoxy/pcryoxy-daemon` | 不存在 |
| `command -v cargo` | 无（符合预期） |
| `9300–9399` 监听 | **无** |
| `10808`／`10810`／`10811` | 均未占用 |
| 全部监听 | `tcp 22`、`tcp/udp 127.0.0.53:53`、`udp 127.0.0.54:53`、`udp 172.26.46.79:68` |
| 运行中服务 | 18 个 |
| 已装包 | **698**（与 E1/E4 时一致，重启未引入新包） |

## 2. 产物核查

| 核查点 | 结果 |
|---|---|
| 任务分支本地 | `7de7397` |
| 任务分支远端 | `7de7397`（无新提交） |
| 工作区 | 干净 |
| `~/source` 下 daemon 产物 | 仅 `pCryoxy/target/{debug,release}/pcryoxy-daemon.exe`（**Windows**）与 `pcryoxy-daemon.d` |
| Linux amd64 二进制 | **无** |

## 3. Copilot 待补证据（三组）

### 组 1 · `PreparedInnerBindings`

- 映射来源：生产中由谁调用 `prepare_inner_bindings`，`settings` 与 `config_revision` 从何而来；
- 版本：`relay_id`／`start_generation`／`ticket`／`config_revision` 的产生与推进时机；
- 票据失效条件：除代码已可证的四类（另一个 mapping 已 prepare／relay 停止／不同 relay 或 start generation 铸造／`config_revision` 过期）外，**是否还有调用方侧的失效路径**。

### 组 2 · `BridgeGate`

- 生产实现方：`LinuxBridgeGate` 由谁构造，`config_builder` 由谁提供，`geo` 与 `allowed_uid` 从何而来；
- 实际调用入口：`arm_gated` 的生产调用点（文件、函数、触发时机）；
- **失败时谁关闭候选桥**：`BridgeStart` 失败后旧桥已关、新桥未起，谁负责把监听与桥一起收敛到一致状态。

### 组 3 · 错误类型对应关系

- `PrepareError` ／ `BindError` ／ `rollback_complete()` ／ `ArmRecovery` 四者完整对应表；
- `rollback_complete()` 为 `true`（`Superseded`／`BindFailed`）时**是否已包含桥层状态**；
- `ArmRecovery::RetrySafe` 的前置条件**是否需补「桥仍健康」**。

> **硬约束**：监听恢复完整不能单独推出旧桥健康或 `RetrySafe`。

## 4. 本方边界行为

- 本轮虚机侧**只读**：未安装二进制、未安装 unit、未启停服务、未创建检查点、未创建／修改／删除任何对象。
- 未触碰 `crates/**`（R2 由 Copilot 单独写任务分支）；本轮项目侧只改 `docs/` 两份文档。
- 未代 Copilot 实施、未代桥／ABI 所有者签认。
- 未改 `global/` 规范正文（R4）；未碰他人未提交改动、未代提交、未强 rebase（R5）；密码未写入任何文件、日志或记忆（R1）。
- E5 继续待验；任务分支暂不镜像 GitHub；PC-19a 仍 doing，本轮不合入、不结卡。
