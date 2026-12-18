---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# PC-09-fix2 首段 · 取消反例和锁序验证

## 输入与边界

- 产品 Gitee agent/codex/pc09-fix2 为 a0223c2abb96343f7ddc429b41e8670a30babe9d，唯一父版 e73dc5a0f3f88e43b1fd29a2527a7f146848d1e1。建树时 Gitee main d352ca2、GitHub main 48ed4d0，两端未见 fix2。只向产品 origin 推本卡分支，ls-remote 一致。未变更 fix1、main 或其他卡。
- [原附件 569d211](2026-12-17-PC09-fix2第五版后B8隔离实测-hzh-mac-b.md)保持原样。[G 2745c2c](2026-12-18-G复审08十一轮与09接口分段签署-hzh-mac-b.md) 三例按原文追加。隔离验证在 macOS arm64、Rust 1.100.0、Tokio 1.54.1 运行。下方增量仅用于临时测试模型，不含产品补丁。
- Wait 持有队列引用。Drop 在队列锁内关闭接收端，再取 clients 检查最后等待者，按 Arc 身份从 pending 移除。入队、匹配、容量、出队与完成缓存共用队列锁。锁序为 queue → clients → 取消门，运行中任务仍持租约至排空。abandoned_has_no_cache 另验旧排队号撤掉后用不同摘要重新提交。
- 模型对应 D/gateway.rs 555–563、899 和 H/host.rs 4912–4944。原通用 dispatch 持锁等 H，若 H 再等需同一把锁的监督者，try_lock 失败。隔离 dispatch 在同一宿主锁内检查鉴权和版本，模拟重启后保留回复，释放锁再排队，监督者在 begin、prepare、commit、finish 前复核版本。回执前再次取锁核验。批间失代返回 RevisionConflict，无成功回执。正常重启仅返回原回复一次，不额外调用 finish_probe_command，直接手动仅完成一次。鉴权布尔量、版本计数、重启和回复对象均为替身。未接线真实 D/H、未执行真实停启或验证跨进程幂等。
- S 调度器实测使用 DummyCore 与 TickClock，手动请求以 H 分配的单调租约号关联。ProbeTicket 由 H 保管，ProbeDispatch 按值拆为回执、已核槽位的路由和超时。H 需传当前宿主代次，保留首个终态，排空后消费票；commit 返回 false 必须 abort。调度器保留弱引用防重入。Panic 是隔离用例的受控异常。

## 复跑

在有对应 Git 对象及离线缓存的空白临时目录设置 BASE 指向产品库，NOTE 指向原附件，REVIEW 指向 G 复审，THIS 指向本文件。四个变量均为绝对路径。执行下列 Bash 脚本。对照输入 SHA-256 为 b0ec3b4c0594c82b92a0068501b714bc7d77d01feb3482a41fdeaf612c32b916，修后为 c0fd7f00a27f226964467d1709ce28a49219138793fe99d6c246a11a049c83ee。

```bash
set -eu
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
for part in run.sh lab.rs; do
  awk -v k="${part%.*}" '$0=="<!-- begin " k " -->"{on=1;next} $0=="<!-- end " k " -->"{on=0} on && !/^```/' "$NOTE" > "$part"
done
test "$(shasum -a 256 lab.rs | cut -d' ' -f1)" = a4451cebc348fcaa7b64c914c63bfbd3ab5afc40874f7f796b618c42c6992ca8
bash run.sh
sed -n '/^### G 追加反例/,$p' "$REVIEW" | sed -n '/^```rust$/,/^```$/p' | sed '1d;$d' >> lab.rs
rc=0
cargo test --offline --locked --lib g_ -- --nocapture --test-threads=1 > red.log 2>&1 || rc=$?
test "$rc" = 101 && grep -q '1 passed; 2 failed' red.log || exit 1
cp lab.rs red.rs
sed -n '/^```diff$/,/^```$/p' "$THIS" | sed '1d;$d' > delta
patch -s lab.rs < delta
shasum -a 256 red.rs lab.rs
cargo test --offline --locked --lib -- --show-output --test-threads=1
set -eu
for i in {1..100}; do
 cargo test --offline --locked --lib --quiet -- --test-threads=8 > stress.log 2>&1 || { cat stress.log; exit 1; }
 grep -q '13 passed; 0 failed' stress.log
done
echo '100/100 x 13 passed'
```

## 隔离增量

```diff
--- red.rs
+++ lab.rs
@@ -593,0 +594 @@
+        post: Option<(usize, bool)>,
@@ -613,0 +615 @@
+        q: Arc<Mutex<Queue>>,
@@ -623,0 +626,2 @@
+            // Linearize receiver closure with merge, admission and dequeue.
+            let mut q = self.q.lock().unwrap();
@@ -627 +631,2 @@
-                self.j.cancel()
+                self.j.cancel();
+                q.pending.retain(|p| !Arc::ptr_eq(p, &self.j));
@@ -638 +643 @@
-        q: Mutex<Queue>,
+        q: Arc<Mutex<Queue>>,
@@ -639,0 +645,2 @@
+        revision: AtomicUsize,
+        replies: AtomicUsize,
@@ -653,0 +661,2 @@
+                revision: 1.into(),
+                replies: 0.into(),
@@ -665,0 +675,44 @@
+
+        // The very same mutex is taken by execute/batches and generic dispatch.
+        pub async fn dispatch(
+            self: &Arc<Self>,
+            auth: bool,
+            version: usize,
+            restart: bool,
+            id: u64,
+        ) -> R<usize> {
+            let reply = {
+                let _state = self.host.lock().await;
+                if !auth {
+                    return Err(UnsupportedCapability);
+                }
+                if self.revision.load(Ordering::Acquire) != version {
+                    return Err(RevisionConflict);
+                }
+                // H returns owned post-start work and the original reply, never a D future.
+                if restart {
+                    self.revision.fetch_add(1, Ordering::AcqRel);
+                }
+                (self.revision.load(Ordering::Acquire), id)
+            };
+            self.enqueue(Some((7, reply.1)), reply.1, Some((reply.0, restart)))?
+                .result()
+                .await?;
+            let _state = self.host.lock().await;
+            if self.revision.load(Ordering::Acquire) != reply.0 {
+                return Err(RevisionConflict);
+            }
+            self.replies.fetch_add(1, Ordering::AcqRel);
+            Ok(reply.0)
+        }
+        pub async fn invalidate(&self) {
+            let _state = self.host.lock().await;
+            self.revision.fetch_add(1, Ordering::AcqRel);
+        }
+        pub fn replies(&self) -> usize {
+            self.replies.load(Ordering::Acquire)
+        }
+        pub async fn inversion(&self) -> bool {
+            let _state = self.host.lock().await;
+            self.host.try_lock().is_err()
+        }
@@ -690,0 +744,8 @@
+            self.enqueue(key, digest, None)
+        }
+        fn enqueue(
+            self: &Arc<Self>,
+            key: Key,
+            digest: u64,
+            post: Option<(usize, bool)>,
+        ) -> R<Wait> {
@@ -703 +764 @@
-                    if digest != j.digest {
+                    if digest != j.digest || post != j.post {
@@ -712 +773,5 @@
-                    return Ok(Wait { rx, j: j.clone() });
+                    return Ok(Wait {
+                        q: self.q.clone(),
+                        rx,
+                        j: j.clone(),
+                    });
@@ -715,0 +781 @@
+                post,
@@ -727 +793,5 @@
-                return Ok(Wait { rx, j });
+                return Ok(Wait {
+                    q: self.q.clone(),
+                    rx,
+                    j,
+                });
@@ -739 +809,5 @@
-            Ok(Wait { rx, j })
+            Ok(Wait {
+                q: self.q.clone(),
+                rx,
+                j,
+            })
@@ -762,0 +837,7 @@
+            }
+        }
+        fn fence(&self, j: &Job) -> R {
+            if j.post
+                .is_some_and(|(v, _)| v != self.revision.load(Ordering::Acquire))
+            {
+                return Err(RevisionConflict);
@@ -763,0 +845 @@
+            Ok(())
@@ -768,7 +850,5 @@
-            let Some(id) = self
-                .host
-                .lock()
-                .await
-                .begin_probe_round(n, j.local.clone())
-                .await?
-            else {
+            let Some(id) = ({
+                let mut state = self.host.lock().await;
+                self.fence(j)?;
+                state.begin_probe_round(n, j.local.clone()).await?
+            }) else {
@@ -796 +876,4 @@
-                r = h.finish_probe_round(id).await
+                r = self.fence(j);
+                if r.is_ok() {
+                    r = h.finish_probe_round(id).await
+                }
@@ -802 +885 @@
-            } else if j.key.is_some() {
+            } else if j.key.is_some() && !matches!(j.post, Some((_, true))) {
@@ -810 +893,5 @@
-                let b = self.host.lock().await.prepare_next_batch(id).await?;
+                let b = {
+                    let mut state = self.host.lock().await;
+                    self.fence(j)?;
+                    state.prepare_next_batch(id).await?
+                };
@@ -818 +905,5 @@
-                let full = self.host.lock().await.commit_batch(id, b).await?;
+                let full = {
+                    let mut state = self.host.lock().await;
+                    self.fence(j)?;
+                    state.commit_batch(id, b).await?
+                };
@@ -1252,0 +1344,15 @@
+}
+#[test]
+fn abandoned_has_no_cache() {
+    run(async {
+        let (g, l) = setup(Gap);
+        let a = g.submit(key(1), 5).unwrap();
+        l.reached().await;
+        drop(g.submit(key(2), 4).unwrap());
+        let b = g.submit(key(3), 3).unwrap();
+        l.go.add_permits(1);
+        a.result().await.unwrap();
+        b.result().await.unwrap();
+        g.submit(key(2), 42).unwrap().result().await.unwrap();
+        assert_eq!(l.trace().order, [key(1), key(3), key(2)]);
+    })
@@ -1253,0 +1360,34 @@
+#[test]
+fn dispatch_lock_order() {
+    run(async {
+        for restart in [true, false] {
+            let (g, l) = setup(Gap);
+            assert!(g.inversion().await);
+            assert_eq!(
+                g.dispatch(false, 1, restart, 1).await,
+                Err(UnsupportedCapability)
+            );
+            assert_eq!(g.dispatch(true, 0, restart, 1).await, Err(RevisionConflict));
+            assert!(l.trace().owners.is_empty());
+            let h = g.clone();
+            let call = tokio::spawn(async move { h.dispatch(true, 1, restart, 7).await });
+            l.reached().await;
+            assert_eq!(g.replies(), 0);
+            g.invalidate().await;
+            l.go.add_permits(1);
+            assert_eq!(call.await.unwrap(), Err(RevisionConflict));
+            assert_eq!(l.trace().commands, 0);
+            assert_eq!(l.trace().votes, 0);
+            assert_eq!(g.replies(), 0);
+            let (g, l) = setup(Clean);
+            let out = g.dispatch(true, 1, restart, 8).await;
+            assert_eq!(out, Ok(1 + usize::from(restart)));
+            assert_eq!(g.replies(), 1);
+            assert_eq!(l.trace().commands, usize::from(!restart));
+            assert_eq!(l.trace().owners, [1]);
+            println!(
+                "restart={restart} nested lock blocked, released -> {out:?}, stale rejected, replies=1"
+            );
+        }
+    })
+}
```

## 对照原始输出（退出 101）

```text
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.00s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 3 tests
test g_cancelled_automatic_replacement ... last auto waiter dropped, next auto Err(Cancelled), owners=[1] votes=0

thread 'g_cancelled_automatic_replacement' (6098859) panicked at lab.rs:1216:9:
assertion `left == right` failed
  left: Err(Cancelled)
 right: Ok(())
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
FAILED
test g_cancelled_waiting_capacity ... two abandoned manual requests, fresh id Err(CoreUnavailable)

thread 'g_cancelled_waiting_capacity' (6098864) panicked at lab.rs:1236:9:
assertion `left == right` failed
  left: Err(CoreUnavailable)
 right: Ok(())
FAILED
test g_close_one_waiter ... ok

failures:

failures:
    g_cancelled_automatic_replacement
    g_cancelled_waiting_capacity

test result: FAILED. 1 passed; 2 failed; 0 ignored; 0 measured; 8 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

## 修后原始输出（退出 0，略本机编译路径行）

```text
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.44s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 13 tests
test abandoned_has_no_cache ... ok
test detached_wrapper ... ok
test direct_and_manual ... ok
test dispatch_lock_order ... ok
test error_paths ... ok
test fifo ... ok
test g_cancelled_automatic_replacement ... ok
test g_cancelled_waiting_capacity ... ok
test g_close_one_waiter ... ok
test lease_barrier ... ok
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

thread 'tokio-rt-worker' (6118165) panicked at lab.rs:348:25:
injected
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
Panic Err(InternalError) events=1 maps=1 writes=[] errors=[InternalError]
Finish Err(PreflightFailed) events=3 maps=2 writes=[] errors=[PreflightFailed]
Abort Err(InternalError) events=1 maps=1 writes=[1, 2] errors=[PreflightFailed, InternalError]
Safety Err(PreflightFailed) events=2 maps=1 writes=[1, 2] errors=[PreflightFailed]

---- fifo stdout ----
FIFO [Some((4, 1)), Some((5, 1)), None, Some((4, 2))] commands=3 votes=1

---- g_cancelled_automatic_replacement stdout ----
last auto waiter dropped, next auto Ok(()), owners=[1, 2] votes=1

---- g_cancelled_waiting_capacity stdout ----
two abandoned manual requests, fresh id Ok(())

---- lease_barrier stdout ----
A cancel to B admission 35.542µs, local=0 global=0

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
    g_cancelled_automatic_replacement
    g_cancelled_waiting_capacity
    g_close_one_waiter
    lease_barrier
    receipts
    stop_and_drop
    window

test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

100/100 x 13 passed
```

## 产品门禁

冻结库测 55/55。以下命令在独立工作树执行，除最后一项外均退出 0。暂存区和父版至 HEAD 区间均未发现泄密。统一门禁在前端预检退出 1，本轮禁止安装依赖。未执行生产 2/17/33、组合树、Windows 与核准真核联验。

```bash
cargo fmt -p engine-scheduler -- --check
cargo test --locked --offline -p engine-scheduler --lib
cargo test --locked --offline -p engine-scheduler --lib leased_ -- --nocapture --test-threads=1
cargo clippy --locked --offline -p engine-scheduler --all-targets -- -D warnings
git diff --cached --check
gitleaks git --staged --redact --no-banner
gitleaks git --redact --no-banner --log-opts='e73dc5a..HEAD'
sh tools/check-all
```

```text
ok. 63 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.42s
running 7 tests
test scheduler::tests::leased_cancellation_never_inserts_or_evicts_a_terminal ... ok
test scheduler::tests::leased_complete_rounds_freeze_across_batches_and_manual_requests ... nodes=2 width=1 winners=[1, 2, 2]
nodes=17 width=16 winners=[1, 17, 17]
nodes=33 width=16 winners=[1, 33, 33]
nodes=33 width=3 winners=[1, 33, 33]
ok
test scheduler::tests::leased_mapping_fences_apply_restart_and_wrong_slot ... ok
test scheduler::tests::leased_missing_poison_and_replay_cannot_complete_or_replace ... ok
test scheduler::tests::leased_partial_safety_retry_has_no_remap_or_reprobe ... safety targets=1,3,3 retry new probes=0 new mappings=0
ok
test scheduler::tests::leased_version_and_host_generation_are_distinct_from_disk_divergence ... ok
test scheduler::tests::leased_vote_uses_five_success_median_and_breaks_on_abort ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 56 filtered out; finished in 0.00s

缺少本工作树的前端依赖：node_modules/.bin/pnpm。先取得授权再执行 corepack pnpm install --frozen-lockfile --offline。若缺少 Node.js，也须先取得工具准备授权。
```
