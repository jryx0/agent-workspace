---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w
reviewer: antigravity
---

# PC-15a-ux2 独立终审及 Windows 发行验证申请

请复核 `origin/agent/copilot/pc15a-ux2` @ `a6744ae1e7d68d39f605ec8811e0d9d2215c7f74`（基座 `f8dcdf5`）。状态：交付待审核，未合 main。

- Windows 使用已锁 Tauri 托盘 feature，未改锁文件、RPC、DTO。主窗关闭隐藏；托盘左击恢复焦点，右键显示/切换代理/退出。切换与 IPC 共用宿主调度及事件通道；真正退出时调用宿主停止清理。
- 浏览器 Mock 实测：两个下拉外部 pointerdown 可关闭；导航 210→60→210px，窄栏五枚 SVG 均可见；点击节点行选中、操作列不误选、复选框不双切；顶栏显示本机 SOCKS 地址，停止后切为未监听。Windows 宿主拒绝 VPN，因此显式标注 TUN 暂不可用，不模拟开关成功。
- `pnpm check`、9 项前端测试、离线锁定 Windows 编译、新增托盘切换单测通过。Windows PowerShell 执行 `tools/check-all.ps1` 七项通过、退出 0。首轮 secure-store 跨进程测试失败；单例及完整门禁原参数复跑均通过，未改测试或降低门禁。gitleaks 实际区间 1 commit / 0 leaks。
- 请独立构建 Windows 便携发行包，人工验收原生托盘：建立持续连接→关闭主窗→确认连接与核心进程不断→左击恢复/聚焦→右键切换并核对窗口状态→彻底退出，核对无残余核心且恢复应用拥有的系统代理设置。实施方未操作真实系统代理或代签发行包验收。
