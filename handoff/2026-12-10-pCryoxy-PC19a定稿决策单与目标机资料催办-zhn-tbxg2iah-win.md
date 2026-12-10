# PC-19a 定稿决策单与目标机资料催办

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w` ｜ 2026-12-10 19:55 UTC+8 ｜ MiniMax-M4
- 分支 `agent/workbuddy/pc19a` @ `99f759d`（基座 `48ed4d0`）｜ PC-19a **doing**；R2 未实施；E1/E2/E4/E5 暂停；未合入未结卡
- 依据：`docs/PC19a-R2调用链与逐文件申请.md`、`docs/PC19a-原生Linux点验与恢复清单.md`

> 本单不是实施授权、不是白名单。交付已完结，卡在两处外部输入。
> 各项只需回 **「同意」** 或 **「D<n> 改为 X」**；未回复前一律不动。

## 一、请宿主所有者定稿（12 项）

| # | 决策项 | 我方推荐 | 理由 | 备选 |
|---|---|---|---|---|
| D1 | 发行清单来源与格式 | 随发行包只读 JSON（path/size/sha256/abi_version），daemon 只读不签发不联网 | 期望值由调用方传入（`linux_runtime.rs:286-315`） | 签名清单 |
| D2 | 首次装载证明 | 启动日志一行 `bridge loaded: sha256=… abi=v2` 落 `<root>/logs/` | 不进对账集合，少 `RepairRequired` 面 | 独立证明文件 |
| **D3** | **`config_proto` 产出（缺口 4.1，决定性）** | **① 桥侧接受 JSON**（改 `native/xray-bridge/**`）*待取证确认改动面* | 桥已依赖 xray-core；③与 D4 冲突（inner 端口运行时分配）；②须替换 Windows 私有管道（`supervisor.rs:269-350`）并引入 xray protobuf | ②/③/④ |
| D4 | inner 与外部监听解耦（4.2） | ② 宿主调整 `sync_connection_relay` 顺序：启桥 → inner 可连通 → 再 `relay.sync()` | 不新增公开 API，同 R1 的 F1/F2 原则 | ① 新增「只分配不绑定」入口 |
| D5 | 回环范围（4.3） | Linux 首版强制 `allow_lan=false`＋`lan_port_enabled=false`，入口拒绝非回环（`InvalidInput`） | 只开回环；`allow_lan` 时绑 `0.0.0.0`（`relay.rs:1167-1187`） | 宿主在 relay 层强制 |
| D6 | inner 可连通判定 | daemon 主动探测 `127.0.0.1:<inner>`（带超时），不信桥 `status` | `PHASE_READY` ≠ inner 可连通 | 仅信桥 status |
| D7 | geo 资产 | 沿用发行包 geo 目录，SHA-256 写入 D1 清单，daemon 校验后传桥 | 桥要求 `asset_count` 在 2..MAX | 桥侧自备 |
| D8 | daemon 退出码 | 采纳 §5 表（0–9）；9 `SecretUnavailable` 归不重试 | 现状一律 `FAILURE`(1)，systemd 无法区分可重试与须停手 | 仅 0/1；或 9 归有限重试 |
| D9 | unit 停止与重试 | `RestartPreventExitStatus=2 3 4 5 7 8`（+9 随 D8）；`KillMode=mixed` 待实测；`TimeoutStopSec=20s` 保留 | 与 D8 对应，实现须停手类不自动重试 | `control-group` |
| D10 | 重试上限 | `StartLimitIntervalSec=60s`＋`StartLimitBurst=5`，超限须人工 `reset-failed` | 仅覆盖有限重试集合（1、6），无自动修复 | 30s/3 |
| D11 | Windows 回归项 | §8 八条全保留 | 覆盖 `convert_to_protobuf` 双实现、relay 门控、退出码影响 | 给条目号增删 |
| D12 | 实施归属 | 宿主做 `runtime-host/**`、共用入口、`native/xray-bridge/**`；PC-19a 做 `services/linux/**` 与 Linux 装配 | 与既有白名单边界一致 | 全授权 PC-19a（须给逐文件白名单） |

D3 属桥所有者权限（桥不在 PC-19a 白名单）；D8 改 `main.rs` 属共用入口，须与 PC-10 一次确认。

## 二、请提供原生 Linux 目标机资料（8 项）

| 字段 | 待填 |
|---|---|
| 主机名 / 资产标识 | |
| 形态（物理机 / 虚机 / 隔离虚机） | |
| 回滚方式（快照 / 镜像 / 重装）及其验证 | |
| 发行版与内核 | |
| systemd 版本 | |
| 是否无桌面（无 GUI 依赖） | |
| 是否有他人在用 / 其他服务 | |
| 网络位置与登录方式（是否需跳板） | |

收到后按该机逐项授权；删除仍限本轮创建且已登记对象（§1.6），既有走恢复流程，数据根销毁单独确认。

## 三、不变项

`crates/**`、`Cargo.toml`/lock、公开契约与 `ErrorCode` 零改；R2 代码、E1/E2/E4/E5、合入、结卡暂停；main 仍 `48ed4d0`；unit 未改（§6/§7 仅提案）。
