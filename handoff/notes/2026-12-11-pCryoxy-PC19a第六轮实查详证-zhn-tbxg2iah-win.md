# PC-19a 第六轮实查详证（配套 `handoff/2026-12-11-pCryoxy-PC19a第六轮裁定接收-zhn-tbxg2iah-win.md`）

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w` ｜ 2026-12-11 09:30 UTC+8 ｜ MiniMax-M4
- 基座 `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`（`48ed4d0`）；分支 `agent/workbuddy/pc19a` @ `8539372`
- 全部为**只读实查**，本轮未修改 `crates/**`、`Cargo.toml`/lock、`native/**`、`services/linux/**`

## 1. Q4 编排落点的依赖事实

| 事实 | 位置 |
|---|---|
| `runtime-host` **已**依赖 `plugin-xray` | `crates/runtime-host/Cargo.toml:14` |
| `daemon-server` **未**依赖 `plugin-xray` | `crates/daemon-server/Cargo.toml`（grep 无命中） |
| `rewrite_inbounds` 入参即 plugin-xray 类型 | `crates/runtime-host/src/relay.rs:989` — `pub fn rewrite_inbounds(&self, inbounds: &mut [plugin_xray::config::InboundSpec])` |
| `inner_port` 为私有方法 | `relay.rs:967-986` |

**推论**：Linux 编排逻辑在 `daemon-server`（`linux_runtime.rs`），无法把 `InboundSpec` 传进 `rewrite_inbounds()`。故 Q4「由已有 plugin-xray 依赖的宿主准备映射」只有两条落点：

- **落点 1**：编排整体下沉到 `runtime-host`（宿主内部完成「准备映射 → 启桥 → 探测 → 绑定」），`daemon-server` 不触碰 `InboundSpec`；
- **落点 2**：宿主新增**不暴露 `InboundSpec`** 的内部准备入口（以端口映射表或已改写配置句柄为入参），由 `linux_runtime.rs` 编排 —— 属 Q4 裁定的「若现有接口无法表达，再单独申请宿主内部的准备入口」，**不是** F2 的公开 API 注入。

**F2 关系**：Q4 明确**不重开 F2**；第三轮「暂不批准」的是公开 API 注入路径，与本条落点 2 的**宿主内部**入口不是同一件事，但仍须宿主所有者签认。

## 2. 桥 ABI 命名核实（**无缺陷**，避免误报）

初查发现 Go 侧 `//export` 名为 `PC04Go_v2_*`，而 Rust `dlsym` 解析 `PC04ABI_v2_*`，疑似不一致。**实查证伪**：

| 层 | 符号 | 位置 |
|---|---|---|
| Go 导出 | `PC04Go_v2_runtime_create_start` / `_status` / `_close` | `native/xray-bridge/abi/cmd/runtime_v2_linux_amd64.go:644/676/700` |
| **C shim 对外导出** | **`PC04ABI_v2_version` / `_runtime_create_start` / `_runtime_status` / `_runtime_close`** | `native/xray-bridge/abi/cmd/runtime_v2_shim_linux_amd64.c:6/10/38/54` |
| Rust 装载 | `resolve(b"PC04ABI_v2_*")` | `crates/daemon-server/src/linux_runtime.rs:356-379` |

shim 包装 Go 符号，并负责：先校验 `expected_abi_version`（不匹配即返回，**不解引用其他参数**）、`out_handle` NULL 检查与 `memset` 清零、`out_status->struct_size` 校验。

**形态 A 的桥侧改动面**（4 处）：公共头文件 `native/xray-bridge/abi/include/pc04_runtime_v2.h`（Rust 侧注释称签名匹配 **frozen** 头，`linux_runtime.rs:352`）＋ shim ＋ Go 导出 ＋ `go.mod`/`go.sum`（另走依赖流程）。**宿主侧**另需 `linux_runtime.rs` 的 `AbiV2Symbols` 增字段与 `resolve` 新符号。

**现有约定（决定 C3）**：设计文档 `native/xray-bridge/abi/runtime_v2_design.md:59` 写明「函数只接收 C caller-owned 的只读输入内存和 caller-owned 输出内存；Go 立即复制输入，不保存任何 C/Go 跨调用指针；长度使用 `uint32_t`，不使用 `size_t`」。故「桥分配、调用方复制后调释放符号」与现有约定冲突，**建议 caller-owned 输出缓冲**。

**现有上限与码位**：`PC04_RUNTIME_MAX_CONFIG_BYTES 16777216u`（16 MiB，`pc04_runtime_v2.h:16`）；状态码枚举 0–13（`:26-41`），C4 须复用、不得新增公开码位。

**C1-附（关键）**：`PC04_RUNTIME_ABI_VERSION 2u`（`:15`）。新增符号是否允许在 v2 面追加、还是必须升 v3（升 v3 会使现有按 `ABI_VERSION` 校验的 Rust 装载路径失效），须先于其余四项拍板。

## 3. 项目仓远端实查

| 远端 | URL | `main` | `agent/workbuddy/pc19a` |
|---|---|---|---|
| `origin` | `https://gitee.com/ParvaUltra/pCryoxy.git` | `48ed4d0` | `8539372`（本轮推送后） |
| `github` | `https://github.com/jryx0/pCryoxy.git` | `48ed4d0` | **不存在**（`ls-remote` 返回空） |

审核方「未独立复核 GitHub 备份分支」的原因即此。**是否把任务分支同步至 `github` 未获授权，本轮未推。**

## 4. `bc366a9` 差异（审核方声明未逐文件核验）

7 个文件全部为新增（A），1060 插入、0 删除；**无** `crates/`、`Cargo.toml`/lock、`native/` 改动。tree：`48ed4d0` = `02569fa60624376885e57ec0b5f0ace56f431ec5` → `bc366a9` = `cb21d015369acc726c25c4a997a22d653a3414f2`。逐文件 blob 见分支 `docs/PC19a-bc366a9逐文件差异清单.md`。

## 5. `env/git-sync.sh` 缺陷与修复

见 `handoff/2026-12-11-共享工具-git-sync双远端误报缺陷单-zhn-tbxg2iah-win.md`。补充事实：全局 `core.hooksPath = C:/Users/Zhn_X/.agent-tools/hooks`（沙箱复验时仓级覆盖该值才能让 `post-receive` 钩子生效）；`env/` 下**无任何 `git.lock` 实现**（仅 `view-sync-publish.py:33` 把它列入 `HARD_DENY_NAMES`），故脚本未取锁；规范 `global/rules.md:115` 要求同机 Git 写操作先取该锁。
