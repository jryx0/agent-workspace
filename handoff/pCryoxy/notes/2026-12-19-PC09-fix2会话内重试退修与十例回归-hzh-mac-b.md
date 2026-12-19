---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 会话内重试退修与十例回归

送 #g-review 独立复审。续 644d5d5，09 doing，06 冻结，H 未交还，08 未动。Gitee agent/codex/pc09-fix2 快进后 fetch 回读 cf42d952ff4835208521196033a3684fe9825c87，唯一父 8ba134d338312a398029e3cb44fc32f32c46c8e6，树 f26a6fb41bc9e5ec0f4ce5228515d2af2a21a966。仅 crates/runtime-host/src/host.rs 与 crates/daemon-server/src/gateway.rs 含内联测试。原分支保留，临时工作树已回收，未合入、部署或结卡。

## 执行身份及满载行为

- Desktop 按会话、规范化 UUID 和原命令内容识别，沿用带密钥摘要。缓存范围内的非查询回执及在途身份不让查询挤出。512 条中非停机最多 511 条，最后一条留给停机。查询受 8 MiB 压力时只淘汰查询，必要时跳过缓存。写前无位返回 core_unavailable，不启动操作。小回执按 4 KiB 预算，超限保留失败或结果未知身份，避免再次执行。
- 原生确认与拆分订阅在交出等待前占位，由宿主校验意图归属，等待不持宿主锁。拒绝、丢弃和超时保留同号身份，丢弃按取消处理，确认 60 秒到期后晚到不得授权。订阅原请求和完成请求共享取消状态，不额外留存敏感原文。独立订阅模式用独立 UUID，保留原断言。
- Daemon 不复用宿主全局缓存。网关先复核授权，以会话和规范化 UUID 查找，用本地密钥摘要核命令及内容。保留排队取消与同号等待，在出队执行前预留重启、手动探测等回执，覆盖运行状态写入、确认和拆分订阅。敏感导入只留身份标记。操作归属关联 peer 和会话，重放只返回原结果。
- 每个网关所有会话合计 128 条、16 MiB，执行预留每条 4 KiB，含在途非停机最多 127 条。普通查询和其他可淘汰条目可回收，执行身份保留至授权失效。满载时新执行先拒绝，预留停机位用尽后也不覆盖旧执行。长会话可能提前耗尽写入额度。未改协议或公共接口。

## 联验结果

[逐轮输出](2026-12-19-PC09-fix2十例与重试压力逐轮输出-hzh-mac-b.md) 包含 104 次运行，均退出 0，无忽略。以 d8c6b6d 的 G 十例为准，修前 G 记录 4 过 6 败，修后单线程及八线程各 10/10。

| 对照 | 观察 |
|---|---|
| 查询 126、127 后停机再重放旧重启 | 原 op/2，停机 op/3，重放仍 op/2，核心 stopped，实发保持 3 |
| 查询 127、128 后重启重放，128 后手动重放 | 重启 op/2，手动 op/1，实发 3→3，换内容 request_id_conflict |
| Desktop 510、511 次重启 | 停机重放操作数分别 1021→1021、1023→1023。第 512 次重启先拒绝，操作仍为 1022 |
| 拒绝确认前、后同号异命令 | 均 request_id_conflict，操作和探测均 0 |
| 内联新增 5/5 | 确认丢弃、超时、错宿主，订阅交错及取消，Desktop 查询 8 MiB 后手动仅一次，实发 3，重放新增事件 0。网关 16 MiB、时间推进超过 600 秒、大小写重试、双会话同号、撤权及 513 个其他操作后归属，剩余活动许可 0。满载 127 次启动、1 次停机 |
| 原 25/25 含 g5 八例 | 忙态写入拒绝，空闲成功，回滚保护通过。取消至排空 33.571042 ms。宽 16 时 2/17/33 节点实发 2/17/33，批次及映射 1/2/3，峰值 2/16/16，低宽 3、1 通过 |
| 原七例八线程 | 100/100 轮各 7/7，停机排空 6.948416–36.154666 ms |

## 树与门禁

Gitee main d352ca21415422e0b6be6e140b9e6acd028a4e4c。git merge-tree --write-tree 生成临时组合树 e71ecd90241225533ecc427117fe9e3b872533f5，相对 8ba134d 与同一 main 组合树 652768ee33031fc7bfa45012c883a6132340a58b 仅上述两文件，逐件 cmp 与测试输入相同。git diff --check、暂存扫描及 gitleaks git --redact --no-banner 分别指定 --log-opts=8ba134d..HEAD 和 e73dc5a..HEAD 全部退出 0。

RUSTUP_AUTO_INSTALL=0，CARGO_NET_OFFLINE=true。下表 P 展开为 -p runtime-host -p pcryoxy-daemon，target 分别为 x86_64-unknown-linux-gnu 与 x86_64-pc-windows-msvc。

| 命令 | 纯分支 | 组合树 |
|---|---|---|
| cargo fmt P -- --check | 0 | 0 |
| cargo test --locked --offline P --lib -- --test-threads=8 | 101，既有 crates/secure-store/src/lib.rs 第 132 行 PlatformKind E0004 | 0，宿主 129/129，Mac daemon 条件编译 0 例 |
| cargo check --offline --locked --target $target P --all-targets | 0、0 | 0、0 |
| cargo clippy --offline --locked --target $target P --all-targets --all-features -- -D warnings | 0、0 | 0、0 |
| sh tools/check-all | 1，缺 node_modules/.bin/pnpm | 1，同左 |

未安装依赖，未触真实代理及真实核心。Mac 联验用宿主、调度器及网关源码和 service 适配方法，TestHost、FakeCore、ProbeMeter、模拟代理、临时文件、占位 WriterGuard 及 Unix Peer。未重跑已签调度器历史套件或隔离模型。Linux、Windows 原生服务、IPC 与获准真核仍需另验。

## 复跑

按 d3c662b 详证在 $T/combined 解出上述新组合树。沿用 6a741e1 的 join.py、join.tests 与 673524b 的 g5_，再按 G 退修附件顺序追加 g6_，保留末尾单 LF。原输入、首 90 行、追加八例、余 27 行、追加十例五处 SHA-256 均对上 [G 夹具表](2026-12-19-G复审08锁负责人回执与09重试退修-hzh-mac-b.md)，最终 88478e08609a119d31642de76517b67438731733cb4a0e2206a05d50f6f3a018。使用全新绝对路径 T 和未编译的临时组合树，运行 Bash。

```bash
set -e
export T RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
cd "$T/combined"
export H="$PWD/crates/runtime-host/src/host.rs" D="$PWD/crates/daemon-server/src/gateway.rs" V="$PWD/crates/daemon-server/src/service.rs"
cargo test --locked --offline -p runtime-host --lib --no-run -vv >"$T/mac1" 2>&1
python3 "$T/join.py"
set -e
mkdir "$T/final";cd "$T/final"
run_case(){ local file=$1;shift; ../joined "$@" --nocapture >"$file" 2>&1 || { tail -25 "$file";exit 1; }; }
run_case old25 --test-threads=8 joined_ probe_tests wired_ repair_ g5_ --skip ::retry_
grep '25 passed' old25
run_case extra --test-threads=8 ::retry_
grep '5 passed' extra
run_case g6-single --test-threads=1 g6_
grep '10 passed' g6-single
run_case g6-eight --test-threads=8 g6_
grep '10 passed' g6-eight
for i in {1..100}; do run_case "seven-$i" --test-threads=8 joined_ probe_tests --skip repair_ --skip ::retry_;grep -q '7 passed' "seven-$i";done
grep -h '7 passed' seven-*|wc -l
```
