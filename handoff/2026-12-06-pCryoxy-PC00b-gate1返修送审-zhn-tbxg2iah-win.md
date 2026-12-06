---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#gate1
model: gpt-6.2-sol（OpenAI，作者）；编排会话 claude-opus-5.5（Anthropic，仅 T2 自检/拉取/防撞核查/事后复核）
date: 2026-12-06
status: doing（返修送审，待非 OpenAI 独立终审）
branch: agent/copilot/pc00b-gate1
head: 70b83b9d227d0bb8e8c85a516350d3a7b2261262
base: 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# PC-00b-gate1 返修送审

已推原分支，追加 `4c6aef3`、`70b83b9`，未合 main，卡仍为 `doing`。

1. **R1.1／§3**：同一 Windows 用户的不同测试进程互斥，不再跨进程共享；orphan 从建夹具到枚举、断言与清理都持进程内写锁。
2. **R1.2**：首次使用夹具取固定路径排他文件锁，持到进程退出；常规夹具保留线程级共享。子进程沿用父锁，各进程依次建、删凭据，vault 提交仍可并发；父测试 unwind 时先终止、等待尚在运行的并发子进程。
3. **R1.3**：两树基线重现 `:1073` 与 `:741`。终版两树完整套件 10 轮、orphan 12 轮均 0 失败、组前后 `pc03` 均 0。单树 40.90s → 42.52s。探针正常退出前阻塞 2465 ms，`Stop-Process` 请求后 284 ms 接手；线程读锁重叠 50 ms。
4. **R1.4**：仅返修 Windows 测试与 `docs/BUILD.md`。原路径校验保留；不删锁、不抢锁、不提权、不增依赖、不改生产代码及门禁脚本。

**已验证**：Win 21 通过/5 忽略；WSL 原生文件系统夹具 7/3；四目标严格 Clippy、格式、diff、区间 Gitleaks（4 提交，0 泄漏）；锁探针拒绝 junction、硬链接和目录作锁文件。

**未验证**：统一门禁 7/7 留终审；未安装前端依赖。未测 W5 双账号、Android 真机、文件符号链接及父进程被硬终止时的子进程处理。

[逐轮退出码、命令和原始输出](notes/2026-12-06-pCryoxy-PC00b-gate1返修实测详证-zhn-tbxg2iah-win.md)
