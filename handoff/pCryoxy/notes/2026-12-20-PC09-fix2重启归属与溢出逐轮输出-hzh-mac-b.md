---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 250deec · Mac 联验输出

[门禁及复跑](2026-12-20-PC09-fix2重启双操作归属与事件溢出复验-hzh-mac-b.md)。按套件保留标准输出和标准错误，仅替换临时目录为 $T 并去除行尾及首尾空白。injected worker loss 为既有故障注入。

## g7-1

```text
running 7 tests
test host::tests::g7_background510 ... background=510 held=0 restart=true error=null ops=1->3 next_admitted=true
ok
test host::tests::g7_background511 ... background=511 held=0 restart=true error=null ops=1->3 next_admitted=true
ok
test host::tests::g7_direct_op ... direct get=true cancel="cannot_cancel"
ok
test host::tests::g7_op_other ... other=true get=false error="permission_denied" cancel="permission_denied"
ok
test host::tests::g7_op_owner ... other=false get=true error=null cancel="cannot_cancel"
ok
test host::tests::g7_policy126 ... queries=126 first="op/00000000000000000001" newer="op/00000000000000000002" replay="op/00000000000000000001" width=3 revision="2"
ok
test host::tests::g7_policy127 ... queries=127 first="op/00000000000000000001" newer="op/00000000000000000002" replay="op/00000000000000000001" width=3 revision="2"
ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.52s
```

## g7-8

```text
running 7 tests
background=511 held=0 restart=true error=null ops=1->3 next_admitted=true
test host::tests::g7_background511 ... okbackground=510 held=0 restart=true error=null ops=1->3 next_admitted=true

test host::tests::g7_background510 ... ok
queries=126 first="op/00000000000000000001" newer="op/00000000000000000002" replay="op/00000000000000000001" width=3 revision="2"
test host::tests::g7_policy126 ... ok
other=true get=false error="permission_denied" cancel="permission_denied"
test host::tests::g7_op_other ... ok
queries=127 first="op/00000000000000000001" newer="op/00000000000000000002" replay="op/00000000000000000001" width=3 revision="2"
test host::tests::g7_policy127 ... ok
direct get=true cancel="cannot_cancel"
test host::tests::g7_direct_op ... ok
other=false get=true error=null cancel="cannot_cancel"
test host::tests::g7_op_owner ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.18s
```

## g6-1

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

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 165 filtered out; finished in 32.82s
```

## g6-8

```text
running 10 tests
finished=false ok=false err="request_id_conflict" ops=0 probes=0
test host::tests::g6_during_confirmation ... ok
finished=true ok=false err="request_id_conflict" ops=0 probes=0
test host::tests::g6_after_confirmation ... ok
queries=128 manual=true change=false ok=true err=null op="op/00000000000000000001"->"op/00000000000000000001" probes=3->3
test host::tests::g6_manual128 ... ok
queries=128 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
queries=127 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
test host::tests::g6_gw128 ... ok
queries=128 manual=false change=true ok=false err="request_id_conflict" op="op/00000000000000000002"->null probes=3->3
test host::tests::g6_gw127 ... ok
test host::tests::g6_changed128 ... ok
n=127 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
n=126 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
test host::tests::g6_stop127 ... ok
test host::tests::g6_stop126 ... ok
slot512 err="core_unavailable" ops=1022
restarts=510 cached=512 ops=1021->1021 stop="op/00000000000000001021"->"op/00000000000000001021"
test host::tests::g6_direct510 ... ok
restarts=511 cached=512 ops=1023->1023 stop="op/00000000000000001023"->"op/00000000000000001023"
test host::tests::g6_direct511 ... ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 165 filtered out; finished in 13.57s
```

## old25

```text
running 25 tests
test gateway::probe_tests::repair_busy_write_preserves_validated_grant ... ok
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
test host::tests::g5_direct_retiring ... ok
test host::tests::g5_runtime_start ... ok
idle ok=true revision="3" err=null
joined stop drain 30.623709ms
test host::tests::g5_idle_control ... ok
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
drop ops=2->2 generation=2->2 probes=3 retry_ok=false
test host::tests::g5_direct_restart_drop ... ok
test host::tests::repair_busy_write_subscription_staging_rollback_and_retry ... ok
test host::tests::repair_direct_drop_replay_and_write_after_drain ... ok
same id ops=2 probes=17
test host::tests::g5_direct_completed_control ... ok
test host::tests::repair_stop_revokes_active_lease_and_rejects_late_receipt ... ok
test host::tests::repair_unknown_start_does_not_repeat_stop ... ok
case ops=2 probes=17 replay_same=true
test host::tests::g5_direct_case ... ok
cancel to drain 23.024917ms
test host::tests::wired_dropped_runner_keeps_both_permits ... ok
other ok=false replay_same=false ops=2 probes=17
test host::tests::g5_direct_other_command ... ok
cycle=1 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::joined_restart_automatic_and_manual ... ok

thread 'tokio-rt-worker' (876114) panicked at $T/testhost.rs:8741:17:
injected worker loss
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
test host::tests::wired_safety_retry_only_unconfirmed_group ... ok
cycle=2 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::wired_partial_missing_stale_panic_and_timeout ... ok
cycle=3 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::joined_twice_while_held ... ok
active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
test host::tests::g5_gateway_update ... ok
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

test result: ok. 25 passed; 0 failed; 0 ignored; 0 measured; 150 filtered out; finished in 2.18s
```

## extra

```text
running 5 tests
test host::tests::retry_subscription_drop_and_completion_keep_identity ... ok
test host::tests::retry_split_confirmation_drop_timeout_and_wrong_host ... ok
gateway limit=128 starts=127 stops=1
test gateway::probe_tests::retry_gateway_limit_before_effect_and_stop_reserve ... ok
desktop query bytes=8388608 manual=1 sent=3 replay_events=0
test host::tests::retry_desktop_query_bytes_do_not_displace_manual ... ok
gateway bytes=16777216 retained=2 sessions=2 starts=2 manual=1 permits=0
test gateway::probe_tests::retry_session_byte_pressure_expiry_and_ownership ... ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 170 filtered out; finished in 0.65s
```

## p1

```text
running 2 tests
scheduled cancelled=1024 held=1 restart_replay_ops=0 manual=true sent=6 stop=true next=true
test host::tests::p1_scheduled_download_lifetime_and_user_capacity ... ok
policy bytes=16777216 aged=600s replay_generation_change=0 full_rejected=true
test gateway::probe_tests::p1_policy_replay_under_byte_time_and_slot_pressure ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 173 filtered out; finished in 0.61s
```

## g8-1

```text
running 9 tests
test host::tests::g8_busy ... cap=1024 writes=513 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_default ... cap=1024 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_error_default ... cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_error_five ... cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_error_small ... cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_event_trace ... trace cap=2 fail=false events=2 resync=true ids=["op/00000000000000000002"] stored=2
trace cap=5 fail=false events=1 resync=true ids=[] stored=2
trace cap=6 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=1024 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=2 fail=true events=2 resync=true ids=[] stored=1
trace cap=5 fail=true events=1 resync=true ids=[] stored=1
trace cap=6 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
trace cap=1024 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
ok
test host::tests::g8_five ... cap=5 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_six ... cap=6 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=6 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_small ... cap=2 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok

test result: ok. 9 passed; 0 failed; 0 ignored; 0 measured; 166 filtered out; finished in 4.21s
```

## g8-8

```text
running 9 tests
cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_error_small ... ok
cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_error_five ... ok
test host::tests::g8_error_default ... ok
trace cap=2 fail=false events=2 resync=true ids=["op/00000000000000000002"] stored=2
cap=5 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=6 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_five ... ok
cap=6 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_six ... ok
cap=1024 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_default ... ok
trace cap=5 fail=false events=1 resync=true ids=[] stored=2
cap=2 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_small ... ok
trace cap=6 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=1024 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=2 fail=true events=2 resync=true ids=[] stored=1
trace cap=5 fail=true events=1 resync=true ids=[] stored=1
trace cap=6 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
trace cap=1024 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
test host::tests::g8_event_trace ... ok
cap=1024 writes=513 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_busy ... ok

test result: ok. 9 passed; 0 failed; 0 ignored; 0 measured; 166 filtered out; finished in 5.19s
```

## auth-1

```text
running 10 tests
test host::tests::daemon_fixture::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership ... ok
test host::tests::g8_busy ... cap=1024 writes=513 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_default ... cap=1024 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_error_default ... cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_error_five ... cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_error_small ... cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_event_trace ... trace cap=2 fail=false events=2 resync=true ids=["op/00000000000000000002"] stored=2
trace cap=5 fail=false events=1 resync=true ids=[] stored=2
trace cap=6 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=1024 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=2 fail=true events=2 resync=true ids=[] stored=1
trace cap=5 fail=true events=1 resync=true ids=[] stored=1
trace cap=6 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
trace cap=1024 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
ok
test host::tests::g8_five ... cap=5 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_six ... cap=6 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=6 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok
test host::tests::g8_small ... cap=2 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 170 filtered out; finished in 7.58s
```

## auth-8

```text
running 10 tests
test host::tests::daemon_fixture::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership ... ok
cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_error_small ... ok
cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_error_five ... ok
test host::tests::g8_error_default ... ok
trace cap=2 fail=false events=2 resync=true ids=["op/00000000000000000002"] stored=2
cap=5 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=5 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_five ... ok
cap=1024 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_default ... ok
cap=6 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=6 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_six ... ok
trace cap=5 fail=false events=1 resync=true ids=[] stored=2
cap=2 writes=0 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=2 writes=0 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_small ... ok
trace cap=6 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=1024 fail=false events=6 resync=false ids=["op/00000000000000000001", "op/00000000000000000002"] stored=2
trace cap=2 fail=true events=2 resync=true ids=[] stored=1
trace cap=5 fail=true events=1 resync=true ids=[] stored=1
trace cap=6 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
trace cap=1024 fail=true events=6 resync=false ids=["op/00000000000000000001"] stored=1
test host::tests::g8_event_trace ... ok
cap=1024 writes=513 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=1024 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::g8_busy ... ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 170 filtered out; finished in 8.11s
```

## overflow

```text
running 4 tests
cap=5 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::overflow_stop5 ... ok
cap=5 writes=513 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=5 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::overflow_both5 ... ok
cap=2 writes=513 op="op/00000000000000000002" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
cap=2 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::overflow_both2 ... ok
cap=2 writes=513 op="op/00000000000000000001" same=true owner_err=null cancel="cannot_cancel" peer_get="permission_denied" peer_cancel="permission_denied"
test host::tests::overflow_stop2 ... ok

test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 176 filtered out; finished in 14.96s
```

## seven-1

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.181583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-2

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.047541ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-3

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.15275ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-4

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.209208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-5

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.015083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-6

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.429375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-7

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.334708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.26s
```

## seven-8

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.579292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-9

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.056166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.27s
```

## seven-10

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.074917ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-11

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.902166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-12

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.18225ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-13

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.179875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.27s
```

## seven-14

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.944875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-15

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.0635ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-16

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.511167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.37s
```

## seven-17

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.857708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-18

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.522458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.27s
```

## seven-19

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.176416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-20

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.659167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-21

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.062875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-22

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.904167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-23

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.483375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-24

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.228083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.27s
```

## seven-25

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.036ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-26

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.768875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-27

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.441625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-28

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.107166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.26s
```

## seven-29

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.233833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-30

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 7.370083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.26s
```

## seven-31

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.170417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-32

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.9625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-33

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.494625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-34

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.174333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-35

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 27.906042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-36

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 11.463666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-37

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.708042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-38

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.901125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-39

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 7.830417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-40

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.440375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-41

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.884ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.37s
```

## seven-42

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.693209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-43

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.814083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-44

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.827208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-45

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.876125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-46

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.789125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.37s
```

## seven-47

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.672542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-48

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.607708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-49

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.171125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-50

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.600958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-51

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.996416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.37s
```

## seven-52

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.106458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-53

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 15.057375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-54

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 9.58775ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-55

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.137666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-56

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.436167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-57

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.043ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-58

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.098333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.29s
```

## seven-59

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.035292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-60

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.647667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-61

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.716667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.37s
```

## seven-62

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.26425ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-63

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.142958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.29s
```

## seven-64

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.174417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-65

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.16075ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-66

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 22.836667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.38s
```

## seven-67

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.685166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-68

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.85025ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-69

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 13.607875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-70

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.78675ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-71

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.153125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-72

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 13.671792ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-73

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.611167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-74

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.742083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-75

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.533208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.26s
```

## seven-76

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.10425ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-77

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 36.192166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-78

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.197875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-79

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.760709ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-80

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 13.607291ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-81

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.549667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-82

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.173625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-83

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.977667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-84

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.278084ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-85

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.186125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-86

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.36625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-87

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.117083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.31s
```

## seven-88

```text
running 7 tests
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.146917ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-89

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.660458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-90

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.819042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-91

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.821667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-92

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.1975ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-93

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 27.713334ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.30s
```

## seven-94

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.9245ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-95

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.171209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.35s
```

## seven-96

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.049334ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.36s
```

## seven-97

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.05525ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.34s
```

## seven-98

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.185542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.32s
```

## seven-99

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.34525ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```

## seven-100

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.186167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 168 filtered out; finished in 0.33s
```
