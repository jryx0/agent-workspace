# PC-19a 第五轮裁定接收详证

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w` ｜ 2026-12-10 20:05 UTC+8 ｜ MiniMax-M4
- 主摘要：`handoff/2026-12-10-pCryoxy-PC19a第五轮裁定接收-zhn-tbxg2iah-win.md`
- 基座 `48ed4d0`；分支 `agent/workbuddy/pc19a` @ `99f759d`；本轮**零代码改动**

## 1. D1–D12 逐项裁定与我方原推荐对照

| 项 | 我方原推荐 | 裁定 | 性质 |
|---|---|---|---|
| D1 | 随发行包只读 JSON（path/size/sha256/abi_version），daemon 只读不签发不联网 | 同意，**补齐信任来源**：路径限于发行包内，**清单与桥产物须位于服务账户不可写的位置**；daemon 只读、离线校验；对外发布签名要求另审 | 收紧 |
| D2 | 启动日志一行 `bridge loaded: sha256=… abi=v2` 落 `<root>/logs/` | 同意，**仅在摘要、装载、ABI 版本校验均成功后**写一条结构化启动日志；用摘要与 ABI 版本关联发行清单，**避免记录票据、配置正文或凭据**；桥装载成功与转发就绪**分别留证** | 收紧 |
| **D3** | ① 桥侧接受 JSON（改 `native/xray-bridge/**`） | **改为**：优先评估**桥侧显式 JSON 转换入口，保留现有 ABI v2 的 protobuf 入参语义**；桥所有者先确认可复用的 Xray 配置解析器、限制校验和错误出口；若需新增 ABI 符号或改变公开接口，**另走契约审批**；**现阶段可以取证和定接口，先不改 `native/xray-bridge/**`** | 方向调整＋解锁取证 |
| **D4** | ② 宿主调整 `sync_connection_relay` 顺序：启桥 → inner 可连通 → 再 `relay.sync()` | **改为**：先准备映射，再启桥、探测、绑定。**单纯把 `relay.sync()` 移到启动之后仍缺启动前的 inner 端口**；宿主先评估复用 `rewrite_inbounds()`，在不绑定外部端口时准备映射，并让**桥启动配置、探测和最终监听使用同一份映射**；现有接口无法支撑再申请宿主内部的准备入口 | 方向调整（原方案有漏洞） |
| D5 | Linux 首版强制 `allow_lan=false`＋`lan_port_enabled=false`，入口拒绝非回环（`InvalidInput`） | 同意，Linux 服务首版在入口拒绝 `allow_lan=true`、`lan_port_enabled=true` 或其他非回环配置，返回 `InvalidInput`；**启动和设置变更都执行同一校验** | 收紧 |
| **D6** | daemon 主动探测 `127.0.0.1:<inner>`，不信桥 `status` | **改为**：**`PHASE_READY` 和主动探测同时通过**；对每个启用的 inner 回环端口做有界探测，任一失败都不开放外部监听；完整 SOCKS5 握手和 HTTP CONNECT 转发仍在验收时验证 | 二选一 → 两者皆需 |
| D7 | 沿用发行包 geo 目录，SHA-256 写入 D1 清单，daemon 校验后传桥 | 同意，**复用现有 geo-lock**；启动基线使用发行包内既有锁定的 Geo 资产；daemon 校验后再交桥，发行清单可引用该锁定记录；**保持一套摘要权威来源** | 收紧 |
| **D8** | 采纳 §5 表（0–9）；9 `SecretUnavailable` 归不重试 | **改为**：0–9 用于 Linux systemd 入口，9 不重试；**1 的未分类内部错误默认停手**，只有能明确判为瞬态的桥或核心不可用才用 6；Windows 原退出行为保持兼容，共用入口与 PC-10 一次确认 | 方向反转（1 由有限重试改停手） |
| **D9** | `RestartPreventExitStatus=2 3 4 5 7 8` | **改为 `1 2 3 4 5 7 8 9`**；保留 `Restart=on-failure`、`KillMode=mixed`、`TimeoutStopSec=20s`；验收分别看 6 的有限重试、非重试退出码的停手、进程异常终止后的恢复；正常 SIGTERM 须走完逆序清理 | 随 D8 连带 |
| D10 | `StartLimitIntervalSec=60s`＋`StartLimitBurst=5` | 同意 60s/5 作为**首轮点验值**；**`StartLimitBurst` 计算窗口内启动次数，含首次启动**；须实测达到阈值后停止拉起并保留现场，人工处理后再恢复 | 补验收要求 |
| D11 | §8 八条全保留 | 同意，**第 7 项明确验证 Windows 前台与现有脚本的退出码兼容性** | 补充 |
| D12 | 宿主做 `runtime-host/**`、共用入口、`native/xray-bridge/**`；PC-19a 做 `services/linux/**` 与 Linux 装配 | 同意；**Linux 装配中涉及共用文件的部分，须列出具体文件、函数和执行者再批** | 收紧 |

其余裁定：目标机资料由负责人一次回填八项，登录路径只需说明接入方式及是否经跳板，首选可回滚、运行 systemd 的隔离 Linux 测试机；下一份送审应把 D3/D4 的调用链、逐文件白名单、D8–D10 的退出与重试矩阵**合在一起**；目标机回填后再单独审批账户、权限和 unit 操作；PC-19a 继续 doing，本单不授权实施、删除、合入或结卡。

## 2. D3 取证（只读）

### 2.1 可复用解析器确认存在

本地 Go module cache 存在与桥 `go.mod` 完全一致的版本：
`C:\Users\Zhn_X\go\pkg\mod\github.com\xtls\xray-core@v0.0.0-20261109052709-676eaf66f8f0`
（`native/xray-bridge/go.mod:8` 声明 `github.com/xtls/xray-core v0.0.0-20261109052709-676eaf66f8f0`）

`infra/conf/serial/loader.go`：

| 行 | 符号 | 产出 | 说明 |
|---|---|---|---|
| `:48` | `DecodeJSONConfig(io.Reader) (*conf.Config, error)` | `*conf.Config` | **宽松**：经 `json_reader.Reader` 接受 JSON5/JSONC 注释，用 `TeeReader` 逐字节剥离；注释标明「Used for local files and stdin where the config is human-edited」 |
| `:80` | `DecodeJSONConfigStrict(io.Reader) (*conf.Config, error)` | `*conf.Config` | **严格**：标准 RFC 8259，无注释剥离；注释标明「Used for remote sources … where the payload is produced by automated systems」 |
| `:92` | `LoadJSONConfig(io.Reader) (*core.Config, error)` | **`*core.Config`** | 内部调 `DecodeJSONConfig`（宽松）→ `jsonConfig.Build()` |

`infra/conf/xray.go:598` `func (c *Config) Build() (*core.Config, error)`。

**结论**：产出类型 `*core.Config` 正是桥 `create_start` 所需（`native/xray-bridge/abi/cmd/runtime_v2_linux_amd64.go:481` `proto.Unmarshal(configBytes, new(core.Config))`）。裁定点名的「可复用的 Xray 配置解析器」**存在**。

### 2.2 四个约束

1. **应选 Strict 而非 `LoadJSONConfig`**：`LoadJSONConfig` 走宽松版，接受注释且有逐字节剥离＋TeeReader 开销；daemon 产出为程序生成 JSON，应走 `DecodeJSONConfigStrict` ＋ `.Build()`。此为接口设计建议，须桥所有者确认。
2. **两个新依赖本地缺失**：`infra/conf/serial` 的 import 含 `github.com/ghodss/yaml`、`github.com/pelletier/go-toml`。`native/xray-bridge/go.sum:73-74` 有 `ghodss/yaml v1.0.1-0.20220118164431-d8423dcdf344` 的 h1 哈希、`:173-174` 有 `pelletier/go-toml v1.9.5` 的 h1 哈希，但 **`go.mod` 未列二者**，且本地 module cache 无 `github.com/ghodss`、`github.com/pelletier` 目录 → 离线构建需先补依赖。
3. **cache 内为未打补丁版本**：桥 `go.mod` 注释「Build with a session-local modfile replacing Xray with the fixed source after replaying upstream-patches; the unpatched module lacks the view APIs」，该 session-local modfile 与 patches **不在仓内**（`native/xray-bridge/` 下仅 `go.mod`，无 `.mod`/`.patch`/`upstream-patches`）。`infra/conf/serial` 是否受补丁影响，待桥所有者确认。
4. **桥当前未 import `infra/conf`**：全仓 `grep -rn "infra/conf" native/xray-bridge --include=*.go` 无命中。引入会把 `infra/conf` 整个协议配置树（api/blackhole/dns/freedom/http/hysteria/loopback/…）拉进 `.so`，须评估是否触碰 `MAX_BRIDGE_BYTES`（128 MiB，`linux_runtime.rs` 大小校验）。

### 2.3 待澄清的接口形态

裁定要求「保留现有 ABI v2 的 protobuf 入参语义」。若 ABI 入参仍是 protobuf，JSON 转换只能落在**新增显式符号**上（独立转换入口产出 protobuf，再喂现有 `create_start`），与「改桥直接吃 JSON」是两种不同形态。下一份送审须并列画出，请桥所有者确认走哪条；若新增 ABI 符号则另走契约审批。

## 3. D4 取证（只读）

### 3.1 `rewrite_inbounds()` 确实不绑监听

`crates/runtime-host/src/relay.rs:989-1007`：

```rust
pub fn rewrite_inbounds(
    &self,
    inbounds: &mut [plugin_xray::config::InboundSpec],
) -> Result<(), plugin_sdk::public_dto::ErrorCode> {
    let avoid = inbounds.iter().filter_map(|i| i.port).collect::<Vec<_>>();
    for inbound in inbounds.iter_mut() {
        if !inbound.tag.starts_with("user-") { continue; }
        let Some(external) = inbound.port else { continue; };
        inbound.listen = Ipv4Addr::LOCALHOST.into();
        inbound.port = Some(
            self.inner_port(external, &avoid)
                .ok_or(plugin_sdk::public_dto::ErrorCode::CoreUnavailable)?,
        );
    }
    Ok(())
}
```

全程无 `bind_listener` —— 只改 spec 的 `listen`/`port`，**满足裁定「在不绑定外部端口时准备映射」**。改写后的 `InboundSpec` 切片即携带 inner 端口，可作为「同一份映射」供桥启动配置、探测、最终监听三处共用。

### 3.2 `inner_port()` 缓存保证映射不漂移

`relay.rs:967-986`：

```rust
fn inner_port(&self, external: u16, avoid: &[u16]) -> Option<u16> {
    let mut ports = self.inner_ports.lock()...;
    if let Some(port) = ports.get(&external) { return Some(*port); }
    for _ in 0..32 {
        let port = std::net::TcpListener::bind((Ipv4Addr::LOCALHOST, 0))
            .and_then(|l| l.local_addr()).ok()?.port();
        if !avoid.contains(&port) && !ports.values().any(|used| *used == port) {
            ports.insert(external, port);
            return Some(port);
        }
    }
    None
}
```

同 `external` 重复调用命中 `inner_ports` 缓存返回同一端口 → 后续 `relay.sync()`（`relay.rs:1034-1113`）再次调用不会漂移，「同一份映射」成立。分配用 `TcpListener::bind(127.0.0.1:0)` 取端口后立即释放（`local_addr().port()` 后 listener 析构），故**不构成对 inner 端口的占用**。

### 3.3 卡点

1. `inner_port` 为**私有方法**（无 `pub`），外部无法直接调用；只能经 `rewrite_inbounds()` 间接触达。
2. `rewrite_inbounds()` 签名需 `plugin_xray::config::InboundSpec` → 需要 `daemon-server → plugin-xray` 依赖，**与 R1 的 F2 同一障碍**（第三轮已裁定 F1/F2 暂不批准）。若走此路须重新申请。
3. 失败返回 `CoreUnavailable`，与 D8 中「6＝明确瞬态的桥/核心不可用」可对应，但须确认「32 次端口分配全失败」是否真属瞬态。

## 4. 目标机实测（本机 WSL，人类指定）

探针脚本：`.workbuddy/tmp/wsl-target-probe.sh`，经 `MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' wsl -d Ubuntu-24.04 -- bash /mnt/c/...` 执行。

| # | 字段 | 实测值 |
|---|---|---|
| 1 | 主机名 / 资产标识 | `Zhn-TBXG2IAH`；`WSL_DISTRO_NAME=Ubuntu-24.04`；`WSL_INTEROP` 已设 |
| 2 | 形态 | WSL2；`uname -a` = `Linux Zhn-TBXG2IAH 6.18.33.2-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Thu Jun 18 21:54:43 UTC 2026 x86_64`；`systemd-detect-virt` = `wsl` |
| 3 | 回滚方式及验证 | 载体 `C:\Users\Zhn_X\AppData\Local\wsl\{fbbef953-c7ed-4728-996a-67051212e08a}\ext4.vhdx`，25,308,430,336 B；可用 `wsl --export` / `--import`。**尚未验证** |
| 4 | 发行版与内核 | `PRETTY_NAME=Ubuntu 24.04.4 LTS`，`VERSION_ID=24.04`；内核 `6.18.33.2-microsoft-standard-WSL2` |
| 5 | systemd 版本 | `systemd 255 (255.4-1ubuntu8.18)`，`+PAM +AUDIT +SELINUX +APPARMOR +IMA +SMACK +SECCOMP … default-hierarchy=unified`；`PID1=systemd`；`systemctl is-system-running` = `running`；`stat -fc %T /sys/fs/cgroup` = `cgroup2fs`（cgroup v2） |
| 6 | 桌面状态 | `DISPLAY=:0`、`WAYLAND_DISPLAY=wayland-0` **均已设置**（疑 WSLg 注入）；`XDG_SESSION_TYPE` 未设；`/usr/bin` 下仅 `byobu-select-session`／`dbus-run-session`／`session-migration`，无桌面会话管理器 |
| 7 | 现有使用人与服务 | `who`：`zhn_x pts/1 2026-12-10 20:01`；`id` = `uid=1000(zhn_x) gid=1000(zhn_x) groups=1000,4(adm),24(cdrom),27(sudo),30(dip),46(plugdev),100(users)`；运行中 14 个 unit：`cron`／`dbus`／`getty@tty1`／`rsyslog`／`snapd`／`systemd-journald`／`systemd-logind`／`systemd-resolved`／`systemd-timedated`／`systemd-timesyncd`／`systemd-udevd`／`unattended-upgrades`／`user@1000`／`wsl-pro`；enabled unit 共 30 个 |
| 8 | 登录路径 | 本机 Windows 侧 `wsl.exe -d Ubuntu-24.04` 直接进入，**无需跳板**；`sudo -n true` → `a password is required`（**非交互不可用**） |

其他实测：根文件系统 `/dev/sdd` 1007G，已用 23G，可用 934G；`/var/lib` 为 `drwxr-xr-x root root`；**目标机干净** —— `/var/lib/pcryoxy`、`/etc/systemd/system/pcryoxy-daemon.service` 均不存在，`id pcryoxy` 报 `no such user`。§1.6 登记表可从空开始。

### 4.1 三项须先解决

1. **`sudo` 需密码**：建账户（`systemd-sysusers`）、建数据根（`systemd-tmpfiles`）、装 unit 均需 root，当前会话无法非交互提权 → 需人类提供密码或代跑。
2. **WSL 非原生 Linux**：内核为 `microsoft-standard-WSL2`。点验项中 `MemoryDenyWriteExecute=yes` 下 `dlopen` 桥 `.so`、`RestrictNamespaces`、`KillMode=mixed` ＋ cgroup 逆序停机等加固项，在 WSL 通过**不能等价外推**到原生 Linux；结论须标注「WSL 实测，迁移到原生 Linux 需重测」。
3. **桌面状态与「无桌面」不符**：`DISPLAY`／`WAYLAND_DISPLAY` 已设置，须确认是 WSLg 默认注入（实际无桌面环境）还是真装了 GUI。

### 4.2 另需确认

- 现有 14 个运行中 unit、30 个 enabled unit、`zhn_x` 登录中；点验会写 `/etc/systemd/system/`、`/usr/local/`、`/var/lib/`，须确认不影响现有环境。
- 回滚方式**尚未验证**：`wsl --export` 导出 25.3 GB 需时间与空间（可用 934G，充足），但导出/导入必须实测一次成功才算「已验证的回滚方式」。

## 5. 边界

本轮零代码改动：`crates/**`、`Cargo.toml`/`Cargo.lock`、`services/linux/**`、公开契约均未改；未改 `env/` 脚本；项目 main 仍 `48ed4d0`；PC-19a 保持 doing；R2 未实施；E1/E2/E4/E5 待目标机三项风险解除后另行审批。
