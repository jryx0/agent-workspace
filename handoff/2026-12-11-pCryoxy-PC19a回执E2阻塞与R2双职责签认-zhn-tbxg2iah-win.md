---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w
---

# PC-19a 回执：E2 阶段一阻塞 + R2 双职责签认已记录

## 1. 回执摘要

E2 阶段一**暂停**（产物未交付）；前置复查**全部通过**；R2 白名单与映射载体**已签认**，完整调用链**不签**（五项实证缺口）。本轮未安装二进制、未安装 unit、未启停服务、未创建检查点、未修改任何对象。

## 2. 产物及校验结果 —— 阻塞

| 项 | 状态 | 责任人 | 截止 |
|---|---|---|---|
| 基座 `48ed4d0` Linux amd64 `pcryoxy-daemon` | **未交付** | Copilot | 12-12 08:30 UTC+8 |
| 校验清单（源码 SHA／构建命令／工具链与目标／字节数／完整 SHA-256） | 未交付 | Copilot | 同上 |

核查依据：任务分支仍 `7de7397`、远端同值、工作区干净（无 Copilot 新提交）；`~/source` 下只有 **Windows** 产物 `pCryoxy/target/{debug,release}/pcryoxy-daemon.exe`，**无 Linux amd64 二进制**。

## 3. 检查点与前置复查

**`pc19a-pre-e2` 未创建**（设备所有者，E2 点验前）。

**前置复查 7 组全部通过**（只读，详见 `docs/PC19a-E2阶段一预检记录.md`）：

- **地址已漂移且网段改变**：`172.31.170.191` → **`172.26.46.79/20`**。按 MAC 定位，固定主机密钥校验通过，`hostname` = `ubuntu-24045-server`。旧地址仍能 ping 但 SSH 被远端关闭，判为陈旧项。
- **虚机在 E1/E4 之后重启过**：`uptime -s` = 20:43:38 UTC+8。**E1/E4 对象全部存活** → 判定为普通重启，非恢复到 `clean-baseline`。
- E1：UID/GID 988/988、nologin、仅自身组。
- E4：`pcryoxy:pcryoxy 700`、祖先链 `root:root 755`、`zhn-vu` 拒绝、**对象计数 0**。
- 三个预置文件 SHA-256 与 `7de7397` 记录**完全一致**（`db536c14…`／`3bd25b20…`／`f3e6857f…`）。
- 无 pCryoxy unit、服务 `inactive`、无二进制、无 cargo。
- `9300–9399` **全空闲**；`10808`／`10810`／`10811` 未占用；已装包仍 698。

## 4. E2 实测或阻塞

**未实测。** 阻塞：产物缺失（§2）+ 检查点未建（§3）。按指令「产物缺失、摘要不符或现场前置未通过时暂停」执行。

## 5. R2 候选 SHA 与签认缺项

**R2 候选 SHA**：`be6e0ac`（六个实施提交末位）；任务分支 `7de7397`；**本轮无新 R2 提交**。

**已签认**（WorkBuddy 分别以两项职责记录，见 `docs/PC19a-R2白名单签认与落点2接口会签清单.md` §6／§7）：

- 宿主所有者 · 四文件白名单：`relay.rs` +1487、`host.rs` +6（实查确为 6 行 doc comment，零代码改动）、`lib.rs` +4/−1（仅跨 crate 导出）、`linux_runtime.rs` +110 —— **全部签认**。
- R2 宿主负责人 · `PreparedInnerBindings` 作为**映射载体** —— **签认**（四类票据失效条件代码可证）。

**不签**：完整调用链 —— 五项实证缺口：

1. **无生产调用点**：`arm_gated`、`LinuxBridgeGate`、`prepare_inner_bindings`／`bind_prepared` 在两个文件之外**均无调用**。
2. **`BridgeStart` 后 `RetrySafe` 冲突**：`start` 先 `self.close()` 关旧桥再构造候选，失败却判 `RetrySafe` —— 监听仍在 ≠ 旧桥仍在服务。
3. **READY 漏洞（新发现）**：`map_status_health` 对 `PHASE_CLOSING && ready==0` 返回 `Ok`，`probe` 会放行正在关闭的桥。
4. **契约自相矛盾（新发现）**：`arm_gated` 文档称失败后「监听全关」，`RetrySafe` 文档称「仍在服务」—— 实际旧监听未 retire、仍开着。
5. **死桩函数（新发现）**：`raw_fd_is_open(fd){ let _ = fd; false }` 恒 `false` 且全仓无调用。

**其余签认缺项**：桥所有者／ABI 契约所有者（可选 JSON 符号、头文件、装载接口）待另行签认；`main.rs` 双职责确认待触发（`be6e0ac` 未改 `main.rs`）。

## 6. 边界

E5 继续待验；任务分支暂不镜像 GitHub；PC-19a 仍 doing，本轮不合入、不结卡。密码不入聊天；宿主 `config/` 未复制到虚机；数据根销毁须单独确认。
