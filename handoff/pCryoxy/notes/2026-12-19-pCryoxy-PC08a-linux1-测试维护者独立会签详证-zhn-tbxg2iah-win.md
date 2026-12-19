---
project: pCryoxy
card: 08 · PC-08a-linux1
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc08a-test-signoff
model: DeepSeek-V4.1-Flash
---

# 08 · PC-08a-linux1 · B1 测试维护者独立只读会签详证

## 1. 授权依据与角色边界

- **前置裁定**：[G 复审 `2026-12-19-G复审08锁负责人回执与09重试退修`](2026-12-19-G复审08锁负责人回执与09重试退修-hzh-mac-b.md)（`c042691` 之后）：08 采纳锁负责人静态复核及拟钉值，**下一步仅测试维护者只读会签，建议原断言作者 `#pc13a`**；保留 `abi=unknown`，**落锁、改测试和真核未批**。
- **前置回执**：[锁负责人独立复核 `77958ce`](../2026-12-19-pCryoxy-PC08a-linux1-锁负责人独立复核-zhn-tbxg2iah-win.md)（锁负责人同意拟落锁，移交测试维护者会签 `core_version/tests.rs` L589–601 后报所有者批写权）。
- **本次授权与角色**：所有者于 `2026-12-19 13:00 UTC+8` 指定本会话（`workbuddy@zhn-tbxg2iah-win~zhn-x-w`）担任 **core-updater 测试维护者**，对 L589–601 作独立只读会签。会话标识 `#pc08a-test-signoff`。
- **严格边界**：未下载、未解包写盘、未执行核心、未修改产品代码 / `contracts/core-lock.json` / `tests.rs`、未设 `PC07_XRAY_BIN`、未解除忽略、未推产品/合入/结卡/部署。唯一写入为本回执与共享记忆。

## 2. 开工自检（`rc=0`）

```bash
cd ~/.agent-shared && bash env/startup-check.sh --project pCryoxy
```

实际输出（`rc=0`）：

```text
RULES: v4.0.2 (/c/Users/Zhn_X/.agent-shared/global/rules.md)
COMPACT_LOCK: unlocked
GIT_SHARED: clean (safe to pull --rebase origin main)
CONFIG_DIR: present (8 files in config/; verify against keys-checklist.md if adding keys)
TOOLS_CHECK: ✅ 基线核对通过，无需全量扫描
SUSPENDED: 2 active (DO NOT claim/start any of these)
  - [`prnmgt`] `S2` (`P0 二次真机调研`): 二次真机调研
  - [`prnmgt`] `S3` (`v4 / #18`): 需求/问题 #18
LATEST_HANDOFF: pCryoxy/2026-12-19-PC09-fix2会话内重试退修与十例回归-hzh-mac-b.md (1217B)
PROJECT_HOOK(pCryoxy): OK (AGENTS.md references global/rules.md)
```

挂起项均属 `prnmgt`，与 `pCryoxy` 08 无冲突。

## 3. Git 基线（三端一致，`rc=0`）

| 核对项 | 值 |
|---|---|
| `agent/antigravity/pc08a-linux1` | `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d` |
| `origin/agent/antigravity/pc08a-linux1` | `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d` |
| `github/agent/antigravity/pc08a-linux1` | `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d` |
| `origin/main` | `d352ca21415422e0b6be6e140b9e6acd028a4e4c` |
| `tests.rs` blob（三端） | `65204c1094cd808a41ffdc9b3fd3ec740ebff19a` |
| `contracts/core-lock.json` blob | `f8349df3b145b5a480be72b6b3f3a782f7f2a49c`（= `origin/main`） |
| 锁 SHA-256 | `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588` |
| 工作树对目标文件 | `git diff c7e39d1 -- tests.rs core-lock.json` 为空（未改动） |

## 4. 目标断言逐行会签（`tests.rs` L589–601，blob `65204c10`）

```rust
589    // Linux x86_64 in core-lock.json has abi=unknown and no executable pin -> rejected
590    let lt_unknown = HostTarget {
591        platform: TargetPlatform::Linux,
592        architecture: "x86_64".into(),
593        abi: "unknown".into(),
594        libc: None,
595    };
596    let err = lock
597        .to_candidate(&lt_unknown, default_compat(), default_trust("PC-00"))
598        .err()
599        .expect("linux missing executable pin must fail");
600    assert_eq!(Error(err.code()), Error(ErrorCode::IncompatibleVersion));
601    assert_eq!(err.reason(), RejectionReason::MissingExecutablePin);
```

**逐项判定**：

| 项 | 判定 | 依据 |
|---|---|---|
| 断言意图正确 | ✅ | 锁缺 `executable` 时必须拒绝，且理由精确到 `MissingExecutablePin` |
| 理由枚举存在且公开 | ✅ | `core_version.rs:39` 变体；`RejectionReason` 为 `pub enum`（L21–22） |
| `code()` / `reason()` 可调用 | ✅ | `core_version.rs:107`、`111` 均为 `pub const fn` |
| 夹具自洽 | ✅ | `HostTarget{Linux, x86_64, abi="unknown", libc=None}` 命中现锁 linux 条目 |
| 现锁下实际返回 | ✅ | `MissingExecutablePin`（`core_version.rs:690–695`） |
| 与 `UnsupportedPlatformOrArch` 可区分 | ✅ | 同仓仅此一处断言 `MissingExecutablePin`；abi 拒绝走 `UnknownOrMismatchedAbi`，不会串味 |
| **落锁后是否仍成立** | ❌ **不成立** | 见 §5 |

## 5. 会签核心发现：落锁必然打破 L596–599（阻断性）

`to_candidate` 的查找键为 `platform && architecture && abi` 三者全等（`core_version.rs:679–683`），**不含** `executable` 存在性。因此：

| HostTarget | 现锁 `c7e39d1` | 拟落锁（保留 `abi=unknown`） |
|---|---|---|
| `("linux","x86_64","unknown")` | `Err(MissingExecutablePin)` | **`Ok(xray)`** |
| `("linux","x86_64","gnu")` | `Err(UnsupportedPlatformOrArch)` | `Err(UnsupportedPlatformOrArch)` |
| `("windows","x86_64-msvc","none")` | `Ok(xray.exe)` | `Ok(xray.exe)` |

> 拟落锁 = 仅向 `linux/x86_64` 增补 `executable{"path":"xray","size":35434620,"sha256":"e87bce58…6a66d"}`，其余三条目逐字节不变、`abi` 保持 `unknown`。

**结论**：落锁瞬间 L596–599 的 `.err().expect("linux missing executable pin must fail")` 收到 `Ok`，**必定 panic**。这不是实现缺陷，而是断言语义与锁状态耦合——原断言把「锁当前缺钉」当作恒真前提。

**这是会签必须前移的门禁，而非落锁后再补的返修**。

## 6. 拟议最小调整（会签条件）

已有同仓先例支持「状态无关」写法：`supervisor.rs:2497–2531` 的 `b1_gate_matches_the_lock_state_not_a_hardcoded_one` 明确注释「the retired test hard-asserted "no pin", which breaks the moment the approval lands」，改为按实际状态分支断言。同理，`supervisor.rs:2435–2440` 的 `const LOCK` 用**局部合成夹具**（`{"platform":"linux",...,"size":9}` 无 `executable`）而非真实锁。

故本席建议 L589–601 改为**合成夹具 + 保留负例语义**：

1. 用 `CoreLock::from_json(...)`（`core_version.rs:578`，`pub fn`，测试可直接调用）构造一份只含 `linux/x86_64 abi=unknown` 且**不含** `executable` 的夹具；
2. 对该夹具断言 `MissingExecutablePin`——负例在任何锁状态下恒成立；
3. 真实锁的 Linux 正向路径（落锁后 `Ok` 且 `executable_name == "xray"`、`executable_pin.size == 35434620`）另行新增断言，作为落锁的回归护栏。

**夹具合法性已实测**：按 `CoreLock::validate` 全规则复刻校验，错误列表为空 `[]`，JSON 591 B（远小于 `from_json` 的 1 MiB 上限 `core_version.rs:579`）；该夹具下 `linux/unknown -> Err(MissingExecutablePin)` 恒成立。

## 7. 副作用面核查（落锁是否波及其它测试）

| 检查点 | 位置 | 落锁后 | 结论 |
|---|---|---|---|
| 真实锁唯一引用点 | `tests.rs:568` `CoreLock::pinned_stable()` | 全仓仅此一处 | 影响面已收敛 |
| `pin_from_lock` 查找键 | `supervisor.rs:80–84` 仅比 `platform && architecture` | — | 落锁后 `linux_executable_pin_present()` 由 `false` 变 `true` |
| 热转换门禁 | `capabilities.rs:136–154` | `NoPin` → `PinnedUnverified` | `open()` 仅 `PinnedVerified` 为真（`capabilities.rs:117`），**能力仍关闭**，符合 G §4「落钉不开门」 |
| `b1_gate` 测试 | `supervisor.rs:2508–2532` | 已写成状态无关分支 | **不破** |
| `pin_is_read_per_platform` | `supervisor.rs:2457` | 用局部 `LOCK` 夹具（无 `abi` 字段） | **不破** |
| abi 仍拒 | `core_version.rs:1004–1011` | `abi=unknown` 走 `UnknownOrMismatchedAbi` | 门禁不误开，`abi=unknown` 保留语义正确 |
| 归档/钉值上限 | `integrity.rs:12,61` | `35434620 ≤ 64 MiB`、`>0`、64 位小写 hex | 合规 |

## 8. 拟钉值独立复核（双通道，`rc=0`）

```bash
unzip -p ~/.agent-tools/cache/pCryoxy/Xray-linux-64.zip xray | tee >(wc -c >&2) | sha256sum
sha256sum ~/.agent-tools/cache/pCryoxy/Xray-linux-64.zip
```

实际输出：

| 对象 | 大小 | SHA-256 |
|---|---|---|
| 归档 `Xray-linux-64.zip` | `16754078` | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| 包内 `xray` | `35434620` | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |

与 `77958ce` 锁负责人回执、`ac4e5aa`/`bab892a` 离线核验**三方一致**。归档摘要与现锁 `linux/x86_64` 已有 `sha256` 字段逐字符相同。

## 9. 实测基线（`rc=0`）

```bash
cd ~/source/pCryoxy.wt/antigravity-pc08a-linux1
export PATH="$HOME/.rustup/toolchains/1.100.0-x86_64-pc-windows-msvc/bin:$PATH"
export CARGO_HOME=$HOME/.cargo
cargo test -p core-updater --lib --offline
```

实际输出（`rc=0`）：

```text
test result: ok. 45 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.38s
```

目标测试单独运行（`rc=0`）：

```text
test core_version::tests::real_core_lock_baseline_matches_supervisor_and_enforces_target_pins ... ok
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 44 filtered out; finished in 0.00s
```

工作树 `git status --short` 为空，`HEAD = c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`，未污染。

## 10. 会签结论

**同意落锁（有条件，条件未满足前不得落锁）**

1. **拟钉值本身无异议**：`xray` / `35434620` / `e87bce58…6a66d`，双通道独立复核与锁负责人一致，符合 `validate` 全部规则。
2. **`abi` 保留 `unknown` 正确**：`evaluate_admission` L1004–1011 仍以 `UnknownOrMismatchedAbi` 拒绝，热转换门禁保持 `PinnedUnverified` 关闭，不存在「落钉即开门」。
3. **阻断条件**：`tests.rs` L589–601 必须在**同一批**内改为合成夹具（§6），否则落锁即 panic。**不接受**「先落锁、测试随后返修」——那会把主干测试置红。
4. **顺序建议**：两文件同批提交（锁 + 测试），一次 `cargo test -p core-updater --lib` 回归 45 例全绿后，再报所有者批写权。
5. **未做的事**：未修改任何产品/锁/测试文件，未落锁，未真核（缺 `PC07_XRAY_BIN` 与 Linux 宿主），未推产品、未合入、未结卡、未部署。

## 11. 待所有者裁定

| 编号 | 事项 | 本席建议 |
|---|---|---|
| B1-1 | 是否批准 `tests.rs` 改为合成夹具（§6 三小步） | 批准，与锁同批 |
| B1-2 | 是否批准向 `contracts/core-lock.json` `linux/x86_64` 增补 `executable` | 批准 |
| B1-3 | 是否接受「两文件同批提交、45 例全绿后再生效」 | 接受 |
| B1-4 | 真核（Linux 宿主 + `PC07_XRAY_BIN`）是否单独另批 | 另批，本卡不阻塞 |
