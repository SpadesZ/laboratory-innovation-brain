"""SAI 3.5 activation checker (activation-proposal.md §3 step 5).

Run (this is the CI command):

    python docs/spec/sai35/check_activation.py --self-test

The approved content is the commit named in docs/spec/sai35/activation.yaml (approved_commit).
S35-GOV-015 says any byte change to a bound file voids the approval, so the bound files, the
candidate checker included, are never edited after approval. This checker therefore:

1. checks the activation registry (status, form, approval record, the four acknowledged
   relaxations against candidate10_revisions, the two OD-45 values against the bound registry,
   reproducibility hashes);
2. checks that every bound file in HEAD is byte-identical to approved_commit and to the SHA-256
   recorded in the activation registry;
3. checks that HEAD changes, relative to approved_commit, only the activation paths, and that
   docs/spec/ACTIVE_SPEC.yaml has exactly the activated values;
4. runs the unmodified SAI 3.5 candidate checker (--self-test) and the unmodified OD-10 A'
   wrapper with the unmodified SAI 3.4 checker (--self-test) inside a temporary worktree of
   approved_commit, so every candidate-stage check still holds on the approved content.

With --self-test it also proves that a set of in-memory mutations of the activation data is
rejected. Nothing here is runtime acceptance; READY_FOR_REAL_RESEARCH stays false.
"""

from __future__ import annotations

import copy
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = "docs/spec/sai35/activation.yaml"
CANDIDATE_REGISTRY = "docs/spec/sai35/normative-statements.yaml"
ACTIVE_SPEC = "docs/spec/ACTIVE_SPEC.yaml"
APPROVED = "61708bc685c0eb070e7618264d687b6dabe31001"
BASE = "a6035768921311b6f256e540eafd138b4027a694"
VERSION = "3.5.0-master-candidate.10"
PATCH_SHA256 = "b127bf7d6fe25f85951bfd020078b9545a6319ef5283ac68b753aef24394f293"
ACTIVATION_PATHS = {
    REGISTRY,
    "docs/spec/sai35/check_activation.py",
    "docs/spec/sai35/ACTIVATION.zh-TW.md",
    "docs/adr/ADR-0019-sai35-activation.md",
    ACTIVE_SPEC,
    ".github/workflows/ci.yml",
    "CHANGELOG.md",
    "IMPLEMENTATION_STATUS.md",
}
ACTIVE_SPEC_VALUES = {
    "schema_version": 1,
    "architecture_version": VERSION,
    "architecture_spec": "docs/spec/SAI_3.5.md",
    "activation_registry": REGISTRY,
    "activation_state": "ARCHITECTURAL_BASIS",
    "approved_commit": APPROVED,
    "effectiveness": (
        "Owner approval of 2026-12-16 naming the version and the full commit SHA; the bound "
        "content is approved_commit (S35-GOV-015). Not integrated into main; no deployment."
    ),
    "inherited_architecture_version": "3.4.0-phased.1",
    "inherited_architecture_spec": "docs/spec/SAI_3.4.md",
    "inherited_activation_registry": "docs/spec/sai34/activation.yaml",
    "executable_conformance_version": "3.3",
    "executable_spec": "docs/spec/SAI_3.3.md",
    "executable_registry": "docs/normative_statements.yaml",
    "executable_milestones": "docs/milestones.yaml",
    "full_runtime_activation": "DEFERRED",
    "ready_for_real_research": False,
}
RELAXATIONS = {
    "S35-SEC-011": "bounded_by_directive",
    "S35-SEC-014": "bounded_by_directive",
    "S35-SEC-018": "reconciled",
    "S35-SEC-029": "reconciled",
}
SHA40 = re.compile(r"^[0-9a-f]{40}$")


def git(*args: str, cwd: Path = ROOT) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def load_state() -> dict:
    head_files = {}
    for path in ACTIVATION_PATHS:
        p = ROOT / path
        head_files[path] = p.read_bytes() if p.exists() else None
    return {
        "activation": yaml.safe_load((ROOT / REGISTRY).read_text("utf-8")),
        "active_spec": yaml.safe_load((ROOT / ACTIVE_SPEC).read_text("utf-8")),
        "approved_registry": yaml.safe_load(git("show", f"{APPROVED}:{CANDIDATE_REGISTRY}")),
        "head_files": head_files,
    }


def check_registry(state: dict) -> None:
    a = state["activation"]
    cand = state["approved_registry"]
    assert a["kind"] == "SAI35_ACTIVATION_REGISTRY", "kind"
    assert a["spec_version"] == VERSION, "version"
    assert a["status"] == "ACTIVE", "status"
    assert a["form"] == "ARCHITECTURAL_BASIS", "form"
    assert a["ready_for_real_research"] is False, "ready_for_real_research"
    assert a["approved_commit"] == APPROVED and SHA40.match(a["approved_commit"]), "approved commit"
    assert a["base_commit"] == BASE == cand["activation_binding"]["base_commit"], "base commit"
    assert a["patch_sha256"] == PATCH_SHA256, "patch hash"
    assert a["labels_suffice"] is False, "labels"
    approval = a["owner_approval"]
    statement = approval["statement"]
    assert APPROVED in statement and "candidate.10" in statement, "statement names version and SHA"
    assert approval["approved_by"].startswith("Owner"), "approved by Owner"
    assert approval["evidence"] and approval["approved_at"], "evidence"
    assert approval["relaxations_acknowledged"] == RELAXATIONS, "relaxations acknowledged"
    for rid, direction in RELAXATIONS.items():
        rev = cand["candidate10_revisions"][rid]
        assert rev["direction"] == direction, f"direction {rid}"
        assert rev["owner_acknowledgement_required"] is True, f"ack flag {rid}"
        assert rid.rsplit("-", 1)[1] in statement, f"{rid} named in the Owner's words"
    needing_ack = {
        rid for rid, rev in cand["candidate10_revisions"].items()
        if rev.get("owner_acknowledgement_required")
    }
    assert needing_ack == set(RELAXATIONS), "every flagged relaxation acknowledged"
    od45 = approval["od45_values_confirmed"]
    model = cand["authority_model"]
    days = model["containment_second_authoriser"]["owner_enrolled_min_age_days"]
    hours = model["owner_enrolment_response_target_hours"]
    assert od45["containment_second_authoriser.owner_enrolled_min_age_days"] == days == 30, "30 days"
    assert od45["owner_enrolment_response_target_hours"] == hours == 12, "12 hours"
    assert "30" in statement and "12" in statement, "values in the Owner's words"
    assert approval["implementation_gate"]["finding"].startswith("LIB-C10-REVIEW M-1"), "gate"
    review = a["chief_auditor_review"]
    assert review["reviewed_commit"] == APPROVED, "reviewed commit"
    assert review["score"] >= 95, "score"
    assert min(review["categories_percent"]) >= 90, "categories"
    assert review["high_or_critical"] == 0, "high or critical"
    open_ods = {k for k, v in cand["decision_statuses"].items() if v == "OPEN"}
    assert set(a["open_owner_decisions_default_applies"]) == open_ods, "open decisions listed"
    assert a["open_spec_issues"] == cand["open_spec_issues"], "open issues listed"
    assert a["unresolved_security_decisions"] == cand["unresolved_security_decisions"], "A3/A9/A12"
    for conflict in a["deferred_conflicts"]:
        assert conflict["id"] in cand["open_spec_issues"] and conflict["default"], conflict["id"]
    bound = [b["path"] for b in a["bound_files"]]
    assert bound == cand["activation_binding"]["normative_references"], "bound file list"


def check_bound_files(state: dict) -> None:
    for entry in state["activation"]["bound_files"]:
        path = entry["path"]
        approved = git("show", f"{APPROVED}:{path}")
        assert hashlib.sha256(approved).hexdigest() == entry["sha256"], f"approved hash {path}"
        assert (ROOT / path).read_bytes() == approved, f"bound file changed after approval: {path}"


def check_tree(state: dict) -> None:
    assert git("rev-parse", "--is-shallow-repository").strip() == b"false", "shallow clone"
    ancestors = set(git("rev-list", "HEAD").decode().split())
    assert APPROVED in ancestors, "approved commit is not an ancestor of HEAD"
    patch = git("diff", BASE, APPROVED)
    assert hashlib.sha256(patch).hexdigest() == PATCH_SHA256, "patch hash recompute"
    changed = set(git("diff", "--name-only", APPROVED, "HEAD").decode().split())
    untracked = set(git("ls-files", "--others", "--exclude-standard").decode().split())
    extra = (changed | untracked) - ACTIVATION_PATHS
    assert not extra, f"paths outside the activation set: {sorted(extra)}"
    for path in ACTIVATION_PATHS:
        assert state["head_files"][path] is not None, f"missing {path}"
    assert state["active_spec"] == ACTIVE_SPEC_VALUES, "ACTIVE_SPEC.yaml values"


def check_frozen_checks() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="sai35-approved-"))
    tree = tmp / "tree"
    try:
        git("worktree", "add", "--detach", str(tree), APPROVED)
        for cmd in (
            [sys.executable, "docs/spec/sai35/check_candidate.py", "--self-test"],
            [
                sys.executable,
                "docs/spec/sai35/check_sai34_boundary_without_candidate.py",
                "--self-test",
                "--",
                "python",
                "docs/spec/sai34/check_activation.py",
                "--self-test",
            ],
        ):
            run = subprocess.run(cmd, cwd=tree, capture_output=True, text=True)
            sys.stdout.write(run.stdout[-600:])
            assert run.returncode == 0, f"frozen check failed on approved commit: {cmd[1]}\n{run.stderr[-2000:]}"
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(tree)], cwd=ROOT,
                       capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)


def check_state(state: dict) -> None:
    check_registry(state)
    check_tree(state)


def _set(path: tuple, value: object) -> Callable[[dict], None]:
    def mutate(state: dict) -> None:
        node = state
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
    return mutate


MUTATIONS: dict[str, Callable[[dict], None]] = {
    "status_not_active": _set(("activation", "status"), "FINAL_ACTIVATION_CANDIDATE"),
    "form_executable": _set(("activation", "form"), "EXECUTABLE_PROFILE"),
    "ready_true": _set(("activation", "ready_for_real_research"), True),
    "short_sha": _set(("activation", "approved_commit"), APPROVED[:7]),
    "other_commit": _set(("activation", "approved_commit"), "71c574200a8324ca0d11ab42d694b2cd6abdb629"),
    "patch_hash": _set(("activation", "patch_sha256"), "0" * 64),
    "labels_suffice": _set(("activation", "labels_suffice"), True),
    "statement_without_sha": _set(("activation", "owner_approval", "statement"), "啟用 candidate.10"),
    "approved_by_agent": _set(("activation", "owner_approval", "approved_by"), "coding agent"),
    "relaxation_missing": _set(
        ("activation", "owner_approval", "relaxations_acknowledged"),
        {k: v for k, v in RELAXATIONS.items() if k != "S35-SEC-029"},
    ),
    "relaxation_direction": _set(
        ("activation", "owner_approval", "relaxations_acknowledged", "S35-SEC-018"), "strengthened"
    ),
    "od45_days": _set(
        ("activation", "owner_approval", "od45_values_confirmed",
         "containment_second_authoriser.owner_enrolled_min_age_days"), 7
    ),
    "od45_hours": _set(
        ("activation", "owner_approval", "od45_values_confirmed",
         "owner_enrolment_response_target_hours"), 24
    ),
    "gate_dropped": _set(("activation", "owner_approval", "implementation_gate", "finding"), ""),
    "review_score": _set(("activation", "chief_auditor_review", "score"), 93.75),
    "review_commit": _set(("activation", "chief_auditor_review", "reviewed_commit"), "0" * 40),
    "review_high": _set(("activation", "chief_auditor_review", "high_or_critical"), 1),
    "open_decision_dropped": lambda s: s["activation"]["open_owner_decisions_default_applies"].pop(),
    "open_issue_dropped": lambda s: s["activation"]["open_spec_issues"].pop(),
    "security_decision_dropped": lambda s: s["activation"]["unresolved_security_decisions"].pop(),
    "bound_file_dropped": lambda s: s["activation"]["bound_files"].pop(),
    "active_spec_version": _set(("active_spec", "architecture_version"), "3.4.0-phased.1"),
    "active_spec_ready": _set(("active_spec", "ready_for_real_research"), True),
    "active_spec_runtime": _set(("active_spec", "full_runtime_activation"), "ACTIVE"),
    "active_spec_executable": _set(("active_spec", "executable_conformance_version"), "3.5"),
    "active_spec_commit": _set(("active_spec", "approved_commit"), APPROVED[:12]),
    "active_spec_extra_key": _set(("active_spec", "main_merge"), True),
    "activation_file_missing": _set(("head_files", "docs/adr/ADR-0019-sai35-activation.md"), None),
}


def self_test(state: dict) -> None:
    for name, mutate in MUTATIONS.items():
        mutated = copy.deepcopy(state)
        mutate(mutated)
        try:
            check_state(mutated)
        except (AssertionError, KeyError, TypeError, AttributeError):
            continue
        raise AssertionError(f"mutation not rejected: {name}")
    print(f"self-test: all {len(MUTATIONS)} activation mutations rejected")


def main(argv: list[str]) -> int:
    state = load_state()
    check_state(state)
    check_bound_files(state)
    if "--self-test" in argv:
        self_test(state)
    check_frozen_checks()
    print(
        f"SAI 3.5 activation OK: {VERSION} ACTIVE as ARCHITECTURAL_BASIS at {APPROVED}; "
        f"{len(state['activation']['bound_files'])} bound files byte-identical to the approved "
        "commit; 4 relaxations and 2 OD-45 values acknowledged by the Owner; candidate and SAI 3.4 "
        "checks pass on the approved commit; READY_FOR_REAL_RESEARCH = false; nothing here is "
        "runtime acceptance."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
