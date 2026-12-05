#!/usr/bin/env python3
"""Three-layer filter for the agent-docs repo (spec: global/spec/layout.md#S2.3c).

L1 user ignore list (.docs-sync-ignore, built-in local-private/)
L2 sensitive file names and content (R1)
L3 format allowlist (text, scripts, images, pdf, Office), 1 MB cap, other binaries blocked
Stdlib only. Read-only except --bootstrap, which only adds missing files.
Reports path and rule name only; never prints matched content.

  docs-filter.py --root ~/.agent-docs                     # working tree
  docs-filter.py --root ~/.agent-docs --staged            # index, before commit
  docs-filter.py --root ~/.agent-docs --ref origin/main   # before NAS/Feishu/Drive distribution
  docs-filter.py --root ~/.agent-docs --pair <payload>::<target-rel-path> [--pair ...]   # relay batch
  docs-filter.py --root ~/.agent-docs --bootstrap         # ignore list, .gitignore lines, local-private/, hook
Exit: 0 pass, 1 violations, 2 usage or environment error.
"""
import argparse
import fnmatch
import io
import os
import re
import subprocess
import sys
import zipfile

# Text formats are checked for NUL bytes; a file without extension counts as script/config text.
TEXT_EXT = (".md", ".txt", ".json", ".ndjson", ".yaml", ".yml", ".toml", ".csv", ".svg", ".mmd",
            ".html", ".htm", ".conf", ".ini",
            ".sh", ".py", ".ps1", ".bat", ".cmd", ".js", ".sql", ".kt", ".rs")
# Not scannable for secrets (except Office Open XML): the committer confirms they hold no credentials.
BINARY_OK_EXT = (".jpg", ".jpeg", ".png", ".pdf", ".docx", ".xlsx", ".pptx", ".doc", ".xls", ".ppt")
OOXML_EXT = (".docx", ".xlsx", ".pptx")
CONTROL_FILES = (".gitignore", ".gitattributes", ".docs-sync-ignore")
BINARY_EXT = (
    ".zip", ".7z", ".rar", ".gz", ".tar", ".mp4", ".mov", ".avi", ".mkv", ".mp3", ".wav",
    ".gif", ".bmp", ".webp", ".ico", ".exe", ".dll", ".so", ".bin", ".iso", ".pyc", ".class", ".jar")
MAX_BYTES = 1024 * 1024
MAX_UNZIPPED = 32 * 1024 * 1024
SENSITIVE_NAMES = (".env*", "*.pem", "*.key", "*.p12", "*.pfx", "*secret*", "*token*",
                   "*credential*", "*password*", "id_rsa*")
CONTENT_RULES = (
    ("private-key-header", re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("github-token", re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("gitlab-token", re.compile(rb"\bglpat-[A-Za-z0-9_\-]{20,}")),
    ("aws-access-key", re.compile(rb"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(rb"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("slack-token", re.compile(rb"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("aliyun-access-key", re.compile(rb"\bLTAI[0-9A-Za-z]{12,20}\b")),
    ("sk-api-key", re.compile(rb"\bsk-[A-Za-z0-9_\-]{32,}")),
)
BUILTIN_IGNORE = "local-private/"
IGNORE_FILE = ".docs-sync-ignore"
HOOK = """#!/bin/sh
# agent-docs three-layer filter (global/spec/layout.md#S2.3c); installed by docs-filter.py --bootstrap
repo_root="$(git rev-parse --show-toplevel)" || exit 1
agent_home="${AGENT_HOME:-$(dirname "$repo_root")}"
for c in python3 python; do
  if "$c" -c "" >/dev/null 2>&1; then
    exec "$c" "$agent_home/.agent-shared/env/docs-filter.py" --root "$repo_root" --staged
  fi
done
echo "docs-filter: python not found, commit blocked" >&2
exit 1
"""


def fail(msg):
    sys.stderr.write("[docs-filter] ERROR: " + msg + "\n")
    sys.exit(2)


def git(root, *args, text=True):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True)
    if r.returncode != 0:
        fail("git %s failed: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout.decode("utf-8") if text else r.stdout


def git_try(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def glob_parts(parts, pats):
    """Match path segments case-insensitively; `**` spans zero or more segments."""
    if not pats:
        return not parts
    if pats[0] == "**":
        return any(glob_parts(parts[i:], pats[1:]) for i in range(len(parts) + 1))
    return bool(parts) and fnmatch.fnmatchcase(parts[0].lower(), pats[0].lower()) and glob_parts(parts[1:], pats[1:])


def active_lines(text):
    return [s for s in (line.strip() for line in (text or "").splitlines()) if s and not s.startswith("#")]


def parse_ignore(text):
    """Parse the .gitignore subset used by .docs-sync-ignore; the built-in rule always applies."""
    rules = []
    for line in [BUILTIN_IGNORE] + active_lines(text):
        if line.startswith("!"):
            raise ValueError("negation (!) is not supported in %s: %s" % (IGNORE_FILE, line))
        dir_only = line.endswith("/")
        body = line.rstrip("/")
        rules.append((body.strip("/").split("/"), "/" in body, dir_only))
    return rules


def ignored(path, rules):
    parts = path.split("/")
    for pats, anchored, dir_only in rules:
        last = len(parts) - 1 if dir_only else len(parts)
        for end in range(1, last + 1):
            if anchored:
                if glob_parts(parts[:end], pats):
                    return True
            elif fnmatch.fnmatchcase(parts[end - 1].lower(), pats[0].lower()):
                return True
    return False


def check_config(ignore_text, gitignore_text):
    """L1 configuration: the ignore list exists and every line is mirrored in .gitignore."""
    if ignore_text is None:
        return ["L1 %s is missing at the repo root" % IGNORE_FILE]
    out = []
    lines = active_lines(ignore_text)
    if BUILTIN_IGNORE not in lines:
        out.append("L1 %s must list %s" % (IGNORE_FILE, BUILTIN_IGNORE))
    mirrored = set(active_lines(gitignore_text))
    for line in lines:
        if line.startswith("!"):
            out.append("L1 negation (!) is not supported: %s" % line)
        elif line not in mirrored:
            out.append("L1 line not mirrored in .gitignore: %s" % line)
    return out


def check_entry(path, size, read, rules):
    """Return violations for one file; `read` is only called when the size is within the cap."""
    if ignored(path, rules):
        return ["L1 listed in %s (local-only, must not be synced)" % IGNORE_FILE]
    out = []
    name = path.rsplit("/", 1)[-1]
    low = name.lower()
    for pat in SENSITIVE_NAMES:
        if fnmatch.fnmatchcase(low, pat):
            out.append("L2 sensitive file name pattern %s" % pat)
            break
    ext = os.path.splitext(low)[1]
    binary_ok = name not in CONTROL_FILES and ext in BINARY_OK_EXT
    if name in CONTROL_FILES or binary_ok or ext in TEXT_EXT or (not ext and not name.startswith(".")):
        pass
    elif ext in BINARY_EXT:
        out.append("L3 binary type %s: store on NAS docs-assets and reference it" % ext)
    else:
        out.append("L3 extension %s is not in the format allowlist" % (ext or "<dotfile>"))
    if size > MAX_BYTES:
        out.append("L3 size %d bytes exceeds 1 MB: store on NAS docs-assets and reference it" % size)
        return out
    data = read()
    if not binary_ok and b"\0" in data:
        out.append("L3 NUL byte found (binary content)")
    parts = [data]
    if ext in OOXML_EXT:
        inner, error = ooxml_parts(data)
        parts += inner
        if error:
            out.append("L3 " + error)
    for rule, rx in CONTENT_RULES:
        if any(rx.search(part) for part in parts):
            out.append("L2 content matches %s" % rule)
    return out


def ooxml_parts(data):
    """Unpack a .docx/.xlsx/.pptx so the content rules can see its text."""
    parts, total = [], 0
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                total += info.file_size
                if total > MAX_UNZIPPED:
                    return parts, "Office file expands beyond %d MB" % (MAX_UNZIPPED // (1024 * 1024))
                parts.append(z.read(info))
    except (zipfile.BadZipFile, RuntimeError, OSError):
        return parts, "Office file cannot be opened for scanning (damaged or encrypted)"
    return parts, None


def read_file(path):
    with open(path, "rb") as f:
        return f.read()


def read_text(path):
    return read_file(path).decode("utf-8", "replace") if os.path.isfile(path) else None


def worktree_entries(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(f for f in files if f != ".git"):
            full = os.path.join(base, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            yield rel, os.path.getsize(full), (lambda p=full: read_file(p))


def staged_entries(root):
    out = git(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR")
    for rel in [p for p in out.split("\0") if p]:
        spec = ":" + rel
        yield rel, int(git(root, "cat-file", "-s", spec).strip()), (
            lambda s=spec: git(root, "cat-file", "blob", s, text=False))


def ref_entries(root, ref, problems):
    for rec in [r for r in git(root, "ls-tree", "-r", "-z", "-l", ref).split("\0") if r]:
        meta, rel = rec.split("\t", 1)
        mode, kind, obj, size = meta.split()
        if kind != "blob" or mode == "120000":
            problems.append((rel, "L3 links and submodules are not allowed"))
            continue
        yield rel, int(size), (lambda o=obj: git(root, "cat-file", "blob", o, text=False))


def bootstrap(root):
    done = []
    ign = os.path.join(root, IGNORE_FILE)
    if not os.path.isfile(ign):
        with open(ign, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Paths that stay on this device only (syntax of .gitignore, no `!` negation).\n"
                    "# Every line must also appear in .gitignore; see global/spec/layout.md#S2.3c.\n"
                    + BUILTIN_IGNORE + "\n")
        done.append("created " + IGNORE_FILE)
    gi = os.path.join(root, ".gitignore")
    current = read_text(gi) or ""
    missing = [line for line in active_lines(read_text(ign)) if line not in active_lines(current)]
    if missing:
        with open(gi, "a", encoding="utf-8", newline="\n") as f:
            f.write(("" if not current or current.endswith("\n") else "\n")
                    + "# mirrored from %s (S2.3c)\n" % IGNORE_FILE + "\n".join(missing) + "\n")
        done.append("added %d line(s) to .gitignore" % len(missing))
    private = os.path.join(root, BUILTIN_IGNORE.rstrip("/"))
    if not os.path.isdir(private):
        os.makedirs(private)
        done.append("created " + BUILTIN_IGNORE)
    ga = os.path.join(root, ".gitattributes")
    if not os.path.isfile(ga):
        with open(ga, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Keep bytes exact: the kb index and backup manifests track sha256 of each file.\n* -text\n")
        done.append("created .gitattributes")
    hooks = os.path.join(root, ".git", "hooks")
    hook = os.path.join(hooks, "pre-commit")
    if os.path.isdir(os.path.join(root, ".git")) and not os.path.exists(hook):
        os.makedirs(hooks, exist_ok=True)
        with open(hook, "w", encoding="utf-8", newline="\n") as f:
            f.write(HOOK)
        os.chmod(hook, 0o755)
        done.append("installed .git/hooks/pre-commit")
    print("[docs-filter] bootstrap: " + ("; ".join(done) if done else "nothing to add"))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    shared_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    agent_home = os.environ.get("AGENT_HOME") or os.path.dirname(shared_dir)
    p.add_argument("--root", default=os.path.join(agent_home, ".agent-docs"),
                   help="agent-docs working copy")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--staged", action="store_true", help="check the Git index")
    mode.add_argument("--ref", help="check every file of a commit")
    mode.add_argument("--pair", action="append", metavar="FILE::TARGET",
                      help="check a payload file as if stored at TARGET (relative to the repo root)")
    mode.add_argument("--bootstrap", action="store_true", help="add missing ignore list, .gitignore lines, hook")
    p.add_argument("--ignore-file", help="default: <root>/" + IGNORE_FILE)
    args = p.parse_args()
    root = os.path.abspath(os.path.expanduser(args.root))
    if not os.path.isdir(root):
        fail("root does not exist: %s" % root)
    if args.bootstrap:
        bootstrap(root)
        return 0

    problems, skipped = [], 0
    if args.ref:
        ign_text = git_try(root, "show", args.ref + ":" + IGNORE_FILE)
        gi_text = git_try(root, "show", args.ref + ":.gitignore")
    else:
        ign_text = read_text(args.ignore_file or os.path.join(root, IGNORE_FILE))
        gi_text = read_text(os.path.join(root, ".gitignore"))
    if not args.pair or ign_text is not None:
        problems += [(IGNORE_FILE, v) for v in check_config(ign_text, gi_text)]
    try:
        rules = parse_ignore(ign_text)
    except ValueError as e:
        fail(str(e))

    if args.pair:
        entries = []
        for item in args.pair:
            src, sep, target = item.partition("::")
            target = target.replace("\\", "/")
            if not sep or not target or target.startswith("/") or ".." in target.split("/"):
                fail("--pair needs FILE::TARGET with a relative target path: %s" % item)
            if not os.path.isfile(src):
                fail("payload not found: %s" % src)
            entries.append((target, os.path.getsize(src), (lambda s=src: read_file(s))))
    elif args.staged:
        entries = staged_entries(root)
    elif args.ref:
        entries = ref_entries(root, args.ref, problems)
    else:
        entries = worktree_entries(root)

    count = 0
    for rel, size, read in entries:
        if not (args.pair or args.staged or args.ref) and ignored(rel, rules):
            skipped += 1
            continue
        count += 1
        problems += [(rel, v) for v in check_entry(rel, size, read, rules)]

    for rel, v in problems:
        print("[BLOCK] %s: %s" % (rel, v))
    files = len({rel for rel, _ in problems})
    print("[docs-filter] %s checked=%d local-only-skipped=%d blocked-files=%d"
          % ("FAIL" if problems else "PASS", count, skipped, files))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
