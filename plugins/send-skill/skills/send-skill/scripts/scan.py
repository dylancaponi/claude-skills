#!/usr/bin/env python3
"""Scan a folder before it goes public.

  scan.py FOLDER
  scan.py --init --author NAME --repo USER/REPO --dir FOLDER    (first-time setup)

Exit 0 = no blockers, 1 = blockers found, 2 = the scan could not run (treat as a block).
Generic detectors live here. Private strings live in ~/.config/send-skill/personal-patterns.txt,
one "action<TAB>label<TAB>regex" per line (action: block, warn, allow, allow-manifest).
Neither secret values nor the contents of .env files are ever printed.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CONF = Path.home() / ".config" / "send-skill"
PERSONAL = CONF / "personal-patterns.txt"
MANIFESTS = {"plugin.json", "marketplace.json"}
I = re.IGNORECASE

# (action, label, regex, secret). Secret values are never shown.
GENERIC = [
    ("block", "API key", r"AIza[\w-]{30,}|AQ\.[\w-]{30,}|\bsk-[\w-]{20,}|\bgh[pousr]_\w{30,}|github_pat_\w{30,}"
                         r"|\bxox[abeoprs]-[\w-]{10,}|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\b[sr]k_live_\w{16,}|\bglpat-[\w-]{20,}"
                         r"|\bya29\.[\w-]{20,}|\bhf_\w{30,}|\bnpm_\w{30,}|\bops_[\w-]{40,}|\bAC[0-9a-f]{32}\b", True),
    ("block", "JWT", r"\beyJ[\w-]{10,}\.eyJ[\w-]{10,}", True),
    ("block", "private key", r"-----BEGIN [A-Z ]*PRIVATE KEY", True),
    ("block", "login in URL", r"\w+://[^\s/:@]+:[^\s/@]+@", True),
    ("block", "hardcoded credential",
     r"""(?i:api[_-]?key|secret|token|passw(?:or)?d)["']?\s*[:=]\s*["']?(?=[\w+/.-]*\d)(?=[\w+/.-]*[A-Za-z])[\w+/-]{16,}""", True),
    ("block", "1Password reference", r"op:/{2}[^\"'\n]+", True),
    ("block", "Google project number", r"projects/\d{9,}|(?i:project)[^\n]{0,25}?\b\d{11,13}\b|\b\d{10,}-\w{20,}\.apps\.googleusercontent", True),
    ("block", "email", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", True),
    ("block", "phone number", r"(?<![\w.])(?:\+\d{10,15}|(?:\+?1[ .-]?)?(?:\(\d{3}\) ?|\d{3}[ .-])\d{3}[ .-]\d{4})(?![\w-])", True),
    ("block", "home folder path", r"[/\\]+(?:Users|home)[/\\]+(?!you\b|yourname\b|username\b|name\b|me\b|Shared\b|[<$*{])[\w.-]+[^\s\"'`)]*", False),
    ("warn", "path outside the plugin", r"(?:~|\$HOME|\$\{HOME\})/(?:\.claude/skills|code|src|Projects|Desktop|Documents|Downloads)\b[^\s\"'`)]*", False),
    ("warn", "private network address", r"\b(?:192\.168|10\.\d+|172\.(?:1[6-9]|2\d|3[01]))\.\d+(?:\.\d+)?\b", False),
    ("warn", "1Password mention", r"\b1Password\b", False),
    ("warn", "em dash", "\u2014", False),
]
OK_EMAIL = re.compile(r"@(?:[\w-]+\.)*example\.(?:com|org|net)$|^git@|^no-?reply@|@users\.noreply\.github\.com$", I)
OK_PHONE = re.compile(r"555\D?01\d\d$")
JUNK_DIRS = {"__pycache__", "node_modules", ".venv", "venv", ".pytest_cache", ".git"}
JUNK_FILE = re.compile(r"\.(?:pyc|pyo|class|o|so|dylib|log|sqlite3?|db|bak.*|pem|key|p12|pfx|zip|gz|tar|tgz)$|^\.DS_Store$"
                       r"|^\.gitleaks(?:\.toml|ignore)$|^credentials.*\.json$|^cookies.*\.txt$", I)
ENV_FILE = re.compile(r"^\.env(?!\.(?:example|sample|template)$)|\.env$", I)  # examples are scanned as text
OK_DOT = {".claude-plugin", ".gitignore", ".mcp.json"}


def die(msg):
    print(f"SCAN FAILED: {msg}\nTreat this as a block.")
    sys.exit(2)


def load_personal():
    if not PERSONAL.is_file():
        die("send-skill is not set up yet. Follow the Setup section in SKILL.md")
    rules = {"block": [], "warn": [], "allow": [], "allow-manifest": []}
    for n, line in enumerate(PERSONAL.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        try:
            action, label, rx = line.split("\t")
            rules[action].append((label, re.compile(rx, I)))
        except (ValueError, KeyError, re.error) as e:
            die(f"{PERSONAL.name}:{n}: {e!r}")
    if not rules["block"]:
        die(f"{PERSONAL.name} has no block rules")
    return rules


def run_gitleaks(root, add):
    exe = shutil.which("gitleaks") or "/opt/homebrew/bin/gitleaks"
    with tempfile.TemporaryDirectory() as tmp:
        cfg, out = Path(tmp, "c.toml"), Path(tmp, "r.json")
        # Our own config, so a config inside the folder cannot switch rules off. .env is never read.
        cfg.write_text("[extend]\nuseDefault = true\n[[allowlists]]\n"
                       "paths = ['''(^|/)\\.git/''', '''\\.env(\\.(local|dev|development|prod|production|staging|test|bak.*))?$''']\n")
        try:
            p = subprocess.run([exe, "dir", str(root), "-c", str(cfg), "--redact", "--no-banner", "--no-color",
                                "--ignore-gitleaks-allow", "-i", tmp, "-f", "json", "-r", str(out), "--exit-code", "7"],
                               capture_output=True, text=True, timeout=300)
        except (OSError, subprocess.TimeoutExpired) as e:
            die(f"gitleaks did not run, install it first (Mac: brew install gitleaks): {e}")
        if p.returncode not in (0, 7) or not out.is_file():
            die(f"gitleaks exit {p.returncode}: {p.stderr.strip()[-300:]}")
        for hit in json.loads(out.read_text() or "[]"):
            add("block", os.path.relpath(hit["File"], root), hit["StartLine"], f"gitleaks {hit['RuleID']}")


def init(argv):
    p = argparse.ArgumentParser(prog="scan.py --init")
    for flag in ("--author", "--repo", "--dir"):
        p.add_argument(flag, required=True)
    a = p.parse_args(argv)
    if not re.fullmatch(r"[\w-]+/[\w.-]+", a.repo):
        sys.exit("--repo must look like USER/REPO")
    user = a.repo.split("/")[0]
    CONF.mkdir(parents=True, exist_ok=True)
    (CONF / "config.json").write_text(json.dumps({
        "author": a.author, "repo": a.repo, "marketplace": user.lower(),
        "repo_dir": str(Path(a.dir).expanduser().resolve())}, indent=2) + "\n", encoding="utf-8")
    if PERSONAL.exists():
        print(f"Kept your existing {PERSONAL}")
    else:
        name, u = re.escape(a.author), re.escape(user)
        words = [w for w in a.author.split() if len(w) > 2]
        names = "|".join(map(re.escape, words + ["".join(a.author.split())])) if words else name
        rows = [("allow", "public GitHub links", rf"(?:github\.com|githubusercontent\.com)/{u}\b"),
                ("allow", "public repo", rf"\b{re.escape(a.repo)}\b"),
                ("allow", "marketplace name", rf"[\w-]*@{u}(?![\w-]|\.\w)"),
                ("allow-manifest", "author name", rf'"name"\s*:\s*"(?:{name}|{u})"'),
                ("block", "your name", rf"(?<![a-z])(?:{names})(?![a-z])")]
        login = Path.home().name
        if len(login) > 2:
            rows.append(("block", "your computer login", rf"\b{re.escape(login)}\b"))
        PERSONAL.write_text(
            "# PRIVATE. Never share this file. One rule per line: action<TAB>label<TAB>regex (upper and lower case match).\n"
            "# Add your phone, street, employer, and names of people and private projects. For example:\n"
            "# block<TAB>my phone<TAB>555\\D{0,3}0100\n" + "".join("\t".join(x) + "\n" for x in rows), encoding="utf-8")
        PERSONAL.chmod(0o600)
    print(f"Setup saved in {CONF}. Now add your private strings to {PERSONAL.name}")


def main():
    if sys.argv[1:2] == ["--init"]:
        return init(sys.argv[2:])
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        die("usage: scan.py FOLDER")
    root = Path(sys.argv[1]).resolve()
    personal = load_personal()
    found, texts = {}, []

    def add(action, rel, line, label, shown=""):
        found.setdefault((action, str(rel), line, label), shown)

    def check_personal(rel, line_no, text, manifest=False):
        for _, rx in personal["allow"] + (personal["allow-manifest"] if manifest else []):
            text = rx.sub(" ", text)
        for action in ("block", "warn"):
            for label, rx in personal[action]:
                if m := rx.search(text):
                    add(action, rel, line_no, label, m.group(0))

    for base, dirs, files in os.walk(root):
        base = Path(base)
        for d in list(dirs):
            rel = (base / d).relative_to(root)
            if (base / d).is_symlink():
                add("block", rel, 0, "symlink")
            elif d in JUNK_DIRS:
                dirs.remove(d)
                if str(rel) != ".git":  # the repo's own .git is expected when the whole repo is scanned
                    add("block", rel, 0, "junk folder")
            elif d.startswith(".") and d not in OK_DOT:
                add("warn", rel, 0, "hidden folder")
        for f in files:
            path, rel = base / f, (base / f).relative_to(root)
            check_personal(rel, 0, str(rel))
            if path.is_symlink():
                add("block", rel, 0, "symlink")
                continue
            if ENV_FILE.search(f):
                add("block", rel, 0, ".env file (not opened)")
                continue
            if JUNK_FILE.search(f):
                add("block", rel, 0, "compiled, log, backup, archive or key file")
            elif f.startswith(".") and f not in OK_DOT:
                add("warn", rel, 0, "hidden file")
            try:
                data = path.read_bytes()
                if b"\0" in data:
                    raise ValueError
                texts.append(rel)
                lines = data.decode("utf-8").splitlines()
            except OSError as e:
                die(f"cannot read {rel}: {e}")
            except ValueError:
                add("block", rel, 0, "binary or non-UTF-8 file, look at it yourself")
                continue
            for n, line in enumerate(lines, 1):
                for action, label, rx, secret in GENERIC:
                    for m in re.finditer(rx, line):
                        hit = m.group(0)
                        if label == "email" and OK_EMAIL.search(hit) or label == "phone number" and OK_PHONE.search(hit):
                            continue
                        add(action, rel, n, label, "[masked]" if secret else hit)
                check_personal(rel, n, line, f in MANIFESTS)

    if not texts:
        die("no text files in this folder")
    run_gitleaks(root, add)

    counts = {"block": 0, "warn": 0}
    for action, title in (("block", "BLOCK"), ("warn", "WARN ")):
        for (a, rel, line, label), shown in sorted(found.items()):
            if a == action:
                counts[a] += 1
                print(f"{title} {rel}{f':{line}' if line else ''}  {label}{'  ' + shown if shown else ''}")
    print(f"\n{counts['block']} blockers, {counts['warn']} warnings, {len(texts)} text files scanned.")
    print("Read every file yourself. This scan cannot judge embarrassing or personal content.")
    sys.exit(1 if counts["block"] else 0)


if __name__ == "__main__":
    main()
