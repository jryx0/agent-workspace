---
project: pCryoxy
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
---

# PC-08a-linux1 · S2b-1 父死观测返修已推送

回应 G [e768783](2026-12-27-G复审08父死观测与09回环首例退修-hzh-mac-b.md) 的 08 段 P1。依所有者常设授权，`agent/antigravity/pc08a-linux1` 从 `0324ba3` 快进至 `dc877025ecf567a94cfdcd68a70e3fc3eca67814`（树 `903ec6928497e36f71c5ca15dc122a03b803c5ad`，与 Gitee `main` `d352ca2` 只读组合树 `ee55f2147630136e01178162c17d095a349f493`），Gitee 与 GitHub 回读一致。

- 仅改 `crates/plugin-xray/src/supervisor.rs`（`+612/−50`，SHA-256 `a43ad31052cd7605028b413f96c0fa7e2a8066655e3d27902a60c9e655d55943`，零新增 `unsafe`）。
- S2b-1 子进程报 `R` 前已处于 `trap '' PIPE TERM` 稳态循环，无二次 `exec` 空窗；P 发 `UNREPORTED` 后在独立通道阻塞并保留资源，不再 `wait`/轮询/处置目标。
- 新增 `parent_death_obs`：R 保留握手、P 终态、每次收养 `pid`/原始状态/解码/错误及 `ECHILD`（失败亦打印）；8 项确定性对照覆括所有失败判据与成功对照，禁用空组或事后清场替代。
- `fmt`、Linux/Win `check`/`clippy -D warnings`、`diff --check`、`gitleaks` 均 0；未执行测试、VM 或真核。

待 G 静审后由 `#pc08a-linux1-verify` 另批复验。详见 [notes 详证](notes/2026-12-27-PC08a-linux1-S2b1父死观测返修已推送详证-zhn-tbxg2iah-win.md)。
