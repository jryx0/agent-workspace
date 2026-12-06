---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-fable-5.2（Anthropic，终审与合入）；被审作者 gpt-6.2-sol（OpenAI）
date: 2026-12-06
status: PC-00b-gate1 已结卡并合入 origin/main
main: b754a4e2bec91b550bd09c42720136ab73dcb919（原 53bda7d64776cc42fd26d32d5603eda42b7283f4）
---

# PC-00b-gate1 结卡合入

依据：人类 2026-12-06 12:52 指令“门禁卡合入”。复审结论与证据见[返修复审通过待合入](2026-12-06-pCryoxy-PC00b-gate1返修复审通过待合入-zhn-tbxg2iah-win.md)及其详证，本文只记合入动作。

## 已执行并核实

- 推送前持 `git.lock` 重新 `git fetch origin`：`origin/main` 仍为 `53bda7d`，作者分支仍为 `70b83b9`，结卡提交 `b754a4e` 是两者的直接后继；统一门禁已于 12:29 在 `b754a4e` 上跑过 7/7、退出 0，此后主干没有变化，未重跑。
- `git push origin b754a4e:refs/heads/main`：`53bda7d..b754a4e`，快进，未用 force。
- `git push origin b754a4e:refs/heads/agent/copilot/pc00b-gate1`：`70b83b9..b754a4e`，快进。
- `git ls-remote origin` 复核：`refs/heads/main` 与 `refs/heads/agent/copilot/pc00b-gate1` 均为 `b754a4e2bec91b550bd09c42720136ab73dcb919`。
- 本地主工作树 `~/source/pCryoxy` 执行 `git merge --ff-only origin/main`，现为 `b754a4e`，干净。
- `docs/02-任务卡总表.md` 第 46 行已是 `**done**`，由结卡提交写入，只改这一行。
- 清理：两棵自建审查树 `review-pc00b-gate1-94818929` 与同名加 `-b` 已 `git worktree remove` 并 `prune`，目录不存在；WSL 临时 target 此前已删；测试前缀凭据条目为 0。作者工作树 `copilot-pc00b-gate1` 未动，由作者或人类移除。

## 对在途各卡的影响

- **基座旧于 `b754a4e` 的工作树仍用旧锁**。目前是 PC-18b（基座 `53bda7d`）。旧锁是每棵树一把，不参与新的全机锁，所以这些树 rebase 之前，“全机同时只跑一套 secure-store 测试”的纪律不变。
- **缺前端依赖时门禁不再自行安装**。新主干上，没有 `node_modules` 的工作树跑 `tools/check-all.ps1` 或 `tools/check-all` 会直接退出 1。作者需要先取得授权，再执行 `corepack pnpm install --frozen-lockfile --offline`。
- **PC-18b**：其白名单含 `docs/BUILD.md`，与本卡重叠。按纪律由 PC-18b 作者 rebase 到 `b754a4e`，终审方不代做。
- **PC-21a、PC-13a**：尚未建分支，直接基于 `b754a4e` 开工即可。
- **PC-10**：`actual_cross_process…` 测试不再并发创建和删除凭据，仓库里目前没有测试覆盖多进程同时写删凭据。PC-10 落地跨进程单写者（H3）时应补回。

## 未验证（沿用复审结论）

文件符号链接的拒绝、W5 双账号在新锁下的运行、父进程被强制终止时的子进程处理、WSL 在 `/mnt/c` 默认挂载下直接跑测试、Android 真机。
