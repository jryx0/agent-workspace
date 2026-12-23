---
name: drive-sync
description: >-
  One-way Git-delta sync of local repositories (e.g. pCryoxy, agent-workspace/.agent-shared, agent-docs) to the mounted Google Drive folder for cloud Gemini read-only access. Enforces R1 secret guards, R3 zero-deletion on Drive, and R5 working-tree isolation.
agent_created: true
version: 1.0.0
metadata:
  source: "~/.agent-shared/skills/ops/drive-sync/SKILL.md"
  install: "bash ~/.agent-shared/env/install-skill.sh drive-sync"
---

# `drive-sync` — Git 差量单向同步至 Google Drive (v1.0.0)

> 上位规范：`~/.agent-shared/global/rules.md` (`R1`、`R3`、`R5`)。
> **核心机制**：直接从 Git 对象库读取 `origin/main`（或指定 ref）的差量 blob 写入本地挂载的 Google Drive（默认 `G:\我的云端硬盘\<repo>`），**不遍历/哈希 Drive 已有文件**（避免流式挂载卡死），**不切换本地分支**，**不删除 Drive 文件**。

## 1. 前置检查
1. 确认本机已启动 **Google Drive for Desktop**（默认挂载点 `G:\我的云端硬盘`）。若未挂载，**立即停手并提示人类启动 Google Drive for Desktop**（避免改用 `gdrive` CLI 批量上传触发 403 配额限流）。
2. 默认同步基准为 `origin/main`；若人类要求同步特定分支（如 `HEAD` 或特性分支），使用 `--ref <ref>`。

## 2. 常用命令
脚本路径（已安装副本内 `scripts/drive-sync.py`，或原件 `~/.agent-shared/skills/ops/drive-sync/scripts/drive-sync.py`）：

```powershell
# 1. 仅同步 pCryoxy 的 origin/main（默认 fetch 后按 .view-sync.txt 做 Git 差量）
python "$HOME\.gemini\config\skills\drive-sync\scripts\drive-sync.py" --repo pCryoxy

# 2. 仅同步 ~/.agent-shared 到 agent-workspace
python "$HOME\.gemini\config\skills\drive-sync\scripts\drive-sync.py" --repo agent-workspace

# 3. 一次同步常用双仓（pCryoxy + agent-workspace）
python "$HOME\.gemini\config\skills\drive-sync\scripts\drive-sync.py" --all

# 4. 预览差异（不写盘） / 强制全量覆盖（不删旧文件） / 指定其他分支
python "$HOME\.gemini\config\skills\drive-sync\scripts\drive-sync.py" --repo pCryoxy --dry-run
python "$HOME\.gemini\config\skills\drive-sync\scripts\drive-sync.py" --repo pCryoxy --full
python "$HOME\.gemini\config\skills\drive-sync\scripts\drive-sync.py" --repo pCryoxy --ref HEAD --no-fetch
```

## 3. 硬边界
- **`R1` 密钥拦截**：严禁同步 `config/`、`tmp/`、`.git/`、`*.key`/`*.pem`/`*.ppk`/`.env*` 及含私钥/PAT 特征的文件；命中即阻断退出。
- **`R3` 零删除**：Git 中已删除的文件仅在输出中计数提示（`deleted_not_removed`），**绝不在 Drive 上执行删除或移动**。
- **`R5` 工作区零干扰**：全程只读 Git 对象库，不切换或修改本地工作区当前分支与未提交改动。
