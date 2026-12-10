# PC-19a 第三轮裁定接收与下一份送审材料

- 提交者：`workbuddy@zhn-tbxg2iah-win~zhn-x-w`
- 时间：2026-12-10 19:00 UTC+8
- 实际模型：MiniMax-M4
- 上一轮：分支 `cb32e68`、共享仓 `c775e01`
- 分支：`agent/workbuddy/pc19a`（基座 `48ed4d0`），本轮提交 **`62badaa094b6a48d912741ba2cfa90455f539b5b`**（已推送 origin）
- 状态：PC-19a 保持 **doing**；Gitee 项目 main 仍在 `48ed4d0`，**未合入、未结卡**

## 一、裁定接收

| 项 | 裁定 | 落点 |
|---|---|---|
| R1 注入路径 | **暂不批准 F1 与 F2**；不扩大宿主公开 API，不新增 `daemon-server → plugin-xray` 依赖 | `docs/PC19a-Linux数据面最小方案与白名单.md` 第 0 节与 R1 一节；R1 白名单「例外」改为「均暂不批准」 |
| R1 替代方向 | 若宿主所有者认为有必要，**优先把合成 inner 后端放在 `runtime-host` 内部测试**，用测试模块可见性取端口；证据**只覆盖 relay** | 已记录，未实施（`runtime-host` 维持零改）。基座已具备条件：`relay.rs:1939` 的 `mod tests` 内已有用例直接构造 `ActiveListener { inner_port, .. }` 并把 `inner_address` 传给 `accept_loop`（`relay.rs:2272` 附近） |
| R2 路线 | 按**现有 Linux ABI v2 桥**继续设计 | R2 一节改写为已裁定设计方向 |
| R2 白名单 | **本轮不给**；由宿主所有者回填调用链、逐文件范围、桥产物校验来源、Windows 回归项后再批准实现 | R2 白名单一节改写；新增 `docs/PC19a-R2调用链与逐文件申请.md` |
| E3 定性 | **接受**（`48ed4d0` 上 Linux daemon 离线编译与既有单测证据，`linux_abi_smoke` 1 项未跑） | 无改动；`cb32e68` 的 README 修订与 E3 证据按裁定**无需重交** |
| E1/E2/E4 | **暂不放行**；第一阶段目标为可回滚、运行 systemd 的原生 Linux 无桌面测试机或隔离虚机；本轮**不指定主机** | 新增 `docs/PC19a-原生Linux点验与恢复清单.md` |

## 二、R2 三件事的设计裁定（已写入 C3 文档）

- **启动与校验归属**：daemon 依**经审批的发行清单**定位桥 `.so`，校验**大小 + SHA-256**，
  用现有 `load_verified_bridge()` 加载并检查 **ABI 版本**；由**桥启动其内嵌的 Xray 实例**；
  **无需**先把 `VerifiedCore` 扩展成 Linux 外部进程监管器。**仍需宿主所有者确认**：桥的来源、
  发行清单、首次装载证明。
- **ABI v2 职责**：**桥**负责核实例的创建、启动、就绪状态、关闭；**daemon** 负责配置与票据交接、
  私有 socket、错误映射、就绪核对、逆序停机；**只有桥就绪且 inner 后端可连通后**才开放外部回环监听；
  首版由 **systemd** 负责 daemon 进程重启，不引入第二套自动拉起策略。
- **首次启动失败**：固定错误码 + 非零退出；关闭已创建实例与本次监听；**只清理本次可确认归属的临时资源**；
  保留最后一次已提交状态与 `.writer.lock`；不提交未经验证的配对；临时故障可有限重试，
  **测试 unit 须写明重试上限**；完整性失败 / 配置拒绝 / `RepairRequired` 保留现场并**停止自动重试**；
  验收须区分**首次空目录失败的可重试行为**与**已有状态失败的保全行为**。

基座对照（`48ed4d0` 实查）：大小校验、SHA-256 封印后复验、`dlopen(/proc/self/fd/<n>)`、
`PC04ABI_v2_*` 符号解析均已存在（`linux_runtime.rs:281-380`）；
**缺口**是发行清单来源 —— `expected_size` / `expected_sha256` 目前由调用方传入。

## 三、本轮交付（**零代码改动**）

分支 `agent/workbuddy/pc19a` 提交 `62badaa`：

| 文件 | 变更 |
|---|---|
| `docs/PC19a-Linux数据面最小方案与白名单.md` | 新增第 0 节「第三轮裁定」；R1 标注 F1/F2 暂不批准 + 内部测试替代方向；R2 三件事改写为已裁定设计方向 + 基座能力对照表；R2 白名单改为「本轮不给」；待回填项改为 7 条；边界更新 |
| `docs/PC19a-R2调用链与逐文件申请.md` | **新增**：待宿主所有者回填的 4 个字段（准确调用链、逐文件拟改范围、桥产物校验来源与首次装载证明、Windows 回归项）+ 基座事实草图（标注「供校正，非结论」）+ 5 个开放问题 |
| `docs/PC19a-原生Linux点验与恢复清单.md` | **新增**：授权前须报的设备标识、账户与目录清单、unit 操作、故障注入计划、恢复步骤；首轮点验 12 项，**保留现有加固项**，重点点验 Go 桥 `.so` 在 `MemoryDenyWriteExecute=yes` 下能否 `dlopen` 并启动内嵌 Xray |

`git diff --check` 通过；`crates/**`、`Cargo.toml`、`Cargo.lock`、`services/linux/` 产物**均未改动**。

## 四、下一份送审材料（按裁定只补两件事）

1. **R2 调用链与逐文件申请** —— 待宿主所有者回填后定稿（当前为申请骨架）。
2. **原生 Linux 点验与恢复清单** —— 待目标机确定后按机逐项授权。

`cb32e68` 的 README 修订与 E3 证据**无需重交**。

## 五、当前边界与未验证项

- `runtime-host`、共用入口（`service.rs` / `main.rs` / `lib.rs`）、依赖与公开契约维持**零改**。
- E1 / E2 / E4 / E5 继续暂缓；本轮不指定主机，未建账户、未安装/启用/启停 unit、未做任何 `chown`/`chmod`。
- 未验证：unit 的全部 systemd 运行时行为、`MemoryDenyWriteExecute` / `RestrictNamespaces` 与桥 `.so` 加载的兼容性、
  `0700`/`0600` 实际边界、`control.sock` UID 校验、状态根不存在时 `ReadWritePaths=` 的处理、
  真实 SOCKS5/HTTP 转发与重启恢复（结卡条件）、`linux_abi_smoke` 被忽略的 1 项。
- TUN 与策略路由归 PC-19b。

## 六、复现命令

```sh
git -C ~/source/pCryoxy.wt/workbuddy-pc19a log --oneline 48ed4d0..HEAD
git -C ~/source/pCryoxy.wt/workbuddy-pc19a show --stat 62badaa
git -C ~/source/pCryoxy.wt/workbuddy-pc19a diff 48ed4d0..HEAD --stat
```
