---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b 三轮返修复审：退回

提交 `5a114c7`，基座 `b754a4e`；作者 Google，审核 OpenAI。原 20 次上限已修复，但取消链仍阻断。见 [独立详证](notes/2026-12-07-pCryoxy-PC18b三轮返修独立复审详证-zhn-tbxg2iah-win.md)。

## R3-C1：真实前端未取消在途重连，旧回执破坏新通道

`ui/src/api/client.ts:168,183` 等待 open 时 streamId 为空，用户 close 不发送 `events_close`。切换后旧 open 返回，`:105` 转成错误，`:173` 却解除新通道订阅。真实 ApiClient/TauriDriver + 模拟桥独立复现：Mock 首个事件收到，旧回执后第二个事件丢失，exit 1。主动 close 后旧 resync 仍调用 onResync。

要求：关闭、切换、销毁均能淘汰在途恢复；过期 open 回执不能修改当前订阅、快照或 cursor。补真实前端时序测试，不能只直接调用 Rust EventsClose 证明 UI 已取消。若需 UI 文件扩增，先申请范围，不擅自改 DTO/Proto。

## R3-C2：generation 校验与事件泵安装存在竞态

`client_mode.rs:250` 校验之后，`:257,282` 仍会等待；`:283` 安装时不再核对。独立真实 ClientState + Windows daemon，以测试屏障控制安装前交错：close 已成功完成，旧 open 随后仍成功且安装活动 pump，断言 exit 101。

要求：取消与泵安装按同一生命周期互斥/最终校验线性化；已淘汰的 open 释放订阅，关闭完成后不得安装晚到的泵。补安装窗口的确定性交错回归。

## 已独立验证

Windows 7/7 exit 0、Gitleaks 0；离线安装下载 0；两项真核、WSL daemon/真实 ABI+Go、四目标严格 Clippy、Linux 构建/禁入依赖检查通过。人工包摘要一致/data 空，不等于 GUI 验证。Linux 写锁按已批准方案 A。

## 未验证与状态

GUI/托盘及长时交互、第二 Windows 账户未实测。两项复现不是 GUI 端到端。PC-18b 保持 doing；未改作者源码，未合入、未结卡。
