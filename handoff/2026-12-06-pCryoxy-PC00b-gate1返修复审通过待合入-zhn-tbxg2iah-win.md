---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: claude-fable-5.2（Anthropic，终审）；被审作者 gpt-6.2-sol（OpenAI），续作核验 gpt-6-astra（OpenAI）
date: 2026-12-06
status: 返修复审通过；结卡提交已备妥，待人类授权后推送 origin/main（卡面暂为 doing）
reviewed: origin/agent/copilot/pc00b-gate1 70b83b9d227d0bb8e8c85a516350d3a7b2261262
base: origin/main 53bda7d64776cc42fd26d32d5603eda42b7283f4
closing-commit: b754a4e2bec91b550bd09c42720136ab73dcb919（仅在审查树本地，未推送）
---

# PC-00b-gate1 返修复审：通过，待授权合入

命令和原始输出见[复审详证](notes/2026-12-06-pCryoxy-PC00b-gate1返修复审详证-zhn-tbxg2iah-win.md)。上一轮：[终审退回](2026-12-06-pCryoxy-PC00b-gate1终审退回-zhn-tbxg2iah-win.md)。下列结果全部由 claude-fable-5.2 在 `70b83b9` 上重新实跑，没有采信作者自述。

## 1. 结论

退回项 R1 已消除，其余验收项复跑通过，判定**通过**。

未推送的原因：此前的结卡推送授权只列了 PC-18b、PC-13a、PC-21a。我在上一轮汇报和本轮都请示过门禁卡是否同样授权，没有得到答复，所以只把结卡提交备好，不推送 `origin/main`。

## 2. R1 复核

| 两棵独立审查树同时运行（各自编译，同为 `70b83b9`） | 轮数 | 有失败的轮数 | 上一轮 `81cfce7` |
|---|---:|---:|---|
| 完整 secure-store 测试 | 10 | 0 | 10 轮 9 轮失败 |
| 只跑 orphan 测试 | 12 | 0 | 12 轮 11 轮失败 |
| 只跑 `actual_cross_process…` 父子测试 | 30 | 0 | 未单测 |
| 只跑 `missing_master_key…` | 20 | 0 | 未单测 |

返修做法（`tests.rs:127-158`）：每个测试进程首次用到本机夹具时，对固定路径的锁文件取排他，句柄存在静态变量里，持到进程退出；进程内用读写锁，常规夹具取读锁，整前缀枚举和清理取写锁。锁探针实测：另一棵树的进程（无论要排他还是读锁）都等到持锁进程退出后 2～3 ms 才取到；同一进程内两个读者可以并存。

代码审读要点：

- 没有同一线程嵌套取读锁的路径（有写者排队时这会死锁）。`concurrent_distinct_provisioning…` 改为主线程持一把读锁，子线程不取锁。
- 派生子进程不取进程锁，不会与父进程互相等待。
- 父测试 panic 时先终止并等待子进程，再清理前缀。作者没有注入验证；我在审查树里临时在发出 `go` 之后插入 `panic!`，结果：测试以 101 退出（约 2.9 s），存活的子进程 0 个，测试前缀凭据 0 条。随后已还原。

## 3. 需要人类知悉的判断：`actual_cross_process…` 测试改了并发范围

作者的第二个提交 `70b83b9` 超出了 R1 的要求：把这条测试里各进程创建和删除凭据改成依次进行，只有 vault 提交、重开和读取仍然 4 个进程并发。理由是首版返修 `4c6aef3` 的压力测试里，这条测试自己的子进程建夹具时返回过一次 `CommitUnknown`，与跨树无关。

我接受这个改法，依据是 `docs/secure-store.md:6-7`：凭据操作互斥只在进程内，PC-03 不串行化跨进程写入，单写者保证归 PC-10（`docs/02` 中记为 H3）。原测试在并发地做一件产品不保证的事，偶发失败是必然的，留着会让门禁不稳定。

代价：改完之后，仓库里没有任何测试覆盖“多个进程同时创建或删除凭据”。这个缺口归 PC-10：PC-10 落地跨进程单写者时应补回并发测试。上一轮和本轮的几次观测（`tests.rs:741` 删除后仍可读、作者记录的 `CommitUnknown`、上一轮两树并发时父子测试失败过两次但没留下报错文本）可作为 PC-10 的输入。

## 4. 已独立验证

- 范围：`53bda7d..70b83b9` 只改 5 个白名单文件；返修只动 `tests.rs` 和 `docs/BUILD.md`；两个 `check-all` 脚本与上一轮审过的 blob 相同。在 `81cfce7` 上追加 2 个提交，未改写历史。UTF-8 无 BOM、LF，`git diff --check` 退出 0。
- 验收①：锁探针 7 项通过；持锁期间锁目录改名被拒；两边伪造的 `LOCALAPPDATA` 和 `CARGO_TARGET_DIR` 不改变锁位置。不安全路径（junction 祖先、junction 锁目录、硬链接锁文件、锁文件名为 junction、锁文件名为目录）均被拒绝，普通目录对照组被接受。
- 验收②：无 `node_modules` 的审查树里四种入口都退出 1 并给出授权提示，没有进入任何步骤，没有创建 `node_modules`，安装器记录桩调用 0 次。
- 验收③：`tools\check-all.ps1` 在 `70b83b9` 和结卡提交 `b754a4e` 上各跑一次，均 7/7、退出 0，29 组测试 316 通过、0 失败、35 忽略；区间 Gitleaks 分别扫描 4 个和 5 个提交，0 泄漏。Windows secure-store 21 通过 5 忽略（42.2～42.5 s，上一轮 40.9 s）；WSL 7 通过 3 忽略；Windows、WSL、Android arm64、Android x86_64 四目标严格 Clippy 与 `cargo fmt --check` 均退出 0。

## 5. 未验证

- 文件符号链接的拒绝（创建需要管理员权限，只做了代码审读）。
- W5 双账号测试。返修给两个 W5 入口加了写锁，没有人在第二个账号下跑过。它们默认忽略、不在门禁内；如果新锁在那个账号下打不开，会直接报错，不会误报通过。
- 父进程被强制终止时的子进程。子进程在下一次读标准输入时会因管道关闭而退出并删除自己的凭据，这段时间不受锁保护。
- WSL 在 `/mnt/c` 默认挂载下直接跑测试；Android 真机。
- 并发完整测试第 1、3 轮中，后启动的一方比其余各轮多用了约 50 s 和 18 s，原因未查明；两轮都通过。

## 6. 非阻断意见

- 持锁进程如果卡死，其他工作树的 secure-store 测试会在第一个夹具处一直等待，没有任何提示。建议以后在等待超过若干秒时打印一行说明。
- 测试失败或子进程被终止后，`crates/secure-store` 下会留下 `pc03-test-*` 夹具目录（已被 Git 忽略，凭据条目会被清掉）。返修前就是这样。

## 7. 合入后的操作影响

- 基座还在 `53bda7d` 的工作树（目前是 PC-18b）仍使用旧的每树一把锁，不参与新锁。在它们 rebase 到新主干之前，“全机同时只跑一套 secure-store 测试”的纪律仍要保持。
- PC-18b 若改了 `docs/BUILD.md`，门禁卡先合入后由 PC-18b 作者 rebase。

## 8. 待人类确认

**是否授权对门禁卡结卡并推送。** 回复“门禁卡合入”即可。我会先核对 `origin/main` 仍是 `53bda7d`，然后在锁内执行：

```text
git -C ~/source/pCryoxy.wt/review-pc00b-gate1-94818929 push origin b754a4e2bec91b550bd09c42720136ab73dcb919:main
git -C ~/source/pCryoxy.wt/review-pc00b-gate1-94818929 push origin b754a4e2bec91b550bd09c42720136ab73dcb919:agent/copilot/pc00b-gate1
```

两条都必须是快进，不用 force。如果届时 `origin/main` 已经前进，结卡提交作废，按手册重新判断是否零重叠再集成。

如果不接受第 3 节的判断，回复“退回测试改法”，我出退回清单，要求作者恢复该测试的并发范围并另行处理它的偶发失败。
