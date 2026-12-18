---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 自动项换代隔离复验

送 G 独立终审。依据 [3d25ab6 第 09 节及五例](2026-12-18-G签署09调度器与08核验边界-hzh-mac-b.md)。仅在本机会话临时区复验。产品 Gitee fix2 5b4d674，main d352ca2，GitHub main 48ed4d0，未见 GitHub fix2。未建产品工作树、未重跑调度器、未改依赖或产品。B8、排队取消与调度器首段沿用签署。H/D 尚待准入。

## 退队与释放

旧模型先按空请求号和签名合并，再为新任务读取版本。上一代仍有等待者的排队自动项因此接收新代请求。显式失代和已获准重启现在都在宿主锁内取得队列锁，推进代次并在释放队列锁前移除旧代 pending Tick。每个旧等待端独立收到 RevisionConflict。入队、同代合并、容量判断和出队都持同一队列锁，不能看到更新代次但未退旧项的中间状态。

只处理排队自动项。保留手动顺序、签名冲突和完成缓存，不改旧自动项的 live。显式失代撤销运行项派发权，监督者继续持票，锁外等待真实许可归零后按号释放。重启只更新当前获准重启任务的 live，沿用原 start 回复。模型代次是计数替身，不能据此推断产品重启会增加配置修订。

## 实测

macOS arm64，Rust/Cargo 1.100.0，离线锁定 Tokio 1.54.1 和 pin-project-lite 0.2.17。G 五例修前 3 过 2 败，退出 101。修后 5/5，退出 0。原 23 项及五例串行 28/28，复用同一二进制八线程 100/100 轮，每轮 28 过 0 败 0 忽略，退出 0。另一个隔离副本追加两项屏障测试，2/2，退出 0，不计入 28 项。下方保留断言和运行输出，略本机编译路径行。Panic 是既有故障注入。

- 显式失代先退旧项，运行中的真实阻塞闭包仍持两份许可。新队列满时第四个等待项被拒。排空后顺序为手动 2、自动、手动 3。
- 排队重启获得执行权后，在租约 2 释放前两个旧等待者均已收到冲突。两个新等待者只执行一轮。重放返回原回复 2，异命令同号仍冲突。

```text
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.82s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 5 tests
test g3_auto_fresh_generation ... running=Err(RevisionConflict) old=Err(RevisionConflict) fresh=Err(RevisionConflict) owners=[1] votes=0 sent=2

thread 'g3_auto_fresh_generation' (6557699) panicked at lab.rs:1640:9:
assertion `left == right` failed
  left: Err(RevisionConflict)
 right: Ok(())
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
FAILED
test g3_auto_no_old_control ... running=Err(RevisionConflict) fresh=Ok(()) same=Ok(()) owners=[1, 2] votes=1 sent=5
ok
test g3_direct_after_change ... direct=(Err(RevisionConflict), Err(RevisionConflict), Err(RevisionConflict)) votes=0

thread 'g3_direct_after_change' (6557709) panicked at lab.rs:1718:9:
assertion `left == right` failed
  left: (Err(RevisionConflict), Err(RevisionConflict), Err(RevisionConflict))
 right: (Err(RevisionConflict), Err(RevisionConflict), Ok(()))
FAILED
test g3_queued_restart_revoked ... cancelled queued restart, next=Ok(1) owners=[1, 2]
ok
test g3_restart_before_send_stale ... before send=Err(RevisionConflict) sent=0 replies=0
ok

failures:

failures:
    g3_auto_fresh_generation
    g3_direct_after_change

test result: FAILED. 3 passed; 2 failed; 0 ignored; 0 measured; 23 filtered out; finished in 0.01s

error: test failed, to rerun pass `--lib`

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 5 tests
test g3_auto_fresh_generation ... running=Err(RevisionConflict) old=Err(RevisionConflict) fresh=Ok(()) owners=[1, 2] votes=1 sent=5
ok
test g3_auto_no_old_control ... running=Err(RevisionConflict) fresh=Ok(()) same=Ok(()) owners=[1, 2] votes=1 sent=5
ok
test g3_direct_after_change ... direct=(Err(RevisionConflict), Err(RevisionConflict), Ok(())) votes=1
ok
test g3_queued_restart_revoked ... cancelled queued restart, next=Ok(1) owners=[1, 2]
ok
test g3_restart_before_send_stale ... before send=Err(RevisionConflict) sent=0 replies=0
ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 23 filtered out; finished in 0.00s


    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.01s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 28 tests
test abandoned_has_no_cache ... ok
test detached_wrapper ... ok
test direct_and_manual ... ok
test dispatch_lock_order ... ok
test error_paths ... ok
test fifo ... ok
test g2_direct_manual_stale ... ok
test g2_direct_restart_clean ... ok
test g2_direct_restart_stale ... ok
test g2_restart_completed_conflict ... ok
test g2_restart_completed_same_input ... ok
test g2_restart_if_full ... ok
test g2_restart_inflight_conflict ... ok
test g3_auto_fresh_generation ... ok
test g3_auto_no_old_control ... ok
test g3_direct_after_change ... ok
test g3_queued_restart_revoked ... ok
test g3_restart_before_send_stale ... ok
test g_cancelled_automatic_replacement ... ok
test g_cancelled_waiting_capacity ... ok
test g_close_one_waiter ... ok
test lease_barrier ... ok
test positive_direct_fences ... ok
test positive_direct_preserves_reply ... ok
test positive_inflight_restart_and_replay ... ok
test receipts ... ok
test stop_and_drop ... ok
test window ... ok

successes:

---- detached_wrapper stdout ----
wrapper aborted live=(1,1) drained=(0,0) released=[1,2]

---- dispatch_lock_order stdout ----
restart=true nested lock blocked, released -> Ok(2), stale rejected, replies=1
restart=false nested lock blocked, released -> Ok(1), stale rejected, replies=1

---- error_paths stdout ----
Prepare Err(InternalError) events=0 maps=0 writes=[] errors=[InternalError]
Disk Err(DiskMemoryDiverged) events=0 maps=1 writes=[] errors=[DiskMemoryDiverged]
Stale Err(RevisionConflict) events=0 maps=1 writes=[] errors=[RevisionConflict]
Missing Err(InternalError) events=1 maps=1 writes=[1, 2] errors=[InternalError]

thread 'tokio-rt-worker' (6558352) panicked at lab.rs:360:25:
injected
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
Panic Err(InternalError) events=1 maps=1 writes=[] errors=[InternalError]
Finish Err(PreflightFailed) events=3 maps=2 writes=[] errors=[PreflightFailed]
Abort Err(InternalError) events=1 maps=1 writes=[1, 2] errors=[PreflightFailed, InternalError]
Safety Err(PreflightFailed) events=2 maps=1 writes=[1, 2] errors=[PreflightFailed]

---- fifo stdout ----
FIFO [Some((4, 1)), Some((5, 1)), None, Some((4, 2))] commands=3 votes=1

---- g2_direct_manual_stale stdout ----
direct manual stale=Err(RevisionConflict) commands=0 probes=2

---- g2_direct_restart_clean stdout ----
direct restart clean commands=0 replies=1

---- g2_direct_restart_stale stdout ----
direct restart stale=Err(RevisionConflict) commands=0 probes=2 released=[1]

---- g2_restart_completed_conflict stdout ----
other command same id=Err(RequestIdConflict) replies=1 owners=[1]

---- g2_restart_completed_same_input stdout ----
replay first=Ok(2) second=Ok(2) replies=1 owners=[1]

---- g2_restart_if_full stdout ----
full=Err(CoreUnavailable) next_at_1=Ok(1)

---- g2_restart_inflight_conflict stdout ----
conflict=Err(RequestIdConflict) first=Ok(2) replies=1 owners=[1]

---- g3_auto_fresh_generation stdout ----
running=Err(RevisionConflict) old=Err(RevisionConflict) fresh=Ok(()) owners=[1, 2] votes=1 sent=5

---- g3_auto_no_old_control stdout ----
running=Err(RevisionConflict) fresh=Ok(()) same=Ok(()) owners=[1, 2] votes=1 sent=5

---- g3_direct_after_change stdout ----
direct=(Err(RevisionConflict), Err(RevisionConflict), Ok(())) votes=1

---- g3_queued_restart_revoked stdout ----
cancelled queued restart, next=Ok(1) owners=[1, 2]

---- g3_restart_before_send_stale stdout ----
before send=Err(RevisionConflict) sent=0 replies=0

---- g_cancelled_automatic_replacement stdout ----
last auto waiter dropped, next auto Ok(()), owners=[1, 2] votes=1

---- g_cancelled_waiting_capacity stdout ----
two abandoned manual requests, fresh id Ok(())

---- lease_barrier stdout ----
A cancel to B admission 20.417µs, local=0 global=0

---- positive_direct_fences stdout ----
Tick stale, probes=2, drained, released=[1], replies=0
Probe stale, probes=2, drained, released=[1], replies=0
Restart stale, probes=2, drained, released=[1], replies=0

---- positive_direct_preserves_reply stdout ----
restart original=Ok(2), replay unchanged, another session manual once

---- positive_inflight_restart_and_replay stdout ----
same inflight + completed after invalidate = 2/2/2, owners=[1], replies=1

---- stop_and_drop stdout ----
stop BeforeSend sent=0 events=0
stop StopPrep sent=0 events=0
stop Gap sent=2 events=2
stop Block sent=2 events=0


successes:
    abandoned_has_no_cache
    detached_wrapper
    direct_and_manual
    dispatch_lock_order
    error_paths
    fifo
    g2_direct_manual_stale
    g2_direct_restart_clean
    g2_direct_restart_stale
    g2_restart_completed_conflict
    g2_restart_completed_same_input
    g2_restart_if_full
    g2_restart_inflight_conflict
    g3_auto_fresh_generation
    g3_auto_no_old_control
    g3_direct_after_change
    g3_queued_restart_revoked
    g3_restart_before_send_stale
    g_cancelled_automatic_replacement
    g_cancelled_waiting_capacity
    g_close_one_waiter
    lease_barrier
    positive_direct_fences
    positive_direct_preserves_reply
    positive_inflight_restart_and_replay
    receipts
    stop_and_drop
    window

test result: ok. 28 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

4cc2064dcbb3ac435455084e1605b4487aa25543bcd6252c294b550ab081ede0  lab.rs
0ba8ac75d447e422b23972410e19324756d3664cd752141e497088cbe84a6dd5  target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d
100/100 x 28 passed (threads=8)

    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.52s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 2 tests
test edge_live_permit_and_full_queue ... invalidate: running permits retained, drained=(0,0), FIFO=[1,2,tick,3], votes=1
ok
test edge_restart_retires_only_old_ticks ... restart: old x2 conflict before release #2, fresh x2 merged, replay=2, votes=1, sent=9
ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 28 filtered out; finished in 0.00s
```

## 从 9d8e1cc 复跑

用已配置离线工具链的 Bash 在空白会话临时目录设置绝对路径变量。BASE 指向产品库，只读冻结对象。RECEIPT 为本文件，G 为本轮 G 签署件，PROMPT 为上轮本机《03-PC-09-fix2-首段返修与重启准入复验.md》。沿用 [9d8e1cc 复跑说明](2026-12-18-PC09-fix2首段返修与重启准入复验-hzh-mac-b.md) 的 NOTE、REVIEW、THIS，分别指向 569d211、2745c2c、38f5f3a 三份 notes，NEW 指向 9d8e1cc 详证。脚本仅提取其中模型还原段。输入摘要依次为旧模型、G 五例、追加后输入和临时锁。修后模型摘要见上方二进制校验记录。

```text
8e88c031c5dd9fa26d92ceae627ad4dc05797b6bb14eea404e6def0c9825207d  base.rs
804b68e406b3b5fb1173692bde37b87348fca4cb6daa205d5e3d9a9fc771a928  g3.rs
41df53a8a5032ae6eb674b7e6edb294cd417bee6abb17c3e177841d67e24d3d0  input
c36dfc01535f44a9463c33cebecbd24a877eef0ddb8f9a976ebd0ca3d7d3d253  Cargo.lock
```

```bash
set -eu
mkdir lab
python3 - "$PROMPT" <<'PY'
from pathlib import Path
import re,sys,hashlib
b=re.findall(r'```rust\n(.*?)```',Path(sys.argv[1]).read_text(),re.S)[1]
assert hashlib.sha256(b.encode()).hexdigest()=="6d4e4d1889fb9f857451ca5736a6e71486504c17f9daaebf61aadb925ae782da"
Path("g1.rs").write_text(b)
PY
cd lab
sed -n '/^cd \.\.\/lab$/,/^cargo metadata --offline/p' "$NEW" | sed '1d' > restore.sh
bash restore.sh
cp lab.rs base.rs
sed -n '/^```rust$/,/^```$/p' "$G" |sed '1d;$d' > g3.rs
test "$(shasum -a 256 g3.rs|cut -d' ' -f1)" = 804b68e406b3b5fb1173692bde37b87348fca4cb6daa205d5e3d9a9fc771a928
cat g3.rs >>lab.rs
cp lab.rs input
shasum -a 256 base.rs g3.rs input Cargo.lock
rc=0
cargo test --locked --offline --lib g3_ -- --nocapture --test-threads=1 > red 2>&1 || rc=$?
test "$rc" = 101
grep -q '3 passed; 2 failed' red
sed -n '/^```diff$/,/^```$/p' "$RECEIPT" |sed '1d;$d' > delta
patch -s lab.rs < delta
test "$(shasum -a 256 lab.rs |cut -d' ' -f1)" = 4cc2064dcbb3ac435455084e1605b4487aa25543bcd6252c294b550ab081ede0
set -eu
cargo test --locked --offline --lib g3_ -- --nocapture --test-threads=1 > g3.log 2>&1
cargo test --locked --offline --lib -- --show-output --test-threads=1 > full.log 2>&1
bin=$(sed -n 's/^ *Running unittests lab.rs (\(.*\))$/\1/p' full.log)
test -x "$bin"
grep -Fq "($bin)" g3.log
grep -q '5 passed; 0 failed' g3.log
grep -q '28 passed; 0 failed' full.log
shasum -a 256 lab.rs "$bin"
for i in {1..100}; do
 "$bin" --test-threads=8 > "parallel-$i.log" 2>&1
 grep -q '28 passed; 0 failed; 0 ignored' "parallel-$i.log"
done
echo '100/100 x 28 passed (threads=8)'
mkdir ../extra
cp Cargo.toml Cargo.lock lab.rs tracker.rs rounds.rs call.rs ../extra/
cd ../extra
sed -n '/^```rust$/,/^```$/p' "$RECEIPT" |sed '1d;$d' >> lab.rs
cargo test --locked --offline --lib edge_ -- --nocapture --test-threads=1
```

## 最小模型增量

```diff
--- input
+++ lab.rs
@@ -733 +733 @@
-            let q = self.q.lock().unwrap();
+            let mut q = self.q.lock().unwrap();
@@ -737 +737 @@
-            self.revision.fetch_add(1, Ordering::AcqRel);
+            self.advance_generation(&mut q);
@@ -738,0 +739,16 @@
+
+        // Both generation writers hold the queue lock through retirement.
+        // Admission, coalescing and dequeue thus see only current pending ticks.
+        fn advance_generation(&self, q: &mut Queue) -> usize {
+            let next = self.revision.fetch_add(1, Ordering::AcqRel) + 1;
+            q.pending.retain(|job| {
+                if job.signature.cmd != Cmd::Tick || job.live.load(Ordering::Acquire) == next {
+                    return true;
+                }
+                for waiter in job.clients.lock().unwrap().drain(..) {
+                    let _ = waiter.send(Err(RevisionConflict));
+                }
+                false
+            });
+            next
+        }
@@ -887,0 +904 @@
+                    let mut q = self.q.lock().unwrap();
@@ -895 +912 @@
-                        let started = self.revision.fetch_add(1, Ordering::AcqRel) + 1;
+                        let started = self.advance_generation(&mut q);
```

## 仅追加到独立副本的两项对照

```rust
#[test]
fn edge_restart_retires_only_old_ticks() {
    run(async {
        let (g,l)=setup(Block);
        let first=g.submit(key(1),5).unwrap();
        l.reached().await;
        let mut restart=Box::pin(g.dispatch(true,1,true,7));
        std::future::poll_fn(|cx| {
            assert!(restart.as_mut().poll(cx).is_pending());
            std::task::Poll::Ready(())
        }).await;
        let old=g.submit(None,0).unwrap();
        let other=g.submit(None,0).unwrap();
        l.open.store(true,Ordering::Release);
        first.result().await.unwrap();
        l.reached().await;
        assert_eq!(old.result().await,Err(RevisionConflict));
        assert_eq!(other.result().await,Err(RevisionConflict));
        let fresh=g.submit(None,0).unwrap();
        let same=g.submit(None,0).unwrap();
        assert_eq!(l.trace().released,[1]);
        assert_eq!(l.trace().owners,[1,2]);
        l.go.add_permits(1);
        assert_eq!(restart.await,Ok(2));
        fresh.result().await.unwrap();
        same.result().await.unwrap();
        assert_eq!(g.dispatch(true,1,true,7).await,Ok(2));
        assert_eq!(g.dispatch(true,1,false,7).await,Err(RequestIdConflict));
        let t=l.trace();
        assert_eq!(t.order,[key(1),Some((7,7)),None]);
        assert_eq!(t.released,[1,2,3]);
        assert_eq!((t.votes,t.commands,g.replies(),l.requests.load(Ordering::Acquire)),(1,1,2,9));
        println!("restart: old x2 conflict before release #2, fresh x2 merged, replay=2, votes=1, sent=9");
    })
}
#[test]
fn edge_live_permit_and_full_queue() {
    run(async {
        let (g,l)=setup(Block);
        let a=g.submit(key(1),5).unwrap();
        l.reached().await;
        let local=g.local();
        let old=g.submit(None,0).unwrap();
        g.invalidate().await;
        assert_eq!(old.result().await,Err(RevisionConflict));
        let b=g.submit(key(2),2).unwrap();
        let fresh=g.submit(None,0).unwrap();
        let c=g.submit(key(3),3).unwrap();
        assert!(matches!(g.submit(key(4),4),Err(CoreUnavailable)));
        assert!(matches!(g.submit(key(2),22),Err(RequestIdConflict)));
        assert!(local.active_count()>0 && g.global.active_count()>0);
        assert!(l.trace().released.is_empty());
        assert_eq!(l.trace().owners,[1]);
        l.open.store(true,Ordering::Release);
        assert_eq!(a.result().await,Err(RevisionConflict));
        l.reached().await;
        assert_eq!((local.active_count(),g.global.active_count()),(0,0));
        assert_eq!(l.trace().released,[1]);
        l.go.add_permits(1);
        for w in [b,fresh,c]{w.result().await.unwrap()}
        let t=l.trace();
        assert_eq!(t.order,[key(1),key(2),None,key(3)]);
        assert_eq!(t.released,[1,2,3,4]);
        assert_eq!(t.votes,1);
        println!("invalidate: running permits retained, drained=(0,0), FIFO=[1,2,tick,3], votes=1");
    })
}
```
