---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-fable-5.2（Anthropic，终审）
date: 2026-12-06
status: 返修复审详证（结论：通过，待授权合入）
---

# PC-00b-gate1 返修复审详证

对应[返修复审通过待合入](../2026-12-06-pCryoxy-PC00b-gate1返修复审通过待合入-zhn-tbxg2iah-win.md)。被审 `70b83b9d227d0bb8e8c85a516350d3a7b2261262`，基座 `53bda7d64776cc42fd26d32d5603eda42b7283f4`。时间为 2026-12-06 11:58～12:30 UTC+8 本机实跑。

## 1. 环境与防撞

- 模型核对：本地会话记录中本轮调用为 `claude-fable-5.2`。作者送审 handoff 标注代码作者 `gpt-6.2-sol`，续作核验 `gpt-6-astra`，均为 OpenAI。
- `startup-check.sh --project pCryoxy`：规范 v3.0.12、压缩锁未占用、共享仓干净、工具基线通过、pCryoxy 无挂起。持 `git.lock` 执行共享仓 `pull --rebase`（`1a46229`）和项目仓 `git fetch origin`：`origin/main` 仍为 `53bda7d`，送审分支 `70b83b9`，合并基 `53bda7d`。
- 沿用上一轮的两棵 detached 审查树，持锁 `git checkout --detach 70b83b9`：A 为 `~/source/pCryoxy.wt/review-pc00b-gate1-94818929`（有前端依赖），B 为同名加 `-b`（无 `node_modules`）。各自 `cargo test -p secure-store --locked --offline --no-run`。
- 每次启动 cargo 或测试程序前检查 Windows 与运行中的 WSL 无 `cargo`、`rustc`、`clippy-driver`、`secure_store-*`；本轮期间没有遇到其他会话的 Rust 进程。

## 2. 范围

- `git diff --stat 53bda7d..70b83b9`：5 个文件 +365/-105，全部在白名单内。
- `git diff --stat 81cfce7..70b83b9`：`crates/secure-store/src/tests.rs`、`docs/BUILD.md`，+175/-104。
- `tools/check-all`、`tools/check-all.ps1`、`docs/02-任务卡总表.md` 在 `81cfce7` 与 `70b83b9` 的 blob 相同。
- 分支历史：`585c562`、`81cfce7`、`4c6aef3`、`70b83b9`，后两个为返修追加。`git diff --check` 退出 0；两个改动文件无 BOM、LF。

## 3. 锁探针（不访问凭据）

两边设置不同的假 `LOCALAPPDATA` 和 `CARGO_TARGET_DIR`。时间戳为 Unix 纪元毫秒；`exit` 是进程退出前打印的。

```text
[1] A exclusive 持 3 s，B exclusive 等待
  A acquire 1796529784532 | B wait 1796529784600 | A exit 1796529787533 | B acquire 1796529787535   等待 2935 ms
[2] B exclusive 持 3 s，A exclusive 等待
  B acquire 1796529787557 | A wait 1796529787571 | B exit 1796529790557 | A acquire 1796529790560   等待 2989 ms
[3] 正常退出后再取：B wait 1796529790577 | B acquire 1796529790581
[4] 单进程 local-shared：reader-a acquire 1796529790602 | reader-b acquire 1796529790602 | reader-b release 1796529790652 | reader-a release 1796529790652
[5] A exclusive 持 3 s，B local-shared：A exit 1796529793676 | B reader-a acquire 1796529793678
[6] A exclusive 持锁时 os.rename(%LOCALAPPDATA%\pCryoxy-tests) -> WinError 5；Stop-Process -Id <A> 后 0.265 s B acquire
[7] 锁文件保留，size 0，nlink 1；假 LOCALAPPDATA 与 target 目录未被创建
```

不安全路径（`reject-path`，私有临时目录，测后逐项删除）：junction 作祖先、junction 作锁目录、硬链接锁文件返回 `unsafe native fixture lock path`；锁文件名是 junction、锁文件名是目录返回 `os error 5`；普通目录对照组被接受。junction 目标无新增文件，硬链接目标哈希不变。

## 4. 两棵树并发跑真实测试

做法同上一轮：Python `subprocess.Popen` 同时启动 A、B 两个测试程序，工作目录各自为 `crates\secure-store`，每轮交换先后顺序。各组前后 `cmdkey /list` 含 `pc03` 的条目均为 0。

| 组 | 启动参数 | 轮数 | 有失败的轮数 | 耗时 |
|---|---|---:|---:|---|
| orphan | `--exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis` | 12 | 0 | 共 6 s |
| 父子测试 | `--exact tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup` | 30 | 0 | 共 171 s |
| missing-master-key | `--exact tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision` | 20 | 0 | 共 20 s |
| 完整测试 | 无 | 10 | 0 | 见下 |

完整测试逐轮（`通过/失败/忽略` 与 libtest 报告的耗时，后启动一方的耗时含等锁）：

```text
round 01 first=A  A 21/0/5 43.06s   B 21/0/5 133.25s
round 02 first=B  A 21/0/5 84.49s   B 21/0/5 43.00s
round 03 first=A  A 21/0/5 42.90s   B 21/0/5 101.77s
round 04 first=B  A 21/0/5 84.06s   B 21/0/5 42.53s
round 05 first=A  A 21/0/5 42.83s   B 21/0/5 84.11s
round 06 first=B  A 21/0/5 83.92s   B 21/0/5 42.61s
round 07 first=A  A 21/0/5 43.05s   B 21/0/5 84.58s
round 08 first=B  A 21/0/5 84.31s   B 21/0/5 42.60s
round 09 first=A  A 21/0/5 42.64s   B 21/0/5 84.05s
round 10 first=B  A 21/0/5 84.27s   B 21/0/5 42.66s
```

第 1、3 轮 B 多用了约 49 s 和 18 s。事后检查：作者工作树和 PC-18b 工作树没有新编译的 secure-store 测试程序，当时也没有记录到其他 Rust 进程，原因未查明。

## 5. panic 注入（变异验证）

在 B 树 `crates/secure-store/src/tests.rs` 的父测试里，紧跟“向所有子进程发送 `go`”的循环之后临时加一行 `panic!("claude-review injected panic after go");`，重新编译后只跑这条测试：

```text
INJECTED_RUN exit=101 elapsed=2853 ms
panicked at crates\secure-store\src\tests.rs:676:5: claude-review injected panic after go
surviving secure_store processes: 0
pc03 credentials after injected panic: 0
leftover fixture dirs: 24
```

24 个目录是被终止的 3 个子进程各自的 8 个夹具目录（只含 `key-id` 等文件，无重解析点），已删除。随后 `git restore`，B 树干净，HEAD 仍为 `70b83b9`，并重新编译回原版。

## 6. 缺前端依赖（验收②）

在无 `node_modules` 的 B 树执行，条件同上一轮（PATH 最前放 `corepack`、`pnpm`、`npm`、`npx`、`cargo` 记录桩，`CARGO_HOME` 指向不存在的目录）。`pwsh check-all.ps1`、Git Bash `sh check-all`（有 `pwsh`）、Git Bash（PATH 去掉 `pwsh`）、WSL `sh check-all` 四次都退出 1，打印授权提示，没有出现任何 `[n/m]` 步骤。事后 `node_modules`、`ui/dist` 不存在，记录桩日志为空。

## 7. 统一门禁与其余复跑（验收③）

| 命令 | 结果 |
|---|---|
| A 树 `check-all.ps1 -GitRange 53bda7d..70b83b9` | 退出 0，7 步全部出现；29 组测试 316 通过、0 失败、35 忽略；secure-store 21 通过 5 忽略，42.45 s；Gitleaks 区间 4 个提交 0 泄漏 |
| A 树结卡提交 `b754a4e` 上 `check-all.ps1 -GitRange 53bda7d..HEAD` | 退出 0；同样 316 通过、0 失败；secure-store 42.16 s；Gitleaks 区间 5 个提交 0 泄漏 |
| WSL `cargo test -p secure-store --locked --offline`（夹具工作目录在 Linux 原生文件系统） | 退出 0，7 通过 3 忽略 |
| WSL `cargo clippy -p secure-store --all-targets --all-features --locked --offline -- -D warnings` | 退出 0 |
| Windows 同上，`--target x86_64-pc-windows-msvc`、`aarch64-linux-android`、`x86_64-linux-android` | 均退出 0 |
| `cargo fmt --all -- --check` | 退出 0 |

## 8. 结卡提交

在 A 树持 `git.lock` 提交 `b754a4e2bec91b550bd09c42720136ab73dcb919`，父提交 `70b83b9`，只改 `docs/02-任务卡总表.md` 第 46 行（`doing` 改 `**done**` 并写入验收摘要），提交身份 `zhn-copilot <copilot@zhn-tbxg2iah-win>`，带 `Agent: copilot` trailer，未使用 `--no-verify`。`origin/main`（`53bda7d`）是它的祖先，可以快进。**未推送**，该提交目前只存在于 A 树的 detached HEAD。

## 9. 清理与保留

WSL 临时 target、记录桩目录、私有链接探针目录已删除。两棵审查树保留：A 树 HEAD 为 `b754a4e`，B 树为 `70b83b9`，跟踪文件均干净。主工作树、作者工作树、作者分支未改动。`%LOCALAPPDATA%\pCryoxy-tests\pc03-native-fixture.lock` 按设计保留。
