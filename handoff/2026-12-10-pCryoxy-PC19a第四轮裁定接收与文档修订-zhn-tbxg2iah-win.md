# PC-19a 第四轮裁定接收与文档修订

> 状态：PC-19a **doing**；R2 **未实施**；E1/E2/E4/E5 **继续暂缓**；本轮**零代码改动**。
> 实际模型：MiniMax-M4
> 身份：`workbuddy@zhn-tbxg2iah-win~zhn-x-w`
> 基座：`origin/main` = `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（`48ed4d0`）

## 1. 裁定接收

第四轮裁定（审核方）：

- 本轮通过的是**文档交付核验**；R2 仍未实施。已核对 `62badaa` 与 `d229bf9`；
  `cb32e68..62badaa` 仅变更三份设计与点验文档，`git diff --check` 通过；
  共享仓 `d229bf9` 已包含在远端 main 的后续提交 `4f6f9a3` 中。
- **R2 申请交宿主所有者定稿**：需补齐「发行清单 → 桥就绪 → inner 连通 → 开放回环监听」的准确调用链、
  桥产物校验来源、逐文件变更与实施归属、Windows 回归项；并一并定下 **daemon 退出码**、
  **unit 的停止重试条件**、**临时故障重试上限**。
- **原生 Linux 点验清单待绑定目标机**：设备、账户、路径归属与回滚方式仍未填写，收到目标机资料后再逐项授权；
  恢复清单中的删除操作应**限于本轮创建且已登记的对象**，既有文件与账户走恢复流程，数据根销毁继续单独确认。
- PC-19a 保持 doing；R2 代码与 E1/E2/E4/E5 仍暂停；现有 README 与 E3 证据无需重交。

## 2. 本轮交付

**分支 `agent/workbuddy/pc19a`（已推送 origin）**：`99f759dc0191e24a3bcb93c45b2b08f47cbfd43b`

改动 2 个文件，`git diff --check` 通过，`crates/**` / `Cargo.toml` / `Cargo.lock` / `services/linux/**` 均未改：

| 文件 | 改动 |
|---|---|
| `docs/PC19a-R2调用链与逐文件申请.md` | 重写：§2 七项待定稿字段；§3 逐环节调用链草图（含错误出口与缺口）；§4 三个硬缺口；§5 退出码提案；§6 unit 停止与重试条件提案；§7 临时故障重试上限提案；§8 Windows 回归候选清单；§9 开放问题；§10 边界 |
| `docs/PC19a-原生Linux点验与恢复清单.md` | 头部补第四轮裁定；§1.3 操作清单补「登记」为第 1 步并改写收尾；§1.5 恢复步骤按删除范围分级；**新增 §1.6 本轮创建对象登记表**；§2 点验项 10 改为引用 R2 文档 §5–§7；§3 边界补明本轮不执行任何删除 |

## 3. 本轮新查实的三个硬缺口（写入 R2 申请 §4）

1. **`config_proto` 在 Linux 上没有产出路径（决定性）**
   桥消费 **xray-core 官方 `core.Config` protobuf**（`native/xray-bridge/abi/cmd/runtime_v2_linux_amd64.go:481`、
   `main.go:47`）；daemon 侧 `plugin_xray::config::build_startup_config` 产出的是 **Xray JSON**（`config.rs:346`）；
   现有 JSON→protobuf 转换 `plugin_xray::supervisor::convert_to_protobuf` **仅 Windows 可用**
   （`#[cfg(windows)]` 依赖 `windows::PrivatePipe` 私有返回管道，非 Windows 直接
   `Err(CoreError::UnsupportedCapability)`，`supervisor.rs:269-350`；`capabilities.rs:31` 亦写明
   `HOT_CONVERSION = cfg!(windows)`）。`tests/linux_abi_smoke.rs` 用的是预置夹具 `config.pb` / `rejected.pb`。
2. **relay「分配 inner 端口」与「绑定外部监听」不可分**
   `relay.sync()` 在同一次调用内既 `inner_port()` 分配又 `bind_listener()` 绑定（`relay.rs:1034-1113`）；
   唯一「只分配不绑定」的入口 `pub fn rewrite_inbounds(&self, &mut [plugin_xray::config::InboundSpec])`
   （`relay.rs:989-1007`）需要 `plugin-xray` 依赖。与裁定门控「桥就绪且 inner 可连通后才开放外部回环监听」冲突。
3. **`LinuxAbiRuntime` 无生产调用方；回环范围受 `allow_lan` 影响**
   `linux_runtime` 外部引用仅 `lib.rs:8` 与 `tests/linux_abi_smoke.rs`；
   `relay_bindings` 在 `allow_lan` 为真时主端口绑 `0.0.0.0`、`lan_port_enabled` 为真时再绑 `0.0.0.0`
   （`relay.rs:1167-1187`）—— 首版「仅回环」须明确强制方式。

## 4. 三项待定参数的提案（**待批准，未落地**）

- **daemon 退出码**（R2 申请 §5）：0 正常；1 未分类/内部（可重试）；2 参数或能力不匹配；3 完整性失败；
  4 需人工修复（`RepairRequired` / `DiskMemoryDiverged` / `ProtectFailed`）；5 权限拒绝；6 核/桥不可用（可重试）；
  7 预检失败；8 停机超时（`DeadlineUnknown`）；9 密钥不可用（**待定**）。
  改 `main.rs` 属**共用入口**，须按 C1 与 PC-10 一次确认；Windows 前台入口必须继续可用；`ErrorCode` 与 IPC 契约不变。
- **unit 停止与重试条件**（§6）：`KillSignal=SIGTERM` / `TimeoutStopSec=20s` / `SendSIGKILL=yes` / `Restart=on-failure`
  / `RestartSec=2s` 保留；新增 `RestartPreventExitStatus=2 3 4 5 7 8`（+9 视定）；`KillMode=mixed` **列为待实测**
  （桥为 `dlopen` 同进程，须确认无独立子进程，否则考虑 `control-group`）。
- **临时故障重试上限**（§7）：`StartLimitIntervalSec=60s` + `StartLimitBurst=5`，超限后 unit 进入 `failed`，
  须人工 `systemctl reset-failed`；**不配置任何自动修复**；验收须区分首次空目录失败与已有状态失败。

**本轮未修改 `services/linux/pcryoxy-daemon.service`** —— §6/§7 仅为提案，获批后再改。

## 5. 删除范围约束（点验清单已落实）

- **可删除**：仅限本轮创建且已在 §1.6 登记的对象。
- **不得删除**：目标机既有文件、目录与账户 —— 走恢复流程（还原原状 / 交目标机所有者处理）。
- **单独确认**：数据根 `/var/lib/pcryoxy` 销毁不并入常规清理批次。
- **前置**：§1.6 登记表（10 项）未填满或与现场不一致时，不得执行任何删除；删除前先归档 journal 与 `<root>/logs/`。

## 6. 边界与未验证

- `crates/runtime-host/**`、`service.rs`、`main.rs`、`lib.rs`、`Cargo.toml`、`Cargo.lock`、`services/linux/**` **本轮零改**。
- R2 代码**未实施**；E1/E2/E4/E5 **继续暂缓**；本轮**不指定主机**，未建账户、未安装/启用/启停 unit、
  未做任何 `chown`/`chmod`、**未执行任何删除**。
- 现有 `services/linux/README.md` 与 E3 证据按裁定**无需重交**。
- Gitee 项目 main 仍在 `48ed4d0`，**未合入、未结卡**。

## 7. 待宿主所有者 / 审核方答复

1. R2 申请 §4 三个硬缺口的处置方式（尤其 4.1 `config_proto` 产出路径）。
2. §5 退出码、§6 unit 条件、§7 重试上限是否采纳。
3. §8 Windows 回归候选清单的增删。
4. 目标机资料（设备标识、账户与目录归属、回滚方式），以启动 E1/E2/E4 逐项授权。

## 8. 同步过程与 `env/git-sync.sh` 误报风险（需人类裁定）

本轮共享仓提交 `6a9e715e8fd7697665a3daaddc7af7a555ad5b06`，**首次受控执行时双远端未一致**：

- 首次 `bash env/git-sync.sh`（持排他锁）：`proxy-check.sh` 通过，**origin 推送成功**
  （`4f6f9a3..6a9e715`），但 **backup 推送失败**：
  `fatal: unable to access 'https://github.com/jryx0/agent-workspace.git/': schannel: failed to receive handshake, SSL/TLS connection failed`。
  脚本**仍打印「[sync] 双远端推送完成。」并以退出码 0 结束**。
- 只读复核确认当时 origin = `6a9e715`、backup = `4f6f9a3`（**仅推了一个远端**）。
- **未改代理、未绕过**，按原流程**原样重跑** `env/git-sync.sh`（同样持排他锁），backup 推送成功
  （`4f6f9a3..6a9e715`）。最终 origin 与 backup 均为 `6a9e715`，工作区干净。

**误报成因（未修改脚本，仅报告）**：`env/git-sync.sh` 第 43、45 行为
`git push <remote> --all && git push <remote> --tags`；在 `set -e` 下，
`&&` 列表中**非末尾命令**失败不会触发退出，因此 `--all` 失败时脚本继续执行并打印成功。
这与规范「禁止只推一个远端」的核对要求存在偏差 —— **靠脚本退出码判断双远端一致不可靠**。

**建议（待裁定）**：由规范所有者决定是否修正 `env/git-sync.sh`（例如改为逐条判断退出码，
或推送后用 `ls-remote` 复核两端 SHA）。本会话**未修改** `env/` 下任何脚本。
