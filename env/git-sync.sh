#!/usr/bin/env bash
# env/git-sync.sh — 双远端推送（规范 S5.1b / v3.0）
# 用法：bash ~/.agent-shared/env/git-sync.sh            （在 ~/.agent-shared 内）
#       cd ~/.agent-docs && bash ~/.agent-shared/env/git-sync.sh   （文档仓，layout.md#S2.3a）
# 推送前自动执行 env/proxy-check.sh --quiet；异常即停并报告人类（禁止临时代理绕过）。
# 文档仓（根目录含 .docs-sync-ignore）推送前另跑 env/docs-filter.py --ref HEAD，命中即停。
# 推送顺序：origin (Gitee 主库) -> backup (GitHub 备份库)；禁止只推一个远端。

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

echo "[sync] 推送 origin (Gitee 主库) ..."
git push origin --all && git push origin --tags
echo "[sync] 推送 backup (GitHub 备份库) ..."
git push backup --all && git push backup --tags
echo "[sync] 双远端推送完成。"
