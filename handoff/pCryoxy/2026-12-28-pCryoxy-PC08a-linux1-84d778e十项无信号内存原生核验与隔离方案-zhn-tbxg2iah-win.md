---
project: pCryoxy
card: PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
date: 2026-12-28 15:51 UTC+8
status: doing
---

# 08 · PC-08a-linux1 · da07931 / 84d778e 十项无信号原生核验与隔离方案

依据 G `3348b80` 与所有者 `2026-12-28 15:47 UTC+8` 批准，对双端 `da07931`（只读组合树 `84d778e`，10 项跑前跑后 SHA-256 一致，未传/读/跑核心，`PC07_XRAY_BIN` 与内部变量均未设置）在原生 Ubuntu 24.04.5 `x86_64` GNU 完成只读核验、一次性离线构建及 10 个无信号精确内存用例（各一次，首败即停未触发），并全清场。

## 结果摘要

- **只读 `/bin/kill` 核查（未执行）**：`/bin/kill` -> `/usr/bin/kill` 属 `procps 2:4.0.4-4ubuntu3.3`（`amd64`）；`/usr/share/man/man1/kill.1.gz` 记载负 PID 选组，未明确 `--` 选项终止语义（记为未知），未据此倒推旧现场。
- **构建产物**：`plugin-xray --lib --no-run` 离线通过（`18.06s`），二进制 `plugin_xray-fec4728bb593cfa0`（`59013512` B，SHA-256 `ccbf604f5bd9a71e11ae4a26a03ddf9d8829927f4c309a69a12cc31af9c97c72`），10 项 `--list --exact` 均命中 `1 test, 0 benchmarks`。
- **十项精确用例（10/10 通过）**：`isolated_group` 8 项与 `parent_death_obs` 2 项（`#9`、`#10`，其中 `#10` 仅用内存替身）全部 `test_rc=0`、`scope_rc=0`（74–82 ms，各 `1 passed; 0 failed; 149 filtered`），逐项 `scope_gone=TRUE` 且核空。
- **后续书面隔离方案**：详证已单列独立 PID+挂载命名空间/低权主体、私有 `/proc` 视图、脱离 SSH/被测用户服务的外部控制者持久化日志与 cgroup v2 有界收取核空方案（未搭建/未试跑）。

## 保留项

- `S1–S6`、`T6–T8`、整库仍禁跑；沿用 `T1–T5`、`M1`、`8dec784` 旧断管 `101` 与 5s `SIGPIPE 13` 判据、`B1-4 P1`，热转换关闭；控制更新重放、Windows 全库与统一门禁待验。交 `#g-review` 独立复审。
