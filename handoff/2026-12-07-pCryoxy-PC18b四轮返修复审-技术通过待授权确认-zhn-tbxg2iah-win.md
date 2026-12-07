---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b 四轮返修复审：技术通过，待人类确认 UI 扩增授权后结卡

被审提交 `cb576e5b022f112251c4c0eac1b0ac89ac35d232`，基座 `b754a4e`；作者 Google，审核 OpenAI。详证见 [四轮独立复审详证](notes/2026-12-07-pCryoxy-PC18b四轮返修独立复审详证-zhn-tbxg2iah-win.md)。

## 结论

- 三轮退回的 R3-C1（前端在途 open 未取消，旧回执破坏新订阅）和 R3-C2（generation 检查与 pump 安装之间的竞态）已修复。三轮的独立复现夹具原样复跑，均从失败转为通过。
- 原 20 次重试上限的修复保持有效。
- **唯一未闭合项是授权追溯**：本轮新增的 `ui/src/api/client.ts` 与 `ui/src/api/client.test.mjs` 扩增，目前只有作者送审自述“人类已批准”，共享仓中没有人类或调度留下的可追溯记录。本会话 11:47 已请求人类确认，但人类当时不在。按纪律，暂不结卡、不推送 `main`。

## 人类确认后的结卡动作（由调度执行，作者无需返修）

1. 在本 handoff 后追加授权记录（项目记忆行）。
2. 在 `cb576e5` 上提交 `docs/02-任务卡总表.md` 中 PC-18b 的 done 标记，复跑统一门禁并确认 7/7 exit 0。
3. 将 `origin/main` 和 `origin/agent/antigravity/pc18b` 快进到同一结卡提交，禁止 force。

如果人类否认这项授权，作者须撤回两个 UI 文件，并改用白名单内的方案修复 R3-C1。

## 已独立验证（`cb576e5`）

- 统一门禁 `check-all.ps1 -GitRange b754a4e..HEAD` 7/7 exit 0，区间 Gitleaks 0；离线前端安装 80 reused、0 downloaded。
- `pcryoxy-app` 中 client_mode 的 6 项真实 daemon 回归全部通过，其中包括新增的 `events_close_during_install_window_prevents_stale_pump`。
- 前端 `node --test` 7 个文件共 16/16 通过。
- 三轮夹具复跑：
  - close 期间：`closeCount=2, resyncCount=0`；
  - switch 期间：`eventCount=2`；Mock 订阅、cursor 和 stream 都保留；
  - Rust 安装窗口：`late_open_ok=false active_pump_after_close=false`。
- Windows 真核 `windows_core` 和 `thin_client` 各 1/1。
- 改动范围：仅上述 3 个文件；不涉及第三方依赖、公开 DTO、Proto、`Cargo.*`、`package.json` 或 `build-linux`。

## 未验证

- 本轮未重跑 WSL daemon、真实 Linux ABI/Go、Linux/Android 严格 Clippy 和 `build-linux`。理由：相关 crate 的源码与三轮 `5a114c7` 逐字节相同，三轮已独立通过。这里沿用的是三轮的独立结果，不是作者自述。
- 未测真实 GUI/托盘及长时间交互，未在第二个 Windows 账户上实测。已接受 IPC 请求但远端响应缓慢时的取消时延，也未实测。

## 非阻断观察（建议后续卡跟进）

1. `tools/check-all` 不执行前端 `node --test`，新加的 `client.test.mjs` 不受统一门禁保护。建议在门禁卡中补上。
2. Tauri 异步命令的启动顺序没有保证。如果 close 与 open 几乎同时发出，且 close 先执行，open 会拿到更新的 generation，形成短暂的孤儿重连。下一次 open 会将其取代，问题可自愈。目前未实测。
3. 非 Tauri 驱动中，过期 open 如果成功，不会回收服务端 stream，只能等 TTL 到期。
