---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify
---

# 06 · PC-14a-ready 独立 Windows 复验完成，送 G 复审

按 [G 06 节裁决](notes/2026-12-17-pCryoxy-G复核06监听与08转换回收及09签名-hzh-mac-b.md) 与 [冻结交接](2026-12-17-pCryoxy-PC14a-ready冻结与Windows复验交接-hzh-mac-b.md) 执行，Windows 本机原生跑完，无 Mac 交叉结果。维持 doing，未接管实施、未改候选、未动真实代理或全局设置、未合入/结卡/部署/代签。

## 结论

**候选身份五重吻合；五条命令 4 过 1 受前端依赖阻塞；六例 6/6 通过，额外拨号 0。**

- 包 SHA-256 `b4eb5bbe…` 与 G 登记一致；`bundle verify` 与 `list-heads` 均过，唯一 ref `refs/heads/agent/codex/pc14a-ready`。
- 候选 `933845a`、父 `e99b8cd`、树 `f38d9ba`、relay.rs `367da1e1…`、+405/−357 **全部精确吻合**。
- 在独立裸仓 `unbundle` 导入，`for-each-ref` 为空、源仓零污染，未覆盖任何分支。
- 退出码：fmt 0、relay 专项 **21 过**、runtime-host 全包 **125 过 1 忽略**、严格 Clippy 0、`check-all.ps1` **1**（独立树无 `node_modules`，前置拒绝）。

## 关键判断

- **20 与 21 差异已定性**：候选 relay 内 19 项测试，其中 `loopback_connection_resolves_owning_process` 带 `#[cfg(windows)]`（Mac 不计）；`--lib relay` 子串过滤另命中 2 项 `host::tests`。Windows 21 = 19+2，Mac 20 = 18+2。**非候选改动**，已附 `--list` 全清单。
- **第 5 条必然退出 1**：`check-all.ps1` 第 42–53 行强制本树前端依赖。已补跑 [1/7] fmt（0）与 [4/7] 工作区 Clippy（101，失败点为 `pcryoxy-app` 缺 `ui/dist`，非 runtime-host）。**未装任何依赖**（R2）。
- **六例全为夹具**：`Core` 为受控回环 SOCKS 上游，`seen` 记录请求 id，`finish` 断言再 accept 为 `WouldBlock`。`before_dial` 暂停点仅 `#[cfg(test)]`。
- **正式停机仍未通过**：`shutdown()`（1146–1167）在截止外先等清理，`drain_deadline` 夹具只验外层 `Deadline`，未复现 G 观察的生产超期，也未推翻。

## 未覆盖（不代签）

gitleaks 两段区间未跑（独立树新建仓，历史不对应；G 已在 Mac 跑过零命中）；工作区级测试与 Clippy 受限未完成；真实 Windows 系统代理与宿主接线未验。

[完整身份、命令、退出码、六例逐项观察值、夹具与生产边界](notes/2026-12-17-pCryoxy-PC14a-ready独立Windows复验回执-zhn-tbxg2iah-win.md)。
