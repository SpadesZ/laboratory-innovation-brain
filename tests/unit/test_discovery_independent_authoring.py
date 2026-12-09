"""The independent author's tool (`benchmarks/discovery_independent/authoring/`).

pack            the interface pack is the frozen catalog, exactly; pack and manifest are current
standalone      the tool imports only the standard library and runs isolated, outside the
                repository, from its own two files
parity          the tool and `lab_brain.discovery_eval.hidden_worlds` agree on accept/refuse for
                every malformed and leaking variant of the hidden-world tests, on aliasing and
                separations of random synthetic worlds, on the sealed file, the engine package
                and the root (same salts), and on every simulated reading
seal            the outbox holds only commitments, a receipt and ciphertext, names no truth, and
                verifies; the archive decrypts with the evaluator runbook's own openssl command
                and reveals through `hidden_worlds.reveal`; the public-key mode needs no key
                transfer; examples, cases inside a repository, reused folders, weak cases and
                small keys are refused; tampering is detected

Everything here runs on the PUBLIC example file or on synthetic worlds made by the test. No sealed
material, key or hidden case is used.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import random
import shutil
import subprocess
import sys
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from lab_brain.discovery.loop import hypothesis_universe
from lab_brain.discovery.protocol import DISCOVERY
from lab_brain.discovery_eval import hidden_worlds as hw
from lab_brain.discovery_eval.independent.plan import PLAN
from lab_brain.domains.silicon_photonics.discovery_catalog import ring_catalog
from lab_brain.spec import repo_root

ROOT = repo_root()
AUTHORING = ROOT / "benchmarks" / "discovery_independent" / "authoring"
EXAMPLE = ROOT / "benchmarks" / "discovery_independent" / "example.hidden-worlds.json"
ROUND5_COMMITMENTS = (
    ROOT / "benchmarks" / "discovery_independent" / "kit" / "round5-commitments.json"
)
OPENSSL = shutil.which("openssl")
needs_openssl = pytest.mark.skipif(OPENSSL is None, reason="the openssl command is not installed")


def _load(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@cache
def tool() -> Any:
    return _load("lib_author_tool", AUTHORING / "author_tool.py")


@cache
def exporter() -> Any:
    return _load("lib_authoring_export", AUTHORING / "export_interface.py")


@cache
def hw_tests() -> Any:
    return _load(
        "lib_hidden_world_tests", ROOT / "tests" / "unit" / "test_discovery_hidden_worlds.py"
    )


@cache
def iface() -> Any:
    return tool().load_interface(AUTHORING / "interface-pack.json")


def example_data() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    return data


def _salt(world_id: str) -> str:
    return hashlib.sha256(f"authoring-test:{world_id}".encode()).hexdigest()


def outcome_hw(data: Any) -> tuple[bool, dict[str, tuple[str, ...]]]:
    try:
        parsed = hw.parse_hidden_worlds(data, ring_catalog(), DISCOVERY)
    except hw.HiddenWorldRefused:
        return False, {}
    return True, {w.world_id: w.aliases for w in parsed.worlds}


def outcome_tool(data: Any) -> tuple[bool, dict[str, tuple[str, ...]]]:
    try:
        parsed = tool().parse_cases(data, iface())
    except tool().Refused:
        return False, {}
    return True, {w.world_id: w.aliases for w in parsed.worlds}


# -- pack ---------------------------------------------------------------------------------------


def test_the_interface_pack_and_manifest_are_current() -> None:
    assert exporter().main(["--check"]) == 0


def test_the_pack_is_the_frozen_catalog_exactly() -> None:
    catalog, i = ring_catalog(), iface()
    assert (i.catalog_ref, i.catalog_digest) == (catalog.ref, catalog.digest)
    assert (i.tau, i.replicates) == (DISCOVERY.distinguish_tau, DISCOVERY.distinguish_replicates)
    assert i.cap == PLAN.cap
    assert [e.experiment_id for e in i.experiments] == [
        e.experiment_id for e in catalog.experiments
    ]
    for mine, theirs in zip(i.experiments, catalog.experiments, strict=True):
        assert mine.cost == theirs.cost
        assert [(n.entry_id, n.sigma) for n in mine.entries] == [
            (n.entry_id, n.sigma) for n in theirs.entries
        ]
    assert [e.experiment_id for e in i.unavailable] == [
        u.experiment.experiment_id for u in catalog.unavailable
    ]
    for m, c in zip(i.mechanisms, catalog.mechanisms, strict=True):
        assert (m.class_id, m.family, m.mechanism, m.regime) == (
            c.class_id,
            c.family,
            c.mechanism,
            c.regime,
        )
        assert (m.lower, m.upper, m.sensitivity) == (c.lower, c.upper, c.sensitivity)
    assert [h.hypothesis_id for h in i.universe()] == [
        h.hypothesis_id for h in hypothesis_universe(catalog)
    ]


def test_the_pack_carries_no_arm_grammar_or_world_material() -> None:
    pack = json.loads((AUTHORING / "interface-pack.json").read_text(encoding="utf-8"))
    assert set(pack) == {
        "kind",
        "notice",
        "catalog",
        "motivating_experiment",
        "distinguishability",
        "budget",
    }
    del pack["notice"]
    text = json.dumps(pack).lower()
    for word in ("grammar", "arm_worker", "example-0", "seed", "world_id", "salt"):
        assert word not in text, word


# -- standalone --------------------------------------------------------------------------------


def test_the_tool_imports_only_the_standard_library() -> None:
    tree = ast.parse((AUTHORING / "author_tool.py").read_text(encoding="utf-8"))
    modules = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        str(node.module).split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.level == 0
    }
    assert modules - {"__future__"} <= set(sys.stdlib_module_names), modules


def test_the_tool_constants_are_the_format_constants() -> None:
    t = tool()
    assert t.COMMIT_DOMAIN == hw.COMMIT_DOMAIN and t.CASE_DOMAIN == hw.CASE_DOMAIN
    assert (t.HIDDEN_WORLDS_KIND, t.SEALED_KIND, t.ENGINE_PACKAGE_KIND) == (
        hw.HIDDEN_WORLDS_KIND,
        hw.SEALED_KIND,
        hw.ENGINE_PACKAGE_KIND,
    )
    assert t.CATEGORIES == hw.CATEGORIES and t.EXPRESSIBLE == hw.EXPRESSIBLE
    assert t.TRUTH_KEYS == hw.TRUTH_KEYS
    for name in (
        "TOP_KEYS",
        "AUTHOR_KEYS",
        "INTERFACE_KEYS",
        "WORLD_KEYS",
        "PUBLIC_KEYS",
        "HIDDEN_KEYS",
        "DECLARED_EFFECT_KEYS",
        "TABULATED_EFFECT_KEYS",
        "NOISE_KEYS",
    ):
        assert getattr(t, name) == getattr(hw, name), name
    assert json.loads(ROUND5_COMMITMENTS.read_text())["kind"] == t.COMMITMENTS_KIND


@needs_openssl
def test_the_tool_runs_isolated_outside_the_repository(tmp_path: Path) -> None:
    for name in ("author_tool.py", "interface-pack.json"):
        shutil.copy(AUTHORING / name, tmp_path / name)
    manifest = json.loads((AUTHORING / "MANIFEST.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files"].items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == digest

    def run(*args: str) -> str:
        done = subprocess.run(
            [sys.executable, "-I", "-S", str(tmp_path / "author_tool.py"), *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
            env={"PATH": str(Path(str(OPENSSL)).parent)},
        )
        assert done.returncode == 0, done.stdout + done.stderr
        return done.stdout

    assert manifest["files"]["interface-pack.json"] in run("check-pack")
    run("template", "--out", "template.json")
    assert "valid." in run("validate", "template.json")
    out = run("seal", "template.json", "--out", "sealed", "--allow-example", "--accept-warnings")
    assert "commitments root sha256:" in out
    assert "outbox: OK" in run("verify-outbox", "sealed/outbox")


# -- parity with lab_brain.discovery_eval.hidden_worlds ---------------------------------------


def test_the_example_and_the_template_validate_identically() -> None:
    assert outcome_tool(example_data()) == outcome_hw(example_data())
    assert outcome_tool(example_data())[0]
    template = tool().template(iface())
    assert outcome_tool(template) == outcome_hw(template)
    assert outcome_tool(template)[0]


@pytest.mark.parametrize("name", sorted(hw_tests().MALFORMED))
def test_every_malformed_variant_is_judged_alike(name: str) -> None:
    mutate, _ = hw_tests().MALFORMED[name]
    data = example_data()
    mutate(data)
    assert outcome_tool(data) == outcome_hw(data)
    worlds = data.get("worlds")
    if isinstance(worlds, list) and worlds and isinstance(worlds[0].get("public"), dict):
        worlds[0]["public"].setdefault("removed", []).append(["baseline", "broken"])
        assert outcome_tool(data) == outcome_hw(data) == (False, {})


@pytest.mark.parametrize("name", sorted(hw_tests().LEAKS))
def test_every_leaking_removal_reason_is_refused_alike(name: str) -> None:
    world_id, reason = hw_tests().LEAKS[name]
    data = example_data()
    next(w for w in data["worlds"] if w["world_id"] == world_id)["public"]["removed"] = [
        ["cutback", reason]
    ]
    assert outcome_tool(data) == outcome_hw(data) == (False, {})


def test_structural_refusals_outside_the_worlds_are_judged_alike() -> None:
    variants: list[Callable[[dict[str, Any]], None]] = [
        lambda d: d.update(kind="other"),
        lambda d: d.update(extra=1),
        lambda d: d.update(suite="held-out stress"),
        lambda d: d.update(worlds=[]),
        lambda d: d["author"].update(role="engine_author"),
        lambda d: d["interface"].update(catalog_digest="sha256:" + "0" * 64),
        lambda d: d["interface"].update(motivating_experiment="ellipsometry"),
        lambda d: d["worlds"].append(copy.deepcopy(d["worlds"][0])),
        lambda d: d["worlds"][0].update(world_id="bad id"),
    ]
    for mutate in variants:
        data = example_data()
        mutate(data)
        assert outcome_tool(data) == outcome_hw(data) == (False, {})


def _random_world(rng: random.Random, index: int, catalog: Any) -> dict[str, Any]:
    experiments = [e for e in catalog.experiments if e.experiment_id != "baseline"]
    removed = [
        [e.experiment_id, "not on this die"]
        for e in rng.sample(experiments, rng.choice((0, 0, 1, 2, 4)))
    ]
    noise = {
        "scale": rng.choice(("1", "1.5", "0.8")),
        "glitch_motivating": rng.random() < 0.2,
        "glitch_first": rng.random() < 0.2,
        "glitch_sigma": "7",
    }
    kind = index % 4
    if kind in (0, 1):
        picked = rng.sample(catalog.mechanisms, 2)
        if kind == 1 and picked[0].family != picked[1].family:
            category, chosen = "composition", picked
        else:
            category, chosen = "declared", picked[:1]
        effects: list[dict[str, Any]] = [
            {
                "declared_class": m.class_id,
                "amplitude": repr(round(rng.uniform(m.lower, m.upper), 3)),
            }
            for m in chosen
        ]
    else:
        pool = [
            (e.experiment_id, n.entry_id, n.sigma) for e in catalog.experiments for n in e.entries
        ]
        rows = rng.sample(pool, rng.randint(1, 6))
        slope = "0" if kind == 2 else repr(round(rng.uniform(0.1, 1.0), 2))
        category = "held_out" if kind == 2 else "non_stationary"
        effects = [
            {
                "effect_id": f"synthetic.effect{index}",
                "amplitude": "1",
                "session_slope": slope,
                "sensitivity": [[e, n, repr(round(rng.uniform(-8, 8) * s, 4))] for e, n, s in rows],
            }
        ]
    return {
        "world_id": f"syn-{index:03d}",
        "public": {"removed": removed},
        "hidden": {
            "category": category,
            "seed": rng.randrange(2**31),
            "effects": effects,
            "noise": noise,
        },
    }


@cache
def synthetic_set() -> dict[str, Any]:
    """Random synthetic worlds; a held-out world the validator calls aliased is relabelled."""
    rng = random.Random(20261209)
    catalog = ring_catalog()
    data = example_data()
    data.update(suite="synthetic-parity", worlds=[])
    for index in range(48):
        world = _random_world(rng, index, catalog)
        single = {**data, "worlds": [world]}
        ok, _ = outcome_hw(single)
        if not ok and world["hidden"]["category"] == "held_out":
            world["hidden"]["category"] = "aliased_held_out"
            ok, _ = outcome_hw(single)
        if ok:
            data["worlds"].append(world)
    return data


def test_random_synthetic_worlds_agree_on_acceptance_and_aliases() -> None:
    data = synthetic_set()
    categories = {w["hidden"]["category"] for w in data["worlds"]}
    assert len(data["worlds"]) >= 40
    assert {"declared", "held_out", "aliased_held_out", "non_stationary"} <= categories
    ok, aliases = outcome_tool(data)
    assert ok and (ok, aliases) == outcome_hw(data)


def test_separations_equal_the_engine_side_computation_bit_for_bit() -> None:
    catalog = ring_catalog()
    mine = tool().parse_cases(synthetic_set(), iface())
    theirs = hw.parse_hidden_worlds(synthetic_set(), catalog, DISCOVERY)
    universe = hypothesis_universe(catalog)
    for a, b in zip(mine.worlds, theirs.worlds, strict=True):
        seps = tool().separations(a, iface())
        available = b.available(catalog)
        for h in universe:
            assert seps[h.hypothesis_id] == hw.truth_separation(b, h, catalog, available, DISCOVERY)


@pytest.mark.parametrize("source", ["example", "synthetic"])
def test_sealing_with_the_same_salts_gives_the_same_documents(source: str) -> None:
    data = example_data() if source == "example" else synthetic_set()
    catalog = ring_catalog()
    sealed_hw, package_hw = hw.seal(hw.parse_hidden_worlds(data, catalog, DISCOVERY), salts=_salt)
    sealed, package, public = tool().seal_documents(
        tool().parse_cases(data, iface()), data["interface"], _salt
    )
    assert sealed == sealed_hw and package == package_hw
    assert (
        public["root"] == package_hw["root"] and public["commitments"] == package_hw["commitments"]
    )
    assert set(public) == set(json.loads(ROUND5_COMMITMENTS.read_text()))
    revealed = hw.reveal(sealed, hw.parse_engine_package(package, catalog), catalog, DISCOVERY)
    assert len(revealed.worlds) == len(data["worlds"])


@pytest.mark.parametrize("source", ["example", "synthetic"])
def test_every_simulated_reading_equals_the_evaluator_laboratory(source: str) -> None:
    data = example_data() if source == "example" else synthetic_set()
    catalog = ring_catalog()
    mine = tool().parse_cases(data, iface())
    theirs = hw.parse_hidden_worlds(data, catalog, DISCOVERY)
    for a, b in zip(mine.worlds, theirs.worlds, strict=True):
        lab_a = tool().Lab(a, iface())
        lab_b = hw.HiddenWorldLab(b, catalog, "baseline")
        assert lab_a.motivating() == lab_b.motivating()
        for experiment_id in b.available(catalog):
            for replicate, session in ((0, 1), (1, 2), (2, 5)):
                assert lab_a.measure(
                    experiment_id, replicate=replicate, session=session
                ) == lab_b.measure(experiment_id, replicate=replicate, session=session)


def test_the_report_flags_ambiguity_and_weak_cases() -> None:
    reports = {
        r["world_id"]: r
        for r in (
            tool().case_report(w, iface())
            for w in tool().parse_cases(example_data(), iface()).worlds
        )
    }
    assert reports["example-04"]["ambiguous_within_catalog"]
    assert not reports["example-01"]["ambiguous_within_catalog"]
    assert reports["example-05"]["aliases"] == [] and reports["example-05"]["margin_in_tau"] >= 1
    data = example_data()
    weak = _weak_world()
    data["worlds"] = [weak]
    report = tool().case_report(tool().parse_cases(data, iface()).worlds[0], iface())
    assert report["warnings"] and report["motivating_signal_sigmas"] == 0.0


# -- seal --------------------------------------------------------------------------------------


def _weak_world() -> dict[str, Any]:
    """A drifting effect the motivating measurement cannot see."""
    return {
        "world_id": "weak-01",
        "public": {"removed": []},
        "hidden": {
            "category": "non_stationary",
            "seed": 7,
            "effects": [
                {
                    "effect_id": "synthetic.invisible",
                    "amplitude": "1",
                    "session_slope": "0.5",
                    "sensitivity": [["cutback", "loss_straight", "1.0"]],
                }
            ],
            "noise": {
                "scale": "1",
                "glitch_motivating": False,
                "glitch_first": False,
                "glitch_sigma": "7",
            },
        },
    }


def _write(path: Path, data: dict[str, Any]) -> Path:
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return path


def _seal(tmp_path: Path, data: dict[str, Any], **kwargs: Any) -> Any:
    case_file = _write(tmp_path / "cases.json", data)
    return tool().seal(case_file, tmp_path / "out", iface(), allow_example=True, **kwargs)


def _truth_strings(data: dict[str, Any]) -> set[str]:
    words: set[str] = set()
    for world in data["worlds"]:
        words |= tool().needles(
            tool().parse_cases({**data, "worlds": [world]}, iface()).worlds[0], iface()
        )
    return words


def _decrypt_like_the_runbook(archive: Path, key_file: Path, into: Path) -> None:
    """The evaluator runbook's command (protocol §13 step 3), verbatim but for the paths."""
    into.mkdir()
    command = (
        f"openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass file:{key_file} "
        f"-in {archive} | tar xzf - -C {into}"
    )
    subprocess.run(["bash", "-o", "pipefail", "-c", command], check=True, capture_output=True)


@needs_openssl
def test_the_outbox_holds_no_truth_and_the_archive_reveals(tmp_path: Path) -> None:
    data = synthetic_set()
    result = _seal(tmp_path, data, accept_warnings=True)
    outbox = tmp_path / "out" / "outbox"
    assert sorted(p.name for p in outbox.iterdir()) == [
        "benchmark.tar.gz.enc",
        "commitments.json",
        "receipt.json",
    ]
    assert tool().verify_outbox(outbox) == []
    text = "\n".join((outbox / n).read_text() for n in ("commitments.json", "receipt.json"))
    sealed = json.loads((tmp_path / "out" / "private" / "sealed.json").read_text())
    for word in _truth_strings(data) | {w["salt"] for w in sealed["worlds"]}:
        assert tool().leaks(text, {word}) == [], word
    for key in hw.TRUTH_KEYS:
        assert f'"{key}"' not in text, key
    assert (tmp_path / "out" / "private").stat().st_mode & 0o077 == 0
    key_file = tmp_path / "out" / "private" / tool().KEY_NAME
    assert key_file.stat().st_mode & 0o077 == 0

    _decrypt_like_the_runbook(outbox / "benchmark.tar.gz.enc", key_file, tmp_path / "plain")
    folder = tmp_path / "plain" / "sealed-benchmark"
    catalog = ring_catalog()
    package = hw.parse_engine_package(
        json.loads((folder / "engine-package.json").read_text()), catalog
    )
    public = json.loads((outbox / "commitments.json").read_text())
    assert package.root == public["root"] == result.root
    revealed = hw.reveal(
        json.loads((folder / "sealed.json").read_text()), package, catalog, DISCOVERY
    )
    assert len(revealed.worlds) == public["cases"] == len(data["worlds"])
    assert (folder / "cases.hidden-worlds.json").read_bytes() == (
        tmp_path / "cases.json"
    ).read_bytes()


@needs_openssl
def test_the_public_key_mode_needs_no_key_transfer(tmp_path: Path) -> None:
    private_key, public_key = tmp_path / "evaluator.key", tmp_path / "evaluator.pub.pem"
    subprocess.run(
        [
            str(OPENSSL),
            "genpkey",
            "-algorithm",
            "RSA",
            "-pkeyopt",
            "rsa_keygen_bits:3072",
            "-out",
            str(private_key),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [str(OPENSSL), "pkey", "-in", str(private_key), "-pubout", "-out", str(public_key)],
        check=True,
        capture_output=True,
    )
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "physics.txt").write_text("rationale for every case")
    _seal(tmp_path, example_data(), recipient_public_key=public_key, notes=notes)
    outbox, private = tmp_path / "out" / "outbox", tmp_path / "out" / "private"
    assert not (private / tool().KEY_NAME).exists()
    assert tool().verify_outbox(outbox) == []
    receipt = json.loads((outbox / "receipt.json").read_text())
    delivery = receipt["encryption"]["key_delivery"]
    assert (
        delivery["evaluator_public_key_sha256"]
        == hashlib.sha256(public_key.read_bytes()).hexdigest()
    )
    key_file = tmp_path / "unwrapped.key"
    subprocess.run(
        [
            str(OPENSSL),
            "pkeyutl",
            "-decrypt",
            "-inkey",
            str(private_key),
            *tool().OAEP,
            "-in",
            str(outbox / tool().WRAPPED_KEY_NAME),
            "-out",
            str(key_file),
        ],
        check=True,
        capture_output=True,
    )
    _decrypt_like_the_runbook(outbox / "benchmark.tar.gz.enc", key_file, tmp_path / "plain")
    assert (tmp_path / "plain" / "sealed-benchmark" / "notes" / "physics.txt").exists()


@needs_openssl
def test_a_small_evaluator_key_is_refused(tmp_path: Path) -> None:
    key, pub = tmp_path / "small.key", tmp_path / "small.pem"
    subprocess.run(
        [
            str(OPENSSL),
            "genpkey",
            "-algorithm",
            "RSA",
            "-pkeyopt",
            "rsa_keygen_bits:2048",
            "-out",
            str(key),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [str(OPENSSL), "pkey", "-in", str(key), "-pubout", "-out", str(pub)],
        check=True,
        capture_output=True,
    )
    with pytest.raises(tool().Refused, match="3072"):
        _seal(tmp_path, example_data(), recipient_public_key=pub)
    assert not (tmp_path / "out").exists()


@needs_openssl
def test_seal_refuses_examples_repositories_reused_folders_and_weak_cases(tmp_path: Path) -> None:
    case_file = _write(tmp_path / "cases.json", example_data())
    with pytest.raises(tool().Refused, match="example_only"):
        tool().seal(case_file, tmp_path / "a", iface())
    real = {**example_data(), "example_only": False}
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    with pytest.raises(tool().Refused, match="git working tree"):
        tool().seal(_write(repo / "cases.json", real), tmp_path / "b", iface())
    weak = {**real, "worlds": [*real["worlds"], _weak_world()]}
    outside = tmp_path / "outside"
    outside.mkdir()
    with pytest.raises(tool().Refused, match="accept-warnings"):
        tool().seal(_write(outside / "cases.json", weak), tmp_path / "c", iface())
    (tmp_path / "d").mkdir()
    (tmp_path / "d" / "left-over").write_text("x")
    with pytest.raises(tool().Refused, match="not empty"):
        tool().seal(_write(outside / "real.json", real), tmp_path / "d", iface())
    result = tool().seal(outside / "real.json", tmp_path / "e", iface())
    assert result.cases == len(real["worlds"])
    receipt = json.loads((result.outbox / "receipt.json").read_text())
    assert receipt["example_only"] is False


@needs_openssl
def test_tampering_with_an_outbox_is_detected(tmp_path: Path) -> None:
    _seal(tmp_path, example_data())
    outbox = tmp_path / "out" / "outbox"
    pristine = tmp_path / "pristine"
    shutil.copytree(outbox, pristine)

    def reset() -> None:
        shutil.rmtree(outbox)
        shutil.copytree(pristine, outbox)

    archive = outbox / "benchmark.tar.gz.enc"
    archive.write_bytes(archive.read_bytes()[:-1] + b"\x00")
    assert any("archive" in p for p in tool().verify_outbox(outbox))
    reset()
    public = json.loads((outbox / "commitments.json").read_text())
    first = sorted(public["commitments"])[0]
    public["commitments"][first] = "0" * 64
    _write(outbox / "commitments.json", public)
    assert any("root" in p for p in tool().verify_outbox(outbox))
    reset()
    (outbox / "notes.txt").write_text("hello")
    assert any("do not belong" in p for p in tool().verify_outbox(outbox))
    reset()
    receipt = json.loads((outbox / "receipt.json").read_text())
    receipt["category"] = "held_out"
    _write(outbox / "receipt.json", receipt)
    assert any("truth-bearing key" in p for p in tool().verify_outbox(outbox))
