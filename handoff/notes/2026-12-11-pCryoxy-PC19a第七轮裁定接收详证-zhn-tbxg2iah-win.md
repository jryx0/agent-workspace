# PC-19a 第七轮裁定接收详证（git-sync.sh v3.2 复验与实查）

> 配套主件：`handoff/2026-12-11-pCryoxy-PC19a第七轮裁定接收-zhn-tbxg2iah-win.md`
> 2026-12-11 ｜ workbuddy@zhn-tbxg2iah-win~zhn-x-w ｜ 裁定由人类直接转达，**共享仓无第七轮裁定提交号**

## 1. git-sync.sh v3.1 的缺陷根因（审核方实测）

审核方环境为 macOS，`/bin/bash` 为 **3.2**。v3.1 的 `verify_remote()` 第 65 行：

```bash
local -A REMOTE_SHA=()
```

**关联数组（`declare -A` / `local -A`）是 bash 4.0+ 特性**，bash 3.2 报 `invalid option`。

关键在于**该函数在第一次推送之后才执行**（脚本结构为 `push_remote "$R"` → `verify_remote "$R"`，按 origin → backup 循环）。因此在 macOS 上，脚本会在 **Gitee 已推、GitHub 尚未推**时中止，双端不一致 —— 这正是审核方判定的「兼容性阻塞」。

v3.1 的另两处相关弱点：

- `done < <(git ls-remote "$R" 2>/dev/null)` —— 进程替换 ＋ `2>/dev/null` 双重吞掉失败。远端读不到时 `REMOTE_SHA` 为空，循环把**全部本地 ref** 报为「缺少」，无法区分「远端读不到」与「确实缺 ref」；且 `ls-remote` 的退出码从未被检查。
- `< <(...)` 在 bash 3.2 下 while 循环体跑在子 shell，`bad=1` 的赋值在部分写法下会丢失。

## 2. v3.2 的三处修改

| # | 修改 | 原因 |
|---|---|---|
| 1 | 去关联数组：远端清单写入 `mktemp` 临时文件，逐条用 `awk -v want="$ref" '$2 == want { print $1; exit }'` 精确匹配 ref | bash 3.2 无关联数组 |
| 2 | 显式判退出码：`git ls-remote` 与 `git for-each-ref` 各自 `if cmd >file; then rc=0; else rc=$?; fi`，非零即报「退出码 N，无法读取远端/本地 refs」并 `return 1` | 裁定明确要求「显式检查 ls-remote 的退出码」 |
| 3 | 去进程替换：while 循环改为 `done <"$TMP_LOCAL"` 文件重定向 | 规避 bash 3.2 子 shell 变量丢失 |

配套：新增 `cleanup_tmp()` ＋ `trap cleanup_tmp EXIT INT TERM` 清理临时文件；注释头按裁定改写为「锁由**调用方**持有，覆盖代理检查、双推与最终核验；**脚本内部不重复取锁**」（脚本本身未加锁，符合裁定）。

## 3. 沙箱六场景复验结果（Git Bash 5.3.15）

沙箱脚本：`.workbuddy/tmp/git-sync-verify4.sh`，每例新建 bare origin/backup + work 仓（含 2 次提交 + 1 个附注标签），backup 仓以**仓级** `core.hooksPath` 覆盖全局值（全局 `core.hooksPath` 指向 `~/.agent-tools/hooks`，会吞掉沙箱钩子 —— 上一轮已踩过）。

| 场景 | 构造 | 退出码 | 实际行为 |
|---|---|---|---|
| A 正常 | 无干预 | **0** | 双端 `master` 均为 `456eb8b…`；打印「双远端推送完成」 |
| B origin 推送失败 | origin URL 指向不存在路径 | **128** | `[sync] 推送 origin ...` 后 fatal；**backup 无任何 ref**（未被推） |
| C backup 推送失败 | backup URL 指向不存在路径 | **128** | origin 已推并核验通过；backup fatal 后中止 |
| D backup ref 被改写 | `post-receive` 钩子把 `refs/heads/master` 改回首个提交 | **1** | 报「远端 backup 的 refs/heads/master 为 `3b438c4…`，本地为 `6740c76…`」；本地与 backup 实际 SHA 已不一致 |
| E backup 标签被删 | `post-receive` 钩子 `update-ref -d refs/tags/v1` | **1** | 报「远端 backup 缺少 refs/tags/v1（本地 `7036005…`）」；backup 剩余 refs 仅 `refs/heads/master` |
| F `ls-remote` 失败 | PATH 前置 `git` 包装器，对 `ls-remote backup` 返回 128 | **1** | 报「**git ls-remote backup 退出码 128，无法读取远端 refs**」—— v3.1 在此场景只会误报「全部 ref 缺失」；origin 已推（失败发生在 origin 之后，符合结构） |

场景 F 是 v3.2 相对 v3.1 的实质改进：v3.1 无法区分「远端读不到」与「确实缺 ref」。

## 4. bash 3.2 兼容性静态扫描

扫描模式（排除 `^\s*#` 注释行后）：`(declare|local)\s+-[a-zA-Z]*A`、`<(`/`>(`、`\b(mapfile|readarray)\b`、`${var,,}`/`${var^^}`、`&>>`、`\bcoproc\b`、`;;&`、`(declare|local)\s+-[a-zA-Z]*n`。

**结果：非注释代码中零命中**。首轮扫描曾报 7 项不兼容，逐条核对后确认**全部命中在注释文字里**（v3.2 注释头本身在说明「已移除哪些 bash 4.0+ 特性」），属误报；排除注释后重扫通过。

`bash -n env/git-sync.sh` 语法检查通过。脚本 6,791 B / 155 行。

## 5. 未完成项（如实标注）

裁定要求「**再补跑 macOS 和 Git Bash 的失败场景**」。

- **Git Bash 侧：已完成**（上表六场景）。
- **macOS 侧：本机无法执行。** 本机仅有 Git Bash 5.3.15（cygwin）与 WSL Ubuntu-24.04 bash 5.2.21；`docker`、`busybox` 均不可用，无从获取 bash 3.2 运行时。因此我方只做到**静态兼容扫描 ＋ Git Bash 实跑**，**macOS Bash 3.2 的失败场景须由脚本所有者在 macOS 补跑**。

## 6. 项目仓 github 远端的实查差异

审核方陈述：「本机项目克隆也未配置名为 github 的远端，未独立核验该端项目 refs」。

本机实查（主仓 `C:\Users\Zhn_X\source\pCryoxy` 与 worktree `workbuddy-pc19a` 两侧均执行）：

```
$ git remote -v
github  https://github.com/jryx0/pCryoxy.git (fetch)
github  https://github.com/jryx0/pCryoxy.git (push)
origin  https://gitee.com/ParvaUltra/pCryoxy.git (fetch)
origin  https://gitee.com/ParvaUltra/pCryoxy.git (push)

$ git config --get-regexp '^remote\.'
remote.origin.url https://gitee.com/ParvaUltra/pCryoxy.git
remote.origin.fetch +refs/heads/*:refs/remotes/origin/*
remote.github.url https://github.com/jryx0/pCryoxy.git
remote.github.fetch +refs/heads/*:refs/remotes/github/*
```

**结论：`github` 远端在本机项目克隆中确实已配置**，与审核方陈述不符 —— 可能指审核方自身环境。

**处置**：裁定为「项目任务分支暂不镜像到 GitHub」，我方**未推 `github`、未做任何远端配置改动**。此差异仅作事实记录，供审核方与脚本/仓所有者判断是否需复核该端 refs。

## 7. 本轮分支文档改动（`434554b`）

仅 3 个 `docs/` 文件，零代码改动，`git diff --check` 通过：

| 文件 | 改动 |
|---|---|
| `docs/PC19a-ABI契约审批材料-形态A.md` | 头部新增第七轮裁定要点；§2 改动面按 C1/C2 细化（v2 可选扩展、输入输出各 16 MiB、Rust 单独解析可选符号）；§3 由「待确认五项」改为「C1–C5 已获审核意见，待会签」，逐项写入裁定行为约束（C3 的五步行为序列、C5 第 5 项交叉兼容）；§4 落点 2 边界；§5 回执方式改为会签 |
| `docs/PC19a-R2调用链与逐文件申请.md` | 头部新增第七轮裁定要点与待办；§10 当前边界增补；§11.1 错误出口改为 C4 固定映射并新增 C1–C5 裁定表；§11.2 选定落点 2 并写明边界（跨 crate 接口须会签、公开 DTO/IPC/依赖不在申请内）；§11.3 候选表合并为 15 行（`linux_runtime.rs` 符号装载与编排合一行、`pcryoxy.sysusers` 移出并单列「已移出」表） |
| `docs/PC19a-原生Linux点验与恢复清单.md` | 头部、§1.7、§3 增补第七轮：隔离目标机仍待回填三项、WSL2 继续仅作预验、E1/E2/E4/E5 继续暂停、数据根销毁单独确认、未授权实施/目标机写入/合入/结卡 |

分支已推送 origin（持 `git.lock` 排他句柄）：`8539372..434554b`；`ls-remote` 确认远端任务分支 `434554b81de9adf74d7f239849eb29d3e179d22e`、项目 main 仍 `48ed4d081bc85d4fad689adf0be4d3f709cb5d55`。

## 8. 第七轮裁定要点全文（C1–C5 与编排／白名单）

> 主件 §1 为摘要版；本节为裁定要点完整记录，供会签与后续复核。

- **C1／C1-附**：保持版本号 2，同意草案签名进入会签。将 `PC04ABI_v2_config_from_json` **明确定义为 v2 的可选扩展**。**先检查 `expected_abi_version`，版本不匹配时不解引用其他参数**。现有四个符号、结构布局和 `create_start` 的 protobuf 语义**保持原样**。**Rust 单独解析可选符号**，只有**明确请求 JSON 转换且符号缺失**时，才在该路径返回 `IncompatibleVersion`。
- **C2**：**JSON 输入与 protobuf 输出各限 16 MiB**。空指针、零长度或输入超限返回 `INVALID_ARGUMENT`(2)。**转换结果超过 16 MiB 也须拒绝，不交给 `create_start`**。桥 `.so` 的 **128 MiB 装载上限继续单列**。
- **C3**：**选 C3-a，首版用单次调用**。输入和输出均由**调用方分配、持有和释放**，桥**不保留跨调用指针**。版本匹配且输出长度指针有效后，**先将长度置零**。容量不足返回 `INVALID_ARGUMENT`(2)，**输出缓冲保持原样，已写长度为 0**。成功才写入完整 protobuf 并回填长度。**首版不接受 NULL 查询长度，也无需新增释放符号**。
- **C4**：同意固定映射。ABI 版本不匹配 `1`；非法参数、JSON 语法错误和容量问题 `2`；受限配置拒绝 `3`；`Build()` 失败 `5`；桥自身意外错误 `13`。JSON 转换后和原 protobuf 入口**继续使用同一受限配置校验**，**不新增公开错误码**。
- **C5**：同意原四项，**再补一项交叉兼容**。旧调用方加载新 `.so` 后，protobuf 路径照常运行；新宿主加载旧 `.so` 后，protobuf 路径也可继续运行，**只有 JSON 转换报告能力缺失**。**两组都需实跑，不只核对导出符号表**。
- **编排（落点 2）**：由 `runtime-host` 使用现有 `rewrite_inbounds()` 准备映射，向 `daemon-server` 交付**无需引用 `InboundSpec`** 的最小结果。`linux_runtime.rs` 继续负责编排桥启动和探测；最终监听复用已准备的映射。**跨 crate 所需的 Rust 接口要列入会签**；**公开 DTO、IPC 契约和 `daemon-server → plugin-xray` 依赖不在此次申请内**。inner 端口被占用、桥启动失败、探测失败**三条路径都须验证外部监听未开放**。
- **白名单**：17 行仍是候选。`linux_runtime.rs` 的符号装载与编排**归宿主侧、合为一行**，避免重复签认。`restricted_profile.go` 留在**只读核验清单**；无变更的 `pcryoxy.sysusers` **移出实施白名单**。`main.rs` 仍须 **PC-10 会签**。桥、ABI 契约和宿主所有者签认后，**再按实际修改的文件与函数放行**。
- **流程与目标机**：`git-sync.sh` v3.1 退回复修（见本详证 §1–§5）；**项目任务分支暂不镜像到 GitHub**；**隔离目标机仍待设备所有者回填**（虚机标识、快照恢复启动结果、实际执行人），回填后再审批账户、目录与 unit 操作；**现用 WSL2 继续仅作预验**，**数据根销毁单独确认**。
- PC-19a 继续 doing。**本轮完成设计审核，未授权实施、目标机写入、合入或结卡**。
