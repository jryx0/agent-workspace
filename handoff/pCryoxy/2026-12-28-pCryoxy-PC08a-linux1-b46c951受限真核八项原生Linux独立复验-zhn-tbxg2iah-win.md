---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini Carbon (High)
status: doing（b46c951 受限真核八项复验未完结：linux_core 五项 5/5 通过，第 6 项真核 S3 运行中远端 SSH 会话异常断开中止、未重试，第 7 项阶段跟踪与第 8 项原断管标未执行；送 G 复审裁定）
---

# 08 · PC-08a-linux1 · b46c951 受限真核八项原生 Linux 独立复验回执

按 [G 复审 `595263e`](2026-12-28-G复审08无核心通过与09清场通过待分批实测-hzh-mac-b.md) 及所有者 2026-12-28 10:25 UTC+8 批准（`批准`）执行，未改 `#pc08a-linux1` 认领、产品、锁、测试或 `#[ignore]`，详见[详证](notes/2026-12-28-pCryoxy-PC08a-linux1-b46c951受限真核八项原生Linux独立复验详证-zhn-tbxg2iah-win.md)。

- **对象与隔离**：`a5e6b6a`（双远端一致）与 `d352ca2` 只读组合树 `b46c951`。Hyper-V 原生 Ubuntu 24.04.5 x86_64 独占 `0700` 临时根离线执行，10+2 文件跑前后 `sha256sum` 一致（未跑 `xray version`）。先验 `systemd-run --user --scope`（`KillMode=control-group`、`3s` 截杀 `setsid`/哨兵/后代/持管读者）与 `no-net-exec`（`Seccomp: 2`，禁 `AF_INET`/`AF_INET6`/`AF_PACKET`），`PC07_XRAY_BIN` 仅内联单条命令。
- **实测结果**：
  - `linux_core` 1–5 项全过（各 `1/0/0/5`，`rc=0`）：第 1 项 `pre-check 333.859231ms`、`natural 338.775521ms`、`budget 169.38776ms`、`deadlined return 169.605458ms`、`overshoot 217.698µs`；其余 4 项 `1.01s–1.93s` 过。
  - 第 6 项 `real_core_s3_parent_death_during_output_write_kills_verified_child`：双 `running 1 test` 后远端 SSH 断开中止（`rc=255`，未重试，无 `PCRY_MSG` 与退出行）。
  - 第 7、8 项（`real_core_phase_trace_...`、`sigpipe_after_...`）：**未执行**。
- **清理与边界**：`vm.memfd_noexec=0`、零残留、临时根已删；单列 `8dec784` 与 `32bc281`，B1-4 P1 保留、热转换关闭。
