#!/usr/bin/env bash
# env/git-sync.sh — 双远端推送（规范 S5.1b / v3.1）
# 用法：bash ~/.agent-shared/env/git-sync.sh            （在 ~/.agent-shared 内）
#       cd ~/.agent-docs && bash ~/.agent-shared/env/git-sync.sh   （文档仓，layout.md#S2.3a）
# 推送前自动执行 env/proxy-check.sh --quiet；异常即停并报告人类（禁止临时代理绕过）。
# 文档仓（根目录含 .docs-sync-ignore）推送前另跑 env/docs-filter.py --ref HEAD，命中即停。
# 推送顺序：origin (Gitee 主库) -> backup (GitHub 备份库)；禁止只推一个远端。
#
# v3.1 修复（2026-12-11，PC-19a 第六轮裁定要求单列的共享工具缺陷）：
#   1. 原实现 `git push <R> --all && git push <R> --tags` 中，`--all` 是 && 列表的**前项**，
#      其失败被 `set -e` 豁免（bash 规则：&& 列表中非末尾命令的失败不触发退出）。
#      后果：origin 或 backup 的 `--all` 推送失败时脚本**不中止**，仍打印「双远端推送完成」
#      并以 0 退出 —— 误报双远端一致，而实际双端已不一致。
#      现拆为独立语句，任一 push 失败立即以非零退出。
#   2. 新增推送后核验：逐远端 `git ls-remote`，要求本地 `refs/heads` 与 `refs/tags`
#      全部存在于远端且 SHA 一致；缺失或不一致即非零退出并列出具体 ref。
#   已知未修复（须脚本所有者决定，见 handoff/notes 缺陷单）：本脚本不取
#   `~/.agent-tools/run/git.lock` 排他锁。直接内嵌取锁会与「调用方已按规范手工取锁」
#   的现状自锁（等待 60 秒后中止），故本次不加，避免引入回归。

set -euo pipefail

ENV_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_HOME="${AGENT_HOME:-$(dirname "$(dirname "$ENV_DIR")")}"
SHARED="$(git rev-parse --show-toplevel 2>/dev/null || echo "$AGENT_HOME/.agent-shared")"
cd "$SHARED"

for R in origin backup; do
  if ! git remote get-url "$R" >/dev/null 2>&1; then
    echo "[sync] 仓库 $SHARED 未配置远端 ${R}，已中止（须同时具备 origin 与 backup）。" >&2
    exit 1
  fi
done

if [ -f "$SHARED/.docs-sync-ignore" ]; then
  PY=""
  for c in python3 python; do
    if "$c" -c "" >/dev/null 2>&1; then PY="$c"; break; fi
  done
  if [ -z "$PY" ] || ! "$PY" "$ENV_DIR/docs-filter.py" --root "$SHARED" --ref HEAD; then
    echo "[sync] 文档仓三层过滤未通过或无法执行，已中止推送（layout.md#S2.3c）。" >&2
    exit 1
  fi
fi

if [ -f "$ENV_DIR/proxy-check.sh" ]; then
  echo "[sync] 推送前核对代理与双远端 (proxy-check.sh) ..."
  if ! PROXY_CHECK_REPO="$SHARED" bash "$ENV_DIR/proxy-check.sh" --quiet; then
    echo "[sync] 代理或双远端核对未通过，已中止推送。请按上方 [REMIND] 提示处理，禁止临时代理绕过。" >&2
    exit 1
  fi
fi

push_remote() {
  local R="$1"
  echo "[sync] 推送 $R ..."
  # 必须是独立语句：写成 `git push "$R" --all && git push "$R" --tags` 时，
  # 前项失败会被 set -e 豁免，导致失败被掩盖（v3.1 修复点 1）。
  git push "$R" --all
  git push "$R" --tags
}

verify_remote() {
  local R="$1"
  local -A REMOTE_SHA=()
  local sha ref remote_sha bad=0

  while read -r sha ref; do
    [ -n "${ref:-}" ] || continue
    REMOTE_SHA["$ref"]="$sha"
  done < <(git ls-remote "$R" 2>/dev/null)

  while read -r ref sha; do
    [ -n "${ref:-}" ] || continue
    remote_sha="${REMOTE_SHA[$ref]:-}"
    if [ -z "$remote_sha" ]; then
      echo "[sync] 核验失败：远端 $R 缺少 $ref（本地 $sha）" >&2
      bad=1
    elif [ "$remote_sha" != "$sha" ]; then
      echo "[sync] 核验失败：远端 $R 的 $ref 为 $remote_sha，本地为 $sha" >&2
      bad=1
    fi
  done < <(git for-each-ref --format='%(refname) %(objectname)' refs/heads refs/tags)

  return "$bad"
}

for R in origin backup; do
  push_remote "$R"
  if ! verify_remote "$R"; then
    echo "[sync] 远端 $R 推送后核验未通过，已中止。双远端可能不一致，请人工复核后再处理。" >&2
    exit 1
  fi
  echo "[sync] 远端 $R 推送并核验通过。"
done

echo "[sync] 双远端推送完成（已逐远端 ls-remote 核验本地 refs 全部到位且 SHA 一致）。"
