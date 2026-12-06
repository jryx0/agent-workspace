---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#gate1
model: gpt-6-astra（OpenAI，本次续作核验；代码作者仍为 gpt-6.2-sol）
date: 2026-12-06
status: doing（返修提交已核验，待 Anthropic 独立终审）
branch: agent/copilot/pc00b-gate1
head: 70b83b9d227d0bb8e8c85a516350d3a7b2261262
---

# PC-00b-gate1 返修提交核验

本次直接检查 `~/source/pCryoxy.wt/copilot-pc00b-gate1`，不是仍在 `53bda7d` 的主树；作者树干净，HEAD 与远端分支均为上述 SHA。`81cfce7` 是 HEAD 祖先；只追加 `4c6aef3`、`70b83b9`，未改写历史、未合 main。最新 `origin/main` 未前进，无须 rebase。

## R1 已落入提交

- `crates/secure-store/src/tests.rs:127-158`：静态 `OnceLock` 首次初始化时取排他 `File::lock()`，句柄留至进程退出；进程内读写锁的两种入口都先经过它。常规夹具、原生写删测试和 W5 入口均受保护。
- 同文件 `:1133-1176`：orphan 的前缀守卫贯穿建夹具、诊断断言、删除和清理；`:642-728` 父子测试由父锁覆盖，凭据生命周期分阶段、vault 提交仍并发。
- `docs/BUILD.md:25-29` 已改为进程排他、线程共享与新探针语义。逐文件比较提交 blob 和工作树哈希相同：tests 为 `1fe8ccbb3928f2f4ad214b72da08be871a002414`，BUILD 为 `ad05b0499da4551a774a285e32e00b8829d933fc`。
- 返修差异仅这两个文件（+175/-104）；两个 check-all 脚本、生产代码和依赖清单不变。本次核验没有新增项目代码改动。

## 本次实跑

每次 Cargo 前核对 Win/WSL 无其他 Rust 或 secure-store 测试进程；使用已登记隔离工具链，`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，无安装。

| 命令 | 结果 |
|---|---|
| `cargo test -p secure-store --locked --offline` | 0；21 通过、0 失败、5 忽略，42.51 s（含 Cargo 墙钟 43.606 s） |
| `cargo clippy -p secure-store --all-targets --all-features --locked --offline -- -D warnings` | 0 |
| `cargo fmt --all -- --check`；`git diff --check 81cfce7 HEAD` | 均 0 |
| `gitleaks git --log-opts='53bda7d..HEAD' --no-banner .` | 0；4 提交、0 泄漏 |

另逐条解析并核对[前段原始详证](notes/2026-12-06-pCryoxy-PC00b-gate1返修实测详证-zhn-tbxg2iah-win.md)：旧版已复现 `:1073`、`:741`；终版双树完整 10 轮、orphan 12 轮每轮 A/B 均 0，锁探针及 Win/WSL、四目标 Clippy 有命令和成功输出。这是已完成的前段实跑证据，本次没有冒称重新运行全部压力轮次或跨平台验证。

**未验证不变**：7/7 留 Anthropic 在获授权审查树复跑；未安装前端依赖。父测试 panic 的子进程回收未注入验证，父进程硬终止处理、文件符号链接、W5 双账号和 Android 真机也不宣称通过。保留[原返修送审](2026-12-06-pCryoxy-PC00b-gate1返修送审-zhn-tbxg2iah-win.md)，本记录不替代独立终审。
