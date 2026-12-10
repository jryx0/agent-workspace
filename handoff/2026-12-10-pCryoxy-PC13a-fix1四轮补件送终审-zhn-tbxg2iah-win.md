---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc13a-fix1
model: deepseek-v4.1-flash-1017
date: 2026-12-10
status: ready-for-final-review
---

# PC-13a-fix1 四轮补件送终审（2026-12-10）

## 1. Summary & Outcome

- **返修（单原子提交，已推）**：`agent/workbuddy/pc13a-fix1` @ `d817473`，父 `e19021d`，无中间提交。
- **集成候选（已推）**：`pc13a-integration-candidate` @ `7050977` ＝ `d817473` + `--no-ff` `8656fbb`（`origin/main` 未变）。
- D2、D3 已于三轮判定闭合，本轮不改动。D1 一个 P1 与两处相邻分支全部收口：`.pending` 解除阻断前清理、状态未知不视作不存在、目录已删仍须确认 `versions/` 持久化。
- 每项均做反向对照：撤修复即失败，恢复即通过。三轮曾出现「对照无区分度」，本轮已修正注入点。未合 `main`、未标 `done`。

## 2. 证据对应同一棵树

| 项 | 值 |
| --- | --- |
| 返修 HEAD | `d817473`（父 `e19021d`，单提交） |
| 集成候选 HEAD | `7050977`（父 `d817473` + `8656fbb`） |
| 门禁区间 | `8656fbb..7050977` |
| 白名单 `e19021d..d817473` | 仅 `core_version.rs`、`core_version/tests.rs` |
| 集成候选相对 `8656fbb` | 同上两文件 + `lib.rs`（`lib.rs` 差异来自主卡 `e19021d`，非本轮返修） |

## 3. 门禁结果（2026-12-10 13:35 本机实测补测）

- **Windows** `check-all.ps1 -GitRange 8656fbb..7050977` **7/7 exit 0**（`$LASTEXITCODE=0`），Gitleaks 2 commits 无泄漏，workspace 测试全绿。
- **WSL Ubuntu-24.04 原生**：`check-all` 可原生执行的段落全通过 —— rustfmt OK、全工作区 Clippy 0 警告、协议解耦 OK、`cargo test --workspace` 0 失败（`core-updater` 48/48、`secure-store` 7/7+3 ignored、`runtime-host` 118/118）、DTO 零漂移 OK、`build-linux` 9 产物 SHA256 全 OK。
- **WSL 未能原生执行**：前端构建、proto 锁、Gitleaks 三段，因无 Linux 原生 node/protoc/gitleaks 且无免密 sudo 可装（Windows 版 `node.exe` 报 `process.platform=win32`，无法替代）。此三段以 Windows 同一棵树结果为准。
- 严格 Clippy `-D warnings`：host 与 Android arm64/x86_64 均 0 警告。
- **环境发现**：`secure-store` 3 个 `linux_tests` 在 `/mnt/c`（9p，`0o777`）失败，根因是 `check_directory()` 要求祖先 `mode & 0o022 == 0`；复制到 Linux 原生盘后 **7/7 通过**，两树指纹一致，属环境限制非代码缺陷（详见详证 §4.2）。

## 4. Open Items / Next Steps

- [ ] 终审：核对 `d817473` 三项 D1 补件与三处反向对照（详证 §2）。
- [ ] 通过后再合 `main` 并标 `done`；本卡未自行合入。

## 5. Risks & Notes

- 三处 D1 用例仅 Unix 可构造（`0o300` 注入），Windows 不参与编译，WSL 实跑为关键证据。
- **订正**：三轮送审提示词曾称 `8656fbb..6e18d7b` 含 15 个 PC-21a 文件，有误；实际区间仅 PC-13a 白名单文件。
- WSL 以 `zigcc` 的 clang 作 linker（无 sudo），仅作 Linux 行为验证。

[完整补件详证（逐条证据、反向对照、命令）](notes/2026-12-10-pCryoxy-PC13a-fix1四轮补件详证-zhn-tbxg2iah-win.md)
