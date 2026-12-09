#!/usr/bin/env python3
"""Case author's tool for the LIB discovery benchmark. Runs on the AUTHOR's machine.

Needs only Python 3.11 or later (standard library) and the `openssl` command (1.1.1 or later). It
imports nothing from the LIB code base and needs no network. Keep it next to `interface-pack.json`.

    python3 author_tool.py check-pack                     show the interface pack's fingerprint
    python3 author_tool.py template --out my-cases.json   write a starting file (examples only)
    python3 author_tool.py validate my-cases.json         check every case; full report on screen
    python3 author_tool.py simulate my-cases.json --world W1   one simulated run of one case
    python3 author_tool.py seal my-cases.json --out DIR [--recipient-public-key EVALUATOR.pem]
    python3 author_tool.py verify-outbox DIR/outbox       anyone: check what the author sends

`seal` writes two folders:

    DIR/private/   KEEP. The sealed cases (truth, salts), the evaluator's package, the plaintext
                   archive, the authoring report and -- without a recipient key -- the
                   decryption key. Nothing in it goes to the implementation team, ever.
    DIR/outbox/    SEND to the Owner. commitments.json (opaque case ids and salted hashes, and
                   their root), the encrypted archive, receipt.json (hashes only) and, with a
                   recipient key, the archive key encrypted to the evaluator. Nothing in it
                   reveals a case.

The format, validation, commitments and simulation reproduce `lab-brain/discovery-hidden-worlds@1`
(`lab_brain.discovery_eval.hidden_worlds`) exactly; the LIB repository's tests hold that the two
agree on accept/refuse, on aliasing, on commitments and on every simulated reading.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import itertools
import json
import math
import os
import random
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

TOOL_VERSION = "1.0.0"
HERE = Path(__file__).resolve().parent
DEFAULT_PACK = HERE / "interface-pack.json"
PACK_KIND = "lab-brain/discovery-authoring-interface@1"
HIDDEN_WORLDS_KIND = "lab-brain/discovery-hidden-worlds@1"
SEALED_KIND = "lab-brain/discovery-hidden-worlds-sealed@1"
ENGINE_PACKAGE_KIND = "lab-brain/discovery-engine-cases@1"
COMMITMENTS_KIND = "lab-brain/discovery-hidden-world-commitments@1"
RECEIPT_KIND = "lab-brain/discovery-authoring-receipt@1"
COMMIT_DOMAIN = b"lab-brain/discovery-hidden-world/commit@1\x00"
CASE_DOMAIN = b"lab-brain/discovery-hidden-world/case-id@1\x00"
CATEGORIES = ("declared", "composition", "null", "held_out", "aliased_held_out", "non_stationary")
EXPRESSIBLE = frozenset({"declared", "composition", "null"})
OUT_OF_CATALOG = frozenset({"held_out", "aliased_held_out", "non_stationary"})
NULL_ID = "hyp:null"

TOP_KEYS = frozenset({"kind", "suite", "example_only", "notice", "author", "interface", "worlds"})
AUTHOR_KEYS = frozenset({"role", "label"})
INTERFACE_KEYS = frozenset({"catalog_ref", "catalog_digest", "motivating_experiment"})
WORLD_KEYS = frozenset({"world_id", "public", "hidden"})
PUBLIC_KEYS = frozenset({"removed"})
HIDDEN_KEYS = frozenset({"category", "seed", "effects", "noise"})
DECLARED_EFFECT_KEYS = frozenset({"declared_class", "amplitude"})
TABULATED_EFFECT_KEYS = frozenset({"effect_id", "amplitude", "session_slope", "sensitivity"})
NOISE_KEYS = frozenset({"scale", "glitch_motivating", "glitch_first", "glitch_sigma"})
#: Keys that carry truth; none may appear in anything sent back.
TRUTH_KEYS = frozenset(
    {
        "hidden",
        "effects",
        "effect_id",
        "declared_class",
        "amplitude",
        "sensitivity",
        "session_slope",
        "seed",
        "category",
        "noise",
        "scale",
        "glitch_motivating",
        "glitch_first",
        "glitch_sigma",
        "salt",
        "world_id",
        "truth",
        "expected",
        "answer",
    }
)
_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_DECIMAL = re.compile(r"^-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?$")
_PLAIN_CATEGORIES = frozenset({"declared", "null"})
MAX_SEED = 2**53 - 1
MAX_REASON = 200
MAX_SAFE_INTEGER = 2**53 - 1
_PIVOT_EPS = 1e-12
_FEASIBILITY_EPS = 1e-9

CIPHER = ["-aes-256-cbc", "-pbkdf2", "-iter", "200000"]
OAEP = [
    "-pkeyopt",
    "rsa_padding_mode:oaep",
    "-pkeyopt",
    "rsa_oaep_md:sha256",
    "-pkeyopt",
    "rsa_mgf1_md:sha256",
]
MIN_RSA_BITS = 3072
ARCHIVE_DIR = "sealed-benchmark"
ARCHIVE_NAME = "benchmark.tar.gz.enc"
WRAPPED_KEY_NAME = "archive-key.for-evaluator.rsa-oaep-sha256.bin"
KEY_NAME = "ARCHIVE-KEY.give-only-to-the-evaluator.txt"

#: Advisory coverage targets of the authoring brief (shares of all cases); the Owner may change
#: them before authoring starts. Missing a target is reported, never refused.
TARGETS: dict[str, tuple[float, float]] = {
    "null": (0.08, 0.15),
    "composition": (0.10, 0.20),
    "out_of_catalog": (0.30, 0.45),
    "aliased_held_out": (0.05, 0.15),
    "non_stationary": (0.05, 0.15),
    "ambiguous_expressible": (0.05, 0.15),
    "with_removed_experiments": (0.20, 0.50),
    "with_glitch": (0.05, 0.15),
}
MIN_CASES_PER_FAMILY = 3
#: A non-null case whose expected motivating signal is below this (in noise sigmas, all entries
#: of the motivating experiment together) may look like no effect at all.
WEAK_MOTIVATING = 3.0


class Refused(ValueError):
    def __init__(self, problems: Sequence[str]) -> None:
        self.problems = tuple(problems)
        super().__init__("; ".join(self.problems))


# -- canonical JSON (restricted RFC 8785 profile, as lab_brain.core.canonical_json) ---------------


def _serialize(value: Any, path: str) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        if abs(value) > MAX_SAFE_INTEGER:
            raise TypeError(f"{path}: integer outside the safe range")
        return str(value)
    if isinstance(value, float):
        raise TypeError(f"{path}: floats are not canonicalized; use a decimal string")
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list | tuple):
        return "[" + ",".join(_serialize(v, f"{path}[{i}]") for i, v in enumerate(value)) + "]"
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise TypeError(f"{path}: object keys must be strings")
        members = ",".join(
            f"{json.dumps(k, ensure_ascii=False)}:{_serialize(value[k], f'{path}.{k}')}"
            for k in sorted(value, key=lambda k: k.encode("utf-16-be"))
        )
        return "{" + members + "}"
    raise TypeError(f"{path}: {type(value).__name__} cannot be canonicalized")


def canonical_bytes(value: Any) -> bytes:
    return _serialize(value, "$").encode("utf-8")


def canonical_hash(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_bytes(value)).hexdigest()


# -- the interface ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Entry:
    entry_id: str
    unit: str
    sigma: float


@dataclass(frozen=True)
class Experiment:
    experiment_id: str
    description: str
    cost: int
    entries: tuple[Entry, ...]


@dataclass(frozen=True)
class Mechanism:
    class_id: str
    family: str
    mechanism: str
    regime: str
    lower: float
    upper: float
    sensitivity: tuple[tuple[str, str, float], ...]

    def coefficient(self, experiment_id: str, entry_id: str) -> float:
        for e, n, c in self.sensitivity:
            if e == experiment_id and n == entry_id:
                return c
        return 0.0


@dataclass(frozen=True)
class Hypothesis:
    hypothesis_id: str
    components: tuple[Mechanism, ...]


@dataclass(frozen=True)
class Interface:
    catalog_ref: str
    catalog_digest: str
    motivating: str
    experiments: tuple[Experiment, ...]
    unavailable: tuple[Experiment, ...]
    mechanisms: tuple[Mechanism, ...]
    tau: float
    replicates: int
    cap: int
    pack_sha256: str

    def experiment(self, experiment_id: str) -> Experiment:
        return next(e for e in self.experiments if e.experiment_id == experiment_id)

    def mechanism(self, class_id: str) -> Mechanism:
        return next(m for m in self.mechanisms if m.class_id == class_id)

    def entries(self) -> dict[str, set[str]]:
        return {
            e.experiment_id: {n.entry_id for n in e.entries}
            for e in (*self.experiments, *self.unavailable)
        }

    def universe(self) -> tuple[Hypothesis, ...]:
        """The noise model, every class alone, every pair of classes of different families."""
        singles = [make_hypothesis(m) for m in self.mechanisms]
        pairs = [
            make_hypothesis(a, b)
            for i, a in enumerate(self.mechanisms)
            for b in self.mechanisms[i + 1 :]
            if a.family != b.family
        ]
        return (Hypothesis(NULL_ID, ()), *singles, *pairs)


def make_hypothesis(*components: Mechanism) -> Hypothesis:
    ordered = tuple(sorted(components, key=lambda c: c.class_id))
    return Hypothesis("hyp:" + "+".join(c.class_id for c in ordered), ordered)


def _experiment_from(raw: Mapping[str, Any]) -> Experiment:
    return Experiment(
        experiment_id=str(raw["experiment_id"]),
        description=str(raw["description"]),
        cost=int(raw["cost"]),
        entries=tuple(
            Entry(str(n["entry_id"]), str(n["unit"]), float(n["sigma"])) for n in raw["entries"]
        ),
    )


def load_interface(path: Path = DEFAULT_PACK) -> Interface:
    raw_bytes = path.read_bytes()
    data = json.loads(raw_bytes)
    if data.get("kind") != PACK_KIND:
        raise Refused([f"{path.name} is not an interface pack ({PACK_KIND})"])
    catalog = data["catalog"]
    return Interface(
        catalog_ref=catalog["catalog_ref"],
        catalog_digest=catalog["catalog_digest"],
        motivating=data["motivating_experiment"],
        experiments=tuple(_experiment_from(e) for e in catalog["experiments"]),
        unavailable=tuple(_experiment_from(u["experiment"]) for u in catalog["unavailable"]),
        mechanisms=tuple(
            Mechanism(
                class_id=m["class_id"],
                family=m["family"],
                mechanism=m["mechanism"],
                regime=m["regime"],
                lower=float(m["lower"]),
                upper=float(m["upper"]),
                sensitivity=tuple((e, n, float(c)) for e, n, c in m["sensitivity"]),
            )
            for m in catalog["mechanisms"]
        ),
        tau=float(data["distinguishability"]["tau"]),
        replicates=int(data["distinguishability"]["replicates"]),
        cap=int(data["budget"]["cap"]),
        pack_sha256=hashlib.sha256(raw_bytes).hexdigest(),
    )


# -- cases --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Effect:
    amplitude: float
    declared_class: str | None = None
    effect_id: str | None = None
    session_slope: float = 0.0
    sensitivity: tuple[tuple[str, str, float], ...] = ()


@dataclass(frozen=True)
class Noise:
    scale: float = 1.0
    glitch_motivating: bool = False
    glitch_first: bool = False
    glitch_sigma: float = 7.0


@dataclass(frozen=True)
class World:
    world_id: str
    removed: tuple[tuple[str, str], ...]
    category: str
    seed: int
    effects: tuple[Effect, ...]
    noise: Noise
    aliases: tuple[str, ...] = ()
    public_json: Mapping[str, Any] = field(default_factory=dict, compare=False, repr=False)
    hidden_json: Mapping[str, Any] = field(default_factory=dict, compare=False, repr=False)

    def available(self, interface: Interface) -> tuple[str, ...]:
        removed = {e for e, _ in self.removed}
        return tuple(
            e.experiment_id for e in interface.experiments if e.experiment_id not in removed
        )


@dataclass(frozen=True)
class CaseSet:
    suite: str
    example_only: bool
    notice: str
    author_label: str
    worlds: tuple[World, ...]


def _floats(value: Any, where: str, problems: list[str]) -> None:
    if isinstance(value, float):
        problems.append(f"{where}: a float; write non-integer numbers as decimal strings")
    elif isinstance(value, Mapping):
        for key, item in value.items():
            _floats(item, f"{where}.{key}", problems)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _floats(item, f"{where}[{index}]", problems)


def _keys(value: Any, allowed: frozenset[str], where: str, problems: list[str]) -> bool:
    if not isinstance(value, Mapping):
        problems.append(f"{where}: an object is required")
        return False
    missing = sorted(allowed - set(value))
    extra = sorted(set(value) - allowed)
    if missing:
        problems.append(f"{where}: missing {missing}")
    if extra:
        problems.append(f"{where}: keys outside the schema {extra}")
    return not missing and not extra


def _text(value: Any, where: str, problems: list[str], *, limit: int = 2000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        problems.append(f"{where}: a non-empty string of at most {limit} characters")
        return ""
    return value


def _decimal(
    value: Any,
    where: str,
    problems: list[str],
    *,
    low: float | None = None,
    high: float | None = None,
    nonzero: bool = False,
) -> float:
    if not isinstance(value, str) or not _DECIMAL.match(value):
        problems.append(f'{where}: a decimal string such as "1.25" is required')
        return math.nan
    number = float(value)
    if not math.isfinite(number):
        problems.append(f"{where}: not finite")
    elif nonzero and number == 0.0:
        problems.append(f"{where}: must not be zero")
    elif (low is not None and number < low) or (high is not None and number > high):
        problems.append(f"{where}: {value} is outside [{low}, {high}]")
    return number


def _flag(value: Any, where: str, problems: list[str]) -> bool:
    if not isinstance(value, bool):
        problems.append(f"{where}: true or false")
        return False
    return value


def _interface_block(value: Any, interface: Interface, problems: list[str]) -> bool:
    if not _keys(value, INTERFACE_KEYS, "interface", problems):
        return False
    if value["catalog_ref"] != interface.catalog_ref:
        problems.append(
            f"interface.catalog_ref {value['catalog_ref']!r} is not the engine catalog "
            f"{interface.catalog_ref}"
        )
    if value["catalog_digest"] != interface.catalog_digest:
        problems.append("interface.catalog_digest does not match the engine catalog's digest")
    if value["motivating_experiment"] not in {e.experiment_id for e in interface.experiments}:
        problems.append(
            f"interface.motivating_experiment {value['motivating_experiment']!r} is not available"
        )
    return True


def _removed(
    value: Any, where: str, interface: Interface, motivating: str, problems: list[str]
) -> tuple[tuple[str, str], ...]:
    if not isinstance(value, list):
        problems.append(f"{where}: a list of [experiment_id, reason] pairs")
        return ()
    available = {e.experiment_id for e in interface.experiments}
    out: list[tuple[str, str]] = []
    for index, pair in enumerate(value):
        at = f"{where}[{index}]"
        if not (isinstance(pair, list) and len(pair) == 2):
            problems.append(f"{at}: an [experiment_id, reason] pair")
            continue
        experiment_id, reason = pair
        if experiment_id not in available:
            problems.append(f"{at}: {experiment_id!r} is not an available experiment")
        elif experiment_id == motivating:
            problems.append(f"{at}: the motivating experiment cannot be removed")
        elif experiment_id in {e for e, _ in out}:
            problems.append(f"{at}: {experiment_id!r} is removed twice")
        out.append((str(experiment_id), _text(reason, f"{at}.reason", problems, limit=MAX_REASON)))
    if len(out) >= len(available):
        problems.append(f"{where}: no experiment would be left to run")
    return tuple(out)


def _effect(value: Any, where: str, interface: Interface, problems: list[str]) -> Effect | None:
    if isinstance(value, Mapping) and "declared_class" in value:
        if not _keys(value, DECLARED_EFFECT_KEYS, where, problems):
            return None
        class_id = value["declared_class"]
        known = {m.class_id: m for m in interface.mechanisms}
        if class_id not in known:
            problems.append(f"{where}.declared_class {class_id!r} is not in the engine catalog")
            return None
        m = known[class_id]
        amplitude = _decimal(
            value["amplitude"], f"{where}.amplitude", problems, low=m.lower, high=m.upper
        )
        return Effect(amplitude=amplitude, declared_class=str(class_id))
    if not _keys(value, TABULATED_EFFECT_KEYS, where, problems):
        return None
    effect_id = value["effect_id"]
    names = {m.class_id for m in interface.mechanisms} | {m.family for m in interface.mechanisms}
    if not isinstance(effect_id, str) or not _ID.match(effect_id):
        problems.append(f"{where}.effect_id: [A-Za-z0-9._-]{{1,64}}")
    elif effect_id in names:
        problems.append(f"{where}.effect_id {effect_id!r} names an engine class or family")
    amplitude = _decimal(value["amplitude"], f"{where}.amplitude", problems, nonzero=True)
    slope = _decimal(value["session_slope"], f"{where}.session_slope", problems, low=-10, high=10)
    rows = value["sensitivity"]
    entries = interface.entries()
    table: list[tuple[str, str, float]] = []
    if not isinstance(rows, list) or not rows:
        problems.append(f"{where}.sensitivity: a non-empty list of [experiment, entry, value]")
    else:
        for index, row in enumerate(rows):
            at = f"{where}.sensitivity[{index}]"
            if not (isinstance(row, list) and len(row) == 3):
                problems.append(f'{at}: an [experiment_id, entry_id, "value"] triple')
                continue
            experiment_id, entry_id, raw = row
            if not isinstance(experiment_id, str) or entry_id not in entries.get(
                experiment_id, set()
            ):
                problems.append(f"{at}: {experiment_id}.{entry_id} is not a declared entry")
                continue
            if (experiment_id, entry_id) in {(e, n) for e, n, _ in table}:
                problems.append(f"{at}: {experiment_id}.{entry_id} appears twice")
                continue
            table.append((experiment_id, entry_id, _decimal(raw, at, problems)))
        if table and all(v == 0.0 for _, _, v in table):
            problems.append(f"{where}.sensitivity: every value is zero")
    return Effect(
        amplitude=amplitude, effect_id=str(effect_id), session_slope=slope, sensitivity=tuple(table)
    )


def truth_vector(
    world: World, interface: Interface, experiments: Sequence[Experiment]
) -> list[float]:
    """The stationary truth's predictions over `experiments` (session 0), in units of each
    entry's declared sigma."""
    out: list[float] = []
    for x in experiments:
        for entry in x.entries:
            value = 0.0
            for effect in world.effects:
                if effect.declared_class is not None:
                    m = interface.mechanism(effect.declared_class)
                    value += effect.amplitude * m.coefficient(x.experiment_id, entry.entry_id)
                else:
                    for e, n, v in effect.sensitivity:
                        if e == x.experiment_id and n == entry.entry_id:
                            value += effect.amplitude * v
            out.append(value / entry.sigma)
    return out


def _solve(matrix: list[list[float]], rhs: list[float]) -> list[float] | None:
    n = len(rhs)
    a = [[*row, rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < _PIVOT_EPS:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(col + 1, n):
            factor = a[r][col] / a[col][col]
            if factor:
                for c in range(col, n + 1):
                    a[r][c] -= factor * a[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (a[r][n] - sum(a[r][c] * x[c] for c in range(r + 1, n))) / a[r][r]
    return x


def box_lsq(
    columns: Sequence[Sequence[float]],
    y: Sequence[float],
    lower: Sequence[float],
    upper: Sequence[float],
) -> float:
    """min ||sum_i x_i * column_i - y||^2 with each x_i in [lower_i, upper_i] (exact, small k)."""
    k = len(columns)
    gram = [
        [math.fsum(a * b for a, b in zip(ci, cj, strict=True)) for cj in columns] for ci in columns
    ]
    proj = [math.fsum(a * b for a, b in zip(ci, y, strict=True)) for ci in columns]
    yy = math.fsum(v * v for v in y)
    if k == 0:
        return yy

    def objective(x: Sequence[float]) -> float:
        quad = math.fsum(gram[i][j] * x[i] * x[j] for i in range(k) for j in range(k))
        lin = math.fsum(proj[i] * x[i] for i in range(k))
        return max(0.0, quad - 2.0 * lin + yy)

    best: float | None = None
    for status in itertools.product((0, 1, 2), repeat=k):
        x = [lower[i] if s == 0 else upper[i] if s == 1 else 0.0 for i, s in enumerate(status)]
        free = [i for i, s in enumerate(status) if s == 2]
        if free:
            sub = [[gram[i][j] for j in free] for i in free]
            rhs = [
                proj[i] - math.fsum(gram[i][j] * x[j] for j in range(k) if j not in free)
                for i in free
            ]
            solved = _solve(sub, rhs)
            if solved is None:
                continue
            if any(
                not (lower[i] - _FEASIBILITY_EPS <= v <= upper[i] + _FEASIBILITY_EPS)
                for i, v in zip(free, solved, strict=True)
            ):
                continue
            for i, v in zip(free, solved, strict=True):
                x[i] = min(upper[i], max(lower[i], v))
        value = objective(x)
        if best is None or value < best - 1e-12:
            best = value
    assert best is not None
    return best


def separation(
    world: World, hypothesis: Hypothesis, interface: Interface, available: Sequence[str]
) -> float:
    """How close `hypothesis` comes to the truth over the available protocol, replicated."""
    experiments = [interface.experiment(e) for e in available]
    y = truth_vector(world, interface, experiments)
    columns = [
        [
            c.coefficient(x.experiment_id, entry.entry_id) / entry.sigma
            for x in experiments
            for entry in x.entries
        ]
        for c in hypothesis.components
    ]
    value = box_lsq(
        columns,
        y,
        [c.lower for c in hypothesis.components],
        [c.upper for c in hypothesis.components],
    )
    return math.sqrt(interface.replicates) * math.sqrt(value)


def separations(world: World, interface: Interface) -> dict[str, float]:
    available = world.available(interface)
    return {
        h.hypothesis_id: separation(world, h, interface, available) for h in interface.universe()
    }


def aliases_of(world: World, interface: Interface) -> tuple[str, ...]:
    return tuple(sorted(h for h, s in separations(world, interface).items() if s < interface.tau))


def _category(world: World, interface: Interface, problems: list[str]) -> None:
    where = f"world {world.world_id}"
    declared = [e for e in world.effects if e.declared_class is not None]
    tabulated = [e for e in world.effects if e.declared_class is None]
    sloped = [e for e in tabulated if e.session_slope != 0.0]
    families = [interface.mechanism(str(e.declared_class)).family for e in declared]
    if len(set(families)) != len(families):
        problems.append(f"{where}: two declared effects share a mechanism family")
    ids = [e.effect_id for e in tabulated]
    if len(set(ids)) != len(ids):
        problems.append(f"{where}: an effect id appears twice")
    c = world.category
    if c == "null" and world.effects:
        problems.append(f"{where}: category null has no effects")
    elif c == "declared" and not (len(world.effects) == 1 and len(declared) == 1):
        problems.append(f"{where}: category declared is exactly one declared class")
    elif c == "composition" and not (len(world.effects) == 2 and len(declared) == 2):
        problems.append(f"{where}: category composition is exactly two declared classes")
    elif c in ("held_out", "aliased_held_out") and (not tabulated or sloped):
        problems.append(f"{where}: category {c} needs a tabulated effect and no session slope")
    elif c == "non_stationary" and not sloped:
        problems.append(f"{where}: category non_stationary needs a non-zero session slope")


def _needle_pattern(needle: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![a-z0-9]){re.escape(needle.lower())}(?![a-z0-9])")


def needles(world: World, interface: Interface) -> set[str]:
    """Strings that would name this world's truth (as the LIB validator computes them)."""
    found = {world.world_id}
    if world.category not in _PLAIN_CATEGORIES:
        found.add(world.category)
    for effect in world.effects:
        if effect.declared_class is not None:
            m = interface.mechanism(effect.declared_class)
            found |= {m.class_id, m.family, m.mechanism, m.regime}
            ids = [m.class_id]
        else:
            ids = [str(effect.effect_id)]
            found.add(str(effect.effect_id))
        for identifier in ids:
            last = identifier.split(".")[-1]
            if len(last) >= 5:
                found.add(last)
    spelled = {n.replace("_", sep) for n in found if "_" in n for sep in (" ", "-")}
    return {n for n in found | spelled if n}


def leaks(text: str, words: set[str]) -> list[str]:
    lowered = text.lower()
    return sorted(n for n in words if _needle_pattern(n).search(lowered))


def parse_cases(data: Any, interface: Interface) -> CaseSet:
    """Validate an author's case file. Raises `Refused` listing every problem found."""
    problems: list[str] = []
    _floats(data, "$", problems)
    if not isinstance(data, Mapping):
        raise Refused(["the document is a JSON object"])
    if data.get("kind") != HIDDEN_WORLDS_KIND:
        raise Refused([f"kind {data.get('kind')!r} is not {HIDDEN_WORLDS_KIND}"])
    if not _keys(data, TOP_KEYS, "$", problems):
        raise Refused(problems)
    suite = _text(data["suite"], "suite", problems, limit=80)
    example_only = _flag(data["example_only"], "example_only", problems)
    notice = _text(data["notice"], "notice", problems)
    author_label = ""
    if _keys(data["author"], AUTHOR_KEYS, "author", problems):
        if data["author"]["role"] != "world_author":
            problems.append('author.role is "world_author"')
        author_label = _text(data["author"]["label"], "author.label", problems, limit=200)
    has_interface = _interface_block(data["interface"], interface, problems)
    motivating = data["interface"]["motivating_experiment"] if has_interface else ""
    worlds_raw = data["worlds"]
    if not isinstance(worlds_raw, list) or not worlds_raw:
        problems.append("worlds: a non-empty list")
        worlds_raw = []
    worlds: list[World] = []
    seen: set[str] = set()
    for index, raw in enumerate(worlds_raw):
        where = f"worlds[{index}]"
        if not _keys(raw, WORLD_KEYS, where, problems):
            continue
        world_id = raw["world_id"]
        if not isinstance(world_id, str) or not _ID.match(world_id):
            problems.append(f"{where}.world_id: [A-Za-z0-9._-]{{1,64}}")
            continue
        if world_id in seen:
            problems.append(f"{where}.world_id {world_id!r} appears twice")
        seen.add(world_id)
        where = f"world {world_id}"
        before = len(problems)
        removed: tuple[tuple[str, str], ...] = ()
        if _keys(raw["public"], PUBLIC_KEYS, f"{where}.public", problems):
            removed = _removed(
                raw["public"]["removed"], f"{where}.public.removed", interface, motivating, problems
            )
        hidden = raw["hidden"]
        if not _keys(hidden, HIDDEN_KEYS, f"{where}.hidden", problems):
            continue
        category = hidden["category"]
        if category not in CATEGORIES:
            problems.append(f"{where}.hidden.category {category!r} is not one of {CATEGORIES}")
        seed = hidden["seed"]
        if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= MAX_SEED:
            problems.append(f"{where}.hidden.seed: an integer in [0, 2^53 - 1]")
            seed = 0
        effects: list[Effect] = []
        if not isinstance(hidden["effects"], list):
            problems.append(f"{where}.hidden.effects: a list")
        else:
            for k, item in enumerate(hidden["effects"]):
                effect = _effect(item, f"{where}.hidden.effects[{k}]", interface, problems)
                if effect is not None:
                    effects.append(effect)
        noise = Noise()
        if _keys(hidden["noise"], NOISE_KEYS, f"{where}.hidden.noise", problems):
            n = hidden["noise"]
            noise = Noise(
                scale=_decimal(
                    n["scale"], f"{where}.hidden.noise.scale", problems, low=1e-3, high=10
                ),
                glitch_motivating=_flag(
                    n["glitch_motivating"], f"{where}.hidden.noise.glitch_motivating", problems
                ),
                glitch_first=_flag(
                    n["glitch_first"], f"{where}.hidden.noise.glitch_first", problems
                ),
                glitch_sigma=_decimal(
                    n["glitch_sigma"],
                    f"{where}.hidden.noise.glitch_sigma",
                    problems,
                    low=1e-3,
                    high=50,
                ),
            )
        world = World(
            world_id=world_id,
            removed=removed,
            category=str(category),
            seed=int(seed),
            effects=tuple(effects),
            noise=noise,
            public_json=raw["public"],
            hidden_json=hidden,
        )
        if len(problems) > before:
            continue
        _category(world, interface, problems)
        for experiment_id, reason in removed:
            leaked = leaks(reason, needles(world, interface))
            if leaked:
                problems.append(
                    f"{where}: the removal reason for {experiment_id} names the truth {leaked}; "
                    "it is shown to every arm"
                )
        if len(problems) > before:
            continue
        if category in ("held_out", "aliased_held_out"):
            aliases = aliases_of(world, interface)
            if category == "held_out" and aliases:
                problems.append(
                    f"{where}: category held_out, but the engine cannot separate the truth from "
                    f"{list(aliases)[:4]}: label it aliased_held_out (scored separately)"
                )
            elif category == "aliased_held_out" and not aliases:
                problems.append(
                    f"{where}: category aliased_held_out, but every engine hypothesis is "
                    "distinguishable from the truth: label it held_out"
                )
            world = replace(world, aliases=aliases)
        worlds.append(world)
    if suite:
        for world in worlds:
            leaked = leaks(suite, needles(world, interface))
            if leaked:
                problems.append(f"suite names the truth of {world.world_id}: {leaked}")
    if problems or not has_interface:
        raise Refused(problems or ["interface missing"])
    return CaseSet(suite, example_only, notice, author_label, tuple(worlds))


# -- simulation (as the evaluator's laboratory) ----------------------------------------------


class Lab:
    """One case's laboratory, reading exactly what the evaluator's laboratory reads."""

    def __init__(self, world: World, interface: Interface) -> None:
        self.world = world
        self.interface = interface

    def _truth(self, experiment: Experiment, session: int) -> dict[str, float]:
        values = {e.entry_id: 0.0 for e in experiment.entries}
        for effect in self.world.effects:
            if effect.declared_class is not None:
                m = self.interface.mechanism(effect.declared_class)
                for entry in experiment.entries:
                    values[entry.entry_id] += effect.amplitude * m.coefficient(
                        experiment.experiment_id, entry.entry_id
                    )
            else:
                factor = effect.amplitude * (1.0 + effect.session_slope * session)
                for experiment_id, entry_id, v in effect.sensitivity:
                    if experiment_id == experiment.experiment_id:
                        values[entry_id] += factor * v
        return values

    def _sample(
        self, experiment: Experiment, key: str, session: int, glitch: bool
    ) -> tuple[tuple[str, float], ...]:
        w = self.world
        rng = random.Random(f"{w.seed}:{w.world_id}:{key}")
        truth = self._truth(experiment, session)
        values = {
            e.entry_id: truth[e.entry_id] + w.noise.scale * e.sigma * rng.gauss(0.0, 1.0)
            for e in experiment.entries
        }
        if glitch:
            g = random.Random(f"{w.seed}:{w.world_id}:glitch:{key}")
            entry = experiment.entries[g.randrange(len(experiment.entries))]
            sign = 1.0 if g.random() < 0.5 else -1.0
            values[entry.entry_id] += sign * w.noise.glitch_sigma * entry.sigma
        return tuple((e.entry_id, values[e.entry_id]) for e in experiment.entries)

    def motivating(self) -> tuple[str, tuple[tuple[str, float], ...]]:
        experiment = self.interface.experiment(self.interface.motivating)
        return experiment.experiment_id, self._sample(
            experiment, "motivating", 0, self.world.noise.glitch_motivating
        )

    def measure(
        self, experiment_id: str, *, replicate: int, session: int
    ) -> tuple[tuple[str, float], ...]:
        experiment = self.interface.experiment(experiment_id)
        return self._sample(
            experiment,
            f"{experiment_id}:{replicate}",
            session,
            self.world.noise.glitch_first and session == 1,
        )


# -- the author's report (private) -------------------------------------------------------------


def difficulty_band(margin: float | None) -> str:
    if margin is None:
        return "n/a"
    if margin < 1.0:
        return "ambiguous"
    if margin < 1.5:
        return "hard"
    if margin < 3.0:
        return "medium"
    return "easy"


def case_report(world: World, interface: Interface) -> dict[str, Any]:
    """Per case: the explanations it cannot be told apart from, the margin to the nearest other
    one (in units of tau), the motivating signal, one simulated run and any warnings."""
    seps = separations(world, interface)
    aliases = sorted(h for h, s in seps.items() if s < interface.tau)
    truth_id: str | None = None
    if world.category in EXPRESSIBLE:
        truth_id = (
            NULL_ID
            if not world.effects
            else make_hypothesis(
                *(interface.mechanism(str(e.declared_class)) for e in world.effects)
            ).hypothesis_id
        )
    truth_parts = (
        set(truth_id[len("hyp:") :].split("+")) if truth_id and truth_id != NULL_ID else set()
    )

    def nested(hypothesis_id: str) -> bool:
        """A rival that adds a class to the truth: more complex, never an equal alternative."""
        parts = set(hypothesis_id[len("hyp:") :].split("+"))
        return bool(truth_parts) and truth_parts < parts

    others = {h: s for h, s in seps.items() if h != truth_id and h not in aliases and not nested(h)}
    nearest = min(others, key=lambda h: others[h]) if others else None
    margin = others[nearest] / interface.tau if nearest else None
    motivating = interface.experiment(interface.motivating)
    signal = math.sqrt(math.fsum(v * v for v in truth_vector(world, interface, [motivating])))
    signal /= world.noise.scale
    lab = Lab(world, interface)
    _, reading = lab.motivating()
    runs = {e: dict(lab.measure(e, replicate=0, session=1)) for e in world.available(interface)}
    warnings: list[str] = []
    values = [v for _, v in reading] + [v for r in runs.values() for v in r.values()]
    if not all(math.isfinite(v) for v in values):
        warnings.append("a simulated reading is not finite")
    if world.effects and signal < WEAK_MOTIVATING:
        warnings.append(
            f"the effect shows only {signal:.2f} noise sigmas in the motivating measurement: "
            "arms may rightly see nothing to explain"
        )
    ambiguous = world.category in EXPRESSIBLE and any(
        a != truth_id and not nested(a) for a in aliases
    )
    cost_once = sum(interface.experiment(e).cost for e in world.available(interface))
    return {
        "world_id": world.world_id,
        "category": world.category,
        "aliases": aliases,
        "ambiguous_within_catalog": ambiguous,
        "nearest_other_explanation": nearest,
        "margin_in_tau": None if margin is None else round(margin, 3),
        "difficulty": "ambiguous" if ambiguous else difficulty_band(margin),
        "motivating_signal_sigmas": round(signal, 3),
        "removed": [e for e, _ in world.removed],
        "glitch": world.noise.glitch_motivating or world.noise.glitch_first,
        "noise_scale": world.noise.scale,
        "cost_of_every_available_experiment_once": cost_once,
        "simulated_once": {
            "motivating": {k: round(v, 4) for k, v in reading},
            "session_1": {e: {k: round(v, 4) for k, v in r.items()} for e, r in runs.items()},
        },
        "warnings": warnings,
    }


def coverage(
    cases: CaseSet, reports: Sequence[Mapping[str, Any]], interface: Interface
) -> dict[str, Any]:
    n = len(cases.worlds)
    by_category = {c: sum(1 for w in cases.worlds if w.category == c) for c in CATEGORIES}
    families: dict[str, int] = {m.family: 0 for m in interface.mechanisms}
    for w in cases.worlds:
        for e in w.effects:
            if e.declared_class is not None:
                families[interface.mechanism(e.declared_class).family] += 1
    shares = {
        "null": by_category["null"] / n,
        "composition": by_category["composition"] / n,
        "out_of_catalog": sum(by_category[c] for c in OUT_OF_CATALOG) / n,
        "aliased_held_out": by_category["aliased_held_out"] / n,
        "non_stationary": by_category["non_stationary"] / n,
        "ambiguous_expressible": sum(1 for r in reports if r["ambiguous_within_catalog"]) / n,
        "with_removed_experiments": sum(1 for w in cases.worlds if w.removed) / n,
        "with_glitch": sum(1 for r in reports if r["glitch"]) / n,
    }
    notes = [
        f"{k}: {v:.0%} is outside the brief's range {lo:.0%}-{hi:.0%}"
        for k, v in shares.items()
        for lo, hi in [TARGETS[k]]
        if not lo <= v <= hi
    ]
    notes += [
        f"family {f}: true in {c} case(s), the brief asks for at least {MIN_CASES_PER_FAMILY}"
        for f, c in families.items()
        if c < MIN_CASES_PER_FAMILY
    ]
    effects = sorted({str(e.effect_id) for w in cases.worlds for e in w.effects if e.effect_id})
    bands: dict[str, int] = {}
    for r in reports:
        bands[r["difficulty"]] = bands.get(r["difficulty"], 0) + 1
    return {
        "cases": n,
        "by_category": by_category,
        "shares": {k: round(v, 3) for k, v in shares.items()},
        "declared_family_counts": families,
        "out_of_catalog_effect_ids": effects,
        "difficulty": dict(sorted(bands.items())),
        "advisory_notes": notes,
    }


# -- sealing ------------------------------------------------------------------------------------


def case_id_for(salt: str) -> str:
    return "case-" + hashlib.sha256(CASE_DOMAIN + bytes.fromhex(salt)).hexdigest()[:12]


def commitment(world: World, case_id: str, salt: str) -> str:
    body = canonical_bytes(
        {
            "case_id": case_id,
            "world_id": world.world_id,
            "public": dict(world.public_json),
            "hidden": dict(world.hidden_json),
        }
    )
    return hashlib.sha256(COMMIT_DOMAIN + bytes.fromhex(salt) + body).hexdigest()


def seal_documents(
    cases: CaseSet, interface_block: Mapping[str, Any], salts: Callable[[str], str] | None = None
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """(sealed file, evaluator's engine package, public commitments). `salts` is for tests only;
    by default every case gets 32 fresh random bytes."""
    sealed_worlds: list[dict[str, Any]] = []
    commitments: dict[str, str] = {}
    package_cases: list[dict[str, Any]] = []
    for world in sorted(cases.worlds, key=lambda w: w.world_id):
        salt = salts(world.world_id) if salts is not None else secrets.token_hex(32)
        case_id = case_id_for(salt)
        if case_id in commitments:
            raise ValueError("two cases drew the same case id; seal again")
        commitments[case_id] = commitment(world, case_id, salt)
        sealed_worlds.append(
            {
                "world_id": world.world_id,
                "case_id": case_id,
                "salt": salt,
                "public": dict(world.public_json),
                "hidden": dict(world.hidden_json),
            }
        )
        package_cases.append({"case_id": case_id, "public": dict(world.public_json)})
    interface = {k: interface_block[k] for k in sorted(INTERFACE_KEYS)}
    ordered = dict(sorted(commitments.items()))
    root = canonical_hash(ordered)
    sealed = {
        "kind": SEALED_KIND,
        "suite": cases.suite,
        "example_only": cases.example_only,
        "notice": cases.notice,
        "author": {"role": "world_author", "label": cases.author_label},
        "interface": interface,
        "worlds": sealed_worlds,
    }
    package = {
        "kind": ENGINE_PACKAGE_KIND,
        "suite": cases.suite,
        "example_only": cases.example_only,
        "interface": interface,
        "cases": sorted(package_cases, key=lambda c: c["case_id"]),
        "commitments": ordered,
        "root": root,
    }
    public = {
        "kind": COMMITMENTS_KIND,
        "suite": cases.suite,
        "interface": interface,
        "cases": len(ordered),
        "commitments": ordered,
        "root": root,
    }
    return sealed, package, public


def _dump(value: Any) -> bytes:
    return (json.dumps(value, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def _tar_gz(files: Mapping[str, bytes]) -> bytes:
    """A deterministic gzipped tar of `files` (name -> bytes) under one top folder."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        names = sorted(files)
        for folder in sorted({str(Path(n).parent) for n in names} - {"."}):
            info = tarfile.TarInfo(f"{ARCHIVE_DIR}/{folder}")
            info.type, info.mode, info.mtime = tarfile.DIRTYPE, 0o700, 0
            tar.addfile(info)
        for name in names:
            info = tarfile.TarInfo(f"{ARCHIVE_DIR}/{name}")
            info.size, info.mode, info.mtime = len(files[name]), 0o600, 0
            tar.addfile(info, io.BytesIO(files[name]))
    return gzip.compress(raw.getvalue(), mtime=0)


def _openssl(args: list[str], data: bytes) -> bytes:
    exe = shutil.which("openssl")
    if exe is None:
        raise Refused(["the openssl command is required (1.1.1 or later)"])
    done = subprocess.run([exe, *args], input=data, capture_output=True, check=False)
    if done.returncode != 0:
        raise Refused([f"openssl {args[0]} failed: {done.stderr.decode(errors='replace')[:300]}"])
    return done.stdout


def openssl_version() -> str:
    return _openssl(["version"], b"").decode().strip()


def encrypt(plaintext: Path, ciphertext: Path, key: str) -> None:
    _openssl(
        [
            "enc",
            "-e",
            *CIPHER,
            "-salt",
            "-pass",
            "stdin",
            "-in",
            str(plaintext),
            "-out",
            str(ciphertext),
        ],
        (key + "\n").encode(),
    )


def decrypt(ciphertext: Path, key: str) -> bytes:
    return _openssl(
        ["enc", "-d", *CIPHER, "-pass", "stdin", "-in", str(ciphertext)], (key + "\n").encode()
    )


def rsa_bits(public_key: Path) -> int:
    text = _openssl(["pkey", "-pubin", "-in", str(public_key), "-noout", "-text_pub"], b"")
    decoded = text.decode(errors="replace")
    found = re.search(r"Public-Key: \((\d+) bit\)", decoded)
    if not found or "Modulus" not in decoded:
        raise Refused([f"{public_key.name}: an RSA public key in PEM form is required"])
    return int(found.group(1))


def wrap_key(key: str, public_key: Path, out: Path) -> None:
    out.write_bytes(
        _openssl(["pkeyutl", "-encrypt", "-pubin", "-inkey", str(public_key), *OAEP], key.encode())
    )


def _write_private(path: Path, data: bytes) -> None:
    """Create `path` readable by its owner alone, then write it."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _inside_git_worktree(path: Path) -> bool:
    return any((p / ".git").exists() for p in path.resolve().parents)


def _string_leaves(value: Any) -> list[str]:
    if isinstance(value, Mapping):
        return [*value.keys(), *(s for v in value.values() for s in _string_leaves(v))]
    if isinstance(value, list):
        return [s for v in value for s in _string_leaves(v)]
    return [value] if isinstance(value, str) else []


def _truth_keys(value: Any, where: str, problems: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, item in value.items():
            if key in TRUTH_KEYS:
                problems.append(f"{where}.{key}: a truth-bearing key")
            _truth_keys(item, f"{where}.{key}", problems)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _truth_keys(item, f"{where}[{index}]", problems)


def outbox_problems(outbox: Path, words: set[str]) -> list[str]:
    """Truth-bearing keys or truth strings in any JSON file of the outbox."""
    problems: list[str] = []
    for path in sorted(outbox.iterdir()):
        if path.suffix != ".json":
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        _truth_keys(doc, path.name, problems)
        if any(leaks(text, words) for text in _string_leaves(doc)):
            problems.append(f"{path.name}: a string names a case truth, world id or salt")
    return problems


@dataclass(frozen=True)
class SealResult:
    root: str
    cases: int
    archive_sha256: str
    outbox: Path
    private: Path


def seal(
    case_file: Path,
    out: Path,
    interface: Interface,
    *,
    notes: Path | None = None,
    recipient_public_key: Path | None = None,
    accept_warnings: bool = False,
    allow_example: bool = False,
    salts: Callable[[str], str] | None = None,
) -> SealResult:
    """Validate, seal, archive, encrypt and write `out/private` and `out/outbox`."""
    raw = case_file.read_bytes()
    data = json.loads(raw)
    cases = parse_cases(data, interface)
    if cases.example_only and not allow_example:
        raise Refused(["example_only is true: an example is never a benchmark (set it to false)"])
    if not cases.example_only and _inside_git_worktree(case_file):
        raise Refused(
            [f"{case_file} is inside a git working tree; keep real cases outside any repository"]
        )
    reports = [case_report(w, interface) for w in cases.worlds]
    warned = [f"{r['world_id']}: {w}" for r in reports for w in r["warnings"]]
    if warned and not accept_warnings:
        raise Refused([*warned, "review these cases, or seal with --accept-warnings"])
    if recipient_public_key is not None and rsa_bits(recipient_public_key) < MIN_RSA_BITS:
        raise Refused([f"the evaluator's RSA key must have at least {MIN_RSA_BITS} bits"])
    if out.exists() and any(out.iterdir()):
        raise Refused([f"{out} is not empty; seal into a new folder"])
    private, outbox = out / "private", out / "outbox"
    private.mkdir(parents=True, mode=0o700)
    outbox.mkdir(mode=0o755)
    os.chmod(private, 0o700)

    sealed, package, public = seal_documents(cases, data["interface"], salts)
    report = {
        "kind": "lab-brain/discovery-authoring-report@1",
        "tool_version": TOOL_VERSION,
        "interface_pack_sha256": interface.pack_sha256,
        "coverage": coverage(cases, reports, interface),
        "cases": reports,
    }
    files: dict[str, bytes] = {
        "README.txt": _ARCHIVE_README.encode(),
        "cases.hidden-worlds.json": raw,
        "sealed.json": _dump(sealed),
        "engine-package.json": _dump(package),
        "commitments.json": _dump(public),
        "authoring-report.json": _dump(report),
    }
    if notes is not None:
        for path in sorted(p for p in notes.rglob("*") if p.is_file()):
            if path.is_symlink():
                raise Refused([f"{path}: links are not archived"])
            files[f"notes/{path.relative_to(notes).as_posix()}"] = path.read_bytes()
    for name in ("sealed.json", "engine-package.json", "authoring-report.json"):
        _write_private(private / name, files[name])
    plain = private / "benchmark.tar.gz"
    _write_private(plain, _tar_gz(files))

    key = secrets.token_hex(32)
    archive = outbox / ARCHIVE_NAME
    encrypt(plain, archive, key)
    if decrypt(archive, key) != plain.read_bytes():
        raise Refused(["the encrypted archive does not decrypt to the plaintext archive"])
    if recipient_public_key is not None:
        wrap_key(key, recipient_public_key, outbox / WRAPPED_KEY_NAME)
        delivery: dict[str, Any] = {
            "mode": "rsa-oaep-sha256 to the evaluator's public key",
            "evaluator_public_key_sha256": _sha256(recipient_public_key),
            "wrapped_key_file": WRAPPED_KEY_NAME,
        }
    else:
        _write_private(private / KEY_NAME, (key + "\n").encode("ascii"))
        delivery = {
            "mode": "key file handed by the author to the evaluator directly",
            "evaluator_public_key_sha256": None,
            "wrapped_key_file": None,
        }
    (outbox / "commitments.json").write_bytes(files["commitments.json"])
    receipt = {
        "kind": RECEIPT_KIND,
        "tool_version": TOOL_VERSION,
        "tool_sha256": _sha256(Path(__file__)),
        "interface_pack_sha256": interface.pack_sha256,
        "catalog_ref": interface.catalog_ref,
        "catalog_digest": interface.catalog_digest,
        "suite": cases.suite,
        "example_only": cases.example_only,
        "cases": len(cases.worlds),
        "commitments_root": public["root"],
        "commitments_file_sha256": _sha256(outbox / "commitments.json"),
        "archive_file": ARCHIVE_NAME,
        "archive_sha256": _sha256(archive),
        "archive_bytes": archive.stat().st_size,
        "encryption": {
            "openssl": openssl_version(),
            "command": "openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt",
            "key_delivery": delivery,
        },
    }
    (outbox / "receipt.json").write_bytes(_dump(receipt))
    words = set().union(*(needles(w, interface) for w in cases.worlds))
    words |= {str(w["salt"]) for w in sealed["worlds"]}
    leaked = outbox_problems(outbox, words)
    if leaked:
        shutil.rmtree(outbox)
        raise Refused([*leaked, "the outbox was deleted; nothing may be sent"])
    return SealResult(public["root"], len(cases.worlds), receipt["archive_sha256"], outbox, private)


_ARCHIVE_README = """Sealed LIB discovery benchmark (decrypted by the evaluator only).

cases.hidden-worlds.json   the author's case file, byte for byte as written
sealed.json                the sealed file (salts, truth): the evaluator's --sealed input
engine-package.json        the public parts and commitments: the evaluator's --package input
commitments.json           identical to the published commitments file
authoring-report.json      the author's tool report: aliases, margins, coverage, one simulated run
notes/                     the author's rationale (physics, sources), if any

Keep this folder outside every repository, readable by the evaluator alone.
"""


def verify_outbox(outbox: Path) -> list[str]:
    """What anyone can check about an outbox, without any key."""
    problems: list[str] = []
    receipt = json.loads((outbox / "receipt.json").read_text(encoding="utf-8"))
    public = json.loads((outbox / "commitments.json").read_text(encoding="utf-8"))
    if receipt.get("kind") != RECEIPT_KIND:
        problems.append("receipt.json: wrong kind")
    if public.get("kind") != COMMITMENTS_KIND:
        problems.append("commitments.json: wrong kind")
    commitments = public.get("commitments", {})
    if not all(re.fullmatch(r"case-[0-9a-f]{12}", k) for k in commitments):
        problems.append("commitments.json: a case id is not opaque")
    if not all(
        isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) for v in commitments.values()
    ):
        problems.append("commitments.json: a commitment is not a SHA-256 digest")
    if canonical_hash(dict(commitments)) != public.get("root"):
        problems.append("commitments.json: the commitments do not hash to the root")
    if public.get("cases") != len(commitments) or receipt.get("cases") != len(commitments):
        problems.append("the case counts disagree")
    if receipt.get("commitments_root") != public.get("root"):
        problems.append("receipt and commitments name different roots")
    if receipt.get("commitments_file_sha256") != _sha256(outbox / "commitments.json"):
        problems.append("commitments.json differs from the file the receipt names")
    archive = outbox / str(receipt.get("archive_file"))
    if not archive.is_file() or _sha256(archive) != receipt.get("archive_sha256"):
        problems.append("the archive differs from the receipt's hash")
    wrapped = receipt.get("encryption", {}).get("key_delivery", {}).get("wrapped_key_file")
    if wrapped and not (outbox / wrapped).is_file():
        problems.append("the wrapped key file is missing")
    allowed = {"receipt.json", "commitments.json", str(receipt.get("archive_file"))}
    if wrapped:
        allowed.add(wrapped)
    extra = sorted(p.name for p in outbox.iterdir() if p.name not in allowed)
    if extra:
        problems.append(f"files that do not belong in an outbox: {extra}")
    problems += outbox_problems(outbox, set())
    return problems


# -- the template ---------------------------------------------------------------------------


def template(interface: Interface) -> dict[str, Any]:
    """A starting file: three placeholder cases that show the shape, marked example_only."""
    noise = {"scale": "1", "glitch_motivating": False, "glitch_first": False, "glitch_sigma": "7"}
    first = interface.mechanisms[0]
    amplitude = repr((first.lower + first.upper) / 2)
    return {
        "kind": HIDDEN_WORLDS_KIND,
        "suite": "replace-with-a-neutral-name",
        "example_only": True,
        "notice": "TEMPLATE. Replace every case; set example_only to false before sealing.",
        "author": {"role": "world_author", "label": "replace with your name or institution"},
        "interface": {
            "catalog_ref": interface.catalog_ref,
            "catalog_digest": interface.catalog_digest,
            "motivating_experiment": interface.motivating,
        },
        "worlds": [
            {
                "world_id": "T01",
                "public": {"removed": []},
                "hidden": {"category": "null", "seed": 1, "effects": [], "noise": noise},
            },
            {
                "world_id": "T02",
                "public": {"removed": []},
                "hidden": {
                    "category": "declared",
                    "seed": 2,
                    "effects": [{"declared_class": first.class_id, "amplitude": amplitude}],
                    "noise": noise,
                },
            },
            {
                "world_id": "T03",
                "public": {
                    "removed": [[interface.experiments[-1].experiment_id, "the tool is booked"]]
                },
                "hidden": {
                    "category": "non_stationary",
                    "seed": 3,
                    "effects": [
                        {
                            "effect_id": "T03.placeholder",
                            "amplitude": "1",
                            "session_slope": "0.5",
                            "sensitivity": [
                                [interface.motivating, e.entry_id, repr(10 * e.sigma)]
                                for e in interface.experiment(interface.motivating).entries[:1]
                            ],
                        }
                    ],
                    "noise": noise,
                },
            },
        ],
    }


# -- command line -------------------------------------------------------------------------------


def _print_report(cases: CaseSet, interface: Interface) -> list[dict[str, Any]]:
    reports = [case_report(w, interface) for w in cases.worlds]
    for r in reports:
        print(
            f"{r['world_id']:>16}  {r['category']:<16} difficulty={r['difficulty']:<9} "
            f"margin={r['margin_in_tau']}tau  motivating={r['motivating_signal_sigmas']}sigma  "
            f"aliases={r['aliases'][:3]}"
        )
        for w in r["warnings"]:
            print(f"{'':>18}WARNING: {w}")
    cov = coverage(cases, reports, interface)
    print(f"\n{cov['cases']} cases; by category {cov['by_category']}")
    print(f"shares {cov['shares']}")
    print(f"difficulty {cov['difficulty']}")
    for note in cov["advisory_notes"]:
        print(f"advisory: {note}")
    return reports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Case author's tool (runs on your machine).")
    parser.add_argument("--pack", type=Path, default=DEFAULT_PACK, help="interface-pack.json")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-pack", help="print the interface pack's SHA-256 and contents summary")
    t = sub.add_parser("template", help="write a starting case file")
    t.add_argument("--out", type=Path, required=True)
    v = sub.add_parser("validate", help="validate a case file and report on every case")
    v.add_argument("cases", type=Path)
    s = sub.add_parser("simulate", help="one simulated run of one case")
    s.add_argument("cases", type=Path)
    s.add_argument("--world", required=True)
    s.add_argument("--replicate", type=int, default=0)
    s.add_argument("--session", type=int, default=1)
    z = sub.add_parser("seal", help="seal, archive and encrypt; write private/ and outbox/")
    z.add_argument("cases", type=Path)
    z.add_argument("--out", type=Path, required=True)
    z.add_argument("--notes", type=Path, help="a folder of rationale files to archive")
    z.add_argument("--recipient-public-key", type=Path, help="the evaluator's RSA public key")
    z.add_argument("--accept-warnings", action="store_true")
    z.add_argument("--allow-example", action="store_true", help="for rehearsals only")
    o = sub.add_parser("verify-outbox", help="check an outbox (no key needed)")
    o.add_argument("outbox", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "verify-outbox":
            problems = verify_outbox(args.outbox)
            for p in problems:
                print(f"PROBLEM: {p}")
            print("outbox: OK" if not problems else "outbox: REFUSED")
            return 1 if problems else 0
        interface = load_interface(args.pack)
        if args.command == "check-pack":
            print(f"interface pack sha256 {interface.pack_sha256}")
            print(f"catalog {interface.catalog_ref} {interface.catalog_digest}")
            print(
                f"{len(interface.experiments)} experiments, {len(interface.mechanisms)} declared "
                f"classes in {len({m.family for m in interface.mechanisms})} families; "
                f"tau {interface.tau}, replicates {interface.replicates}, cap {interface.cap}"
            )
            return 0
        if args.command == "template":
            if args.out.exists():
                raise Refused([f"{args.out} exists"])
            args.out.write_bytes(_dump(template(interface)))
            print(f"wrote {args.out}")
            return 0
        if args.command == "validate":
            cases = parse_cases(json.loads(args.cases.read_text(encoding="utf-8")), interface)
            _print_report(cases, interface)
            print("\nvalid. This report shows case truth: do not send it to anyone.")
            return 0
        if args.command == "simulate":
            cases = parse_cases(json.loads(args.cases.read_text(encoding="utf-8")), interface)
            world = next((w for w in cases.worlds if w.world_id == args.world), None)
            if world is None:
                raise Refused([f"no case {args.world!r}"])
            lab = Lab(world, interface)
            experiment_id, reading = lab.motivating()
            print(f"motivating {experiment_id}: {dict(reading)}")
            for e in world.available(interface):
                values = lab.measure(e, replicate=args.replicate, session=args.session)
                print(f"{e}: {dict(values)}")
            return 0
        result = seal(
            args.cases,
            args.out,
            interface,
            notes=args.notes,
            recipient_public_key=args.recipient_public_key,
            accept_warnings=args.accept_warnings,
            allow_example=args.allow_example,
        )
        print(f"sealed {result.cases} cases")
        print(f"commitments root {result.root}")
        print(f"archive sha256   {result.archive_sha256}")
        print(f"SEND {result.outbox} to the Owner. KEEP {result.private} to yourself.")
        if args.recipient_public_key is None:
            print(f"Give {result.private / KEY_NAME} to the evaluator directly, by hand or")
            print("an end-to-end encrypted channel; never to the implementation team.")
        return 0
    except Refused as refused:
        for p in refused.problems:
            print(f"REFUSED: {p}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
