---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · dc87702 观察期限返修已推送详证

2026-12-27 UTC+8。回应 G [2e7ec3e](2026-12-27-G复审08超时误判与09清场边界-hzh-mac-b.md) 的 08 段 P1（以 `dc87702` 为基线，取代 `0324ba3` 旧返修提示；同时确认上轮笔误的组合树完整 40 位已由 G 复算为 `ee55f2147630136e01178162c17d095a5349f493`，本轮提供实际新树）。T2 v4.0.2，`startup-check.sh --project pCryoxy` 通过，持锁同步共享仓，挂起表无 `pCryoxy` 项，本人认领 `doing`。依所有者常设授权提交并快进双推产品分支。不重交同版设计，未接管独立验证。

## 产品对象与摘要

- **唯一父**：`dc877025ecf567a94cfdcd68a70e3fc3eca67814`
- **新提交**：`a5e6b6a093097eac4d48793c1c198f09d3d7a663`
- **提交树**：`04bbc51742637c36761ac935593140fda1dd5550`
- **与最新 Gitee `main`（`d352ca21415422e0b6be6e140b9e6acd028a4e4c`）只读组合树**：`b46c951c9e80ff6d493a63da23adb4753342059c`
- **改动文件**：仅 `crates/plugin-xray/src/supervisor.rs`（`+455/−23`，零新增 `unsafe`）
  - `supervisor.rs` SHA-256：`6c041808bde7206e695200a63c164024ea971c2d792b9b8640834cafc5738809`
  - 根 `Cargo.toml` 未改动，SHA-256 仍为 `0b69d909f8dc1889aca1b9511da5f3bbf22aa8394bd5e7210f0059ef1616d701`
- **产品远端回读**：
  - `origin`（Gitee）：`a5e6b6a093097eac4d48793c1c198f09d3d7a663	refs/heads/agent/antigravity/pc08a-linux1`
  - `github`（GitHub）：`a5e6b6a093097eac4d48793c1c198f09d3d7a663	refs/heads/agent/antigravity/pc08a-linux1`

## 修订内容与行号（指 `a5e6b6a` 的 `supervisor.rs`）

1. **收养与父终态的期限优先结算（`L9451–9800`、`L10772–10789`）**：
   - `AdoptLoopEnd`（`L9451`）新增 `SkippedParentUnreaped`；`ParentFinalStatus`（`L9459`）新增 `TimedOutReaped { raw_status, decoded }`，在超时的同时完整保留已实际收取的原始状态与解码。
   - `ObserverReapReport::failure_classes`（`L9485`）对 `TimedOutReaped` 必报 `"parent_timed_out"`（若非 `SIGKILL` 再附加 `"parent_not_sigkill"`），对 `WaitFailed("timed_out")` 报 `"parent_timed_out"` + `"parent_wait_failed"`，并在 `summary()` 中完整格式化。
   - `collect_adopted_children`（`L9624`）在每次轮询前及 `Reaped`、`Echild`、`Error`、`Pending` 四类结算点均核 `ops.timed_out()`，到期优先返回 `AdoptLoopEnd::TimedOut` 并保留已收记录（`RealAdoptWaitOps::pause` 亦按 `min(10ms, rem)` 避免无谓超睡）。
   - 新增 `wait_parent_within_deadline`（`L9727`）与 `wait_parent_real`（`L9790`），替换观测路径对旧等待辅助的调用；`L10772` 在 `Reaped` 与 `TimedOutReaped` 后均运行 `collect_adopted_real(5s)` 取证，而在 `WaitFailed` 时归还 `p_guard.p = Some(p)` 并记 `SkippedParentUnreaped`。
   - 维持原 `5s` 时限，未加时、未用忙等或重试换通过，未改生产路径、`isolated_group`、`s2a`/`s2b_2` 与原 8 例。

## 新增观察期限与清场不覆盖对照表（`L10074–10401`，确定性模型，零派生/零发信号）

| 用例名（行号） | 覆盖场景 | 预期判定与保留记录 |
|---|---|---|
| `observer_s2b1_late_reap_and_late_echild_after_deadline_fail`（`L10074`） | G 表两例（`Pending->Reaped(42,9)->Echild` 及 `Reaped(42,9)->Pending->Echild` 于 `pauses_before_timeout=1`）+ 虚拟时钟 `ClockAdoptOps` 结算跨界（`4999->5001` 收取、`4995->5001` `ECHILD`）+ 到期前成功对照（`4990/4995 < 5000`） | 迟到收取与迟到 `ECHILD` 均返回 `TimedOut` 且 `!passed()`，保留已收 `raw=9`/`Signaled(9)`；到期前成功对照 `passed() == true` 且 `loop_end == Echild` |
| `observer_parent_final_deadline_boundary_and_before_deadline_controls`（`L10216`） | G 原型 `ModelParentOps`（预算 `5000ms`、`4990` 时 `pause` 跳至 `5003`）：`4990` 成功对照、`5001` 与 `5020` 超时、`4999->5001` 结算跨界收取 `SIGKILL` | `4990` 返 `Reaped(9)` 且整份报告 `passed()`；`5001`/`5020` 返 `WaitFailed("timed_out")`；结算跨界返 `TimedOutReaped(raw=9, Signaled(9))` 且即便收养完整仍因 `parent_timed_out` 判败 |
| `observer_timeout_is_not_overwritten_by_subsequent_cleanup`（`L10325`） | `isolated_group::drive_isolated_group` 配合干净 `OuterCleanOps`：超时退出 `101` vs 正常退出 `0` 对照 | 清场全部 `Empty` / `Exited(Some(0))` 后，超时对照外层仍报 `["child_failed"]`、内层仍 `!passed()`；正常对照内外均 `passed()` |

## 离线静态核验命令与结果（实施方）

环境变量：`RUSTUP_AUTO_INSTALL=0`、`CARGO_NET_OFFLINE=true`，使用本机离线工具链 `rustc 1.100.0`。

| 命令 | 退出码 | 结果 |
|---|---:|---|
| `cargo fmt --check` | 0 | 通过 |
| `cargo check -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline` | 0 | 通过 |
| `cargo clippy -p plugin-xray --target x86_64-unknown-linux-gnu --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `cargo clippy -p plugin-xray --tests --locked --offline -- -D warnings` | 0 | 通过 |
| `git diff --check` | 0 | 通过 |
| `gitleaks git --log-opts="dc87702..HEAD" --no-banner` | 0 | 1 提交，0 泄漏 |
| UTF-8 无 BOM / LF / 末尾 LF / 新增 `unsafe` 审计 | 0 | `CR=0`、`lastLF=True`、`unsafe=0` |

## 未执行项与分列边界

- **未执行项**：未编译或运行任何测试二进制（含 `parent_death_obs::*`、`--lib`、`--test linux_core`），未接触 Linux 验证机，未设置 `PC07_XRAY_BIN`，未运行真核，未重建旧树，未合入 `main`、未结卡（仍 `doing`）、未部署、未代签。
- **后续复验分工**：待 `#g-review` 对 `a5e6b6a` 静审通过后，由 `#pc08a-linux1-verify` 另批对新树执行原生 Linux 无核心完整库及 `linux_core`，并在跑前后清单列入根 `Cargo.toml`；受限真核另批。
- **分列保留**：`f95a99a` 原生库 `125/1/9`、`8dec784` 真核 5 过、旧库内断管退出 `101`、另项集成预算 `204.708 ms` 对实际 `327.871 ms`、G 摘录对照退出 `101` 继续分列；`B1-4` P1 保留，热转换全局关闭。
