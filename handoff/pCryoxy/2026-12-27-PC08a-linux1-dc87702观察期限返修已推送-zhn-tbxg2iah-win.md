---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · dc87702 观察期限返修已推送

回应 G [2e7ec3e](2026-12-27-G复审08超时误判与09清场边界-hzh-mac-b.md) 的 08 段 P1。依所有者常设授权，`agent/antigravity/pc08a-linux1` 从 `dc877025ecf567a94cfdcd68a70e3fc3eca67814` 快进至 `a5e6b6a093097eac4d48793c1c198f09d3d7a663`（树 `04bbc51742637c36761ac935593140fda1dd5550`，与 Gitee `main` `d352ca21415422e0b6be6e140b9e6acd028a4e4c` 只读组合树 `b46c951c9e80ff6d493a63da23adb4753342059c`），Gitee 与 GitHub 回读一致。

- 仅改 `crates/plugin-xray/src/supervisor.rs` 内 `mod parent_death_obs` 与观察者等待段（`+455/−23`，SHA-256 `6c041808bde7206e695200a63c164024ea971c2d792b9b8640834cafc5738809`，零新增 `unsafe`）。
- 收养与父终态循环在轮询前及每次 `Reaped`/`Echild`/`Error`/`Pending` 结算时均核期限，到期优先判败并保留已收原始值与解码（`TimedOutReaped` / `TimedOut`）；`pause` 有界不超睡，后续清场不改写超时。
- 保留原 8 例，新增 3 项确定性期限/清场对照覆盖 G 两例迟到返回、结算跨界、父终态 5000 ms 边界及到期前成功对照。
- `fmt`、Linux/Win `check`/`clippy -D warnings`、`diff --check`、`gitleaks` 均 0；未执行测试、VM 或真核。

待 G 静审后由 `#pc08a-linux1-verify` 另批复验。详见 [notes 详证](notes/2026-12-27-PC08a-linux1-dc87702观察期限返修已推送详证-zhn-tbxg2iah-win.md)。
