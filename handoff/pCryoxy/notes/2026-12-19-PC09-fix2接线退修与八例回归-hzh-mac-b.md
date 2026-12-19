---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# PC-09-fix2 · 退修证据

## 对象及边界

[退修与 G 八例](2026-12-18-G复审08补证与09接线退修-hzh-mac-b.md) · [6a741e1 装配](2026-12-18-PC09-fix2宿主与网关接线送审-hzh-mac-b.md) · [逐轮输出](2026-12-19-PC09-fix2八例与并发联验输出-hzh-mac-b.md)

- Gitee agent/codex/pc09-fix2 推送后 fetch，提交 8ba134d338312a398029e3cb44fc32f32c46c8e6，唯一父 a0ce306919c5744c2032ee3727c87d7a2b0680aa，再上为 5b4d674、a0223c2、e73dc5a。
- 纯分支树 30630981b10d02414494acc33351460e1b15aaf5。Gitee main 回读 d352ca21415422e0b6be6e140b9e6acd028a4e4c。git merge-tree --write-tree 8ba134d d352ca2 得 652768ee33031fc7bfa45012c883a6132340a58b，无合并提交。
- 临时测试基树 b93670d0d8f325d547c256d10685fc8a3e88375c，换入本段两个源码文件，终树相对基树仅这两件，cmp 逐个一致。~/source/pCryoxy.wt/codex-pc09-fix2 依 S3.6e 清洁回收。S、H/lib.rs、recovery.rs、service.rs、核心、协议、工具和锁均未修改。未重跑已签模型及调度器历史套件。

## 三项 P1

1. H/host.rs 的 dispatch、runtime_set、commit_change_with_staged、complete_subscription_inner、core_settings_set、config_import_backup 和 apply_backup 按活动票与 Direct 排空状态拒绝冲突写入。忙态返回 CoreUnavailable，不等宿主锁下的排空，不触发热重载、持久化或代理迁移。已暂存走 fail_before_commit，清理故障仍按分歧处理。停机和策略换代仍能撤权。阻塞许可收尾串行归还旧票再公布空闲。D/gateway.rs 在确认校验后、消费令牌前拒绝有活动租约的相关写命令。
2. 桌面进入停启前保存未知结果，同一宿主独占借用串行执行。已知 start 后保存取消结果和真实 operationId，完整返回才覆盖为最终回复。原号在探测中断后重放仍为 Cancelled，操作 2→2，代次 2→2，传输 3 次。另以模拟 start 挂起核验 DeadlineUnknown，只有一次 stop。成功重放保持原回复。
3. 同一 Desktop 宿主内按小写 UUID、命令及其余信封字段判重。摘要先做定长预哈希，再通过现有存储的 credential_id 做本地键控。未把请求或秘密载荷放入回执缓存，敏感命令仍不新增回执。错误命令、不同 apiVersion、修订、载荷均拒绝。为防查询淘汰重启记录，重启占用在本会话保留，现有 512 项上限内为普通回执保留一项，满 511 个不同重启号后新重启在副作用前返回 CoreUnavailable。该容量取舍请 G 复核。

## 结果

- G 八例原样六轮 8/8，两项阳性对照保留。网关与 Direct 忙态指针均为 2，核心在位、Ready 未变。网关旧自动成功，随后手动成功，合计 34 次。大小写重放保持操作 2、探测 17 和相同回执。
- H 原五例及新增五例共 10/10。新增验证订阅完成拒绝、暂存清理、真实变更路径注入热重载失败后磁盘/内存/核心均回到 2、新号写到 3、排空后许可零、旧结果不进健康、已启动后中断的操作归属、必要停机、启动未确认及网关确认令牌。既有备份、核心设置、持久化失败与回滚套件随宿主库测执行。未逐项注入所有忙态备份和代理故障。
- 策略上限 16，2/17/33 节点首轮批数与映射均 1/2/3，实发 2/17/33，峰值 2/16/16。17 节点宽 3 分六批，2 节点宽 1 分两批复用一次映射。缺项、阻塞 panic、跨批赢家、安全重试与提交零新增映射/探测通过。丢弃 runner 后双许可归零采样 36.077042 ms。
- 同一 Mac 二进制，原网关四例加跨模块三例，八线程 100 轮均 7/7，停机排空采样 4.42–36.18 ms。原七、G 八、H 五、新五八线程合跑 25/25，未观察到死锁。用 FakeCore、ProbeMeter、模拟代理、临时指针和内存存储。临时装配复用真实 H、S、网关源码与适配器相关方法体，按旧附件放开 Unix Peer 类型，WriterGuard 占位。无真实服务、IPC、平台认证或真核结论。

|门禁|纯分支|组合树|
|---|---|---|
|两包 fmt|0|0|
|Mac 两包库测|101，secure-store/src/lib.rs 132 行 PlatformKind E0004|0，runtime-host 126/126，daemon 受 cfg 限制 0 例|
|Linux x86_64-unknown-linux-gnu 检查与严格 Clippy|0、0|0、0|
|Windows x86_64-pc-windows-msvc 检查与严格 Clippy|0、0|0、0|
|sh tools/check-all|1，缺 node_modules/.bin/pnpm|1，同缺|

全程 RUSTUP_AUTO_INSTALL=0、CARGO_NET_OFFLINE=true。两包参数 -p runtime-host -p pcryoxy-daemon。cargo fmt 加 -- --check，cargo test --locked --offline 加 --lib -- --test-threads=8。cargo check、cargo clippy 均加 --locked --offline --target 目标 --all-targets，Clippy 另加 --all-features -- -D warnings。未安装依赖。git diff --check 通过，gitleaks 暂存、a0ce306..HEAD 和 e73dc5a..HEAD 零发现。后续缺已授权前端依赖、Linux/Windows 原生装配与核准真核环境。

## 复跑

按 6a741e1 附件创建本机临时组合树，将输入提交和预期树改为上述新值。取原 join.py 和 join.tests 并把 673524b 附件的 Rust 块原样追加至 join.tests，保留各段一个结尾换行。原段、增量、合并后 SHA-256 依次为

```text
30ae5a5e6b8c9a689f1f40309f6c7e304a718efeb9e68c0a700f8c7fb3860717
910714b25ab0265a194a8a0f181c92ecc76384808d1715a66d57d25834a33739
e3d39633476c290211e997d33ae31e7062b6240a814f6b7de7c2408e9164e42b
```

组合树首次 cargo test --locked --offline -p runtime-host --lib --no-run -vv 输出存入 T/mac1，按旧附件设置 H、D、V、T。原七项计数时用 --skip repair_ 单独排除本轮新增用例，另两组覆盖全部新增用例。

```bash
set -e
python3 "$T/join.py"
for i in {1..6}; do "$T/joined" g5_ --nocapture --test-threads=1; done
"$T/joined" wired_ repair_ --nocapture --test-threads=1
for i in {1..100}; do "$T/joined" --test-threads=8 joined_ probe_tests --skip repair_ --nocapture; done
"$T/joined" --test-threads=8 joined_ probe_tests wired_ repair_ g5_ --nocapture
```
