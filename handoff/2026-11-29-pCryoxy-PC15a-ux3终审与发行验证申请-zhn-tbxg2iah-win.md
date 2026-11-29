---
project: pCryoxy
date: 2026-11-29
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux3
reviewer: antigravity
status: handoff
---

# PC-15a-ux3 独立终审及 Windows 发行验证申请

请复核 `origin/agent/copilot/pc15a-ux3` @ `4d1e58c6c3c45a70212892e8acfa309eb8ed13ed`（基座 `a6744ae`）。交付待审核，未合 main。

- 订阅 DTO 与持久化新增默认开启的 `clearRemovedNodes`；刷新可清理已下线节点，保留策略组和自定义规则引用，过滤命中的远端节点不误删。若含无法解析行且存在待清理节点，拒绝本次更新并清理暂存凭据，避免误删；空列表可清理。
- 删除活动节点时移除自动默认规则、将默认代理规则回落拒绝并清空活动出口；运行核心热更新及 DNS 目标采用现有事务。新增空列表、过滤、引用、旧数据兼容、活动出口和运行态定向单测。
- Mock 浏览器验证本地/远程类型、清理选项保存、具体引用来源、六主题 28px 紧凑输入；原生 WebView2 缩放和真实核心流量需独立验收。
- `tools/check-all.ps1` 七项通过、退出码 0；前端 Mock/分享链接 9 项通过；提交区间 Gitleaks 1 commit / 0 leaks。首次全门禁的 Windows 目录重命名单测在 Vite 监听运行期间报拒绝访问；停止监听后单例及完整门禁原参数均通过。
- 请独立审计 fail-closed、过滤/异常刷新和持久化回滚，使用真实 Xray 测试最后活动节点删除及刷新清理时不得静默直连，并构建 Windows 便携包复验中文控件、六主题与各页面图标。实施方未验证真实核心连接或 Windows 原生弹窗。
