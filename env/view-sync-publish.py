#!/usr/bin/env python3
"""Publish a Git -> Drive view and its S5.4b `.view-sync.txt` header.

Spec: global/spec/cloud-agent.md#S5.4b and global/spec/cloud-relay.md#S5.4e. Stdlib only; runs on a
terminal relay or inside a human-run Colab notebook after a read-only clone.
One repo per target root; the allowlist lives in env/view-allowlist/<repo>.txt.
An allowlist headed `# filter: docs` also runs env/docs-filter.py (layout.md#S2.3c)
on every file before anything is written; the same command publishes the
agent-docs NAS mirror (`--dest-root`). `# filter: source` is for project repos:
secret-like files block the run, binaries and files over 1 MB are left out.
Allowlist lines starting with `!` exclude paths. Never deletes or renames anything in the target.

Example (Colab, after drive.mount and a fresh clone of origin/main):
  python env/view-sync-publish.py --repo agent-workspace \
    --drive-root "/content/drive/MyDrive/agent-workspace" \
    --by colab --publisher "human@colab~<account>#<run-id>"
Example (agent-docs; rules and suspended state come from the shared repo):
  python ~/.agent-shared/env/view-sync-publish.py --repo agent-docs \
    --repo-dir ~/.agent-docs --shared-dir ~/.agent-shared \
    --dest-root <docs view or NAS mirror root> --by terminal --publisher <signature>
"""
import argparse
import datetime as dt
import fnmatch
import hashlib
import importlib.util
import os
import re
import subprocess
import sys

HARD_DENY_PREFIXES = ("config/", "tmp/", ".git/", "cloud-inbox/")
HARD_DENY_NAMES = (".view-sync.txt", ".compact-lock", "git.lock")
HARD_DENY_SUFFIXES = (".log", ".lock")
MAX_BYTES = 100 * 1024 * 1024
UTC8 = dt.timezone(dt.timedelta(hours=8))
STATE_LINE = re.compile(
    r"^# view-sync commit=([0-9a-f]{40}) time=(\S+) by=(terminal|colab) state=(ready|updating|blocked)$")


def die(msg):
    sys.stderr.write("[view-sync] BLOCKED: " + msg + "\n")
    sys.exit(1)


def git(repo, *args, binary=False):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if r.returncode != 0:
        die("git %s failed: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout if binary else r.stdout.decode("utf-8").strip()


def git_ok(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True).returncode == 0


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_allowlist(path, repo):
    if not os.path.isfile(path):
        die("allowlist not found: %s (each repo needs its own approved list)" % path)
    meta, patterns, excludes = {}, [], []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            m = re.match(r"^#\s*(repo|approval|filter):\s*(.+)$", line)
            if m:
                meta[m.group(1)] = m.group(2).strip()
            elif line.startswith("!") and len(line) > 1:
                excludes.append(line[1:].strip())
            elif line and not line.startswith("#"):
                patterns.append(line)
    if meta.get("repo") != repo:
        die("allowlist repo=%r does not match --repo %r" % (meta.get("repo"), repo))
    if not meta.get("approval", "").startswith("approved"):
        die("allowlist approval is %r; a human must approve it before publishing" % meta.get("approval"))
    if meta.get("filter", "docs") not in ("docs", "source"):
        die("allowlist filter %r is unknown" % meta.get("filter"))
    if not patterns:
        die("allowlist has no patterns")
    return patterns, excludes, meta.get("filter")


def glob_parts(parts, pats):
    """Glob per path segment: `*` never crosses `/`; `**` spans zero or more segments."""
    if not pats:
        return not parts
    if pats[0] == "**":
        return any(glob_parts(parts[i:], pats[1:]) for i in range(len(parts) + 1))
    return bool(parts) and fnmatch.fnmatchcase(parts[0], pats[0]) and glob_parts(parts[1:], pats[1:])


def seg_match(path, pattern):
    return glob_parts(path.split("/"), pattern.split("/"))


SOURCE_SECRET_NAMES = (".env*", "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore", "id_rsa*", "id_ed25519*")
SOURCE_MAX_BYTES = 1024 * 1024


def load_docs_filter():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs-filter.py")
    if not os.path.isfile(path):
        die("docs filter not found next to this script: %s" % path)
    spec = importlib.util.spec_from_file_location("docs_filter", path)
    df = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(df)
    return df


def source_filter(repo_dir, entries):
    """Project source: block on secret-like files, leave out binaries and files over 1 MB."""
    df = load_docs_filter()
    kept, skipped, problems = [], 0, []
    for rel, obj in entries:
        name = rel.rsplit("/", 1)[-1].lower()
        hit = next((p for p in SOURCE_SECRET_NAMES if fnmatch.fnmatchcase(name, p)), None)
        if hit:
            problems.append((rel, "file name pattern %s" % hit))
            continue
        if int(git(repo_dir, "cat-file", "-s", obj)) > SOURCE_MAX_BYTES:
            skipped += 1
            continue
        data = git(repo_dir, "cat-file", "blob", obj, binary=True)
        if b"\0" in data:
            skipped += 1
            continue
        rules = [rule for rule, rx in df.CONTENT_RULES if rx.search(data)]
        if rules:
            problems.append((rel, "content matches " + ", ".join(rules)))
            continue
        kept.append((rel, obj))
    if problems:
        for rel, v in problems[:20]:
            sys.stderr.write("[view-sync] source-filter %s: %s\n" % (rel, v))
        die("source filter blocked %d file(s); remove the secret or exclude the path with `!` in the "
            "allowlist after review; nothing was published" % len(problems))
    if skipped:
        print("[view-sync] source filter left out %d binary or over-1MB file(s)" % skipped)
    return kept


def docs_filter_check(repo_dir, commit, entries):
    """Run the agent-docs three-layer filter on the files about to be published."""
    df = load_docs_filter()

    def show(name):
        ref = "%s:%s" % (commit, name)
        return git(repo_dir, "show", ref, binary=True).decode("utf-8", "replace") \
            if git_ok(repo_dir, "cat-file", "-e", ref) else None

    ignore_text = show(df.IGNORE_FILE)
    problems = [(df.IGNORE_FILE, v) for v in df.check_config(ignore_text, show(".gitignore"))]
    try:
        rules = df.parse_ignore(ignore_text)
    except ValueError as e:
        die(str(e))
    for rel, obj in entries:
        size = int(git(repo_dir, "cat-file", "-s", obj))
        problems += [(rel, v) for v in df.check_entry(
            rel, size, lambda o=obj: git(repo_dir, "cat-file", "blob", o, binary=True), rules)]
    if problems:
        for rel, v in problems[:20]:
            sys.stderr.write("[view-sync] docs-filter %s: %s\n" % (rel, v))
        die("docs filter blocked %d finding(s); nothing was published" % len(problems))


def denied(path):
    if path.startswith("/") or path.startswith("./") or ".." in path.split("/"):
        return True
    name = path.rsplit("/", 1)[-1]
    return (path.startswith(HARD_DENY_PREFIXES) or name in HARD_DENY_NAMES
            or name.endswith(HARD_DENY_SUFFIXES))


def parse_existing(view_file):
    """Return (commit, repo) of the current header, or (None, None) when unparseable."""
    if not os.path.isfile(view_file):
        return None, None
    with open(view_file, encoding="utf-8", errors="replace") as f:
        text = f.read()
    lines = text.splitlines()
    repo = None
    for line in lines:
        m = re.match(r"^repo:\s*(\S+)\s*$", line)
        if m:
            repo = m.group(1)
    if lines:
        m = STATE_LINE.match(lines[0])
        if m:
            return m.group(1), repo
    return None, repo


def parse_suspended(text):
    ids, active = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            active = line.strip() == "## Active Suspended Tasks"
            continue
        if not active or not line.startswith("|") or set(line) <= set("|- "):
            continue
        cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
        if len(cells) < 2 or cells[0] == "Project":
            continue
        task = cells[1].split("`")[0].split()[0].strip("`")
        ids.append("%s/%s" % (cells[0], task))
    return ids


def lock_state(args):
    if args.by == "colab":
        return "clear" if args.confirm_no_compaction else "unknown"
    lock = os.path.join(os.path.expanduser(args.local_shared), "memory", ".compact-lock")
    return "locked" if os.path.exists(lock) else "clear"


def render(commit, now, by, state, body):
    head = "# view-sync commit=%s time=%s by=%s state=%s\n" % (commit, now, by, state)
    return head + body


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    script_shared = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    agent_home = os.environ.get("AGENT_HOME") or os.path.dirname(script_shared)
    mapped_shared = os.path.join(agent_home, ".agent-shared")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", required=True, help="registered repo name; one Drive root per repo")
    p.add_argument("--repo-dir", default=".", help="clean clone of the repo")
    p.add_argument("--drive-root", "--dest-root", dest="drive_root", required=True,
                   help="target root for THIS repo only (Drive view or NAS mirror)")
    p.add_argument("--by", required=True, choices=("terminal", "colab"))
    p.add_argument("--publisher", required=True, help="agent@device~account#session or human@colab~<account>#<run-id>")
    p.add_argument("--remote", default="origin")
    p.add_argument("--branch", default="main")
    p.add_argument("--allowlist", help="default: <shared-dir>/env/view-allowlist/<repo>.txt")
    p.add_argument("--shared-dir", help="agent-workspace clone for rules/suspended (default: --repo-dir)")
    p.add_argument("--local-shared", default=mapped_shared, help="terminal only: where memory/.compact-lock is checked")
    p.add_argument("--confirm-no-compaction", action="store_true",
                   help="colab only: human confirmed no terminal is compacting or relaying")
    p.add_argument("--init-confirmed", action="store_true",
                   help="human confirmed first init / replacement of an unparseable legacy header")
    p.add_argument("--no-fetch", action="store_true")
    args = p.parse_args()

    repo_dir = os.path.abspath(os.path.expanduser(args.repo_dir))
    shared_dir = os.path.abspath(os.path.expanduser(args.shared_dir)) if args.shared_dir else repo_dir
    drive_root = os.path.abspath(os.path.expanduser(args.drive_root))
    allowlist = args.allowlist or os.path.join(shared_dir, "env", "view-allowlist", args.repo + ".txt")
    if not os.path.isdir(drive_root):
        die("drive root does not exist: %s" % drive_root)
    real_drive = os.path.realpath(drive_root)
    for forbidden in (mapped_shared, os.path.join(agent_home, ".agent-docs"),
                      os.path.join(agent_home, "source"), repo_dir, shared_dir):
        fr = os.path.realpath(forbidden)
        if real_drive == fr or real_drive.startswith(fr + os.sep) or fr.startswith(real_drive + os.sep):
            die("drive root overlaps a Git workspace: %s" % forbidden)

    patterns, excludes, content_filter = load_allowlist(allowlist, args.repo)
    if not args.no_fetch:
        git(repo_dir, "fetch", "--quiet", args.remote, args.branch)
        if shared_dir != repo_dir:
            git(shared_dir, "fetch", "--quiet", "origin", "main")
    candidate = git(repo_dir, "rev-parse", "--verify", "%s/%s^{commit}" % (args.remote, args.branch))
    shared_ref = git(shared_dir, "rev-parse", "--verify", "origin/main^{commit}")

    view_file = os.path.join(drive_root, ".view-sync.txt")
    old_commit, old_repo = parse_existing(view_file)
    if old_repo and old_repo != args.repo:
        die("existing view belongs to repo %r; never mix repos in one Drive root" % old_repo)
    if old_commit:
        if not git_ok(repo_dir, "cat-file", "-e", old_commit + "^{commit}"):
            die("view commit %s is unknown to this repo" % old_commit)
        if not git_ok(repo_dir, "merge-base", "--is-ancestor", old_commit, candidate):
            die("view commit %s is not an ancestor of %s (rollback/divergence)" % (old_commit, candidate))
    elif not args.init_confirmed:
        die("no S5.4b header found; first init or legacy replacement needs --init-confirmed by a human")

    rules_text = git(shared_dir, "show", shared_ref + ":global/rules.md", binary=True).decode("utf-8")
    m = re.search(r"\(v(\d+\.\d+\.\d+)", rules_text.splitlines()[0])
    if not m:
        die("cannot read rules version from global/rules.md")
    rules_version = "v" + m.group(1)
    susp_bytes = git(shared_dir, "show", shared_ref + ":memory/suspended.md", binary=True)
    susp_ids = parse_suspended(susp_bytes.decode("utf-8"))

    entries = []
    for rec in git(repo_dir, "ls-tree", "-r", "-z", candidate, binary=True).split(b"\0"):
        if not rec:
            continue
        meta, path = rec.decode("utf-8").split("\t", 1)
        mode, kind, obj = meta.split()
        if kind != "blob" or mode in ("120000", "160000") or denied(path):
            continue
        if any(seg_match(path, pat) for pat in patterns) and not any(seg_match(path, pat) for pat in excludes):
            entries.append((path, obj))
    if content_filter == "source":
        entries = source_filter(repo_dir, entries)
    if not entries:
        die("allowlist matched no files at %s" % candidate)
    if content_filter == "docs":
        docs_filter_check(repo_dir, candidate, entries)

    lock_before = lock_state(args)
    now = dt.datetime.now(UTC8).isoformat(timespec="seconds")
    write_text(view_file, render(candidate, now, args.by, "updating",
                                 "state: updating\nHEAD: %s\nsync_time: %s\nby: %s\nrepo: %s\n"
                                 % (candidate, now, args.by, args.repo)))

    published = []
    for path, obj in sorted(entries, key=lambda e: e[0].encode("utf-8")):
        data = git(repo_dir, "cat-file", "blob", obj, binary=True)
        if len(data) > MAX_BYTES:
            die("file exceeds 100MB: %s" % path)
        digest = sha256(data)
        target = os.path.join(drive_root, *path.split("/"))
        current = None
        if os.path.isfile(target):
            with open(target, "rb") as f:
                current = sha256(f.read())
        if current != digest:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as f:
                f.write(data)
        with open(target, "rb") as f:
            if sha256(f.read()) != digest:
                die("read-back hash mismatch: %s" % path)
        published.append((path, digest))

    lock_after = lock_state(args)
    lock = "locked" if "locked" in (lock_before, lock_after) else lock_after
    state = "blocked" if lock == "locked" else "ready"
    ids = ", ".join(susp_ids)
    body = ["state: %s" % state, "HEAD: %s" % candidate, "sync_time: %s" % now, "by: %s" % args.by,
            "repo: %s" % args.repo, "rules_version: %s" % rules_version, "compact_lock: %s" % lock,
            "suspended:", "  source: memory/suspended.md", "  sha256: %s" % sha256(susp_bytes),
            "  count: %d" % len(susp_ids), "  ids: [%s]" % ids, "publisher: %s" % args.publisher, "files:"]
    for path, digest in published:
        body += ["  - path: %s" % path, "    sha256: %s" % digest]
    text = render(candidate, now, args.by, state, "\n".join(body) + "\n")
    write_text(view_file, text)
    with open(view_file, encoding="utf-8") as f:
        if f.read() != text:
            die("read-back of .view-sync.txt failed")
    print("[view-sync] %s %s@%s files=%d compact_lock=%s" % (state, args.repo, candidate[:12], len(published), lock))
    print("[view-sync] local write != Drive sync: confirm the header is visible in Drive before telling the cloud.")
    return 0 if state == "ready" else 2


if __name__ == "__main__":
    sys.exit(main())
