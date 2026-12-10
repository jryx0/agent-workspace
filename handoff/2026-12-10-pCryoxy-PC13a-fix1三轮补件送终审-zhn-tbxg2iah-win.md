---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: ready-for-final-review
---

# PC-13a-fix1 三轮补件送终审（2026-12-10）

## 1. Summary & Outcome

- **返修（单个原子提交，已推送）**：`agent/workbuddy/pc13a-fix1` @ `f23c264153cef00f721faadefd68cc136fe69d36`，父提交即 `e19021d`，无中间提交。
- **集成候选（已推送）**：`agent/workbuddy/pc13a-fix1-integration` @ `6e18d7b67857e55f78b8827f7117166ebbd8bfaf` ＝ `f23c264` + `--no-ff` `8656fbb`（`origin/main` 未变）。
- 四项补件全部闭合：D1-1 同步失败不再丢记录、D1-2 清理可续跑、D1-3 双记录比 `createdVersionDir`、D2 改句柄式设权、D3 回退基线取目标并补旧盘面继承。
- 每项均做反向对照：撤掉修复后对应用例失败，恢复后通过。未合 `main`、未标 `done`。

## 2. 证据对应同一棵树

| 项 | 值 |
| --- | --- |
| 返修 HEAD | `f23c264`（父 `e19021d`，单提交） |
| 集成候选 HEAD | `6e18d7b`（父 `f23c264` + `8656fbb`） |
| 门禁区间 | `8656fbb..6e18d7b` |
| 白名单 `e19021d..f23c264` | 仅 `core_version.rs`、`core_version/tests.rs` |

## 3. 门禁结果

- `check-all.ps1 -GitRange 8656fbb..6e18d7b` **7/7 exit 0**；Gitleaks 2 commits 无泄漏。
- Windows `core-updater` **43/43**；`engine-scheduler` 26/26。
- WSL 原生（rustc 1.100.0 / glibc 2.39）`core-updater` **46/46**；`engine-scheduler` 26/26。
- 严格 Clippy（all-targets/all-features, `-D warnings`）在 host 与 Android arm64/x86_64 均 0 警告。

## 4. Open Items / Next Steps

- [ ] 终审：核对 `f23c264` 四项补件与四处反向对照（详证 §2）。
- [ ] 通过后再合 `main` 并标 `done`；本卡未自行合入。

## 5. Risks & Notes

- D1-1 的注入依赖 Unix 语义（`versions/` 置 `0o300`），Windows 不参与该用例编译，故 WSL 证据为关键。
- WSL 以 `zigcc` 的 clang 作默认 linker（无 sudo 装 apt），仅作 Linux 行为验证。

[完整补件详证（逐条证据、反向对照、命令）](notes/2026-12-10-pCryoxy-PC13a-fix1三轮补件详证-zhn-tbxg2iah-win.md)
