# PC-19a 第七轮裁定接收与 git-sync.sh v3.2 复修

- project: pCryoxy ｜ author: `workbuddy@zhn-tbxg2iah-win~zhn-x-w` ｜ 2026-12-11 09:40 UTC+8 ｜ MiniMax-M4
- 分支 `agent/workbuddy/pc19a` @ `434554b81de9adf74d7f239849eb29d3e179d22e`（基座 `48ed4d0`，已推 origin）
- PC-19a **doing**；R2 未实施；E1/E2 暂不放行、E4/E5 继续暂停；未合入未结卡
- **裁定由人类直接转达，共享仓无第七轮裁定提交号**
- 详证：`handoff/notes/2026-12-11-pCryoxy-PC19a第七轮裁定接收详证-zhn-tbxg2iah-win.md`（含裁定要点全文 §8）

## 1. 裁定要点（摘要）

**ABI 形态 A 可进入会签，建议保留 ABI v2、采用编排落点 2。实施白名单尚未生效，E1/E2/E4/E5 继续暂停。**

- **C1／C1-附**：保持版本号 2；符号**定义为 v2 可选扩展**；先检查 `expected_abi_version`，版本不匹配不解引用其他参数；现有四符号／结构布局／`create_start` protobuf 语义保持原样；**Rust 单独解析可选符号**，仅在明确请求 JSON 转换且符号缺失时该路径返回 `IncompatibleVersion`。
- **C2**：JSON 输入与 protobuf 输出**各限 16 MiB**；空指针／零长度／输入超限 → `2`；**转换结果超限也须拒绝，不交给 `create_start`**；`.so` 的 128 MiB 上限继续单列。
- **C3**：**选 C3-a，首版单次调用**；输入输出均由调用方分配／持有／释放，桥不保留跨调用指针；版本匹配且长度指针有效后**先将长度置零**；容量不足 → `2`、缓冲保持原样、已写长度为 0；成功才写完整 protobuf 并回填长度；首版不接受 NULL 查询长度，无需新增释放符号。
- **C4**：固定映射 —— 版本不匹配 `1`；非法参数／JSON 语法错误／容量问题 `2`；受限配置拒绝 `3`；`Build()` 失败 `5`；桥意外错误 `13`；两条入口同一受限校验，不新增公开错误码。
- **C5**：原四项 ＋ **交叉兼容** —— 旧调用方＋新 `.so`、新宿主＋旧 `.so` **两组都需实跑**，后者 protobuf 路径须可继续运行、只有 JSON 转换报告能力缺失；不只核对导出符号表。
- **编排**：**选落点 2** —— `runtime-host` 用现有 `rewrite_inbounds()` 准备映射，向 `daemon-server` 交付无需引用 `InboundSpec` 的最小结果；`linux_runtime.rs` 继续编排桥启动与探测；最终监听复用已准备映射。**跨 crate Rust 接口须列入会签**；**公开 DTO、IPC 契约与 `daemon-server → plugin-xray` 依赖不在此次申请内**。三条路径都须验证外部监听未开放。
- **白名单**：17 行仍是候选；`linux_runtime.rs` 符号装载与编排**合为一行**；`restricted_profile.go` 留只读核验清单；无变更的 `pcryoxy.sysusers` **移出实施白名单**；`main.rs` 仍须 PC-10 会签；三方签认后按实际修改的文件与函数放行。
- **流程**：v3.1 **退回复修**；**任务分支暂不镜像到 GitHub**；**隔离目标机仍待回填**（虚机标识、快照恢复启动结果、实际执行人）。
- PC-19a 继续 doing；**本轮完成设计审核，未授权实施、目标机写入、合入或结卡**。

## 2. git-sync.sh v3.2 复修（已实施）

1. **去关联数组**：`local -A REMOTE_SHA=()`（bash 4.0+；macOS bash 3.2 报 invalid option，且该函数在**第一次推送之后**才执行 → Mac 上可能在 Gitee 已推、GitHub 未推时中止）改为「远端清单写临时文件 ＋ `awk` 精确匹配 ref」。
2. **显式判退出码**：`ls-remote` 与 `for-each-ref` 各自判退出码，非零即报「退出码 N，无法读取 refs」并中止（v3.1 用 `2>/dev/null` ＋ 进程替换，失败被静默吞掉）。
3. **去进程替换**：`< <(...)` 改文件重定向，规避 bash 3.2 子 shell 变量丢失。
4. **锁**：按裁定「锁由调用方持有，覆盖代理检查、双推与最终核验，脚本内部不重复取锁」—— 脚本**不加锁**。

**Git Bash 5.3 沙箱六场景**：正常 → 0；origin 失败 → 128 且 backup 未被推；backup 失败 → 128；backup 分支 ref 被钩子改写 → 1 并报两端 SHA；backup 标签被钩子删除 → 1 并报缺失；**`ls-remote` 返回 128 → 1 并明确报「git ls-remote backup 退出码 128」**（v3.1 在此场景只误报「全部 ref 缺失」）。

**静态扫描**：排除注释行后非注释代码**零命中** bash 4.0+ 专有语法；`bash -n` 通过。首轮 7 项命中经核对**全部在注释文字里**，属误报。

**未完成项**：**macOS Bash 3.2 实跑本机无法执行**（本机仅 Git Bash 5.3.15、WSL bash 5.2.21；无 docker／busybox）。裁定要求的 macOS 失败场景**须由脚本所有者在 macOS 补跑**。

## 3. 一处需澄清的差异

**项目仓 `github` 远端在本机确实已配置**（主仓与 worktree 两侧 `git remote -v` 均显示 `github https://github.com/jryx0/pCryoxy.git`，`git config` 亦有 `remote.github.url`／`fetch`），与审核方「本机项目克隆也未配置名为 github 的远端」的陈述不符 —— 可能指审核方自身环境。裁定为**暂不镜像到 GitHub**，我方**未推、未改动任何远端配置**，仅作事实记录。

## 4. 当前边界

PC-19a 保持 doing；R2 未实施；E1/E2 暂不放行、E4/E5 继续暂停；未合入未结卡。
本轮只动共享仓 `env/git-sync.sh` 与 handoff/notes/memory，以及项目分支 `docs/`（3 个文件，零代码改动，`git diff --check` 通过）。
