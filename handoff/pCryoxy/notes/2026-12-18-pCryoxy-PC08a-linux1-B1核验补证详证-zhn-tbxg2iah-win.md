---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
---

# 08 · PC-08a-linux1 · B1 离线核验补证详证（补 `ac4e5aa`）

依据 [G 复审 `4a050bf` §08](2026-12-18-G登记08离线核验授权与09接线准入-hzh-mac-b.md) 第 26 行补证要求，在原有授权范围内为 [`ac4e5aa`](2026-12-18-pCryoxy-PC08a-linux1-B1离线实物独立核验详证-zhn-tbxg2iah-win.md) 补齐原始命令、实际退出码、来源与缺失项声明及与 2026-12-14 原提案的逐项对照。

## 1. `ac4e5aa` 核验原始命令与实际退出码

| 序号 | 执行对象与目的 | 原始命令（脱敏完整命令） | 实际退出码 | 关键实测输出 |
|---|---|---|---:|---|
| 1 | `pCryoxy` 干净状态、`core-lock.json` 与 `supervisor.rs` L75–115 只读核对 | `git -C "C:/Users/Zhn_X/source/pCryoxy" status --porcelain`、`git -C "C:/Users/Zhn_X/source/pCryoxy.wt/antigravity-pc08a-linux1" status --porcelain`、`git -C "C:/Users/Zhn_X/source/pCryoxy" show c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d:contracts/core-lock.json \| sha256sum`、`git -C "C:/Users/Zhn_X/source/pCryoxy" show c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d:crates/plugin-xray/src/supervisor.rs \| sed -n "75,115p"`（经 Git Bash） | `0` | 两工作树均为空；`core-lock.json` SHA-256 `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`；确认 `pin_from_lock` 读 `executable.{size,sha256}` |
| 2 | 缓存目录清单与 `pCryoxy.md` 溯源检索 | `python -c "import os ... os.listdir('C:\\Users\\Zhn_X\\.agent-tools\\cache\\pCryoxy'); ... search pCryoxy.md for b651f7e1 / Xray-linux-64.zip"` | `0` | `Xray-linux-64.zip` `16754078` B（mtime `2026-12-14 16:50:44 UTC+8`），无 `.dgst`/`.sha256`；命中 `pCryoxy.md` L769 |
| 3a | 内联 `python -c` / heredoc 试跑（引号转义语法失败，未执行检验） | PowerShell 内联 `python -c "..."` 与 `bash -c 'python - <<'\''EOF'\'' ...'` | `1`（两次） | 均因 PowerShell 引号转义报 `SyntaxError` / bash heredoc 语法错，未进入检验 |
| 3b | 内存只读 ZIP/ELF/Go `buildinfo` 核验与临时脚本清理 | `python "C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc08a-linux1-verify\inspect_zip.py"`；随后 `Remove-Item -LiteralPath 'C:\Users\Zhn_X\.agent-shared\tmp\antigravity\zhn-x-w\pc08a-linux1-verify' -Recurse -Force` | `0`（均） | `zip` 大小/SHA-256 匹配、`testzip()=None`、5 成员清单、双读 `xray` `35434620` B / `e87bce58...`、ELF64+`.go.buildinfo`；清理返回 `False` |
| 4 | 提交 `ac4e5aa`、`gitleaks` 扫描与双远端推送核验 | 持 `git.lock` 执行 `git add -- <3 files>`、`git commit`、`gitleaks.exe git C:/Users/Zhn_X/.agent-shared --log-opts="HEAD~1..HEAD" --no-banner`、`bash "$SHARED/env/git-sync.sh"` | `0` | 提交 `ac4e5aa92547de00fdeee5bcfeae86cb9287ff53`；`gitleaks` 扫 10.96 KB `no leaks found`；`origin` 与 `backup` `ls-remote` 均一致 |

> 注：序号 4 之前曾有一次 `python -c` 校验 BOM/CRLF 因 PowerShell 引号语法报 `SyntaxError`（`rc=1`），但 `git add`/提交/`gitleaks`/`git-sync.sh` 全流程退出码为 `0`；本地亦已通过 `inspect_zip.py` 与 Python UTF-8 写入保证无 BOM 与 LF。

## 2. 来源记录与缺失项明示

- **已记录来源证据**：
  1. `contracts/core-lock.json`（`ce035473...`）：声明 `linux`/`x86_64` 资产 `Xray-linux-64.zip` 来源为 `https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-64.zip`，`upstream.tag = v26.11.9`，`upstream.commit = 676eaf66f8f05d4d558ee7a74b4736623d3feeb9`，`publishedAt = 2026-11-09T05:31:16Z`。
  2. [pCryoxy.md](../../memory/projects/pCryoxy.md) L769 与 [2026-12-14 原提案](../../handoff/2026-12-14-pCryoxy-PC08a-linux1认领与私有转换提案-workbuddy-zhn-tbxg2iah-win.md) §2：记录该 ZIP 于 2026-12-14 下载并落盘于本机 `~/.agent-tools/cache/pCryoxy/Xray-linux-64.zip`（文件 mtime `2026-12-14 16:50:44 UTC+8`；同目录另有 `xray-v26.11.9-linux-64/`，mtime `2026-12-14 16:50:50 UTC+8`，本次未触碰、未执行）。
- **明确缺失项（不推论、不代填）**：
  1. `~/.agent-tools/cache/pCryoxy/` 中**无**上游 `.dgst`、`.sha256`、`.sig` 伴随文件，亦**无** 2026-12-14 下载时的 HTTP/CLI 原始日志。
  2. `xray` 原始字节中**未检出** `26.11.9` 或 `676eaf66` 明文 ASCII；`.go.buildinfo` 中主模块为 `mod github.com/xtls/xray-core (devel)`，**无** `vcs.revision` / `vcs.time` 字段。
  3. `xray` ELF 中**无** `PT_INTERP`、`PT_DYNAMIC`、`PT_NOTE` / `NT_GNU_ABI_TAG` / `NT_GNU_BUILD_ID`（系 `CGO_ENABLED=0` 纯 Go 静态链接，**不可**填入或宣称 GNU libc ABI）。
  4. 本次未执行 `xray version`（授权明确禁止执行核心），亦**不追认** 2026-12-14 的 WSL 执行记录。
  5. `zf.read("xray")` 与 `zf.open("xray")` 均基于 Python `zipfile` 与同一验证会话，仅作自我双通道防错，不替代锁负责人按原裁决对实物的独立核实。

## 3. 与 2026-12-14 原作者报告的逐项对照

对照 [2026-12-14 原提案](../../handoff/2026-12-14-pCryoxy-PC08a-linux1认领与私有转换提案-workbuddy-zhn-tbxg2iah-win.md) §2（`workbuddy@zhn-tbxg2iah-win~zhn-x-w`）：

| 核对项 | 2026-12-14 原报告记录 | `#pc08a-linux1-verify` 本机离线复算 (`ac4e5aa`) | 对照结论 |
|---|---|---|---|
| `Xray-linux-64.zip` 大小 | `16,754,078` B | `16,754,078` B | 一致（且与 `core-lock.json` 一致） |
| `Xray-linux-64.zip` SHA-256 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | 一致（且与 `core-lock.json` 一致） |
| 包内 `xray` 路径与权限 | 解压 `xray`，保留执行位 | 根成员 `xray`（唯一 ELF/可执行），`0o100755` (`-rwxr-xr-x`) | 一致 |
| 包内 `xray` 实际字节数 | `35,434,620` B | `35,434,620` B（`zf.read` 与 `zf.open` 双读一致） | 一致 |
| 包内 `xray` SHA-256 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | 一致 |
| 静态目标 / ABI / Go 工具链 | `ELF`（file）；`go1.27.3 linux/amd64` | ELF64 LSB `ET_EXEC` `x86_64`，`CGO_ENABLED=0` 纯 Go 静态链接（无 `PT_INTERP`/`PT_DYNAMIC`/GNU ABI tag），`go1.27.3` `GOOS=linux` `GOARCH=amd64` `GOAMD64=v1` | 补实静态无 GNU ABI 依据 |
| 自报版本 `26.11.9` / `676eaf66` | WSL 实跑 `xray version` 报 `26.11.9 ... 676eaf6` | 未执行核心，静态原始字节未检出 `26.11.9`/`676eaf66` 明文 ASCII | 不追认旧 WSL 执行，待另批真核实证 |

## 4. 保留边界

- 原授权仅限 `#pc08a-linux1-verify`，不转授其他身份；未重做 `b5a2a22` 原生机制验证，未改产品、依赖、`contracts/core-lock.json` 或 `crates/core-updater/src/core_version/tests.rs`（后者按 G 建议待锁负责人与测试维护者会签报批），未启动 WSL、未设 `PC07_XRAY_BIN`、未解除忽略、未下载或执行核心；原实施认领 `#pc08a-linux1` 不变。
