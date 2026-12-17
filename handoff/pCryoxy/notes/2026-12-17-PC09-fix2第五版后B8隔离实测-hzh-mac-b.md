---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# PC-09-fix2 第五版后 B8 隔离输入与实测

供 G 独立复跑。以 0cf8908 五方法表和 f0ed605 的 09 反例为准。735c9db 仅作反例。实测 macOS arm64，H/D 在 e73dc5a 和 d352ca2 间 git diff 退出 0。全程离线，无产品文件写入。

## 复跑

先在已配置 Rust 环境导出 BASE 指向产品库、NOTE 指向本附件的绝对路径。在新建空白的会话临时目录运行下列命令。需本地已有冻结 Git 对象、Tokio 1.54.1 和 pin-project-lite 0.2.17 缓存。临时清单与锁副本仅供隔离编译。第一个脚本仅提取三个片段并跑测试。第二个脚本为可选并行复跑。

```bash
set -eu
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
awk '/^<!-- begin run -->/{on=1; next} /^<!-- end run -->/{on=0} on && !/^```/' "$NOTE" > run.sh
awk '/^<!-- begin lab -->/{on=1; next} /^<!-- end lab -->/{on=0} on && !/^```/' "$NOTE" > lab.rs
awk '/^<!-- begin stress -->/{on=1; next} /^<!-- end stress -->/{on=0} on && !/^```/' "$NOTE" > stress.sh
bash run.sh
bash stress.sh
```

## 验证边界

- 取冻结源码中 Call、AutomaticRounds、RoundEvidence、ProbeRound 与 BlockingTracker。仅在临时 tracker 副本增加私有派发锁，取消也取同一锁。原 spawn_blocking、计数、许可析构和 wait_idle 原样执行。派发按全局、本轮顺序取锁，先持本轮许可，再由全局 tracker 送入 Tokio。监督者撤权、锁外等零、按号 finish 或 abort。最后一名等待者消失触发取消。完成判定在取回宿主锁后封闭取消入口。
- 单测试 crate 分 S/H/D 兄弟模块。S 私有轮由 H 独占票包裹，批数据按值拆包。D 经 Box<dyn HostBackend> 和 HostAdapter<B,K> 调用五方法。两个后端保留 Send + Sync + 'static，省略无关方法。直接手动、probe_tick 和重启后探测用 H 侧 Direct 句柄向同一监督者提交，测试 Send 与结果。未编译产品 HeadlessHost 的实际装配、重启流程、JSON、命令回执和持锁路径。
- 每核心一活动、最多三等待，其中手动最多二，自动合并为一。每项最多八等待者，完成缓存八项。会话、十六进制请求号、摘要使用小整数替身。固定节点 1、2、3，每批二个。版本、映射、时间、存储、组写、事件及投票用测试模型。观察记录表示已接受终态，事件数表示退出时排出的观测数。Timeout 注入确定失败，未测真实网络超时。窗口独立按 ms 测试。未复跑 fix1、未做 2/17/33 生产联验、Windows 或真核验证。
- error_paths 与 stop_and_drop、lease_barrier 覆盖六类反例。Abort 同时注入缺项和清理失败，主错误保留 InternalError，另记 PreflightFailed。Panic 为故意注入的阻塞任务异常。receipts 验证首值保留、外来批拒收、禁止重复签发、组写顺序 1/2/2 且重试零请求。detached_wrapper 独立中止异步包装任务。fifo 和 direct_and_manual 覆盖排队、重放、在途合并、冲突及直接入口。window 验证满窗及取消，四个终态为 75% 和 22.5 ms，1…31 ms 末窗抖动 1 ms。

## 记录

串行与并行脚本退出码均为 0。屏障耗时为本次样本。lab.rs SHA-256 为 a4451cebc348fcaa7b64c914c63bfbd3ab5afc40874f7f796b618c42c6992ca8。

```text
rustc 1.100.0 (0ef1bc386 2026-11-09)
cargo 1.100.0 (3acc79c0c 2026-11-05)

running 8 tests
........
successes:

---- detached_wrapper stdout ----
wrapper aborted live=(1,1) drained=(0,0) released=[1,2]

---- error_paths stdout ----
Prepare Err(InternalError) events=0 maps=0 writes=[] errors=[InternalError]
Disk Err(DiskMemoryDiverged) events=0 maps=1 writes=[] errors=[DiskMemoryDiverged]
Stale Err(RevisionConflict) events=0 maps=1 writes=[] errors=[RevisionConflict]
Missing Err(InternalError) events=1 maps=1 writes=[1, 2] errors=[InternalError]

thread 'tokio-rt-worker' (5096806) panicked at lab.rs:348:25:
injected
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
Panic Err(InternalError) events=1 maps=1 writes=[] errors=[InternalError]
Finish Err(PreflightFailed) events=3 maps=2 writes=[] errors=[PreflightFailed]
Abort Err(InternalError) events=1 maps=1 writes=[1, 2] errors=[PreflightFailed, InternalError]
Safety Err(PreflightFailed) events=2 maps=1 writes=[1, 2] errors=[PreflightFailed]

---- fifo stdout ----
FIFO [Some((4, 1)), Some((5, 1)), None, Some((4, 2))] commands=3 votes=1

---- lease_barrier stdout ----
A cancel to B admission 31.917µs, local=0 global=0

---- stop_and_drop stdout ----
stop BeforeSend sent=0 events=0
stop StopPrep sent=0 events=0
stop Gap sent=2 events=2
stop Block sent=2 events=0


successes:
    detached_wrapper
    direct_and_manual
    error_paths
    fifo
    lease_barrier
    receipts
    stop_and_drop
    window

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

100/100 x 8 passed
```

## run.sh

<!-- begin run -->
```bash
set -eu
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
rev=e73dc5a0f3f88e43b1fd29a2527a7f146848d1e1
git -C "$BASE" diff --exit-code "$rev" d352ca2 -- crates/runtime-host crates/daemon-server
git -C "$BASE" show "$rev:crates/runtime-host/src/host.rs" | sed -n '176,237p' | sed 's/struct BlockingTrackerInner {/struct BlockingTrackerInner { gate: Mutex<()>,/;s/self.inner.cancelled.store/let _guard = self.inner.gate.lock().unwrap(); self.inner.cancelled.store/' > tracker.rs
git -C "$BASE" show "$rev:crates/engine-scheduler/src/scheduler.rs" | sed -n '38,44p;54,65p' > rounds.rs
git -C "$BASE" show "$rev:crates/daemon-server/src/contract.rs" | sed -n '14p' > call.rs
cat > Cargo.toml <<'END'
[package]
name="b8lab"
version="0.0.0"
edition="2024"
[workspace]
[lib]
path="lab.rs"
[dependencies]
tokio={version="=1.54.1",features=["rt-multi-thread","sync","time"]}
END
git -C "$BASE" show "$rev:Cargo.lock" > Cargo.lock
rustc -V
cargo -V
cargo test --offline --lib --quiet -- --test-threads=1 --show-output
```
<!-- end run -->

## stress.sh

<!-- begin stress -->
```bash
set -eu
for i in {1..100}; do
 cargo test --offline --locked --lib --quiet -- --test-threads=8 > stress.log 2>&1 || { cat stress.log; exit 1; }
 grep -q '8 passed; 0 failed' stress.log
done
echo '100/100 x 8 passed'
```
<!-- end stress -->

## lab.rs

<!-- begin lab -->
```rust
use std::{
    collections::{BTreeMap, BTreeSet, VecDeque},
    future::Future,
    pin::Pin,
    sync::{
        Arc, Mutex,
        atomic::{AtomicBool, AtomicUsize, Ordering},
    },
    time::Duration,
};
use tokio::sync::{Semaphore, oneshot};
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum ErrorCode {
    InternalError,
    DiskMemoryDiverged,
    RevisionConflict,
    Cancelled,
    PreflightFailed,
    CoreUnavailable,
    RequestIdConflict,
    UnsupportedCapability,
}
use ErrorCode::*;
type R<T = ()> = Result<T, ErrorCode>;
#[derive(Clone, Copy, PartialEq, Debug, Default)]
enum Case {
    #[default]
    Clean,
    Prepare,
    Disk,
    Stale,
    Missing,
    Repeat,
    Finish,
    Panic,
    Safety,
    BeforeSend,
    StopPrep,
    Block,
    Gap,
    Abort,
    Timeout,
}
use Case::*;
#[derive(Default, Debug)]
struct Trace {
    order: Vec<Option<(u64, u64)>>,
    owners: Vec<u64>,
    released: Vec<u64>,
    observed: Vec<(u64, Option<u64>)>,
    events: usize,
    votes: usize,
    commands: usize,
    rejected: usize,
    maps: usize,
    writes: Vec<u64>,
    errors: Vec<ErrorCode>,
    baseline: usize,
}
struct Lab {
    trace: Mutex<Trace>,
    entered: Semaphore,
    go: Semaphore,
    open: AtomicBool,
    requests: AtomicUsize,
    peak: AtomicUsize,
}
impl Lab {
    fn new() -> Arc<Self> {
        Arc::new(Self {
            trace: Default::default(),
            entered: Semaphore::new(0),
            go: Semaphore::new(0),
            open: AtomicBool::new(false),
            requests: 0.into(),
            peak: 0.into(),
        })
    }
    async fn pause(&self) {
        self.entered.add_permits(1);
        self.go.acquire().await.unwrap().forget()
    }
    async fn reached(&self) {
        self.entered.acquire().await.unwrap().forget()
    }
    fn trace(&self) -> std::sync::MutexGuard<'_, Trace> {
        self.trace.lock().unwrap()
    }
}
mod s {
    use super::*;
    type NodeId = u64;
    type GroupId = u64;
    type LowestHysteresis = ();
    type VersionStamp = (u64, u64, u64);
    include!("rounds.rs");
    #[derive(Default)]
    pub struct Scheduler {
        rounds: AutomaticRounds,
        dirty: BTreeSet<u64>,
        stamp: VersionStamp,
    }
    pub struct Ticket {
        r: ProbeRound,
        lease: u64,
        host: u64,
        batch: u64,
        issued: Option<Vec<u64>>,
        lab: Arc<Lab>,
    }
    #[derive(Clone, Copy, PartialEq, Eq)]
    pub struct Tag(VersionStamp, u64, u64, u64, Option<u64>, u64);
    pub struct Packet(Tag, Vec<u64>);
    impl Packet {
        pub fn unpack(self) -> (Tag, Vec<u64>) {
            (self.0, self.1)
        }
    }
    enum Cause {
        Changed,
        Storage,
    }
    impl From<Cause> for ErrorCode {
        fn from(x: Cause) -> Self {
            match x {
                Cause::Changed => RevisionConflict,
                Cause::Storage => DiskMemoryDiverged,
            }
        }
    }
    impl Scheduler {
        pub fn retry(&mut self, l: &Lab, fail: bool) -> R {
            while let Some(&g) = self.dirty.first() {
                l.trace().writes.push(g);
                if g == 2 && fail {
                    return Err(PreflightFailed);
                }
                self.dirty.remove(&g);
            }
            Ok(())
        }
        pub fn begin(
            &mut self,
            lease: u64,
            host: u64,
            manual: Option<Vec<u64>>,
            lab: Arc<Lab>,
        ) -> R<Ticket> {
            self.retry(&lab, false)?;
            let automatic = if manual.is_none() {
                self.rounds.number = self.rounds.number.checked_add(1).ok_or(InternalError)?;
                self.rounds.started_at = Some(Duration::from_secs(self.rounds.number));
                Some(RoundEvidence {
                    number: self.rounds.number,
                    medians: BTreeMap::new(),
                })
            } else {
                None
            };
            let pending = manual
                .unwrap_or_else(|| vec![1, 2, 3])
                .into_iter()
                .collect::<BTreeSet<_>>();
            if pending.is_empty() {
                return Err(InternalError);
            }
            Ok(Ticket {
                r: ProbeRound {
                    stamp: self.stamp,
                    generation: self.rounds.generation,
                    pending,
                    automatic,
                },
                lease,
                host,
                batch: 0,
                issued: None,
                lab,
            })
        }
        fn check(&self, t: &Ticket) -> R {
            if t.r.stamp != self.stamp || t.r.generation != self.rounds.generation {
                return Err(Cause::Changed.into());
            }
            Ok(())
        }
        pub fn prepare(&self, t: &mut Ticket) -> R<Option<Packet>> {
            self.check(t)?;
            if t.issued.is_some() {
                return Err(InternalError);
            }
            if t.r.pending.is_empty() {
                return Ok(None);
            }
            let nodes = t.r.pending.iter().take(2).copied().collect::<Vec<_>>();
            t.batch = t.batch.checked_add(1).ok_or(InternalError)?;
            t.issued = Some(nodes.clone());
            t.lab.trace().maps += 1;
            Ok(Some(Packet(t.tag(), nodes)))
        }
        pub fn commit(
            &mut self,
            t: &mut Ticket,
            tag: Tag,
            rows: Vec<(u64, Option<u64>)>,
            case: Case,
        ) -> R<bool> {
            if case == Stale {
                self.stamp.0 += 1
            }
            self.check(t)?;
            if tag != t.tag() {
                t.lab.trace().rejected += 1;
                return Err(RevisionConflict);
            }
            if case == Disk {
                return Err(Cause::Storage.into());
            }
            let allowed = t.issued.take().ok_or(RevisionConflict)?;
            let mut n = 0;
            let mut err = None;
            for (id, rtt) in rows {
                if !allowed.contains(&id) || !t.r.pending.remove(&id) {
                    t.lab.trace().rejected += 1;
                    continue;
                }
                n += 1;
                t.lab.trace().observed.push((id, rtt));
                if let (Some(a), Some(ms)) = (&mut t.r.automatic, rtt) {
                    a.medians.insert(id, Duration::from_millis(ms));
                }
                if id == 1 && rtt.is_none() {
                    self.dirty.extend([1, 2]);
                    err = self.retry(&t.lab, case == Safety).err()
                }
            }
            if let Some(e) = err {
                return Err(e);
            }
            Ok(n == allowed.len())
        }
        fn finish_round(&mut self, r: &ProbeRound, l: &Lab) -> R {
            if !r.pending.is_empty() {
                return Err(InternalError);
            }
            if r.automatic.is_some() {
                l.trace().votes += 1
            }
            Ok(())
        }
        pub fn finish(&mut self, t: &Ticket) -> R {
            self.check(t)?;
            self.finish_round(&t.r, &t.lab)
        }
        pub fn abort(&mut self, t: Ticket) {
            if t.r.automatic.is_some() {
                self.rounds.candidates.clear()
            }
        }
    }
    impl Ticket {
        fn tag(&self) -> Tag {
            Tag(
                self.r.stamp,
                self.r.generation,
                self.host,
                self.lease,
                self.r.automatic.as_ref().map(|a| a.number),
                self.batch,
            )
        }
    }
    #[derive(Default)]
    pub struct Window(VecDeque<Option<u64>>);
    impl Window {
        pub fn record(&mut self, x: R<Option<u64>>) {
            if let Ok(v) = x {
                if self.0.len() == 30 {
                    self.0.pop_front();
                }
                self.0.push_back(v)
            }
        }
        pub fn read(&self) -> (usize, Option<f64>, Option<f64>) {
            let n = self.0.len();
            let v = self.0.iter().flatten().copied().collect::<Vec<_>>();
            (
                n,
                (n > 0).then(|| v.len() as f64 / n as f64),
                (v.len() > 1).then(|| {
                    v.windows(2)
                        .map(|p| p[0].abs_diff(p[1]) as f64)
                        .sum::<f64>()
                        / (v.len() - 1) as f64
                }),
            )
        }
    }
}
mod h {
    use super::*;
    include!("tracker.rs");
    pub trait SystemProxyBackend: Send + Sync + 'static {}
    pub trait ConfirmationBackend: Send + Sync + 'static {}
    impl SystemProxyBackend for () {}
    impl ConfirmationBackend for () {}
    pub struct PreparedProbeBatch {
        tag: s::Tag,
        nodes: Vec<u64>,
        case: Case,
        l: Arc<Lab>,
        local: BlockingTracker,
    }
    pub struct CompletedProbeBatch {
        tag: s::Tag,
        rows: Vec<(u64, Option<u64>)>,
        error: Option<ErrorCode>,
    }
    impl PreparedProbeBatch {
        pub async fn run(self, global: &BlockingTracker) -> CompletedProbeBatch {
            let mut jobs = vec![];
            let mut error = None;
            for id in self.nodes {
                let _global = global.inner.gate.lock().unwrap();
                let _local = self.local.inner.gate.lock().unwrap();
                if global.is_cancelled() || self.local.is_cancelled() {
                    error = Some(Cancelled);
                    break;
                }
                self.local.inner.active.fetch_add(1, Ordering::AcqRel);
                let p = BlockingPermit {
                    inner: self.local.inner.clone(),
                };
                let l = self.l.clone();
                let case = self.case;
                jobs.push(global.spawn_blocking(move || {
                    let _hold = p;
                    l.requests.fetch_add(1, Ordering::SeqCst);
                    if case == Block && id == 1 {
                        l.entered.add_permits(1);
                        let start = std::time::Instant::now();
                        while !l.open.load(Ordering::Acquire) {
                            assert!(start.elapsed() < Duration::from_secs(5));
                            std::thread::yield_now()
                        }
                    }
                    if case == Panic && id == 2 {
                        panic!("injected")
                    }
                    if matches!(case, Missing | Abort) && id == 2 {
                        return None;
                    }
                    let fail = matches!(case, Missing | Safety | Timeout | Abort) && id == 1;
                    Some((id, (!fail).then_some(10 * id)))
                }));
                self.l
                    .peak
                    .fetch_max(self.local.active_count(), Ordering::SeqCst);
            }
            let mut rows = vec![];
            for j in jobs {
                match j.await {
                    Ok(Some(x)) => rows.push(x),
                    Ok(None) => (),
                    Err(_) => error = Some(InternalError),
                }
            }
            if self.case == Repeat {
                rows.push((1, Some(999)))
            }
            CompletedProbeBatch {
                tag: self.tag,
                rows,
                error,
            }
        }
    }
    struct Active {
        id: u64,
        t: s::Ticket,
        tracker: BlockingTracker,
        baseline: Option<usize>,
    }
    pub struct HeadlessHost<B, K> {
        _b: B,
        _k: K,
        s: s::Scheduler,
        a: Option<Active>,
        seq: u64,
        case: Case,
        l: Arc<Lab>,
    }
    impl<B: SystemProxyBackend, K: ConfirmationBackend> HeadlessHost<B, K> {
        pub fn new(b: B, k: K, case: Case, l: Arc<Lab>) -> Self {
            Self {
                _b: b,
                _k: k,
                s: Default::default(),
                a: None,
                seq: 0,
                case,
                l,
            }
        }
        fn active(&mut self, id: u64) -> R<&mut Active> {
            self.a
                .as_mut()
                .filter(|a| a.id == id)
                .ok_or(RevisionConflict)
        }
        pub async fn begin_probe_round(
            &mut self,
            n: Option<Vec<u64>>,
            tracker: BlockingTracker,
        ) -> R<Option<u64>> {
            if self.a.is_some() {
                return Err(CoreUnavailable);
            }
            self.seq = self.seq.checked_add(1).ok_or(InternalError)?;
            let id = self.seq;
            let t = self.s.begin(id, 1, n, self.l.clone())?;
            let base = self.l.trace().observed.len();
            self.a = Some(Active {
                id,
                t,
                tracker,
                baseline: Some(base),
            });
            self.l.trace().owners.push(id);
            Ok(Some(id))
        }
        pub async fn prepare_next_batch(&mut self, id: u64) -> R<Option<PreparedProbeBatch>> {
            self.active(id)?;
            if id == 1 && self.case == Prepare {
                return Err(InternalError);
            }
            if id == 1 && self.case == StopPrep {
                self.l.pause().await
            }
            let a = self.a.as_mut().unwrap();
            if a.tracker.is_cancelled() {
                return Err(Cancelled);
            }
            let Some(p) = self.s.prepare(&mut a.t)? else {
                return Ok(None);
            };
            let (tag, nodes) = p.unpack();
            Ok(Some(PreparedProbeBatch {
                tag,
                nodes,
                local: a.tracker.clone(),
                case: if id == 1 { self.case } else { Clean },
                l: self.l.clone(),
            }))
        }
        pub async fn commit_batch(&mut self, id: u64, b: CompletedProbeBatch) -> R<bool> {
            self.active(id)?;
            let full = self.s.commit(
                &mut self.a.as_mut().unwrap().t,
                b.tag,
                b.rows,
                if id == 1 { self.case } else { Clean },
            )?;
            if let Some(e) = b.error {
                return Err(e);
            }
            Ok(full)
        }
        fn log_probe(&mut self, base: usize) {
            let mut x = self.l.trace();
            x.events += x.observed.len() - base;
            x.baseline += 1
        }
        fn take(&mut self, id: u64) -> R<Active> {
            let a = self.active(id)?;
            if !a.tracker.is_cancelled() || a.tracker.active_count() != 0 {
                return Err(CoreUnavailable);
            }
            let mut a = self.a.take().unwrap();
            let base = a.baseline.take().unwrap();
            self.log_probe(base);
            self.l.trace().released.push(id);
            Ok(a)
        }
        pub async fn finish_probe_round(&mut self, id: u64) -> R {
            let a = self.active(id)?;
            if !a.tracker.is_cancelled() || a.tracker.active_count() != 0 {
                return Err(CoreUnavailable);
            }
            if id == 1 && self.case == Finish {
                return Err(PreflightFailed);
            }
            self.s.finish(&self.a.as_ref().unwrap().t)?;
            self.take(id)?;
            Ok(())
        }
        pub async fn abort_probe_round(&mut self, id: u64) -> R {
            let a = self.take(id)?;
            self.s.abort(a.t);
            if id == 1 && self.case == Abort {
                return Err(PreflightFailed);
            }
            Ok(())
        }
        pub fn finish_probe_command(&mut self) -> R {
            self.l.trace().commands += 1;
            Ok(())
        }
        pub fn retry(&mut self) -> R {
            self.s.retry(&self.l, false)
        }
    }
    // Direct callers keep only a submission handle. No second scheduler or host lock.
    type Submit = Arc<
        dyn Fn(Option<(u64, u64)>, u64) -> Pin<Box<dyn Future<Output = R> + Send>> + Send + Sync,
    >;
    pub struct Direct(pub Submit);
    impl Direct {
        pub async fn probe_tick(&mut self) -> R {
            (self.0)(None, 0).await
        }
        pub async fn probe_start(&mut self, req: (u64, u64), digest: u64) -> R {
            (self.0)(Some(req), digest).await
        }
        pub async fn runtime_restart_core(&mut self, req: (u64, u64)) -> R {
            (self.0)(Some(req), 9).await
        }
    }
}
mod d {
    use super::*;
    use h::{
        BlockingTracker, CompletedProbeBatch, ConfirmationBackend, HeadlessHost,
        PreparedProbeBatch, SystemProxyBackend,
    };
    include!("call.rs");
    trait HostBackend: Send {
        fn begin_probe_round(
            &mut self,
            n: Option<Vec<u64>>,
            _t: BlockingTracker,
        ) -> Call<'_, R<Option<u64>>> {
            Box::pin(async move {
                if n.is_some() {
                    Err(UnsupportedCapability)
                } else {
                    Ok(None)
                }
            })
        }
        fn prepare_next_batch(&mut self, _id: u64) -> Call<'_, R<Option<PreparedProbeBatch>>> {
            Box::pin(async { Err(UnsupportedCapability) })
        }
        fn commit_batch(&mut self, _id: u64, _b: CompletedProbeBatch) -> Call<'_, R<bool>> {
            Box::pin(async { Err(UnsupportedCapability) })
        }
        fn finish_probe_round(&mut self, _id: u64) -> Call<'_, R> {
            Box::pin(async { Err(UnsupportedCapability) })
        }
        fn abort_probe_round(&mut self, _id: u64) -> Call<'_, R> {
            Box::pin(async { Err(UnsupportedCapability) })
        }
        fn finish_probe_command(&mut self) -> R {
            Err(UnsupportedCapability)
        }
    }
    struct HostAdapter<B, K>(HeadlessHost<B, K>);
    impl<B: SystemProxyBackend, K: ConfirmationBackend> HostBackend for HostAdapter<B, K> {
        fn begin_probe_round(
            &mut self,
            n: Option<Vec<u64>>,
            t: BlockingTracker,
        ) -> Call<'_, R<Option<u64>>> {
            Box::pin(self.0.begin_probe_round(n, t))
        }
        fn prepare_next_batch(&mut self, id: u64) -> Call<'_, R<Option<PreparedProbeBatch>>> {
            Box::pin(self.0.prepare_next_batch(id))
        }
        fn commit_batch(&mut self, id: u64, b: CompletedProbeBatch) -> Call<'_, R<bool>> {
            Box::pin(self.0.commit_batch(id, b))
        }
        fn finish_probe_round(&mut self, id: u64) -> Call<'_, R> {
            Box::pin(self.0.finish_probe_round(id))
        }
        fn abort_probe_round(&mut self, id: u64) -> Call<'_, R> {
            Box::pin(self.0.abort_probe_round(id))
        }
        fn finish_probe_command(&mut self) -> R {
            self.0.finish_probe_command()
        }
    }
    type Key = Option<(u64, u64)>;
    struct Job {
        key: Key,
        digest: u64,
        local: BlockingTracker,
        gate: Mutex<bool>,
        clients: Mutex<Vec<oneshot::Sender<R>>>,
    }
    impl Job {
        fn cancel(&self) {
            *self.gate.lock().unwrap() = true;
            self.local.cancel()
        }
        fn check(&self) -> R {
            if *self.gate.lock().unwrap() {
                Err(Cancelled)
            } else {
                Ok(())
            }
        }
    }
    pub struct Wait {
        rx: Option<oneshot::Receiver<R>>,
        j: Arc<Job>,
    }
    impl Wait {
        pub async fn result(mut self) -> R {
            self.rx.as_mut().unwrap().await.unwrap()
        }
    }
    impl Drop for Wait {
        fn drop(&mut self) {
            self.rx.take();
            let w = self.j.clients.lock().unwrap();
            if !w.is_empty() && w.iter().all(|c| c.is_closed()) {
                self.j.cancel()
            }
        }
    }
    #[derive(Default)]
    struct Queue {
        running: Option<Arc<Job>>,
        pending: VecDeque<Arc<Job>>,
        cache: VecDeque<(Key, u64, R)>,
    }
    pub struct Gateway {
        q: Mutex<Queue>,
        host: tokio::sync::Mutex<Box<dyn HostBackend>>,
        pub global: BlockingTracker,
        l: Arc<Lab>,
        case: Case,
    }
    impl Gateway {
        pub fn new(case: Case, l: Arc<Lab>) -> Arc<Self> {
            Arc::new(Self {
                host: tokio::sync::Mutex::new(Box::new(HostAdapter(HeadlessHost::new(
                    (),
                    (),
                    case,
                    l.clone(),
                )))),
                q: Default::default(),
                global: Default::default(),
                l,
                case,
            })
        }
        pub fn direct(self: &Arc<Self>) -> h::Direct {
            let g = self.clone();
            h::Direct(Arc::new(move |key, d| {
                let g = g.clone();
                Box::pin(async move { g.submit(key, d)?.result().await })
            }))
        }
        pub fn manual(self: &Arc<Self>, session: u64, id: &str, digest: u64) -> R<Wait> {
            let n = u64::from_str_radix(&id.to_ascii_lowercase(), 16).map_err(|_| InternalError)?;
            self.submit(Some((session, n)), digest)
        }
        pub fn local(&self) -> BlockingTracker {
            self.q
                .lock()
                .unwrap()
                .running
                .as_ref()
                .unwrap()
                .local
                .clone()
        }
        pub fn stop(&self) {
            let q = self.q.lock().unwrap();
            if let Some(j) = &q.running {
                j.cancel()
            }
            self.global.cancel();
            for j in &q.pending {
                j.cancel()
            }
        }
        pub fn submit(self: &Arc<Self>, key: Key, digest: u64) -> R<Wait> {
            let mut q = self.q.lock().unwrap();
            if self.global.is_cancelled() {
                return Err(Cancelled);
            }
            let (tx, rx) = oneshot::channel();
            let rx = Some(rx);
            for j in q
                .pending
                .iter()
                .chain(q.running.iter().filter(|_| key.is_some()))
            {
                if j.key == key {
                    if digest != j.digest {
                        return Err(RequestIdConflict);
                    }
                    let mut w = j.clients.lock().unwrap();
                    w.retain(|c| !c.is_closed());
                    if w.len() >= 8 {
                        return Err(CoreUnavailable);
                    }
                    w.push(tx);
                    return Ok(Wait { rx, j: j.clone() });
                }
            }
            let j = Arc::new(Job {
                key,
                digest,
                local: Default::default(),
                gate: Mutex::new(false),
                clients: Mutex::new(vec![tx]),
            });
            if let Some((_, d, r)) = q.cache.iter().find(|x| x.0 == key) {
                if *d != digest {
                    return Err(RequestIdConflict);
                }
                let _ = j.clients.lock().unwrap().pop().unwrap().send(*r);
                return Ok(Wait { rx, j });
            }
            if q.pending.len() >= 3
                || key.is_some() && q.pending.iter().filter(|x| x.key.is_some()).count() >= 2
            {
                return Err(CoreUnavailable);
            }
            q.pending.push_back(j.clone());
            if q.running.is_none() {
                q.running = q.pending.pop_front();
                tokio::spawn(self.clone().worker());
            }
            Ok(Wait { rx, j })
        }
        async fn worker(self: Arc<Self>) {
            loop {
                let j = self.q.lock().unwrap().running.clone().unwrap();
                self.l.trace().order.push(j.key);
                let r = self.execute(&j).await;
                if let Err(e) = r {
                    self.l.trace().errors.push(e)
                }
                let mut q = self.q.lock().unwrap();
                if j.key.is_some() {
                    if q.cache.len() == 8 {
                        q.cache.pop_front();
                    }
                    q.cache.push_back((j.key, j.digest, r))
                }
                for c in j.clients.lock().unwrap().drain(..) {
                    let _ = c.send(r);
                }
                q.running = q.pending.pop_front();
                if q.running.is_none() {
                    break;
                }
            }
        }
        async fn execute(&self, j: &Job) -> R {
            j.check()?;
            let n = j.key.map(|_| vec![1, 2, 3]);
            let Some(id) = self
                .host
                .lock()
                .await
                .begin_probe_round(n, j.local.clone())
                .await?
            else {
                return if j.key.is_some() {
                    Err(UnsupportedCapability)
                } else {
                    Ok(())
                };
            };
            if id == 2 && self.case == Block {
                self.l.pause().await
            }
            let mut r = self.batches(j, id).await;
            j.local.cancel();
            j.local.wait_idle().await;
            let mut h = self.host.lock().await;
            if r.is_ok() {
                let mut gate = j.gate.lock().unwrap();
                if *gate {
                    r = Err(Cancelled)
                }
                *gate = true;
            }
            if r.is_ok() {
                r = h.finish_probe_round(id).await
            }
            if r.is_err() {
                if let Err(e) = h.abort_probe_round(id).await {
                    self.l.trace().errors.push(e)
                }
            } else if j.key.is_some() {
                r = h.finish_probe_command()
            }
            r
        }
        async fn batches(&self, j: &Job, id: u64) -> R {
            loop {
                j.check()?;
                let b = self.host.lock().await.prepare_next_batch(id).await?;
                j.check()?;
                let Some(b) = b else { return Ok(()) };
                if self.case == BeforeSend && id == 1 {
                    self.l.pause().await
                }
                let b = b.run(&self.global).await;
                j.check()?;
                let full = self.host.lock().await.commit_batch(id, b).await?;
                j.check()?;
                if !full {
                    return Err(InternalError);
                }
                if id == 1 && self.case == Gap && self.l.trace().maps == 1 {
                    self.l.pause().await
                }
            }
        }
        pub async fn stale_abort(&self, id: u64) -> R {
            self.host.lock().await.abort_probe_round(id).await
        }
    }
}
use d::Gateway;
fn run(f: impl Future<Output = ()> + Send + 'static) {
    tokio::runtime::Builder::new_multi_thread()
        .worker_threads(2)
        .enable_time()
        .build()
        .unwrap()
        .block_on(async {
            tokio::time::timeout(Duration::from_secs(8), f)
                .await
                .unwrap()
        })
}
fn setup(c: Case) -> (Arc<Gateway>, Arc<Lab>) {
    let l = Lab::new();
    (Gateway::new(c, l.clone()), l)
}
fn key(n: u64) -> Option<(u64, u64)> {
    Some((4, n))
}
#[test]
fn error_paths() {
    run(async {
        for (case, expected, count) in [
            (Prepare, InternalError, 0),
            (Disk, DiskMemoryDiverged, 0),
            (Stale, RevisionConflict, 0),
            (Missing, InternalError, 1),
            (Panic, InternalError, 1),
            (Finish, PreflightFailed, 3),
            (Abort, InternalError, 1),
            (Safety, PreflightFailed, 2),
        ] {
            let (g, l) = setup(case);
            let r = g.submit(None, 0).unwrap().result().await;
            assert_eq!(r, Err(expected));
            {
                let x = l.trace();
                assert_eq!(
                    (x.events, x.observed.len(), x.votes, x.commands),
                    (count, count, 0, 0)
                );
                assert_eq!(x.released, [1]);
                assert_eq!(x.baseline, 1);
                if matches!(case, Missing | Abort) {
                    assert_eq!(x.maps, 1);
                    assert_eq!(x.writes, [1, 2]);
                    assert_eq!(x.observed, [(1, None)]);
                    assert_eq!(l.requests.load(Ordering::Acquire), 2)
                }
                println!(
                    "{case:?} {r:?} events={} maps={} writes={:?} errors={:?}",
                    x.events, x.maps, x.writes, x.errors
                );
                if case == Abort {
                    assert_eq!(x.errors, [PreflightFailed, InternalError])
                }
            }
            assert_eq!(g.submit(key(1), 1).unwrap().result().await, Ok(()));
            assert_eq!(l.trace().commands, 1);
            assert_eq!(l.trace().released, [1, 2]);
        }
    })
}
#[test]
fn lease_barrier() {
    run(async {
        let (g, l) = setup(Block);
        let a = g.submit(None, 0).unwrap();
        l.reached().await;
        let local = g.local();
        let start = std::time::Instant::now();
        drop(a);
        let b = g.submit(key(2), 22).unwrap();
        assert!(local.is_cancelled() && local.active_count() >= 1 && g.global.active_count() >= 1);
        assert_eq!(g.stale_abort(1).await, Err(CoreUnavailable));
        assert_eq!(l.trace().owners, [1]);
        assert!(l.trace().released.is_empty());
        l.open.store(true, Ordering::Release);
        l.reached().await;
        println!(
            "A cancel to B admission {:?}, local={} global={}",
            start.elapsed(),
            local.active_count(),
            g.global.active_count()
        );
        assert_eq!((local.active_count(), g.global.active_count()), (0, 0));
        assert_eq!(l.trace().errors, [Cancelled]);
        assert_eq!(g.stale_abort(1).await, Err(RevisionConflict));
        let c = g.submit(key(3), 33).unwrap();
        assert_eq!(l.trace().released, [1]);
        assert_eq!(l.trace().owners, [1, 2]);
        l.go.add_permits(1);
        b.result().await.unwrap();
        c.result().await.unwrap();
        assert_eq!(l.trace().released, [1, 2, 3]);
        assert_eq!(l.trace().votes, 0);
    })
}
#[test]
fn stop_and_drop() {
    run(async {
        for (case, stop, n) in [
            (BeforeSend, true, 0),
            (StopPrep, true, 0),
            (StopPrep, false, 0),
            (Gap, false, 2),
            (Gap, true, 2),
            (Block, true, 2),
        ] {
            let (g, l) = setup(case);
            let a = g.submit(None, 0).unwrap();
            l.reached().await;
            let local = g.local();
            let b = g.submit(key(1), 5).unwrap();
            if case == Block {
                while l.requests.load(Ordering::Acquire) < 2 {
                    tokio::task::yield_now().await
                }
            }
            if stop {
                g.stop()
            } else {
                drop(a);
                assert!(local.is_cancelled());
                l.go.add_permits(1);
                b.result().await.unwrap();
                assert_eq!(l.trace().errors, [Cancelled]);
                assert_eq!(l.requests.load(Ordering::Acquire), n + 3);
                assert_eq!(l.trace().released, [1, 2]);
                continue;
            }
            assert_eq!(l.trace().owners, [1]);
            assert!(l.trace().released.is_empty());
            assert!(matches!(g.submit(key(2), 0), Err(Cancelled)));
            if case == Block {
                assert!(local.active_count() > 0 && g.global.active_count() > 0);
                l.open.store(true, Ordering::Release)
            } else {
                assert_eq!(local.active_count(), 0);
                l.go.add_permits(1)
            }
            assert_eq!(a.result().await, Err(Cancelled));
            assert_eq!(b.result().await, Err(Cancelled));
            assert_eq!(l.requests.load(Ordering::Acquire), n);
            assert_eq!(l.trace().released, [1]);
            assert_eq!(l.trace().votes, 0);
            assert_eq!(l.trace().commands, 0);
            assert_eq!((local.active_count(), g.global.active_count()), (0, 0));
            println!("stop {case:?} sent={n} events={}", l.trace().events);
        }
    })
}
#[test]
fn fifo() {
    run(async {
        let (g, l) = setup(Gap);
        let a = g.submit(key(1), 100).unwrap();
        l.reached().await;
        assert_eq!(g.local().active_count(), 0);
        assert!(l.trace().released.is_empty());
        let same = g.submit(key(1), 100).unwrap();
        drop(a);
        assert!(matches!(g.submit(key(1), 101), Err(RequestIdConflict)));
        let m = g.submit(Some((5, 1)), 100).unwrap();
        let auto = g.submit(None, 0).unwrap();
        let auto2 = g.submit(None, 0).unwrap();
        let last = g.submit(key(2), 101).unwrap();
        assert!(matches!(g.submit(key(3), 3), Err(CoreUnavailable)));
        assert_eq!(l.trace().owners, [1]);
        l.go.add_permits(1);
        for w in [same, m, auto, auto2, last] {
            w.result().await.unwrap()
        }
        g.submit(key(1), 100).unwrap().result().await.unwrap();
        assert!(matches!(g.submit(key(1), 101), Err(RequestIdConflict)));
        let x = l.trace();
        assert_eq!(x.owners, [1, 2, 3, 4]);
        assert_eq!(x.order, [key(1), Some((5, 1)), None, key(2)]);
        println!(
            "FIFO {:?} commands={} votes={}",
            x.order, x.commands, x.votes
        );
        assert_eq!((x.commands, x.votes, x.maps), (3, 1, 8));
        assert_eq!(l.requests.load(Ordering::Acquire), 12);
    })
}
#[test]
fn receipts() {
    run(async {
        for c in [Repeat, Timeout] {
            let (g, l) = setup(c);
            g.submit(None, 0).unwrap().result().await.unwrap();
            let x = l.trace();
            assert_eq!(
                x.observed,
                [
                    (1, if c == Timeout { None } else { Some(10) }),
                    (2, Some(20)),
                    (3, Some(30))
                ]
            );
            assert_eq!(x.votes, 1);
            assert_eq!(x.rejected, if c == Repeat { 2 } else { 0 });
            assert_eq!(x.maps, 2);
            assert_eq!(l.requests.load(Ordering::Acquire), 3);
        }
        let l = Lab::new();
        let mut h = h::HeadlessHost::new((), (), Safety, l.clone());
        let global = h::BlockingTracker::default();

        let a = h::BlockingTracker::default();
        let id = h.begin_probe_round(None, a.clone()).await.unwrap().unwrap();
        let b = h.prepare_next_batch(id).await.unwrap().unwrap();
        assert!(matches!(h.prepare_next_batch(id).await, Err(InternalError)));
        let done = b.run(&global).await;
        assert_eq!(h.commit_batch(id, done).await, Err(PreflightFailed));
        a.cancel();
        h.abort_probe_round(id).await.unwrap();
        let n = l.requests.load(Ordering::Acquire);
        h.retry().unwrap();
        h.retry().unwrap();
        assert_eq!(l.trace().writes, [1, 2, 2]);
        assert_eq!(l.requests.load(Ordering::Acquire), n);
        let global = h::BlockingTracker::default();
        let t = h::BlockingTracker::default();
        let old = h.begin_probe_round(None, t.clone()).await.unwrap().unwrap();
        let late = h
            .prepare_next_batch(old)
            .await
            .unwrap()
            .unwrap()
            .run(&global)
            .await;
        t.cancel();
        h.abort_probe_round(old).await.unwrap();
        let t = h::BlockingTracker::default();
        let new = h.begin_probe_round(None, t.clone()).await.unwrap().unwrap();
        let fresh = h.prepare_next_batch(new).await.unwrap().unwrap();
        assert_eq!(h.commit_batch(new, late).await, Err(RevisionConflict));
        assert!(h.commit_batch(new, fresh.run(&global).await).await.unwrap());
        t.cancel();
        h.abort_probe_round(new).await.unwrap();
        assert_eq!(l.trace().rejected, 1);
    })
}
#[test]
fn window() {
    let mut w = s::Window::default();
    w.record(Err(Cancelled));
    assert_eq!(w.read(), (0, None, None));
    for v in [
        Ok(Some(10)),
        Ok(None),
        Err(Cancelled),
        Ok(Some(40)),
        Ok(Some(25)),
    ] {
        w.record(v)
    }
    assert_eq!(w.read(), (4, Some(0.75), Some(22.5)));
    let mut w = s::Window::default();
    for n in 1..=30 {
        w.record(Ok(Some(n)))
    }
    let before = w.read();
    w.record(Err(Cancelled));
    assert_eq!(w.read(), before);
    w.record(Ok(Some(31)));
    assert_eq!(w.read(), (30, Some(1.), Some(1.)));
    let mut w = s::Window::default();
    w.record(Ok(None));
    assert_eq!(w.read(), (1, Some(0.), None));
    for n in 1..30 {
        w.record(Ok(Some(n)))
    }
    let before = w.read();
    w.record(Err(Cancelled));
    assert_eq!(w.read(), before);
    w.record(Ok(Some(30)));
    assert_eq!(w.read(), (30, Some(1.), Some(1.)))
}
#[test]
fn direct_and_manual() {
    run(async {
        let (g, l) = setup(Gap);
        let mut h = g.direct();
        let task = tokio::spawn(async move { h.probe_start((7, 10), 42).await });
        l.reached().await;
        let b = g.manual(7, "A", 42).unwrap();
        assert!(matches!(g.manual(7, "a", 43), Err(RequestIdConflict)));
        l.go.add_permits(1);
        task.await.unwrap().unwrap();
        b.result().await.unwrap();
        let mut h = g.direct();
        h.probe_tick().await.unwrap();
        h.runtime_restart_core((7, 11)).await.unwrap();
        assert_eq!(l.trace().owners, [1, 2, 3]);
        assert_eq!(l.trace().votes, 1);
        for case in [Missing, Prepare, Finish] {
            for path in 0..3 {
                let (g, l) = setup(case);
                let mut h = g.direct();
                let e = match path {
                    0 => h.probe_tick().await,
                    1 => h.probe_start((1, 1), 1).await,
                    _ => h.runtime_restart_core((1, 1)).await,
                };
                assert_eq!(
                    e,
                    Err(if case == Finish {
                        PreflightFailed
                    } else {
                        InternalError
                    })
                );
                assert_eq!(l.trace().commands, 0);
                assert_eq!(l.trace().votes, 0);
                assert_eq!(l.trace().released, [1])
            }
        }
    })
}
#[test]
fn detached_wrapper() {
    run(async {
        let l = Lab::new();
        let mut h = h::HeadlessHost::new((), (), Block, l.clone());
        let a = h::BlockingTracker::default();
        let g = h::BlockingTracker::default();
        let id = h
            .begin_probe_round(Some(vec![1]), a.clone())
            .await
            .unwrap()
            .unwrap();
        let b = h.prepare_next_batch(id).await.unwrap().unwrap();
        let gc = g.clone();
        let wrapper = tokio::spawn(async move { b.run(&gc).await });
        l.reached().await;
        wrapper.abort();
        assert!(matches!(wrapper.await,Err(e) if e.is_cancelled()));
        a.cancel();
        assert_eq!((a.active_count(), g.active_count()), (1, 1));
        assert_eq!(h.abort_probe_round(id).await, Err(CoreUnavailable));
        assert_eq!(
            h.begin_probe_round(None, Default::default()).await,
            Err(CoreUnavailable)
        );
        let ac = a.clone();
        let waiter = tokio::spawn(async move { ac.wait_idle().await });
        tokio::task::yield_now().await;
        assert!(!waiter.is_finished());
        l.open.store(true, Ordering::Release);
        waiter.await.unwrap();
        g.wait_idle().await;
        assert_eq!((a.active_count(), g.active_count()), (0, 0));
        h.abort_probe_round(id).await.unwrap();
        let b = h::BlockingTracker::default();
        assert_eq!(h.begin_probe_round(None, b.clone()).await, Ok(Some(2)));
        assert_eq!(h.abort_probe_round(id).await, Err(RevisionConflict));
        b.cancel();
        h.abort_probe_round(2).await.unwrap();
        assert_eq!(l.trace().released, [1, 2]);
        println!("wrapper aborted live=(1,1) drained=(0,0) released=[1,2]");
    })
}
```
<!-- end lab -->
