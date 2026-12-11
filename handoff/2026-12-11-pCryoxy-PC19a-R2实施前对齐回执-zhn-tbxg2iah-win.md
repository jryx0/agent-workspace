---
project: pCryOxy
card: PC-19a / R2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
date: 2026-12-11
status: pre-implementation-alignment
---

# PC-19a R2 实施前对齐回执（第八轮）

## 0. 基线

- 规则 `v3.0.13`；共享仓 `cde0107`（本地=origin，工作区干净，无挂起冲突）
- 项目 `origin/agent/workbuddy/pc19a` = `434554b81de9adf74d7f239849eb29d3e179d22e`；`origin/main` = `48ed4d0`（未合入、未结卡）
- 挂起：`suspended.md` 2 项均 `prnmgt`，pCryOxy 0
- 认领：PC-19a `doing`（workbuddy 2026-12-10 18:22）；R2 子范围委派见 §4
- **共享仓无第八轮裁定提交号**，本派工即第八轮裁定

## 1. 改动面（沿用 §11.3 十五行候选，不重写设计）

| 归属 | 文件 / 函数 | 尚缺签认 |
|---|---|---|
| 桥所有者 | `abi/cmd/runtime_v2_linux_amd64.go`（新增 JSON→protobuf 导出）<br>`abi/cmd/runtime_v2_shim_linux_amd64.c`（`PC04ABI_v2_config_from_json` 包装）<br>`abi/include/pc04_runtime_v2.h`（可选符号声明，版本仍 2）<br>`go.mod`/`go.sum`（补 ghodss/yaml、pelletier/go-toml）<br>ABI 兼容测试（路径待指认）<br>`restricted_profile.go`（**只读核验**） | **桥所有者全部 6 行未签**；新增符号须过 C1–C5 会签 |
| 宿主所有者 | `runtime-host/src/relay.rs`（`rewrite_inbounds` 989-1007 复用 + 不暴露 `InboundSpec` 的内部交付接口）<br>`runtime-host/src/host.rs`（`sync_connection_relay` 1268 门控改序）<br>`daemon-server/src/main.rs`（退出码 0–9 映射）<br>`daemon-server/src/service.rs`（`resolve_core_path` 271-273 非回环拒绝）<br>`runtime-host/src/recovery.rs`（279-281 平台门收敛到桥启动分支）<br>`daemon-server/src/linux_runtime.rs`（145 `AbiV2Symbols` 可选字段 + 生产接线） | **宿主所有者 6 行未签**；`main.rs` 另需 **PC-10 会签** |
| PC-19a | `services/linux/pcryoxy-daemon.service`、`pcryoxy.tmpfiles`、`README.md` | 待 **E1/E2 放行**（人类） |

已移出：`services/linux/pcryoxy.sysusers`（拟定无变更）。

## 2. 共用入口落地顺序

PC-10 现为 `todo`、**未认领**（`docs/02` 行 98），`platform.rs`、`platform/linux.rs`、`run_service_with_options` 均不存在（实查）。

- **PC-10 先落**：`platform.rs` 骨架 + `platform/linux.rs` 占位（`Err(IncompatibleVersion)`，不用 `unimplemented!()`）+ `lib.rs` 的 `pub mod platform;` + `service.rs` 的 `run_service_with_options`（B-5 已批）。
- **R2 后接**：填 `platform/linux.rs`；`main.rs` 仅加 **1 处** `#[cfg(target_os="linux")]` 委托。
- **退出码兼容**：`main()` 的 `Err(code) => report(code) + ExitCode::FAILURE`（`main.rs:128-136`）**Windows 分支原样保留**；仅新增 Linux 分支做 `ErrorCode → 0..9` 分类。`ErrorCode` 枚举与 IPC 契约零改。

## 3. 工具链与桥产物（**实测**）

可用：
- WSL `Ubuntu-24.04`：`rustc/cargo 1.100.0`、`cc` = zig cc `0.16.0`、`sha256sum`
- **`cargo build --locked --offline -p runtime-host -p pcryoxy-daemon` → exit 0（22.49s）**
- 基线测试：`runtime-host relay` **14 passed**；`linux_abi_smoke` **1 passed / 1 ignored**

缺项（**桥产物不可用，离线构建不成立**）：

| 缺项 | 实查 | 责任人 |
|---|---|---|
| `xray-676eaf66.tar.gz`（1,318,088 B，sha256 `3932cefe…ef033`） | 全盘不存在 | 桥所有者 |
| 打补丁后的 xray 源码 | `pc04b-gomodcache` 内 xray-core 仅 `.lock` 无实体；`gomodcache-go-sum-probe` 有 zip（2,020,532 B）但解出仅 **11 个 .go**，`infra/` 与 `app/router/` 缺失，`RouteView` 命中 **0** → 未打补丁 | 桥所有者 |
| 桥 `.so` 产物 | 仓内 `*.so` 被 `.gitignore`；全盘无 `libpc04_abi.so` | 桥所有者 |
| WSL 内 Go | `GO_MISSING_IN_WSL`（Windows 侧有 `go1.27.4`，非目标平台） | 桥所有者 |

两个传递依赖（`ghodss/yaml`、`pelletier/go-toml`）在 `pc04b-gomodcache` 内**实体齐全**，可离线，不构成缺项。

## 4. R2 子范围委派登记

PC-19a 整卡 `doing` 认领方为 `workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a`。本会话即该认领方，**不重复认领整卡**，仅登记 R2 宿主侧子范围：

- 子范围：§1「宿主所有者」6 行 + §2 的 `platform/linux.rs` 填充与 `main.rs` 一处 cfg 委托
- 工作树：`~/source/pCryoxy.wt/workbuddy-pc19a`（与 PC-10 分离，PC-10 未建树）
- 边界：`crates/**`、`Cargo.toml`/`lock`、`native/**`、`services/linux/**` 本轮**零改**

## 5. 结论

**阻塞，未实施、未改任何受跟踪文件、未合入、未结卡。** 解锁前置：①桥所有者 6 行签认 + C1–C5 会签；②宿主所有者 6 行签认；③PC-10 会签 `main.rs` 并先落骨架；④桥离线产物（tarball + 打补丁源码 + `.so`）就位；⑤人类放行 E1/E2。

WSL2 仅作预验；Hyper-V 验收机就绪后交 MiniMax-M4 做 unit 联调。
