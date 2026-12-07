---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b `5a114c7` 三轮返修独立复审详证

所有源码行号指 `5a114c772b96f46b5f789e8e8010d42b0cd3ee69`。独立 detached 审查树：`~/source/pCryoxy.wt/review-pc18b-r3-94818929-0957`。仅添加临时未跟踪夹具，不修改被审源码；门禁前移除夹具。作者树与主树只读。Rust 检查串行，门禁前确认 Windows/WSL 无 cargo/rustc。

## 1. 原 20 次重试上限已修复

原始提交的统一门禁独立复跑：`pcryoxy-app` 17/17，其中 `resync_open_survives_more_than_twenty_failed_retries_and_recovers_automatically` 通过；直接调用 Rust 的 close/supersede/disconnect 退避取消回归也通过。此前二次断线耗尽 20 次返回失败的问题不再作为本次独立退回原因。

## 2. R3-C1：UI 在途恢复生命周期不匹配

真实 `ApiClient.openEvents` 开始时 detach，streamId 立即置 null；`closeEvents` 只在有 sid 时向后端发送 close。重同步期间 open 正在长期等待，用户关闭或切换不发送取消命令。`ApiClient.call:105` 对已换驱动的旧结果返回 core_unavailable；随后旧 `openEvents:173` 调用全局 detach，移除新驱动 listener。

独立 Node/Vite 夹具加载真实 ApiClient、TauriDriver、MockDriver，模拟 Tauri 桥延迟第二次 events_open 回执；没有模拟或修改前端状态机。

- 初次 open 成功，启动真实 triggerResync；等第二次 open 悬挂后主动 close，再释放旧回执。实际 `openCount=2, closeCount=1, resyncCount=1`：主动 close 未新增后端关闭请求，关闭后仍触发旧快照回调。
- 重新建客户端，按同样时序切至 Mock；向真实 MockDriver 注入 traffic 事件，监听首次工作；释放旧 Tauri open 回执，再注入同类事件，事件计数不增加。

实际输出：

```text
{"case":"close_during_resync_open","openCount":2,"closeCount":1,"resyncCount":1}
{"case":"switch_during_resync_open","openCount":2,"closeCount":1,"driver":"mock","eventCount":1}
AssertionError: obsolete Tauri open must not detach current Mock subscription
actual=1 expected=2
exit=1
```

夹具本机副本 `C:\Users\Zhn_X\.copilot\session-state\94818929-e4ef-4059-a227-da4d3c451c5c\files\pc18b-r3-frontend-cancel.mjs`；SHA-256 `53139ff3d89bd99685faa0a377ab8cf6678d853fcc25ebcf090793af759d9512`。复制为有已授权依赖的独立审查树根目录 `review-r3-frontend-cancel.mjs`，执行 `node review-r3-frontend-cancel.mjs`。这是模拟原生桥的前端实测，不是实际 Tauri 窗口。

修补必须覆盖用户 close/switch/dispose 与悬挂 open 的相互关系，旧回执不得影响新驱动的 listener/cursor/stamp。当前 UI 不在追加授权内，若选择 UI 修补须先申请文件范围及直接相关现有测试，不扩公开契约。

## 3. R3-C2：取消校验与泵安装不原子

`client_mode.rs:250` 最后校验 generation；`:257` 停旧泵时 await；`:264` 构造 emitter；`:265` spawn；`:282` 再 await event_task 锁；`:283` 安装。取消请求可发生在校验与安装之间；它递增 generation 并停泵，但晚到的安装没有在锁内最终校验。

独立 Rust 夹具 include 原始 client_mode.rs，仅在测试模块添加观察与控制；真实 Windows daemon、真实 ClientState、多线程 Tokio。先开旧流，再开新流；测试 emitter factory 在 generation 已校验且旧泵已停止后设置屏障，模拟线程被抢占。另一任务执行并完成 EventsClose，确认此时 event_task 为空；解除屏障，旧 open 仍返回成功且安装未 finished、未 intentional_close 的活动泵。

实际 `close_ok=true late_open_ok=true active_pump_after_close=true`；期望关闭完成后不存在晚到活动泵的断言失败，cargo exit 101。这是确定性交错复现，不声称正常 GUI 的发生频率。未改原始代码，也未绕过真实 daemon。

夹具本机副本 `C:\Users\Zhn_X\.copilot\session-state\94818929-e4ef-4059-a227-da4d3c451c5c\files\pc18b-r3-install-race.rs`；SHA-256 `9cf0d5c08641511b8cfeeca5569dade17bf22fe99bb19286363e3180abb4869b`。复制至审查树 `crates/tauri-app/tests/review_r3_install_race.rs`，执行：

`cargo test --locked --offline -p pcryoxy-app --test review_r3_install_race review_close_after_generation_check_must_not_install_pump -- --nocapture`

夹具在断言前断开 ClientState、关闭并 join daemon，清理独立数据根与该根对应的 Credential Manager 凭据。要求取消与安装采用共同的生命周期线性化，失败代次不能遗留订阅/泵；增加关闭插入安装窗口的确定性回归。未对“IPC 已接受但延迟回复”场景做取消时延实测，不能把仅退避期间的 500ms 测试泛化为所有等待阶段。

## 4. 本轮独立自动化结果

| 检查 | 结果 |
|---|---|
| 前端缺依赖入口 | 首次 check-all exit 1；原人类授权下离线安装，80 reused、0 downloaded |
| Windows 统一门禁 | `check-all.ps1 -GitRange b754a4e..HEAD` 7/7 exit 0；Gitleaks 0；包含 workspace 严格 Clippy |
| Windows 真核 | `windows_core --ignored`、`thin_client --ignored` 各 1/1 |
| WSL daemon | `--test-threads=1`：7+4+1+1 通过 |
| Linux 真实 ABI 与 Go gRPC | `linux_abi_smoke --ignored` 1/1，68.41 秒，含 memfd 密封、真实 .so 与 UID/ticket 检查 |
| 四目标 Clippy | Windows workspace；Linux daemon/runtime-host --all-targets；Android aarch64/x86_64 七个核心 crate；均 -D warnings exit 0 |
| Linux 构建/依赖 | tools/build-linux exit 0；9 个 release 产物与 Geo 校验通过；禁入依赖 0 |
| 范围/授权 | 三轮增量仅 client_mode.rs；四文件扩增与方案 A 有人类记录；新增第三方包及公开 DTO/Proto 变更为 0 |

真实 ABI 离线源包从旧测试中找到既有路径，未下载：`~/.copilot/session-state/16845d49-d5b4-494a-a1cd-caa481a4004e/files/pc04-dependency-audit/xray-676eaf66.tar.gz`，1,318,088 字节，SHA-256 `3932cefef227439f569eb3988ca206b505467be075967a4397452a3ffe9ef033`；本轮已独立核对，不沿用作者测试结果。Go、Zig、GOMODCACHE 均显式注入已有缓存；WSL 工作区为 Windows 原树，编译输出使用本轮专用缓存。

## 5. 人工包与未验证边界

仅只读核验作者 `manual-bundle`：data 为空，五个文件大小与 SHA-256 均与三轮详证一致，其中 pcryoxy.exe 为 11,123,712 字节、SHA-256 `732416d46582a97ed8d45da1f9f5d59dec166c5b0361dc9f5805176659928b97`。摘要一致不证明 GUI 行为或独立可复现构建。

未实测真实 GUI 窗口/托盘及长时间交互、第二 Windows 账户。未合入、未结卡；不修改作者树、主工作树或被审源码。仅清理本轮生成的指定构建子目录及 WSL 缓存，保留干净独立审查树。
