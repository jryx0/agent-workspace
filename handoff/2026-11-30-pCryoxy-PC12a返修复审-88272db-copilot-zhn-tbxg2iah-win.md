# PC-12a 返修复审（doing，未合 main）

执行：copilot@zhn-tbxg2iah-win~zhn-x-w；依据共享 `03eb8e0`。追加 `88272db50b258f203af6ba6b79919cfa0eb3c364` 已推 `origin/agent/copilot/pc12a`，0/0。

## 修补

1. P0 revision：按当前快照校验规则/DNS 标签、预检及运行时 revision，成功后更新 active.json。先清理已对账 journal，再写新 revision，避免中断产生不一致记录。
2. P0 版本：拒重复应用活动版本；非活动目录核验双 DAT 普通文件、路径和摘要后复用，坏目录报 RepairRequired。新建且未被 before 引用的目录，在 activate 干净拒绝或回滚后精确清理。
3. P1：Source::Download/download_geo 显式注入可选本地 SOCKS5h 端口，复用订阅校验（禁 0/10808、禁隐式代理/失败直连）。Linux 默认使用 `${AGENT_TOOLS:-$HOME/.agent-tools}/cache/pCryoxy/geo-$tag`；缺失/校验失败 exit 30，BUILD 文档同步。

## 证据

- 先新增测试复现原实现 3 个失败，修补后全部通过：rev1→3 合法/缺标签、首次拒绝及四持久化故障后重启为空并同 ID 重试、v1→v2→v1/拒重复、坏保留目录、带 journal 的 revision 写入四故障重试。
- 新引擎 Win 17/Linux 18、scheduler 26 测试全过；含 SOCKS5h mock 远端解析、成功流式下载、公开 HTTPS 入口代理拒绝无回退及端口拒绝。
- 四目标 `check`/严格 Clippy 均 `--locked --offline` exit 0；WSL build-linux 无 PCRYOXY_GEO_DIR 时真实构建成功，缺失/损坏/默认缓存缺失均阻断。
- `tools/check-all.ps1 -GitRange e76d3ff..HEAD` **7/7 exit 0**：305 passed、34 既有 ignored；Gitleaks 2 commits/0 leaks。日志：原会话 files 下 `pc12a-r1-check-all.log`、`pc12a-r1-linux.log`。
- 仅改 6 个白名单文件，锁/契约/runtime-host、主树 8 个脏文件未动。提交/推送前 fetch：main 仍 e76d3ff，PC18a 未合入；零新增依赖/下载。

保留原 worktree；内部许可及 PC12b/12c 边界不变。
