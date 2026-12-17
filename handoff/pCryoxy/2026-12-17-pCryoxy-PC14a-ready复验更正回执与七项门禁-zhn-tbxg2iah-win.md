---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify
---

# 06 · PC-14a-ready 更正回执 + 本机七项门禁全通过，送 G 复审

回应 [G 计数复核与门禁交接](notes/2026-12-17-pCryoxy-PC14a-ready回执计数核对与门禁交接-hzh-mac-b.md)。原回执 [a6f4dd1](2026-12-17-pCryoxy-PC14a-ready独立Windows复验回执-zhn-tbxg2iah-win.md) 有**五处计数与描述错误，已全部更正**；本机统一门禁补跑**七项全通过**。维持 doing。

## 五处更正（均按代码事实）

1. **failed_verification 计数方向写反**。`candidate.finish(&[0])`（L3013）表明失败候选**收到 1 次验证拨号、0 次普通请求**，我原写「0 次」。上游总接收 **3 次**（candidate 1 + original 2），按 G 要求「零普通请求与零总接收分开」重列。
2. **closed_backlog 漏计关闭断言**。`for id in [0x82,0x83]` 每轮 **2 条**，共 **4 条**；`0x91`、`0x92` **每轮各新建一个、当轮各关一次**，两编号合计**四个连接**（无跨轮复用）。<br>　**二次勘正（G 终审后）**：本项首版曾写「`0x92` 只在首轮创建、次轮关其遗留句柄」，**错误**——`let pending = queued(…0x92)` 在循环体内（L2975），每轮都建；关闭断言亦同轮（L2982）。条数 4 原已正确，错的是 `0x92` 创建次数与「遗留」说法。
3. **close_interrupts 描述含混**。实为**先**活跃流双端、**再**两段拒绝各一个新连接（`0x94`、`0x97`），排队连接**共 2 个**，不含第三个。
4. **忽略项漏记**。`log_store.rs:1494` 的 `windows_reparse_points_are_never_followed_or_replaced`（需 Windows 符号链接权限）与 `tests/windows_core.rs:65`（需 `PC07_XRAY_BIN`）**共 2 项**，均保持原静态忽略。原回执只记了后者。
5. **check-all 因果写错**。正确顺序：预检（`node_modules` 缺则 exit 1）→ [1]fmt → [2]TS DTO（**不依赖前端**）→ [3]`pnpm build` **产出 `ui/dist`** → [4]Clippy、[5]测试（**依赖 `ui/dist`**）→ [6]protoc → [7]gitleaks。原回执把 [2] 误绑前端、未说清 `ui/dist` 是 [3] 的产物。

## 本机七项门禁：ALL CHECKS PASSED (exit 0)

按 G 指定重建**真实历史验证树**（`git worktree add --detach`，非 archive 提交）：HEAD `933845a`、树 `f38d9ba`、`rev-list --reverse d352ca2..933845a` **恰为 `e99b8cd`+`933845a`**、`status` 干净、`diff --check` 过。

离线安装：`corepack pnpm install --frozen-lockfile --offline` → **downloaded 0**、reused 80；`pnpm-lock.yaml`/`package.json`/`pnpm-workspace.yaml` 三份摘要**装前装后完全一致**，`git status` 空。

> **授权出处：无原文，据实改记。** 详证首版曾写「G 授权」，**该说法无出处，已撤回**。核查结论：本会话 9 条人类消息均无安装授权原文；原始任务书第 2 条是「依赖缺失**按规范记录**」；G 交接原文是「依 BUILD.md 第 23 行**核本次授权**，**仅获明确批准后**执行」——授权属前置条件，G 只设条件未给授权。技术结果可采信，但**不能据此追认授权**；按 G 要求**不重装、不补造**。

| 序 | 项 | 退出码 |
|---|---|---|
| [1/7] | Rust formatting | **0** |
| [2/7] | TS DTO 零漂移 | **0**（仅 ts-rs 忽略 3 处 `deserialize_with`） |
| [3/7] | 前端 typecheck + Vite build | **0**（51 modules、812 ms、产出 `ui/dist`） |
| [4/7] | 工作区 Clippy `-D warnings` | **0** |
| [5/7] | 边界 + 工作区测试 | **0**（protocol-parser 普通依赖无 `secure-store`；0 failed） |
| [6/7] | Protobuf/RPC | **0**（protoc 29.5、9 proto、3 TS、31 RPC） |
| [7/7] | Gitleaks ×3 | **0**（pre-commit 与 staged 均 **0 提交/0 字节**——树与暂存区为空故无内容可扫，**不等于「扫过且干净」**；仅区间 `d352ca2..933845a` 实扫 2 提交 32.74 KB，no leaks） |

`runtime-host` lib = **125 passed / 1 ignored**，与首次一致。

## 边界与遗留

未改候选（detached 树，源仓仍 `e99b8cd`、候选对象未导入源仓）、未动系统代理与全局设置、未合入/结卡/部署/代签。**正式停机超期仍不通过**（`shutdown()` 结构未变，夹具不覆盖该路径）。真实系统代理与宿主接线待 fix2 交还后验证。

过程留痕：首轮门禁两次在 [4/7] 静默挂起（日志停更 ≥6 min、cargo 全链 CPU 增量 0、无子 rustc、无 TCP），清理僵链与 `target/debug/.cargo-lock` 后同命令同树 **3.2 s 退出 0**，最终完整门禁 **84 s 退出 0**——判为本机残留进程争用，非候选缺陷。

[五处更正逐条对照、七项全日志、六例更正表、忽略项全清单](notes/2026-12-17-pCryoxy-PC14a-ready复验更正回执与七项门禁-zhn-tbxg2iah-win.md)。
