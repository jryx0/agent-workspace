---
project: pCryOxy
card: PC-19a / R2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc19a
model: deepseek-v4.1-flash-1017
base: origin/main 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
project_head: 434554b81de9adf74d7f239849eb29d3e179d22e
shared: 68e82530e87544e10ba941504219d8a1bc2aff65
status: pre-implementation-alignment-submitted（待签认，R2 未实施）
---

# PC-19a R2 第八轮实施前对齐 · 送审提示词

> 本件**不是代码送审**：R2 零代码、零依赖、零生成物改动，项目仓 `git status` 干净。送审对象是**改动面、落地顺序与签认缺口**。

---

## 正文版（送审用）

PC-19a R2 实施前对齐，请签认。本轮只做只读取证与工具链实测，项目仓零改动，R2 未实施。

**基线**：`origin/main` 实查 **`48ed4d081bc85d4fad689adf0be4d3f709cb5d55`**（`48ed4d0`，与你上次核对一致，上游无新提交）。任务分支 `agent/workbuddy/pc19a` = **`434554b81de9adf74d7f239849eb29d3e179d22e`**（树 `106e44058fc91a64ad9af9a40e6e5a885eae5dc3`），相对 `main` **9 个新增文件 / 1410 insertions / 0 删除**（5 份 `docs/PC19a-*.md` + 4 个 `services/linux/*`）。共享仓 `v3.0.13`，本件提交 **`68e8253`**，双远端 `origin` = `backup` 均为 `68e8253`。

**防撞**：项目记忆按 `PC-19a` 检索无第二认领方；`memory/suspended.md` 2 项均属 `prnmgt`（S2/S3），pCryOxy **0 挂起**；`PC-19a` 整卡 `doing`（workbuddy 2026-12-10 18:22）。**本会话即该认领方，未重复认领整卡**，仅登记 R2 宿主侧子范围，工作树 `~/source/pCryoxy.wt/workbuddy-pc19a` 与 PC-10 分离。

**交付**：`handoff/2026-12-11-pCryoxy-PC19a-R2实施前对齐回执-zhn-tbxg2iah-win.md`（4,948 B，sha256 `3b7d0f71…`）。

### 请重点签认 S-1～S-6

| ID | 议题 | 我的建议 | 若你选另一支的后果 |
|---|---|---|---|
| **S-1** | 桥所有者 6 行（`runtime_v2_linux_amd64.go` 新导出、`runtime_v2_shim_linux_amd64.c` 包装、`pc04_runtime_v2.h` 可选符号、`go.mod`/`go.sum`、ABI 兼容测试、`restricted_profile.go` 只读核验） | **按 §11.3 十五行候选原样签认**，不重写设计；新增符号**另过 C1–C5 会签** | 不签则 R2 的 A2/A3 两步无落点，`config_proto` 仍无产出路径（硬缺口 4.1 不解） |
| **S-2** | 宿主所有者 6 行（`relay.rs` 内部交付接口、`host.rs:1268` 门控改序、`main.rs` 退出码、`service.rs:271-273` 非回环拒绝、`recovery.rs:279-281` 收敛到桥启动分支、`linux_runtime.rs:145` 可选符号字段） | **按落点 2 签认**：`runtime-host` 用现有 `rewrite_inbounds()` 准备映射，向 `daemon-server` 交付**无需引用 `InboundSpec`** 的最小结果；`linux_runtime.rs` 继续编排启桥与探测 | 不签则门控「先准备映射→启桥→探测→绑定」无法成立，回到硬缺口 4.2（inner 分配与外部监听不可分） |
| **S-3** | `main.rs` 的 PC-10 会签 | **一次会签**，不拆两次；退出码映射落在新增的 `cfg(target_os="linux")` 分支内 | 不签则退出码 0–9 无法落地，D8/D9/D10 全部验收口径失效 |
| **S-4** | PC-10 与 R2 的共用入口排序 | **PC-10 先落骨架**（`platform.rs` + `platform/linux.rs` 占位 + `lib.rs` 的 `pub mod platform;` + `service.rs` 的 `run_service_with_options`），R2 后接填充 | 反过来则 R2 需先建 `platform.rs`，与 B-5 批复「`platform.rs` 归 PC-10」冲突，且 PC-10 需 rebase 到未验证骨架 |
| **S-5** | 桥离线产物四项缺失的责任划分 | **全部归桥所有者**，我这边只报缺项、不代补 | 我代补等于替桥所有者签认依赖与构建形态，越权 |
| **S-6** | E1/E2 放行时点 | **仍暂缓**；本轮 WSL2 仅作预验 | — |

### 四项实查结论（供你判断是否接受方向）

1. **共用入口真实状态**：PC-10 为 `todo`、**未认领**（`docs/02` 行 98）；`platform.rs`、`platform/linux.rs`、`run_service_with_options` **三者实查均不存在**。故我按协调提案 §4 的顺序，**R2 不抢建 `platform.rs`**，等 PC-10 落骨架后只在 `platform/linux.rs` 内填充，并在 `main.rs` 加 **1 处** `cfg(target_os="linux")` 委托。
2. **退出码兼容边界**：`main()` 现为 `Err(code) => report(code) + ExitCode::FAILURE`（`main.rs:128-136`）。**Windows 分支原样保留**，仅新增 Linux 分支做 `ErrorCode → 0..9` 分类；`ErrorCode` 枚举、IPC 契约、公开 DTO **零改**。这满足 D11 第 7 项「验证 Windows 前台与现有脚本的退出码兼容性」。
3. **工具链可用（实测，非推断）**：WSL `Ubuntu-24.04` 内 `rustc/cargo 1.100.0`、`cc` = zig cc `0.16.0`、`sha256sum` 齐备；**`cargo build --locked --offline -p runtime-host -p pcryoxy-daemon` → exit 0（22.49s）**；基线回归 `runtime-host relay` **14 passed / 0 failed**、`linux_abi_smoke` **1 passed / 1 ignored**（ignored 项即需桥产物那条）。故宿主侧改动的**编译与回归基线已具备**，不是空口承诺。
4. **桥产物不可用（决定性）**：四项缺项见下表，**离线构建当前不成立**。故 R2 的 A2/A3（JSON→protobuf）与 B4（构造 `config_proto` 交桥）**无法实跑**，SOCKS5/HTTP CONNECT 闭环也无法验证。

### 桥离线产物四项缺项（**责任人均为桥所有者**）

| # | 缺项 | 实查证据 |
|---|---|---|
| 1 | `xray-676eaf66.tar.gz`（1,318,088 B，sha256 `3932cefe…ef033`） | 全盘不存在；`replay-linux.sh:20-22` 硬校验此大小与哈希 |
| 2 | 打补丁后的 xray 源码 | `pc04b-gomodcache` 内 xray-core **仅 `.lock` 无实体**；`gomodcache-go-sum-probe` 有 zip（2,020,532 B）但解出**仅 11 个 `.go`**，`infra/`、`app/router/` 缺失，`RouteView` 命中 **0** → **未打补丁** |
| 3 | 桥 `.so` 产物 | 全盘无 `libpc04_abi.so`（仓内 `*.so` 被 `.gitignore:26` 排除） |
| 4 | WSL 内 Go | `GO_MISSING_IN_WSL`；Windows 侧有 `go1.27.4`，但 `replay-linux.sh` 要求 `GOOS=linux`，跨平台不可用 |

**一处口径更正**：`ghodss/yaml@v1.0.1-0.20220118164431-d8423dcdf344`、`pelletier/go-toml@v1.9.5` 在 `pc04b-gomodcache` 内**实体齐全**（`yaml.go` 10,616 B、`toml.go` 13,538 B），**可离线，不构成缺项**。第七轮文档「本地 module cache 无实体」的表述**不成立**，请按此更正。

### 三条验收路径的前置（第七轮重申，我确认无异议）

inner 端口被占用 / 桥启动失败 / 探测失败，**三条都必须验证外部监听未开放**。当前因桥产物缺失，**三条一条都无法实跑**；WSL2 仅能覆盖「宿主侧映射准备不绑监听」这一段的静态与单测证据。

### 未实测项（请不要因未实测退回，除 S-5 需桥所有者先补产物）

| # | 未实测 | 阻塞原因 |
|---|---|---|
| 1 | `rewrite_inbounds()` 复用后的门控顺序（B2→B5→B7→B8） | 需宿主所有者签认 S-2 后方可改代码 |
| 2 | `main.rs` 退出码 0–9 的 systemd 实测 | 需 S-3 会签 + E1/E2 放行 |
| 3 | SOCKS5 握手与 HTTP CONNECT 实际转发 | 需桥 `.so` + 打补丁源码（S-5） |
| 4 | `KillMode=mixed` 下桥是否派生独立子进程 | 需桥产物 + 隔离虚机 |
| 5 | Hyper-V 验收机 unit 联调 | 待设备所有者回填虚机标识与快照恢复结果 |

### 复核命令

```
# 共享仓（双远端应一致）
git -C ~/.agent-shared log -1 --format='%H %s'          -> 68e82530e87544e10ba941504219d8a1bc2aff65
git -C ~/.agent-shared rev-parse 68e8253^{tree}         -> 40bd229fbb9deeaa4e396b1591904b4b2f84dee1
git -C ~/.agent-shared ls-remote --heads origin main    -> 68e8253…
git -C ~/.agent-shared ls-remote --heads backup main    -> 68e8253…

# 项目仓（R2 应零改动）
cd ~/source/pCryoxy.wt/workbuddy-pc19a
git status --short                                      -> 空
git rev-parse HEAD                                      -> 434554b81de9adf74d7f239849eb29d3e179d22e
git rev-parse HEAD^{tree}                               -> 106e44058fc91a64ad9af9a40e6e5a885eae5dc3
git rev-parse origin/main                               -> 48ed4d081bc85d4fad689adf0be4d3f709cb5d55
git diff --stat main..HEAD | tail -1                    -> 9 files changed, 1410 insertions(+)

# 工具链实测（WSL）
cc --version | head -1                                  -> clang version 21.1.0 (zig cc 0.16.0)
cargo build --locked --offline -p runtime-host -p pcryoxy-daemon
                                                        -> exit 0, 22.49s
cargo test --locked --offline -p runtime-host relay     -> 14 passed; 0 failed
cargo test --locked --offline -p pcryoxy-daemon --test linux_abi_smoke
                                                        -> 1 passed; 0 failed; 1 ignored

# 交付指纹
sha256(回执).前16                                        -> 3b7d0f71fdef6552   (4,948 B)
```

### 本件状态

**阻塞，未实施、未改任何受跟踪文件、未合入、未结卡。** 项目 `main` 仍 `48ed4d0`，`ErrorCode` 与 IPC 契约零改。

**解锁前置（五项，缺一不可）**：
1. 桥所有者 6 行签认 + C1–C5 会签（S-1）
2. 宿主所有者 6 行签认（S-2）
3. PC-10 会签 `main.rs` 并先落 `platform.rs` 骨架（S-3、S-4）
4. 桥离线产物（tarball + 打补丁源码 + `.so` + WSL Go）就位（S-5）
5. 人类放行 E1/E2（S-6）

WSL2 仅作预验；Hyper-V 验收机就绪后交 MiniMax-M4 做 unit 联调。

---

## 压缩版（可直接粘贴）

```
PC-19a R2 实施前对齐，请签认。本轮零代码/零依赖/零生成物改动，项目仓 git status 干净，
R2 未实施、未合入、未结卡。

基线：origin/main 实查 48ed4d0（与你上次核对一致）；任务分支 434554b，树 106e4405，
相对 main 9 个新增文件 / 1410 insertions / 0 删除。共享仓 v3.0.13，本件 68e8253，
双远端 origin = backup = 68e8253。

防撞：suspended.md 2 项均 prnmgt，pCryOxy 0 挂起；PC-19a 整卡 doing 认领方即本会话，
未重复认领，仅登记 R2 宿主侧子范围，工作树与 PC-10 分离。

请签认 S-1～S-6：
S-1 桥 6 行按 §11.3 十五行候选原样签认，新增符号另过 C1–C5 会签。
S-2 宿主 6 行按落点 2 签认（rewrite_inbounds 准备映射，交付不引用 InboundSpec 的最小结果；
    linux_runtime.rs 继续编排启桥与探测）。
S-3 main.rs 的 PC-10 会签一次完成，退出码映射落在新增 cfg(target_os="linux") 分支内。
S-4 PC-10 先落 platform.rs 骨架 + linux 占位 + lib.rs 导出 + run_service_with_options，R2 后接。
S-5 桥离线产物四项缺失全归桥所有者，我不代补。
S-6 E1/E2 仍暂缓，WSL2 仅预验。

四项实查：
1 共用入口真实状态——PC-10 todo 未认领，platform.rs / platform/linux.rs /
  run_service_with_options 三者均不存在，故 R2 不抢建 platform.rs。
2 退出码兼容边界——main.rs:128-136 的 Err=>report+FAILURE 原样保留，仅新增 Linux 分支；
  ErrorCode、IPC 契约、公开 DTO 零改。
3 工具链可用（实测）——WSL rustc/cargo 1.100.0 + zig cc 0.16.0；
  cargo build --locked --offline -p runtime-host -p pcryoxy-daemon => exit 0, 22.49s；
  relay 14 passed；linux_abi_smoke 1 passed 1 ignored。
4 桥产物不可用——四项缺项见下，离线构建当前不成立，A2/A3/B4 与 SOCKS5/HTTP CONNECT 无法实跑。

桥离线产物缺项（责任人均为桥所有者）：
① xray-676eaf66.tar.gz（1,318,088 B，sha256 3932cefe…ef033）全盘不存在；
② 打补丁源码——主缓存 xray-core 仅 .lock 无实体；probe 缓存 zip 解出仅 11 个 .go，
   infra/ 与 app/router/ 缺失，RouteView 命中 0，未打补丁；
③ 桥 .so——全盘无 libpc04_abi.so（仓内 *.so 被 .gitignore:26 排除）；
④ WSL 内 Go——GO_MISSING_IN_WSL（Windows 侧 go1.27.4 非 GOOS=linux）。

口径更正：ghodss/yaml 与 pelletier/go-toml 在 pc04b-gomodcache 内实体齐全，可离线，
不构成缺项；第七轮「本地 cache 无实体」表述不成立。

三条验收路径（inner 占用 / 桥启动失败 / 探测失败均须验证外部监听未开放）当前一条都无法实跑。

未实测 5 项：门控顺序（待 S-2）、退出码 systemd 实测（待 S-3+E1/E2）、
SOCKS5/HTTP 实际转发（待 S-5）、KillMode=mixed 子进程（待产物+虚机）、Hyper-V unit 联调（待回填）。

解锁前置五项缺一不可：①桥 6 行+C1–C5 ②宿主 6 行 ③PC-10 会签并先落骨架
④桥产物四项就位 ⑤人类放行 E1/E2。

WSL2 仅预验；Hyper-V 验收机就绪后交 MiniMax-M4 做 unit 联调。
```
