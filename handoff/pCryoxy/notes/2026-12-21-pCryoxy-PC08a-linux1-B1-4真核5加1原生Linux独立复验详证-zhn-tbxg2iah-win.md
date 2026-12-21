---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
---

# 08 · PC-08a-linux1 · B1-4 真核 5+1 原生 Linux 独立复验详证

依据 [G 复审 `1ed8ccb`](../2026-12-20-G复审08原生复验与09重启修复-hzh-mac-b.md) 及所有者 2026-12-21 13:01 UTC+8 对独立验证会话 `#pc08a-linux1-verify` 的明确书面授权（`仅跑上述 5+1 项测试`），在已登记 Hyper-V 原生 Ubuntu 24.04.5 x86_64 隔离环境对 `agent/antigravity/pc08a-linux1` @ `1a5c422fe6392a52bb2c257397b185849b08c9cf` 执行 B1-4 精确 `5+1` 项真核独立复验。未修改 `#pc08a-linux1` 认领、产品代码、锁文件、测试或 `#[ignore]` 标记，未合入、结卡或部署。

## 1. T2 自检、授权与宿主前置核对

- **T2 与共享仓**：`startup-check.sh --project pCryoxy` 退出 `0`（`RULES v4.0.2`、`COMPACT_LOCK: unlocked`、`GIT_SHARED: clean`、`TOOLS_CHECK ✅`、`SUSPENDED` 仅 `prnmgt S2/S3`、`PROJECT_HOOK(pCryoxy): OK`）；拉取共享仓至 `6eb9949`。
- **工作树与分支**：`pCryoxy` 主仓（`agent/antigravity/pc18b-fix1`）与 `antigravity-pc08a-linux1` 工作树 `git status --porcelain` 均为空；`origin` 与 `github` `ls-remote refs/heads/agent/antigravity/pc08a-linux1` 均为 `1a5c422fe6392a52bb2c257397b185849b08c9cf`。
- **授权范围**：严格限 `仅跑上述 5+1 项测试`；未执行独立 `xray version`，未跑其余 6 项库内 `#[ignore]`。

## 2. 原生环境、实物转运与跑前后 SHA-256

- **VM 基线**：Hyper-V `ubuntu-24045-server.mshome.net`（`172.24.15.213`，MAC `00-15-5d-28-8a-0c`），`Linux ubuntu-24045-server 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux`，`ldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39`，`vm.memfd_noexec = 0`（前后未改）。
- **离线工具链与实物权限**：`rustc 1.100.0 (0ef1bc386 2026-11-09)`、`cargo 1.100.0 (3acc79c0c 2026-11-05)`、`zig 0.16.0`（`-target x86_64-linux-gnu.2.39`）与 Cargo 缓存经 SSH 管道离线落入 `0700` `~/pc08a-linux1-verify`。从本机 `C:\Users\Zhn_X\.agent-tools\cache\pCryoxy\Xray-linux-64.zip` 离线传输至 `$BASE/core/Xray-linux-64.zip`（`0600`），仅提取唯一成员 `xray` 并设为 `0700`（`linux_core.rs:469` `std::fs::copy` 保留权限位且后续用例需对副本执行可写改写防御验证）。

| 文件 | 大小（B） | 跑前 SHA-256 | 跑后 SHA-256 |
|---|---:|---|---|
| `contracts/core-lock.json` | — | `89bd7006f9e122f816d86112e9e09c05d610489ed21d4160543a450aaf6d33f6` | 一致 |
| `crates/core-updater/src/core_version/tests.rs` | — | `69ec93523adbcf17942d55579b9eae0d2149dbc46989f0b95aa5f4b440bc3e23` | 一致 |
| `crates/plugin-xray/src/supervisor.rs` | — | `bd1fb593de8ec73b59156e58b66ea32fdc37924d6ad95ba1f60b351a9b9bc5b0` | 一致 |
| `Cargo.lock` | — | `2f0c85da6795d10e5c309fef57b96bdf0a81a6d3ca38aa5fc888c8dc687e42cd` | 一致 |
| `Xray-linux-64.zip` (`mode 600`) | 16754078 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | 一致 |
| `xray` (`mode 700`) | 35434620 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | 一致 |

## 3. 实测命令汇总与原始输出

全程 `RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，跑前 `PC07_XRAY_BIN_BEFORE=UNSET`，仅在以下两条命令行内联设置 `PC07_XRAY_BIN="$BASE/core/xray"`：

| 序号 | 命令 | 退出码 | 结果（passed / failed / ignored） | 耗时 |
|---:|---|---:|---|---:|
| 1 | `PC07_XRAY_BIN="$BASE/core/xray" cargo test --locked --offline -p plugin-xray --test linux_core -- --ignored --nocapture` | 0 | `5 / 0 / 0`（1 filtered out） | 16s（测试 2.23s） |
| 2 | `PC07_XRAY_BIN="$BASE/core/xray" cargo test --locked --offline -p plugin-xray --lib supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue -- --ignored --exact --nocapture` | 101 | `0 / 1 / 0`（115 filtered out） | 10s（测试 6.62s） |

### 3.1 `linux_core` 五项真核原始输出（通过）

```text
running 5 tests
test concurrent_conversions_stay_intact ... ok
test conversions_refusing_bad_inputs ... ok
real-core phases: pre-check 387.155711ms, natural 4000-node run 409.416797ms
real-core phase report: pre-check 387.155711ms, natural 409.416797ms, budget 204.708398ms, deadlined return 327.870867ms
test a_silent_core_is_deadlined_without_blocking_on_read ... ok
test conversion_semantics_for_the_four_request_classes ... ok
test sealed_snapshot_execution_survives_replacement_and_refuses_rewrites ... ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out; finished in 2.23s
```

### 3.2 `sigpipe_after_early_reader_close_leaves_no_residue` 原始输出（失败）

```text
running 1 test

thread 'supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue' (47375) panicked at crates/plugin-xray/src/supervisor.rs:3161:17:
child hung and was force-killed (signal Some(9)), not SIGPIPE
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
test supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue ... FAILED

failures:

failures:
    supervisor::tests::sigpipe_after_early_reader_close_leaves_no_residue

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 115 filtered out; finished in 6.62s

error: test failed, to rerun pass `-p plugin-xray --lib`
```

- **失败节点定位**：按 `supervisor.rs` L3244–3367 流程，步骤 ①–⑤（4000 节点控制转换、启动生产命令、写入、读取首块并校验前缀、关闭 `stderr`）及步骤 ⑦（后续小载荷转换残留核验）均在 `L3366` 之前执行，最终在 `L3366` `assert_expected_broken_pipe(exit_class)`（调用 `L3161`）失败——步骤 ⑥ `wait_and_classify_broken_pipe(..., 5s)` 未在 5 秒内观测到子进程因 `SIGPIPE`（13）退出，触发强杀 `SIGKILL`（`Some(9)`）。因未获修改或额外探测授权，未改动源码或加跑非 `5+1` 命令。

## 4. 清理与未覆盖边界

- **零残留核对**：因命令 2 返回 `101` 中止脚本，紧接通过独立 SSH 清理命令在 VM 执行跑后 6 文件 `sha256sum` 校验、确认 `vm.memfd_noexec=0`、`/tmp` 无 `pc08a*`（`TMP_CLEAN`）、`ps -u zhn-vu` 无 `xray` 或孤儿/僵尸进程；随后 `rm -rf ~/pc08a-linux1-verify`，复核 `ls -la ~` 与 `ps -u zhn-vu` 干净；Win 侧删除 `C:\Users\Zhn_X\.agent-tools\run\pc08a-linux1-verify-tmp`（`tmp_exists=False`），`pCryoxy` 主仓与 `antigravity-pc08a-linux1` 工作树保持零改动。
- **边界声明**：本次仅跑 `5+1` 项测试，未执行 `xray version`，不构成上游来源签名或运行时版本声明；其余 6 项库内 `#[ignore]`、控制更新与重放、Windows 原生全库、最新组合树统一门禁（含 `pnpm`）仍保留。热转换仍全局关闭，未合入、结卡或部署，交 G 裁定 `sigpipe` 失败处置。
