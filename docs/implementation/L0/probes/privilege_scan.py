"""Scan commit diffs for database privilege changes (L0 F-02 inventory).

Usage: python -I priv_scan.py <repo> <rev-range> [<rev-range> ...]
For every commit in each range (git rev-list), read the commit's own diff
(non-merge: against its parent; merge: combined diff, which shows only lines
the merge itself introduced) with zero context, and match added/removed lines
against privilege patterns.  Prints one line per (commit, path) hit with the
matched categories and counts.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import defaultdict

UPPER = [
    ("grant", re.compile(r"\bGRANT\s+(SELECT|INSERT|UPDATE|DELETE|TRUNCATE|REFERENCES|TRIGGER|USAGE|EXECUTE|ALL|CONNECT|CREATE|TEMP|TEMPORARY|MAINTAIN|SET|\{|%|[a-z_][a-z0-9_]*\s+TO\b)")),
    ("revoke", re.compile(r"\bREVOKE\s+(SELECT|INSERT|UPDATE|DELETE|TRUNCATE|REFERENCES|TRIGGER|USAGE|EXECUTE|ALL|CONNECT|CREATE|TEMP|TEMPORARY|MAINTAIN|SET|GRANT\s+OPTION|\{|%|[a-z_][a-z0-9_]*\s+FROM\b)")),
    ("grant_lowercase_check", re.compile(r"\b(grant|revoke)\s+(select|insert|update|delete|truncate|usage|execute|all\s+(privileges|on))\b")),
    ("default_privileges", re.compile(r"DEFAULT\s+PRIVILEGES")),
    ("owner", re.compile(r"\bOWNER\s+TO\b|\bREASSIGN\s+OWNED\b")),
    ("role_ddl", re.compile(r"\b(CREATE|ALTER|DROP)\s+(ROLE|USER|GROUP)\b")),
    ("role_attr", re.compile(r"\b(NO)?(SUPERUSER|CREATEROLE|CREATEDB|BYPASSRLS|REPLICATION|INHERIT)\b|\bNOLOGIN\b|\bLOGIN\s+(PASSWORD|NOSUPERUSER|NOINHERIT|CONNECTION)")),
    ("security_definer", re.compile(r"\bSECURITY\s+(DEFINER|INVOKER)\b")),
    ("rls", re.compile(r"ROW\s+LEVEL\s+SECURITY|\b(CREATE|ALTER|DROP)\s+POLICY\b")),
    ("set_role", re.compile(r"\bSET\s+(LOCAL\s+)?ROLE\b|SESSION\s+AUTHORIZATION")),
]
HBA = re.compile(r"pg_hba", re.I)


def classify(path: str) -> str:
    if path.startswith("migrations/"):
        return "migration"
    if path.startswith("deployment/"):
        return "deployment"
    if path == "scripts/mutation_battery.py":
        return "test-tooling"
    if path.startswith("scripts/"):
        return "script"
    if path.startswith("src/"):
        return "src"
    if path.startswith("tests/"):
        return "test"
    return "doc/other"


def scan(repo: str, rng: str) -> None:
    revs = subprocess.run(
        ["git", "-C", repo, "rev-list", "--reverse", rng], capture_output=True, text=True, check=True
    ).stdout.split()
    for sha in revs:
        parents = subprocess.run(
            ["git", "-C", repo, "rev-list", "--parents", "-n1", sha], capture_output=True, text=True, check=True
        ).stdout.split()[1:]
        args = ["git", "-C", repo, "show", "--format=", "-U0", "--no-color", "--no-ext-diff"]
        if len(parents) > 1:
            args.append("--cc")
        args.append(sha)
        diff = subprocess.run(args, capture_output=True, text=True, errors="replace", check=True).stdout
        hits: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        path = ""
        for line in diff.splitlines():
            if line.startswith("+++ "):
                p = line[4:]
                path = p[2:] if p.startswith("b/") else p
                continue
            if line.startswith("--- ") or line.startswith("diff "):
                continue
            if not line or line[0] not in "+-":
                if len(parents) > 1 and line[:2] in ("++", "--", " +", " -", "+ ", "- "):
                    pass
                else:
                    continue
            body = line[1:] if len(parents) <= 1 else line[2:]
            sign = line[0] if len(parents) <= 1 else ("+" if "+" in line[:2] else "-")
            pats = list(UPPER)
            stripped = body.strip()
            if stripped.startswith("--") or stripped.startswith("#"):
                continue
            for name, rx in pats:
                if rx.search(body):
                    hits[path][f"{sign}{name}"] += 1
            if HBA.search(body):
                hits[path][f"{sign}pg_hba"] += 1
        for p, cats in sorted(hits.items()):
            cs = ",".join(f"{k}={v}" for k, v in sorted(cats.items()))
            kind = "merge" if len(parents) > 1 else "commit"
            print(f"{rng}\t{sha[:12]}\t{kind}\t{classify(p)}\t{p}\t{cs}")


if __name__ == "__main__":
    for r in sys.argv[2:]:
        scan(sys.argv[1], r)
