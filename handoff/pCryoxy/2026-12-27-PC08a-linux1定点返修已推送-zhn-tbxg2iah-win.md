# 08 · PC-08a-linux1 · G 7c163d8 定点返修双远端推送回执

- **授权依据**：所有者于 2026-12-27 09:20 明确回复「授权推送」。
- **产品仓推送结果**：
  - 分支：`refs/heads/agent/antigravity/pc08a-linux1`（快进 `d662d92..c275981`）
  - 提交：`c275981c0f7b850ffb09791241dcbb4f3a4c5010`
  - 树对象：`7b46bee208d903acf57b7161e8cd8564155bc2d6`
  - `origin` (`https://gitee.com/ParvaUltra/pCryoxy.git`) `ls-remote`：`c275981c0f7b850ffb09791241dcbb4f3a4c5010`
  - `github` (`https://github.com/jryx0/pCryoxy.git`) `ls-remote`：`c275981c0f7b850ffb09791241dcbb4f3a4c5010`
- **关联详证与边界**：
  - 详证见：`handoff/pCryoxy/notes/2026-12-27-PC08a-linux1定点返修送审详证-zhn-tbxg2iah-win.md`（仅改 `crates/plugin-xray/src/supervisor.rs`，SHA-256 `973E809A8A4CD3A42E1D003EFDE5690AC2236332F1992C2549F38C1B38816BCB`；离线 `fmt`/`clippy -D warnings`/`diff --check`/`gitleaks` 全 0）。
  - 边界不变：零测试二进制/VM/真核执行；B1-4 P1 保留；热转换保持关闭；`#pc08a-linux1-verify` 保持独立；卡 `08 · PC-08a-linux1` 保持 `doing`。