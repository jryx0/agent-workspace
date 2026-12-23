#!/usr/bin/env python3
"""One-way Git-delta sync from local repos to mounted Google Drive.

Stdlib only. Reads directly from Git object database (leaves working tree
untouched per R5), skips reading/hashing existing Drive files (prevents Drive
Stream stalls), enforces R1 secret guards, and never deletes Drive files (R3).
"""
import argparse
import datetime as dt
import os
import re
import subprocess
import sys

MAX_BYTES = 1048576
DEFAULT_REPOS = ("pCryoxy", "agent-workspace")

PROJECT_EXCLUDED_EXACT = {"pnpm-lock.yaml"}
PROJECT_EXCLUDED_PREFIXES = (
    "crates/tauri-app/gen/schemas/",
    "node_modules/",
    "target/",
    "dist/",
    "build/",
    ".git/",
)

DENY_PREFIXES = ("config/", "tmp/", ".git/", "__pycache__/")
DENY_EXTS = (".key", ".pem", ".ppk", ".p12", ".pfx")
SECRET_CONTENT_RE = [
    ("private_key", re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("github_pat", re.compile(rb"\b(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("google_api_key", re.compile(rb"\bAIza[0-9A-Za-z_-]{35}\b")),
]
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def detect_agent_home() -> str:
    env_home = os.environ.get("AGENT_HOME")
    if env_home:
        return os.path.abspath(os.path.expanduser(env_home))
    # When installed under ~/.gemini/config/skills/drive-sync/scripts/, fall back to ~/.agent-shared parent or ~
    here = os.path.abspath(__file__)
    cur = os.path.dirname(here)
    for _ in range(6):
        if os.path.basename(cur) == ".agent-shared":
            return os.path.dirname(cur)
        cur = os.path.dirname(cur)
    return os.path.expanduser("~")


def default_drive_root() -> str:
    env_root = os.environ.get("DRIVE_ROOT")
    if env_root:
        return os.path.abspath(os.path.expanduser(env_root))
    if os.name == "nt":
        return r"G:\我的云端硬盘"
    return os.path.expanduser("~/drive-views")


def resolve_repo_src(repo: str, agent_home: str, override: str | None) -> str:
    if override:
        return os.path.abspath(os.path.expanduser(override))
    if repo == "agent-workspace":
        return os.path.join(agent_home, ".agent-shared")
    if repo == "agent-docs":
        return os.path.join(agent_home, ".agent-docs")
    return os.path.join(agent_home, "source", repo)


def read_rules_version(agent_home: str) -> str:
    rules_path = os.path.join(agent_home, ".agent-shared", "global", "rules.md")
    if os.path.isfile(rules_path):
        with open(rules_path, "r", encoding="utf-8", errors="replace") as f:
            first = f.readline()
        m = re.search(r"(v[0-9]+\.[0-9]+(?:\.[0-9]+)?)", first)
        if m:
            return m.group(1)
    return "unknown"


def git_out(repo_dir: str, *args: str, binary: bool = False):
    r = subprocess.run(["git", "-C", repo_dir, *args], capture_output=True)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {err}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace").strip()


def git_ok(repo_dir: str, *args: str) -> bool:
    return subprocess.run(["git", "-C", repo_dir, *args], capture_output=True).returncode == 0


def read_view_head(view_file: str) -> str | None:
    if not os.path.isfile(view_file):
        return None
    with open(view_file, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("HEAD:"):
                val = line.split(":", 1)[1].strip()
                if SHA_RE.match(val):
                    return val
    return None


def update_view_header(view_file: str, full_sha: str, repo: str, rules_ver: str) -> str:
    utc8 = dt.timezone(dt.timedelta(hours=8))
    now_iso = dt.datetime.now(utc8).replace(microsecond=0).isoformat()
    lines = []
    if os.path.isfile(view_file):
        with open(view_file, "r", encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()

    new_lines = []
    seen_head = seen_sync = seen_rules = seen_repo = False
    for idx, line in enumerate(lines):
        if idx == 0 and line.startswith("# view-sync "):
            new_lines.append(
                f"# view-sync commit={full_sha} time={now_iso} by=terminal state=ready"
            )
            continue
        if line.startswith("HEAD: "):
            new_lines.append(f"HEAD: {full_sha}")
            seen_head = True
        elif line.startswith("sync_time: "):
            new_lines.append(f"sync_time: {now_iso}")
            seen_sync = True
        elif line.startswith("rules_version: "):
            new_lines.append(f"rules_version: {rules_ver}")
            seen_rules = True
        elif line.startswith("repo: "):
            new_lines.append(f"repo: {repo}")
            seen_repo = True
        else:
            new_lines.append(line)

    if not lines:
        new_lines = [
            f"# view-sync commit={full_sha} time={now_iso} by=terminal state=ready",
            "state: ready",
            f"HEAD: {full_sha}",
            f"sync_time: {now_iso}",
            "by: terminal",
            f"repo: {repo}",
            f"rules_version: {rules_ver}",
        ]
    else:
        if not seen_head:
            new_lines.insert(1, f"HEAD: {full_sha}")
        if not seen_sync:
            new_lines.insert(2, f"sync_time: {now_iso}")
        if not seen_repo:
            new_lines.insert(3, f"repo: {repo}")
        if not seen_rules:
            new_lines.insert(4, f"rules_version: {rules_ver}")

    with open(view_file, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(new_lines) + "\n")
    return now_iso


def check_r1_path(rel: str) -> str | None:
    low = rel.lower()
    base = os.path.basename(low)
    if (
        low.startswith(DENY_PREFIXES)
        or "/__pycache__/" in low
        or low.endswith(DENY_EXTS)
        or base == ".env"
        or base.startswith(".env.")
        or base.startswith("id_rsa")
        or base == "git.lock"
    ):
        return f"R1 denied path/filename: {rel}"
    return None


def check_r1_content(rel: str, data: bytes) -> str | None:
    for rule_name, rx in SECRET_CONTENT_RE:
        if rx.search(data):
            return f"R1 denied content ({rule_name}) in: {rel}"
    return None


def sync_one(
    repo: str,
    src_dir: str,
    dst_dir: str,
    ref: str,
    agent_home: str,
    rules_ver: str,
    do_fetch: bool,
    force_full: bool,
    dry_run: bool,
) -> int:
    if not os.path.isdir(os.path.join(src_dir, ".git")):
        print(f"[ERR] Not a git repo: {src_dir}", file=sys.stderr)
        return 1

    if do_fetch and ref.startswith("origin/"):
        branch = ref.split("/", 1)[1]
        subprocess.run(
            ["git", "-C", src_dir, "fetch", "origin", branch],
            capture_output=True,
        )

    target_sha = git_out(src_dir, "rev-parse", ref)
    view_file = os.path.join(dst_dir, ".view-sync.txt")
    prev_sha = None if force_full else read_view_head(view_file)

    if prev_sha == target_sha:
        print(f"[{repo}] up-to-date ({target_sha[:7]} -> {dst_dir})")
        return 0

    if repo == "agent-docs":
        docs_filter = os.path.join(agent_home, ".agent-shared", "env", "docs-filter.py")
        if os.path.isfile(docs_filter):
            r = subprocess.run(
                [sys.executable, docs_filter, "--root", src_dir, "--ref", target_sha]
            )
            if r.returncode != 0:
                print(f"[ERR] [{repo}] docs-filter.py blocked sync.", file=sys.stderr)
                return 2

    use_delta = bool(
        prev_sha and git_ok(src_dir, "merge-base", "--is-ancestor", prev_sha, target_sha)
    )

    candidates: list[tuple[str, str]] = []
    deleted_not_removed: list[str] = []

    if use_delta:
        mode = "delta"
        raw = git_out(
            src_dir,
            "-c",
            "core.quotepath=false",
            "diff",
            "--name-status",
            "-z",
            f"{prev_sha}..{target_sha}",
            binary=True,
        )
        tokens = [t.decode("utf-8") for t in raw.split(b"\x00") if t]
        i = 0
        while i < len(tokens):
            st = tokens[i]
            i += 1
            if st.startswith(("R", "C")):
                _old = tokens[i]
                new_p = tokens[i + 1]
                i += 2
                candidates.append((st[0], new_p))
            elif st == "D":
                del_p = tokens[i]
                i += 1
                deleted_not_removed.append(del_p)
            else:
                p = tokens[i]
                i += 1
                candidates.append((st, p))
    else:
        mode = "full"
        raw = git_out(
            src_dir,
            "-c",
            "core.quotepath=false",
            "ls-tree",
            "-r",
            "-z",
            target_sha,
            binary=True,
        )
        for rec in raw.split(b"\x00"):
            if not rec:
                continue
            meta, path_b = rec.split(b"\t", 1)
            parts = meta.decode("ascii").split()
            if parts[1] == "blob":
                candidates.append(("A", path_b.decode("utf-8")))

    is_project = repo not in ("agent-workspace", "agent-docs")
    written, skipped_excluded, skipped_large, skipped_binary = [], [], [], []
    staged_payloads: list[tuple[str, bytes]] = []

    for _st, rel in candidates:
        low = rel.lower()
        if is_project and (
            rel in PROJECT_EXCLUDED_EXACT or low.startswith(PROJECT_EXCLUDED_PREFIXES)
        ):
            skipped_excluded.append(rel)
            continue

        r1_err = check_r1_path(rel)
        if r1_err:
            print(f"[ERR] [{repo}] {r1_err}", file=sys.stderr)
            return 2

        size = int(git_out(src_dir, "cat-file", "-s", f"{target_sha}:{rel}"))
        if is_project and size > MAX_BYTES:
            skipped_large.append(f"{rel} ({size}B)")
            continue

        data = git_out(src_dir, "cat-file", "blob", f"{target_sha}:{rel}", binary=True)
        if is_project and b"\x00" in data:
            skipped_binary.append(rel)
            continue

        r1_content_err = check_r1_content(rel, data)
        if r1_content_err:
            print(f"[ERR] [{repo}] {r1_content_err}", file=sys.stderr)
            return 2

        staged_payloads.append((rel, data))

    if dry_run:
        base_lbl = prev_sha[:7] if prev_sha else "none"
        print(
            f"[{repo}] DRY-RUN mode={mode} {base_lbl}..{target_sha[:7]} -> {dst_dir} | "
            f"would_write={len(staged_payloads)} skipped_excluded={len(skipped_excluded)} "
            f"skipped_binary={len(skipped_binary)} skipped_large={len(skipped_large)} "
            f"deleted_not_removed={len(deleted_not_removed)}"
        )
        for rel, data in staged_payloads[:20]:
            print(f"  [WRITE] {rel} ({len(data)} B)")
        if len(staged_payloads) > 20:
            print(f"  ... ({len(staged_payloads) - 20} more)")
        return 0

    os.makedirs(dst_dir, exist_ok=True)
    for rel, data in staged_payloads:
        dst_path = os.path.join(dst_dir, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        with open(dst_path, "wb") as f:
            f.write(data)
        if os.path.getsize(dst_path) != len(data):
            print(f"[ERR] [{repo}] Size mismatch after write: {rel}", file=sys.stderr)
            return 3
        written.append((rel, len(data)))

    now_iso = update_view_header(view_file, target_sha, repo, rules_ver)
    base_lbl = prev_sha[:7] if prev_sha else "none"
    print(
        f"[{repo}] SYNCED mode={mode} {base_lbl}..{target_sha[:7]} -> {dst_dir} | "
        f"written={len(written)} skipped_excluded={len(skipped_excluded)} "
        f"skipped_binary={len(skipped_binary)} skipped_large={len(skipped_large)} "
        f"deleted_not_removed={len(deleted_not_removed)} sync_time={now_iso}"
    )
    for rel, sz in written[:20]:
        print(f"  [OK] {rel} ({sz} B)")
    if len(written) > 20:
        print(f"  ... ({len(written) - 20} more)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", action="append", help="repo name (repeatable), e.g. pCryoxy, agent-workspace")
    p.add_argument("--all", action="store_true", help="sync default pair: pCryoxy + agent-workspace")
    p.add_argument("--src", help="override local git repo path (single --repo only)")
    p.add_argument("--drive-root", help="override mounted Google Drive root (default: G:\\我的云端硬盘)")
    p.add_argument("--dst", help="override target folder inside Drive (single --repo only)")
    p.add_argument("--ref", default="origin/main", help="git ref to export (default: origin/main)")
    p.add_argument("--no-fetch", action="store_true", help="skip git fetch origin <branch>")
    p.add_argument("--full", action="store_true", help="force full tree export instead of delta")
    p.add_argument("--dry-run", action="store_true", help="preview changes without writing to Drive")
    args = p.parse_args()

    repos = list(args.repo or [])
    if args.all:
        for r in DEFAULT_REPOS:
            if r not in repos:
                repos.append(r)
    if not repos:
        p.error("Specify --repo <name> or --all")
    if len(repos) > 1 and (args.src or args.dst):
        p.error("--src and --dst can only be used with a single --repo")

    drive_root = (
        os.path.abspath(os.path.expanduser(args.drive_root))
        if args.drive_root
        else default_drive_root()
    )
    if not os.path.isdir(drive_root):
        print(
            f"[ERR] Google Drive root not mounted: {drive_root}. "
            "Start Google Drive for Desktop or pass --drive-root.",
            file=sys.stderr,
        )
        return 1

    agent_home = detect_agent_home()
    rules_ver = read_rules_version(agent_home)

    for repo in repos:
        src_dir = resolve_repo_src(repo, agent_home, args.src)
        dst_dir = (
            os.path.abspath(os.path.expanduser(args.dst))
            if args.dst
            else os.path.join(drive_root, repo)
        )
        rc = sync_one(
            repo=repo,
            src_dir=src_dir,
            dst_dir=dst_dir,
            ref=args.ref,
            agent_home=agent_home,
            rules_ver=rules_ver,
            do_fetch=not args.no_fetch,
            force_full=args.full,
            dry_run=args.dry_run,
        )
        if rc != 0:
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
