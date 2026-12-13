# 设备档案：zhn-tbxg2iah-win

- hostname: Zhn-TBXG2IAH
- os: win（Windows，Git Bash 为主、PowerShell 为辅；**WSL2 可用但当前受限**：默认分发 Ubuntu-24.04、默认版本 2，2026-11-12 10:23 人类提供 `wsl --status` 实测输出。规范 `rules.md` 三-2 明令「不使用 WSL」，故 **WSL 不得作为工作区、不得在其中 clone `~/.agent-shared`、不得配置第二套 git 身份**；是否允许其作为百度网盘 Skill 的「工具运行时」待人类裁决，见 zhn-docs-kb 第 8.7 节冲突警示）
- **WSL 执行边界**：当前 WorkBuddy 会话沙箱把 `wsl.exe` 列入程序黑名单（2026-11-12 实测被拦截，未重试未绕过），Agent 不能直接执行 WSL 命令；WSL 内安装/登录/测试由人类在终端执行，或人类在安全中心调整策略并明确授权后再由 Agent 执行。
- **角色：主设备（2026-11-04 暂定，负责月度记忆压缩；人类注明后续会改）**
- 运行时: Git 2.55.0 / Python 3.13.14 / Node v22.22.2
- **工具清单权威来源：`memory/devices/tools-zhn-tbxg2iah-win.md`**（由 `env/tools-scan.sh --write` 自动生成，2026-11-05 首次扫描：可用 11 / 未装 5；基线定义见 `env/toolchain.md`）。以下为补充说明，版本以自动清单为准。
- 工具: gitleaks v8.30.1（~/.agent-tools/bin，已加入用户 PATH；全局 core.hooksPath 指向 ~/.agent-tools/hooks 的 pre-commit）；rclone **不安装**——百度网盘冷备改用 NAS 自带云同步工具（人类在 NAS 侧配置）
- 路径映射:
  - `~/` → `C:\Users\Zhn_X\`
  - `~/.agent-shared` → `C:\Users\Zhn_X\.agent-shared`
  - `~/.agent-tools` → `C:\Users\Zhn_X\.agent-tools`
  - `~/.agent-docs` → `C:\Users\Zhn_X\.agent-docs`（本地普通目录，同步载体待定，见下方更正节）
  - `~/source` → `C:\Users\Zhn_X\source`（**项目代码根，规范 v1.8**；主 worktree `~/source/<项目名>`，agent worktree `~/source/<项目名>.wt/<agent名>/`；不入 Git）
- **agent 端口段分配（v1.8）**: trae=9200-9299，workbuddy=9300-9399；保留 9101/9102 为 MCP
- `~/.agent-docs` 映射（文档同步区）:
  - 同步工具: **WPS 网盘（企业版，中建三局）**，以共享文件夹方式单独同步
  - 实际联接: `~/.agent-docs`（Junction）→ `C:\Users\Zhn_X\WPSDrive\1645591772\WPS企业云盘\中建三局\我的企业文档\agent-docs`
  - `docs://<路径>` → 解析到 `~/.agent-docs/<路径>`（2026-11-04 联接读写测试通过）
  - ⚠️ **WPS 网盘无 Linux 同步客户端**：Linux/Termux 设备上 `docs://` 引用不可直接解析，走金山文档网页版手动获取，或经 NAS 中转

> **【更正 2026-11-04 17:10】** 上方 WPS 联接映射已废弃：WPS 同步方案放弃（配置冲突事故，复盘见 org.md 同日条目）。当前 `~/.agent-docs` = 本地普通目录（22 文件，内容完整），WPS 企业云盘侧已清空。`docs://` 引用仅本机可解析；同步载体待人类重新选定（候选：坚果云等），选定后更新本节。

- `nas://` 解析: → `Z:\`（Git Bash `/z/`，SMB 已挂载，2026-11-04 验证可达，总容量 22T；规范目录 `Z:\backup\`、`Z:\docs\` 已创建）
- 网络代理: github.com 走 SOCKS5 代理 `socks5://127.0.0.1:10808`（git 全局作用域配置 `http.https://github.com.proxy`，2026-11-04 已验证；Gitee 直连不受影响。代理客户端未运行时 GitHub 推拉会失败，届时先启动代理）
- 密钥: config/ 暂未分发；核对清单含 putty-oraclevps.ppk、putty-printer-monitor.ppk 两项（待人类复制）
- 端口登记:
  - 9101 MCP 文件系统（规范保留，未启动）
  - 9102 MCP Git 操作（规范保留，未启动）



## 规范注入点（v1.8.5，2026-11-05 09:15）
- 平台全局指令：已由人类配置（左下角头像 → 设置 → 个性化 →「给 WorkBuddy 的指令」），所有新会话自动注入；内容以设置界面为准，基准模板见 `env/project-AGENTS-hook.md` A 段。指令只在会话开始时注入，当前会话不会重载。
- 项目侧：`~/source/` 下项目 AGENTS.md 按 〇 ② 首部挂接；prnmgt 挂接在 `agent/workbuddy/agents-md-hook`（85de576）待人类合并。
- 提交身份：worktree 内用 `git -c` 一次性指定；`~/source/prnmgt` 主仓库署名已恢复为 张皓 <hao.zhang@gmail.com>，`~/.agent-shared` 仍为 zhn <997524210@qq.com>。

[@workbuddy @zhn-tbxg2iah-win 2026-11-09 08:46 UTC+8] 【Git 代理配置修正（v1.8.9）】修前：全局 `http.proxy=socks5h://127.0.0.1:10808` + `http.https://github.com.proxy=socks5://127.0.0.1:10808`，Gitee 被误带代理、代理软件一关 origin 与 backup 同时失败；改前全量备份 `~/.agent-tools/run/git-global-config-backup-20261109-0840.txt`。修后：`git config --global --unset http.proxy`，**仅保留** GitHub 专用 `socks5://127.0.0.1:10808`；Gitee origin 直连、GitHub backup 经 v2rayN/xray 10808。Windows 系统代理 `ProxyEnable=0`（不影响 git 显式配置）；会话级 `HTTP_PROXY`/`HTTPS_PROXY` 由平台动态分配（本会话 60050，昨日 57893/62212），**禁止写入 git 全局配置**。自检入口：`bash ~/.agent-shared/env/proxy-check.sh`（只读，异常退出码 1 并打印 `[REMIND][需人类处理]`），`git sync` 推送前必跑；本次修复后退出码 0、双远端与本地一致。

[@antigravity @zhn-tbxg2iah-win~zhn-x-w 2026-11-25 14:54 UTC+8] 【设备补充】新增登记 Agent `antigravity` 专属端口段：`9400-9499`（沿用本机 9200/9300 递增约定；`trae=9200-9299`、`workbuddy=9300-9399`、`antigravity=9400-9499`）。

[@copilot @zhn-tbxg2iah-win~zhn-x-w 2026-12-01 15:40 UTC+8] 【现行文档同步例外（自 _devices.md 迁入）】`~/.agent-docs` 仍为本地原件，执行人类 2026-11-13 裁定的受控例外：飞书索引与按需拉取，不启用实时同步，不以网盘反向覆盖原件。对外交付副本走百度网盘，NAS 自带云同步独占冷备。旧 WPS 方案已废止。本机为 cloud-relay 候选（未验收），Drive 未挂载；挂载后在本档案登记实际 drive-mount 路径。

[@copilot @zhn-tbxg2iah-win~zhn-x-w 2026-12-05 10:12 UTC+8] 【文档仓状态（规范 v3.0.7）】`~/.agent-docs` 目标形态为 agent-docs Git 仓工作副本（`[spec/layout.md#S2.3]`），同步工具方案全部废止，上方 WPS 与「同步载体待定」各节不再适用。本机现状：仍是本地普通目录、非 Git 仓，未做 bootstrap，未建 `.docs-sync-ignore` 与 `local-private/`；迁移待人类裁定不合规文件落点后执行。NAS 镜像与附件归档目录未建，docs 的 Drive 视图未挂载。

[@copilot @zhn-tbxg2iah-win~zhn-x-w 2026-12-05 10:35 UTC+8] 【agent-docs 已迁移】`~/.agent-docs` 现为 agent-docs Git 仓工作副本：分支 `main` 跟踪 `origin/main`，远端 `origin`=Gitee、`backup`=GitHub，首次提交 2f43de8（95 个文件）。未设仓库级 user 配置，提交沿用全局身份。已装 `.git/hooks/pre-commit`（三层过滤，接在全局 gitleaks 钩子之后）。`.docs-sync-ignore` 当前使 15 个文件仅留本机（`工作/`、pyc 缓存、账号信息文件、Xray 目录中含在用凭据的 4 份文档及 `备份/`）。NAS 镜像、附件归档目录与 docs 的 Drive 视图仍未建立。

[@copilot @zhn-tbxg2iah-win~zhn-x-w 2026-12-05 10:56 UTC+8] 【agent-docs 本机状态更新】HEAD 3274d66，跟踪 99 个文件。仅留本机 11 个：`工作/` 6 个、pyc 缓存 2 个、`local-private/` 下 3 个（账号信息整理.html；`local-private/技术资料/261116｜部署｜Xray代理服务/备份/` 下的 VPS 备份包与校验文件，自原目录移入）。`.docs-sync-ignore` 现只含 `local-private/`、`工作/`、`__pycache__/`、`*.pyc`。

[@antigravity @zhn-tbxg2iah-win~zhn-x-w 2026-12-07 14:07 UTC+8] 【cloud-relay 验收启用】本机 `cloud-relay=yes`（2026-12-07 S5.4a 五步验收通过，人类确认）。传输通道：`env/view-sync-publish.py`（于 `%LOCALAPPDATA%\Temp\pcryoxy-drive-stage` 独立暂存，不占 `~/.agent-shared`、`~/.agent-docs` 或 `~/source`）+ 本机 `gdrive` CLI 增量同步（仅限 `readonly`、`mkdir`、`upload`、`update`，严禁任何 Drive 删除/移入回收站）。Drive 根 ID：`agent-workspace`=`1DkXbjAFqPo4Hyf9_o8v8nm9LvXyycO7y`、`pCryoxy`=`1reRxaUQv2lY6GKBMZzf9FmtF3QLxy7QL`、`cloud-inbox`=`1lCnvGTKNIOnVvifVa5oiIddY2o6ukjFK`。
[@antigravity @zhn-tbxg2iah-win~zhn-x-w 2026-12-14 00:21 UTC+8] 【Drive 独立挂载登记】已安装 Google Drive for Desktop 134.0.1.0 并挂载独立盘符 `drive-mount = G:\我的云端硬盘\`（视图根：`G:\我的云端硬盘\agent-workspace\`、`G:\我的云端硬盘\pCryoxy\`、`G:\我的云端硬盘\agent-docs\`，与 `~/.agent-shared`、`~/.agent-docs`、`~/source` 零重叠）。后续 `S5.4e` 发布优先直接使用 `env/view-sync-publish.py --drive-root "G:\我的云端硬盘\<repo>"` 单向写入（写完须确认 Drive 同步完成再通知云端），本机 `gdrive` CLI 保留作备选与云端可见性核验；严禁任何 Drive 删除/移入回收站。
