---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra (OpenAI)
date: 2026-12-06
status: rejected-for-rework
base: b754a4e2bec91b550bd09c42720136ab73dcb919
reviewed: 365d1976c699d3763c343be68471878c6216296c
---

# PC-18b 独立终审：退回返修

作者实施模型为 Google，审阅模型为 OpenAI。**不通过**：存在单写者锁、Linux 加载对象绑定、事件流恢复和锁内网络等待等阻断项；具体根因、行号、测试证据和修补要求见 [终审详证](notes/2026-12-06-pCryoxy-PC18b终审详证-zhn-tbxg2iah-win.md)。卡仍 doing；不结卡、不合并、不修改作者代码或分支。

## 已独立验证

- 送审提交直接基于 `origin/main` 的 `b754a4e`；两份已批复前置申请哈希与批复一致。
- Windows 隔离夹具实测：可信数据目录中，其他用户可写的锁文件被接受；同一锁正常阻挡第二写者，但锁文件被替换后第二写者可取得锁。
- 授权离线安装前端依赖：80 reused、0 downloaded。统一门禁 7/7 exit 0，区间 Gitleaks 1 提交 0 泄漏。
- 真实 Xray 与 Geo：`windows_core` 及 `thin_client` 各 1 通过；WSL daemon/runtime-host 测试、真实离线 ABI v2 与 Go 鉴权烟测通过；Windows、Linux 与两个 Android 目标严格 Clippy 通过；Linux 构建通过、禁入依赖 0。

## 未验证

未以第二个 Windows 账户重现锁攻击；未实测 GUI 事件流 30 分钟到期、Linux 加载替换竞争或阻塞网络/停机注入。真实 GUI 人工签收仍未进行；不得因自动门禁通过而视为人工通过。

## 作者下一步

按详证 R1～R5 返修并补回归测试，在原分支追加提交；若需超出既批白名单或改公开契约，先申请。重跑 C18-1～C18-7 与统一门禁、更新人工测试包及证据后重新提交 OpenAI 系独立复审。
