---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# dd024e9 · Mac 联验输出

[门禁及复跑](2026-12-20-PC09-fix2三项P1退修与七例复验-hzh-mac-b.md)。按套件保留标准输出和标准错误，仅替换临时目录为 $T 并去除行尾及首尾空白。injected worker loss 为既有故障注入。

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

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.47s
```

## g7-8

```text
running 7 tests
background=511 held=0 restart=true error=null ops=1->3 next_admitted=true
background=510 held=0 restart=true error=null ops=1->3 next_admitted=true
test host::tests::g7_background511 ... ok
test host::tests::g7_background510 ... ok
queries=127 first="op/00000000000000000001" newer="op/00000000000000000002" replay="op/00000000000000000001" width=3 revision="2"
test host::tests::g7_policy127 ... ok
queries=126 first="op/00000000000000000001" newer="op/00000000000000000002" replay="op/00000000000000000001" width=3 revision="2"
test host::tests::g7_policy126 ... ok
other=false get=true error=null cancel="cannot_cancel"
test host::tests::g7_op_owner ... ok
direct get=true cancel="cannot_cancel"
other=true get=false error="permission_denied" cancel="permission_denied"
test host::tests::g7_direct_op ... ok
test host::tests::g7_op_other ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.16s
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

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 156 filtered out; finished in 16.21s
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
queries=128 manual=false change=true ok=false err="request_id_conflict" op="op/00000000000000000002"->null probes=3->3
test host::tests::g6_changed128 ... ok
queries=127 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
test host::tests::g6_gw127 ... ok
queries=128 manual=false change=false ok=true err=null op="op/00000000000000000002"->"op/00000000000000000002" probes=3->3
test host::tests::g6_gw128 ... ok
n=126 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
test host::tests::g6_stop126 ... ok
n=127 first="op/00000000000000000002" stop="op/00000000000000000003" replay="op/00000000000000000002" error=null phase="stopped" probes=3
test host::tests::g6_stop127 ... ok
restarts=510 cached=512 ops=1021->1021 stop="op/00000000000000001021"->"op/00000000000000001021"
test host::tests::g6_direct510 ... ok
slot512 err="core_unavailable" ops=1022
restarts=511 cached=512 ops=1023->1023 stop="op/00000000000000001023"->"op/00000000000000001023"
test host::tests::g6_direct511 ... ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 156 filtered out; finished in 13.74s
```

## old25

```text
running 25 tests
test gateway::probe_tests::repair_busy_write_preserves_validated_grant ... ok
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
test host::tests::g5_direct_retiring ... ok
runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
idle ok=true revision="3" err=null
test host::tests::g5_idle_control ... ok
joined stop drain 36.1165ms
test host::tests::g5_runtime_start ... ok
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
drop ops=2->2 generation=2->2 probes=3 retry_ok=false
test host::tests::g5_direct_restart_drop ... ok
test host::tests::repair_busy_write_subscription_staging_rollback_and_retry ... ok
case ops=2 probes=17 replay_same=true
test host::tests::g5_direct_case ... ok
test host::tests::repair_stop_revokes_active_lease_and_rejects_late_receipt ... ok
test host::tests::repair_direct_drop_replay_and_write_after_drain ... ok
test host::tests::repair_unknown_start_does_not_repeat_stop ... ok
cancel to drain 21.461583ms
test host::tests::wired_dropped_runner_keeps_both_permits ... ok
other ok=false replay_same=false ops=2 probes=17
test host::tests::g5_direct_other_command ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
same id ops=2 probes=17
test host::tests::g5_direct_completed_control ... ok

thread 'tokio-rt-worker' (647314) panicked at $T/testhost.rs:8720:17:
injected worker loss
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
cycle=1 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::wired_safety_retry_only_unconfirmed_group ... ok
active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
test host::tests::g5_gateway_update ... ok
cycle=2 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::wired_partial_missing_stale_panic_and_timeout ... ok
cycle=3 count=2 width=16 sent=2 batches=1 maps=1 peak=2
test host::tests::joined_twice_while_held ... ok
cycle=1 count=17 width=16 sent=17 batches=2 maps=2 peak=16
test host::tests::wired_direct_drop_blocks_restart_until_drain ... ok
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

test result: ok. 25 passed; 0 failed; 0 ignored; 0 measured; 141 filtered out; finished in 2.16s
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

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 161 filtered out; finished in 0.69s
```

## p1

```text
running 2 tests
scheduled cancelled=1024 held=1 restart_replay_ops=0 manual=true sent=6 stop=true next=true
test host::tests::p1_scheduled_download_lifetime_and_user_capacity ... ok
policy bytes=16777216 aged=600s replay_generation_change=0 full_rejected=true
test gateway::probe_tests::p1_policy_replay_under_byte_time_and_slot_pressure ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 164 filtered out; finished in 0.67s
```

## pair

```text
running 1 test
id="op/00000000000000000002" owner=get_same,cannot_cancel other=permission_denied_both id_field=invalid_input
id="op/00000000000000000001" owner=get_same,cannot_cancel other=permission_denied_both id_field=invalid_input
revoked=denied queries=128 bytes=16777216 age=600s other_ops=513 sent=3
test host::tests::receipt_pair_pressure ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 166 filtered out; finished in 0.76s
```

## third

```text
running 1 test
test host::tests::daemon_fixture::c18_2_and_b1_blocks_cache_exclusions_and_operation_ownership ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 166 filtered out; finished in 0.01s
```

## seven-1

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.098416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.28s
```

## seven-2

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 15.83975ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.17s
```

## seven-3

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 11.128625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_twice_while_held ... ok
test host::tests::joined_restart_automatic_and_manual ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.22s
```

## seven-4

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 26.164959ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.30s
```

## seven-5

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 18.803333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.29s
```

## seven-6

```text
running 7 tests
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 19.575083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-7

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.314625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-8

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.01175ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.29s
```

## seven-9

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.399ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.29s
```

## seven-10

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.23s
```

## seven-11

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 8.615125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-12

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.124834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.36s
```

## seven-13

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.129334ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-14

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.114166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.39s
```

## seven-15

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.104084ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-16

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.830666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-17

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.13625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-18

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.01975ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-19

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.400625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.30s
```

## seven-20

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.190292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.28s
```

## seven-21

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.163667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.21s
```

## seven-22

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 24.992667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.30s
```

## seven-23

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.150708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.28s
```

## seven-24

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.237ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-25

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 13.911584ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-26

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 9.405959ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.22s
```

## seven-27

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.10075ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.38s
```

## seven-28

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.475375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.38s
```

## seven-29

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.122375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-30

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.2005ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-31

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.720209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-32

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.681833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-33

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.117458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.25s
```

## seven-34

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.113583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.36s
```

## seven-35

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.504833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.25s
```

## seven-36

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.942042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.30s
```

## seven-37

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.640333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.29s
```

## seven-38

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.138375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.38s
```

## seven-39

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.447834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-40

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.299125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.36s
```

## seven-41

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.100458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-42

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.087458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-43

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.050958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-44

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.720125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-45

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.114583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-46

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.124625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-47

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.152667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-48

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.715042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-49

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.132916ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.28s
```

## seven-50

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 37.725916ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-51

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.4505ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-52

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.664959ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-53

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.147583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.38s
```

## seven-54

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.097833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.26s
```

## seven-55

```text
running 7 tests
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.123834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-56

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.340666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-57

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.353958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.36s
```

## seven-58

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.12475ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-59

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.1245ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-60

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.128541ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-61

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.1195ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.36s
```

## seven-62

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.380375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.39s
```

## seven-63

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 26.013209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-64

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.890458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-65

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.612292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-66

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.140708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-67

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.162625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-68

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.131042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-69

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.142667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-70

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.138542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-71

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.151917ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.38s
```

## seven-72

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.137917ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.29s
```

## seven-73

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.127375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.36s
```

## seven-74

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.815916ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-75

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.11225ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-76

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.440041ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-77

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.150958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.38s
```

## seven-78

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.604875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-79

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 29.093625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.39s
```

## seven-80

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.691542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.30s
```

## seven-81

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.900291ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-82

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.190541ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-83

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.95825ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-84

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 27.824125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-85

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.187375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.25s
```

## seven-86

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.127ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-87

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.79375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-88

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.896958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-89

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.494458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.34s
```

## seven-90

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.726417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.37s
```

## seven-91

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.928709ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.35s
```

## seven-92

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.529ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.31s
```

## seven-93

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 4.434458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-94

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.061375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.32s
```

## seven-95

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.340625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-96

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.356167ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-97

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.346584ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```

## seven-98

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.166917ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.30s
```

## seven-99

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 16.287542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.26s
```

## seven-100

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.824417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 159 filtered out; finished in 0.33s
```
