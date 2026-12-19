---
project: pCryoxy
author: codex@hzh-mac-b~hzh-mb-m#pc09-b8-03
---

# 8ba134d · Mac 联验输出

[门禁及复跑](2026-12-19-PC09-fix2接线退修与八例回归-hzh-mac-b.md)。按运行次序保留标准输出和标准错误，仅替换临时目录为 $T 并去除行尾空白。injected worker loss 为既有故障注入。

## g5-1

```text
running 8 tests
test host::tests::g5_direct_case ... case ops=2 probes=17 replay_same=true
ok
test host::tests::g5_direct_completed_control ... same id ops=2 probes=17
ok
test host::tests::g5_direct_other_command ... other ok=false replay_same=false ops=2 probes=17
ok
test host::tests::g5_direct_restart_drop ... drop ops=2->2 generation=2->2 probes=3 retry_ok=false
ok
test host::tests::g5_direct_retiring ... direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
ok
test host::tests::g5_gateway_update ... active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
ok
test host::tests::g5_idle_control ... idle ok=true revision="3" err=null
ok
test host::tests::g5_runtime_start ... runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
ok

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 134 filtered out; finished in 1.28s
```

## g5-2

```text
running 8 tests
test host::tests::g5_direct_case ... case ops=2 probes=17 replay_same=true
ok
test host::tests::g5_direct_completed_control ... same id ops=2 probes=17
ok
test host::tests::g5_direct_other_command ... other ok=false replay_same=false ops=2 probes=17
ok
test host::tests::g5_direct_restart_drop ... drop ops=2->2 generation=2->2 probes=3 retry_ok=false
ok
test host::tests::g5_direct_retiring ... direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
ok
test host::tests::g5_gateway_update ... active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
ok
test host::tests::g5_idle_control ... idle ok=true revision="3" err=null
ok
test host::tests::g5_runtime_start ... runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
ok

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 134 filtered out; finished in 1.33s
```

## g5-3

```text
running 8 tests
test host::tests::g5_direct_case ... case ops=2 probes=17 replay_same=true
ok
test host::tests::g5_direct_completed_control ... same id ops=2 probes=17
ok
test host::tests::g5_direct_other_command ... other ok=false replay_same=false ops=2 probes=17
ok
test host::tests::g5_direct_restart_drop ... drop ops=2->2 generation=2->2 probes=3 retry_ok=false
ok
test host::tests::g5_direct_retiring ... direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
ok
test host::tests::g5_gateway_update ... active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
ok
test host::tests::g5_idle_control ... idle ok=true revision="3" err=null
ok
test host::tests::g5_runtime_start ... runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
ok

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 134 filtered out; finished in 1.32s
```

## g5-4

```text
running 8 tests
test host::tests::g5_direct_case ... case ops=2 probes=17 replay_same=true
ok
test host::tests::g5_direct_completed_control ... same id ops=2 probes=17
ok
test host::tests::g5_direct_other_command ... other ok=false replay_same=false ops=2 probes=17
ok
test host::tests::g5_direct_restart_drop ... drop ops=2->2 generation=2->2 probes=3 retry_ok=false
ok
test host::tests::g5_direct_retiring ... direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
ok
test host::tests::g5_gateway_update ... active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
ok
test host::tests::g5_idle_control ... idle ok=true revision="3" err=null
ok
test host::tests::g5_runtime_start ... runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
ok

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 134 filtered out; finished in 1.19s
```

## g5-5

```text
running 8 tests
test host::tests::g5_direct_case ... case ops=2 probes=17 replay_same=true
ok
test host::tests::g5_direct_completed_control ... same id ops=2 probes=17
ok
test host::tests::g5_direct_other_command ... other ok=false replay_same=false ops=2 probes=17
ok
test host::tests::g5_direct_restart_drop ... drop ops=2->2 generation=2->2 probes=3 retry_ok=false
ok
test host::tests::g5_direct_retiring ... direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
ok
test host::tests::g5_gateway_update ... active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
ok
test host::tests::g5_idle_control ... idle ok=true revision="3" err=null
ok
test host::tests::g5_runtime_start ... runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
ok

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 134 filtered out; finished in 1.14s
```

## g5-6

```text
running 8 tests
test host::tests::g5_direct_case ... case ops=2 probes=17 replay_same=true
ok
test host::tests::g5_direct_completed_control ... same id ops=2 probes=17
ok
test host::tests::g5_direct_other_command ... other ok=false replay_same=false ops=2 probes=17
ok
test host::tests::g5_direct_restart_drop ... drop ops=2->2 generation=2->2 probes=3 retry_ok=false
ok
test host::tests::g5_direct_retiring ... direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
ok
test host::tests::g5_gateway_update ... active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
ok
test host::tests::g5_idle_control ... idle ok=true revision="3" err=null
ok
test host::tests::g5_runtime_start ... runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
ok

test result: ok. 8 passed; 0 failed; 0 ignored; 0 measured; 134 filtered out; finished in 1.30s
```

## wired.out

```text
running 10 tests
test gateway::probe_tests::repair_busy_write_preserves_validated_grant ... ok
test host::tests::repair_busy_write_subscription_staging_rollback_and_retry ... ok
test host::tests::repair_direct_drop_replay_and_write_after_drain ... ok
test host::tests::repair_stop_revokes_active_lease_and_rejects_late_receipt ... ok
test host::tests::repair_unknown_start_does_not_repeat_stop ... ok
test host::tests::wired_direct_drop_blocks_restart_until_drain ... ok
test host::tests::wired_dropped_runner_keeps_both_permits ... cancel to drain 36.077042ms
ok
test host::tests::wired_partial_missing_stale_panic_and_timeout ...
thread 'tokio-rt-worker' (7638517) panicked at $T/testhost.rs:8520:17:
injected worker loss
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
ok
test host::tests::wired_real_batches_votes_and_manual_deadline ... cycle=1 count=2 width=16 sent=2 batches=1 maps=1 peak=2
cycle=2 count=2 width=16 sent=2 batches=1 maps=1 peak=2
cycle=3 count=2 width=16 sent=2 batches=1 maps=1 peak=2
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
ok
test host::tests::wired_safety_retry_only_unconfirmed_group ... ok

test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 132 filtered out; finished in 2.56s
```

## seven-1

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 15.968083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-2

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.864625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-3

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.493334ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-4

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.302542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-5

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.917833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-6

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.108875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.31s
```

## seven-7

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.787375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-8

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.098875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-9

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.084458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-10

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.62575ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-11

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.083458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-12

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.098333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-13

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.907709ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-14

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.083458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-15

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.675375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-16

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.083125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.31s
```

## seven-17

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.09ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.28s
```

## seven-18

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.890083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-19

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.09325ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.38s
```

## seven-20

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 15.969708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-21

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.142583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-22

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.126416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-23

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.904ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-24

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.127667ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-25

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.166958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-26

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.137125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-27

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.585833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-28

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.926417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-29

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.135416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-30

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.1545ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-31

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.112458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-32

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.184125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-33

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.101333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-34

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.089041ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-35

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.806708ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-36

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.602375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-37

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.388875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-38

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.092792ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.28s
```

## seven-39

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.931083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-40

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.50425ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-41

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.1715ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-42

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.636125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-43

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.416083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-44

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.495292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-45

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.338208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-46

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 8.658417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-47

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 11.702ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-48

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.851583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-49

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 9.351875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-50

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.231208ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-51

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.940833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-52

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.540959ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-53

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.15125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-54

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.682458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-55

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.850041ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.20s
```

## seven-56

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 23.701375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.26s
```

## seven-57

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.077083ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-58

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.07525ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-59

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 21.246458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-60

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.808166ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-61

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.897417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-62

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.107916ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.31s
```

## seven-63

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 18.309833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-64

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.099417ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-65

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 20.315458ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-66

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 28.9605ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.31s
```

## seven-67

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 13.781459ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-68

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.893833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-69

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.787416ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-70

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.121375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-71

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.632292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-72

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 34.350334ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-73

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 13.387792ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.36s
```

## seven-74

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 4.42425ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.39s
```

## seven-75

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 18.913041ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-76

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.020875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-77

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.447875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.35s
```

## seven-78

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 9.993875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.37s
```

## seven-79

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 27.93025ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-80

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 25.705791ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.28s
```

## seven-81

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.114333ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-82

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.315209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-83

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.100292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-84

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 12.148375ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-85

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.661666ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-86

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 31.956ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-87

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 33.989292ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-88

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 32.66625ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-89

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 19.903834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-90

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 8.507958ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-91

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 35.048042ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-92

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 17.402834ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-93

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 16.920583ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-94

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 27.462875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.27s
```

## seven-95

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 6.604125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.33s
```

## seven-96

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 24.547542ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## seven-97

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 36.091875ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.30s
```

## seven-98

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 30.442ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.34s
```

## seven-99

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
joined stop drain 14.414125ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.29s
```

## seven-100

```text
running 7 tests
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
joined stop drain 19.543209ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
test host::tests::joined_twice_while_held ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 135 filtered out; finished in 0.32s
```

## all-8

```text
running 25 tests
test gateway::probe_tests::repair_busy_write_preserves_validated_grant ... ok
test gateway::probe_tests::twice_retired_and_late_drops_keep_current_waiter ... ok
test gateway::probe_tests::restart_authenticated_once_conflicts_replay_and_revocation ... ok
test gateway::probe_tests::stale_before_restart_failure_cleanup_and_shutdown ... ok
test gateway::probe_tests::queued_restart_cancel_full_and_auto_reservation ... ok
direct active=3 disk=2 err="core_unavailable" diverged=false ready=true core_present=true
runtime_start ok=false err="core_unavailable" ready=true core_present=true active=3
test host::tests::g5_direct_retiring ... ok
test host::tests::g5_runtime_start ... ok
joined stop drain 35.971833ms
test host::tests::joined_drop_pending_restart_and_stop_during_send ... ok
idle ok=true revision="3" err=null
test host::tests::g5_idle_control ... ok
drop ops=2->2 generation=2->2 probes=3 retry_ok=false
test host::tests::g5_direct_restart_drop ... ok
test host::tests::repair_busy_write_subscription_staging_rollback_and_retry ... ok
other ok=false replay_same=false ops=2 probes=17
test host::tests::g5_direct_other_command ... ok
test host::tests::repair_unknown_start_does_not_repeat_stop ... ok
test host::tests::repair_direct_drop_replay_and_write_after_drain ... ok
test host::tests::repair_stop_revokes_active_lease_and_rejects_late_receipt ... ok
case ops=2 probes=17 replay_same=true
test host::tests::g5_direct_case ... ok
cancel to drain 5.641333ms
test host::tests::wired_dropped_runner_keeps_both_permits ... ok
test host::tests::joined_restart_automatic_and_manual ... ok
cycle=1 count=2 width=16 sent=2 batches=1 maps=1 peak=2

thread 'tokio-rt-worker' (7643416) panicked at $T/testhost.rs:8520:17:
injected worker loss
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
same id ops=2 probes=17
test host::tests::g5_direct_completed_control ... ok
test host::tests::wired_safety_retry_only_unconfirmed_group ... ok
test host::tests::wired_partial_missing_stale_panic_and_timeout ... ok
cycle=2 count=2 width=16 sent=2 batches=1 maps=1 peak=2
cycle=3 count=2 width=16 sent=2 batches=1 maps=1 peak=2
active=3 disk=2 write_ok=false write_err="core_unavailable" cycle=None follow=true follow_err=null count=34
test host::tests::g5_gateway_update ... ok
test host::tests::joined_twice_while_held ... ok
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

test result: ok. 25 passed; 0 failed; 0 ignored; 0 measured; 117 filtered out; finished in 2.04s
```
