# 本机工具清单 — hzh-mac-b

> 由 `env/tools-scan.sh --write` 自动生成，**请勿手工编辑**（改动会在下次扫描被覆盖）。
> 来源类型与基线定义见 `env/toolchain.md`；新装/升级工具后必须重跑本脚本并提交。

## 扫描信息

| 项 | 值 |
|---|---|
| 设备 | `hzh-mac-b` |
| 扫描时间 | 2026-12-05 14:06 UTC+8 |
| 主机名 | `MacBook-Pro-von-mzh.local` |
| 脚本 | `env/tools-scan.sh` (v1.8.3) |

## 工具明细

| 工具 | 版本 | 状态 | 路径 | PATH 可见 | 用途 |
|---|---|---|---|---|---|
| git | 2.54.0 | ✅ 可用（复用） | /usr/bin/git | 是 | 版本控制 |
| python | 3.9.6 | ⚠️ 低于基线 3.11 | /usr/bin/python3 | 是 | Python 运行时 |
| node | - | ❌ 未安装 | - | - | Node 运行时 |
| npm | - | ❌ 未安装 | - | - | Node 包管理器 |
| pnpm | - | ❌ 未安装 | - | - | Node 包管理器（可选） |
| gh | - | ❌ 未安装 | - | - | GitHub CLI（可选） |
| gitleaks | - | ❌ 未安装 | - | - | 密钥扫描 pre-commit hook |
| jq | 1.7.1-apple | ✅ 可用（复用） | /usr/bin/jq | 是 | JSON 处理（可选） |
| curl | 8.7.1 | ✅ 可用（复用） | /usr/bin/curl | 是 | 网络请求 |
| unzip | 6.00 | ✅ 可用（复用） | /usr/bin/unzip | 是 | 解压 |
| ssh | 10.5p1 | ✅ 可用（复用） | /usr/bin/ssh | 是 | SSH 客户端 |
| ssh-keygen | 10.5p1 | ✅ 可用（复用） | /usr/bin/ssh-keygen | 是 | SSH 密钥工具 |
| puttygen | - | ❌ 未安装 | - | - | PuTTY 密钥转换（可选） |
| rclone | - | ❌ 未安装 | - | - | 云存储同步（本机按决策不装） |
| docker | 29.4.3 | ✅ 可用（复用） | /usr/local/bin/docker | 是 | 容器（可选） |
| ffmpeg | - | ❌ 未安装 | - | - | 音视频处理（可选） |

> 统计：可用 7 / 未安装 8 / 低于基线 1 ｜ 扫描时间 2026-12-05 14:06 ｜ 设备 `hzh-mac-b`
