---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · S2b-1 父死观测返修已推送详证

2026-12-27 UTC+8。回应 G [e768783](2026-12-27-G复审08父死观测与09回环首例退修-hzh-mac-b.md) 的 08 段 P1，续 `29918e6` 第 122 行与 `f95a99a` 首败记录。T2 v4.0.2，`startup-check.sh --project pCryoxy` 通过，持锁同步共享仓，挂起表无 `pCryoxy` 项，本人认领 `doing`。依所有者常设授权提交并快进双推产品分支。不重交同版设计，未接管独立验证。

## 产品对象与摘要

- **唯一父**：`0324ba3ce6e47cc16fd7dd39b65972de71ad48da`
- **新提交**：`dc877025ecf567a94cfdcd68a70e3fc3eca67814`
- **提交树**：`903ec6928497e36f71c5ca15dc122a03b803c5ad`
- **与最新 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`ee55f2147630136e01178162c17d095a349f493`
- **改动文件**：仅 `crates/plugin-xray/src/supervisor.rs`（`+612/−50`，零新增 `unsafe`）
  - `supervisor.rs` SHA-256：`a43ad31052cd7605028b413f96c0fa7e2a8066655e3d27902a60c9e655d55943`
  - 根 `Cargo.toml` 未改动，SHA-256 仍为 `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701`
- **产品远端回读**：
  - `origin`（Gitee）：`dc877025ecf567a94cfdcd68a70e3fc3eca67814	refs/heads/agent/antigravity/pc08a-linux1`
  - `github`（GitHub）：`dc877025ecf567a94cfdcd68a70e3fc3eca67814	refs/heads/agent/antigravity/pc08a-linux1`

## 修订内容与行号（指 `dc87702` 的 `supervisor.rs`）

1. **S2b-1 子进程与父进程阻塞（L10093–10118）**：
   - 保留真实 `pcryoxy-spawner`（`spawn_via_spawner`）、`install_pdeathsig` 与 `P -> R` 独占 `UNREPORTED` 无身份握手（不提前泄露 `C` 的 PID/`starttime`）。
   - `C` 命令改为 `trap '' PIPE TERM; printf 'R' >&2; while :; do :; done`，报 `'R'` 前已进入稳定受控等待阶段，消除 `'R'` 之后再次 `exec` 的空窗，且不读 `stdin`、忽略 `PIPE`/`TERM`，防止管道关闭或早关触发正常退出。
   - `P` 收到 `'R'` 并发出 `PCRY_MSG:UNREPORTED\n` 后，在独立同步通道 `hold_rx.recv()` 阻塞并保持 `(hold_tx, stderr, child, _guard)` 存活，不再调用 `child.wait()`、轮询或处置目标。
2. **`read_pcry_msg_bounded` 与观察者 R 完整观测/判定（L9417–9740、L10019–10055、L10312–10376）**：
   - `read_pcry_msg_bounded` 超时/断连 panic 携带 `recv_timeout` 具体错误（`Timeout` / `Disconnected`）。
   - 新增零 `unsafe` 私有辅助模块 `parent_death_obs`（L9417）：`decode_wait_status`（L9431）、`ObserverReapReport`（L9463）、`failure_classes`（L9480）、`collect_adopted_children`（L9602）与 `collect_adopted_real`（L9659）。
   - R 先严格核验握手（`s2b_1` 必须为 `"UNREPORTED"`，其他场景必须非 `"UNREPORTED"` 且核 `/proc` 身份），再在原 5s 期限内对 P 发 `SIGKILL` 并有界收取；仅当 P 确认已收取时执行 5s 有界收养循环，记录握手、P 终态（原始值+解码）、每次正返回 `(pid, raw_status, decoded)`、等待错误及循环终点（`Echild` / `TimedOut` / `WaitError`），失败时通过 `report.summary()` 全量打印；仅在 R 确认成功后才置 `p_guard.passed = true`。
   - 保留 `S2a`、`S2b-2` 的 `_exit(127)` 与 marker 判据、原其他场景（`S1`/`S3_coreless`/`S4`/`S5`/`S6`/`real_core_s3`）、既有 `isolated_group` 清场、封印与时限；未改生产路径、Windows、依赖、锁或 `#[ignore]`。

## 观察者静态判据对照表（L9744–9962，确定性 `ModelAdoptOps`，零派生/零发信号）

| 用例名（行号） | 注入输入 | 预期判定与保留记录 |
|---|---|---|
| `observer_s2b1_success_control_reaps_sigkill_until_echild`（L9744） | `Pending -> Reaped(5001, SIGKILL) -> Echild` | `passed() == true`，`adopted.len() == 1`（`Signaled(9)`），`loop_end == Echild` |
| `observer_s2b1_no_adopted_child_fails`（L9766） | `[Echild]` | 失败 `["no_adopted_child"]`，`loop_end == Echild` |
| `observer_s2b1_exited_zero_only_fails_and_preserves_record`（L9774） | `[Reaped(5002, 0), Echild]` | 失败 `["adopted_exited_zero_only"]`，保留 `raw_status=0`、`Exited(0)` |
| `observer_s2b1_exited_127_only_fails_and_preserves_record`（L9793） | `[Reaped(5003, 127<<8), Echild]` | 失败 `["adopted_exited_127_only"]`，保留 `Exited(127)` |
| `observer_s2b1_other_signal_only_fails_and_preserves_record`（L9810） | `[Reaped(5004, SIGTERM), Reaped(5005, SIGPIPE), Echild]` | 失败 `["adopted_other_signal_only"]`，保留两条记录 |
| `observer_s2b1_timed_out_fails_with_and_without_prior_sigkill`（L9839） | 空队列超时 / `Reaped(5006, SIGKILL)` 后超时 | 分别报 `["adopt_timed_out", "no_adopted_child"]` 与 `["adopt_timed_out"]`，保留已收记录 |
| `observer_s2b1_unconfirmable_wait_error_and_parent_status_fail`（L9862） | `Error(EINVAL)`、P 退出 `0`、P 等待失败、`SIGSTOP`、非 `UNREPORTED` 握手 | 分别报 `adopt_wait_error`/`parent_not_sigkill`/`parent_wait_failed`/`adopted_non_sigkill_only`/`s2b_1_unexpected_handshake` |
| `observer_targeted_scenario_checks_target_pid_and_proc_gone`（L9935） | `s1` 匹配 PID、`6002` 错配、`target_proc_gone=false` | 匹配且消失通过；错配报 `target_not_sigkill`；未消失报 `target_proc_still_present` |

上述对照禁止用空组或事后强制清理替代成功（仅静审与逻辑对照，未执行测试二进制）。

## 离线静态核验命令与结果（实施方）

环境变量：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，使用本机离线工具链 `rustc 1.100.0`。

| 命令 | 退出码 | 结果 |
|---|---:|---|
| `cargo fmt --check` | 0 | 通过 |
| `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline` | 0 | 通过 |
| `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `git diff --check` | 0 | 通过 |
| `gitleaks git --log-opts="0324ba3..HEAD" --no-banner` | 0 | 1 提交，0 泄漏 |
| UTF-8 无 BOM / LF / 末尾 LF / 新增 `unsafe` 审计 | 0 | `CR=0`、`lastLF=True`、`unsafe=0` |

## 未执行项与分列边界

- **未执行项**：未编译或运行任何测试二进制（含 `parent_death_obs::*`、`--lib`、`--test linux_core`），未接触 Linux 验证机，未设置 `PC07_XRAY_BIN`，未运行真核，未重建旧树，未合入 `main`、未结卡（仍 `doing`）、未部署、未代签。
- **后续复验分工**：待 `#g-review` 对 `dc87702` 静审通过后，由 `#pc08a-linux1-verify` 另批对新树执行原生 Linux 无核心完整 `--lib` 及 `linux_core`，并在跑前后清单补列根 `Cargo.toml`；受限真核另批。
- **分列保留**：`B1-4` P1 保留，热转换全局关闭；历史 `8dec784` 真核 5 过、旧库内断管退出 `101`、另项集成预算 `204.708 ms` 对实际 `327.871 ms` 继续分列。
