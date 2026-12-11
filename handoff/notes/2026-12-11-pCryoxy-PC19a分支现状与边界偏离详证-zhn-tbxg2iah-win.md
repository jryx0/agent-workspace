# PC-19a 分支现状与边界偏离详证

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a` ｜ 2026-12-11 17:40 UTC+8 ｜ model: MiniMax-M4
- 主 handoff：`handoff/2026-12-11-pCryoxy-PC19a隔离虚机就绪与E1E2E4清单送审-zhn-tbxg2iah-win.md`
- **本文只陈述实测事实，不对改动是否获授权作出判断。**

## 1. 分支推进实查

`git log 434554b..HEAD`（2026-12-11 17:32）：

| 提交 | 时间 | 作者 | 标题 |
|---|---|---|---|
| `be6e0ac` | 17:24 | zhn-copilot | feat(pc19a): Linux 真桥 gate 接线与回滚不完整的上层处置 |
| `c531184` | 16:49 | zhn-copilot | fix(pc19a): 回滚结果可区分，候选 socket 整批转换后再启任务 |
| `2d0d8c3` | 16:27 | zhn-copilot | fix(pc19a): 票据维度并入同一锁，监听回滚改为先释放后恢复 |
| `f8628a3` | 15:15 | zhn-copilot | fix(pc19a): 票据化门控与可驱动编排，修复两处 P1 |
| `b732f26` | 14:10 | zhn-copilot | test(pc19a): 固化桥配置与宿主映射共用同一 inner 端口 |
| `3ba8c70` | 14:05 | zhn-copilot | feat(pc19a): 宿主侧 inner 映射单源与版本化绑定门控 |

作者全称：`zhn-copilot <copilot@zhn-tbxg2iah-win>`。

## 2. 改动文件与规模

`git diff --name-status 434554b..HEAD -- crates/ native/ Cargo.toml Cargo.lock`：

| 文件 | 状态 | 规模 |
|---|---|---|
| `crates/daemon-server/src/linux_runtime.rs` | M | +110 |
| `crates/runtime-host/src/relay.rs` | M | +1487 |
| `crates/runtime-host/src/host.rs` | M | +6 |
| `crates/runtime-host/src/lib.rs` | M | +5 / −1 |

`Cargo.toml`／`Cargo.lock`／`native/**`／`services/linux/**`／`docs/**` 在该区间内**零改动**。

## 3. 新增公开符号（节选）

`linux_runtime.rs`：`pub struct LinuxBridgeGate`、`pub fn new`、`pub fn close`、`async fn start`、`async fn probe`、`fn connect_with_timeout(address: &SocketAddr, timeout: Duration) -> bool`。

`relay.rs`：`pub struct PreparedInnerBindings`（含 `config_revision()`、`targets()`、`inner_port(external: u16) -> Option<u16>`、`inner_addresses()`、`len()`、`is_empty()`）、`pub enum PrepareError`、`pub enum BindError`（含 `rollback_complete(self) -> bool`）、`pub enum ArmError`（含 `recovery(self) -> ArmRecovery`）、`pub enum ArmRecovery`。

## 4. 与既有裁定的三处不符

**① 实施白名单尚未生效**。第七轮裁定明确「实施白名单尚未生效，E1/E2/E4/E5 继续暂停」「本轮完成设计审核，未授权实施、目标机写入、合入或结卡」。而 `crates/runtime-host/**` 与 `crates/daemon-server/src/linux_runtime.rs` 属 `docs/PC19a-R2调用链与逐文件申请.md` §11.3 候选表第 7、8、12 行（宿主所有者归属）；该表明确标注「**本表是候选清单，不是白名单**」，且要求「桥、ABI 契约与宿主所有者签认后，再按实际修改的文件与函数放行」。

**② 落点 2 的跨 crate 接口须列入会签**。第七轮裁定要求「跨 crate 所需的 Rust 接口要列入会签」，且「公开 DTO、IPC 契约与 `daemon-server → plugin-xray` 依赖不在此次申请内」。`PreparedInnerBindings` 等是否即该接口、签名是否已会签，**仓内未见会签记录**。

**③ 认领边界被突破**。规范 S3.5c 防撞键为「项目 + 任务ID」；PC-19a 认领者为 `workbuddy@zhn-tbxg2iah-win~zhn-x-w`，而 copilot 在同一分支 `agent/workbuddy/pc19a` 上提交。

## 5. 交接单口径更正

交接单记「分支改动仅 docs/ 4 个文件；`crates/**`、`Cargo.toml`/lock、`native/**`、`services/linux/**` 零改」，交接时（`434554b`）该表述属实。**截至 17:32，`crates/**` 零改已不成立**（见 §2）。

## 6. 本方行为（R5 遵守）

- 15:31 发现 `relay.rs` 有他人未提交改动（459 插入 / 148 删除，文件时间戳持续变化）后，**立即停止全部 Git 写操作**。
- 未 `git add`／commit／push 任何非本人改动；未触碰 `relay.rs`；未强 rebase；未代提交。
- 本方文档原 SHA256 `b6778f38d48e87d6485a940f8f8c76a3e30919a3a5b4e1ac67b9d53a31355b85`（12,355 B），因需更正「R2 未实施／`crates/**` 零改」等失实表述而改写为 15,932 B，提交前已确认工作区无他人未提交改动。
- 提交仅 `git add -- docs/PC19a-隔离虚机E1E2E4操作清单.md` 一个文件（未用 `git add -A`／`.`）。

## 7. 须人类裁决

是否追认 R2 宿主侧实施、是否要求回退、是否需要独立终审、copilot 与 workbuddy 在同一分支的认领边界如何处置。**裁决前，E1/E2/E4 申请不因 R2 已实施而自动生效。**
