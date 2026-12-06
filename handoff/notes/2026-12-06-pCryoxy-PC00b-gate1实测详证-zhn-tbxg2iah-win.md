---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#gate1
model: gpt-6.2-sol（OpenAI，作者）；编排会话 claude-opus-5.5（Anthropic，仅 T2 自检/拉取/防撞核查/事后复核）
date: 2026-12-06
status: 实测详证，待独立终审
---

# PC-00b-gate1 实测详证

对应[送审摘要](../2026-12-06-pCryoxy-PC00b-gate1交付待终审-zhn-tbxg2iah-win.md)。以下时间为本机实跑；未安装工具或依赖，未复制或链接 `node_modules`。

## 1. 基座、范围与认领

- 父会话 S8 自检退出 0，规范 v3.0.12、压缩锁未锁、共享仓干净、工具检查通过（1 项 PATH 差异）、pCryoxy 无挂起。作者在 Git 锁内 `git pull --rebase origin main` 退出 0，复查无他人认领。两份共享记录均检查工作区干净，记忆分别只追加一行（历史字节不动），逐文件暂存。
- [认领与设计](../2026-12-06-pCryoxy-PC00b-gate1认领与设计-zhn-tbxg2iah-win.md) 对应共享仓 `54766f89efa492503866a1b66f85dd0e6f60ffe3`；共享仓 `bash env/git-sync.sh` 退出 0，Gitee、GitHub 均更新。Windows Git 的旧 WorkBuddy 凭据辅助程序路径打印缺失警告，但 pull、代理检查与两远端 push 成功；没有配置或代理绕行。
- 持锁 `git fetch origin`、`git worktree add <作者树> -b agent/copilot/pc00b-gate1 origin/main` 均退出 0。基座 `53bda7d64776cc42fd26d32d5603eda42b7283f4`。探针引用 `585c5620e3ac71eaea1b2d5596cf9e4570ac4005`，终版 `81cfce7dc36bbb4aed89a01f9477f321abdc4ccd` 仅在该实现上补文档。
- `git diff --stat 53bda7d..HEAD`：5 文件，+228/-39。`crates/secure-store/src/tests.rs` +172/-24，`tools/check-all.ps1` +26/-11，`tools/check-all` +21/-4，`docs/BUILD.md` +8，`docs/02-任务卡总表.md` +1。`git diff --check` 退出 0，五文件 UTF-8、无 BOM、LF；生产代码、Cargo 清单/锁、契约和生成物没有改动。
- `git push -u origin agent/copilot/pc00b-gate1` 退出 0，`git rev-list --left-right --count HEAD...@{u}` 为 `0 0`。作者工作树干净并保留；项目主树仍在 `53bda7d`，干净，无推 main、无合并。

## 2. Windows 双工作树锁探针（仅文件操作）

Windows 系统 API `SHGetFolderPathW(CSIDL_LOCAL_APPDATA)` 解析当前用户本地数据目录，锁为 `pCryoxy-tests\pc03-native-fixture.lock`。从盘根开始无跟随打开并保留各目录句柄，不共享删除；以常规单链接文件作为锁，`FILE_ATTRIBUTE_REPARSE_POINT` 一律拒绝。无需管理员，不截断、不移除、不抢锁。两个真实凭据子进程路径均沿用父进程持锁范围；不改生产凭据名称和 API。WSL 原生 Linux 用例不访问 Windows Credential Manager，Android 不编译该测试模块。

- Windows 设置 `CARGO_HOME` 为 `~\.agent-tools\runtimes\rust\cargo`，`RUSTUP_HOME` 为 `~\.agent-tools\runtimes\rust\rustup`，PATH 前置 `CARGO_HOME\bin`。全部构建设 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`。Cargo 指令遵循 `--locked --offline`，`fmt` 用原脚本参数。
- 改前基座 `cargo test -p secure-store --no-run --locked --offline` 退出 0；实现 `cargo fmt -p secure-store` 退出 0。两处分别 `cargo test -p secure-store --no-run --locked --offline` 各退出 0，各自在默认 `target` 生成 exe，未共享构建目录。第二树 `git worktree add --detach <探针树> 585c5620e3ac71eaea1b2d5596cf9e4570ac4005` 退出 0。
- A 为作者树，B 为同一代码提交的 detached 探针树；两边故意覆盖不同 `LOCALAPPDATA` 且均不创建该目录。直接用各自 exe 调用 `--exact tests::native_fixture_lock_probe --ignored --nocapture`，传 `PC03_FIXTURE_LOCK_MODE` 和 `PC03_FIXTURE_LOCK_SECONDS`。用 stdout 握手，`wait`/`acquire`/`release` 分别为等待前、已取锁、释放前的纪元毫秒。探针命令总退出 0。关键原始输出：

```text
exclusive-v-exclusive/A pc03-lock wait exclusive 1796519052784
exclusive-v-exclusive/A pc03-lock acquire exclusive 1796519052789
exclusive-v-exclusive/B pc03-lock wait exclusive 1796519052984
exclusive-v-exclusive/A pc03-lock release exclusive 1796519055790
exclusive-v-exclusive/B pc03-lock acquire exclusive 1796519055790
exclusive-v-exclusive PASS blocked=2806ms
exclusive-v-shared/A pc03-lock wait exclusive 1796519055900
exclusive-v-shared/A pc03-lock acquire exclusive 1796519055904
exclusive-v-shared/B pc03-lock wait shared 1796519055988
exclusive-v-shared/A pc03-lock release exclusive 1796519058904
exclusive-v-shared/B pc03-lock acquire shared 1796519058904
exclusive-v-shared PASS blocked=2916ms
shared-v-shared/A pc03-lock wait shared 1796519058983
shared-v-shared/A pc03-lock acquire shared 1796519058987
shared-v-shared/B pc03-lock wait shared 1796519059066
shared-v-shared/B pc03-lock acquire shared 1796519059070
shared-v-shared/B pc03-lock release shared 1796519060070
shared-v-shared/A pc03-lock release shared 1796519061988
shared-v-shared PASS overlap=1000ms
after-normal-exit/B pc03-lock wait exclusive 1796519062076
after-normal-exit/B pc03-lock acquire exclusive 1796519062081
after-normal-exit PASS wait=5ms
terminate-owner/A pc03-lock wait exclusive 1796519062173
terminate-owner/A pc03-lock acquire exclusive 1796519062177
terminate-owner/B pc03-lock wait exclusive 1796519062296
terminate-owner/B pc03-lock acquire exclusive 1796519062566
terminate-owner PASS A-exit=-1 kill=1796519062550 wait-after-kill=16ms
lock file retained; different LOCALAPPDATA env overrides ignored
junction-ancestor/B pc03-lock rejected (unsafe native fixture lock path)
junction-leaf/B pc03-lock rejected (拒绝访问。 (os error 5))
hardlink-leaf/B pc03-lock rejected (unsafe native fixture lock path)
symbolic-link skipped: 此操作需要管理员权限。
lock probes PASS
LOCK_PROBE_EXIT=0
```

- 仅用 `Stop-Process -Id <本次探针 A 的 PID> -Force` 验证异常退出；其余双树进程均正常结束（退出 0）。`New-Item -ItemType Junction` 分别造祖先与锁位测试，另 `New-Item -ItemType HardLink` 造锁位测试，用 `PC03_FIXTURE_LOCK_MODE=reject-path`、`PC03_FIXTURE_LOCK_REJECT_ROOT=<探针目录>` 调用相同开锁路径；目标目录未被写入，硬链接目标内容未变。正常的固定锁文件最终存在，不删除。未提升权限、未结束他人进程。

## 3. 缺依赖的隔离验证

作者树从未有过 `node_modules`。验证记录器置于作者树 `.gate1-verification\shims`（不使用共享仓临时目录），`pnpm`、`corepack`、`npm`、`cargo` 的 Windows `.cmd` 和 POSIX 记录器均置 PATH 最前。通过 `Get-Command`/`command -v` 核对解析，Windows 显式注入已有 Node 避免自动搜索重排 PATH；验证时指定不存在的 `CARGO_HOME`，证实缺前端提示甚至先于 Rust 工具链检查。另设 `COREPACK_ENABLE_NETWORK=0`、`npm_config_offline=true`。PowerShell 语法解析与 Git Bash `sh -n ./tools/check-all` 均成功。

| 实跑入口 | 退出码 | 诊断中的路径 |
|---|---:|---|
| `pwsh -NoProfile -File tools\check-all.ps1` | 1 | `node_modules\.bin\pnpm.cmd` |
| Git Bash `sh tools/check-all`（有 `pwsh`） | 1 | 同上，仍转交 PowerShell |
| Git Bash `sh tools/check-all`（PATH 隔离掉 `pwsh`） | 1 | `node_modules/.bin/pnpm` |
| `wsl -e sh -lc '<在 /mnt/c 的作者树执行 sh tools/check-all>'` | 1 | `node_modules/.bin/pnpm` |

四次都打印「先取得授权再执行 corepack pnpm install --frozen-lockfile --offline」，没有 `[1/7]` / `[1/6]`，记录器命中 0，未生成 `node_modules`，无安装、下载 0。代码审读：依赖齐全时仍按原顺序调用同一个 repo-local `pnpm run build`，PowerShell 的其他六项、SH 的既有 Protobuf/Gitleaks 条件和 Linux 构建均不改；未在依赖齐全的树实跑，不视为通过。

## 4. 串行验证命令与退出码

每次启动 Cargo 前均检查 Windows `Get-Process cargo,rustc,clippy-driver -ErrorAction SilentlyContinue` 和 WSL `ps -eo pid,comm,args | grep -E "cargo|rustc|clippy" | grep -v grep`，两个系统均无其他 Cargo/Rustc/Clippy 进程再开跑。真实 Windows 测试使用现有 `pCryoxy/pc03-test/` 等原测试前缀，未并发跑其他套件；手工探针不读写凭据。

| 平台 | 实跑命令（WSL 前缀见下） | 退出码及结果 |
|---|---|---|
| Win | `cargo test -p secure-store --locked --offline` | 0；21 通过，5 忽略（含手工探针） |
| WSL | `cargo test -p secure-store --locked --offline --target-dir $HOME/.cache/pc00b-gate1-target` | 101；4 通过、3 失败、3 忽略；`linux_tests.rs:15` 权限拒绝 |
| WSL 原生文件系统夹具 | 同命令，增加 `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER` 如下 | 0；7 通过，3 忽略 |
| Win | `cargo clippy -p secure-store --all-targets --all-features --locked --offline -- -D warnings` | 0 |
| WSL | `cargo clippy -p secure-store --all-targets --all-features --locked --offline --target-dir $HOME/.cache/pc00b-gate1-target -- -D warnings` | 0 |
| Android arm64 | `cargo clippy -p secure-store --target aarch64-linux-android --all-targets --all-features --locked --offline -- -D warnings` | 0 |
| Android x86_64 | `cargo clippy -p secure-store --target x86_64-linux-android --all-targets --all-features --locked --offline -- -D warnings` | 0 |

WSL 在同一 `/mnt/c` 作者树构建，无工作区副本；`findmnt -n -o FSTYPE,OPTIONS -T .` 显示 9p/DrvFS 且未启用 `metadata`。复跑只用 GNU `env --chdir` 把测试夹具工作目录切到原生文件系统的本次 target，权限检查仍启用：

```sh
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true CARGO_HOME=/mnt/c/Users/Zhn_X/.agent-tools/runtimes/rust/cargo
export PATH=$HOME/zigcc:/mnt/c/Users/Zhn_X/.agent-tools/runtimes/copilot/linux-x86_64-gnu/rust-1.100.0/bin:$PATH
cd /mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER="env --chdir=$HOME/.cache/pc00b-gate1-target"
cargo test -p secure-store --locked --offline --target-dir $HOME/.cache/pc00b-gate1-target
```

Android 用已有 NDK `29.0.14206865`，两个 `CC_*` 分别为 `<triple>24-clang.cmd`，`AR_*` 为同一 NDK 的 `llvm-ar.exe`；不声称 Android 真机验证。探针树的自有 `target` 删除后，`git worktree remove <探针树>`、`git worktree prune` 退出 0；删除 WSL `$HOME/.cache/pc00b-gate1-target` 及作者树 `.gate1-verification` 后确认不存在。正常持久锁文件及作者树保留。

### Windows 统一门禁（对终版退出 1，未验证 7/7）

`pwsh -NoProfile -File tools\check-all.ps1 -GitRange 53bda7d..HEAD` 在补文档前和终版各实跑一次，均退出 1，提示缺 `node_modules\.bin\pnpm.cmd` 并要求先获离线安装授权，无 Cargo 起跑。以下不使用跳过开关，而是在 PowerShell 按原脚本步骤单条串行实跑。

| 步骤 | 命令 | 退出码及结果 |
|---|---|---|
| [1/7] | `cargo fmt --all -- --check` | 0 |
| [2/7] | `cargo run --locked --offline -p plugin-sdk --example generate_types --features typescript -- --check ui/src/api/generated.ts` | 0，零漂移；ts-rs 有既有 serde 属性提示 |
| [3/7] | 原为 `node_modules\.bin\pnpm.cmd run build` | 未运行；人类未授权离线安装 |
| [4/7] | `cargo clippy --workspace --all-targets --all-features --locked --offline -- -D warnings` | 101，`tauri::generate_context!` 报 `frontendDist ../../ui/dist` 不存在 |
| [4/7] 补充 | `cargo clippy --workspace --exclude pcryoxy-app --all-targets --all-features --locked --offline -- -D warnings` | 0；只覆盖无桌面子集，不算 [4/7] 全通过 |
| [5/7] 解耦 | `cargo tree -p protocol-parser -e normal --locked --offline` | 0，输出匹配 `\bsecure-store\b` 为 0 |
| [5/7] 测试 | `cargo test --workspace --locked --offline` | 0，29 组结果共 316 通过、0 失败、35 忽略 |
| [6/7] | `node tools/check-proto.mjs $protoc` | 0，9 个 Proto、3 个 TS 摘要、描述符和 31 个 RPC 核验通过 |
| [7/7] | `gitleaks git --pre-commit --no-banner .` | 0，0 泄漏 |
| [7/7] | `gitleaks git --staged --no-banner .` | 0，含终版文档暂存扫描，0 泄漏 |
| [7/7] | `gitleaks git --log-opts='53bda7d..HEAD' --no-banner .` | 0，终版 2 提交、0 泄漏 |

Node 使用 `~\.workbuddy\binaries\node\versions\22.23.4-6`，Protoc 使用 `~\.agent-tools\venvs\copilot\protoc-29.5-win64\bin\protoc.exe`；仅在执行 `check-proto.mjs` 时将 `TEMP`/`TMP` 指向作者树根目录，描述符由检查脚本删除。Gitleaks 用 `~\.agent-tools\bin\gitleaks.exe`；未跳过 Git 钩子。

## 5. 终审要求

卡仍是 `doing`。非 OpenAI 厂商须独立终审；编排为 Anthropic，仅做开工协调和事后复核，是否另需第三厂商由人类/调度裁定。审查树需先获授权后执行 `corepack pnpm install --frozen-lockfile --offline`，确认下载 0 后复跑 7/7（含真正的前端产物和全工作区全特性 Clippy）。验收②从无依赖树复跑，不与装好前端的审查树混淆。
