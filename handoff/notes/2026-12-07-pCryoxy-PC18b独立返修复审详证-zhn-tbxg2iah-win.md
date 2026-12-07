---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#dispatch
model: gpt-6.1-terra
date: 2026-12-07
---

# PC-18b 892281b 独立返修复审详证

所有源码行号指提交 `892281b`。审查在本会话新建 detached 树执行，作者树与主树只读。完整门禁及每次 cargo 开跑前检查 Windows/WSL 无其他 cargo/rustc；未并行运行 Rust 检查。额外夹具为审查树内未跟踪文件，未修改任何被审源码。

## 1. R3：UI 换流取消恢复任务（阻断）

- `client_mode.rs:234` 非主动 EOF 后先通知 resync，`:245` 才开始退避探活。
- `ui/src/api/client.ts:201,216` 收到通知后执行 close/open；`:168` 打开失败移除订阅。
- `client_mode.rs:97-99` close 无论 daemon 是否在线，都先调用 `:68-72` 设置主动关闭并 abort pump。
- `ui/src/state/store.ts:357-361` 没有额外恢复任务。这里后端返回固定错误回执，并非抛出传输异常，不能假定 onDriverUnavailable 能恢复订阅。
- 作者 `client_mode.rs:502` 的 restart 测试收到首次通知后保持 pump 存活，等 daemon 重启后的第二次通知，缺少真实 UI 的 close/abort 行为。

下面夹具通过 Vite 加载被审真实 ApiClient/TauriDriver；只模拟原生桥接以及与源码一致的 close 取消 pump 语义。初次订阅成功，断线期间 close/open 均返回 core_unavailable，随后恢复。输出：

```text
{"online":true,"openCount":2,"closeCount":1,"pump":false,"resyncCount":0}
AssertionError: offline resync did not recover after daemon restarted
REGRESSION_EXIT=1
```

该证据证明真实前端没有保留重试，并结合 Rust 关闭实现确定断链；没有声称运行完整 Tauri 窗口或真实 daemon。

修补必须覆盖：延迟恢复（第一次 reopen 明确失败）、完整快照与后续事件、短 TTL、主动关闭、重复开关、旧流与新流竞争。可选择由后端在可恢复时再通知换流，或保留独立恢复生命周期；不得通过忽略主动关闭而产生孤儿任务。如需 UI 范围扩增先申请。

### 可复跑前端夹具

在有已授权离线依赖的隔离树根目录保存为 `review-r3.mjs`，执行 `node review-r3.mjs`：

```js
import assert from "node:assert/strict";
import { createServer } from "vite";
const server = await createServer({ server: { middlewareMode: true }, appType: "custom" });
const stamp = { configRevision: "1", instanceId: "instance", epoch: "1" };
let online = true, pump = false, handler, openCount = 0, resyncCount = 0, closeCount = 0;
const unavailable = { ok: false, error: { code: "core_unavailable", retryable: true }, stamp };
globalThis.window = { __TAURI_INTERNALS__: {
  transformCallback(callback) { handler = callback; return 1; },
  async invoke(command) {
    if (command === "plugin:event|listen") return 1;
    if (command === "plugin:event|unlisten") return;
    if (command === "events_open") {
      openCount++;
      if (!online) return unavailable;
      pump = true;
      return { ok: true, stamp, value: { streamId: "s1", sequence: "0", snapshot: { stamp } } };
    }
    if (command === "events_close") {
      closeCount++;
      pump = false;
      return online ? { ok: true, stamp, value: {} } : unavailable;
    }
    throw new Error(`unexpected command ${command}`);
  }
} };
try {
  const { ApiClient } = await server.ssrLoadModule("/ui/src/api/client.ts");
  const client = new ApiClient({ onResync: () => { resyncCount++; } }, "tauri");
  assert.equal((await client.openEvents()).ok, true);
  online = false;
  handler({ payload: { streamId: "s1", sequence: "1", stamp, payload: { type: "resync_required" } } });
  await new Promise(resolve => setTimeout(resolve, 50));
  assert.equal(closeCount, 1);
  assert.equal(openCount, 2);
  assert.equal(pump, false);
  online = true;
  await new Promise(resolve => setTimeout(resolve, 150));
  console.log(JSON.stringify({ online, openCount, closeCount, pump, resyncCount }));
  assert.ok(resyncCount > 0, "offline resync did not recover after daemon restarted");
  client.dispose();
} finally {
  await server.close();
}
```

## 2. Linux 锁生命周期边界（不冒充跨 UID 漏洞）

`storage.rs:37` 按路径打开；`:68-74` 取锁后核对路径与句柄身份；`:144` 的核对只发生一次。POSIX 文件锁不禁止目录项 unlink。合法同 UID 拥有 0700 根目录，可删除该路径而旧进程仍持有原 inode 的锁；新的 WriterGuard 创建新 inode，路径身份核对和排他锁均通过。

独立父子进程夹具实际输出：

```text
held_lock_path_removed=true child_exit=exit status: 0
child_acquired_second_writer=true
replacement lock admitted a second live writer
cargo exit=101
```

父进程持有 first guard 直到子进程退出后才释放。不是同进程文件锁重入的推测。夹具在 HOME 下创建唯一临时根；断言前已 drop guard 并删除本夹具锁与空目录。

现有 `tests/lifecycle.rs:71` 的名称虽含 cannot_remove，但只启动第二 daemon、检查原路径仍存在，不执行 unlink，不能证明防删。Windows 持句柄且不开放 FILE_SHARE_DELETE 的修复不受这项 Linux 结果否定。

`docs/05-架构决策记录-PC00c.md:143` 禁止实现自己删锁/按 PID 抢占，没有明确承诺抵抗同 UID 外部主动删锁。故本轮不新设阻断性威胁模型。作者先修正文案并列出边界；人类如希望升级保证，再裁定平台方案与验收。不得以“再次核对 inode”单独宣称持锁全程防替换。

### 可复跑跨进程夹具

仅在隔离树添加 `crates/daemon-server/tests/review_lock_replacement.rs`；WSL 用既有 Linux Rust、离线 cargo 缓存及独立 target，运行 `cargo test --locked --offline -p pcryoxy-daemon --test review_lock_replacement -- --nocapture`：

```rust
#![cfg(target_os = "linux")]
use daemon_server::WriterGuard;
use runtime_host::HostPaths;
use std::{fs, path::PathBuf, process::Command};

#[test]
fn live_writer_cannot_be_bypassed_by_replacing_lock_path() {
    if let Some(root) = std::env::var_os("PC18B_REVIEW_CHILD_ROOT") {
        let paths = HostPaths::new(PathBuf::from(root));
        let _second = WriterGuard::acquire(&paths).unwrap_or_else(|_| panic!("second writer"));
        println!("child_acquired_second_writer=true");
        return;
    }
    let root = PathBuf::from(std::env::var_os("HOME").unwrap())
        .join(format!(".pcryoxy-review-lock-{}", std::process::id()));
    assert!(!root.exists());
    let paths = HostPaths::new(root.clone());
    let first = WriterGuard::acquire(&paths).unwrap_or_else(|_| panic!("first writer"));
    fs::remove_file(root.join(".writer.lock")).unwrap();
    let child = Command::new(std::env::current_exe().unwrap())
        .args(["--exact", "live_writer_cannot_be_bypassed_by_replacing_lock_path", "--nocapture"])
        .env("PC18B_REVIEW_CHILD_ROOT", &root).output().unwrap();
    let both_writers = child.status.success();
    println!("held_lock_path_removed=true child_exit={} child_output={}",
        child.status, String::from_utf8_lossy(&child.stdout));
    drop(first);
    fs::remove_file(root.join(".writer.lock")).unwrap();
    fs::remove_dir(&root).unwrap();
    assert!(!both_writers, "replacement lock admitted a second live writer");
}
```

## 3. 其余修复核验及独立运行记录

- `pwsh -NoProfile -File tools/check-all.ps1 -GitRange b754a4e..HEAD`：7/7、exit 0；2 提交区间 Gitleaks 0 泄漏，工作区/暂存区扫描也为 0。运行时额外 Linux 专用夹具在 Windows 为 0 测试，不修改生产代码。
- 新树缺 node_modules 时门禁 exit 1，未自行安装。人类既有授权范围内 `corepack pnpm install --frozen-lockfile --offline`：80 reused、0 downloaded、exit 0。
- Windows `cargo test --locked --offline -p runtime-host --test windows_core -- --ignored`：真实固定 Xray 1/1、exit 0。
- WSL `cargo test --locked --offline -p pcryoxy-daemon --lib --test lifecycle --test thin_client --test linux_abi_smoke`：7 + 4 + 1 + 1 通过、exit 0；真实 ABI 的另一测试仍 ignored，未冒充实跑。
- R1 Windows：句柄安全描述符、单链接/重解析拒绝、非 delete-sharing 与身份核对实现已核验；门禁内对应测试通过。第二账号未实测。
- R2：memfd 与四重 seal、seal 后重新计算摘要再 fd 加载已核验；WSL `sealed_memfd_blocks_in_place_writes_and_source_replacement` 通过。真实 ABI/Go 客户端本轮未复跑。
- R4：流量 prepare/sample/complete 的锁外采样与实例/revision/代次复核、阻塞计数和停机等待已核验；WSL 锁外采样/锁释放顺序测试通过。`host.rs:230` 创建 Notified 后检查计数并非所怀疑的漏唤醒：锁定 Tokio 1.54.1 的 notify.rs 文档明确 notify_waiters 会唤醒已创建而尚未 poll 的 Notified，本轮不报该问题。
- R5：测试配置已改显式环境变量，缺失时报错；返修增量 Cargo 清单/锁、公开契约生成物零变更。未用缺失真实 ABI 运行来宣称完整验收。
- 四个文件范围扩增只见作者送审与作者记忆声称获批，未取得独立授权来源；本报告不代批准。请附批准交接/人类原文。

## 4. 未验证与处置

本轮未做完整 GUI、长时间真实失联、第二 Windows 账号、真实 Linux ABI/Go gRPC、Linux 构建和依赖审计、Linux/Android Clippy。由于已确认 R3 阻断，先退回；上轮或作者声称通过的结果不继承为本轮独立证据。

最终 fetch 确认主干仍 b754a4e、作者远端仍 892281b。未修改作者源码、未结卡或推送项目 main。返修须针对真实 UI 生命周期补测试，而非仅保持 pump 存活观察通知。
