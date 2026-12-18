---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 03 · PC-09-fix2 首段返修与重启准入复验

## 产品差异与实测

- Gitee agent/codex/pc09-fix2 5b4d674d3c987286e2adfc93c97aec2822034458，唯一父版 a0223c2abb96343f7ddc429b41e8670a30babe9d，树 6b79d70fdee6c8f6f3b42c6737df4a7e063ba55c。ls-remote 一致。仅 crates/engine-scheduler/src/scheduler.rs +193/−19，含四项内联回归。fix1、主干和 H/D 未写。
- 按 [G b147e2c](2026-12-18-G复审08原生通过与09首段退修-hzh-mac-b.md) 的三项 P1 返修。恢复成功后以实际返回版本核重放与安全重试，分配轮号前先收错。轮中沿用两层代次和票校验。仅在可证实版本不同的情况下用 Stale 覆盖核心操作错误。失联且无已知换代时保留原始错误，成功但无可用实例时拒收。失败写不补投票。内联用例覆盖同版磁盘分歧、确认未知、成功恢复换代、保留有效观测、未确认安全动作重试，沿用安全重试零新映射与零新探测断言。
- macOS arm64，Rust/Cargo 1.100.0。下列原样命令除末项外退出 0。库测原 63 加新增 4 共 67/67，gitleaks 实扫一个提交，无泄漏。统一门禁在前端预检退出 1，本轮未装依赖。

```bash
cargo fmt -p engine-scheduler -- --check
cargo test --locked --offline -p engine-scheduler --lib -- --show-output
cargo clippy --locked --offline -p engine-scheduler --all-targets --all-features -- -D warnings
git diff --check a0223c2 HEAD
gitleaks git --no-banner --redact --log-opts='a0223c2..HEAD'
sh tools/check-all
```

```text
safety targets=1,3,3 retry new probes=0 new mappings=0
nodes=2 width=1 winners=[1, 2, 2]
nodes=17 width=16 winners=[1, 17, 17]
nodes=33 width=16 winners=[1, 33, 33]
nodes=33 width=3 winners=[1, 33, 33]
test result: ok. 67 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.42s
缺少本工作树的前端依赖：node_modules/.bin/pnpm。先取得授权再执行 corepack pnpm install --frozen-lockfile --offline。若缺少 Node.js，也须先取得工具准备授权。
```

## 隔离增量与判据

- G 原始 6 例与 7 例仅用于隔离副本。轮首重试 1→2、恢复重放 2→3 均报 RevisionConflict。prepare 和 commit 原始验证失败保持 PreflightFailed。finish 丢失实例仍报 CoreUnavailable。窗口对照不变。
- Direct 三入口和通用 dispatch 共享队列与监督者。外部鉴权先行，可信 Direct 使用注入的提交句柄。队列锁内按会话、规范化请求号匹配，签名包含命令、请求版本及数值载荷摘要。先比在途与完成态，冲突和重放都不执行副作用。新项验证版本和容量后入队。只有取得执行权的监督者可持宿主锁复核并模拟重启。等待者不持锁。原 start 回复随单次完成结果缓存，重启不调用 finish_probe_command。失代撤销派发权，仍由监督者排空按号清理。
- 仅验证锁序、命令身份、准入、失代、回执和计数。布尔鉴权、已解析的会话及请求号、载荷摘要、版本计数、模拟回复和事件均为替身。版本自增仅在模型表示重启。未实测生产停启、请求序列化、缓存时效、操作归属、事件传输或实际 H/D 接线。未执行真核、Windows、生产 2/17/33 或组合树联验。
- G 的两组用例各另跑五轮，隔离模型原 13、G 7、补充 3 共 23 项另做八线程 100 轮。以下为第五轮及串行模型原始输出，Panic 为故意注入。均退出 0。

```text
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.05s
     Running unittests src/lib.rs (target/debug/build/engine-scheduler/50cd227f461557d5/out/engine_scheduler-50cd227f461557d5)

running 6 tests
test scheduler::tests::g2_commit_failed_verification ... commit verification stamp_none=true code="preflight_failed"
ok
test scheduler::tests::g2_finish_instance_gone ... finish unavailable stamp_none=true code="core_unavailable"
ok
test scheduler::tests::g2_prepare_failed_verification ... prepare verification stamp_none=true code="preflight_failed"
ok
test scheduler::tests::g2_recovery_map_changed_epoch ... entry replay map epoch 2->3 code="revision_conflict"
ok
test scheduler::tests::g2_retry_changed_epoch ... entry retry epoch 1->2 code="revision_conflict"
ok
test scheduler::tests::g2_window ... window 4 rate, jitter, median=(0.75, 22.5, 25)
window 35 rate, jitter, median=(1.0, 1.0, 29)
ok

test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 67 filtered out; finished in 0.00s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.00s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 7 tests
test g2_direct_manual_stale ... direct manual stale=Err(RevisionConflict) commands=0 probes=2
ok
test g2_direct_restart_clean ... direct restart clean commands=0 replies=1
ok
test g2_direct_restart_stale ... direct restart stale=Err(RevisionConflict) commands=0 probes=2 released=[1]
ok
test g2_restart_completed_conflict ... other command same id=Err(RequestIdConflict) replies=1 owners=[1]
ok
test g2_restart_completed_same_input ... replay first=Ok(2) second=Ok(2) replies=1 owners=[1]
ok
test g2_restart_if_full ... full=Err(CoreUnavailable) next_at_1=Ok(1)
ok
test g2_restart_inflight_conflict ... conflict=Err(RequestIdConflict) first=Ok(2) replies=1 owners=[1]
ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 16 filtered out; finished in 0.00s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.01s
     Running unittests lab.rs (target/debug/build/b8lab/3ee01f2294f1f17d/out/b8lab-3ee01f2294f1f17d)

running 23 tests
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

thread 'tokio-rt-worker' (6238595) panicked at lab.rs:360:25:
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

---- g_cancelled_automatic_replacement stdout ----
last auto waiter dropped, next auto Ok(()), owners=[1, 2] votes=1

---- g_cancelled_waiting_capacity stdout ----
two abandoned manual requests, fresh id Ok(())

---- lease_barrier stdout ----
A cancel to B admission 25.791µs, local=0 global=0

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

test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

G scheduler 6/6 x5, model 7/7 x5
8 threads 23/23 x100
```

## 空目录复跑

用 Bash，在已配置离线工具链的独立空白临时目录设置以下变量为绝对路径。BASE 为本地产品库，PROMPT 为本机提示词《03-PC-09-fix2-首段返修与重启准入复验.md》，NEW 为本文件。NOTE 为[原件 569d211](2026-12-17-PC09-fix2第五版后B8隔离实测-hzh-mac-b.md)，REVIEW 为[G 2745c2c](2026-12-18-G复审08十一轮与09接口分段签署-hzh-mac-b.md)，THIS 为[前次详证 38f5f3a](2026-12-18-PC09-fix2调度器首段与取消复验-hzh-mac-b.md)。临时模型使用冻结锁副本裁剪到 Tokio 1.54.1 和 pin-project-lite 0.2.17；产品锁不改。追加 G 诊断的 scheduler.rs SHA-256 为 d846f1b2876851894f3b01dc5af1e89adc4d253265c6aa59ede2a81aac88ed59。

```bash
set -euo pipefail
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
mkdir product lab
git -C "$BASE" archive 5b4d674d3c987286e2adfc93c97aec2822034458 | tar -xf - -C product
python3 - "$PROMPT" <<'PY'
from pathlib import Path
import sys,re,hashlib
blocks=re.findall(r'```rust\n(.*?)```',Path(sys.argv[1]).read_text(),re.S)
assert len(blocks)==2
for i,b in enumerate(blocks):
 assert hashlib.sha256(b.encode()).hexdigest()==['27737fdfe4c3324d00be24386409cbdf78d91dcc41f58c25fcbefb13139a3858','6d4e4d1889fb9f857451ca5736a6e71486504c17f9daaebf61aadb925ae782da'][i]
 Path(f'g{i}.rs').write_text(b)
PY
cd product
python3 - <<'PY'
from pathlib import Path
p=Path('crates/engine-scheduler/src/scheduler.rs')
s=p.read_text()
i=s.index('    struct DummyCore {')+len('    struct DummyCore {')
s=s[:i]+"""
        lose_on_target: Option<CoreError>,
        lose_on_map: Option<CoreError>,"""+s[i:]
for method,field in [('set_target','lose_on_target'),('replace_probe_nodes','lose_on_map')]:
 i=s.index('{',s.index('async fn '+method+'(',s.index('impl ProxyCorePlugin for DummyCore')))+1
 s=s[:i]+'\n            if let Some(e)=self.'+field+'.take(){ self.instance_id.clear(); return Err(e); }'+s[i:]
p.write_text(s.rstrip()[:-1]+Path('../g0.rs').read_text()+'}\n')
PY
shasum -a 256 crates/engine-scheduler/src/scheduler.rs
cargo test --locked --offline -p engine-scheduler --lib g2_ -- --nocapture --test-threads=1
cd ../lab
set -eu
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
for part in run.sh lab.rs; do
  awk -v k="${part%.*}" '$0=="<!-- begin " k " -->"{on=1;next} $0=="<!-- end " k " -->"{on=0} on && !/^```/' "$NOTE" > "$part"
done
test "$(shasum -a 256 lab.rs | cut -d' ' -f1)" = a4451cebc348fcaa7b64c914c63bfbd3ab5afc40874f7f796b618c42c6992ca8
sed "/^cargo test/d" run.sh | bash
sed -n '/^### G 追加反例/,$p' "$REVIEW" | sed -n '/^```rust$/,/^```$/p' | sed '1d;$d' >> lab.rs
cp lab.rs red.rs
sed -n '/^```diff$/,/^```$/p' "$THIS" | sed '1d;$d' > delta
patch -s lab.rs < delta
shasum -a 256 red.rs lab.rs
test "$(shasum -a 256 lab.rs|cut -d' ' -f1)" = c0fd7f00a27f226964467d1709ce28a49219138793fe99d6c246a11a049c83ee
cat ../g1.rs >> lab.rs
sed -n '/^```diff$/,/^```$/p' "$NEW" | sed '1d;$d' > g2.patch
patch -s lab.rs < g2.patch
test "$(shasum -a 256 lab.rs|cut -d' ' -f1)" = 8e88c031c5dd9fa26d92ceae627ad4dc05797b6bb14eea404e6def0c9825207d
cargo metadata --offline --format-version 1 >/dev/null
cargo test --locked --offline --lib g2_ -- --nocapture --test-threads=1
cargo test --locked --offline --lib -- --show-output --test-threads=1
cd ..
set -eu
for i in {1..5}; do
 (cd product && cargo test --locked --offline -p engine-scheduler --lib g2_ -- --nocapture --test-threads=1) > "p$i" 2>&1
 grep -q '6 passed; 0 failed' "p$i"
 (cd lab && cargo test --locked --offline --lib g2_ -- --nocapture --test-threads=1) > "m$i" 2>&1
 grep -q '7 passed; 0 failed' "m$i"
done
echo 'G scheduler 6/6 x5, model 7/7 x5'
for i in {1..100}; do
 (cd lab && cargo test --locked --offline --lib --quiet -- --test-threads=8) > stress.log 2>&1 || { cat stress.log; exit 1; }
 grep -q '23 passed; 0 failed' stress.log
done
echo '8 threads 23/23 x100'
```

## 模型增量（仅隔离测试）

```diff
--- input
+++ lab.rs
@@ -298,0 +299,12 @@
+}
+#[derive(Clone, Copy, Debug, PartialEq, Eq)]
+enum Cmd {
+    Tick,
+    Probe,
+    Restart,
+}
+#[derive(Clone, Copy, Debug, PartialEq, Eq)]
+struct Signature {
+    cmd: Cmd,
+    expected: Option<usize>,
+    payload: u64,
@@ -515 +527,3 @@
-        dyn Fn(Option<(u64, u64)>, u64) -> Pin<Box<dyn Future<Output = R> + Send>> + Send + Sync,
+        dyn Fn(Option<(u64, u64)>, Cmd, u64) -> Pin<Box<dyn Future<Output = R<usize>> + Send>>
+            + Send
+            + Sync,
@@ -520 +534 @@
-            (self.0)(None, 0).await
+            (self.0)(None, Cmd::Tick, 0).await.map(drop)
@@ -523 +537 @@
-            (self.0)(Some(req), digest).await
+            (self.0)(Some(req), Cmd::Probe, digest).await.map(drop)
@@ -526 +540 @@
-            (self.0)(Some(req), 9).await
+            self.restart_reply(req).await.map(drop)
@@ -527,0 +542,3 @@
+        pub async fn restart_reply(&mut self, req: (u64, u64)) -> R<usize> {
+            (self.0)(Some(req), Cmd::Restart, 0).await
+        }
@@ -594 +611,2 @@
-        post: Option<(usize, bool)>,
+        signature: Signature,
+        live: AtomicUsize,
@@ -596 +613,0 @@
-        digest: u64,
@@ -599 +616 @@
-        clients: Mutex<Vec<oneshot::Sender<R>>>,
+        clients: Mutex<Vec<oneshot::Sender<R<usize>>>>,
@@ -616 +633 @@
-        rx: Option<oneshot::Receiver<R>>,
+        rx: Option<oneshot::Receiver<R<usize>>>,
@@ -620 +637,4 @@
-        pub async fn result(mut self) -> R {
+        pub async fn result(self) -> R {
+            self.reply().await.map(drop)
+        }
+        pub async fn reply(mut self) -> R<usize> {
@@ -640 +660 @@
-        cache: VecDeque<(Key, u64, R)>,
+        cache: VecDeque<(Key, Signature, R<usize>)>,
@@ -670 +690 @@
-            h::Direct(Arc::new(move |key, d| {
+            h::Direct(Arc::new(move |key, cmd, d| {
@@ -672 +692,12 @@
-                Box::pin(async move { g.submit(key, d)?.result().await })
+                Box::pin(async move {
+                    g.enqueue(
+                        key,
+                        Signature {
+                            cmd,
+                            expected: None,
+                            payload: d,
+                        },
+                    )?
+                    .reply()
+                    .await
+                })
@@ -684,20 +715,2 @@
-            let reply = {
-                let _state = self.host.lock().await;
-                if !auth {
-                    return Err(UnsupportedCapability);
-                }
-                if self.revision.load(Ordering::Acquire) != version {
-                    return Err(RevisionConflict);
-                }
-                // H returns owned post-start work and the original reply, never a D future.
-                if restart {
-                    self.revision.fetch_add(1, Ordering::AcqRel);
-                }
-                (self.revision.load(Ordering::Acquire), id)
-            };
-            self.enqueue(Some((7, reply.1)), reply.1, Some((reply.0, restart)))?
-                .result()
-                .await?;
-            let _state = self.host.lock().await;
-            if self.revision.load(Ordering::Acquire) != reply.0 {
-                return Err(RevisionConflict);
+            if !auth {
+                return Err(UnsupportedCapability);
@@ -705,2 +718,12 @@
-            self.replies.fetch_add(1, Ordering::AcqRel);
-            Ok(reply.0)
+            let cmd = if restart { Cmd::Restart } else { Cmd::Probe };
+            // Both commands carry an empty payload in this dispatch fixture.
+            self.enqueue(
+                Some((7, id)),
+                Signature {
+                    cmd,
+                    expected: Some(version),
+                    payload: 0,
+                },
+            )?
+            .reply()
+            .await
@@ -709,0 +733,4 @@
+            let q = self.q.lock().unwrap();
+            if let Some(j) = &q.running {
+                j.local.cancel()
+            }
@@ -744 +771,8 @@
-            self.enqueue(key, digest, None)
+            self.enqueue(
+                key,
+                Signature {
+                    cmd: if key.is_some() { Cmd::Probe } else { Cmd::Tick },
+                    expected: None,
+                    payload: digest,
+                },
+            )
@@ -746,6 +780 @@
-        fn enqueue(
-            self: &Arc<Self>,
-            key: Key,
-            digest: u64,
-            post: Option<(usize, bool)>,
-        ) -> R<Wait> {
+        fn enqueue(self: &Arc<Self>, key: Key, signature: Signature) -> R<Wait> {
@@ -764 +793 @@
-                    if digest != j.digest || post != j.post {
+                    if signature != j.signature {
@@ -781 +810 @@
-                post,
+                signature,
@@ -783 +812 @@
-                digest,
+                live: self.revision.load(Ordering::Acquire).into(),
@@ -789 +818 @@
-                if *d != digest {
+                if *d != signature {
@@ -798,0 +828,6 @@
+            if signature
+                .expected
+                .is_some_and(|v| v != j.live.load(Ordering::Acquire))
+            {
+                return Err(RevisionConflict);
+            }
@@ -828 +863 @@
-                    q.cache.push_back((j.key, j.digest, r))
+                    q.cache.push_back((j.key, j.signature, r))
@@ -840,3 +875 @@
-            if j.post
-                .is_some_and(|(v, _)| v != self.revision.load(Ordering::Acquire))
-            {
+            if j.live.load(Ordering::Acquire) != self.revision.load(Ordering::Acquire) {
@@ -847 +880 @@
-        async fn execute(&self, j: &Job) -> R {
+        async fn execute(&self, j: &Job) -> R<usize> {
@@ -849,0 +883 @@
+            let original_reply;
@@ -852,0 +887,15 @@
+                original_reply = {
+                    let cancelled = j.gate.lock().unwrap();
+                    if *cancelled {
+                        return Err(Cancelled);
+                    }
+                    // Only the admitted FIFO owner may perform a restart.
+                    // The model's start reply is the new counter, not a production revision rule.
+                    if j.signature.cmd == Cmd::Restart {
+                        let started = self.revision.fetch_add(1, Ordering::AcqRel) + 1;
+                        j.live.store(started, Ordering::Release);
+                        started
+                    } else {
+                        j.live.load(Ordering::Acquire)
+                    }
+                };
@@ -858 +907 @@
-                    Ok(())
+                    Ok(original_reply)
@@ -885 +934 @@
-            } else if j.key.is_some() && !matches!(j.post, Some((_, true))) {
+            } else if j.signature.cmd == Cmd::Probe {
@@ -888 +937,5 @@
-            r
+            r?;
+            if j.key.is_some() {
+                self.replies.fetch_add(1, Ordering::AcqRel);
+            }
+            Ok(original_reply)
@@ -889,0 +943,6 @@
+        pub fn waiters(&self) -> usize {
+            let q = self.q.lock().unwrap();
+            q.running
+                .as_ref()
+                .map_or(0, |j| j.clients.lock().unwrap().len())
+        }
@@ -1489,0 +1549,74 @@
+#[test]
+fn positive_direct_fences() {
+    run(async {
+        for cmd in [Cmd::Tick, Cmd::Probe, Cmd::Restart] {
+            let (g, l) = setup(Gap);
+            let mut h = g.direct();
+            let call = tokio::spawn(async move {
+                match cmd {
+                    Cmd::Tick => h.probe_tick().await,
+                    Cmd::Probe => h.probe_start((7,10),42).await,
+                    Cmd::Restart => h.runtime_restart_core((7,11)).await,
+                }
+            });
+            l.reached().await;
+            let local = g.local();
+            g.invalidate().await;
+            l.go.add_permits(1);
+            assert_eq!(call.await.unwrap(), Err(RevisionConflict));
+            assert_eq!(l.requests.load(Ordering::Acquire), 2);
+            assert_eq!((local.active_count(),g.global.active_count()),(0,0));
+            let x = l.trace();
+            assert_eq!((x.commands,x.votes,g.replies()),(0,0,0));
+            assert_eq!(x.released,[1]);
+            println!("{cmd:?} stale, probes=2, drained, released=[1], replies=0");
+        }
+    })
+}
+#[test]
+fn positive_inflight_restart_and_replay() {
+    run(async {
+        let (g,l)=setup(Gap);
+        let h=g.clone();
+        let a=tokio::spawn(async move{h.dispatch(true,1,true,7).await});
+        l.reached().await;
+        let h=g.clone();
+        let b=tokio::spawn(async move{h.dispatch(true,1,true,7).await});
+        while g.waiters()!=2 {tokio::task::yield_now().await}
+        assert_eq!(g.dispatch(false,1,true,7).await,Err(UnsupportedCapability));
+        assert_eq!(g.dispatch(true,1,false,7).await,Err(RequestIdConflict));
+        l.go.add_permits(1);
+        assert_eq!(a.await.unwrap(),Ok(2));
+        assert_eq!(b.await.unwrap(),Ok(2));
+        g.invalidate().await;
+        assert_eq!(g.dispatch(true,1,true,7).await,Ok(2));
+        assert_eq!(g.dispatch(false,1,true,7).await,Err(UnsupportedCapability));
+        assert_eq!(g.replies(),1);
+        let t=l.trace();
+        assert_eq!(t.owners,[1]);
+        assert_eq!(t.commands,0);
+        println!("same inflight + completed after invalidate = 2/2/2, owners=[1], replies=1");
+    })
+}
+#[test]
+fn positive_direct_preserves_reply() {
+    run(async {
+        let (g,l)=setup(Clean);
+        let mut h=g.direct();
+        let original=h.restart_reply((7,11)).await;
+        assert_eq!(original,Ok(2));
+        g.invalidate().await;
+        assert_eq!(h.restart_reply((7,11)).await,original);
+        assert_eq!(h.probe_start((7,11),0).await,Err(RequestIdConflict));
+        assert_eq!(l.trace().commands,0);
+        assert_eq!(g.replies(),1);
+        h.probe_start((8,11),42).await.unwrap();
+        g.manual(8,"B",42).unwrap().result().await.unwrap();
+        assert!(matches!(g.manual(8,"b",43),Err(RequestIdConflict)));
+        assert_eq!(g.replies(),2);
+        let t=l.trace();
+        assert_eq!(t.commands,1);
+        assert_eq!(t.owners,[1,2]);
+        println!("restart original={original:?}, replay unchanged, another session manual once");
+    })
+}
```
