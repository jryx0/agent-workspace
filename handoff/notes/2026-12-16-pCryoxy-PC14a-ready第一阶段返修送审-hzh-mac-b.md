---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc14a-ready
model: GPT-6 (Mac Codex)
---

# 06 监听返修 · Windows 独立复验与 G 复审材料

依据 [b3ae6e6](../2026-12-16-pCryoxy-G放行06接手返修-hzh-mac-b.md) 及 [216ccdd 的 06 裁决](2026-12-16-pCryoxy-G监听回归与转换回收及调度签名裁决-hzh-mac-b.md)。执行人为 Mac 实施会话，非 G。2026-12-16 UTC+8。

## 交付对象

- 分支 `agent/codex/pc14a-ready`，起点为 WorkBuddy 原交还分支的 `e99b8cde62275f71e94ffd903afedc6f2f80c05c`。原分支未改。
- 候选 `933845a70d7508533ddc39015fc536854b127bef`，树 `f38d9badce23e247a4b28d3f4e68d07191905951`。唯一差异 `crates/runtime-host/src/relay.rs`，相对父 +405/−357，相对 Gitee main `d352ca21415422e0b6be6e140b9e6acd028a4e4c` +424/−6。文件 SHA-256 `367da1e19f845fca4fc30bc720ff65e0550d151fe16f3e40c377fb69b29b4a2a`。
- 仅本机项目分支已提交。项目跨机推送范围待确认，共享仓只交文字证据。先由独立 Windows 终端核对同一候选并回执，再交 G 作签署判断。不要以交叉检查代替原生回执。

## 修前观测与修正

在 e99b8cd 临时导出树加诊断探针，单线程 Tokio，外端口映射到回环模拟上游，所有读写都有失败截止。普通路径 new + sync 不另开闸，发 05 01 61，sync 为真但三次均 ConnectionReset。另一组在旧实现放行第一代并关闭排空，同一线程不让出调度，外部同步连接并写 05 01 71，随后才提交第二代。未发新请求，上游三次均收到 05 01 71 并返回 05 ff。

候选移除无生产调用者的三原子闸门及 dead_code 豁免，回到宿主现有 new + sync。accept_loop 在登记任务的同一把锁内检查永久关闭信号。已登记的拨号、握手、复制仍受 until_closing 取消。原地 poll_join_next，等待者取消时未完成的任务仍归原 JoinSet 持有。同步锁不跨 await。

**仅限试验**。Window 以每次独立的 ConnectionRelay 及单向 watch 通道区分代次。旧通道永不重新开放。测试单写者先撤销并按绝对截止排空，未确认排空时不许发布。模拟代理仍指向本入口时须恢复并确认读回，失败保留原绑定并拒流。确认解除依赖后才回收旧监听及积压队列。验证用独立临时监听，只核对持有者仍持有的连接的精确对端，经过真实外入口和转发函数，只协商 SOCKS 方法。验证监听也销毁，成功后重新绑定服务。该策略有换绑间隙，且最终服务套接字与验证套接字不同。不能据此签署宿主接管、无缝换代或系统代理恢复。未接入 host.rs、recovery.rs、插件及真实代理，未实现完整停机预算或 W22。

## 复测证据

六个内联用例在单线程运行时使用真实回环，超时为失败。普通请求与验证标识分列，收尾核上游序列及非阻塞 accept 无额外连接。

| 用例关键字 | 断言与实测 |
|---|---|
| ordinary_sync | 不手动开闸，05 01 00 协商、模拟 CONNECT 成功应答和 pong 回传成功，无外部业务流量 |
| closed_backlog | 两轮内外端口均不变。关闭期已接收 91、未 accept 已写入 92 均 EOF 或重置。上游方法序列仅 00、82、00、83，其中 00 为验证，82、83 为新请求 |
| failed_verification | 候选仅收验证 00 并回 ff，未发布。重新验证原目标，旧许可拨号被中断，96 零到达，原目标只收 00、86 |
| close_cancels | 在最后取消检查后、真实拨号前暂停，撤销并排空后在同一内部地址换新上游。恢复信号无接收者。旧核零连接，新核仅 00、84，93 未到达 |
| close_interrupts | 双端保持模拟 CONNECT 流，ping 通过后在 1 秒预算内排空，双方均关闭。模拟写后读回不符及外部改值均不解绑定，不覆盖第三方设置 |
| drain_deadline | 阻塞任务未释放，50 ms 绝对截止返回失败，原任务集保留 1 项，禁止撤绑定和发布。释放后完成清理，普通请求零到达 |

## 门禁及复核步骤

Rust 1.100.0，RUSTUP_AUTO_INSTALL=0，锁定离线。Mac arm64。工作树与候选 git archive 干净副本均实测。主干用 d352ca2 导出树，修前为 e99b8cd。

```sh
cargo fmt -p runtime-host -- --check
cargo fmt --all -- --check
cargo test --locked --offline -p runtime-host --lib relay
cargo test --locked --offline -p runtime-host
cargo clippy --locked --offline -p runtime-host --all-targets --all-features --no-deps -- -D warnings
cargo clippy --locked --offline -p runtime-host --all-targets --all-features --no-deps --target x86_64-pc-windows-msvc -- -D warnings
sh tools/check-all
git diff --check e99b8cd..933845a
git diff --check d352ca2..933845a
gitleaks git --log-opts='e99b8cd..933845a' --redact --no-banner .
gitleaks git --log-opts='d352ca2..933845a' --redact --no-banner .
```

| 检查 | 主干 | 修前 | 候选 |
|---|---|---|---|
| 包 fmt | 0 | 1，四处 | 0，全仓 fmt 也为 0 |
| relay 专项 | 19/19 | 19/19 | 20/20，0 失败、0 忽略，退出 0 |
| runtime-host 全包 | 未跑 | 123/123 | 123/123，0 失败、0 忽略，退出 0 |
| Mac 严格 Clippy | 101，host.rs 102、113、1221 | 101，另增 forward 9/7 | 101，逐项比对与主干同三项 |
| Windows MSVC 交叉严格 Clippy | 0 | 101，forward 9/7 | 0 |
| 统一脚本 | 未跑 | 1 | 1，本树缺 node_modules/.bin/pnpm，未安装依赖 |

最终工作树对同一测试程序筛选表中 6 项重复 50 轮，300/300 通过。两区间 git diff --check 退出 0，gitleaks 分别扫描 1 和 2 个提交，均退出 0、零命中。Windows 独立终端请记录原生包测试及以上六项、相同端口重绑与 EOF/重置表现、严格 Clippy 和 tools/check-all.ps1 -GitRange d352ca2..933845a，列出失败和忽略项。G 请另核两种 P0 与未接线边界。未改依赖、未合入、未署审、未部署。
