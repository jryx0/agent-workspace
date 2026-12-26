---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
status: doing（隔离验证账户四例补验完成，证据齐备待复核）
---

# 09 · PC-09-fix2 · Windows 隔离账户四例补验详证（2026-12-26）

## 一、授权、前提与进入隔离账户方式

- **所有者授权**：2026-12-26 本会话人类明确指示「授权四项补验」，并选择由所有者本人先在运行账户（非提权日常账户）终端执行一次 `runas /savecred /user:<隔离验证账户> cmd` 保存凭据。该操作产生一条运行账户凭据库内的 `runas` 保存凭据（所有者操作产物，非夹具凭据；按「不清理日常账户凭据」未清除）。
- **本会话执行身份**：仍为运行账户 `zhn_tbxg2iah\zhn_x`（已过滤 Medium IL）。四个测试进程均由 `runas /savecred /user:<隔离验证账户>` 启动，在隔离验证账户（本机既有已登记账户 `pcx-t2`，SID 后缀 -1003）的登录会话与用户 profile 内运行；由只读身份探针确认 `USERNAME=pcx-t2`、`USERPROFILE`/`LOCALAPPDATA` 均属该隔离账户 profile，`SESSIONNAME` 不存在（非交互桌面会话）。
- **口令**：仅所有者在本机终端输入一次，未由 agent 输入、未落盘、未进入对话或本文件。
- **约束沿用**：仅本次夹具的专属目录与凭据；不再枚举、复查或清理日常账户凭据；不追查日常账户；不改产品/卡/忽略属性；不启用 `WindowsRegistryProxy`、不设 `PC07_XRAY_BIN`、无真核。

## 二、冻结基准核验（未变，无差额）

- 只读 `git ls-remote` 产品 Gitee：`agent/codex/pc09-fix2`=`250deecfadb2354e54d512e56c542f1e030e65ad`、`main`=`d352ca21415422e0b6be6e140b9e6acd028a4e4c`。
- 独立临时裸仓（`objects/info/alternates` 只读指向产品仓对象库）`git fetch --no-tags <Gitee 产品仓>` 得同两引用；候选唯一父 `dd024e900dea8917831ae95d1b3c05e83b1b7ca4`、候选树 `55a149c91484453a2364a826cbe865c3e6a43d2e`。
- `git merge-tree --write-tree 250deec d352ca2` 退出 0 → 组合树 **`913810acdd328babb22c41e23ea30815c41634cc`**（与指定一致）；`git rev-list --merges 913810a -1` 0 条；`git diff --check d352ca2 913810a` 退出 0。
- `git archive 913810a | tar -x` 至隔离工作目录（338 文件）；五摘要逐项与 `6eb9949` 表一致：

| 文件 | SHA-256 |
|---|---|
| `Cargo.lock` | `e8518b2c455165c7715485c04e40bcfb8fa2b56e902199610769acf6e94a5a78` |
| `crates/runtime-host/src/host.rs` | `6682387b38409210e079bed0e9e779b433c8898909e2734f628b9e823e7cc0f7` |
| `crates/runtime-host/src/recovery.rs` | `715f51423ba4aae6c864b95be49804eaab177b494e1c47d286133a022baec23c` |
| `crates/daemon-server/src/gateway.rs` | `bce723a741ce5acfc33165d6e73c465ea0c0abda9e3db08e6ed59c3d1f508da9` |
| `crates/daemon-server/src/service.rs` | `72a83ab210b9b1d8fe3e0b699a2a73115d92ab038eb7f0b9c8ab401c0a28e83c` |

另实测（本次记录）：`storage/windows.rs`=`b99dd1c592fbab2171c3adee495b969570d45f28640797ff527a5a41c29e21ea`、`tests/lifecycle.rs`=`e3ea8ee0dfa4f18260b8f7b9fb94d967d24cdd978932d0c4f9863190ad58795a`（与 `686d629` 七摘要中的两项同树，无差额）。

## 三、构建与执行方式（含披露的执行方式差异）

- **构建（运行账户侧，离线）**：环境 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`、`RUSTC_WRAPPER=`（进程内置空，禁 sccache，不改共享配置）、`CARGO_HOME` 指向工具区离线缓存（497 crates）、`PATH` 前置工具链 bin、`CARGO_TARGET_DIR` 与 `TMP`/`TEMP` 置于隔离工作目录；`PC07_XRAY_BIN` 未设；`rustc 1.100.0 / cargo 1.100.0`。
  - `cargo test --locked --offline -p runtime-host --lib --no-run` → 退出 0，27.03s，产出 `runtime_host-362dca15743d2124.exe`。
  - `cargo test --locked --offline -p pcryoxy-daemon --test lifecycle --test thin_client --no-run` → 退出 0，22.72s，产出 `lifecycle-51818f8557745a59.exe`、`thin_client-108a6c6e9d26d44e.exe` 及 `pcryoxy-daemon.exe`（`CARGO_BIN_EXE_pcryoxy-daemon` 路径编译期已指向隔离工作目录可读可执行位置）。
- **执行（隔离验证账户身份）**：以 `runas /savecred /user:<隔离验证账户>` 启动本次自编只读包装器（`runner.exe`，源码在隔离工作目录，SHA-256 `bbf050d62cc6a4ee09fd1ef2863e6c25e66d3dcd165f5262cfde1ba28c4ea7c1`；测试完成后仅为其 `inspect` 增加 TEMP 扫描重编译为 `45e628ba72b37b8543b51d11e18b3dff36f98161b58654f5528698ed9b35cb21`，未再用于跑测试）。包装器以 `Command` 启动对应测试二进制：实参 `<测试名> --exact --nocapture --test-threads=1`，cwd 为对应 crate 目录，stdin 置空、stdout/stderr 合流入日志文件，`RUST_BACKTRACE=1`，退出后写结果 JSON；包装器不改测试代码、不改断言、不设产品环境。
- **测试二进制摘要**：

| 二进制 | SHA-256 |
|---|---|
| `runtime_host-362dca15743d2124.exe` | `ce0ed7c2f538aec48e74679a82d70256f28831cc534cabb61ad1d26f9826be40` |
| `lifecycle-51818f8557745a59.exe` | `8d25efdd49ab1f680501cb0573fcfd67b333684d1ca579fdf339dcd90896b592` |
| `thin_client-108a6c6e9d26d44e.exe` | `84aadb8a1664372685214c085d9cb50ed6398adc442adbec1dca07bceaf3bbee` |
| `pcryoxy-daemon.exe` | `31d34119625ce909d175cf07e6be9382e75a54ef07dc9443e92366bfec29e202` |

- **披露（偏差 1：驱动方式）**：本轮未在隔离账户内执行 `cargo test`，而是运行账户侧离线构建同树二进制后，以隔离账户身份直接运行测试 harness 单例（`--exact`）。原因：工具链位于运行账户 profile（隔离账户不可读，且此前约定不为隔离账户加 ACE）。断言层与二进制内容均来自 `913810a` 且摘要可核；如 G 要求必须隔离账户内 cargo 驱动，需另行安排工具链可读方案，本轮证据按此口径收件。偏差 2：包装器增加 `--nocapture` 与 `RUST_BACKTRACE=1`，仅影响输出呈现，不改变断言。
- **偏差 3（测试前预检）**：本轮未重复上轮四条全量套件；只执行 G 指定的四例各一次，不重跑；未执行 `--ignored`/`--include-ignored`。

## 四、四例逐次结果（每例精确命中一次，均 2026-12-26 +0800）

| # | G 指定 | 测试名（exact） | 命中/过滤 | 结果 | 开始 | 用时 | exit |
|---|---|---|---|---|---|---|---|
| T1 | `recovery.rs:422` | `recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references` | 1 / 132 filtered | 1 passed, 0 failed | 19:36:49 | 143 ms（test 0.08s） | 0 |
| T2 | `lifecycle.rs:99` | `recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind` | 1 / 5 filtered | 1 passed, 0 failed | 19:36:53 | 936 ms（test 0.87s） | 0 |
| T3 | `lifecycle.rs:257` | `rapid_win32_connect_disconnect_stress_recovers_endpoint` | 1 / 5 filtered | 1 passed, 0 failed | 19:36:58 | 203 ms（test 0.18s） | 0 |
| T4 | `thin_client.rs:110` | `thin_client_forwards_commands_confirmations_and_events` | 1 / 1 filtered | 1 passed, 0 failed | 19:37:02 | 239 ms（test 0.17s） | 0 |

日志原文（各次 `running 1 test` → `test <name> ... ok` → `test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; N filtered out`）：
- T1 另含预期标准错误行 `pcryoxy-daemon recovery: vault-reference`（来自测试对悬空引用分支的 `eprintln!`，非失败）；`1 passed; 0 failed; 0 ignored; 0 measured; 132 filtered out; finished in 0.08s`。
- T2 `finished in 0.87s`；T3 `finished in 0.18s`；T4 `finished in 0.17s`。
- 二进制的测试总数分别为：runtime-host lib 133；lifecycle 6；thin_client 2。四例过滤数（132/5/5/1）与总数吻合，说明每次调用仅命中目标一例，无额外用例执行。

### 逐项断言与覆盖层次（**B 层**：真实 Windows 命名管道/IPC/真实 `pcryoxy-daemon` 子进程/`WriterGuard`；无真核）

1. **T1 `recovery.rs:422`**（runtime-host 内联测试）：`open_headless(HostConfig::windows(...))` 在隔离账户真实 `LOCALAPPDATA%\.pc18-recovery-<pid>` 上经原生凭据后端初始化（写 `pCryoxy/v1/<hex>/master`，`CRED_TYPE_GENERIC`），随后断言：(a) `SecretRef::Missing` 时重开成功、`has_missing_secrets()` 为真、`config_revision=="2"`；(b) `SecretRef::from_stored(u64::MAX)` 悬空引用重开返回 `DiskMemoryDiverged`；(c) 两次重开后 `state.pointer.json` 字节不变。`Drop` 读 `vault/key-id` → `cmdkey /delete:pCryoxy/v1/<hex>/master` 断言成功 → `remove_dir_all` 断言成功。上轮因账户条件过滤未执行，**本轮实际执行并通过**。
2. **T2 `lifecycle.rs:99`**：3 轮 `run_local` 真实命名管道（每轮空连接 + 重绑定），断言每轮可读回已提交快照、重绑定后端点仍可用、失败即 `daemon failed before empty connection` 等 panic 条件未触发。`Drop` 定向删除凭据且断言 `fixture credential cleanup failed` 未触发；根目录删除断言成功。
3. **T3 `lifecycle.rs:257`**：以 `CreateFileW` 直连真实命名管道做快速连接/断开压力，结束后端点仍能服务新连接（`should_rebuild_on_accept_error` 232/BrokenPipe 重建路径）。同样带凭据 Drop 断言。
4. **T4 `thin_client.rs:110`**：真实 `run_local` + `DaemonClient`：连接后读 `configRevision=="1"`；`EventsOpen`/订阅流/`EventsClose` 转发；`ImportSubmit` → `unsupported_capability`（`DaemonNoCore`，未启带核心）；客户端断开重连后仍读回已提交配置修订。夹具名含 pid 与纳秒时间戳（`thin_client.rs:32–35`），Drop 定向删除凭据断言成功、目录清理错误忽略（`remove_dir_all` 容错），本轮执行后实测目录数 0。

## 五、清理证据（仅隔离验证账户口径；未触碰日常账户）

- **执行前基线**（19:36:43，隔离账户身份 `runner inspect`）：`LOCALAPPDATA`=隔离账户 profile；`.pcryoxy-*`/`.pc18-recovery-*` 夹具目录 **0**；隔离账户凭据库中 `pCryoxy` 目标计数 **0**（`cmdkey /list` 输出仅筛 `pCryoxy` 行，其余不落盘）；`cmdkey` 退出码 0。
- **四例夹具内置清理**：三处 `Drop`（`lifecycle.rs:41–59`、`thin_client.rs:41–59`、`recovery.rs:403–422`）均在 `vault/key-id` 可读时断言长度 16 → 定向删除 `pCryoxy/v1/<hex>/master` 且断言命令成功；若清理失败测试即 panic 失败。四例全部 1 passed，表示四条清理断言均成功；测试名下所述断言通过。
- **执行后复核**（19:37:07 及 19:38:29 两次，隔离账户身份）：夹具目录 **0**；`TEMP` 下 `pcryoxy*`/`.pcryoxy*`/`pc09*` 条目 **0**；隔离账户凭据库 `pCryoxy` 目标 **0**；无 `pcx-t2` 进程、无 `pcryoxy-daemon` 残留；`\\.\pipe\pcryoxy*` 命名管道 **0**。
- **范围声明**：以上检查只对隔离验证账户的凭据库/目录执行；本轮未以运行账户身份运行 `cmdkey`，未枚举、复查或清理运行账户（日常）的既有 `pCryoxy/v1/*` 78 条目标，也未对其中任何一条作新增/删除判断。
- **未认定**：本轮仅证明本次隔离账户内四例夹具清理成功且事后无 `pCryoxy` 目标；对运行账户既有残留与归属不作任何认定或推断。

## 六、现场与残留

- 隔离工作目录 `C:/Users/Public/pc09-win-verify`：含 `gitobj`（临时裸仓，alternates 只读指向产品仓对象库）、`src`（`913810a` 还原 338 文件）、`target`（离线构建产物）、`tools`（`runner.rs` 与两版 `runner.exe`）、`logs`（`build-rh.log`、`build-daemon.log`、`pre-inspect.txt`、`post-inspect.txt`、`post-inspect2.txt`、`t1–t4` 的 `.log` 与 `.json`）、`tmp`。**本轮保留供复核**（含日志与可复跑二进制摘要）；复核结束可整体删除，删除前未再运行测试。
- 探针临时文件（`pc09probe*`、`C:/tmp/pc09probe.rs`）已删除；草稿目录 `C:/tmp/pc09-win-four` 在写入共享仓后删除。
- 产品仓、任务卡、测试源码、忽略属性、公共错误映射：**未改**；未提交/合并/推送产品；未建合并提交。
- 共享仓 Git 锁：作业期间 `git.lock` 自 17:13:22 起被其他会话占用；本回执在取得锁后提交并双推核验（见 `memory/projects/pCryoxy.md` 记录与提交号）。

## 七、结论与状态

- 四例按 G `686d629` 指定行号，**各精确命中一次、全部通过（4/4，exit 0）**，均以隔离验证账户实际执行（B 层）。
- 技术收件口径建议：上轮「150 项收件 + 3 项不计合规 + 恢复例 0 执行」中的三例与恢复例现由隔离账户口径补证收件，是否改计合规由 G 裁定；本回执不自行改变计分。
- 09 仍 doing，H 未交还，06 冻结；交 `#pc09-b8-03` 汇总、`#g-review` 复审；未合入、结卡、部署、推产品。
