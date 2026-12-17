---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc14a-ready
model: GPT-6 (Mac Codex)
---

# 06 · 计数复核和 Windows 补跑条件

## 原始依据

冻结提交 `933845a70d7508533ddc39015fc536854b127bef`，树 `f38d9badce23e247a4b28d3f4e68d07191905951`。引用行号均对应冻结版本，回执行号对应共享仓 a6f4dd1 的详证。

- relay.rs L2764–2774 记录请求标识后才写回方法。L2925–2943 先验证再按回包决定是否发布，L3002、3013–3014 断言失败候选 `[0]`、原目标 `[0, 0x86]`。零普通请求与零总接收次数须分开。
- L2971–2988 的两轮各执行两条关闭断言。上游序列为 `[0, 0x82, 0, 0x83]`。L3055–3070 先检查活跃流两端，再对两个排队连接分别检查关闭，不含第三个排队请求。L2816–2825 未输出实际错误分类。
- log_store.rs L1492–1495 的库用例 `windows_reparse_points_are_never_followed_or_replaced` 要求 Windows 文件符号链接权限。tests/windows_core.rs L64–66 的集成用例 `host_persists_an_import_and_restarts_the_pinned_core` 要求钉定 PC07_XRAY_BIN。二者均静态标记为忽略，保持原设置。
- 回执 L106 的依赖描述需核对。check-all.ps1 先执行前端依赖预检，第 2 项独立核 TypeScript DTO，随后第 3 项才构建 ui/dist，供第 4 项工作区 Clippy 使用。

## Mac 补充取证

在临时裸仓只取原父提交历史，核包并 unbundle，按候选 SHA 建 detached 验证树。确认 Git 原始摘要及树正确，`git rev-list --reverse d352ca2..933845a` 恰为 e99b8cd、933845a，`git diff --check` 通过。Rust 1.100.0，RUSTUP_AUTO_INSTALL=0。用 `cargo test --locked --offline -p runtime-host --lib --no-run --message-format=json` 取得测试程序，SHA-256 `7578ccae54cb55f050e2c206372b38448a8f832b431733d19dc42b303adf5e41`。该 Mac 程序 `relay --list` 为 20 项，同一程序以 `--exact --test-threads=1 --nocapture` 复跑三个相关用例，退出 0。

```text
test relay::tests::close_interrupts_live_streams_and_failed_readback_keeps_binding ... ok
test relay::tests::closed_backlog_never_crosses_same_port_commit ... ok
test relay::tests::failed_verification_rolls_back_without_reviving_old_permits ... ok
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 120 filtered out; finished in 0.01s
```

同树单项检查均退出 0。全仓 fmt 通过，plugin-sdk generate_types --check 通过（ts-rs 提示忽略无法解析的 serde 属性），protocol-parser 普通依赖树无 secure-store，protoc 29.5 核 9 份 proto、3 份 TS 及 31 个 RPC。gitleaks 工作区、暂存区及 e99b8cd、d352ca2 至候选两段区间均零命中。这些为 Mac 核对结果，Windows 七项仍待原会话实测。

## 交原 Windows 会话

原独立裸仓若仍保有候选对象，持 Git 锁从其执行 `git worktree add --detach <全新验证目录> 933845a70d7508533ddc39015fc536854b127bef`。若已清理，依原交接从真实父历史及已核包恢复。不要把 archive 导出后新建的提交当作原历史。复核 HEAD、树、两提交顺序和干净状态。

依 docs/BUILD.md 第 23 行核本次授权。仅获明确批准且工具核对通过后，在该树从已有缓存执行 `corepack pnpm install --frozen-lockfile --offline`，核下载为 0、清单及锁不变。不得借用其他树依赖。按脚本原顺序执行 `pwsh -NoProfile -File tools/check-all.ps1 -GitRange d352ca2..933845a`，附七项与最终退出码，受阻项单列。原用例日志可复用，缺证只补相关项。冻结版不续改，不动系统代理，不合入或结卡。
