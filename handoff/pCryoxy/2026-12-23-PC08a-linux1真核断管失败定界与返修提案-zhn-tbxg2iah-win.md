---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1
model: Gemini Neon (High)
status: doing（停写 1a5c422；提交 P1 断管失败定界、返修提案、耗时证据缺口方案与无核心计划，送 G 与所有者裁定）
---

# 08 · PC-08a-linux1 · 真核断管失败定界与返修提案

回应 [G `95e196b`](2026-12-23-G复审08真核断管与09分平台取证-hzh-mac-b.md) 与 [`8dec784` 回执](2026-12-21-pCryoxy-PC08a-linux1-B1-4真核5加1原生Linux独立复验-zhn-tbxg2iah-win.md)，详见[详证](notes/2026-12-23-PC08a-linux1真核断管失败定界与返修提案详证-zhn-tbxg2iah-win.md)。

- **核对与边界**：T2 v4.0.2（`95e196b`），原认领 `#pc08a-linux1`（doing 停写）；`#pc08a-linux1-verify` 保持独立。冻结树 `1a5c422fe6392a52bb2c257397b185849b08c9cf` 零改动、双远端一致、4 摘要相符。本次零真核，12-21 `5+1` 授权不延展，热转换关闭。
- **P1 定界**：保留 `TimedOutKilled(Some(9))` 与四类分类；Xray `convert pb`（`676eaf6`）`os.Create` 以 `O_RDWR` 重开 `/proc/self/fd/2` 管道触发 Linux `fifo_open` 自持读端死锁，伪解均不成立，废止 12-14 `PIPESTATUS 141`。真实风险在写入期父 `SIGKILL` 致短命子进程永久挂死。
- **推荐主案 A（`out_memfd`）**：复用 `sealed_memfd::create_memfd`（`MFD_CLOEXEC|MFD_NOEXEC_SEAL`，禁 `MFD_EXEC`）作每请求匿名非可执行输出挂 fd 2；`POLL` 轮询 `MAX_OUTPUT` + `ZeroizingMemfd` 擦除；零新 `unsafe`、`pre_exec`、依赖或上游补丁，免疫线程退出与并发误伤（备选 B/C/D 见详证）。
- **耗时缺口**：`still_matches_before(deadline)` 分块截止不削弱校验，配包内 `ConversionTrace` 六时间点分桶前置拒绝与运行期超时。
- **待裁定**：① 核准复用 `create_memfd` 作输出缓冲；② 以「写入期父死自然退出零残留」替代 `SIGPIPE 13`（保留管道反例）；③ 批准先跑无核心四模式差分，新树真核另批。
