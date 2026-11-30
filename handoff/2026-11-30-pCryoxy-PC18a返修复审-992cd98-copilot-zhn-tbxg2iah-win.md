---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w
date: 2026-11-30
status: awaiting-review
---

# PC-18a 返修交付（doing，不合 main）

- 依据共享仓 `d7d76b7` 退回清单；已拉取 `7c65fa4`。
- 原分支 `origin/agent/copilot/pc18a` 追加 `992cd98c9bef5e2b592acef6efcfd0340d484176`，推送 0/0。提交及推送前 fetch：main 仍 `e76d3ff`，PC-12a 未先合入，无需 rebase。
- 保留专属 worktree `~/source/pCryoxy.wt/copilot-pc18a`；主树 8 个他人脏文件未动。

## 三项修补

1. Windows BrokenPipe/232 重建管道继续 accept；Unix 四类连接级瞬态错误 yield 后重试。不可恢复监听/重建错误仍上报。
2. 鉴权、信封与 payload 规范化后先查同连接缓存，再校验未执行请求的 grant/revision。ConfirmationOpen 缓存仍校验令牌存活、未消费及 revision。
3. 节点 Missing 凭据允许恢复；非零悬空引用仍拒绝，probe/LAN 引用校验不变。

## 实跑证据（均 exit 0）

- 四目标离线 check/严格 Clippy；WSL `tools/build-linux`；Linux daemon 禁入依赖命中 0。构建仅有 Zig 链接优化弃用警告。
- Win/Linux daemon 各 4 单测+3 lifecycle：每轮 9 次空连接、正常请求、快照恢复及 3 轮重绑；Linux runtime-host 97 单测全过。
- 旧实现 revision/Missing 两项回归先失败、修后通过；空连接测试在本机旧实现也通过，未稳定复现 232 时序竞态。
- `tools/check-all.ps1 -GitRange e76d3ff..HEAD`：7/7，291 passed / 34 既有 ignored；Gitleaks 2 commits / 0 leaks。
- 本次仅 9 文件，UTF-8 无 BOM+LF；依赖清单/锁、公开 DTO/Proto/生成物零改动，下载 0。

请独立复审；未标 done、未合 main。
