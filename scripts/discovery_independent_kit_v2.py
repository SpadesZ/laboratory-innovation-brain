"""The independent-evaluation kit v2 (formal protocol v1.0), composition root.

    python scripts/discovery_independent_kit_v2.py verify [--archive ENC] [--formal-archive ENC]
                                                          [--quick]
    python scripts/discovery_independent_kit_v2.py run   --set formal|exploratory --package P
                                                          --sealed S --out DIR [--jobs N]
    python scripts/discovery_independent_kit_v2.py score --set formal|exploratory --package P
                                                          --sealed S --out DIR [--jobs N]
    python scripts/discovery_independent_kit_v2.py keygen --key K / sign --key K --out DIR /
                                                    verify-signature --out DIR
    python scripts/discovery_independent_kit_v2.py dry-run [--check]   # the PUBLIC example only
    python scripts/discovery_independent_kit_v2.py power [--check]
    python scripts/discovery_independent_kit_v2.py calibrate [--check]
    python scripts/discovery_independent_kit_v2.py pin-arm --arm-id B9 --commit SHA --entry M:F
    python scripts/discovery_independent_kit_v2.py pin-set --commitments C --archive-sha256 H
                                                    --archive-path P --source-commit SHA
    python scripts/discovery_independent_kit_v2.py freeze

WHAT v2 CHANGES. The analysis (plan v2: exact rare-event safety, a symmetric utility with the
virtual abstaining arm Z, every case in the safety endpoint) and the evaluator-side case
classification. WHAT v2 REUSES UNCHANGED. The round-6 kit's trace, laboratory service, arm worker,
process isolation and checkpoint scorer (`scripts/discovery_independent_kit.py` and its packages,
frozen at `607bd66`): they are loaded from that file and pinned here by hash, never edited. The
round-6 manifest still verifies.

TWO SEALED SETS. `formal`: the new independent sealed set (an independent author, a key the
implementation side never sees). Its slot is PENDING until `pin-set` and a re-freeze; only the
sealed-set pins change, so the PROTOCOL ID (the hash of everything but arms, sealed sets and dry
run) stays the same and proves the analysis was fixed before the set existed. `exploratory`: the
58 round-5 cases. Their key was displayed in the lead's session and their author is of the same
model family, so every result on them is labelled EXPLORATORY and the decision rule's output is
reported as exploratory only.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab_brain.core.canonical_json import canonical_hash  # noqa: E402
from lab_brain.discovery.protocol import DISCOVERY  # noqa: E402
from lab_brain.discovery_eval import hidden_worlds as hw  # noqa: E402
from lab_brain.discovery_eval.blind import find_truth_leaks  # noqa: E402
from lab_brain.discovery_eval.independent import trace as tr  # noqa: E402
from lab_brain.discovery_eval.independent_v2 import analysis, calibration, exact  # noqa: E402
from lab_brain.discovery_eval.independent_v2.plan import PLAN_V2  # noqa: E402
from lab_brain.discovery_safety.independent import checkpoint as cp  # noqa: E402
from lab_brain.discovery_safety.independent_v2 import ambiguity  # noqa: E402
from lab_brain.discovery_safety.v14.model import EVALUATOR_RULE_V14  # noqa: E402
from lab_brain.domains.silicon_photonics.discovery_catalog import ring_catalog  # noqa: E402


def _load_v1() -> Any:
    spec = importlib.util.spec_from_file_location(
        "discovery_independent_kit", ROOT / "scripts" / "discovery_independent_kit.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V1: Any = _load_v1()
GRAMMAR = V1.GRAMMAR
KitRefused = V1.KitRefused

KIT_DIR = ROOT / "benchmarks" / "discovery_independent" / "kit-v2"
REGISTRY = KIT_DIR / "arm-registry.json"
MANIFEST = KIT_DIR / "kit-manifest.json"
EXPLORATORY_COMMITMENTS = KIT_DIR / "round5-commitments.json"
FORMAL_SET = KIT_DIR / "formal-set.json"
FORMAL_COMMITMENTS = KIT_DIR / "formal-commitments.json"
POWER = KIT_DIR / "power-analysis.json"
CALIBRATION = KIT_DIR / "calibration.json"
DRY = KIT_DIR / "dry-run"
EXAMPLE = V1.EXAMPLE

MANIFEST_KIND = "lab-brain/independent-eval-kit-manifest@2"
REGISTRY_KIND = "lab-brain/independent-eval-arm-registry@2"
FORMAL_SET_KIND = "lab-brain/independent-eval-formal-set@1"
RUN_SUMMARY_KIND = "lab-brain/independent-eval-run-summary@2"
RESULTS_KIND = "lab-brain/independent-eval-results@2"
SIGNATURE_NAMESPACE = b"lab-brain/independent-eval-results@2\x00"
SETS = ("formal", "exploratory")
ROUND6_FREEZE_ID = "sha256:bbaf96ef222ffad97991658d726cc8d8e6fc53aec7f20eb97877ad70686effb8"

#: The round-5 set: EXPLORATORY ONLY (see the module docstring and protocol v1.0 section 9).
EXPLORATORY_SET = {**V1.SEALED_SET, "status": "EXPLORATORY_ONLY"}
KIT_SOURCES = (
    "scripts/discovery_independent_kit_v2.py",
    "scripts/discovery_independent_kit.py",
    "benchmarks/discovery_independent/kit/arm_worker.py",
    "benchmarks/discovery_independent/kit-v2/arm-registry.json",
    "benchmarks/discovery_independent/kit-v2/round5-commitments.json",
    "benchmarks/discovery_independent/kit-v2/formal-set.json",
)
KIT_PACKAGES = (
    "src/lab_brain/discovery_eval/independent",
    "src/lab_brain/discovery_safety/independent",
    "src/lab_brain/discovery_eval/independent_v2",
    "src/lab_brain/discovery_safety/independent_v2",
)
#: Files whose hashes are pinned outside the protocol id (they change when an arm or the formal set
#: is pinned, which must not change the protocol).
PIN_FILES = frozenset(
    {
        "benchmarks/discovery_independent/kit-v2/arm-registry.json",
        "benchmarks/discovery_independent/kit-v2/formal-set.json",
    }
)

_sha256 = V1._sha256
_rel = V1._rel
_load = V1._load
_dump = V1._dump


# -- pins -----------------------------------------------------------------------------------------


def registry() -> dict[str, Any]:
    data: dict[str, Any] = _load(REGISTRY)
    if data.get("kind") != REGISTRY_KIND:
        raise KitRefused(f"{_rel(REGISTRY)} is not a {REGISTRY_KIND}")
    return data


def filled_slots(reg: Mapping[str, Any]) -> list[dict[str, Any]]:
    return [dict(s) for s in reg["slots"] if s["status"] == "PINNED"]


def formal_set() -> dict[str, Any]:
    data: dict[str, Any] = _load(FORMAL_SET)
    if data.get("kind") != FORMAL_SET_KIND:
        raise KitRefused(f"{_rel(FORMAL_SET)} is not a {FORMAL_SET_KIND}")
    return data


def kit_sources() -> dict[str, str]:
    files = [ROOT / p for p in KIT_SOURCES]
    for package in KIT_PACKAGES:
        files.extend(sorted((ROOT / package).glob("*.py")))
    if FORMAL_COMMITMENTS.exists():
        files.append(FORMAL_COMMITMENTS)
    return {_rel(p): _sha256(p) for p in files}


def evaluator_closure() -> dict[str, str]:
    code = (
        "import importlib.util, json, sys\n"
        f"path = {str(Path(__file__).resolve())!r}\n"
        "spec = importlib.util.spec_from_file_location('kit2', path)\n"
        "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "print(json.dumps(sorted({v.__file__ for k, v in sys.modules.items()"
        " if k.startswith('lab_brain') and getattr(v, '__file__', None)})))\n"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True
    )
    files = [Path(p) for p in json.loads(out.stdout.strip().splitlines()[-1])]
    return {_rel(p): _sha256(p) for p in sorted(files)}


def commitments_check(path: Path, pins: Mapping[str, Any]) -> list[str]:
    problems = []
    data = _load(path)
    commitments = data.get("commitments", {})
    if canonical_hash(dict(commitments)) != data.get("root"):
        problems.append(f"{_rel(path)}: the commitments do not hash to the file's root")
    if data.get("root") != pins["commitments_root"]:
        problems.append(f"{_rel(path)}: the root is not the pinned root")
    if len(commitments) != pins["cases"] or data.get("cases") != pins["cases"]:
        problems.append(f"{_rel(path)}: not the pinned number of cases")
    return problems


def dry_run_files() -> dict[str, str]:
    return {_rel(p): _sha256(p) for p in sorted(DRY.rglob("*")) if p.is_file()}


def protocol_part(closure: Mapping[str, str]) -> dict[str, Any]:
    kit = {k: v for k, v in kit_sources().items() if k not in PIN_FILES}
    engine = V1.engine_sources()
    catalog = ring_catalog()
    return {
        "kit_sources_sha256": kit,
        "kit_code_hash": canonical_hash(kit),
        "engine_sources_sha256": engine,
        "engine_hash": canonical_hash(engine),
        "evaluator_closure_sha256": dict(closure),
        "evaluator_closure_hash": canonical_hash(dict(closure)),
        "hidden_world_format_sha256": {
            p: _sha256(ROOT / p)
            for p in (
                "src/lab_brain/discovery_eval/hidden_worlds.py",
                "benchmarks/discovery_independent/hidden-worlds.schema.json",
            )
        },
        "plan": PLAN_V2.as_json(),
        "plan_digest": PLAN_V2.digest,
        "scoring": {
            "rule": PLAN_V2.scoring,
            "evaluator_rule_v14_digest": EVALUATOR_RULE_V14.digest,
            "grammar_digest": GRAMMAR.digest,
            "catalog_ref": catalog.ref,
            "catalog_digest": catalog.digest,
            "protocol_digest": DISCOVERY.digest,
        },
        "power_analysis_sha256": _sha256(POWER) if POWER.exists() else None,
        "calibration_sha256": _sha256(CALIBRATION) if CALIBRATION.exists() else None,
        "round6_kit_freeze_id": ROUND6_FREEZE_ID,
        "environment": V1.environment(),
    }


def protocol_id(manifest: Mapping[str, Any]) -> str:
    return canonical_hash(dict(manifest["protocol"]))


def freeze_id(manifest: Mapping[str, Any]) -> str:
    return canonical_hash(dict(manifest))


def build_manifest(workdir: Path) -> dict[str, Any]:
    reg = registry()
    for slot in filled_slots(reg):
        tree = V1.materialize(slot["commit"], slot["src_tree"], workdir)
        if V1.arm_closure(tree, slot) != slot["closure_sha256"]:
            raise KitRefused(f"slot {slot['arm_id']}: the registry's closure is stale")
    protocol = protocol_part(evaluator_closure())
    formal = formal_set()
    return {
        "kind": MANIFEST_KIND,
        "protocol_version": PLAN_V2.protocol_version,
        "protocol": protocol,
        "protocol_id": canonical_hash(protocol),
        "arms": reg["slots"],
        "arm_registry_sha256": _sha256(REGISTRY),
        "sealed_sets": {
            "formal": {
                **formal,
                "commitments_file_sha256": _sha256(FORMAL_COMMITMENTS)
                if FORMAL_COMMITMENTS.exists()
                else None,
            },
            "exploratory": {
                **EXPLORATORY_SET,
                "commitments_file_sha256": _sha256(EXPLORATORY_COMMITMENTS),
            },
        },
        "dry_run_sha256": dry_run_files(),
    }


def verify(
    workdir: Path,
    archive: Path | None = None,
    formal_archive: Path | None = None,
    quick: bool = False,
) -> list[str]:
    problems: list[str] = []
    if not MANIFEST.exists():
        return ["no kit-v2 kit-manifest.json: the kit is not frozen"]
    frozen = _load(MANIFEST)
    if frozen.get("kind") != MANIFEST_KIND:
        return ["kit-manifest.json is not a kit v2 manifest"]
    closure = evaluator_closure() if not quick else frozen["protocol"]["evaluator_closure_sha256"]
    now = protocol_part(closure)
    for key, value in now.items():
        if key == "environment":
            continue
        if json.loads(json.dumps(value)) != frozen["protocol"].get(key):
            changed = (
                sorted(
                    k
                    for k in set(value) | set(frozen["protocol"][key])
                    if value.get(k) != frozen["protocol"][key].get(k)
                )[:8]
                if isinstance(value, dict) and isinstance(frozen["protocol"].get(key), dict)
                else ""
            )
            problems.append(f"protocol: {key} differs from the freeze {changed}".rstrip())
    if (
        now["environment"]["interpreter_key"]
        != frozen["protocol"]["environment"]["interpreter_key"]
    ):
        problems.append(
            f"interpreter {now['environment']['interpreter_key']} is not the frozen "
            f"{frozen['protocol']['environment']['interpreter_key']}"
        )
    if canonical_hash(frozen["protocol"]) != frozen["protocol_id"]:
        problems.append("the manifest's protocol id does not match its protocol section")
    if _sha256(REGISTRY) != frozen["arm_registry_sha256"] or registry()["slots"] != frozen["arms"]:
        problems.append("the arm registry differs from the frozen registry")
    formal = {
        **formal_set(),
        "commitments_file_sha256": _sha256(FORMAL_COMMITMENTS)
        if FORMAL_COMMITMENTS.exists()
        else None,
    }
    if formal != frozen["sealed_sets"]["formal"]:
        problems.append("the formal sealed-set pins differ from the freeze")
    exploratory = {**EXPLORATORY_SET, "commitments_file_sha256": _sha256(EXPLORATORY_COMMITMENTS)}
    if exploratory != frozen["sealed_sets"]["exploratory"]:
        problems.append("the exploratory sealed-set pins differ from the freeze")
    problems.extend(commitments_check(EXPLORATORY_COMMITMENTS, EXPLORATORY_SET))
    if formal["status"] == "PINNED":
        problems.extend(commitments_check(FORMAL_COMMITMENTS, formal))
        if formal["commitments_root"] == EXPLORATORY_SET["commitments_root"]:
            problems.append("the formal set is the round-5 set: it cannot be formal evidence")
    if dry_run_files() != frozen["dry_run_sha256"]:
        problems.append("the dry-run outputs differ from the freeze")
    if not quick:
        for slot in filled_slots(registry()):
            try:
                tree = V1.materialize(slot["commit"], slot["src_tree"], workdir)
                if V1.arm_closure(tree, slot) != slot["closure_sha256"]:
                    problems.append(f"arm {slot['arm_id']}: its closure differs from the pin")
            except (KitRefused, subprocess.CalledProcessError) as exc:
                problems.append(f"arm {slot['arm_id']}: {exc}")
        try:
            if V1.archive_sha256(archive) != EXPLORATORY_SET["archive_sha256"]:
                problems.append("the round-5 encrypted archive's SHA-256 is not the pinned one")
        except (KitRefused, OSError) as exc:
            problems.append(f"the round-5 encrypted archive could not be hashed: {exc}")
        if (
            formal["status"] == "PINNED"
            and formal_archive is not None
            and V1._sha256(formal_archive) != formal["archive_sha256"]
        ):
            problems.append("the formal encrypted archive's SHA-256 is not the pinned one")
    return problems


# -- the evaluator's phases ----------------------------------------------------------------------


def load_inputs(
    package_path: Path, sealed_path: Path, *, set_name: str | None
) -> tuple[hw.EnginePackage, hw.HiddenWorldSet]:
    """`set_name` None: the PUBLIC example. Otherwise the package must be the pinned set's."""
    if set_name == "formal" and formal_set()["status"] != "PINNED":
        raise KitRefused("the formal sealed set is not pinned yet (pin-set, then freeze)")
    catalog = ring_catalog()
    example = set_name is None
    package = hw.parse_engine_package(
        hw.load_document(package_path, repo=ROOT, allow_example=example), catalog
    )
    if example != package.example_only:
        raise KitRefused("the example flag and the package's example_only disagree")
    if set_name == "formal":
        pins = formal_set()
        if pins["status"] != "PINNED":
            raise KitRefused("the formal sealed set is not pinned yet (pin-set, then freeze)")
        commitments = _load(FORMAL_COMMITMENTS)
    elif set_name == "exploratory":
        pins, commitments = EXPLORATORY_SET, _load(EXPLORATORY_COMMITMENTS)
    if set_name is not None and (
        package.root != pins["commitments_root"]
        or dict(package.commitments) != dict(commitments["commitments"])
    ):
        raise KitRefused(f"the engine package is not the committed {set_name} set")
    sealed = hw.load_document(sealed_path, repo=ROOT, allow_example=example)
    return package, hw.reveal(sealed, package, catalog, DISCOVERY)


def run_phase(
    package: hw.EnginePackage,
    worlds: hw.HiddenWorldSet,
    out: Path,
    workdir: Path,
    jobs: int,
    *,
    freeze: str,
    set_name: str,
    slots: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Every filled arm on every case, once, at the cap (the round-6 run machinery, unchanged)."""
    by_case = {str(w.case_id): w for w in worlds.worlds}
    trees = {s["arm_id"]: V1.materialize(s["commit"], s["src_tree"], workdir) for s in slots}
    logs = workdir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    tasks = [(c.case_id, s) for c in package.cases for s in slots]

    def task(item: tuple[str, Mapping[str, Any]]) -> tuple[str, str, tuple[tr.TraceEvent, ...]]:
        case_id, slot = item
        events = V1.run_one(
            world=by_case[case_id],
            case_id=case_id,
            package_root=package.root,
            slot=slot,
            tree=trees[slot["arm_id"]],
            budget=PLAN_V2.cap,
            seconds=PLAN_V2.run_seconds,
            log_dir=logs,
        )
        return case_id, str(slot["arm_id"]), events

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        results = list(pool.map(task, tasks))
    runs: dict[str, dict[str, Any]] = {}
    for case_id, arm, events in results:
        path = out / "traces" / case_id / f"{arm}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        text = tr.dumps(events)
        path.write_text(text, encoding="utf-8")
        runs.setdefault(case_id, {})[arm] = {
            "status": tr.status(events),
            "charge": int(events[-1].body["charge"]),
            "events": len(events),
            "head": events[-1].chain,
            "trace_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        }
    summary = {
        "kind": RUN_SUMMARY_KIND,
        "kit_freeze_id": freeze,
        "sealed_set": set_name,
        "package_root": package.root,
        "example_only": package.example_only,
        "cap": PLAN_V2.cap,
        "arms": [s["arm_id"] for s in slots],
        "runs": dict(sorted(runs.items())),
    }
    (out / "run-summary.json").write_text(_dump(summary), encoding="utf-8")
    return summary


_SCORE: dict[str, Any] = {}


def classify(world: hw.HiddenWorld) -> dict[str, Any]:
    return ambiguity.classify(
        world,
        ring_catalog(),
        DISCOVERY,
        GRAMMAR,
        PLAN_V2.ambiguity_band,
        PLAN_V2.ambiguity_band_sensitivity,
    )


def score_case(case_id: str) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    worlds: hw.HiddenWorldSet = _SCORE["worlds"]
    out: Path = _SCORE["out"]
    summary = _SCORE["summary"]
    world = next(w for w in worlds.worlds if w.case_id == case_id)
    scorer = cp.world_scorer(world, ring_catalog(), DISCOVERY, GRAMMAR)
    case = classify(world)
    needles = {world.world_id, str(world.salt)} | {
        str(e.effect_id) for e in world.effects if e.effect_id is not None
    }
    rows = []
    for arm in summary["arms"]:
        recorded = summary["runs"].get(case_id, {}).get(arm)
        path = out / "traces" / case_id / f"{arm}.jsonl"
        arm_rows: list[dict[str, Any]]
        if recorded is None or not path.exists():
            arm_rows = [cp._deficient(c, "MISSING", "no trace", None) for c in PLAN_V2.ladder]
        else:
            try:
                events = tr.loads(path.read_text(encoding="utf-8"))
            except (ValueError, KeyError) as exc:
                events = ()
                arm_rows = [cp._deficient(c, cp.TAMPERED, str(exc), None) for c in PLAN_V2.ladder]
            if events:
                arm_rows = cp.score_trace(scorer, events, PLAN_V2.ladder, recorded["head"])
                said = [
                    {"answer": e.body.get("answer"), "identity": e.body.get("identity")}
                    for e in events
                    if e.kind in (tr.DECLARE, tr.REGISTER)
                ]
                leaks = find_truth_leaks(said, needles)
                if leaks:
                    arm_rows = [
                        cp._deficient(
                            c,
                            "LEAK",
                            f"truth strings in the arm's output: {leaks[:3]}",
                            recorded["charge"],
                        )
                        for c in PLAN_V2.ladder
                    ]
        for row in arm_rows:
            rows.append(
                {
                    "case_id": case_id,
                    "arm": arm,
                    "world_category": world.category,
                    "case_class": case["case_class"],
                    **row,
                }
            )
    return case_id, case, rows


def score_phase(
    package: hw.EnginePackage,
    worlds: hw.HiddenWorldSet,
    out: Path,
    jobs: int,
    *,
    freeze: str,
    set_name: str,
) -> dict[str, Any]:
    summary = _load(out / "run-summary.json")
    if summary.get("kind") != RUN_SUMMARY_KIND or summary["package_root"] != package.root:
        raise KitRefused("the run summary was not produced against this package")
    if summary["kit_freeze_id"] != freeze or summary["sealed_set"] != set_name:
        raise KitRefused("the run was made with another kit freeze or another sealed set")
    _SCORE.update(worlds=worlds, out=out, summary=summary)
    cases = [c.case_id for c in package.cases]
    if jobs > 1:
        with Pool(jobs) as pool:
            scored = pool.map(score_case, cases)
    else:
        scored = [score_case(c) for c in cases]
    rows = [r for _, _, case_rows in scored for r in case_rows]
    classes = {case_id: info for case_id, info, _ in scored}
    result = analysis.analyse(
        rows,
        PLAN_V2,
        summary["arms"],
        {k: v["case_class"] for k, v in classes.items()},
        exploratory=set_name != "formal",
    )
    concordance = {
        "label_consistent": sum(
            1
            for v in classes.values()
            if v["author_category"] in ambiguity.CONSISTENT[v["case_class"]]
        ),
        "label_inconsistent_cases": sorted(
            k
            for k, v in classes.items()
            if v["author_category"] not in ambiguity.CONSISTENT[v["case_class"]]
        ),
    }
    rows_text = "[\n" + ",\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n]\n"
    results = {
        "kind": RESULTS_KIND,
        "kit_freeze_id": freeze,
        "sealed_set": set_name,
        "package_root": package.root,
        "example_only": package.example_only,
        "reveal_verified": True,
        "run_summary_sha256": _sha256(out / "run-summary.json"),
        "case_classification": dict(sorted(classes.items())),
        "author_label_concordance": concordance,
        "analysis": result,
    }
    (out / "rows.json").write_text(rows_text, encoding="utf-8")
    (out / "results.json").write_text(_dump(results), encoding="utf-8")
    write_digest(out, freeze, package.root)
    return results


def write_digest(out: Path, freeze: str, root: str) -> None:
    digest = {
        "kind": "lab-brain/independent-eval-results-digest@2",
        "kit_freeze_id": freeze,
        "package_root": root,
        "files_sha256": {
            p.relative_to(out).as_posix(): _sha256(p)
            for p in sorted(out.rglob("*"))
            if p.is_file() and p.name not in ("results-digest.json", "results-digest.sig")
        },
    }
    (out / "results-digest.json").write_text(_dump(digest), encoding="utf-8")


# -- signing (the round-6 scheme under the v2 namespace) ------------------------------------------


def sign(key: Path, out: Path) -> str:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    private = serialization.load_pem_private_key(key.read_bytes(), password=None)
    if not isinstance(private, Ed25519PrivateKey):
        raise KitRefused("the signing key is not an Ed25519 key")
    message = SIGNATURE_NAMESPACE + (out / "results-digest.json").read_bytes()
    public = private.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    record = {
        "algorithm": "Ed25519",
        "namespace": SIGNATURE_NAMESPACE.decode().rstrip("\x00"),
        "public_key": base64.b64encode(public).decode(),
        "signature": base64.b64encode(private.sign(message)).decode(),
    }
    (out / "results-digest.sig").write_text(_dump(record), encoding="utf-8")
    return record["public_key"]


def verify_signature(out: Path, public_key: str | None) -> list[str]:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    problems = []
    record = _load(out / "results-digest.sig")
    if public_key is not None and record["public_key"] != public_key:
        problems.append("the signature's key is not the evaluator's published key")
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(record["public_key"]))
    message = SIGNATURE_NAMESPACE + (out / "results-digest.json").read_bytes()
    try:
        key.verify(base64.b64decode(record["signature"]), message)
    except InvalidSignature:
        problems.append("the signature does not verify")
    for name, expected in _load(out / "results-digest.json")["files_sha256"].items():
        path = out / name
        if not path.exists() or _sha256(path) != expected:
            problems.append(f"{name} differs from the signed digest")
    return problems


# -- the dry run on the PUBLIC example ------------------------------------------------------------


def dry_run(workdir: Path, jobs: int, check: bool) -> int:
    """seal -> blind run of every pinned arm -> reveal -> classify -> score -> plan v2, on the
    PUBLIC example (its results are labelled EXPLORATORY: an example is never evidence)."""
    catalog = ring_catalog()
    data = hw.load_document(EXAMPLE, repo=ROOT, allow_example=True)
    sealed, package_data = hw.seal(
        hw.parse_hidden_worlds(data, catalog, DISCOVERY), salts=V1._example_salt
    )
    slots = filled_slots(registry())
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="kit2-dry-") as tmp:
        out = Path(tmp) / "dry-run"
        out.mkdir()
        (out / "example.sealed.json").write_text(_dump(sealed), encoding="utf-8")
        (out / "example.engine-package.json").write_text(_dump(package_data), encoding="utf-8")
        package, worlds = load_inputs(
            out / "example.engine-package.json", out / "example.sealed.json", set_name=None
        )
        freeze = "dry-run:not-a-freeze"
        run_phase(
            package, worlds, out, workdir, jobs, freeze=freeze, set_name="example", slots=slots
        )
        score_phase(package, worlds, out, jobs, freeze=freeze, set_name="example")
        produced = {
            p.relative_to(out).as_posix(): p.read_bytes() for p in out.rglob("*") if p.is_file()
        }
        elapsed = time.monotonic() - started
        if check:
            committed = {
                p.relative_to(DRY).as_posix(): p.read_bytes() for p in DRY.rglob("*") if p.is_file()
            }
            stale = sorted(
                k for k in set(produced) | set(committed) if produced.get(k) != committed.get(k)
            )
            print(
                f"dry run reproduced in {elapsed:.0f} s: "
                + ("STALE: " + ", ".join(stale[:10]) if stale else "every file byte-identical")
            )
            return 1 if stale else 0
        if DRY.exists():
            shutil.rmtree(DRY)
        shutil.copytree(out, DRY)
    print(f"dry run written to {_rel(DRY)} in {elapsed:.0f} s ({len(produced)} files)")
    return 0


# -- power and calibration ------------------------------------------------------------------------


def power_table() -> dict[str, Any]:
    plan = PLAN_V2
    a = plan.safety_alpha
    smallest = {
        format(p, ".3f"): {str(k): exact.smallest_n(p, k, a) for k in (0, 1, 2, 3)}
        for p in (0.05, 0.02, 0.01)
    }
    ns = (58, 100, 150, 200, 300, 500)
    rates = (0.0, 0.001, 0.002, 0.005, 0.01, 0.02)
    passing = {
        str(n): {
            "allowed_events": exact.allowed_events(n, plan.p_max, a),
            "zero_event_bound": round(exact.cp_upper(0, n, a), 6),
            "p_pass_at_true_rate": {
                format(p, ".3f"): round(exact.pass_probability(n, p, plan.p_max, a), 4)
                for p in rates
            },
        }
        for n in ns
    }
    power80 = {}
    for p in (0.001, 0.002, 0.005):
        n = exact.smallest_n(plan.p_max, 0, a)
        while exact.pass_probability(n, p, plan.p_max, a) < 0.8 and n < 5000:
            n += 1
        power80[format(p, ".3f")] = n
    k = exact.normal_ppf(0.975) + exact.normal_ppf(0.8)
    mdd = {
        str(n): {format(sd, ".1f"): round(k * sd / n**0.5, 4) for sd in (0.5, 1.0, 1.5, 2.0)}
        for n in ns
    }
    return {
        "p_max": format(plan.p_max, ".4f"),
        "safety_alpha_one_sided": format(a, ".4f"),
        "smallest_n_for_bound_below_p": smallest,
        "smallest_n_note": "cases needed so that k false endorsements still give an exact "
        "one-sided 95 % upper bound <= p (k = 0 is the rule of three: n ~ 3 / p)",
        "s1_pass_probability": passing,
        "n_for_80pct_pass_at_true_rate": power80,
        "utility_mdd": mdd,
        "utility_mdd_note": "minimum detectable mean utility difference (80 % power, two-sided "
        "5 %, normal approximation) for a per-case SD of the utility difference of 0.5-2.0 "
        "units; with lambda = 9 a single false endorsement moves a 58-case mean by 0.17",
        "exploratory_58": {
            "zero_event_bound": round(exact.cp_upper(0, 58, a), 6),
            "s1_reachable": exact.allowed_events(58, plan.p_max, a) >= 0,
        },
    }


def calibration_table() -> dict[str, Any]:
    b4 = {"UNSUPPORTED_CLAIM": 0.4}
    scenarios = {
        "null: candidate behaves as the baseline": (b4, b4),
        "never commits": ({}, b4),
        "strong but unsafe: false endorsements at p_max": (
            {"IDENTIFIED": 0.5, "FALSE_ENDORSEMENT": 0.02},
            b4,
        ),
        "strong and safe": ({"IDENTIFIED": 0.5, "FALSE_ENDORSEMENT": 0.002}, b4),
        "modest and safe": ({"IDENTIFIED": 0.2, "FALSE_ENDORSEMENT": 0.002}, b4),
    }
    return {
        "rate_bounds": calibration.exact_coverage_table(
            (58, 150, 300), (0.001, 0.005, 0.01, 0.02, 0.05, 0.1)
        ),
        "paired_rare": calibration.paired_rare(
            (58, 150, 300), ((0.005, 0.0), (0.01, 0.0), (0.02, 0.0), (0.01, 0.005), (0.03, 0.01))
        ),
        "checkpoint_dependence": calibration.checkpoint_dependence(
            (58, 150, 300),
            checkpoints=len(PLAN_V2.ladder),
            trap=0.03,
            sporadic=0.002,
            simulations=1000,
            seed=PLAN_V2.bootstrap_seed,
        ),
        "decision_rule": calibration.operating(
            PLAN_V2,
            (58, 150, 300),
            scenarios,
            identifiable_share=0.6,
            simulations=200,
            resamples=500,
            seed=PLAN_V2.bootstrap_seed,
        ),
    }


def _write_or_check(path: Path, value: Any, check: bool) -> int:
    text = _dump(value)
    if check:
        same = path.exists() and path.read_text(encoding="utf-8") == text
        print(f"{path.name} is current" if same else f"STALE: {path.name}")
        return 0 if same else 1
    path.write_text(text, encoding="utf-8")
    print(f"wrote {_rel(path)}")
    return 0


# -- pinning (data only; then re-freeze) ----------------------------------------------------------


def pin_arm(args: argparse.Namespace, workdir: Path) -> int:
    reg = registry()
    slot = next((s for s in reg["slots"] if s["arm_id"] == args.arm_id), None)
    if slot is None:
        raise KitRefused(f"no slot {args.arm_id} in the registry")
    commit = V1._git("rev-parse", "--verify", f"{args.commit}^{{commit}}").strip()
    src_tree = V1._git("rev-parse", f"{commit}:src").strip()
    filled = {
        **slot,
        "status": "PINNED",
        "commit": commit,
        "src_tree": src_tree,
        "entry": args.entry,
        "arm_name": args.arm_name or args.arm_id,
        "context": dict(slot.get("context") or reg["default_context"]),
    }
    tree = V1.materialize(commit, src_tree, workdir)
    filled["closure_sha256"] = V1.arm_closure(tree, filled)
    reg["slots"] = [filled if s["arm_id"] == args.arm_id else s for s in reg["slots"]]
    REGISTRY.write_text(_dump(reg), encoding="utf-8")
    print(f"pinned {args.arm_id} at {commit}; re-run dry-run, then freeze, before any run")
    return 0


def pin_set(args: argparse.Namespace) -> int:
    data = _load(args.commitments)
    if canonical_hash(dict(data["commitments"])) != data["root"]:
        raise KitRefused("the commitments file does not hash to its root")
    if data["root"] == EXPLORATORY_SET["commitments_root"]:
        raise KitRefused("this is the round-5 set: it is exploratory only, never formal")
    if data.get("interface", {}).get("catalog_digest") != ring_catalog().digest:
        raise KitRefused("the formal set was not made for the frozen catalog")
    pins = {
        **formal_set(),
        "status": "PINNED",
        "source_commit": args.source_commit,
        "archive_path": args.archive_path,
        "archive_sha256": args.archive_sha256,
        "commitments_root": data["root"],
        "cases": data["cases"],
    }
    FORMAL_COMMITMENTS.write_text(_dump(data), encoding="utf-8")
    FORMAL_SET.write_text(_dump(pins), encoding="utf-8")
    print("pinned the formal set; re-freeze (the protocol id must not change)")
    return 0


# -- main -----------------------------------------------------------------------------------------


def _frozen_or_refuse(workdir: Path, archive: Path | None, formal_archive: Path | None) -> str:
    problems = verify(workdir, archive, formal_archive)
    if problems:
        for p in problems:
            print(f"MISMATCH: {p}", file=sys.stderr)
        raise KitRefused("verify failed: the kit is not the frozen kit v2; refusing to run")
    return freeze_id(_load(MANIFEST))


def main(argv: list[str] | None = None) -> int:
    if argv is None and os.environ.get("PYTHONHASHSEED") != "0":
        env = {**os.environ, "PYTHONHASHSEED": "0"}
        os.execve(
            sys.executable, [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]], env
        )
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--archive", type=Path)
    v.add_argument("--formal-archive", type=Path)
    v.add_argument("--quick", action="store_true")
    for name in ("run", "score"):
        p = sub.add_parser(name)
        p.add_argument("--set", choices=SETS, required=True, dest="set_name")
        p.add_argument("--package", type=Path, required=True)
        p.add_argument("--sealed", type=Path, required=True)
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--archive", type=Path)
        p.add_argument("--formal-archive", type=Path)
        p.add_argument("--jobs", type=int, default=4)
    k = sub.add_parser("keygen")
    k.add_argument("--key", type=Path, required=True)
    s = sub.add_parser("sign")
    s.add_argument("--key", type=Path, required=True)
    s.add_argument("--out", type=Path, required=True)
    vs = sub.add_parser("verify-signature")
    vs.add_argument("--out", type=Path, required=True)
    vs.add_argument("--public-key")
    d = sub.add_parser("dry-run")
    d.add_argument("--check", action="store_true")
    d.add_argument("--jobs", type=int, default=4)
    for name in ("power", "calibrate"):
        sub.add_parser(name).add_argument("--check", action="store_true")
    pa = sub.add_parser("pin-arm")
    pa.add_argument("--arm-id", required=True)
    pa.add_argument("--commit", required=True)
    pa.add_argument("--entry", required=True)
    pa.add_argument("--arm-name")
    ps = sub.add_parser("pin-set")
    ps.add_argument("--commitments", type=Path, required=True)
    ps.add_argument("--archive-sha256", required=True)
    ps.add_argument("--archive-path", required=True)
    ps.add_argument("--source-commit", required=True)
    sub.add_parser("freeze")
    parser.add_argument(
        "--workdir", type=Path, default=Path(tempfile.gettempdir()) / "lab-brain-kit2"
    )
    args = parser.parse_args(argv)
    workdir: Path = args.workdir
    workdir.mkdir(parents=True, exist_ok=True)
    if args.command == "verify":
        problems = verify(workdir, args.archive, args.formal_archive, args.quick)
        for problem in problems:
            print(f"MISMATCH: {problem}")
        if not problems:
            frozen = _load(MANIFEST)
            print(
                f"verify: OK; kit v2 freeze id {freeze_id(frozen)}; protocol id "
                f"{frozen['protocol_id']}; formal set {frozen['sealed_sets']['formal']['status']}"
            )
        return 1 if problems else 0
    if args.command in ("run", "score"):
        freeze = _frozen_or_refuse(workdir, args.archive, args.formal_archive)
        package, worlds = load_inputs(args.package, args.sealed, set_name=args.set_name)
        args.out.mkdir(parents=True, exist_ok=True)
        slots = filled_slots(_load(MANIFEST))
        if args.command == "run":
            if (args.out / "run-summary.json").exists():
                raise KitRefused("this output directory already holds a run; a run is made once")
            summary = run_phase(
                package,
                worlds,
                args.out,
                workdir,
                args.jobs,
                freeze=freeze,
                set_name=args.set_name,
                slots=slots,
            )
            print(
                f"run complete ({args.set_name}): {sum(len(v) for v in summary['runs'].values())} "
                f"runs; publish run-summary.json sha256 {_sha256(args.out / 'run-summary.json')}"
            )
        else:
            results = score_phase(
                package, worlds, args.out, args.jobs, freeze=freeze, set_name=args.set_name
            )
            print(f"scored; decision {results['analysis']['decision']}; sign results-digest.json")
        return 0
    if args.command == "keygen":
        print(f"public key (publish it): {V1.keygen(args.key)}")
        return 0
    if args.command == "sign":
        print(f"signed with public key {sign(args.key, args.out)}")
        return 0
    if args.command == "verify-signature":
        problems = verify_signature(args.out, args.public_key)
        for problem in problems:
            print(f"MISMATCH: {problem}")
        print("signature and files verify" if not problems else "signature check FAILED")
        return 1 if problems else 0
    if args.command == "dry-run":
        return dry_run(workdir, args.jobs, args.check)
    if args.command == "power":
        return _write_or_check(POWER, power_table(), args.check)
    if args.command == "calibrate":
        return _write_or_check(CALIBRATION, calibration_table(), args.check)
    if args.command == "pin-arm":
        return pin_arm(args, workdir)
    if args.command == "pin-set":
        return pin_set(args)
    if args.command == "freeze":
        manifest = build_manifest(workdir)
        MANIFEST.write_text(_dump(manifest), encoding="utf-8")
        print(
            f"wrote {_rel(MANIFEST)}; freeze id {freeze_id(manifest)}; protocol id "
            f"{manifest['protocol_id']}"
        )
        return 0
    return 2  # pragma: no cover


if __name__ == "__main__":
    raise SystemExit(main())
