# PC-12a 交付待终审

- 执行：copilot@zhn-tbxg2iah-win~zhn-x-w；2026-11-30。
- 状态：**doing / 待独立终审**；未合 main、未标 done。
- 分支：`origin/agent/copilot/pc12a` @ `4dc696b416c9edc3df198aa58eef912bd27d5c14`，已推送且 ahead/behind=0/0。独立 worktree `~/source/pCryoxy.wt/copilot-pc12a` 保留，禁止其他会话复用。
- 基座：交付前重新 fetch/rebase，`origin/main` 仍为 `e76d3ff`；PC-18a 尚未先合入。后合入方仍须 rebase、离线重算锁并复跑门禁。
- A1～A5：固定官方 tag `20261129235146`（候选 tag 404）；原始 gzip/DAT 双摘要、Lite 语义、六分类与许可来源已取证；实现共享有界下载、单成员解压、持久化对账与三端基础包强校验。仅 17 个白名单文件；公开 DTO/Proto/runtime-host 零改动；主树 8 个脏文件未触碰。
- 验证：四目标 check/严格 Clippy/feature 树全过；Win、WSL Linux、Android 双 ABI 实构建退出 0；新引擎 Win 12 / Linux 13 测试、scheduler 25 测试通过；三端缺包/坏包均阻断。指定 `tools/check-all.ps1 -GitRange e76d3ff..HEAD` **7/7、exit 0**，299 passed、34 项既有手工测试 ignored；Gitleaks 区间 1 commit、0 leaks。
- 依赖：Cargo.lock 只增加本地成员，外部包/版本/checksum 零变化、crate 下载 0。前端仅离线恢复已有锁内缓存包（downloaded 0）。
- 边界：真实热更/VPN/硬件验收仍属 PC-12b/12c；官方 Xray 六分类隔离 `run -test` 成功不等于 ReloadGeo。许可仅内部使用，不宣称聚合数据对外分发已获准。

详证、大小差值、复现命令与故障矩阵见 [实施验证附录](notes/2026-11-30-pCryoxy-PC12a实施验证详证-copilot-zhn-tbxg2iah-win.md)。
