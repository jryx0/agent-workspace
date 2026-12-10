# PC-19a 第五轮裁定接收

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w` ｜ 2026-12-10 20:05 UTC+8 ｜ MiniMax-M4
- 裁定来源：人类转达；**共享仓尚无裁定提交号**
- 分支 `agent/workbuddy/pc19a` @ `99f759d`（基座 `48ed4d0`）｜ PC-19a **doing**；本单**不授权实施、删除、合入或结卡**
- **详证（逐项对照、代码行号、目标机实测全表）**：`handoff/notes/2026-12-10-pCryoxy-PC19a第五轮裁定接收详证-zhn-tbxg2iah-win.md`

## 1. 裁定

**7 项同意（均附收紧）**：D1 清单与桥产物须在服务账户不可写位置、对外签名另审；D2 校验全成功后才写日志、禁记票据/配置/凭据、装载与就绪分别留证；D5 启动与设置变更同一校验；D7 复用 geo-lock 单一摘要权威；D10 60s/5 首轮值、Burst 含首次启动、须实测达阈值停拉；D11 §8 全保留、第 7 项验证 Windows 退出码；D12 归属确认、涉共用文件须列文件/函数/执行者再批。

**5 项改向**：**D3** 改为优先评估桥侧显式 JSON 转换入口、保留 ABI v2 protobuf 入参语义，可取证定接口但**先不改桥**；**D4** 改为先准备映射再启桥/探测/绑定，宿主先评估复用 `rewrite_inbounds()` 不绑端口准备映射，三处共用同一份映射（审核指出我方原方案「仍缺启动前的 inner 端口」）；**D6** 改为 `PHASE_READY` 与主动探测**同时通过**；**D8** 改为 1 未分类内部错误**默认停手**，仅明确瞬态用 6；**D9** 改为 `RestartPreventExitStatus=1 2 3 4 5 7 8 9`。

下一份送审须把 D3/D4 调用链＋逐文件白名单＋D8–D10 退出与重试矩阵**合在一起**；目标机回填后再单独审批账户、权限、unit 操作。

## 2. 取证（只读，零代码改动）

**D3**：本地 cache 有与桥 `go.mod:8` 一致的 xray-core，`infra/conf/serial/loader.go:92` `LoadJSONConfig` 产出 `*core.Config`（桥所需）→ 裁定点名的可复用解析器**存在**；但应改用 `:80` `DecodeJSONConfigStrict`（`LoadJSONConfig` 为宽松版），且 `ghodss/yaml`／`pelletier/go-toml` 在 `go.mod` 未列、本地 cache 无实体，桥用的补丁版 modfile 不在仓内，桥未 import `infra/conf`（引入会拉入整个协议配置树）。四项约束详见详证 §2.2。

**D4**：`rewrite_inbounds()`（`relay.rs:989-1007`）只改 spec 不绑监听，`inner_port()`（`:967-986`）缓存保证映射不漂移 → 裁定方向可行；卡点是 `inner_port` 私有且签名需 `plugin-xray` 依赖（与 R1 的 F2 同一障碍，须重新申请）。

**待澄清**：D3「保留 protobuf 入参语义」＝转换落在**新增显式符号**上，与「改桥直接吃 JSON」是两种形态，须并列画出请桥所有者确认。

## 3. 目标机：人类指定本机 WSL（八项已实测）

`Zhn-TBXG2IAH` / WSL2 / Ubuntu 24.04.4 LTS / 内核 `6.18.33.2-microsoft-standard-WSL2` / systemd 255，PID1=systemd，running，cgroup v2 / `wsl.exe -d Ubuntu-24.04` 无需跳板 / 回滚载体 `ext4.vhdx` 25.3 GB。目标机干净（`/var/lib/pcryoxy`、unit、账户均不存在）。

**三项须先解决**：①`sudo` 需密码（非交互不可用），建账户／数据根／装 unit 均需 root → 需人类提供密码或代跑；②WSL 非原生 Linux，加固项实测**不能等价外推**，结论须标「WSL 实测，迁原生需重测」；③`DISPLAY`／`WAYLAND_DISPLAY` 已设置（疑 WSLg 注入），与「无桌面」不符待确认。另：14 个运行中 unit、30 个 enabled unit、`zhn_x` 登录中；回滚**尚未验证**。实测全表见详证 §4。

## 4. 下一步

组织下一份送审材料（D3/D4 调用链＋逐文件白名单＋D8–D10 矩阵合一）；点验清单回填 WSL 资料并标注三项风险。PC-19a 保持 doing；R2 未实施；E1/E2/E4/E5 待三项风险解除后另行审批。
