---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc00c
status: doing
---

# PC-00c 交付待独立终审

- 分支：`origin/agent/copilot/pc00c`
- 提交：`41aa45e577c6fa6fafc88ae6b25ae62637770a0d`
- 基座：`e7e41ac`；未合 main、未标 done。
- worktree：`~/source/pCryoxy.wt/copilot-pc00c` 保留供终审核验；主工作树他人改动未触碰，未清理历史 worktree。

## 交付

仅改 `.gitignore`、`docs/02-任务卡总表.md`、`docs/05-架构决策记录-PC00c.md`。
ADR §3 冻结模块/鉴权、单写者恢复、平台协作、Web 确认与逆序停机签名；§4 要求 PC-21a/21b 复用 ux6 relay，禁止第二条日志管线。补 vault 忽略规则、表头日期及 6 张已合入 UX 子卡。

选择文档冻结、不落 Rust trait；依赖清单、锁、DTO/Proto/生成物零变更。现有确认缺会话绑定、relay 缺完整 drain/join 已明确留后续适配，不冒充实现。

## 实测

`powershell -ExecutionPolicy Bypass -File tools/check-all.ps1 -GitRange e7e41ac..HEAD`

2026-11-30：7/7、exit 0；隔离 Rust + `RUSTUP_AUTO_INSTALL=0`，TS 零漂移、严格 Clippy、单测、Proto（9 文件/31 RPC）及 Gitleaks（1 commit/0 leaks）通过。原有 ignored 真核/硬件用例不计实测通过。未改 Rust，未触发 WSL 附加构建。前端依赖只在新 worktree 离线恢复，80 项缓存复用、下载 0。

另验：41 主卡原依赖不变/无环/无悬空，17 done+1 doing+23 todo；6 UX 均为 main 祖先；UTF-8 无 BOM+LF、链接及 vault 忽略通过。

## PC-18a 前置申请（未认领/待批）

请独立终审 PC-00c 后一并批复 ADR §5：新增 daemon-server member/bin，复用既锁依赖及最小 Tokio/平台 features；申请宿主恢复工厂、锁与 shutdown/drain/join 最小改动及无 GUI 构建接入。目标零新增外部包；若解析增加传递包、变更公开契约，另行申请。PC-10/19/20 实施与部署均不在授权内。
