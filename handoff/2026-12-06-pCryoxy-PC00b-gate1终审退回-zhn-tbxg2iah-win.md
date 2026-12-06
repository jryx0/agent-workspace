---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-fable-5.2（Anthropic，终审）；被审作者 gpt-6.2-sol（OpenAI）
date: 2026-12-06
status: 终审不通过，退回作者返修（卡仍为 doing）
reviewed: origin/agent/copilot/pc00b-gate1 81cfce7dc36bbb4aed89a01f9477f321abdc4ccd
base: origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4
---

# PC-00b-gate1 独立终审：不通过，退回返修

命令、原始输出和变异验证见[终审详证](notes/2026-12-06-pCryoxy-PC00b-gate1终审详证-zhn-tbxg2iah-win.md)。本会话此前由 gpt-6.1-terra（OpenAI）做过一次非正式预检，与作者同厂商，不计入本次证据；下列结果全部由 claude-fable-5.2 重新实跑。

## 1. 结论

卡面要解决的问题是“两棵树并行跑 secure-store 测试会互相干扰”。送审代码把锁改成了全机唯一，锁探针、缺依赖检查、统一门禁都通过，但**两棵树真的同时跑测试时仍然失败**：

| 实测（两棵独立审查树，各自编译，同为 81cfce7） | 轮数 | 出现失败的轮数 |
|---|---:|---:|
| 两树同时只跑 orphan 测试 | 12 | 11 |
| 两树同时跑完整 secure-store 测试 | 10 | 9 |
| 两树同时跑完整测试但跳过 orphan | 8 | 1 |
| 对照：两树轮流单独跑完整测试 | 8 | 0 |

所以不能结卡。未合并、未推送、未改 `docs/02`。

## 2. 退回项 R1（阻断）：共享锁允许两个测试进程同时改写凭据

**根因**：`tests.rs:130-140` 的全机锁保留了共享模式，`tests.rs:298-300` 的常规夹具只取共享锁。改成全机唯一之后，不同工作树的两个测试进程可以同时持有共享锁。共享持锁期间有两类操作在跨进程时不安全：

- **前缀级断言**。`orphan_master_key_cleanup_requires_confirmation_and_exact_diagnosis`（`tests.rs:1066-1109`）在 `:1068` 取排他清理后立即释放，`:1069-1070` 只持共享锁，随后 `:1073-1077`、`:1079-1081`、`:1104-1108` 对整个 `pCryoxy/pc03-test-orphan/` 前缀做枚举断言，会看到另一棵树的条目。实测失败点 `tests.rs:1073`。
- **并发写删**。产品侧只有进程内互斥（`windows.rs:73-75`），`tests.rs:126-129` 的注释也承认 Credential Manager 并发创建/删除会出异常。两个进程同时创建、删除各自夹具的凭据时，实测 `missing_master_key_preserves_old_ciphertext_and_does_not_reprovision` 在 `tests.rs:741` 失败：主密钥删除后仍能读到。`actual_cross_process…` 和 `ambiguous_paths…` 各失败过一次，当轮没有留下报错文本，归到这一类是依据串行对照 0/8 的推断，不是逐条证实。

改锁前，共享模式只会在同一个进程的线程之间共享（每棵树一把锁，cargo 又是逐个运行测试程序），所以这两类问题在单树内不出现。

**变异验证**：在我的两棵审查树里临时把 orphan 测试改成全程排他（`TestCredentialPrefixGuard::new(PREFIX)` 加 `Fixture::new_during_exclusive_test(PREFIX)`），两树同时只跑 orphan 测试 12 轮 0 失败；随后 `git restore`，两树干净。这只消除第一类问题，单独提交不够。

**修补要求**（看结果，设计由作者定，文件范围不变）：

1. 任意两个测试进程同时运行 secure-store 测试时，不得再有只持共享锁的前缀级枚举或断言，也不得有两个进程同时写入或删除凭据。`actual_cross_process…` 的父进程和它自己派生的子进程之间除外，那是该测试的设计内容。
2. 一种可行做法（不强制）：每个测试进程首次用到夹具时对全机锁取排他并持有到进程退出；进程内各测试之间用进程内读写锁保留现有的共享/排他关系；派生子进程继续由父进程覆盖。
3. 返修证据：两棵独立工作树各自编译后，同时跑完整 secure-store 测试不少于 10 轮、同时只跑 orphan 测试不少于 12 轮，两边都 0 失败；单树串行仍通过，耗时无明显变长；锁探针与最终语义一致并给出时间戳；`docs/BUILD.md` 同步改写。
4. 仍然只改白名单文件，不新增依赖，不改生产代码，不删锁文件、不抢锁、不需管理员。

## 3. 卡面澄清（调度修订，请人类知悉，可否决）

原验收①写的是“排他阻塞、共享并存、持锁者退出后可再取”。“共享并存”的本意是保留单个测试进程内的并行。现澄清：**跨进程不再要求共享并存**，改以“两棵树同时跑完整 secure-store 测试 0 失败”为准。作者若仍保留跨进程共享，须证明共享持锁期间没有上面两类操作。其余卡面不变。

## 4. 非阻断意见

- **父进程异常时子进程失去锁保护**（`tests.rs:572-637`、`:642-660`，改锁前就存在）。父测试在发出 `go` 之后 panic 或被终止时，锁会释放而子进程可能还在跑几秒。后果是另一棵树偶发误报失败，不会误报通过。建议返修时顺手让父测试在释放锁之前先终止并等待子进程，不作为通过条件。
- **前端传递依赖被人为删掉的情况**不在卡面范围内。我实测删掉 Vite 依赖的 `rolldown` 后 `pnpm run build` 退出 1，门禁会在前端构建一步失败，不会安装也不会放行。无需处理。

## 5. 已独立验证（通过的部分）

- 范围：只改 5 个白名单文件，+228/-39；`Cargo.toml`、`Cargo.lock`、`public_dto.rs`、`.proto`、生成物无变化；UTF-8 无 BOM、LF；`git diff --check` 退出 0。
- 验收②：无 `node_modules` 的审查树里，`pwsh check-all.ps1`、Git Bash `sh check-all`（有和没有 `pwsh`）、WSL `sh check-all` 四种入口都退出 1 并给出授权提示，没有进入任何步骤，没有创建 `node_modules`；放在 PATH 最前的 `corepack`/`pnpm`/`npm`/`npx`/`cargo` 记录桩调用 0 次。
- 验收①（锁探针，不访问凭据）：排他阻塞排他 2933 ms、排他阻塞共享 2985 ms、共享阻塞排他 2985 ms、共享并存重叠 1000 ms、正常退出后 4 ms 再取、终止持锁进程后约 0.29 s 被接手；持锁期间锁目录改名被拒；两边伪造的 `LOCALAPPDATA` 和 `CARGO_TARGET_DIR` 不影响锁位置。
- 不安全路径：junction 祖先、junction 锁目录、硬链接锁文件、锁文件名为 junction 均被拒绝；普通目录对照组被接受。
- 验收③：`tools\check-all.ps1 -GitRange 53bda7d..81cfce7` 7/7、退出 0，区间 Gitleaks 2 个提交 0 泄漏（开跑前 Windows 与 WSL 无其他 cargo/rustc）；Windows secure-store 21 通过 5 忽略；WSL（夹具工作目录在 Linux 原生文件系统）7 通过 3 忽略；Windows、WSL、Android arm64、Android x86_64 四目标 secure-store 严格 Clippy 均退出 0。

## 6. 未验证

- 文件符号链接的拒绝：创建需要管理员权限，只做了代码审读（与 junction 走同一属性判断）。
- WSL 在 `/mnt/c` 默认挂载下直接跑测试：未跑。`tests.rs` 只在 Windows 编译，Linux 侧测试代码与基座逐字节相同，作者报告的失败不属于本卡。
- Android 真机。
- R1 第二类失败的逐条归因（见上）。

## 7. 待人类确认

1. 第 3 节的卡面澄清是否接受。
2. 此前的结卡与推送授权只列了 PC-18b、PC-13a、PC-21a。门禁卡返修通过后，是否同样授权我结卡并快进推送 `origin/main`。

## 8. 给作者的返修提示词

```text
【任务】PC-00b-gate1 返修。身份沿用 copilot@zhn-tbxg2iah-win~zhn-x-w#gate1；模型仍用 OpenAI 系（终审是 Anthropic）；handoff 头写实际 model。
【依据】终审不通过。全文：~/.agent-shared/handoff/2026-12-06-pCryoxy-PC00b-gate1终审退回-zhn-tbxg2iah-win.md，详证在 handoff/notes 同名“终审详证”。以退回项 R1 和第 3 节卡面澄清为准。
1. T2 开工：git.lock → 共享仓 pull --rebase → startup-check --project pCryoxy。追加记忆行：PC-00b-gate1 收到终审退回，开始返修。
2. 先在两棵独立工作树（各自 cargo test -p secure-store --locked --offline --no-run）复现：两个测试程序同时启动、工作目录各自为 crates\secure-store。只跑 orphan 测试应高概率在 tests.rs:1073 失败；跑完整测试偶发 tests.rs:741 失败。复现不了就停手回报，不要猜着改。
3. 修到满足 R1 修补要求：任意两个测试进程同时跑 secure-store 测试时，不得有只持共享锁的前缀级枚举或断言，也不得有两个进程同时写删凭据（actual_cross_process 父进程与其自己的子进程除外）。设计自定；跨进程不再要求共享并存。只把 orphan 测试改成排他不够。
4. 范围不变：只改 crates/secure-store/src/tests.rs、tools/check-all.ps1、tools/check-all、docs/BUILD.md、docs/02 中本子卡一行。不改生产代码，不新增依赖，不删锁文件、不抢锁、不需管理员。check-all 两个脚本本轮无退回项，不要动。
5. 证据：两树同时跑完整 secure-store 测试 ≥10 轮、同时只跑 orphan 测试 ≥12 轮，两边 0 失败，贴每轮退出码；单树串行通过并给耗时；锁探针按最终语义重跑并贴时间戳；Win/WSL 测试与四目标相关 Clippy；区间 Gitleaks 0。docs/BUILD.md 按最终语义改写。建议顺手处理“父测试异常时先终止并等待子进程再放锁”，不是通过条件。
6. 完整门禁串行：开跑前确认本机含 WSL 无其他 cargo/rustc，不结束他人进程。缺前端依赖不得自行安装；7/7 由终审在审查树复跑。若 main 已前进且与本卡文件重叠（例如 PC-18b 改了 docs/BUILD.md），由你 rebase。
7. 在原分支追加提交（不改写已推送历史），推送后写返修送审 handoff、追加记忆行、双远端同步；不自行合 main。回报 HEAD SHA；已验证和未验证分开写。
```
