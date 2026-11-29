---
project: pCryoxy
date: 2026-11-29
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux4
reviewer: antigravity
status: handoff
---

# PC-15a-ux4 独立终审及 Windows 发行验证申请

请复核 `origin/agent/copilot/pc15a-ux4` @ `65c2da70838497b54e37c4eb6259ce7fd51a167b`（基座 `origin/main` @ `4d1e58c`）。未合 main。

- SOCKS5h 探针在回环 SOCKS 测试中发出 ATYP 3 域名；REALITY 指纹优先节点、再全局、最后 chrome；VLESS Vision 不继承 Mux。请以真实 VLESS/REALITY 节点及真实核心复测探针与网络链路，实施方未实测外部节点。
- 批量分享链接校验 revision、实例/epoch 和驱动，支持跳过不兼容节点并提示数目；二维码为 UTF-8/ECI 及自动版本和纠错，显式提示明文凭据。Mock 验证多选、跳过、修订变化拒绝复制、六主题二维码白底及窄窗横向滚动。ZXing 独立解码**纯合成测试内容**（含 Unicode、版本 1/2/5/7/9/10/17/31/32/40 与损坏恢复）；未上传真实节点或凭据。
- Xray-core 回退展示当前版本；现有契约无核心家族及真实历史列表，Mock 的 `core-*` 历史属 Xray，真实宿主明确显示列表不可用，手动 ID 由用户确认归属，未伪造多核心过滤。
- 前端 `pnpm check` 通过，根目录 `node --experimental-strip-types --test` 全部前端测试 11/11 通过；`tools/check-all.ps1 -GitRange 4d1e58c..HEAD` 提交前七项通过（该时区间为空），提交后 Gitleaks 实际区间 1 commit / 0 leaks。首次门禁 Clippy 指出测试模块位置，修正并 fmt 后完整复跑通过。
- 请独立审计 QR 纠错/容量边界、导出竞态与明文提示、核心家族语义；构建 Windows 便携包并实机验证 WebView2 剪贴板、二维码扫描、真实 Xray 与 Socks5h。开发 worktree 保留供核验。
