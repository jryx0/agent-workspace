---
project: pCryoxy
card: 08 · PC-08a-linux1
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc08a-test-signoff
model: DeepSeek-V4.1-Flash
status: doing（测试维护者独立只读会签完成：同意拟钉值，附阻断条件；待所有者批两文件写权）
---

# 08 · PC-08a-linux1 · B1 测试维护者独立只读会签

按所有者 `2026-12-19 13:00 UTC+8` 指定担任 **core-updater 测试维护者**（`#pc08a-test-signoff`），在 `zhn-tbxg2iah-win` 离线只读会签 `77958ce` 锁负责人回执与 `c7e39d1:crates/core-updater/src/core_version/tests.rs` L589–601。未下载、未解包写盘、未执行核心、未改产品/锁/测试、未设 `PC07_XRAY_BIN`、未解除忽略。详证：[测试维护者独立会签详证](notes/2026-12-19-pCryoxy-PC08a-linux1-测试维护者独立会签详证-zhn-tbxg2iah-win.md)。

## 开工自检

`bash env/startup-check.sh --project pCryoxy` → `rc=0`：`RULES v4.0.2`、`COMPACT_LOCK unlocked`、`GIT_SHARED clean`、`TOOLS_CHECK ✅`、`PROJECT_HOOK(pCryoxy) OK`。两挂起项均属 `prnmgt`，与 08 无冲突。

## 独立复核结论

- **Git 基线**：`agent/antigravity/pc08a-linux1` = `origin/` = `github/` = `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`；`origin/main` = `d352ca21`；`tests.rs` 三端同 blob `65204c10`，`core-lock.json` 同 blob `f8349df3`（SHA-256 `ce035473…7588`，与 `origin/main` 一致）。工作树对这两文件零改动。
- **拟钉值双通道复核**：归档 `16,754,078` B / `b651f7e1…95f82`；包内 `xray` **`35,434,620` B** / **`e87bce58…6a66d`**。与 `77958ce` 及 `ac4e5aa`/`bab892a` **三方一致**；满足 `DigestPin::validate`（`0 < size ≤ 64 MiB`、64 位小写 hex）与单段文件名规则。
- **实测基线**：`cargo test -p core-updater --lib --offline` → **45 passed / 0 failed**（`rc=0`）；目标测试单跑 1 passed。工作树 `git status` 为空，未污染。

## 会签意见

**同意落锁，附一项阻断条件。**

1. **目标断言语义正确**（L589–601）：锁缺 `executable` 必须拒绝到 `MissingExecutablePin`，枚举公开（`core_version.rs:39`）、`code()`/`reason()` 均为 `pub const fn`、现锁下确由 `to_candidate` L690–695 返回该理由，与 `UnsupportedPlatformOrArch`/`UnknownOrMismatchedAbi` 互不串味。
2. **阻断条件（必改）**：`to_candidate` 查找键为 `platform && architecture && abi` 三者全等（L679–683），**不含** `executable` 存在性。故落锁后 `("linux","x86_64","unknown")` 由 `Err(MissingExecutablePin)` 变 **`Ok(xray)`**，L596–599 的 `.err().expect(...)` **必定 panic**。必须先把 L589–601 改为**局部合成夹具**（`CoreLock::from_json`，`pub fn` 可直接调用；仅含 `linux/x86_64 abi=unknown` 且无 `executable`，实测 `validate` 错误列表为空、591 B），负例即可在任意锁状态下恒成立；真实锁的 Linux 正向路径另加断言作落锁护栏。同仓先例：`supervisor.rs:2497–2531` 明确记载「the retired test hard-asserted "no pin", which breaks the moment the approval lands」，`supervisor.rs:2435–2440` 即用局部 `LOCK` 夹具。
3. **不接受「先落锁、测试随后返修」**：那会把主干测试置红。建议锁 + 测试**同批**提交，45 例全绿后再报所有者批写权。
4. **`abi` 保留 `unknown` 正确**：`evaluate_admission` L1004–1011 仍以 `UnknownOrMismatchedAbi` 拒绝；热转换门禁由 `NoPin` 变 `PinnedUnverified`，而 `open()` 仅 `PinnedVerified` 为真（`capabilities.rs:117`），能力**仍关闭**，不存在「落钉即开门」。`b1_gate` 测试已写成状态无关分支（`supervisor.rs:2508–2532`），不破。
5. **副作用面已收敛**：真实锁在 `tests.rs` 仅 `:568` 一处引用；`supervisor.rs:2457` 的「linux 无钉」断言用局部夹具、不含 `abi` 字段，不受影响。

## 待所有者裁定

| 编号 | 事项 | 建议 |
|---|---|---|
| B1-1 | 批准 `tests.rs` L589–601 改合成夹具（详证 §6 三小步） | 批准，与锁同批 |
| B1-2 | 批准 `core-lock.json` `linux/x86_64` 增补 `executable` | 批准 |
| B1-3 | 接受「两文件同批、45 例全绿后生效」 | 接受 |
| B1-4 | 真核（Linux 宿主 + `PC07_XRAY_BIN`）单独另批 | 另批，不阻塞本卡 |

未推产品、未合入、未结卡、未部署。
