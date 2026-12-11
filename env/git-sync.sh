#!/usr/bin/env bash
# env/git-sync.sh — 双远端推送（规范 S5.1b / v3.2）
# 用法：bash ~/.agent-shared/env/git-sync.sh            （在 ~/.agent-shared 内）
#       cd ~/.agent-docs && bash ~/.agent-shared/env/git-sync.sh   （文档仓，layout.md#S2.3a）
# 推送前自动执行 env/proxy-check.sh --quiet；异常即停并报告人类（禁止临时代理绕过）。
# 文档仓（根目录含 .docs-sync-ignore）推送前另跑 env/docs-filter.py --ref HEAD，命中即停。
# 推送顺序：origin (Gitee 主库) -> backup (GitHub 备份库)；禁止只推一个远端。
#
# 锁（第七轮裁定）：排他锁 ~/.agent-tools/run/git.lock 由**调用方**持有，范围覆盖
#   代理检查、双推与最终核验；本脚本内部**不重复取锁**。
#
# v3.2 修复（2026-12-11，第七轮裁定：v3.1 在 macOS Bash 3.2 存在兼容性阻塞，退回复修）：
#   1. v3.1 的 verify_remote 使用 `local -A REMOTE_SHA=()`（关联数组，bash 4.0+）。
#      在 macOS 自带 /bin/bash 3.2 上报 `invalid option`；该函数在**第一次推送之后**
#      才执行，故脚本可能在 Gitee 已推、GitHub 尚未推时中止，双端不一致。
#      现改为**不依赖任何数组**：远端清单写入临时文件，逐条用 awk 精确匹配 ref。
#   2. 显式检查 `git ls-remote` 与 `git for-each-ref` 的退出码。v3.1 用
#      `2>/dev/null` 加进程替换，失败被静默吞掉，仅表现为「全部 ref 缺失」，
#      无法区分「远端读不到」与「确实缺 ref」。
#   3. 去除进程替换 `< <(...)`，改用临时文件重定向，规避 bash 3.2 下
#      while 循环跑在子 shell、变量赋值丢失的风险。
#
# 兼容性：仅使用 bash 3.2 可用特性 —— 无关联数组、无 mapfile/readarray、
#   无 ${var,,}/${var^^}、无 &>>、无 coproc、无 ;;&、无进程替换。
#   已在 Git Bash 5.3 沙箱复验；**macOS Bash 3.2 实跑本机无法执行**，
#   须由脚本所有者在 macOS 补跑失败场景（见 handoff 缺陷单）。
#
# v3.1 修复（2026-12-11，第六轮裁定要求单列的共享工具缺陷）：
#   1. 原实现 `git push <R> --all && git push <R> --tags` 中，`--all` 是 && 列表的
#      **前项**，其失败被 `set -e` 豁免（bash 规则：&& 列表中非末尾命令失败不触发退出）。
#      后果：origin 或 backup 的 `--all` 推送失败时脚本**不中止**，仍打印
#      「双远端推送完成」并以 0 退出 —— 误报双远端一致，而实际双端已不一致。
#      现拆为独立语句，任一 push 失败立即以非零退出。
#   2. 新增推送后核验：逐远端 `git ls-remote`，要求本地 refs/heads 与 refs/tags
#      全部存在于远端且 SHA 一致；缺失或不一致即非零退出并列出具体 ref。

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

# 临时文件清理（v3.2：不再使用关联数组，改用文件承载远端/本地 ref 清单）
TMP_REMOTE=""
TMP_LOCAL=""
cleanup_tmp() {
  if [ -n "${TMP_REMOTE:-}" ]; then rm -f "$TMP_REMOTE"; fi
  if [ -n "${TMP_LOCAL:-}" ]; then rm -f "$TMP_LOCAL"; fi
  TMP_REMOTE=""
  TMP_LOCAL=""
}
trap cleanup_tmp EXIT INT TERM

verify_remote() {
  local R="$1"
  local bad=0 ls_rc=0 fe_rc=0 ref sha remote_sha

  TMP_REMOTE="$(mktemp "${TMPDIR:-/tmp}/git-sync-remote.XXXXXX")" || {
    echo "[sync] 核验失败：无法创建临时文件（mktemp）。" >&2
    TMP_REMOTE=""
    return 1
  }
  TMP_LOCAL="$(mktemp "${TMPDIR:-/tmp}/git-sync-local.XXXXXX")" || {
    echo "[sync] 核验失败：无法创建临时文件（mktemp）。" >&2
    TMP_LOCAL=""
    return 1
  }

  # v3.2 修复点 2：显式检查退出码，不得静默吞掉失败。
  if git ls-remote "$R" >"$TMP_REMOTE" 2>/dev/null; then
    ls_rc=0
  else
    ls_rc=$?
  fi
  if [ "$ls_rc" -ne 0 ]; then
    echo "[sync] 核验失败：git ls-remote $R 退出码 $ls_rc，无法读取远端 refs。" >&2
    cleanup_tmp
    return 1
  fi

  if git for-each-ref --format='%(refname) %(objectname)' refs/heads refs/tags >"$TMP_LOCAL" 2>/dev/null; then
    fe_rc=0
  else
    fe_rc=$?
  fi
  if [ "$fe_rc" -ne 0 ]; then
    echo "[sync] 核验失败：git for-each-ref 退出码 $fe_rc，无法读取本地 refs。" >&2
    cleanup_tmp
    return 1
  fi

  # v3.2 修复点 1：用 awk 精确匹配 ref，替代 bash 4.0+ 的关联数组。
  # 重定向自文件（非管道、非进程替换），循环体在当前 shell 执行，bad 不会丢失。
  while read -r ref sha; do
    [ -n "${ref:-}" ] || continue
    remote_sha="$(awk -v want="$ref" '$2 == want { print $1; exit }' "$TMP_REMOTE")"
    if [ -z "$remote_sha" ]; then
      echo "[sync] 核验失败：远端 $R 缺少 $ref（本地 $sha）" >&2
      bad=1
    elif [ "$remote_sha" != "$sha" ]; then
      echo "[sync] 核验失败：远端 $R 的 $ref 为 $remote_sha，本地为 $sha" >&2
      bad=1
    fi
  done <"$TMP_LOCAL"

  cleanup_tmp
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
