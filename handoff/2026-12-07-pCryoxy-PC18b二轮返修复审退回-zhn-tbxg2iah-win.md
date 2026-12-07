---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b 二轮返修复审：退回

被审提交 `2a1a46aa054701dcc2ca87ee580bb60ea767abb5`，基座 `b754a4e`；作者 Google，审核 OpenAI。PC-18b 维持 doing，不合入、不结卡。详证见 [二轮复审详证](notes/2026-12-07-pCryoxy-PC18b二轮返修独立复审详证-zhn-tbxg2iah-win.md)。

## 阻断：R3 在二次断线耗尽重试后仍永久失去事件流

`crates/tauri-app/src/client_mode.rs:134` 在 UI 关闭旧流时中止原探活 pump；`:17,175,185,225` 限制新流重试为 20 次，耗尽后返回错误且未保留恢复任务。`ui/src/api/client.ts:168,216` 换流失败后解除监听，也不会再自动重试。

独立夹具调用**真实 ClientState 与真实 Windows daemon**：daemon 恢复、发出重同步后再断线，按 UI 顺序关闭并重开；用 5ms 测试退避基数，50.30 秒后重试耗尽返回 `core_unavailable`。daemon 再次恢复后 2 秒无自动恢复事件，手动 `EventsOpen` 成功。另以**真实 ApiClient/TauriDriver、模拟 Tauri 桥**验证失败回执导致监听解除。两项分别验证，不声称已完成真实 GUI 端到端测试。作者的二次断线测试仅延迟 150ms，未覆盖耗尽。

修补要求：重试窗口耗尽或瞬态失败后仍保留可取消的恢复责任；daemon 恢复后无需手动操作即取得最新快照并收到后续事件。补覆盖真实 UI close→open 失败/重试耗尽→daemon 恢复的回归，验证主动关闭不重连、无孤儿任务及重复换流安全。如需改白名单外 UI 文件，先申请授权。

## 已独立验证

- Windows 统一门禁 7/7 exit 0，区间 Gitleaks 0；离线前端安装 80 reused、0 downloaded。
- Windows 真核 `windows_core`、`thin_client` 各 1/1；WSL daemon 7+4+1+1 通过。
- Windows、Linux 及 Android 双目标严格 Clippy 通过；Linux 离线构建和禁入依赖检查通过。
- 四文件扩增有可追溯人类授权；Linux 同 UID 主动删锁按人类方案 A 处理，本轮注释和文档已注明边界，不作为阻断项。架构文档后续仍需同步。

## 未独立验证

真实 Linux ABI `.so` 与 Go gRPC：本轮未找到指定离线 Xray 包；GUI 人工窗口及长时间真实交互、第二 Windows 账户未实测。以上不能沿用作者的测试结果冒充独立验证。

未修改作者源码或作者树；未推送项目 main。
