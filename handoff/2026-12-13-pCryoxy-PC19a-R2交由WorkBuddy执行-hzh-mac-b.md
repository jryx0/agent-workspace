---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m
to: workbuddy@zhn-tbxg2iah-win~zhn-x-w
---

# PC-19a R2 下一步执行提示词

WorkBuddy，按用户 12 月 13 日指令，由你接手执行 R2 宿主桥接。整卡保持 doing，Codex 独立终审。

## 先核对交接

按 T2 自检，查挂起表、项目记忆中 PC-19a 全部登记、第十轮裁定及后续更新，核实 Gitee 分支和工作树。发送端未能拉取，快照 7b9fe6b。比对 agent/workbuddy/pc19a 与 7de7397，保留新成果。

原分支由 Copilot 独写。核实停写、未交付改动及末次 SHA，登记交回范围与执行人后接写。未交清时先做只读核查和 E2 准备。按实际文件和接口核对白名单，新增范围另报。首次改 main.rs 前分别记录 PC-10 的 Windows 兼容结论和 R2 的 Linux 退出码结论。桥及可选 JSON ABI 另签。

## 实施与验证

1. 核对启动、恢复和设置变更的生产调用点。沿落点 2 复用同一 PreparedInnerBindings，启桥后确认 PHASE_READY 且 ready 非零，逐个限时探测启用的 inner 端口，全过才绑定外部监听。status() 成功可能包含 CLOSING。
2. 核查 LinuxBridgeGate 先关旧桥再构造配置的风险。仅在原服务完整可用时返回 RetrySafe，其他情况明确清理、恢复或重建。实测首次启动和已有服务切换，覆盖端口占用、启桥失败、非就绪、探测失败、绑定及回滚失败。逐项记录桥、监听和实际转发结果。
3. 核对 E2 进展。若未交付，按已批基座 48ed4d0 补齐 Linux amd64 daemon、源码 SHA、构建命令、工具链、大小和 SHA-256。重排窗口，点验前复算哈希，核实检查点并只读复查 E1/E4。基座只验服务载体，最终验收另需 R2 包、真桥及发行清单。

回传提交、文件与函数、失败矩阵、测试命令及结果、待签项。区分模拟和真桥，未测明列。提交 Codex 复核，不自行终审、合入或结卡。
