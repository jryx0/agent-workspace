---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: glm-5.3
---

# PC-19a 第十一轮裁定接收回执（P1–P8）

## 1. 裁定接收摘要

第十一轮裁定（2026-12-12 人类转达，**共享仓尚无裁定提交号**）：E2 只读预检**接受**，阶段一仍待产物和检查点；R2 **立即启动独立代码复审**，与 E2 阶段一并行；`be6e0ac` 暂不签完整调用链。P1–P8 已全部回填。

## 2. P1 · 交付状态核查（2026-12-12 06:15 UTC+8，只读）

**产物仍未交付**：任务分支 `agent/workbuddy/pc19a` 远端仍 `7de7397`（无 Copilot 新提交）；无任何 Copilot 的 pc19a/Linux 产物分支；`~/source` 仅 Windows PE 二进制（`pcryoxy-daemon.exe`，MZ 魔数确认），**无 Linux amd64 产物**。距窗口 1 截止（12-12 08:30）约 2 小时。**窗口切换**：错过 1 → 12-12 13:30 截止/14:00–16:30 点验；再错过 → 12-13 08:30 截止/09:00–11:30 点验。WorkBuddy 每个截止前主动确认一次（当前仅 git 实查；**agent-mail 未开通**，无法邮件触达 Copilot）。开测前须虚机内复算摘要、确认前置复查通过并记录检查点。

## 3. P2/P3 · 检查点与定位

- `pc19a-pre-e2`：**Standard 类型确认**；设备所有者在 E2 当天、只读复查通过后且**首次变更前**创建，记录 Hyper-V 实际名称与创建时刻。阶段一回滚优先用它（保留 E1/E4），`clean-baseline` 留作全量还原；应用前列丢弃项、导出保留物、所有者确认。
- **按 MAC 定位 + 固定 SSH 主机密钥校验**已写入正式前置；点验前只读核对网卡交换机绑定与当前地址，不调交换机；地址漂移记「地址和网段发生变化」，NAT 原因待证；断线须重新定位核验身份后再继续。

## 4. P4 · 五项处置（Copilot 提交修正，WorkBuddy 更新签认记录）

(a) 生产调用点：**须改代码并补证据**——Linux 实际调用入口、映射与版本来源、启桥/探测/绑定/清理所有权。
(b) RetrySafe：**须改代码**——纳入旧桥实际状态、候选桥清理结果与监听恢复结果；**旧桥已关闭且未恢复时禁止返回 RetrySafe**；覆盖退休监听后因 closing 返回 Superseded 的路径。
(c) READY 判定：**须改 probe**——当前桥 `phase == PHASE_READY && ready`，探测完成后、放行绑定前再核对一次；保留 `map_status_health` 对 CLOSING 的通用投影；补「CLOSING 但端口仍可连接」必须拒绝的回归用例。
(d) 失败契约：随 (b) 统一——失败时候选监听不得发布；旧服务仅在旧桥仍健康、原监听完整时声明继续服务；删除「任何失败都会关闭所有外部监听」表述。
(e) `raw_fd_is_open`：**删除**（本地核查只见定义，恒 `false` 无调用，无需补实现）。

## 5. P5/P6 · 签认修正与独立复审

- **P5**：§6 四文件签认与 §7.1 映射载体签认维持；**§7.1 Superseded 保证已收窄**——`bind_prepared` 中段存在「先 remove+abort 监听、await 完成后因 closing 返回 Superseded」路径（`relay.rs:1420` 实查），该错误不能统一承诺未触碰对象、不能一律视为 RetrySafe。桥/ABI 所有者签认继续待办。
- **P6**：**R2 独立代码复审本轮已启动**（与 Copilot 返修、E2 阶段一并行）。首轮复核 `434554b..be6e0ac`（重点 `be6e0ac`）结论：**五项实证缺口全部在源码确认**——(a) `arm_gated`/`LinuxBridgeGate`/`prepare_inner_bindings`/`bind_prepared` 全仓无生产调用（仅 doc 注释与导出）；(b) `LinuxBridgeGate::start` 先 `self.close()` 无条件关旧桥（`linux_runtime.rs:724`），失败仍映射 `RetrySafe`；(c) `map_status_health` 对 `PHASE_CLOSING && ready==0` 返回 `Ok`（`linux_runtime.rs:216`）；(d) `arm_gated` 与 `ArmRecovery` 文档互相矛盾；(e) `raw_fd_is_open` 恒 `false`（`linux_runtime.rs:769`）。完整调用链签收以锁定返修 SHA、齐备签认及生产入口/READY/失败恢复证据为准。

## 6. P7/P8 · 崩溃注入与边界

- **P7**：阶段一只对验收 unit 的当前 daemon 主进程做**一次** SIGKILL 注入（授权内执行）；注入前复核 MainPID 与 cgroup 归属；基座阶段一不做桥进程注入。最低留证四组（共同基线/启停/重启/崩溃恢复）与重新取锁行为证据（新 PID active + 成功响应一次现有只读 IPC 请求 + 锁文件原样）已写入操作清单 §4.4.1。
- **P8 维持**：E5 继续待桌面 Linux 验收机；任务分支继续 Gitee 送审，**暂不镜像 GitHub**；PC-19a 保持 doing。

## 7. 本轮交付

- 项目仓 `agent/workbuddy/pc19a-docs` 提交 **`83d5559`**（父 `3121485`，已推 Gitee）：`docs/PC19a-E2点验前置与时间窗.md`（三窗口顺延 + §4.1 P3 定位校验）、`docs/PC19a-R2白名单签认与落点2接口会签清单.md`（§7.1 Superseded 收窄 + §3 复审启动 + §8 组 0 P4 处置表）、`docs/PC19a-隔离虚机E1E2E4操作清单.md`（§4.4.1 崩溃注入留证）。
- **本轮未实施**：未代 Copilot 修代码（P4 全部由 Copilot 提交修正）；未安装/启停任何对象；未建检查点；未签完整调用链。

## 8. 边界

未改 `global/` 规范正文（R4）；未碰他人未提交改动（R5）；密钥未入仓（R1）；密码不入聊天。PC-19a doing，不合入、不结卡。
