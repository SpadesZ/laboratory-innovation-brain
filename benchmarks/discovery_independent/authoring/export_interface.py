"""Export the PUBLIC experiment interface an independent case author receives.

Run on the implementation side, inside the repository. It writes `interface-pack.json` (the frozen
catalog's experiments, entries, units, noise sigmas, costs, declared mechanism classes with their
forward-model tables and ranges, the distinguishability constants of the engine's protocol and the
run's cost cap) and `MANIFEST.json` (the SHA-256 of every file an author receives).

The pack is the same information every arm receives (protocol §3, "Information each arm
receives"), plus the two constants the case validator needs to decide whether an out-of-catalog
case is separable from every catalog hypothesis. It carries no arm code, no development world, no
grammar and nothing about any hidden case.

    python benchmarks/discovery_independent/authoring/export_interface.py          # rewrite
    python benchmarks/discovery_independent/authoring/export_interface.py --check  # exit 1 if stale
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))

from lab_brain.discovery.catalog import DiscoveryCatalog  # noqa: E402
from lab_brain.discovery.model import ExperimentSpec, MechanismClass  # noqa: E402
from lab_brain.discovery.protocol import DISCOVERY  # noqa: E402
from lab_brain.discovery_eval.independent.plan import PLAN  # noqa: E402
from lab_brain.domains.silicon_photonics.discovery_catalog import (  # noqa: E402, TID251
    MOTIVATING_EXPERIMENT,
    ring_catalog,
)

PACK = HERE / "interface-pack.json"
MANIFEST = HERE / "MANIFEST.json"
TOOL = HERE / "author_tool.py"
PACK_KIND = "lab-brain/discovery-authoring-interface@1"
MANIFEST_KIND = "lab-brain/discovery-authoring-manifest@1"
#: The files an author receives, in addition to the authoring brief.
AUTHOR_FILES = ("author_tool.py", "interface-pack.json")


def _num(value: float) -> str:
    """A float as the decimal string that reads back to exactly the same float."""
    return repr(float(value))


def _experiment(e: ExperimentSpec) -> dict[str, Any]:
    return {
        "experiment_id": e.experiment_id,
        "description": e.description,
        "cost": e.cost,
        "conditions": [[k, v] for k, v in e.conditions],
        "measurement_chain_check": e.chain_check,
        "entries": [
            {"entry_id": n.entry_id, "unit": n.unit, "sigma": _num(n.sigma)} for n in e.entries
        ],
    }


def _mechanism(m: MechanismClass) -> dict[str, Any]:
    return {
        "class_id": m.class_id,
        "family": m.family,
        "mechanism": m.mechanism,
        "regime": m.regime,
        "statement": m.statement,
        "kind": m.kind.value,
        "tier": m.tier.value,
        "parameter": m.parameter,
        "lower": _num(m.lower),
        "upper": _num(m.upper),
        "prior": _num(m.prior),
        "sensitivity": [[e, n, _num(c)] for e, n, c in m.sensitivity],
    }


def build_pack(catalog: DiscoveryCatalog | None = None) -> dict[str, Any]:
    catalog = catalog or ring_catalog()
    return {
        "kind": PACK_KIND,
        "notice": (
            "PUBLIC. The experiment interface every arm receives, for an independent case author. "
            "Numbers are decimal strings that read back exactly. No arm code, development world, "
            "grammar or hidden case is in this file."
        ),
        "catalog": {
            "catalog_ref": catalog.ref,
            "catalog_digest": catalog.digest,
            "question": catalog.question,
            "experiments": [_experiment(e) for e in catalog.experiments],
            "unavailable": [
                {"experiment": _experiment(u.experiment), "reason": u.reason}
                for u in catalog.unavailable
            ],
            "mechanisms": [_mechanism(m) for m in catalog.mechanisms],
        },
        "motivating_experiment": MOTIVATING_EXPERIMENT,
        "distinguishability": {
            "protocol_digest": DISCOVERY.digest,
            "tau": _num(DISCOVERY.distinguish_tau),
            "replicates": DISCOVERY.distinguish_replicates,
            "rule": (
                "Two explanations are distinguishable when every available experiment, each run "
                "`replicates` times, separates their predictions by at least `tau` in units of "
                "each entry's declared noise sigma (Euclidean distance times sqrt(replicates)), "
                "each explanation's amplitude chosen inside its declared range to come as close "
                "as it can. The explanations a case is checked against are: no effect (the noise "
                "model), every declared class alone, and every pair of declared classes of "
                "different families."
            ),
        },
        "budget": {
            "cap": PLAN.cap,
            "checkpoints": list(PLAN.ladder),
            "note": (
                "Every arm runs every case once with this many cost units; its answer is also "
                "read at each checkpoint of realized cost. Values of the frozen round-6 kit plan; "
                "a later kit freeze may change them."
            ),
        },
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _pack_text(pack: dict[str, Any]) -> str:
    return json.dumps(pack, indent=1, ensure_ascii=False) + "\n"


def build_manifest() -> dict[str, Any]:
    return {
        "kind": MANIFEST_KIND,
        "notice": (
            "SHA-256 of every file the independent author receives. The Owner sends these "
            "values to the author by a channel separate from the files themselves."
        ),
        "files": {name: _sha256(HERE / name) for name in AUTHOR_FILES},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if a file is stale")
    args = parser.parse_args(argv)
    pack_text = _pack_text(build_pack())
    if args.check:
        stale = []
        if not PACK.exists() or PACK.read_text(encoding="utf-8") != pack_text:
            stale.append(PACK.name)
        elif not MANIFEST.exists() or json.loads(MANIFEST.read_text("utf-8")) != build_manifest():
            stale.append(MANIFEST.name)
        if stale:
            print(f"stale: {stale}; run export_interface.py")
            return 1
        print("interface pack and manifest: current")
        return 0
    PACK.write_text(pack_text, encoding="utf-8")
    MANIFEST.write_text(json.dumps(build_manifest(), indent=1) + "\n", encoding="utf-8")
    print(f"wrote {PACK.name} and {MANIFEST.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
