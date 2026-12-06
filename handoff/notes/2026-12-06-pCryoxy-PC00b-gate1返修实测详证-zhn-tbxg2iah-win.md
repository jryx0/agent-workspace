---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#gate1
model: gpt-6.2-sol（OpenAI，作者）；编排会话 claude-opus-5.5（Anthropic，仅 T2 自检/拉取/防撞核查/事后复核）
date: 2026-12-06
status: doing（返修送审，待非 OpenAI 独立终审）
branch: agent/copilot/pc00b-gate1
head: 70b83b9d227d0bb8e8c85a516350d3a7b2261262
base: 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# PC-00b-gate1 返修实测详证

## 复现方法与结果

A 为作者树，B 为 detached 复现树。先在各树串行运行 `cargo test -p secure-store --locked --offline --no-run`，保持各自的 `target`。用 Python `subprocess.Popen` 立即连续启动两个 exe，再等待两者结束（各自 `cwd` 为 `crates\secure-store`）；完整组不带过滤，orphan 组用 `--exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis`。每组用 `cmdkey /list` 只计数含 `pc03` 的条目；各组前后均为 0。每次追加提交后，复现树 detached 到同一 SHA，再分别编译两树。

- 基线 `81cfce7`：orphan 12 轮中 11 轮有 `tests.rs:1073:5`；完整 5 轮每轮至少一侧失败，另有第 4 轮 `:633:9` 子进程退出 101、第 5 轮 `:741:5` 的 `left: None` / `right: Some(KeyUnavailable)`。
- 首版 `4c6aef3`：orphan 12 轮通过；完整第 6 轮 B 的 `concurrent_process_child` 创建夹具返回 `CommitUnknown`，未单独发布这个中间状态。
- 终版 `70b83b9`：完整 10 轮、orphan 12 轮均零失败，额外单跑一次双树父子测试也通过。单树基线 exe 40.90 s（墙钟 40.916 s）；终版 Windows `cargo test` 内部 exe 42.52 s（约 +4.0%，含 Cargo 的总墙钟 43.296 s）。完整双树串行访问凭据，成对墙钟约 84–87 s。

## 锁与父子阶段

`OnceLock<NativeFixtureLock>` 首次触及本机夹具时调用 `File::lock()`；进程结束前静态保留文件及祖先句柄。路径来自 `SHGetFolderPathW(CSIDL_LOCAL_APPDATA)\pCryoxy-tests\pc03-native-fixture.lock`，不由环境、进程或工作树决定。从根逐段打开并检查，不跟随重解析点，拒绝硬链接和错误类型。锁文件不删除、不抢占、不需管理员。进程内 `RwLock<()>` 允许普通夹具的读锁并发；orphan 整前缀枚举及清理从准备到结束持写锁。

跨进程和重启子测试由父锁覆盖，均不再申请全机锁。跨进程父测试先按 `prepare → ready` 的顺序让各子进程初始化各自凭据，再发 `go` 让它们并发写入、提交、重开和校验；收到所有 `verified` 后依次发 `cleanup` 并等待退出。`FixtureChild` 的 Drop 对仍活着的子进程执行 kill + wait；unwind 先释放子进程守卫、后清理父夹具。未注入父测试 panic，也未验证父进程硬终止后的子进程处理。

## 逐轮退出码与耗时

A/B 单元为 `退出码 / 通过 / 失败 / 忽略 / libtest 耗时`；成对墙钟由并发驱动计量，基线单树仅有 A。原始输出及各组计数附后。

### 基线：双树及单树对照汇总

| 轮次 | A | B | 成对墙钟 |
|---|---|---|---:|
| orphan 01 | 0 / 1 / 0 / 0 / 0.31s | 0 / 1 / 0 / 0 / 0.52s | 0.696s |
| orphan 02 | 0 / 1 / 0 / 0 / 0.35s | 101 / 0 / 1 / 0 / 0.12s | 0.374s |
| orphan 03 | 0 / 1 / 0 / 0 / 0.30s | 101 / 0 / 1 / 0 / 0.10s | 0.336s |
| orphan 04 | 101 / 0 / 1 / 0 / 0.11s | 0 / 1 / 0 / 0 / 0.31s | 0.339s |
| orphan 05 | 101 / 0 / 1 / 0 / 0.15s | 0 / 1 / 0 / 0 / 0.35s | 0.385s |
| orphan 06 | 101 / 0 / 1 / 0 / 0.16s | 101 / 0 / 1 / 0 / 0.18s | 0.236s |
| orphan 07 | 0 / 1 / 0 / 0 / 0.37s | 101 / 0 / 1 / 0 / 0.15s | 0.393s |
| orphan 08 | 0 / 1 / 0 / 0 / 0.36s | 101 / 0 / 1 / 0 / 0.14s | 0.386s |
| orphan 09 | 101 / 0 / 1 / 0 / 0.18s | 101 / 0 / 1 / 0 / 0.21s | 0.240s |
| orphan 10 | 101 / 0 / 1 / 0 / 0.19s | 0 / 1 / 0 / 0 / 0.40s | 0.439s |
| orphan 11 | 0 / 1 / 0 / 0 / 0.43s | 101 / 0 / 1 / 0 / 0.19s | 0.454s |
| orphan 12 | 0 / 1 / 0 / 0 / 0.43s | 101 / 0 / 1 / 0 / 0.19s | 0.453s |
| full 01 | 0 / 21 / 0 / 5 / 100.09s | 101 / 20 / 1 / 5 / 99.99s | 100.141s |
| full 02 | 101 / 20 / 1 / 5 / 78.76s | 0 / 21 / 0 / 5 / 78.85s | 78.874s |
| full 03 | 101 / 20 / 1 / 5 / 79.13s | 0 / 21 / 0 / 5 / 79.31s | 79.445s |
| full 04 | 101 / 19 / 2 / 5 / 78.38s | 0 / 21 / 0 / 5 / 78.56s | 78.582s |
| full 05 | 101 / 20 / 1 / 5 / 77.24s | 101 / 20 / 1 / 5 / 76.60s | 77.256s |
| serial 01 | 0 / 21 / 0 / 5 / 40.90s | — | 40.916s |

### 首版：压力测试汇总（第 6 轮失败）

| 轮次 | A | B | 成对墙钟 |
|---|---|---|---:|
| orphan 01 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.46s | 0.647s |
| orphan 02 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.51s | 0.536s |
| orphan 03 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.53s | 0.568s |
| orphan 04 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.54s | 0.590s |
| orphan 05 | 0 / 1 / 0 / 0 / 0.28s | 0 / 1 / 0 / 0 / 0.50s | 0.563s |
| orphan 06 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.52s | 0.543s |
| orphan 07 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.49s | 0.547s |
| orphan 08 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.53s | 0.561s |
| orphan 09 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.51s | 0.540s |
| orphan 10 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.52s | 0.546s |
| orphan 11 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.52s | 0.564s |
| orphan 12 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.52s | 0.547s |
| full 01 | 0 / 21 / 0 / 5 / 41.92s | 0 / 21 / 0 / 5 / 82.62s | 82.641s |
| full 02 | 0 / 21 / 0 / 5 / 41.48s | 0 / 21 / 0 / 5 / 82.17s | 82.193s |
| full 03 | 0 / 21 / 0 / 5 / 41.62s | 0 / 21 / 0 / 5 / 82.03s | 82.059s |
| full 04 | 0 / 21 / 0 / 5 / 43.42s | 0 / 21 / 0 / 5 / 84.05s | 84.259s |
| full 05 | 0 / 21 / 0 / 5 / 40.92s | 0 / 21 / 0 / 5 / 80.86s | 80.935s |
| full 06 | 0 / 21 / 0 / 5 / 43.45s | 101 / 20 / 1 / 5 / 83.52s | 83.543s |
| full 07 | 0 / 21 / 0 / 5 / 41.57s | 0 / 21 / 0 / 5 / 81.83s | 81.853s |
| full 08 | 0 / 21 / 0 / 5 / 41.91s | 0 / 21 / 0 / 5 / 82.27s | 82.290s |
| full 09 | 0 / 21 / 0 / 5 / 41.48s | 0 / 21 / 0 / 5 / 81.66s | 81.683s |
| full 10 | 0 / 21 / 0 / 5 / 40.91s | 0 / 21 / 0 / 5 / 80.92s | 80.948s |

### 终版：双树压力汇总

| 轮次 | A | B | 成对墙钟 |
|---|---|---|---:|
| family 01 | 0 / 1 / 0 / 0 / 3.04s | 0 / 1 / 0 / 0 / 6.05s | 6.241s |
| orphan 01 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.51s | 0.535s |
| orphan 02 | 0 / 1 / 0 / 0 / 0.28s | 0 / 1 / 0 / 0 / 0.51s | 0.559s |
| orphan 03 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.52s | 0.546s |
| orphan 04 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.51s | 0.538s |
| orphan 05 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.51s | 0.540s |
| orphan 06 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.53s | 0.554s |
| orphan 07 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.55s | 0.588s |
| orphan 08 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.51s | 0.536s |
| orphan 09 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.51s | 0.541s |
| orphan 10 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.50s | 0.532s |
| orphan 11 | 0 / 1 / 0 / 0 / 0.26s | 0 / 1 / 0 / 0 / 0.49s | 0.540s |
| orphan 12 | 0 / 1 / 0 / 0 / 0.27s | 0 / 1 / 0 / 0 / 0.52s | 0.553s |
| full 01 | 0 / 21 / 0 / 5 / 43.18s | 0 / 21 / 0 / 5 / 85.28s | 85.310s |
| full 02 | 0 / 21 / 0 / 5 / 42.56s | 0 / 21 / 0 / 5 / 84.37s | 84.392s |
| full 03 | 0 / 21 / 0 / 5 / 42.68s | 0 / 21 / 0 / 5 / 84.45s | 84.473s |
| full 04 | 0 / 21 / 0 / 5 / 43.41s | 0 / 21 / 0 / 5 / 85.32s | 85.349s |
| full 05 | 0 / 21 / 0 / 5 / 43.09s | 0 / 21 / 0 / 5 / 84.78s | 84.848s |
| full 06 | 0 / 21 / 0 / 5 / 43.33s | 0 / 21 / 0 / 5 / 86.26s | 86.281s |
| full 07 | 0 / 21 / 0 / 5 / 44.44s | 0 / 21 / 0 / 5 / 86.87s | 86.902s |
| full 08 | 0 / 21 / 0 / 5 / 43.35s | 0 / 21 / 0 / 5 / 85.23s | 85.257s |
| full 09 | 0 / 21 / 0 / 5 / 42.98s | 0 / 21 / 0 / 5 / 84.70s | 84.730s |
| full 10 | 0 / 21 / 0 / 5 / 42.46s | 0 / 21 / 0 / 5 / 84.35s | 84.374s |

## 验证边界与发布后清理

Windows/WSL 测试、四目标严格 Clippy、`cargo fmt --all -- --check`、Git diff 与区间 Gitleaks 终版退出码均 0。探针正常退出前 B 等待 2465 ms，持锁者被 `Stop-Process -Id 23260 -Force` 结束后 B 可取得锁；进程内两个读锁重叠 50 ms。探针拒绝 junction 祖先、junction 锁目录、junction 锁位、锁文件硬链接、目录作锁文件；不访问凭据。未测统一门禁 7/7、W5 双账号、Android 真机或文件符号链接，未装依赖、未合项目 main。

项目 origin 原分支复核为 `70b83b9d227d0bb8e8c85a516350d3a7b2261262`。首次发布交接的共享提交 `8d4af4a8b4057af78ec5b3d62b73941d5ffdd45f` 已经 `env/git-sync.sh` 同步双远端并用 `git ls-remote --exit-code` 复核（均退出 0）。以下为发布后的清理结果：

```text
FINAL_CMDKEY_PC03=0
REPRO_TARGET_REMOVED=True
WORKTREE_REMOVE_EXIT=0
WSL_TARGET_REMOVE_EXIT=0
FIXED_LOCK_RETAINED=True
REWORK_EVIDENCE_SCRATCH_REMOVED=True
FINAL_WINDOWS_RUST_COUNT=0
FINAL_WSL_RUST_COUNT=0
AUTHOR_TREE_PRESERVED_AND_CLEAN=True
CLEANUP_EXIT=0
```

## 命令与原始输出


### 基线：建立复现树与离线编译

```text
git -C C:\Users\Zhn_X\source\pCryoxy worktree add --detach C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro 81cfce7
Preparing worktree (detached HEAD 81cfce7)
HEAD is now at 81cfce7 [PC-00b-gate1] docs: 说明旧锁切换与探针取证时点
WORKTREE_ADD_EXIT=0
[2026-12-06T10:58:10.7688612+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1 : cargo test -p secure-store --locked --offline --no-run
首个编排调用的 Tee-Object 将 -Variable 与 -FilePath 共用，参数绑定失败；未开始测试，修正记录方式后重跑。
[2026-12-06T10:58:59.5812158+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1 : cargo test -p secure-store --locked --offline --no-run
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.41s
  Executable unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)
CARGO_EXIT=0
[2026-12-06T10:59:00.3240094+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro : cargo test -p secure-store --locked --offline --no-run
   Compiling proc-macro2 v1.0.107
   Compiling unicode-ident v1.0.27
   Compiling quote v1.0.47
   Compiling version_check v0.9.5
   Compiling typenum v1.20.1
   Compiling cfg-if v1.0.5
   Compiling stable_deref_trait v1.2.1
   Compiling utf_types v1.0.0
   Compiling litemap v0.8.3
   Compiling writeable v0.6.4
   Compiling icu_normalizer_data v2.4.0
   Compiling icu_properties_data v2.4.0
   Compiling subtle v2.6.1
   Compiling smallvec v1.16.6
   Compiling cpufeatures v0.2.17
   Compiling serde_core v1.0.229
   Compiling getrandom v0.2.17
   Compiling serde v1.0.229
   Compiling opaque-debug v0.3.1
   Compiling utf8_iter v1.1.0
   Compiling rand_core v0.6.4
   Compiling zeroize v1.8.2
   Compiling getrandom v0.3.4
   Compiling generic-array v0.14.7
   Compiling windows-link v0.2.1
   Compiling windows-sys v0.61.2
   Compiling crypto-common v0.1.7
   Compiling inout v0.1.4
   Compiling block-buffer v0.10.4
   Compiling syn v3.0.10
   Compiling universal-hash v0.5.1
   Compiling aead v0.5.2
   Compiling cipher v0.4.4
   Compiling digest v0.10.7
   Compiling polyval v0.6.2
   Compiling aes v0.8.4
   Compiling ctr v0.9.2
   Compiling hmac v0.12.1
   Compiling sha2 v0.10.9
   Compiling ghash v0.5.1
   Compiling aes-gcm v0.10.3
   Compiling synstructure v0.14.0
   Compiling zerofrom-derive v0.1.8
   Compiling yoke-derive v0.8.4
   Compiling zerovec-derive v0.11.7
   Compiling displaydoc v0.2.7
   Compiling serde_derive v1.0.229
   Compiling zerofrom v0.1.8
   Compiling yoke v0.8.4
   Compiling zerotrie v0.2.5
   Compiling zerovec v0.11.9
   Compiling tinystr v0.8.5
   Compiling potential_utf v0.1.6
   Compiling icu_collections v2.4.0
   Compiling icu_locale_core v2.4.0
   Compiling icu_provider v2.4.0
   Compiling icu_properties v2.4.0
   Compiling icu_normalizer v2.4.0
   Compiling idna_adapter v1.2.2
   Compiling idna v1.1.0
   Compiling core-ir v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\crates\core-ir)
   Compiling plugin-sdk v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\crates\plugin-sdk)
   Compiling secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\crates\secure-store)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 21.77s
  Executable unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)
CARGO_EXIT=0
```

### 基线：双树及单树对照原文

```text
A=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe B=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe cwd=<each worktree>\crates\secure-store
orphan before: cmdkey /list pc03=0
orphan 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.31s


orphan 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 01 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.31s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.696s
orphan 02 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.35s


orphan 02 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (29092) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.12s


orphan 02 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 02 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (29092) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 02 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 02 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 02 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.12s
orphan 02 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.35s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.12s pair=0.374s
orphan 03 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.30s


orphan 03 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (31700) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.10s


orphan 03 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 03 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (31700) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 03 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 03 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 03 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.10s
orphan 03 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.30s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.10s pair=0.336s
orphan 04 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (26528) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.11s


orphan 04 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 04 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (26528) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 04 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 04 A: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 04 A: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.11s
orphan 04 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.31s


orphan 04 A=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.11s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.31s pair=0.339s
orphan 05 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (16440) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.15s


orphan 05 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 05 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (16440) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 05 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 05 A: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 05 A: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.15s
orphan 05 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.35s


orphan 05 A=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.15s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.35s pair=0.385s
orphan 06 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (13448) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.16s


orphan 06 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 06 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (13448) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 06 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 06 A: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 06 A: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.16s
orphan 06 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (32164) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.18s


orphan 06 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 06 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (32164) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 06 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 06 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 06 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.18s
orphan 06 A=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.16s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.18s pair=0.236s
orphan 07 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.37s


orphan 07 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (25824) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.15s


orphan 07 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 07 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (25824) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 07 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 07 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 07 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.15s
orphan 07 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.37s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.15s pair=0.393s
orphan 08 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.36s


orphan 08 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (1752) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.14s


orphan 08 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 08 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (1752) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 08 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 08 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 08 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.14s
orphan 08 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.36s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.14s pair=0.386s
orphan 09 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (25540) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.18s


orphan 09 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 09 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (25540) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 09 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 09 A: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 09 A: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.18s
orphan 09 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (16172) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.21s


orphan 09 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 09 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (16172) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 09 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 09 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 09 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.21s
orphan 09 A=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.18s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.21s pair=0.240s
orphan 10 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (32284) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s


orphan 10 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 10 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (32284) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 10 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 10 A: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 10 A: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s
orphan 10 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.40s


orphan 10 A=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.40s pair=0.439s
orphan 11 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.43s


orphan 11 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (8900) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s


orphan 11 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 11 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (8900) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 11 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 11 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 11 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s
orphan 11 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.43s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s pair=0.454s
orphan 12 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.43s


orphan 12 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=101

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (11988) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s


orphan 12 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
orphan 12 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (11988) panicked at crates\secure-store\src\tests.rs:1073:5:
orphan 12 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
orphan 12 B: note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
orphan 12 B: test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s
orphan 12 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.43s | B=101 test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.19s pair=0.453s
orphan after: cmdkey /list pc03=0
full before: cmdkey /list pc03=0
full 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 100.09s


full 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (31044) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 99.99s


full 01 B: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
full 01 B: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (31044) panicked at crates\secure-store\src\tests.rs:1073:5:
full 01 B: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
full 01 B: test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 99.99s
full 01 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 100.09s | B=101 test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 99.99s pair=100.141s
full 02 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (11464) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.76s


full 02 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
full 02 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (11464) panicked at crates\secure-store\src\tests.rs:1073:5:
full 02 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
full 02 A: test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.76s
full 02 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.85s


full 02 A=101 test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.76s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.85s pair=78.874s
full 03 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (32512) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 79.13s


full 03 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
full 03 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (32512) panicked at crates\secure-store\src\tests.rs:1073:5:
full 03 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
full 03 A: test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 79.13s
full 03 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 79.31s


full 03 A=101 test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 79.13s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 79.31s pair=79.445s
full 04 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... FAILED
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED

failures:

---- tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup stdout ----

thread 'tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup' (26892) panicked at crates\secure-store\src\tests.rs:633:9:
child status: exit code: 101

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (17792) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()


failures:
    tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 19 passed; 2 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.38s


full 04 A: test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... FAILED
full 04 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
full 04 A: thread 'tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup' (26892) panicked at crates\secure-store\src\tests.rs:633:9:
full 04 A: child status: exit code: 101
full 04 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (17792) panicked at crates\secure-store\src\tests.rs:1073:5:
full 04 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
full 04 A: test result: FAILED. 19 passed; 2 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.38s
full 04 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.56s


full 04 A=101 test result: FAILED. 19 passed; 2 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.38s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 78.56s pair=78.582s
full 05 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

failures:

---- tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis stdout ----

thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (13472) panicked at crates\secure-store\src\tests.rs:1073:5:
assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
            PREFIX).unwrap().is_empty()


failures:
    tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis

test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 77.24s


full 05 A: test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... FAILED
full 05 A: thread 'tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis' (13472) panicked at crates\secure-store\src\tests.rs:1073:5:
full 05 A: assertion failed: crate::windows::diagnose_orphan_master_keys_with_prefix(&both_roots,
full 05 A: test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 77.24s
full 05 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... FAILED
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

failures:

---- tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision stdout ----

thread 'tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision' (276) panicked at crates\secure-store\src\tests.rs:741:5:
assertion `left == right` failed
  left: None
 right: Some(KeyUnavailable)


failures:
    tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision

test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 76.60s


full 05 B: test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... FAILED
full 05 B: thread 'tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision' (276) panicked at crates\secure-store\src\tests.rs:741:5:
full 05 B: assertion `left == right` failed
full 05 B:   left: None
full 05 B:  right: Some(KeyUnavailable)
full 05 B: test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 76.60s
full 05 A=101 test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 77.24s | B=101 test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 76.60s pair=77.256s
full after: cmdkey /list pc03=0
serial before: cmdkey /list pc03=0
serial 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 40.90s


serial 01 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 40.90s pair=40.916s
serial after: cmdkey /list pc03=0
BASELINE_PARALLEL_FAILING_PROCESSES=19
```

### 首版：提交前格式和 Windows Clippy

```text
[2026-12-06T11:07:38.9502316+08:00] cargo fmt -p secure-store
EXIT=0 wall=0.430s
[2026-12-06T11:07:39.5148725+08:00] cargo fmt --all -- --check
EXIT=0 wall=0.670s
[2026-12-06T11:07:40.3092542+08:00] cargo clippy -p secure-store --all-targets --all-features --locked --offline --target x86_64-pc-windows-msvc -- -D warnings
    Checking typenum v1.20.1
    Checking cfg-if v1.0.5
    Checking stable_deref_trait v1.2.1
    Checking utf_types v1.0.0
    Checking writeable v0.6.4
    Checking litemap v0.8.3
    Checking subtle v2.6.1
    Checking cpufeatures v0.2.17
    Checking smallvec v1.16.6
   Compiling icu_properties_data v2.4.0
   Compiling icu_normalizer_data v2.4.0
   Compiling serde_core v1.0.229
   Compiling generic-array v0.14.7
    Checking zeroize v1.8.2
    Checking opaque-debug v0.3.1
    Checking zerofrom v0.1.8
    Checking getrandom v0.2.17
   Compiling serde v1.0.229
   Compiling getrandom v0.3.4
    Checking windows-link v0.2.1
    Checking utf8_iter v1.1.0
    Checking yoke v0.8.4
    Checking rand_core v0.6.4
    Checking windows-sys v0.61.2
    Checking zerovec v0.11.9
    Checking zerotrie v0.2.5
    Checking crypto-common v0.1.7
    Checking inout v0.1.4
    Checking block-buffer v0.10.4
    Checking universal-hash v0.5.1
    Checking aead v0.5.2
    Checking cipher v0.4.4
    Checking tinystr v0.8.5
    Checking potential_utf v0.1.6
    Checking digest v0.10.7
    Checking polyval v0.6.2
    Checking icu_collections v2.4.0
    Checking aes v0.8.4
    Checking ctr v0.9.2
    Checking icu_locale_core v2.4.0
    Checking sha2 v0.10.9
    Checking hmac v0.12.1
    Checking ghash v0.5.1
    Checking aes-gcm v0.10.3
    Checking icu_provider v2.4.0
    Checking icu_properties v2.4.0
    Checking icu_normalizer v2.4.0
    Checking idna_adapter v1.2.2
    Checking idna v1.1.0
    Checking core-ir v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\core-ir)
    Checking plugin-sdk v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\plugin-sdk)
    Checking secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\secure-store)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 6.27s
EXIT=0 wall=6.533s
[2026-12-06T11:07:46.8447841+08:00] git diff --check
EXIT=0 wall=0.085s
[2026-12-06T11:07:46.9311124+08:00] git diff --stat 53bda7d..HEAD
 crates/secure-store/src/tests.rs | 196 ++++++++++++++++++++++++++++++++++-----
 docs/02-任务卡总表.md            |   1 +
 docs/BUILD.md                    |   8 ++
 tools/check-all                  |  25 ++++-
 tools/check-all.ps1              |  37 +++++---
 5 files changed, 228 insertions(+), 39 deletions(-)
EXIT=0 wall=0.104s
[2026-12-06T11:07:47.0363255+08:00] git diff --stat
 crates/secure-store/src/tests.rs | 198 ++++++++++++++++++++++++---------------
 docs/BUILD.md                    |   6 +-
 2 files changed, 126 insertions(+), 78 deletions(-)
EXIT=0 wall=0.076s
```

### 首版：追加提交、编译及扫描

```text
[2026-12-06T11:08:10.0008866+08:00] git fetch origin
"C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe" store: line 1: C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe: No such file or directory
EXIT=0 wall=1.530s
FETCHED_ORIGIN_MAIN=53bda7d64776cc42fd26d32d5603eda42b7283f4
[2026-12-06T11:08:11.6535114+08:00] git add -- crates\secure-store\src\tests.rs
EXIT=0 wall=0.068s
[2026-12-06T11:08:11.7233338+08:00] git add -- docs\BUILD.md
EXIT=0 wall=0.062s
[2026-12-06T11:08:11.7866023+08:00] git diff --cached --stat
 crates/secure-store/src/tests.rs | 198 ++++++++++++++++++++++++---------------
 docs/BUILD.md                    |   6 +-
 2 files changed, 126 insertions(+), 78 deletions(-)
EXIT=0 wall=0.065s
[2026-12-06T11:08:11.8527374+08:00] git diff --cached --check
EXIT=0 wall=0.086s
[2026-12-06T11:08:11.9397883+08:00] gitleaks git --log-opts="53bda7d..HEAD" --no-banner .
11:08AM INF Unknown SCM platform. Use --platform to include links in findings. host=gitee.com
11:08AM INF 2 commits scanned.
11:08AM INF scanned ~11813 bytes (11.81 KB) in 210ms
11:08AM INF no leaks found
EXIT=0 wall=0.479s
[2026-12-06T11:08:12.4201571+08:00] git commit [PC-00b-gate1] fix: 按进程序列化 Windows 凭据测试
[agent/copilot/pc00b-gate1 4c6aef3] [PC-00b-gate1] fix: 按进程序列化 Windows 凭据测试
 2 files changed, 126 insertions(+), 78 deletions(-)
EXIT=0 wall=0.266s
REWORK_HEAD=4c6aef3c76708f3b925750491432682bb014bb86
[2026-12-06T11:08:12.7524554+08:00] git status --short --untracked-files=no
EXIT=0 wall=0.069s
[2026-12-06T11:08:12.8228847+08:00] git log --oneline -1
4c6aef3 [PC-00b-gate1] fix: 按进程序列化 Windows 凭据测试
EXIT=0 wall=0.064s
[2026-12-06T11:08:12.8873230+08:00] git -C C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro checkout --detach 4c6aef3c76708f3b925750491432682bb014bb86
Previous HEAD position was 81cfce7 [PC-00b-gate1] docs: 说明旧锁切换与探针取证时点
HEAD is now at 4c6aef3 [PC-00b-gate1] fix: 按进程序列化 Windows 凭据测试
EXIT=0 wall=0.290s
[2026-12-06T11:08:13.1788484+08:00] git diff --stat 53bda7d..HEAD
 crates/secure-store/src/tests.rs | 322 +++++++++++++++++++++++++++++++--------
 docs/02-任务卡总表.md            |   1 +
 docs/BUILD.md                    |  10 ++
 tools/check-all                  |  25 ++-
 tools/check-all.ps1              |  37 +++--
 5 files changed, 316 insertions(+), 79 deletions(-)
EXIT=0 wall=0.077s
[2026-12-06T11:08:13.2564404+08:00] git diff --check 53bda7d..HEAD
EXIT=0 wall=0.069s
[2026-12-06T11:08:13.3260128+08:00] gitleaks git --log-opts="53bda7d..HEAD" --no-banner .
11:08AM INF Unknown SCM platform. Use --platform to include links in findings. host=gitee.com
11:08AM INF 3 commits scanned.
11:08AM INF scanned ~18726 bytes (18.73 KB) in 209ms
11:08AM INF no leaks found
EXIT=0 wall=0.434s
[2026-12-06T11:08:15.6371563+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1 : cargo test -p secure-store --locked --offline --no-run
   Compiling secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\secure-store)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.44s
  Executable unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)
CARGO_EXIT=0
[2026-12-06T11:08:18.3061931+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro : cargo test -p secure-store --locked --offline --no-run
   Compiling secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\crates\secure-store)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.18s
  Executable unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)
CARGO_EXIT=0
STRESS_EXIT=1
```

### 首版：压力测试原文（第 6 轮失败）

```text
A=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe B=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe cwd=<each worktree>\crates\secure-store
orphan before: cmdkey /list pc03=0
orphan 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.46s


orphan 01 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.46s pair=0.647s
orphan 02 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 02 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 02 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.536s
orphan 03 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 03 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.53s


orphan 03 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.53s pair=0.568s
orphan 04 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 04 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.54s


orphan 04 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.54s pair=0.590s
orphan 05 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.28s


orphan 05 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.50s


orphan 05 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.28s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.50s pair=0.563s
orphan 06 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 06 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 06 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.543s
orphan 07 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 07 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.49s


orphan 07 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.49s pair=0.547s
orphan 08 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 08 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.53s


orphan 08 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.53s pair=0.561s
orphan 09 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 09 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 09 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.540s
orphan 10 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 10 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 10 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.546s
orphan 11 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 11 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 11 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.564s
orphan 12 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 12 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 12 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.547s
orphan after: cmdkey /list pc03=0
full before: cmdkey /list pc03=0
full 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.92s


full 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.62s


full 01 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.92s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.62s pair=82.641s
full 02 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.48s


full 02 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.17s


full 02 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.48s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.17s pair=82.193s
full 03 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.62s


full 03 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_parallel_candidates_remain_independent ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.03s


full 03 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.62s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.03s pair=82.059s
full 04 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.42s


full 04 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded has been running for over 60 seconds
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::actual_junction_ancestor_is_refused has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::authenticated_tamper_and_version_substitution_are_rejected has been running for over 60 seconds
test tests::failed_initialization_rolls_back_written_master_and_marker has been running for over 60 seconds
test tests::independent_candidates_do_not_overwrite_old_versions has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::real_immutable_destination_collision_is_unknown_without_overwrite has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.05s


full 04 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.42s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.05s pair=84.259s
full 05 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 40.92s


full 05 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_parallel_candidates_remain_independent ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded has been running for over 60 seconds
test tests::actual_junction_ancestor_is_refused has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::authenticated_tamper_and_version_substitution_are_rejected has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::failed_initialization_rolls_back_written_master_and_marker has been running for over 60 seconds
test tests::independent_candidates_do_not_overwrite_old_versions has been running for over 60 seconds
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 80.86s


full 05 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 40.92s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 80.86s pair=80.935s
full 06 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.45s


full 06 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=101

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

thread 'tests::concurrent_process_child' (15312) panicked at crates\secure-store\src\tests.rs:339:75:
called `Result::unwrap()` on an `Err` value: CommitUnknown
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... FAILED

failures:

---- tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup stdout ----

thread 'tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup' (27560) panicked at crates\secure-store\src\tests.rs:677:9:
child status: exit code: 101


failures:
    tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup

test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 83.52s


full 06 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.45s | B=101 test result: FAILED. 20 passed; 1 failed; 5 ignored; 0 measured; 0 filtered out; finished in 83.52s pair=83.543s
full 07 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.57s


full 07 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 81.83s


full 07 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.57s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 81.83s pair=81.853s
full 08 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.91s


full 08 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_parallel_candidates_remain_independent ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.27s


full 08 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.91s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 82.27s pair=82.290s
full 09 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.48s


full 09 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 81.66s


full 09 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 41.48s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 81.66s pair=81.683s
full 10 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 40.91s


full 10 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 80.92s


full 10 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 40.91s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 80.92s pair=80.948s
full after: cmdkey /list pc03=0
REWORK_PARALLEL_FAILING_PROCESSES=1
```

### 终版：提交前格式和 Windows Clippy

```text
[2026-12-06T11:23:03.1330618+08:00] cargo fmt -p secure-store
EXIT=0
[2026-12-06T11:23:03.7163981+08:00] cargo fmt --all -- --check
EXIT=0
[2026-12-06T11:23:04.5107840+08:00] cargo clippy -p secure-store --all-targets --all-features --locked --offline --target x86_64-pc-windows-msvc -- -D warnings
    Checking secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\secure-store)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.82s
EXIT=0
[2026-12-06T11:23:05.5600309+08:00] git diff --check
EXIT=0
[2026-12-06T11:23:05.6433440+08:00] git diff --stat 53bda7d..HEAD
 crates/secure-store/src/tests.rs | 322 +++++++++++++++++++++++++++++++--------
 docs/02-任务卡总表.md            |   1 +
 docs/BUILD.md                    |  10 ++
 tools/check-all                  |  25 ++-
 tools/check-all.ps1              |  37 +++--
 5 files changed, 316 insertions(+), 79 deletions(-)
EXIT=0
[2026-12-06T11:23:05.7072632+08:00] git diff --stat
 crates/secure-store/src/tests.rs | 87 +++++++++++++++++++++++++---------------
 docs/BUILD.md                    |  2 +-
 2 files changed, 56 insertions(+), 33 deletions(-)
EXIT=0
FINAL_PRECOMMIT_EXIT=0
```

### 终版：追加提交、扫描、双树编译及 Windows 串行 cargo test

```text
[2026-12-06T11:23:09.4725601+08:00] git fetch origin
"C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe" store: line 1: C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe: No such file or directory
EXIT=0 wall=1.421s
FETCHED_ORIGIN_MAIN=53bda7d64776cc42fd26d32d5603eda42b7283f4
[2026-12-06T11:23:11.0219436+08:00] git add -- crates\secure-store\src\tests.rs
EXIT=0 wall=0.093s
[2026-12-06T11:23:11.1166756+08:00] git add -- docs\BUILD.md
EXIT=0 wall=0.066s
[2026-12-06T11:23:11.1830735+08:00] git diff --cached --stat
 crates/secure-store/src/tests.rs | 87 +++++++++++++++++++++++++---------------
 docs/BUILD.md                    |  2 +-
 2 files changed, 56 insertions(+), 33 deletions(-)
EXIT=0 wall=0.069s
[2026-12-06T11:23:11.2526471+08:00] git diff --cached --check
EXIT=0 wall=0.076s
[2026-12-06T11:23:11.3293684+08:00] gitleaks git --log-opts="53bda7d..HEAD" --no-banner .
11:23AM INF Unknown SCM platform. Use --platform to include links in findings. host=gitee.com
11:23AM INF 3 commits scanned.
11:23AM INF scanned ~18726 bytes (18.73 KB) in 216ms
11:23AM INF no leaks found
EXIT=0 wall=0.491s
[2026-12-06T11:23:11.8218930+08:00] git commit [PC-00b-gate1] fix: 分离跨进程测试的凭据创建与并发提交
[agent/copilot/pc00b-gate1 70b83b9] [PC-00b-gate1] fix: 分离跨进程测试的凭据创建与并发提交
 2 files changed, 56 insertions(+), 33 deletions(-)
EXIT=0 wall=0.256s
FINAL_HEAD=70b83b9d227d0bb8e8c85a516350d3a7b2261262
[2026-12-06T11:23:12.1369767+08:00] git status --short --untracked-files=no
EXIT=0 wall=0.074s
[2026-12-06T11:23:12.2117808+08:00] git log --oneline -2
70b83b9 [PC-00b-gate1] fix: 分离跨进程测试的凭据创建与并发提交
4c6aef3 [PC-00b-gate1] fix: 按进程序列化 Windows 凭据测试
EXIT=0 wall=0.101s
[2026-12-06T11:23:12.3132991+08:00] git -C C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro checkout --detach 70b83b9d227d0bb8e8c85a516350d3a7b2261262
Previous HEAD position was 4c6aef3 [PC-00b-gate1] fix: 按进程序列化 Windows 凭据测试
HEAD is now at 70b83b9 [PC-00b-gate1] fix: 分离跨进程测试的凭据创建与并发提交
EXIT=0 wall=0.153s
[2026-12-06T11:23:12.4669985+08:00] git diff --stat 53bda7d..HEAD
 crates/secure-store/src/tests.rs | 397 ++++++++++++++++++++++++++++++---------
 docs/02-任务卡总表.md            |   1 +
 docs/BUILD.md                    |  10 +
 tools/check-all                  |  25 ++-
 tools/check-all.ps1              |  37 ++--
 5 files changed, 365 insertions(+), 105 deletions(-)
EXIT=0 wall=0.064s
[2026-12-06T11:23:12.5320089+08:00] git diff --check 53bda7d..HEAD
EXIT=0 wall=0.086s
[2026-12-06T11:23:12.6194519+08:00] gitleaks git --log-opts="53bda7d..HEAD" --no-banner .
11:23AM INF Unknown SCM platform. Use --platform to include links in findings. host=gitee.com
11:23AM INF 4 commits scanned.
11:23AM INF scanned ~21246 bytes (21.25 KB) in 218ms
11:23AM INF no leaks found
EXIT=0 wall=0.438s
[2026-12-06T11:23:13.1953871+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1 : cargo test -p secure-store --locked --offline --no-run
   Compiling secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\secure-store)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.17s
  Executable unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)
CARGO_EXIT=0
[2026-12-06T11:23:15.5742460+08:00] C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro : cargo test -p secure-store --locked --offline --no-run
   Compiling secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\crates\secure-store)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.41s
  Executable unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)
CARGO_EXIT=0
STRESS_EXIT=0
Windows cargo test before: cmdkey /list pc03=0
[2026-12-06T11:38:36.5088906+08:00] cargo test -p secure-store --locked --offline
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.37s
     Running unittests src\lib.rs (target\debug\build\secure-store/0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe)

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.52s

   Doc-tests secure_store

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

EXIT=0 wall=43.296s
Windows cargo test after: cmdkey /list pc03=0
```

### 终版：双树压力原文

```text
A=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe B=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe cwd=<each worktree>\crates\secure-store
family before: cmdkey /list pc03=0
family 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup
exit=0

running 1 test
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 3.04s


family 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup
exit=0

running 1 test
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 6.05s


family 01 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 3.04s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 6.05s pair=6.241s
family after: cmdkey /list pc03=0
orphan before: cmdkey /list pc03=0
orphan 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 01 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.535s
orphan 02 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.28s


orphan 02 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 02 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.28s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.559s
orphan 03 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 03 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 03 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.546s
orphan 04 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 04 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 04 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.538s
orphan 05 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 05 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 05 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.540s
orphan 06 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 06 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.53s


orphan 06 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.53s pair=0.554s
orphan 07 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 07 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.55s


orphan 07 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.55s pair=0.588s
orphan 08 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 08 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 08 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.536s
orphan 09 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 09 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s


orphan 09 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.51s pair=0.541s
orphan 10 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 10 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.50s


orphan 10 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.50s pair=0.532s
orphan 11 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s


orphan 11 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.49s


orphan 11 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.26s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.49s pair=0.540s
orphan 12 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s


orphan 12 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis
exit=0

running 1 test
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s


orphan 12 A=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.27s | B=0 test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.52s pair=0.553s
orphan after: cmdkey /list pc03=0
full before: cmdkey /list pc03=0
full 01 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.18s


full 01 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::real_parallel_candidates_remain_independent ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_junction_ancestor_is_refused ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 85.28s


full 01 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.18s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 85.28s pair=85.310s
full 02 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.56s


full 02 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::real_parallel_candidates_remain_independent ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.37s


full 02 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.56s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.37s pair=84.392s
full 03 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_junction_ancestor_is_refused ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.68s


full 03 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.45s


full 03 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.68s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.45s pair=84.473s
full 04 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.41s


full 04 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded has been running for over 60 seconds
test tests::actual_junction_ancestor_is_refused has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::authenticated_tamper_and_version_substitution_are_rejected has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::failed_initialization_rolls_back_written_master_and_marker has been running for over 60 seconds
test tests::independent_candidates_do_not_overwrite_old_versions has been running for over 60 seconds
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 85.32s


full 04 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.41s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 85.32s pair=85.349s
full 05 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.09s


full 05 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.78s


full 05 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.09s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.78s pair=84.848s
full 06 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.33s


full 06 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded has been running for over 60 seconds
test tests::actual_junction_ancestor_is_refused has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::authenticated_tamper_and_version_substitution_are_rejected has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::failed_initialization_rolls_back_written_master_and_marker has been running for over 60 seconds
test tests::independent_candidates_do_not_overwrite_old_versions has been running for over 60 seconds
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock has been running for over 60 seconds
test tests::real_immutable_destination_collision_is_unknown_without_overwrite has been running for over 60 seconds
test tests::real_parallel_candidates_remain_independent has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 86.26s


full 06 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.33s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 86.26s pair=86.281s
full 07 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 44.44s


full 07 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded has been running for over 60 seconds
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::actual_junction_ancestor_is_refused has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::authenticated_tamper_and_version_substitution_are_rejected has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::failed_initialization_rolls_back_written_master_and_marker has been running for over 60 seconds
test tests::independent_candidates_do_not_overwrite_old_versions has been running for over 60 seconds
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::real_immutable_destination_collision_is_unknown_without_overwrite has been running for over 60 seconds
test tests::real_parallel_candidates_remain_independent has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 86.87s


full 07 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 44.44s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 86.87s pair=86.902s
full 08 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.35s


full 08 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 85.23s


full 08 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 43.35s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 85.23s pair=85.257s
full 09 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.98s


full 09 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded has been running for over 60 seconds
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup has been running for over 60 seconds
test tests::actual_junction_ancestor_is_refused has been running for over 60 seconds
test tests::actual_windows_large_secret_restart_hmac_and_staging has been running for over 60 seconds
test tests::ambiguous_paths_and_unprotected_directories_are_refused has been running for over 60 seconds
test tests::authenticated_tamper_and_version_substitution_are_rejected has been running for over 60 seconds
test tests::concurrent_distinct_provisioning_preserves_all_live_keys has been running for over 60 seconds
test tests::failed_initialization_rolls_back_written_master_and_marker has been running for over 60 seconds
test tests::independent_candidates_do_not_overwrite_old_versions has been running for over 60 seconds
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.70s


full 09 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.98s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.70s pair=84.730s
full 10 A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.46s


full 10 B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe
exit=0

running 26 tests
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test tests::concurrent_process_child ... ignored, spawned and joined by the cross-process parent
test tests::native_fixture_lock_probe ... ignored, manual cross-worktree lock probe; does not access credentials
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::envelope_authenticates_header_and_content ... ok
test tests::restart_child ... ignored, spawned with isolated assets by the restart test
test tests::panicking_consumer_does_not_poison_vault_or_hold_a_global_lock ... ok
test tests::real_immutable_destination_collision_is_unknown_without_overwrite ... ok
test tests::w5_read_foreign ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::w5_write_own ... ignored, W5 only; invoked explicitly by run-xacct.ps1
test tests::restore_version_is_authenticated_and_discards_only_unpublished_state ... ok
test tests::real_parallel_candidates_remain_independent ... ok
test tests::failed_initialization_rolls_back_written_master_and_marker ... ok
test tests::actual_ancestor_rename_is_blocked_while_guarded ... ok
test tests::actual_junction_ancestor_is_refused ... ok
test tests::ambiguous_paths_and_unprotected_directories_are_refused ... ok
test tests::missing_master_key_preserves_old_ciphertext_and_does_not_reprovision ... ok
test tests::authenticated_tamper_and_version_substitution_are_rejected ... ok
test tests::actual_windows_large_secret_restart_hmac_and_staging ... ok
test tests::token_rotation_publishes_new_token_without_overwriting_previous_version ... ok
test tests::independent_candidates_do_not_overwrite_old_versions ... ok
test tests::concurrent_distinct_provisioning_preserves_all_live_keys ... ok
test tests::orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis ... ok
test tests::actual_cross_process_provisioning_and_commits_survive_test_cleanup ... ok
test tests::native_create_delete_distinct_targets_keep_new_credentials has been running for over 60 seconds
test tests::native_create_delete_distinct_targets_keep_new_credentials ... ok

test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.35s


full 10 A=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 42.46s | B=0 test result: ok. 21 passed; 0 failed; 5 ignored; 0 measured; 0 filtered out; finished in 84.35s pair=84.374s
full after: cmdkey /list pc03=0
FINAL_PARALLEL_FAILING_PROCESSES=0
```

### 终版：探针时间戳、拒绝路径与 Stop-Process 原文

```text
probe before: cmdkey /list pc03=0
normal-owner/A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=exclusive PC03_FIXTURE_LOCK_SECONDS=3 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-0 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-0 REJECT_ROOT=None
normal-owner/A 
normal-owner/A running 1 test
normal-owner/A pc03-lock wait exclusive 1796528365249
normal-owner/A pc03-lock acquire exclusive 1796528365254
normal-owner/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=exclusive PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=None
normal-owner/B 
normal-owner/B running 1 test
normal-owner/B pc03-lock wait exclusive 1796528365792
normal-owner/A pc03-lock exit exclusive 1796528368255
normal-owner/A test tests::native_fixture_lock_probe ... ok
normal-owner/A 
normal-owner/A test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 3.01s
normal-owner/A 
normal-owner/B pc03-lock acquire exclusive 1796528368257
normal-owner/B pc03-lock exit exclusive 1796528368257
normal-owner/B test tests::native_fixture_lock_probe ... ok
normal-owner/B 
normal-owner/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 2.47s
normal-owner/B 
normal-owner/A EXIT=0
normal-owner/B EXIT=0
normal-owner PASS blocked=2465ms since exit marker or stop request=2ms
terminated-owner/A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=exclusive PC03_FIXTURE_LOCK_SECONDS=60 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-0 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-0 REJECT_ROOT=None
terminated-owner/A 
terminated-owner/A running 1 test
terminated-owner/A pc03-lock wait exclusive 1796528368731
terminated-owner/A pc03-lock acquire exclusive 1796528368735
terminated-owner/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=exclusive PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=None
terminated-owner/B 
terminated-owner/B running 1 test
terminated-owner/B pc03-lock wait exclusive 1796528369224
terminated-owner stop request timestamp=1796528369475
terminated-owner/B pc03-lock acquire exclusive 1796528369759
terminated-owner/B pc03-lock exit exclusive 1796528369759
terminated-owner/B test tests::native_fixture_lock_probe ... ok
terminated-owner/B 
terminated-owner/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.54s
terminated-owner/B 
pwsh $ Stop-Process -Id 23260 -Force -ErrorAction Stop EXIT=0

terminated-owner/A EXIT=4294967295
terminated-owner/B EXIT=0
terminated-owner PASS blocked=535ms since exit marker or stop request=284ms
after-normal-exit/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=exclusive PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=None
after-normal-exit/B 
after-normal-exit/B running 1 test
after-normal-exit/B pc03-lock wait exclusive 1796528370299
after-normal-exit/B pc03-lock acquire exclusive 1796528370303
after-normal-exit/B pc03-lock exit exclusive 1796528370303
after-normal-exit/B test tests::native_fixture_lock_probe ... ok
after-normal-exit/B 
after-normal-exit/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.00s
after-normal-exit/B 
after-normal-exit/B EXIT=0
after-normal-exit PASS wait=4ms
thread-readers/A $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=local-shared PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-0 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-0 REJECT_ROOT=None
thread-readers/A 
thread-readers/A running 1 test
thread-readers/A pc03-lock acquire reader-a 1796528370841
thread-readers/A pc03-lock acquire reader-b 1796528370841
thread-readers/A pc03-lock release reader-b 1796528370891
thread-readers/A pc03-lock release reader-a 1796528370891
thread-readers/A test tests::native_fixture_lock_probe ... ok
thread-readers/A 
thread-readers/A test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.06s
thread-readers/A 
thread-readers/A EXIT=0
thread-readers PASS overlap=50ms
junction: C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\ancestor-junction -> C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\untouched-target
pwsh $ $ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path $env:GATE_JUNCTION -Target $env:GATE_JUNCTION_TARGET | Select-Object -ExpandProperty LinkType EXIT=0
Junction

junction-ancestor/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=reject-path PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\ancestor-junction\lockdir
junction-ancestor/B 
junction-ancestor/B running 1 test
junction-ancestor/B pc03-lock rejected (unsafe native fixture lock path)
junction-ancestor/B test tests::native_fixture_lock_probe ... ok
junction-ancestor/B 
junction-ancestor/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.00s
junction-ancestor/B 
junction-ancestor/B EXIT=0
junction: C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\lockdir-junction -> C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\untouched-target
pwsh $ $ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path $env:GATE_JUNCTION -Target $env:GATE_JUNCTION_TARGET | Select-Object -ExpandProperty LinkType EXIT=0
Junction

junction-lock-directory/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=reject-path PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\lockdir-junction
junction-lock-directory/B 
junction-lock-directory/B running 1 test
junction-lock-directory/B pc03-lock rejected (unsafe native fixture lock path)
junction-lock-directory/B test tests::native_fixture_lock_probe ... ok
junction-lock-directory/B 
junction-lock-directory/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.00s
junction-lock-directory/B 
junction-lock-directory/B EXIT=0
junction: C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\junction-leaf-parent\pc03-native-fixture.lock -> C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\untouched-target
pwsh $ $ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path $env:GATE_JUNCTION -Target $env:GATE_JUNCTION_TARGET | Select-Object -ExpandProperty LinkType EXIT=0
Junction

junction-lock-file/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=reject-path PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\junction-leaf-parent
junction-lock-file/B 
junction-lock-file/B running 1 test
junction-lock-file/B pc03-lock rejected (拒绝访问。 (os error 5))
junction-lock-file/B test tests::native_fixture_lock_probe ... ok
junction-lock-file/B 
junction-lock-file/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.00s
junction-lock-file/B 
junction-lock-file/B EXIT=0
os.link(C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\ordinary-source, C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\hardlink-leaf-parent\pc03-native-fixture.lock) EXIT=0
hardlink-lock-file/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=reject-path PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\hardlink-leaf-parent
hardlink-lock-file/B 
hardlink-lock-file/B running 1 test
hardlink-lock-file/B pc03-lock rejected (unsafe native fixture lock path)
hardlink-lock-file/B test tests::native_fixture_lock_probe ... ok
hardlink-lock-file/B 
hardlink-lock-file/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.00s
hardlink-lock-file/B 
hardlink-lock-file/B EXIT=0
directory-as-lock-file/B $ C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1-repro\target\debug\build\secure-store\0e56f197aa35496d\out\secure_store-0e56f197aa35496d.exe --exact tests::native_fixture_lock_probe --ignored --nocapture PC03_FIXTURE_LOCK_MODE=reject-path PC03_FIXTURE_LOCK_SECONDS=0 LOCALAPPDATA=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-local-1 CARGO_TARGET_DIR=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\fake-target-1 REJECT_ROOT=C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a\wrong-lock-type
directory-as-lock-file/B 
directory-as-lock-file/B running 1 test
directory-as-lock-file/B pc03-lock rejected (拒绝访问。 (os error 5))
directory-as-lock-file/B test tests::native_fixture_lock_probe ... ok
directory-as-lock-file/B 
directory-as-lock-file/B test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 25 filtered out; finished in 0.00s
directory-as-lock-file/B 
directory-as-lock-file/B EXIT=0
fixed lock retained: C:\Users\Zhn_X\AppData\Local\pCryoxy-tests\pc03-native-fixture.lock; size=0 nlink=1; fake roots absent
probe after: cmdkey /list pc03=0
LOCK_PROBE_EXIT=0
private probe directory removed: C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\.pc00b-gate1-rework-evidence\probe-paths-78e00ab2971e40a7a3104cd4a0d3c99a
```

### 终版：WSL 测试、WSL 和两个 Android 目标 Clippy

```text
[2026-12-06T11:39:34.8534186+08:00] wsl -e sh -lc 'export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true CARGO_HOME=/mnt/c/Users/Zhn_X/.agent-tools/runtimes/rust/cargo PATH=$HOME/zigcc:/mnt/c/Users/Zhn_X/.agent-tools/runtimes/copilot/linux-x86_64-gnu/rust-1.100.0/bin:$PATH; T=$HOME/.cache/pc00b-gate1-rework-target; test ! -e "$T" && mkdir -p "$T" || exit 9; export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER="env --chdir=$T"; cd /mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1 && cargo test -p secure-store --locked --offline --target-dir "$T"'
   Compiling proc-macro2 v1.0.107
   Compiling quote v1.0.47
   Compiling unicode-ident v1.0.27
   Compiling version_check v0.9.5
   Compiling libc v0.2.191
   Compiling typenum v1.20.1
   Compiling cfg-if v1.0.5
   Compiling stable_deref_trait v1.2.1
   Compiling litemap v0.8.3
   Compiling writeable v0.6.4
   Compiling utf_types v1.0.0
   Compiling subtle v2.6.1
   Compiling icu_normalizer_data v2.4.0
   Compiling icu_properties_data v2.4.0
   Compiling smallvec v1.16.6
   Compiling cpufeatures v0.2.17
   Compiling serde_core v1.0.229
   Compiling opaque-debug v0.3.1
   Compiling zeroize v1.8.2
   Compiling utf8_iter v1.1.0
   Compiling serde v1.0.229
   Compiling getrandom v0.3.4
   Compiling generic-array v0.14.7
   Compiling inout v0.1.4
   Compiling block-buffer v0.10.4
   Compiling syn v3.0.10
   Compiling getrandom v0.2.17
   Compiling rand_core v0.6.4
   Compiling crypto-common v0.1.7
   Compiling universal-hash v0.5.1
   Compiling cipher v0.4.4
   Compiling digest v0.10.7
   Compiling aead v0.5.2
   Compiling polyval v0.6.2
   Compiling ctr v0.9.2
   Compiling aes v0.8.4
   Compiling hmac v0.12.1
   Compiling sha2 v0.10.9
   Compiling ghash v0.5.1
   Compiling aes-gcm v0.10.3
   Compiling synstructure v0.14.0
   Compiling zerovec-derive v0.11.7
   Compiling displaydoc v0.2.7
   Compiling serde_derive v1.0.229
   Compiling zerofrom-derive v0.1.8
   Compiling yoke-derive v0.8.4
   Compiling zerofrom v0.1.8
   Compiling yoke v0.8.4
   Compiling zerovec v0.11.9
   Compiling zerotrie v0.2.5
   Compiling tinystr v0.8.5
   Compiling potential_utf v0.1.6
   Compiling icu_collections v2.4.0
   Compiling icu_locale_core v2.4.0
   Compiling icu_provider v2.4.0
   Compiling icu_normalizer v2.4.0
   Compiling icu_properties v2.4.0
   Compiling idna_adapter v1.2.2
   Compiling idna v1.1.0
   Compiling core-ir v0.1.0 (/mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1/crates/core-ir)
   Compiling plugin-sdk v0.1.0 (/mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1/crates/plugin-sdk)
   Compiling secure-store v0.1.0 (/mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1/crates/secure-store)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 22.97s
     Running unittests src/lib.rs (/home/zhn_x/.cache/pc00b-gate1-rework-target/debug/build/secure-store/1b2c0f42051a0e49/out/secure_store-1b2c0f42051a0e49)

running 10 tests
test linux_tests::linux_other_uid_open_denied_child ... ignored, spawned as a different UID by the isolated service-UID harness
test linux_tests::linux_prepare_service_uid_fixture ... ignored, prepared and cleaned by the isolated service-UID harness
test linux_tests::linux_restart_child ... ignored, spawned only by the real restart parent
test redact::tests::sensitive_parse_network_jni_and_crash_errors_cannot_reach_projection ... ok
test linux_tests::linux_real_symlink_paths_are_refused ... ok
test linux_tests::linux_real_tamper_and_immutable_collision ... ok
test linux_tests::linux_real_roundtrip_restart_permissions_and_missing_key ... ok
test backup::tests::pbkdf2_matches_known_sha256_vectors ... ok
test backup::tests::decrypts_independent_aes_gcm_envelope ... ok
   Doc-tests secure_store
test backup::tests::envelope_authenticates_header_and_content ... ok

test result: ok. 7 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 8.92s


running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

EXIT=0 wall=30.452s
[2026-12-06T11:40:05.4735267+08:00] wsl -e sh -lc 'export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true CARGO_HOME=/mnt/c/Users/Zhn_X/.agent-tools/runtimes/rust/cargo PATH=$HOME/zigcc:/mnt/c/Users/Zhn_X/.agent-tools/runtimes/copilot/linux-x86_64-gnu/rust-1.100.0/bin:$PATH; T=$HOME/.cache/pc00b-gate1-rework-target; cd /mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1 && cargo clippy -p secure-store --all-targets --all-features --locked --offline --target x86_64-unknown-linux-gnu --target-dir "$T" -- -D warnings'
   Compiling proc-macro2 v1.0.107
   Compiling unicode-ident v1.0.27
   Compiling quote v1.0.47
   Compiling version_check v0.9.5
   Compiling libc v0.2.191
    Checking typenum v1.20.1
    Checking cfg-if v1.0.5
    Checking stable_deref_trait v1.2.1
    Checking utf_types v1.0.0
    Checking litemap v0.8.3
    Checking writeable v0.6.4
    Checking subtle v2.6.1
   Compiling icu_normalizer_data v2.4.0
   Compiling icu_properties_data v2.4.0
    Checking smallvec v1.16.6
    Checking cpufeatures v0.2.17
   Compiling serde_core v1.0.229
   Compiling serde v1.0.229
    Checking opaque-debug v0.3.1
    Checking zeroize v1.8.2
   Compiling getrandom v0.3.4
    Checking utf8_iter v1.1.0
   Compiling generic-array v0.14.7
    Checking inout v0.1.4
    Checking block-buffer v0.10.4
   Compiling syn v3.0.10
    Checking getrandom v0.2.17
    Checking rand_core v0.6.4
    Checking crypto-common v0.1.7
   Compiling synstructure v0.14.0
    Checking cipher v0.4.4
    Checking universal-hash v0.5.1
    Checking digest v0.10.7
    Checking aead v0.5.2
    Checking polyval v0.6.2
    Checking aes v0.8.4
    Checking ctr v0.9.2
    Checking sha2 v0.10.9
    Checking hmac v0.12.1
    Checking ghash v0.5.1
   Compiling zerofrom-derive v0.1.8
   Compiling yoke-derive v0.8.4
   Compiling zerovec-derive v0.11.7
   Compiling displaydoc v0.2.7
   Compiling serde_derive v1.0.229
    Checking aes-gcm v0.10.3
    Checking zerofrom v0.1.8
    Checking yoke v0.8.4
    Checking zerovec v0.11.9
    Checking zerotrie v0.2.5
    Checking tinystr v0.8.5
    Checking potential_utf v0.1.6
    Checking icu_collections v2.4.0
    Checking icu_locale_core v2.4.0
    Checking icu_provider v2.4.0
    Checking icu_normalizer v2.4.0
    Checking icu_properties v2.4.0
    Checking idna_adapter v1.2.2
    Checking idna v1.1.0
    Checking core-ir v0.1.0 (/mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1/crates/core-ir)
    Checking plugin-sdk v0.1.0 (/mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1/crates/plugin-sdk)
    Checking secure-store v0.1.0 (/mnt/c/Users/Zhn_X/source/pCryoxy.wt/copilot-pc00b-gate1/crates/secure-store)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 22.18s
EXIT=0 wall=20.899s
[2026-12-06T11:40:26.5002625+08:00] cargo clippy -p secure-store --all-targets --all-features --locked --offline --target aarch64-linux-android -- -D warnings
   Compiling jni-sys v0.3.1
    Checking jni v0.21.1
    Checking secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\secure-store)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 1.84s
EXIT=0 wall=2.239s
[2026-12-06T11:40:28.8871146+08:00] cargo clippy -p secure-store --all-targets --all-features --locked --offline --target x86_64-linux-android -- -D warnings
   Compiling jni-sys v0.3.1
    Checking jni v0.21.1
    Checking secure-store v0.1.0 (C:\Users\Zhn_X\source\pCryoxy.wt\copilot-pc00b-gate1\crates\secure-store)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 1.65s
EXIT=0 wall=1.830s
PLATFORM_VALIDATION_EXIT=0
```

### 项目推送与远端复核

```text
[2026-12-06T11:40:32.6196453+08:00] git fetch origin
"C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe" store: line 1: C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe: No such file or directory
EXIT=0
PUBLISH_ORIGIN_MAIN=53bda7d64776cc42fd26d32d5603eda42b7283f4
[2026-12-06T11:40:34.1538386+08:00] git push origin agent/copilot/pc00b-gate1
"C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe" store: line 1: C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe: No such file or directory
remote: Powered by GITEE.COM [1.1.23]        
remote: Set trace flag 884334b5        
To https://gitee.com/ParvaUltra/pCryoxy.git
   81cfce7..70b83b9  agent/copilot/pc00b-gate1 -> agent/copilot/pc00b-gate1
EXIT=0
[2026-12-06T11:40:36.2984373+08:00] git rev-list --left-right --count HEAD...@{u}
0	0
EXIT=0
git ls-remote --exit-code origin refs/heads/agent/copilot/pc00b-gate1
"C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe" store: line 1: C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe: No such file or directory
70b83b9d227d0bb8e8c85a516350d3a7b2261262	refs/heads/agent/copilot/pc00b-gate1
EXIT=0
PROJECT_ORIGIN_VERIFIED=70b83b9d227d0bb8e8c85a516350d3a7b2261262
```

### 共享仓写入前检查与拉取

```text
[2026-12-06T11:40:37.5401499+08:00] git status --short --branch
## main...backup/main
EXIT=0
[2026-12-06T11:40:37.6097736+08:00] git pull --rebase origin main
"C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe" store: line 1: C:/Program Files/WorkBuddy/resources/vendor/PortableGit/mingw64/bin/git-credential-manager.exe: No such file or directory
From https://gitee.com/ParvaUltra/agent-workspace
 * branch            main       -> FETCH_HEAD
Already up to date.
EXIT=0
```
