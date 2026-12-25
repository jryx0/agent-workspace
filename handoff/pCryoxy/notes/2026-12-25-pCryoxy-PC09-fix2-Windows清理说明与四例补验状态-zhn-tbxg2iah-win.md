---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: WorkBuddy
status: doing（仅据既有脱敏记录补清理说明；四例补验未执行、继续跳过；未重枚举凭据、未运行测试、未改产品/卡）
---

# 09 · PC-09-fix2 · Windows 执行偏差清理说明与四例补验状态

依据 G `f81b679` 的 [G 复审 08 输出方案与 09 双平台写锁及隔离偏差](2026-12-25-G复审08输出方案与09双平台写锁及隔离偏差-hzh-mac-b.md) 第 80–85 行（Windows · 三例未隔离，凭据枚举越界）。按 "原验证方先据已有材料补清理说明" 的要求，仅据既有脱敏记录（本会话 6377ad2 详证及更早会话记录）整理；未重新读取或枚举凭据库、未访问业务数据或现有凭据、未重跑任何测试、未再次执行 `cmdkey` 列表。只给角色与逻辑路径，不复述原回执中的账户标识与绝对路径，不修改任何历史文件。

## 1. 两轮已知范围（预检轮与正式轮）

| 轮次 | 套件 | 结果（通过/失败/忽略/过滤） | 退出码 |
|---|---|---|---|
| 预检 | `lifecycle` | 6/0/0/0 | 0 |
| 预检 | `thin_client` | 1/0/1/0 | 0 |
| 正式 | `lifecycle` | 6/0/0/0 | 0 |
| 正式 | `thin_client` | 1/0/1/0 | 0 |

- 经过凭据初始化路径的三种用例，**每轮各执行一遍、共两轮**（不等于总共只三次）：
  1. `lifecycle::recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`
  2. `lifecycle::rapid_win32_connect_disconnect_stress_recovers_endpoint`
  3. `thin_client::thin_client_forwards_commands_confirmations_and_events`
- 同套件其余用例不进入凭据路径，不在此列。`recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references` 两轮均被过滤、0 执行。
- 写入路径（依据冻结树静态源码，非本轮重放）：`crates/daemon-server/src/service.rs::run_local` → `crates/runtime-host/src/recovery.rs::open_daemon`（空根、无 pointer 分支）→ `crates/secure-store/src/windows.rs` 惰性初始化（`initialize_with_target_prefix`）→ `CredWriteW` 写入目标 `pCryoxy/v1/<key-id 的 32 位十六进制>/master`（`CRED_TYPE_GENERIC`、`CRED_PERSIST_LOCAL_MACHINE`）。
- **账户角色**：测试进程运行在**运行账户（本机日常非提权账户）**会话内，因此上述凭据进入运行账户的原生凭据存储，而非隔离验证账户的凭据存储。`LOCALAPPDATA` 隔离只隔离文件根目录，不能隔离凭据库（G 已复核该路径）。
- 范围边界：仅限三例夹具经上述初始化路径在该账户凭据库可能写入的专属目标项；不涵盖也不读取账户内其他条目。未作凭据清点。

## 2. 专属根清理结果（既有记录）

- 文件隔离：两轮测试进程的 `LOCALAPPDATA` 指向逻辑路径 `<隔离根>/la`，`TEMP`/`TMP` 指向 `<隔离根>/tmp`，`CARGO_TARGET_DIR` 指向 `<隔离根>/target`（`<隔离根>` 为运行账户临时验证目录的逻辑名，收尾已删除）。
- 夹具根：`lifecycle` 与 `thin_client` 夹具在隔离 `LOCALAPPDATA` 下各自创建 `.pcryoxy-pc18-<name>-<pid>` 专属根。`Fixture::Drop` 在可读到根内 `vault/key-id` 标记（16 字节）时执行定向 `cmdkey /delete:pCryoxy/v1/<hex>/master`；读不到标记时不执行删除。
  - `lifecycle` 的 `Drop` 断言删除命令成功并断言 `remove_dir_all` 成功（`fixture credential cleanup failed` 未触发）。
  - `thin_client` 的 `Drop` 同样对删除命令断言成功，但根目录 `remove_dir_all` 的错误被忽略（源码第 57 行）。
- 收尾当时既有记录（6377ad2 详证及会话日志）：
  - 隔离 `la` 目录条目 0，隔离根内匹配 `.pcryoxy*`/`.pc18*` 的夹具根 0；
  - 运行账户真实 `%LOCALAPPDATA%` 下匹配 `.pcryoxy*`/`.pc18*` 的夹具根 0；
  - 隔离 `tmp` 下有 74 个 `pc14a-host-<pid>-*`（`runtime-host` 库测在隔离临时根内创建），均位于隔离根内，随隔离根一并删除；
  - 随后隔离根 `<临时验证目录>` 已定向删除。
- 边界：以上仅证明临时文件根按计划归零，**不能**证明原生凭据存储内的目标项已全部删除。

## 3. 未知项与不认定

- 无可信的、同口径的测试前凭据库基线；测试窗口内凭据文件的时间记录与测试后的汇总数都只能作为过程记录，**不构成**"无残留"证明。
- 不能证明三例每一次 `CredWriteW` 产生的每个 `pCryoxy/v1/<32hex>/master` 目标项都已被删除（如初始化先于夹具标记、删除命令结果未覆盖、删除静默失败、夹具根目录清理被忽略等情形无法由既有记录排除）；仅能确认在可读标记的 `Drop` 路径中发出了定向删除且套件断言未失败。
- **不认定**本轮新增、未残留、误删、泄露或既有归属。撤回此前 6377ad2 回执中由测试窗口文件时间或收尾汇总数得出的"无残留""非本轮产生/既有归属"等推断，以及更早记录中的测试前后计数表述；相关历史文件不改写，均以本说明为准。
- 未再次枚举凭据、未按汇总数执行任何删除、未访问现有业务凭据、未回传任何目标清单。

## 4. 四例补验状态：未执行，继续跳过

G 要求"待所有者明确覆盖且已实际进入隔离账户，仅补上述三例与 recovery 第 422 行一例，各精确命中一次。无法满足时继续跳过"：

1. `lifecycle::recovers_committed_snapshot_and_survives_empty_connections_after_each_rebind`
2. `lifecycle::rapid_win32_connect_disconnect_stress_recovers_endpoint`
3. `thin_client::thin_client_forwards_commands_confirmations_and_events`
4. `recovery::tests::headless_restores_missing_node_credentials_but_rejects_dangling_references`

- 现状：本次提示词只传递复审结论及补证要求，**不授予**新的执行、安装、跟踪、设备、凭据或产品写入权限；且本会话仍处于运行账户（非提权）会话，Windows 下无法以另一已登记隔离验证账户启动测试进程（此前已确认无可用路径，未落盘或记录口令、未改系统策略或计划任务）。因此"所有者明确覆盖"与"实际进入隔离账户"两个前提均未满足。
- 处理：四例一律继续跳过；不重跑任何测试，不解除恢复例的过滤，不改忽略属性，不调整测试参数或断言，不跑 `--ignored`/`--include-ignored`，不启用 `WindowsRegistryProxy`，不设 `PC07_XRAY_BIN`，不执行真核。
- 计分口径：Windows 技术通过 153 项保留为技术事实，其中上述三例（两轮）不计合规验收，其余 150 项按实际层次收件；被过滤的恢复例 0 执行、不计通过；原两项忽略保留。
- 若所有者之后明确批准覆盖，并解决以隔离验证账户实际启动测试进程的途径，可仅精确运行上述四例各一次（隔离文件根、离线工具链、`--locked --offline`、单例 `--exact`、不设 `PC07_XRAY_BIN`），并按隔离账户专属环境的独立记录说明清理结果；在此之前不做任何额外执行或凭据操作。

## 5. 开工核对与状态

- **T2 自检**：`RULES v4.0.2`、`COMPACT_LOCK unlocked`、`GIT_SHARED clean`、`CONFIG_DIR present (8)`、`TOOLS_CHECK ok`、`SUSPENDED` 仅 `prnmgt S2/S3`（与 pCryoxy 不冲突）、`LATEST_HANDOFF` 为 G f81b679 摘要、`PROJECT_HOOK OK`。
- **认领与权限**：原实施 `#pc09-b8-03`、原验证 `#pc09-win-verify` 均不变，未接管、未改卡；09 保持 doing，H 未交还，06 冻结；未合入、未结卡、未部署、未推产品。
- **树与授权**：只读 `git ls-remote` 核对 Gitee 产品远端 `agent/codex/pc09-fix2` 仍为 `250deecfadb2354e54d512e56c542f1e030e65ad`、`main` 仍为 `d352ca21415422e0b6be6e140b9e6acd028a4e4c`，与 G f81b679 一致；未重新下载归档或重算组合树，`913810a` 及 `storage.rs`/`tests/lifecycle.rs` 摘要以 G 复核为准。共享仓同步至 `f81b67990f51b11138ad33a407ce1116a0ecb188`（与 `origin/main` 一致）。最新授权为所有者本次交付提示（仅传递复审结论与补证要求，无新增执行/凭据等授权）。
- **设备环境与同步**：Windows 设备按本机设备策略同步共享仓（Gitee 直连、GitHub 经本机回环代理）；"Mac 直连" 属 Mac 侧环境，本机不适用。初到本任务时 `~/.agent-tools/run/git.lock` 已被其他会话持用，按规则等待超过 60 秒仍未释放，即中止 Git 写操作并报告；所有者于 2026-12-25 19:59 告知锁已解除后，归档遗留锁文件为 `git.lock.stale-20261225-1959`，创建本次锁并完成写入、检查、提交与双推。共享仓同步自 `f81b679`，提交前 `origin/main` 已前进到 `97e35e4`（另一会话 19:56 的 Linux 写锁定点核验交接），本说明以该提交为父提交，不修改其内容。
