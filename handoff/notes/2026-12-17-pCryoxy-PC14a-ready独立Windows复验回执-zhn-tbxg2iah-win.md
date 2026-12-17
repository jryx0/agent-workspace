---
project: pCryoxy
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify
model: GLM-5.3 (WorkBuddy 个人版)
---

# 06 · PC-14a-ready · Windows 独立平台复验回执

按 [G 06 节裁决](2026-12-17-pCryoxy-G复核06监听与08转换回收及09签名-hzh-mac-b.md) 与 [冻结交接](2026-12-17-pCryoxy-PC14a-ready冻结与Windows复验交接-hzh-mac-b.md) 执行，所有命令在 **Windows 本机原生** 跑完，无 Mac 交叉结果。

## 结论

**候选身份五重吻合，五条命令 4 通过 1 受前端依赖阻塞，六例全部通过。** 未接管实施、未改候选、未动真实代理或全局设置、未合入、未结卡、未部署、未代签。正式停机超期与大连接集有界性仍未放行（见末节）。

## 一、身份与环境

| 项 | 值 |
|---|---|
| 身份 | `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify` |
| 平台 | Windows x86_64-pc-windows-msvc |
| rustc / cargo | 1.100.0（rustc 0ef1bc386 2026-11-09 / cargo 3acc79c0c 2026-11-05） |
| rustfmt | 1.11.0-stable（0ef1bc3860 2026-11-09） |
| clippy | 0.1.100（0ef1bc3860 2026-11-09） |
| `RUSTUP_AUTO_INSTALL` | **0**（全程未触发任何网络下载或工具链副本） |
| `CARGO_HOME` / `RUSTUP_HOME` | `~/.agent-tools/runtimes/rust/{cargo,rustup}` |
| pwsh | 7.6.11 |
| Git | 2.55.0.windows.3 |
| 共享仓基线 | `056f6c6`（本轮开工前）；收工后见文末 |
| 独立性 | 本 workbuddy 终端**未参与** 06 任何实施；候选作者 `zhn-codex <codex@hzh-mac-b>`，父版作者 `zhn-copilot <copilot@zhn-tbxg2iah-win>`，均非本会话 |

## 二、候选包与对象核验（第 1 条）

### 2.1 包摘要

| 文件 | SHA-256 | 判定 |
|---|---|---|
| `tmp/06-PC-14a-ready-933845a.bundle` | `b4eb5bbe5019e768c2998161afb0fdb727254ab66b8262d6bd48425b1bb5a7b0` | **与 G 登记完全一致** |
| zip 内同名 bundle | `b4eb5bbe…`（同上） | 两副本一致 |
| `06-PC-14a-ready-933845a-Windows独立复验.zip` | `fbbdd8f83c02355cab8ef9d6efed886c20fc7f27d051ee6abffe1dfe0cd82dba` | 仅复核，无登记值可比 |

zip 含 2 文件：同名 bundle 与本任务书 `-Windows独立复验.md`（2132 B），说明书与任务书正文逐字一致。

### 2.2 `git bundle verify`

```
... is okay
The bundle contains this ref:
933845a70d7508533ddc39015fc536854b127bef refs/heads/agent/codex/pc14a-ready
The bundle requires this ref:
e99b8cde62275f71e94ffd903afedc6f2f80c05c
The bundle uses this hash algorithm: sha1
```
退出码 **0**。格式 `# v2 git bundle`，前置条件仅 e99b8cd，**唯一 ref**，无多余分支。

### 2.3 `git bundle list-heads`

```
933845a70d7508533ddc39015fc536854b127bef refs/heads/agent/codex/pc14a-ready
```
退出码 **0**，**一条**，与 verify 一致。

### 2.4 独立验证环境（持锁 + 不覆盖分支）

- 持本机 Git 锁：`~/.agent-tools/run/git.lock.d`（mkdir 原子语义），取证 08:55:55，释放 09:21:06，**期间未并行 Git 写**。
- 独立裸仓 `~/.agent-shared/tmp/pc14a-verify/repo.git`，**先只 fetch 父提交** e99b8cd，确认候选在此之前 `Not a valid object name`（与 G 在 Mac 侧同条件）。
- `git bundle unbundle` 导入 → 退出码 0，只落对象。
- **`git for-each-ref` 输出为空**：`unbundle` 未创建任何 ref，未建分支。
- `git fsck --no-progress`：仅 `dangling commit 933845a`（无 ref 指向，属预期），无损坏、无缺失。
- 独立树用 `git archive` 导出（338 文件），**未在 `~/source/pCryoxy` 导入任何对象**：源仓复查 `git cat-file -t 933845a` 仍为 `could not get object info`，`agent/workbuddy/pc14a-ready` 仍为 `e99b8cd`，`git status` 全空。

## 三、候选身份核验（第 2 条）

| 项 | 期望（G 登记） | 实测 | 判定 |
|---|---|---|---|
| 候选提交 | `933845a70d7508533ddc39015fc536854b127bef` | 同 | ✅ |
| 父提交 | `e99b8cde62275f71e94ffd903afedc6f2f80c05c` | 同 | ✅ |
| 树 | `f38d9badce23e247a4b28d3f4e68d07191905951` | 同 | ✅ |
| 改动范围 | 仅 relay.rs，+405/−357 | `1 file changed, 405 insertions(+), 357 deletions(-)`，仅 `crates/runtime-host/src/relay.rs` | ✅ |
| 文件原始字节 SHA-256 | `367da1e19f845fca4fc30bc720ff65e0550d151fe16f3e40c377fb69b29b4a2a` | 同（对象内与实际工作树双处一致） | ✅ |

候选元数据：`author/committer zhn-codex <codex@hzh-mac-b>`，date `2026-12-16 13:05:23 +0100`，message `PC-14a-ready 恢复常规转发并验证换代排空与回滚隔离 by codex@hzh-mac-b~hzh-mb-m`。

## 四、五条命令（第 3 条，全部 Windows 原生）

| # | 命令 | 退出码 | 结果 |
|---|---|---|---|
| 1 | `cargo fmt -p runtime-host -- --check` | **0** | 无差异 |
| 2 | `cargo test --locked --offline -p runtime-host --lib relay` | **0** | **21 passed**, 0 failed, 0 ignored, 105 filtered |
| 3 | `cargo test --locked --offline -p runtime-host` | **0** | lib **125 passed** / 1 ignored；`tests/windows_core.rs` **0 passed / 1 ignored**；doc-tests 0 |
| 4 | `cargo clippy --locked --offline -p runtime-host --all-targets --all-features --no-deps -- -D warnings` | **0** | 零告警 |
| 5 | `pwsh -NoProfile -File tools/check-all.ps1 -GitRange d352ca2..933845a` | **1** | 独立树无 `node_modules`，前置校验拒绝，见下 |

### 4.1 第 5 条阻塞说明（按规范记录，不装依赖）

`check-all.ps1` 第 42–53 行强制要求本树 `node_modules/.bin/{pnpm,tsc,vite}.cmd` 与 `node_modules/{pnpm,typescript,vite,vite-plugin-solid,solid-js}/package.json`，独立树不具备。脚本按设计打印「缺少本工作树的前端依赖…」并 `exit 1`。**未执行 `pnpm install`**（R2：禁全局/用户级装依赖；且独立验证树不应引入包管理器副作用）。

**根因与 G 在 Mac 侧同源**（G 记「06 原树 sh tools/check-all 缺少本树 node_modules/.bin/pnpm 处退出 1」），但**触发路径不同**：G 在 Mac 是 `pnpm` 缺失，本机在 Windows 是 `pnpm.cmd` 缺失；两侧均为前置校验退出，非检查项失败。

### 4.2 第 5 条覆盖项的独立补跑

为区分「被前置校验拦住」与「检查项本身不通过」，逐段单独执行：

| 脚本步骤 | 命令 | 退出码 | 说明 |
|---|---|---|---|
| [1/7] fmt --all | `cargo fmt --all -- --check` | **0** | 通过 |
| [2/7] TS DTO 零漂移 | 需 `cargo run -p plugin-sdk` + 前端 | 未跑 | 依赖第 3 步产物 |
| [3/7] 前端 typecheck/build | 需 pnpm | 未跑 | 缺前端依赖 |
| [4/7] 全工作区 Clippy | `cargo clippy --workspace --all-targets --all-features --locked --offline -- -D warnings` | **101** | 见下 |
| [5/7] 协议边界 + 工作区测试 | 需 `cargo test --workspace` | 未跑 | — |
| [6/7] protoc 描述符 | 需 protoc | 未跑 | — |
| [7/7] gitleaks 区间 | 需已初始化 git 历史 | 未跑 | 见 §8 |

[4/7] 退出码 101，**失败点为 `pcryoxy-app` 而非 runtime-host**：
```
error: failed to run custom build command for `pcryoxy-app`
= help: message: The `frontendDist` configuration is set to `"../../ui/dist"`
  but this path doesn't exist
error: could not compile `pcryoxy-app` (lib) due to 1 previous error
```
即 tauri 构建期要求前端产物 `ui/dist`，与第 3 步同源阻滞，**非候选代码问题，非 runtime-host 告警**。

## 五、六例分列观察（第 4 条）

六例均为 `relay::tests` 内联夹具，**单独 `--exact --nocapture --test-threads=1` 逐项各跑 1 次，六项独立全过**。

夹具口径（`tests` 模块）：`Core` 为**受控本机回环 SOCKS 上游**，`Core::new()` 绑 `127.0.0.1:0` 由系统分配，`seen` 向量记录每个真实收到的请求 id 字节；`Core::finish(expected)` 断言 `seen == expected` **且** 监听套接字再 `accept` 必须 `WouldBlock`（即**额外拨号 0**）。`Window::start` 绑 `127.0.0.1:0` 作外部端口，`MockProxy.current` 初始指向该外部端口。`assert_closed` 接受 `Ok(0)`（EOF）或 `ConnectionReset`/`ConnectionAborted`。

### 5.1 ordinary_sync

| 观察项 | 值 |
|---|---|
| 内外端口 | 外部 `127.0.0.1:<系统分配>`（Window），内部 Core `127.0.0.1:<系统分配>` |
| 上游收到请求标识与次数 | **`[0]`**，1 次（`seen == [0]`） |
| 双向字节 | 客户端发完整 SOCKS 握手 `05 01 00 01 7F 00 00 01 20 80`（10 B，实测与期望逐字节相等）；上游回 `05 00 00 01 7F 00 00 01 00 00`（10 B，逐字节相等）；再回写 `pong` 4 B，客户端 `read_exact` 收 `pong` |
| 排队连接 EOF / 重置 | 不适用（无排队） |
| 回滚与拒绝 | 无 |
| 长连接退出 | 主动 `drop`，正常关闭 |
| 未完成任务保留 | 无（`finish(&[0])` 通过，无残留） |
| 夹具/生产 | **夹具**，但走的是候选恢复的**普通 new + sync 生产路径**（非人工准入） |

**这是候选相对父版的核心修复点**：父版默认拒绝普通连接，本例证明常规转发已恢复，真实回环握手与双向字节均通。

### 5.2 closed_backlog

| 观察项 | 值 |
|---|---|
| 内外端口 | 外部 `127.0.0.1:<系统分配>`，**两轮 commit 保持同一地址不变**；内部 Core 同一 `127.0.0.1:<系统分配>` |
| 上游收到请求标识与次数 | **`[0, 0x82, 0, 0x83]`**，共 4 次（验证拨号 2 × id 0，普通请求 2 × 0x82/0x83） |
| 排队连接 EOF / 重置 | `queued(external, 0x91)` 与 `queued(external, 0x92)` **均 EOF 或 RST**（`assert_closed` 通过），**旧代次排队请求未跨代到达** |
| 回滚与拒绝 | 无回滚；换代后旧 `closing` 信号为真、新 `closing` 为假（`*old.borrow() == true && !*window.relay.closing.borrow()`） |
| 绑定状态 | `window.proxy.current == Some(window.external)`，换代后重绑同一端口成功 |
| 长连接退出 | 无长连接 |
| 未完成任务保留 | 无 |
| 夹具/生产 | **夹具**；覆盖「accept 前排队 + 同端口 commit」的隔离机制，未走真实 Windows 代理所有权 |

两轮循环 `[0x82, 0x83]` 均通过，与 G 在导出副本叠加三轮的结果方向一致（本机按候选原树仅两轮）。

### 5.3 failed_verification

| 观察项 | 值 |
|---|---|
| 内外端口 | 外部 `127.0.0.1:<系统分配>`；`original` 与 `candidate` 两个 Core 各 `127.0.0.1:<系统分配>` |
| 上游收到请求标识与次数 | `candidate` **`[]`（0 次）**；`original` **`[0, 0x86]`（2 次）** |
| 排队连接 EOF / 重置 | `queued(external, 0x96)` **EOF 或 RST** |
| 回滚与拒绝 | 验证失败 `activate(&mut candidate, 0xff)` 返回 `false`，回滚后 `proxy.current` 为 `None`（**不复活旧绑定**）；再 `activate(&mut original, 0)` 成功，才恢复 |
| 持旧 permit 的就绪拨号 | `until_closing` 返回 `Err(Interrupted)`：**即使拨号已就绪，携带旧 permit 也被撤销否决** |
| 长连接退出 | 无 |
| 未完成任务保留 | 无（两 Core 均 `finish` 通过，无额外拨号） |
| 夹具/生产 | **夹具**；覆盖验证失败回滚路径，未接入真实系统代理 |

关键点：`candidate` 收到 **0 次**请求，证明失败候选从未接到流量；回滚后旧 proven permit 依旧失效（`Interrupted`），未出现「回滚复活旧许可」。

### 5.4 close_cancels

| 观察项 | 值 |
|---|---|
| 内外端口 | 外部 `127.0.0.1:<系统分配>`；`old` 与重绑后的 `next` **用同一地址**（`Core::bind(address)`） |
| 上游收到请求标识与次数 | `old` **`[]`（0 次）**；`next` **`[0, 0x84]`（2 次）** |
| 排队连接 EOF / 重置 | `queued(external, 0x93)` **EOF 或 RST** |
| 回滚与拒绝 | 拨号在最终检查后被暂停，`close` 后 `resume.send(())` 返回 `Err`，断言 `"parked dial survived retirement"` 未触发 → **暂停点被取消，拨号未存活** |
| 长连接退出 | 无 |
| 未完成任务保留 | 无 |
| 夹具/生产 | **夹具**。暂停点 `before_dial` 位于 `#[cfg(test)]` 块内（候选行 1335–1341），生产编译不含；生产路径为同位置的 `until_closing(closing, TcpStream::connect(inner))` |

**边界说明**：本例证明的是「最终检查与拨号之间无空窗可被关闭逃逸」，依赖的是候选已内置的取消信号；`before_dial` 暂停仅用于把时序拉开到可观测，**不是生产接管逻辑**。

### 5.5 close_interrupts

| 观察项 | 值 |
|---|---|
| 内外端口 | 外部 `127.0.0.1:<系统分配>`；Core `127.0.0.1:<系统分配>` |
| 上游收到请求标识与次数 | **`[0]`**，1 次（仅 `stream()` 那一次；后续 3 个排队连接均未到达上游） |
| 排队连接 EOF / 重置 | `queued 0x94`、`queued 0x97` **均 EOF 或 RST** |
| 长连接退出 | 活跃 `client` 与 `upstream` **两端均被中断**（`assert_closed` 双端通过），双方均未主动关闭 |
| 回滚与拒绝 | 两段拒绝：① `ignore_restore=true` 时 `detach()` 返回 `false`，绑定保持 `Some(external)`；② 代理被他人占用（`current = Some(core.address())`）时 `detach()` 也返回 `false`，**不覆盖他人绑定** |
| 未完成任务保留 | 无（`finish(&[0])`，额外拨号 0） |
| 夹具/生产 | **夹具**；「他人占用不覆盖」是 MockProxy 模拟，真实系统代理所有权未验 |

### 5.6 drain_deadline

| 观察项 | 值 |
|---|---|
| 内外端口 | 外部 `127.0.0.1:<系统分配>`；Core `127.0.0.1:<系统分配>` |
| 上游收到请求标识与次数 | **`[]`（0 次）** |
| 截止设置 | `Deadline::now() + 50 ms` |
| 关闭结果 | `close(...)` 返回 **`false`**（排空未完成，**未报成功**） |
| 未完成任务保留 | `lock(&window.relay.connections).len() == 1` → **未完成任务被保留，未丢弃** |
| 回滚与拒绝 | `detach()` 返回 `false`；`proxy.current == Some(external)` **绑定未撤销**（未确认排空不撤绑定） |
| 排队连接 EOF / 重置 | `queued(external, 0x95)` **EOF 或 RST**（关闭期新连接被拒） |
| 长连接退出 | 无 |
| 释放后 | `release.send(())` 后阻塞任务完成，`retire()` 正常，`core.finish(&[])` 通过 |
| 夹具/生产 | **夹具**。外层 `Deadline` 由测试直接控制，**与 G 指出的生产 `shutdown()` 超期返回路径不同**（见 §7） |

### 5.7 汇总

| 例 | 上游请求数 | 排队连接 | 长连接 | 保留未完成任务 | 结果 |
|---|---|---|---|---|---|
| ordinary_sync | 1 (`[0]`) | — | — | 无 | pass |
| closed_backlog | 4 (`[0,0x82,0,0x83]`) | 2 均 EOF/RST | — | 无 | pass |
| failed_verification | original 2 (`[0,0x86]`), candidate 0 | 1 EOF/RST | — | 无 | pass |
| close_cancels | next 2 (`[0,0x84]`), old 0 | 1 EOF/RST | — | 无 | pass |
| close_interrupts | 1 (`[0]`) | 2 均 EOF/RST | 双端中断 | 无 | pass |
| drain_deadline | 0 | 1 EOF/RST | — | **1 保留** | pass |

所有六例 `Core::finish` 均断言监听器再 accept 为 `WouldBlock` → **六例额外拨号均为 0**。

## 六、失败与忽略项

| 类 | 项 | 说明 |
|---|---|---|
| 失败 | 第 5 条 `check-all.ps1` 退出 1 | 独立树缺 `node_modules`，**前置校验拒绝**，非检查项失败 |
| 失败 | 补充 [4/7] `cargo clippy --workspace` 退出 101 | `pcryoxy-app` 缺 `ui/dist`（tauri `frontendDist`），**非 runtime-host**，与前端依赖同源 |
| 忽略 | `tests/windows_core.rs:65` `host_persists_an_import_and_restarts_the_pinned_core` | `#[ignore = "requires the pinned PC07_XRAY_BIN on the local Windows host"]`，本机未配该二进制，**按规范记录，不代建** |
| 未执行 | [2/7] TS DTO 零漂移、[5/7] 工作区测试、[6/7] protoc、[7/7] gitleaks 区间 | 均被前端依赖或 git 历史前置阻塞 |
| 未安装 | 任何包 | 全程未 `pnpm install`、未 `pip/npm -g`、未改全局配置 |

### 六例之外的测试数差异说明（重要）

G 在 Mac 记录 `--lib relay` 为 **20 项**，本机 Windows 为 **21 项**。**非候选差异，是平台条件编译**：

- 候选 `relay.rs` 内 `#[test]`/`#[tokio::test]` 共 **19** 处，其中 `loopback_connection_resolves_owning_process` 带 `#[cfg(windows)]`（候选行 2562–2563），Mac 不编译；
- `--lib relay` 是**子串过滤**，另命中 `host::tests` 两项含 `relay` 的用例：`connection_logs_snapshot_and_clear_follow_the_attached_relay`、`lan_relay_keeps_core_listeners_private_without_changing_auth_or_probe`；
- Windows：19 + 2 = **21**；Mac：18 + 2 = **20**。

已按 `--list` 逐条核对，21 项名称全部列出，无意外新增用例。

## 七、生产路径与夹具的边界（不可据此签正式停机）

| 项 | 夹具证据 | 生产现状 |
|---|---|---|
| 常规转发 | ordinary_sync 真实回环握手 + 双向字节 ✅ | 同路径（未改），可用 |
| 换代隔离 / 同端口重绑 | closed_backlog 两轮 ✅ | `detach`/`activate` 为测试包装，真实系统代理所有权未验 |
| 验证失败回滚 | failed_verification ✅ | MockProxy 模拟，未接真实代理 |
| 关闭期暂停拨号 | close_cancels ✅ | `before_dial` 仅 `#[cfg(test)]`，生产靠 `until_closing` |
| 长连接中断 | close_interrupts ✅ | 未接真实 Windows 系统代理 |
| 绝对截止 | drain_deadline ✅（测试外层 Deadline） | **生产 `shutdown()` 仍先等清理再判超期**（候选 1146–1167），非同一绝对截止 |

**正式停机未通过**：`shutdown()` 的 `failed = !self.drain_connections().await` 在 `deadline` 之外先完成，`Instant::now() >= deadline` 只在末尾判定。G 在 Mac 侧以受控未释放任务测得 40 ms 截止、152 ms 仍未返回、释放后才得 `DeadlineUnknown`；本机在 `drain_deadline` 夹具只验证了外层 `Deadline` 语义（50 ms 内返回 `false` 而非成功），**未复现生产超期**，也未推翻 G 的观察。故**本轮不将生产停机记为有界通过**。

## 八、未覆盖项（诚实缺口）

1. **gitleaks 两段区间未跑**：独立树为 `git archive` 导出后新建仓，`d352ca2..933845a` 与该仓历史不对应。G 已在 Mac 跑过 `e99b8cd..933845a` 与 `d352ca2..933845a` 零命中，本机**未复核**，不代签。
2. **工作区级测试与 Clippy 未完成**：受 `ui/dist` 与 `node_modules` 阻塞，`plugin-xray`/`engine-scheduler` 等的全工作区结果本机未取。
3. **真实 Windows 系统代理未验**：全程未改本机系统代理、未启真实 Xray、未碰全局设置。`MockProxy` 与 `before_dial` 均为受控替身。
4. **宿主接线未验**：`host.rs`/`recovery.rs` 按 G 裁决待 fix2 正式交还，本轮未接线。

## 九、身份、版本与 SHA 一览（回执必备）

- 执行身份：`workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc14a-win-verify`
- 工具链：rustc/cargo **1.100.0**、rustfmt **1.11.0**、clippy **0.1.100**、`RUSTUP_AUTO_INSTALL=0`
- 候选：**`933845a70d7508533ddc39015fc536854b127bef`**，父 **`e99b8cde62275f71e94ffd903afedc6f2f80c05c`**，树 **`f38d9badce23e247a4b28d3f4e68d07191905951`**
- 包：**`b4eb5bbe5019e768c2998161afb0fdb727254ab66b8262d6bd48425b1bb5a7b0`**
- relay.rs：**`367da1e19f845fca4fc30bc720ff65e0550d151fe16f3e40c377fb69b29b4a2a`**
- 退出码：`0 / 0 / 0 / 0 / 1`（第 5 条前置拒绝）
- 夹具观察：六例 **6/6 通过**，额外拨号 **0**
- 未改候选、未覆盖本地分支、未动真实代理或全局设置、未合入/结卡/部署/代签

## 十、边界与结论

维持 doing。**本轮为独立平台复验，不构成平台门禁签署，不放行宿主接线、真实代理操作、合入、结卡或部署。** 正式停机超期问题继续成立，六例仅为夹具证据。

建议 G 关注两点：①第 5 条在无前端依赖的独立树上**必然**退出 1，若后续要求该条通过，须先明确「是否允许在验证树装前端依赖」；②20/21 差异已定性为平台条件编译，非候选改动，回执已附 `--list` 全清单可复核。
