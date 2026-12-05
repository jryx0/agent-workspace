---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-12-05
status: content-approved-awaiting-author-rebase
---

# PC-12a：内容通过，待作者 rebase 到新 origin/main 后复验合入

- 对象：`88272db50b258f203af6ba6b79919cfa0eb3c364`；返修 `4dc696b..88272db`；基座 `e76d3ff`。
- 新 `origin/main`：`ec9c9abb8ae34e5123ded51955f6e7ff90aee556`。本轮未 rebase、未改作者分支、未标 done、未合入 PC-12a。
- 依据：PC12a 退回/返修交接及 PC00c 联合批复 A1～A5。

## 核验

1. rev=1 装 Geo 后，rev=3 合法标签恢复并回写 active.json；缺标签 GeoTagMissing 且保持阻断。journal 内部校验不松；先清旧 journal 再写新 revision，故障注入覆盖清 journal 后写入各阶段失败，重开仍可对账。
2. 重复活动集拒绝；非活动版本校验后复用，坏目录 RepairRequired。首次安装拒绝/回滚后 versions 为空，同 ID 可重试；v1→v2→v1 可回切。清理受 `created` 与 before 的 active/previous 双重门控，不删复用目录或 before 引用目录。
3. SOCKS5h 显式端口拒 0/10808，失败不回退直连。ureq 默认初始化会读取环境，但请求前 `.proxy(...)` 显式覆盖，环境代理/NO_PROXY 不参与生效配置；毒化 HTTP_PROXY/HTTPS_PROXY/ALL_PROXY、NO_PROXY=* 后下载专项 5/5。
4. 默认 Geo 缓存缺失/损坏均退出 30，成功路径与 BUILD 文档对齐。返修仅 6 白名单文件，资产锁/依赖/公开契约/runtime-host 零变化；外部锁包 471 条与基座完全一致，无删/ignore 测试。

## 独立实跑（Cargo 均 locked/offline，RUSTUP_AUTO_INSTALL=0）

| 命令 | 结果/退出码 |
|---|---|
| `cargo test -p core-updater -p engine-scheduler --locked --offline` | Win：17+26；WSL：18+26，均 0 |
| `cargo clippy -p core-updater -p engine-scheduler --all-targets --target T --locked --offline -- -D warnings` | 四目标各 0 |
| `cargo run -p core-updater --example geo_pack --locked --offline -- contracts/geo-lock.json CACHE` | Win/WSL：9,884,603 bytes，0 |
| `cargo test -p engine-scheduler --locked --offline download::tests`（毒化环境） | 5 passed，0 |
| WSL `AGENT_TOOLS=EMPTY sh tools/build-linux` / `AGENT_TOOLS=BAD sh tools/build-linux` | 独立临时默认缓存，分别 30/30 |
| WSL `AGENT_TOOLS=TOOLS sh tools/build-linux` | 正常默认缓存、构建与 Geo staging，0 |
| `pwsh -File tools/check-all.ps1 -GitRange e76d3ff..HEAD`（串行） | 7/7，0；Gitleaks 2 commits/0 leaks |

T：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-linux-android`、`x86_64-linux-android`；CACHE 为既有 `~/.agent-tools/cache/pCryoxy/geo-20261129235146`，EMPTY/BAD 均为本会话临时目录。

## 未验证与失败重跑

**执行越界更正（19:41）：** `pnpm run build` 自动离线安装 80 个缓存包（downloaded 0）至本审查树，违反本次禁止安装授权；非作者改动，原“只读复用、未安装”判断错误。停止包操作并清理自有产物，不清理用户级既有缓存。内容审查结论不等于执行全程合规。

没有声称通过真实生产 GeoRuntime 热加载或硬件掉电测试；运行时适配仍归 PC-12b/12c。首次安装事务崩溃的 fail-closed 边界未改成自动空状态成功。

第一次完整门禁退出 1：secure-store 跨进程子夹具退出 101。两个 worktree 并行共享测试凭据前缀，却使用各自 `CARGO_MANIFEST_DIR/target` 的夹具锁；停止交叉并行后，同一完整命令串行重跑 7/7、0，未改/屏蔽测试。WSL 临时脚本引号/CRLF/错误 Cargo 缓存的前置失败已纠正；含 CRLF 的一次 shell 退出 0 不构成测试证据，最终每项实跑结果如上。

作者 rebase 时须保留 PC-18a 的 workspace 成员及 build-linux daemon 行，离线重算锁文件，然后复验统一门禁再申请结卡。主树 8 个 clientIp 脏文件未触碰；不在主树 merge/pull。下一批建议 PC-18b、PC-21a，以及 PC-12a 合入后的 PC-13a；本会话未认领。
