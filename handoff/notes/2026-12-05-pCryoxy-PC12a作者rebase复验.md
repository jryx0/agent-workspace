# PC-12a 复验环境与证据

project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#pc12a
model: GPT-6.1 Sol (gpt-6.1-sol)

## Windows 进程环境

```powershell
$env:CARGO_HOME = "$HOME\.agent-tools\runtimes\rust\cargo"
$env:RUSTUP_HOME = "$HOME\.agent-tools\runtimes\rust\rustup"
$env:RUSTUP_AUTO_INSTALL = "0"
$env:PATH = "$HOME\.workbuddy\binaries\node\versions\22.23.4-6;$env:CARGO_HOME\bin;$HOME\.agent-tools\bin;$env:PATH"
$env:npm_config_offline = "true"
$env:npm_config_frozen_lockfile = "true"
$env:CI = "true"
```

Rust 1.100.0、Node 22.23.4、项目 pnpm 12.21.0 均复用。无需安装依赖。四目标为：
`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、
`aarch64-linux-android`、`x86_64-linux-android`。
Windows 执行测试和 Windows/Android 两目标 Clippy，WSL 执行 Linux 测试/Clippy/build-linux。

## WSL 环境

Ubuntu-24.04，Windows 同一 worktree；没有 WSL 工作区副本。
Linux Rust 路径为工具区 `runtimes/copilot/linux-x86_64-gnu/rust-1.100.0/bin`；
`CARGO_HOME` 使用 Windows 同一工具区 `runtimes/rust/cargo` 的既有 registry。
`AGENT_TOOLS` 指向 Windows 工具区，unset PCRYOXY_GEO_DIR，验证脚本默认 Geo 缓存路径。
临时 cc wrapper 仅调用既有 Zig 0.16.0：
`zig cc -target x86_64-linux-gnu.2.39`，过滤 cc-rs 的 Rust `--target=x86_64-unknown-linux-gnu`。
设置 `CC` 和 `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER` 指向该 wrapper，
Zig 缓存使用既有工具区及本会话临时目录；无系统配置修改。

## 命令与退出码

1. `startup-check.sh --project pCryoxy`：0，v3.0.12，共享仓 clean/unlocked，工具通过，本项目无挂起。
2. 共享仓 `pull --rebase origin main`、项目 `fetch origin`：均 0，指定 SHA 匹配。
3. `git rebase origin/main`：首次 1（tools/build-linux 两处预期冲突）。
4. `git restore --source=origin/main --worktree -- Cargo.lock`：0；
   `cargo update --workspace --offline`：0，仅加入 core-updater，未手改锁。
   `git rebase --continue`：0，两个提交均保留。
5. `git range-diff --no-color e76d3ff..88272db ec9c9ab..HEAD`：0。
   首提交 4dc696b→4c9ff68 仅上游 daemon 上下文适配；88272db→2a7285d 完全等价。
6. `cargo test -p core-updater -p engine-scheduler --locked --offline`：Win/WSL 各 0。
7. `cargo clippy -p core-updater -p engine-scheduler --all-targets --target T --locked --offline -- -D warnings`：四目标各 0。
8. WSL `sh tools/build-linux`：0；包含 pcryoxy-daemon 的 release build、
   SHA256SUMS 校验、Geo 校验和 dist Geo staging。
   daemon SHA256：`9292d816f08ed17f6db041a057fae32eba939a2ba1f99219755472328f3558e8`。
9. `tools/check-all.ps1 -GitRange ec9c9ab..HEAD`：0，7/7，
   workspace 313 passed、34 既有 ignored；frontend 类型/Vite、DTO/Proto 零漂移均过。
10. `gitleaks git --log-opts=ec9c9ab..HEAD --no-banner .`：0，2 commits、113,832 bytes、0 leaks。
11. 外部锁包全文比较：471 条，条目与 checksum 差异均 0；验证后工作树 clean，diff --check 0。
12. `git push --force-with-lease=refs/heads/agent/copilot/pc12a:88272db50b258f203af6ba6b79919cfa0eb3c364 origin HEAD:refs/heads/agent/copilot/pc12a`：0。
    ls-remote 0，作者分支新 SHA `2a7285d9e32a400138e4536bf4587a892b145381`，
    main 仍 `ec9c9abb8ae34e5123ded51955f6e7ff90aee556`，ahead/behind 0/0。

## 失败与限制

WSL 临时 runner 的 CRLF（exit 2）及选错既有 cache 缺 zeroize（exit 101）
均在构建前失败；只修本会话 runner，不改产品代码、不下载包。
验证后统计脚本首次断言失败：Tee-Object 未收集 Write-Host 流，改用完整工具输出，
确认 ALL CHECKS PASSED 和 SERIAL VALIDATION PASSED；不是门禁失败。
没有并行门禁，不运行/修改其他 worktree；没有生产 GeoRuntime、硬件掉电、
Android 真机/APK 或特权服务实测。未改变任何 ignored 用例。
Cargo 锁重算是唯一不带 --locked 的 Cargo 操作；所有测试、Clippy、构建仍 locked/offline。

本地完整原始证据（不放共享仓，避免同步项目编译输出）：
`~/.copilot/session-state/7773f022-a9bd-4ad1-9c21-62ce1e8584ef/files/` 内
`serial-validation.log`、`windows-tests.log`、三份 Windows/Android Clippy 日志、
`range-diff.log`、`check-all.log`、`gitleaks.log`。
