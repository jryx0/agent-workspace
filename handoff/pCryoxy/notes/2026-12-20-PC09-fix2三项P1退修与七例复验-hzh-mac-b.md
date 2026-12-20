---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 三项 P1 退修与七例复验

续 e704c71，交 #g-review 独立复审。Gitee agent/codex/pc09-fix2 快进并 fetch 回读 dd024e900dea8917831ae95d1b3c05e83b1b7ca4，唯一父 cf42d952ff4835208521196033a3684fe9825c87，产品树 825451954a15a239fa9382f4a3bfd39330baff60。仅 crates/runtime-host/src/host.rs、crates/daemon-server/src/gateway.rs 含内联测试，以及所有者本轮明确授权的 crates/daemon-server/src/tests.rs 第 453、461、469 行三个请求键 id 改 operationId，断言不变。+224/−27。原工作树已回收，分支保留。09 doing，06 冻结，H 未交还，未合入、结卡、部署。

## 退修及结果

[逐轮输出](2026-12-20-PC09-fix2策略与操作归属逐轮输出-hzh-mac-b.md) 共 109 次运行，均退出 0，无忽略。[G 复验输入](2026-12-20-G复审08双会签与09重试七例-hzh-mac-b.md) 修前四轮各 3 过 4 败。修后单线程、八线程各 7/7。

| 分组 | 对照和实测 |
|---|---|
| 已过三例 | g7_policy126 重放原 op/1，并发 3、修订 2。g7_background510 内部占用从 510 降至 0，重启操作 1→3，下次调度成功。g7_direct_op 查询成功，终态取消 cannot_cancel |
| 原失败 g7_policy127 | 写并发 1、3 后查 127 次，重放 op/1，保持并发 3、修订 2 |
| 原失败 g7_background511 | 511 次虚拟到期按 DeadlineUnknown 收尾后 held=0，首个人工重启成功，操作 1→3，下次可调度 |
| 原失败 g7_op_owner、g7_op_other | 原会话查询成功，终态取消 cannot_cancel。同 peer 第二会话两项均 permission_denied |

- HealthSettingsSet 解码后、进入宿主前预留不可淘汰回执。命中时先鉴权及核摘要，返回原结果，不再调用宿主写指针、改策略、发事件或换代。内联后端以 generation 计执行次数，两次写后施加两个 8 MiB 响应和 CACHE_TTL 600 秒老化，重放计数仍 2，异内容冲突。共享 128 槽不扩容，127 条写后下一条策略写入在执行前拒绝，仍留停机位。
- Desktop 外部请求仍走 512 槽回执。内部一次性调度仅由完成对象持有令牌，宿主保存一个弱引用。进行中同号冲突，其他到期任务不推进期限。仅匹配宿主可消费一次，完成或失败清位，丢弃后弱引用失效。内联实测错宿主、丢弃、同号大小写冲突和 1024 次取消，原外部记录保留 1，重放操作增量 0，重启与手动合计实发 6，停机和下次调度成功。组合库测另覆盖本机回环成功刷新。
- OperationGet、OperationCancel 按 OperationRequest 解码，读缓存和宿主前核 peer 与会话，缺归属返回 operation_not_found，旧 id 单字段 invalid_input。额外联验从重启结果和快照取启动 op/2、停机 op/1，两条均比对完整操作。128 查询、16 MiB、600 秒和 513 个其他操作后，原会话读回相同，终态取消 cannot_cancel，第二会话及撤权后读取消均拒绝，实发保持 3。
- 旧 g6 十例单、八线程各 10/10，含旧重启不覆盖后续停机。原 25/25 含 g5，忙态、回滚、排空保护通过，取消至排空 21.461583 ms。原补充 5/5，本轮内联 2/2，双操作压力及授权夹具各 1/1。原七例八线程 100 轮各 7/7，停机排空 4.434458–37.725916 ms。

## 双树门禁

最新 Gitee main d352ca21415422e0b6be6e140b9e6acd028a4e4c。git merge-tree --write-tree dd024e9 d352ca2 得 e2a16555b21592738c179e90dd2be129fe7f0fdd，相对 cf42d95 与同一主干的组合树 e71ecd90241225533ecc427117fe9e3b872533f5 仅上述三文件，逐件 cmp 与测试输入相同。git diff --check、暂存扫描及 gitleaks git --redact --no-banner 分别指定 --log-opts=cf42d95..HEAD 和 e73dc5a..HEAD 全部退出 0，零发现。

Mac arm64，Rust 1.100.0，RUSTUP_AUTO_INSTALL=0，CARGO_NET_OFFLINE=true。P 展开为 -p runtime-host -p pcryoxy-daemon，target 依次为 x86_64-unknown-linux-gnu 与 x86_64-pc-windows-msvc。

| 命令 | 纯分支 | 组合树 |
|---|---|---|
| cargo fmt P -- --check | 0 | 0 |
| cargo test --locked --offline P --lib -- --test-threads=8 | 101，既有 crates/secure-store/src/lib.rs 第 132 行 PlatformKind E0004 | 0，宿主 130/130，Mac daemon 条件编译 0 例 |
| cargo check --locked --offline --target $target P --all-targets | 0、0 | 0、0 |
| cargo clippy --locked --offline --target $target P --all-targets --all-features -- -D warnings | 0、0 | 0、0 |
| sh tools/check-all | 1，缺 node_modules/.bin/pnpm | 1，同左 |

未安装依赖，未触真实代理及真实核心。Mac 用 TestHost、FakeCore、ProbeMeter、模拟代理、临时文件与 Unix Peer。未重跑已签调度器历史套件或隔离模型。Linux、Windows 原生服务、IPC 与核准真核待验。

## 复跑

沿用 [bc3c98d 装配](2026-12-19-PC09-fix2会话内重试退修与十例回归-hzh-mac-b.md) 和 6a741e1 的 join.py、join.tests。解出本轮组合树至 $T/combined，按原方法取得 mac1。已含 673524b、d8c6b6d 两个附件的输入末尾直接追加 0e7808c 的 g7_ Rust 块，保留末尾单 LF。三处 SHA-256 已核。

- 原 88478e08609a119d31642de76517b67438731733cb4a0e2206a05d50f6f3a018
- 增量 9680799ea677972b38c9d7600999351d02219fe1e881bd7b210d3bbdd49b1531
- 合并 f030c54de9c3b31b4ee4d0c3c8ad2fe4595c117b1fb5d45375d0f4d5e483953d

```bash
python3 "$T/join.py" || exit 1
set -e
mkdir "$T/final";cd "$T/final"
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

两项额外联验用临时装配副本，未改 G 七例输入。pair 用真实网关源码副本，测试辅助方法按内联压力用例向缓存写两次 MAX_REPLY 大小查询、老化 CACHE_TTL、prune_state，再给第二会话 remember_owner 513 个独立操作。按上文两条完整回执对照，执行 pressure-bin receipt_pair_pressure --nocapture。third 取 tests.rs 的 MultiPeerAuth、OpHost、原 c18_2_and_b1 测试及请求与运行时辅助函数，local_peer 模拟 Unix(1)，出错报告改标准错误，执行 third-bin c18_2_and_b1 --nocapture。均为本机模拟，未启动服务。
