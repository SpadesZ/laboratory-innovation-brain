"""List the SAI 3.5 requirements of L stage L0 (and L0-L5) with their traceability row.

Usage: python l0_traceability.py <worktree of sai-3.5-activation (80339c7)>
Reads docs/spec/sai35/normative-statements.yaml and docs/spec/sai35/traceability.md; writes a
Markdown table to stdout. Read-only; it checks rows, it does not judge evidence.
"""

import re
import sys
from pathlib import Path

import yaml

root = Path(sys.argv[1])
registry = yaml.safe_load((root / "docs/spec/sai35/normative-statements.yaml").read_text("utf-8"))
rows = {}
for line in (root / "docs/spec/sai35/traceability.md").read_text("utf-8").splitlines():
    m = re.match(r"\| (S35-[A-Z]+-\d+) \|", line)
    if m:
        rows[m.group(1)] = [c.strip() for c in line.strip().strip("|").split("|")]
print("| Requirement | l_stage | phase | registry status | traceability row | row status | gates | evidence |")
print("|---|---|---|---|---|---|---|---|")
count = 0
missing = []
for s in registry["normative_statements"]:
    if s.get("l_stage") in ("L0", "L0-L5"):
        rid = s["requirement_id"]
        row = rows.get(rid)
        count += 1
        if row is None:
            missing.append(rid)
        print(
            f"| {rid} | {s.get('l_stage')} | {s.get('phase')} | {s.get('status')} | "
            f"{'yes' if row else 'NO'} | {row[-1] if row else '-'} | {', '.join(s.get('gates') or [])} | "
            f"{len(s.get('evidence') or [])} |"
        )
print(f"\n{count} requirements of L0; without a traceability row: {missing or 'none'}")
