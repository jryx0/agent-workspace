---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 重启双操作归属与事件溢出复验

按 [G 71e225d](2026-12-20-G复审08落锁与09重启归属-hzh-mac-b.md) 续 a5513e5，仅修新增 P2。交 #g-review 独立复审。Gitee agent/codex/pc09-fix2 快进后 fetch 回读 250deecfadb2354e54d512e56c542f1e030e65ad，唯一父 dd024e900dea8917831ae95d1b3c05e83b1b7ca4，树 55a149c91484453a2364a826cbe865c3e6a43d2e。仅 crates/runtime-host/src/host.rs、crates/daemon-server/src/gateway.rs 含内联测试与 crates/daemon-server/src/service.rs 必要适配，+61/−24。未改 tests.rs、recovery.rs、协议、依赖、生成物或 fix1。09 doing，06 冻结，H 未交还，临时工作树回收。未合入、结卡、部署。

## 归属依据

宿主在原停机调用成功时保存实际回执，随后执行启动。原 restart_for_probe 保持原返回类型，网关经 service.rs 获取可选停机回执与启动结果。前置检查或停机失败无停机回执，停机成功后启动失败仍有停机回执。网关沿用原已授权请求及预留身份，仍在同一次状态加锁内分别登记实际返回的 operationId，再刷新事件、处理启动错误。没有推算编号、认领快照、扩大队列、增加持久记录类型或反向依赖。仍使用原 512 条归属表及回执存活期保护。

## 九项及压力验证

[逐轮输出](2026-12-20-PC09-fix2重启归属与溢出逐轮输出-hzh-mac-b.md)。最终版 112 次运行均退出 0，无忽略。G 九项单线程和八线程各 9/9，其中行为 8/8、事件诊断 1/1。另带 C18.2/B1 的两次各 10/10。

| 事件容量 | 启动成功的事件诊断 | 启动失败的事件诊断 |
|---|---|---|
| 2 | 2 条，重同步，仅见启动 | 2 条，重同步，无操作事件 |
| 5 | 1 条，重同步，无操作事件 | 1 条，重同步，无操作事件 |
| 6、1024 | 6 条，无重同步，见停、启 | 6 条，无重同步，见停机 |

- 行为四项原失败 small、five、error_small、error_five 均通过。另四项 default、six、error_default、busy 保持通过。成功时宿主有两条操作，启动失败 core_unavailable 时保留一条停机。每条原会话读回完整相同，终态取消 cannot_cancel，同 peer 第二会话和撤权后读、取消均 permission_denied。同号重放回执相同，成功实发 3，失败 0。
- busy 在 1024 容量下经 513 次其他会话策略写入及逐次撤权后两条仍可查。额外在容量 2、5 下各对启动成功及失败施加同等 513 次压力，4/4。
- 原 25 例首次 24/25。模拟后端已从单启动回执改为返回停、启两条，restart_authenticated_once_conflicts_replay_and_revocation 旧断言仍要求一条。将该断言改为精确比对两条编号和会话，保留单次启动及重放断言。单例复核后重跑全部。最终原 25/25、补 5/5、补 2/2，g7、g6 单及八线程各 7/7、10/10。原七例八线程 100 轮各 7/7，停机排空 7.370083–36.233833 ms。

## 双树门禁

最新 Gitee main d352ca21415422e0b6be6e140b9e6acd028a4e4c。git merge-tree --write-tree HEAD origin/main 得 913810acdd328babb22c41e23ea30815c41634cc，相对 dd024e9 与相同主干组合树 e2a16555b21592738c179e90dd2be129fe7f0fdd 仅上述三文件，逐件 cmp 与测试输入相同。git diff --check、暂存扫描及 gitleaks git --redact --no-banner 分别指定 --log-opts=dd024e9..HEAD 和 e73dc5a..HEAD 全部退出 0，零发现。

Mac arm64，Rust 1.100.0，RUSTUP_AUTO_INSTALL=0，CARGO_NET_OFFLINE=true。P 展开为 -p runtime-host -p pcryoxy-daemon，target 依次为 x86_64-unknown-linux-gnu 与 x86_64-pc-windows-msvc。

| 命令 | 纯分支 | 组合树 |
|---|---|---|
| cargo fmt P -- --check | 0 | 0 |
| cargo test --locked --offline P --lib -- --test-threads=8 | 101，既有 crates/secure-store/src/lib.rs 第 132 行 PlatformKind E0004 | 0，宿主 130/130，Mac daemon 条件编译 0 例 |
| cargo check --locked --offline --target $target P --all-targets | 0、0 | 0、0 |
| cargo clippy --locked --offline --target $target P --all-targets --all-features -- -D warnings | 0、0 | 0、0 |
| sh tools/check-all | 1，缺 node_modules/.bin/pnpm | 1，同左 |

未安装依赖，未触真实代理及真实核心。Mac 用 TestHost、FakeCore、ProbeMeter、模拟代理、临时文件与 Unix Peer。未重跑已签调度器历史套件或隔离模型。Linux、Windows 原生服务、IPC、生产批次、核准真核与整卡放行另验。

## 复跑

按 [6ccc325 装配](2026-12-20-PC09-fix2三项P1退修与七例复验-hzh-mac-b.md) 将本轮组合树解至 $T/combined，沿用 6a741e1 的 join.py、join.tests 与后续 g5、g6、g7 输入。按原说明取得 mac1。原输入末尾直接追加 71e225d 唯一 Rust 块，保留末尾单 LF。三处 SHA-256 已核。

- 原 f030c54de9c3b31b4ee4d0c3c8ad2fe4595c117b1fb5d45375d0f4d5e483953d
- 增量 60441459c0bbf2e01392827c6dbd8b6f14c4fc8a9bb3b2e9ddee9990295e3694
- 合并 eb9695a6111f025154abc743f2fb2aec16e478096d08e99f73e44c7955df7a2b

```bash
set -e
python3 "$T/join.py"
mkdir "$T/final"
for i in 1 8; do "$T/joined" g8_ --nocapture --test-threads=$i > "$T/final/g8-$i" 2>&1; done
set -e
cd "$T/final"
run_case(){ local file=$1;shift; ../joined "$@" --nocapture >"$file" 2>&1 || { tail -25 "$file";exit 1; }; }
for threads in 1 8;do
run_case g7-$threads --test-threads=$threads g7_
grep '7 passed' g7-$threads
run_case g6-$threads --test-threads=$threads g6_
grep '10 passed' g6-$threads
done
run_case old25 --test-threads=8 joined_ probe_tests wired_ repair_ g5_ --skip ::retry_ --skip ::p1_
grep '25 passed' old25
run_case extra --test-threads=8 ::retry_
grep '5 passed' extra
run_case p1 --test-threads=8 ::p1_
grep '2 passed' p1
for i in {1..100}; do run_case "seven-$i" --test-threads=8 joined_ probe_tests --skip repair_ --skip ::retry_ --skip ::p1_;grep -q '7 passed' "seven-$i";done
grep -h '7 passed' seven-*|wc -l
```

临时副本沿用 6ccc325 的 third 授权夹具，另加四个测试，分别用 wired_run 调用 g8_pair(cap,513,fail)，cap 取 2、5，fail 取 true、false。原 G 输入保持不变。执行 third-bin g8_ c18_2_and_b1 --test-threads=1 --nocapture 和八线程同命令，再单独执行 third-bin ::overflow_ --test-threads=8 --nocapture。
