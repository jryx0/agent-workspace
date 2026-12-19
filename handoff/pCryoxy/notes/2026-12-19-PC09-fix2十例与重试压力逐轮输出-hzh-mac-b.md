---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# cf42d95 · Mac 联验输出

[门禁及复跑](2026-12-19-PC09-fix2会话内重试退修与十例回归-hzh-mac-b.md)。按运行次序保留标准输出和标准错误，仅替换临时目录为 $T 并去除行尾及首尾空白。injected worker loss 为既有故障注入。

## old25

```text
running 25 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::repair_busy_write_preserves_validated_grant ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
test host::tests::g5_runtime_start ... ok
test host::tests::g5_direct_retiring ... ok
joined stop drain 36.17475ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
idle ok=true revision="3" err=null
test host::tests::g5_idle_control ... ok
drop ops=2->2 generation=2->2 probes=3 retry_ok=false
test host::tests::g5_direct_restart_drop ... ok
test host::tests::repair_busy_write_subscription_staging_rollback_and_retry ... ok
test host::tests::repair_direct_drop_replay_and_write_after_drain ... ok
test host::tests::repair_stop_revokes_active_lease_and_rejects_late_receipt ... ok
other ok=false replay_same=false ops=2 probes=17
test host::tests::g5_direct_other_command ... ok
test host::tests::repair_unknown_start_does_not_repeat_stop ... ok
same id ops=2 probes=17
test host::tests::g5_direct_completed_control ... ok
cancel to drain 33.571042ms
test host::tests::wired_dropped_runner_keeps_both_permits ... ok
case ops=2 probes=17 replay_same=true
test host::tests::g5_direct_case ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::wired_safety_retry_only_unconfirmed_group ... ok
active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
test host::tests::g5_gateway_update ... ok

thread 'tokio-rt-worker' (7703486) panicked at $T/testhost.rs:8674:17:
injected worker loss
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
cycle=1 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::wired_partial_missing_stale_panic_and_timeout ... ok
cycle=2 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::joined_twice_while_held ... ok
cycle=3 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::wired_direct_drop_blocks_restart_until_drain ... ok
cycle=1 count=17 width=16 sent=17 batches=2 maps=2 peak=16
cycle=2 count=17 width=16 sent=17 batches=2 maps=2 peak=16
cycle=3 count=17 width=16 sent=17 batches=2 maps=2 peak=16
cycle=1 count=33 width=16 sent=33 batches=3 maps=3 peak=16
cycle=2 count=33 width=16 sent=33 batches=3 maps=3 peak=16
cycle=3 count=33 width=16 sent=33 batches=3 maps=3 peak=16
cycle=1 count=17 width=3 sent=17 batches=6 maps=6 peak=3
cycle=2 count=17 width=3 sent=17 batches=6 maps=6 peak=3
cycle=3 count=17 width=3 sent=17 batches=6 maps=6 peak=3
cycle=1 count=2 width=1 sent=2 batches=2 maps=1 peak=1
cycle=2 count=2 width=1 sent=2 batches=2 maps=1 peak=1
cycle=3 count=2 width=1 sent=2 batches=2 maps=1 peak=1
test host::tests::wired_real_batches_votes_and_manual_deadline ... ok

test result: ok. 25 passed; 0 failed; 0 ignored; 0 measured; 132 filtered out; finished in 1.89s
```

## extra

```text
running 5 tests
test host::tests::retry_split_confirmation_drop_timeout_and_wrong_host ... ok
test host::tests::retry_subscription_drop_and_completion_keep_identity ... ok
gateway limit=128 starts=127 stops=1
test gateway::probe_tests::retry_gateway_limit_before_effect_and_stop_reserve ... ok
desktop query bytes=8388608 manual=1 sent=3 replay_events=0
test host::tests::retry_desktop_query_bytes_do_not_displace_manual ... ok
gateway bytes=16777216 retained=2 sessions=2 starts=2 manual=1 permits=0
test gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership ... ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 152 filtered out; finished in 0.88s
```

## g6-single

```text
running 10 tests
test host::tests::g6_after_confirmation ... finished=true ok=false err="request_id_conflict" ops=0 probes=0
ok
test host::tests::g6_changed128 ... queries=128 manual=false change=true ok=false err="request_id_conflict" op="op/00000000000000000002"->null probes=3->3
ok
test host::tests::g6_direct510 ... restarts=510 cached=512 ops=1021->1021 stop="op/00000000000000001021"->"op/00000000000000001021"
ok
test host::tests::g6_direct511 ... slot512 err="core_unavailable" ops=1022
restarts=511 cached=512 ops=1023->1023 stop="op/00000000000000001023"->"op/00000000000000001023"
ok
test host::tests::g6_during_confirmation ... finished=false ok=false err="request_id_conflict" ops=0 probes=0
ok
test host::tests::g6_gw127 ... queries=127 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
ok
test host::tests::g6_gw128 ... queries=128 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
ok
test host::tests::g6_manual128 ... queries=128 manual=true change=false ok=true err=null op="op/00000000000000000001"->"op/00000000000000000001" probes=3->3
ok
test host::tests::g6_stop126 ... n=126 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
ok
test host::tests::g6_stop127 ... n=127 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 147 filtered out; finished in 15.96s
```

## g6-eight

```text
running 10 tests
finished=false ok=false err="request_id_conflict" ops=0 probes=0
finished=true ok=false err="request_id_conflict" ops=0 probes=0
test host::tests::g6_during_confirmation ... ok
test host::tests::g6_after_confirmation ... ok
queries=128 manual=true change=false ok=true err=null op="op/00000000000000000001"->"op/00000000000000000001" probes=3->3
test host::tests::g6_manual128 ... ok
queries=127 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
test host::tests::g6_gw127 ... ok
queries=128 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
test host::tests::g6_gw128 ... ok
queries=128 manual=false change=true ok=false err="request_id_conflict" op="op/00000000000000000002"->null probes=3->3
test host::tests::g6_changed128 ... ok
n=127 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
test host::tests::g6_stop127 ... ok
n=126 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
test host::tests::g6_stop126 ... ok
restarts=510 cached=512 ops=1021->1021 stop="op/00000000000000001021"->"op/00000000000000001021"
test host::tests::g6_direct510 ... ok
slot512 err="core_unavailable" ops=1022
restarts=511 cached=512 ops=1023->1023 stop="op/00000000000000001023"->"op/00000000000000001023"
test host::tests::g6_direct511 ... ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 147 filtered out; finished in 13.17s
```

## seven-1

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.656833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-2

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.92375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.37s
```

## seven-3

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.108792ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-4

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.1105ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-5

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.941833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-6

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.116708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-7

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.268208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-8

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.479333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-9

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.216583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-10

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.154666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-11

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.123333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-12

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.938084ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-13

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.415208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-14

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.908667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-15

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 29.647375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-16

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.133625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-17

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.090166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.27s
```

## seven-18

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.610167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-19

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.810625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-20

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.611709ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.37s
```

## seven-21

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 8.794875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-22

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.911625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-23

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.916667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-24

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.760459ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-25

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.438084ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-26

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.19825ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-27

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.861ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-28

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.094458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-29

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.482666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-30

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.091458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-31

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 7.6915ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-32

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.566875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-33

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.087834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-34

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.484833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-35

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.098209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-36

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.968167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-37

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 11.385959ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-38

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.48375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-39

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.1225ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-40

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.087208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-41

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.139ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.28s
```

## seven-42

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.653708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-43

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.096208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-44

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.737583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-45

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.868958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-46

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 8.779875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-47

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.093042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-48

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.27725ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-49

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 7.062875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.38s
```

## seven-50

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.458083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.37s
```

## seven-51

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.391334ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-52

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.365208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-53

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.116833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-54

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.092542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-55

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.071709ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-56

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.088833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-57

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.058958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-58

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.443042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-59

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 13.436667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-60

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.686875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.27s
```

## seven-61

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.125875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-62

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.092459ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.28s
```

## seven-63

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.045958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-64

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.097333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-65

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 18.054208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-66

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.693333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-67

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.56975ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-68

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.632875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.32s
```

## seven-69

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.670458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.38s
```

## seven-70

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.097542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-71

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 13.655667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-72

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.355666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-73

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 27.438167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-74

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 6.948416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.26s
```

## seven-75

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.28175ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-76

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.921458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.27s
```

## seven-77

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.091709ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-78

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.911833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-79

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 22.750792ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-80

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.650666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.28s
```

## seven-81

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.616333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-82

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.595791ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.38s
```

## seven-83

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.69375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-84

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.733541ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-85

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.739833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-86

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.08825ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-87

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 18.316458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.29s
```

## seven-88

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.7735ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-89

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.329834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-90

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.64275ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```

## seven-91

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.228583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-92

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.620209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-93

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 8.976166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-94

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.674167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.34s
```

## seven-95

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.830084ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.36s
```

## seven-96

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.254459ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.33s
```

## seven-97

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.10125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-98

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.668667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.30s
```

## seven-99

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.451583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.31s
```

## seven-100

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.994291ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 0.35s
```
