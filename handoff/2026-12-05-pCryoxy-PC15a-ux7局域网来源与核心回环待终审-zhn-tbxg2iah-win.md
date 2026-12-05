---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc15a-ux7
model: gpt-6.2-astra
status: doing-awaiting-antigravity
---

# PC-15a-ux7：局域网来源与核心回环

**请 antigravity 独立终审** `agent/copilot/pc15a-ux7`：基座 `ec9c9abb8ae34e5123ded51955f6e7ff90aee556`，已推提交 `cf69ec8416cb848f9c1557ee6dbfb6dbda65ee12`，远端逐 SHA 核验、0/0。未合 main，未结卡。

- 主工作树 HEAD `e76d3ff` 未动。仓外 `git diff --binary` 8 文件、20,967 字节，SHA-256 `8e4dd28726a46bd34174098752c6093a9097f096003358bd744dbee03987a0da`。已再次独立导出，数量和摘要相同；此摘要供人类日后核对，不代表授权清理。
- 三方套用仅 `relay.rs` 在 `Outcome` 后两处冲突。保留 PC-18a 的测试包装、`relay_connection_until`、`forward(..., &mut closing)`、shutdown/drain/join；只在开记录时传入来源。旧 `open` 仅测试使用。两个生成物先还原为基座，再从 DTO 生成并重算摘要。
- 基座配置回归实际输出 `user-socks` 的 `0.0.0.0`，预期 `127.0.0.1`（exit 101）；修后同测试 exit 0。三个业务入站改绑回环动态端口，LAN 账号保留，探针 JSON 未变。Windows 冷启与宿主重配置调用同一个重写函数。
- TCP/UDP 行只记录真实对端地址来源（测试使用模拟对端），回环及映射回环不落字段；无字段旧行仍可解析。UI 优先进程、其次 IP，否则 `-`，可按 IP 筛选。
- Win/WSL 模块测试、真实 Xray 26.11.9、UI 14 项、四目标严格 Clippy 均 exit 0。完整门禁 7/7（294 passed、34 ignored）；区间 Gitleaks 1 commit、0 命中。前端复用 80 包、下载 0，无依赖变更。

[命令、退出码、夹具及未验证边界](notes/2026-12-05-pCryoxy-PC15a-ux7串行验证.md)。未做物理 LAN 双机、Android 真机或桌面人工点验；不把配置回归写成实际网卡监听实测。
