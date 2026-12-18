---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# PC-09-fix2 宿主与网关联验记录

## 送审对象

按 [G 准入](2026-12-18-G登记08离线核验授权与09接线准入-hzh-mac-b.md) 接续。未改模型和 S，未重跑其独立套件。Gitee 推送后 fetch 原卡分支，核对 FETCH_HEAD 如下。

- agent/codex/pc09-fix2 为 a0ce306919c5744c2032ee3727c87d7a2b0680aa
- 唯一父 5b4d674d3c987286e2adfc93c97aec2822034458，再上为 a0223c2、e73dc5a
- 产品树 21c8d9c28973534ef24259745e1e4fd6694778df
- Gitee main 为 d352ca21415422e0b6be6e140b9e6acd028a4e4c
- git merge-tree --write-tree a0ce306 d352ca2 得 b93670d0d8f325d547c256d10685fc8a3e88375c。临时归档基树 c3702e2ca33eae4e00f4cd24245ad2a82bfd853f 与此树仅差四文件，逐件 cmp 核实测试输入。未产生合并提交。
- ~/source/pCryoxy.wt/codex-pc09-fix2 已清洁回收。四文件保留 2440943 的占用，待 G 独立复审。06 继续等待 H 书面交还。08 无交叉修改。

## 复核重点

1. host.rs 1485、1552、1579、1616、1637 接五方法。S 校验收据与版本，H 持票和本轮追踪器。run_tracked 进入阻塞队列前取双许可，真实闭包退出才归还。任务异常先提交可验证终态再报 InternalError，缺项 false 中止，明确取消 Cancelled，已知失代 RevisionConflict。直接调用由独占借用串行，丢弃时剩余阻塞许可托管旧票。直接空集合沿用原手动健康快照回执，无自动投票。recovery.rs 仅清旧装配。
2. gateway.rs 815、956、1028 每个 Gateway 共用一条 FIFO，运行一项，等候 32 项，其中手动最多 31，同项等待者上限 64。队满 CoreUnavailable。按会话、规范化请求号和摘要核冲突、缓存与在途。先拿宿主再拿队列锁，锁外等网络及排空。自动项按宿主代次、修订、实例和 epoch 退队，同代合并。重启先准入，stop/start 的实际操作标归属，返回原 start 回执，不另建探测成功操作。service.rs 双泛型适配器保持 Call，按轮首与策略计时，跳过错过的 tick，后台仅留末次固定错误码和饱和计数，停机先撤权。
3. H 的直接入口没有 D 依赖，独立使用 &mut RuntimeHost。D 经 HostAdapter 共用同一 H 租约。外部 Tauri 持锁方式、平台服务和真核调度不在本段执行证据内。

## 计量

Mac 夹具使用真实 H、S、FakeCore 和有计数的替身传输，无外部网络探测。每组 3 个自动轮，轮前手动建立初始赢家，轮间手动一次，计数逐轮分开。每次提交前后断言映射及探测次数不变。首轮实测如下。

|节点|策略上限|批|实发|映射|峰值|
|---:|---:|---:|---:|---:|---:|
|2|16|1|2|1|2|
|17|16|2|17|2|16|
|33|16|3|33|3|16|
|17|3|6|17|6|3|
|2|1|2|2|1|1|

低并发 1 复用已确认的首批映射。赢家按成员序从首位转到末位再保持，双节点为 1→2→2。覆盖 timeout 确定失败、缺项与重复首值、过期提交、旧号清理、阻塞任务 panic、组 1 成功组 2 拒绝后仅重试 2，新增映射和探测均为零。丢弃 runner 后双计数仍为 1，取消至归零采样 36.0665 ms。Direct 在排空前拒绝重启，排空后验证重启、tick、手动三入口。

网关内联四例验证畸形请求、鉴权与撤权、同号异摘要、大小写重放、一次原回执、队满、取消后释放容量、自动合并、连续换代、延迟丢弃、准备异常和停机。另三例以在途阻塞屏障联接真实网关与测试宿主，17 节点重启及重放后累计 17，自动后 34，手动后 51，未到期仍 51。策略连续换代时旧手动只发 3 次，仍在等的旧自动收冲突，丢弃另一旧等待者不影响新自动，新轮 17 次。停机期间取消排队重启，实际许可排空。七例八线程同一二进制连续 100 轮全过，停机排空采样 7.71–42.59 ms。以上是隔离测量，无生产时限承诺。

初测并行备份一例失败，单测通过。八线程跨模块复跑抓到两个宿主同一微秒共用临时目录，写指针报 DiskMemoryDiverged。已给测试目录加进程内原子序号，保留产品磁盘错误处理。最终八线程 H 122/122，联验 100/100。

## 门禁与缺件

- RUSTUP_AUTO_INSTALL=0，CARGO_NET_OFFLINE=true，未安装依赖。cargo fmt -p runtime-host -p pcryoxy-daemon -- --check 与 git diff --check 通过。gitleaks 暂存、5b4d674..a0ce306、e73dc5a..a0ce306 均零发现。
- 分支及组合树各自 x86_64-unknown-linux-gnu 与 x86_64-pc-windows-msvc 的两包 cargo check --all-targets、cargo clippy --all-targets --all-features -- -D warnings 均退出 0，均加 --locked --offline --target。仅交叉编译，未原生运行。
- 原分支 cargo test --locked --offline -p runtime-host -p pcryoxy-daemon --lib 退出 101，crates/secure-store/src/lib.rs 132 行 PlatformKind E0004，基线可复现。组合树 Mac 的 runtime-host 库测退出 0。D/lib.rs 与 H/recovery.rs 在 Mac 不启用。下附夹具只复用实际网关源码、适配器相关方法体和 H 测试宿主，临时放开 Unix Peer 类型，WriterGuard 仅为类型占位，不覆盖原生服务、IPC、平台认证或真核。
- sh tools/check-all 退出 1，缺 node_modules/.bin/pnpm。待具备已授权前端依赖、Linux 与 Windows 原生环境及核准真核后，G 另核统一门禁、实际服务停机与平台装配。未触碰真实代理、核心或工具链。

## Mac 临时复跑

以下在本机映射后的独立临时区执行。T 设为本次新建的空临时目录绝对路径并导出。先从含产品提交的仓库归档，然后在组合树运行。两个附块分别保存到 T 下的 join.py 和 join.tests。需要本机同版 Rust、离线缓存及相同 Cargo build 布局。临时脚本由 cargo -vv 取已锁定依赖，路径不写入仓库。

```bash
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
export H=crates/runtime-host/src/host.rs D=crates/daemon-server/src/gateway.rs V=crates/daemon-server/src/service.rs
tree=$(git merge-tree --write-tree a0ce306 d352ca2)
test "$tree" = b93670d0d8f325d547c256d10685fc8a3e88375c || exit 1
mkdir "$T/combined"
git archive "$tree" | tar -xf - -C "$T/combined"
cd "$T/combined" || exit 1
cargo test --locked --offline -p runtime-host --lib --no-run -vv >"$T/mac1" 2>&1 || exit 1
cargo test --locked --offline -p runtime-host --lib -- --test-threads=8 || exit 1
python3 "$T/join.py" || exit 1
"$T/joined" --test-threads=1 wired_ --nocapture || exit 1
for i in {1..100}; do "$T/joined" --test-threads=8 joined_ probe_tests --nocapture || exit 1; done
```

### join.py

```python
from pathlib import Path
import os,re,subprocess
t=Path(os.environ['T'])
d=Path(os.environ['D']).resolve()
h=Path(os.environ['H']).resolve()
v=Path(os.environ['V']).read_text()
lib=(h.parent/'lib.rs').read_text()
contract=(d.parent/'contract.rs').read_text().replace('#[cfg(target_os = "linux")]','')
root=re.sub(r'(?m)^((?:pub\(crate\) )?mod (\w+);)',lambda m:f'#[path="{h.parent}/{m[2]}.rs"] '+m[1],lib)
root=root.replace(str(h),str(t/'testhost.rs'))+'\nextern crate self as runtime_host;pub struct WriterGuard;\nmod contract{'+contract+'}\n#[path="'+str(d)+'"] mod gateway;'
(t/'join.rs').write_text(root)
adapter='''use crate::contract::{AuthContext,Peer,CommandGateway,Call};
use crate::gateway::{Gateway,LocalAuth,HostBackend};
use serde_json::Value;
struct HostAdapter(TestHost);
impl HostBackend for HostAdapter {
'''+v[v.index('    fn stamp(&self)'):v.index('    fn prepare_confirmation(')]+v[v.index('    fn decode_probe_nodes('):v.index('\n}',v.index('    fn finish_probe_command('))+2]
tests=h.read_text().replace('    struct NoopProbe;',adapter+'\n'+(t/'join.tests').read_text()+'\n    struct NoopProbe;')
(t/'testhost.rs').write_text(tests)
args=[]
for ext in re.findall(r'--extern (\S+)',next(l for l in (t/'mac1').read_text().splitlines() if 'rustc --crate-name runtime_host' in l)):
 args+=['--extern',ext]
out=t/'combined/target/debug'
subprocess.run(['rustc','--test','--edition=2024',str(t/'join.rs'),*[v for p in (out/'build').glob('*/*/out') for v in ['-L','dependency='+str(p)]],*args,'-o',str(t/'joined')],check=True)

```

### join.tests

```rust
fn joined_gateway(mut host:TestHost)->(Gateway,AuthContext){
    assert!(host.start_event_feed().is_ok());
    let peer=Peer::Unix(1);
    let ctx=AuthContext::new(peer.clone(),42,Instant::now()+Duration::from_secs(30));
    (Gateway::new(Box::new(HostAdapter(host)),Arc::new(LocalAuth::new(peer))),ctx)
}
#[test]
fn joined_restart_automatic_and_manual(){
    wired_run(async{
        let (host,m,_)=wired_host(17,16).await;
        let (g,c)=joined_gateway(host);
        let start=request(Command::RuntimeRestartCore,serde_json::json!({}),Some("2"));
        let reply=g.dispatch(c.clone(),Command::RuntimeRestartCore,start.clone()).await;
        assert_eq!(reply["ok"],true,"{reply}");
        assert_eq!(m.sent.load(Ordering::Acquire),17);
        assert_eq!(reply,g.dispatch(c.clone(),Command::RuntimeRestartCore,start).await);
        assert_eq!(m.sent.load(Ordering::Acquire),17);
        assert!(g.run_scheduled_probe_cycle().await.is_ok());
        assert_eq!(m.sent.load(Ordering::Acquire),34);
        let manual=request(Command::ProbeStart,serde_json::json!({"nodeIds":[]}),Some("2"));
        let reply=g.dispatch(c.clone(),Command::ProbeStart,manual).await;
        assert_eq!(reply["ok"],true,"{reply}");
        assert_eq!(m.sent.load(Ordering::Acquire),51);
        assert!(g.run_scheduled_probe_cycle().await.is_ok());
        assert_eq!(m.sent.load(Ordering::Acquire),51);
        assert_eq!(g.blocking_tracker().active_count(),0);
    })
}
#[test]
fn joined_drop_pending_restart_and_stop_during_send(){
    wired_run(async{
        let(host,m,_)=wired_host(17,3).await;
        m.held.store(true,Ordering::Release);
        let(g,c)=joined_gateway(host);
        let worker=g.clone();
        let a=tokio::spawn(async move{worker.run_scheduled_probe_cycle().await});
        while m.active.load(Ordering::Acquire)==0{assert!(!a.is_finished());tokio::task::yield_now().await}
        let mut b=g.dispatch(c,Command::RuntimeRestartCore,request(Command::RuntimeRestartCore,serde_json::json!({}),Some("2")));
        std::future::poll_fn(|cx|{assert!(b.as_mut().poll(cx).is_pending());std::task::Poll::Ready(())}).await;
        drop(b);
        let start=Instant::now();
        g.cancel_background_work();
        assert_ne!(g.blocking_tracker().active_count(),0);
        m.held.store(false,Ordering::Release);
        assert!(matches!(a.await.unwrap(),Err(ErrorCode::Cancelled)));
        assert!(g.drain_blocking_work(Instant::now()+Duration::from_secs(2)).await.is_ok());
        assert_eq!(g.blocking_tracker().active_count(),0);
        assert!(m.sent.load(Ordering::Acquire)<=3);
        println!("joined stop drain {:?}",start.elapsed());
    })
}
#[test]
fn joined_twice_while_held(){
 wired_run(async{
    let (host,m,_)=wired_host(17,3).await;
    m.held.store(true,Ordering::Release);
    let (g,c)=joined_gateway(host);
    let w=g.clone();
    let cc=c.clone();
    let a=tokio::spawn(async move{w.dispatch(cc,Command::ProbeStart,request(Command::ProbeStart,serde_json::json!({"nodeIds":[]}),Some("2"))).await});
    while m.active.load(Ordering::Acquire)!=3{assert!(!a.is_finished());tokio::task::yield_now().await}
    let mut stale=vec![];
    for rev in [1,2]{
        let mut f=Box::pin(g.run_scheduled_probe_cycle());
        std::future::poll_fn(|cx|{assert!(std::future::Future::poll(f.as_mut(),cx).is_pending());std::task::Poll::Ready(())}).await;
        stale.push(f);
        let mut q=request(Command::HealthSettingsSet,serde_json::json!({"intervalMs":5000,"timeoutMs":500,"concurrency":rev,"failuresToIsolate":1,"successesToRecover":1}),Some("2"));
        q["requestId"]=serde_json::json!(format!("00000000-0000-4000-8000-{rev:012x}"));
        let r=g.dispatch(c.clone(),Command::HealthSettingsSet,q).await;
        assert_eq!(r["ok"],true,"{r}");
    }
    let mut fresh=Box::pin(g.run_scheduled_probe_cycle());
    std::future::poll_fn(|cx|{assert!(std::future::Future::poll(fresh.as_mut(),cx).is_pending());std::task::Poll::Ready(())}).await;
    drop(stale.pop());
    assert!(matches!(stale.pop().unwrap().await,Err(ErrorCode::RevisionConflict)));
    assert_eq!(m.sent.load(Ordering::Acquire),3);
    m.held.store(false,Ordering::Release);
    assert_eq!(a.await.unwrap()["error"]["code"],"revision_conflict");
    assert!(fresh.await.is_ok());
    assert_eq!(m.sent.load(Ordering::Acquire),20);
    assert_eq!(g.blocking_tracker().active_count(),0);
 })
}

```
