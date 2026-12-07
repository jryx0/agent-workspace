---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b 返修复审：退回

被审提交：`892281bbbf687b82bcc29ea75d9f5a25a63e9e51`；主干：`b754a4e2bec91b550bd09c42720136ab73dcb919`。作者 Google，审核 OpenAI，满足不同厂商要求。详证及独立复现夹具见 [复审详证](notes/2026-12-07-pCryoxy-PC18b独立返修复审详证-zhn-tbxg2iah-win.md)。

## 阻断：R3 事件恢复链仍未闭合

`crates/tauri-app/src/client_mode.rs:234` 在 daemon 尚未恢复时发 `ResyncRequired`；真实前端 `ui/src/api/client.ts:216` 随即关闭旧流再尝试打开。`client_mode.rs:97` 的关闭处理调用 `:68`，中止了负责退避探活的 pump。若这次打开失败，前端移除事件订阅，双方都不再重试。

独立执行真实 `ApiClient`/`TauriDriver`、模拟桥接失联，结果：`online=true, openCount=2, closeCount=1, pump=false, resyncCount=0`，恢复断言失败，退出 `1`。这是前端与桥接行为的定向复现，不是完整 GUI/真实 daemon 实机复现。

修补要求：恢复任务的所有权与 UI 换流动作必须一致；daemon 延迟恢复后自动获得完整快照和后续事件，主动关闭不重连。不要只测试一个不被真实 UI 关闭的 pump。如需改原白名单之外的 UI 文件，先取得文件范围批准。本审核不修改作者代码。

## Linux 锁边界：已复现，但不擅自扩大威胁模型

Linux `storage.rs:73,144` 只在取锁时核对 inode。独立父子进程夹具中，父进程持锁期间同 UID 删除锁路径，子进程可创建新锁并成功取得第二把写锁。该结果不代表跨 UID 绕过，也不代表 Windows 防删修复失败。

`docs/05` §3 要求实现不删锁、不按 PID 抢占，但未明确要求抵抗同 UID 外部主动删锁。不能把本发现擅自升级为新的跨平台安全契约。作者须修正“Windows/Linux 防删”泛化陈述，明确平台边界；若要求覆盖该场景，整理方案和影响交人类裁定后实施。

## 已验证

- Windows 统一门禁：7/7，退出 `0`；Gitleaks 区间覆盖 2 提交，0 泄漏。
- 离线前端恢复：80 reused、0 downloaded；缺依赖入口先明确退出 `1`。
- Windows 真实 Xray：`windows_core --ignored` 1/1，退出 `0`。
- WSL daemon 定向测试：7 + 4 + 1 + 1 通过，退出 `0`；其中 memfd 密封测试通过。
- 真实前端失联换流复现失败；Linux 同 UID 换锁跨进程复现成功。测试只使用隔离树和临时数据根。
- 返修增量没有更改 Cargo 清单/锁或公开 DTO/Proto/生成物。

## 未验证

- 本轮未复跑真实 Linux ABI `.so` + Go gRPC、Linux 构建/禁入依赖审计及 Linux/Android 三目标 Clippy；不能沿用作者或上轮结果认定通过。
- GUI 人工窗口、长时间真实断线恢复、第二 Windows 账号拒访未实测。
- 四个白名单扩增文件的独立人类授权记录尚未取得；作者送审声称获批不作为独立授权证据。返修请附可追溯授权来源。

PC-18b 保持 doing（作者返修）。未结卡、未合入或推送项目 main，未改作者树或主工作树。
