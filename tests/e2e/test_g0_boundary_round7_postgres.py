"""G0 trust boundaries, round 7: signatures SQL cannot check, and who judges them.

Round 6 left these (docs/audit/g0-boundary-round6-2026-11-24/REPORT.md):

T-1s   SQL cannot verify an Ed25519 signature, so the SQL readers count what Python refuses:
  (a)  a SUPPORTS resting on a forged verification authorization (`011w`) is support in
       `cwg_evidence` (the round-6 strict xfail, kept in its own file);
  (b)  a reviewer answer (`012p` grant) with a junk signature under a real enrolment is a REVIEW
       warrant in `cwg_evidence`, while the Python resolver counts it as no answer;
  (c)  a promotion that counted a support on a forged authorization reads SUPPORTED in
       `cwg_state` (and the `011z` gate accepts its snapshot), while the projection refuses the
       history.
V-1    the Owner can hand-write a VERIFIED verdict for a measurement whose signature does not
       verify; SQL counts it (Python refuses it).
V-2    a signed measurement counts only after the Owner runs the verifier by hand: no verifier
       other than the Owner can record a verdict.
E-2    the evaluation collector does not report why a support does not count (measurement
       provenance, quarantined evidence).

Every attack is made through the deployment's least-privilege services' role where the services
write, and as the schema owner where only the owner can. Engineering evidence only. G0 is NOT
PASSED.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
from typing import Any

import psycopg
import pytest

from lab_brain.security.reviewer_identity import SigningKey
from tests.e2e.test_g0_boundary_round4_postgres import _attempt, _services_episode, _write
from tests.e2e.test_g0_boundary_round6_postgres import _sql_support
from tests.e2e.test_g0_screening_independence_postgres import Guarded
from tests.e2e.test_g0_screening_independence_postgres import guarded as guarded
from tests.e2e.test_g0_screening_independence_postgres import standin as standin
from tests.e2e.test_g0_trust_boundaries_postgres import (
    SUPPORT_ONLY,
    _honest,
    _owner_registers,
    _read,
)
from tests.e2e.test_research_episode_postgres import PROJECT
from tests.integration import test_g0_spend_admin_postgres as _roles

pytestmark = pytest.mark.postgres

su = _roles.su
roles = _roles.roles


# =============================================================================================
# T-1s (b): a reviewer answer whose signature does not verify
# =============================================================================================


@pytest.mark.xfail(strict=True, reason="T-1s (b) reproduction, before the fix")
def test_t1s_b_the_sql_confirmation_rule_does_not_count_an_answer_python_refuses(db):
    from lab_brain.core.repositories.warrants import SqlDiagnosticWarrantStore
    from lab_brain.security.reviewer_identity import grant_authenticator
    from tests.debate_fixtures import PROJECT as WARRANT_PROJECT
    from tests.e2e.test_causal_warrant_v1_1_adversarial_postgres import _novel, _write_answer
    from tests.reviewer_keys import TRUST, key_for

    _novel(db)
    store = SqlDiagnosticWarrantStore(db)
    (review,) = store.outstanding(WARRANT_PROJECT)
    _write_answer(db, review, grant_id="dwg:r7-junk", signature=key_for("act:junk").sign(b"x"))
    grant = store.grant(WARRANT_PROJECT, "dwg:r7-junk")
    assert grant is not None
    python = grant_authenticator(store, TRUST)(grant)
    ((hypothesis,),) = db.execute(
        "SELECT to_entity_id FROM relation_judgments WHERE relation_id = %s",
        (review.subject_id,),
    ).fetchall()
    sql = db.execute(
        "SELECT warrant, ref FROM cwg_evidence(%s, %s) WHERE relation_id = %s",
        (WARRANT_PROJECT, hypothesis, review.subject_id),
    ).fetchall()
    print(f"T-1s (b) junk answer: Python -> {python!r}; cwg_evidence -> {sql}")
    assert python is not None, "Python counts the junk answer as no answer"
    assert all(ref != "dwg:r7-junk" for _warrant, ref in sql), sql


# =============================================================================================
# T-1s (c): a promotion counted on a forged authorization
# =============================================================================================


def _forged_support(app: Any, g: Guarded, name: str) -> str:
    from tests.e2e.test_g0_forged_authorization_read_path_postgres import _forge, _support_as

    authorization = _forge(app, g, name, SigningKey.generate().sign(b"never signed"))
    observation, evidence = g.measured(name, authorization=authorization)
    return _support_as(app, g, observation, evidence)


def _promoted_on_a_forged_authorization(g: Guarded, roles: Any) -> tuple[str, Any]:
    policy = _owner_registers(g, SUPPORT_ONLY)
    with roles.connect(roles.app) as app:
        relation = _forged_support(app, g, "r7-forged-promotion")
        written, refused = _write(
            lambda: _attempt(_services_episode(app, g), g, g.hypothesis, policy)
        )
    return relation, (written, refused)


@pytest.mark.xfail(strict=True, reason="T-1s (c) reproduction, before the fix")
def test_t1s_c_the_sql_state_is_not_supported_on_a_forged_authorization(guarded, roles):
    g = guarded
    relation, (written, refused) = _promoted_on_a_forged_authorization(g, roles)
    python = _read(_honest(g), g.hypothesis)
    ((sql,),) = g.db.execute("SELECT cwg_state(%s, %s)", (PROJECT, g.hypothesis)).fetchall()
    print(
        f"T-1s (c) promotion on forged {relation}: written={written is not None}"
        f" refused={refused!r}; projection -> {python}; cwg_state -> {sql}"
    )
    assert python != "SUPPORTED"
    assert sql != "SUPPORTED"


# =============================================================================================
# V-1: a verdict the Owner writes by hand
# =============================================================================================


def _forged_measurement(g: Guarded, app: Any, name: str) -> str:
    """A run of the enrolled probe station whose relayed signature does not verify (signed over
    another run id): what a verifier must refuse."""
    from lab_brain.domains.silicon_photonics import vertical as sp
    from tests.e2e.test_g0_measurement_provenance_postgres import _enrol, _export, _measure, _runner

    runner = _runner()
    _enrol(g, runner)

    def forged(job: str, run: str, nonce: str) -> Any:
        def sign(run_id: str) -> Any:
            return runner.sign(
                job_id=job,
                run_id=run_id,
                nonce=nonce,
                capability_id=sp.CAP_FOURPOINT_PROBE,
                outputs=(_export(name),),
                measured_at=dt.datetime.now(dt.UTC),
            )

        return dataclasses.replace(sign(run), signature=sign(f"{run}-other").signature)

    _job, run, _relation = _measure(g, app, name, sign=forged)
    return str(run)


@pytest.mark.xfail(strict=True, reason="V-1 reproduction, before the fix")
def test_v1_sql_does_not_count_a_verdict_the_owner_writes_by_hand(guarded, roles):
    """Whatever table holds the verdicts, the Owner's own hand-written VERIFIED for a signature
    that does not verify is not counted by SQL."""
    from lab_brain.security.measurement_provenance import VERIFIER

    g = guarded
    with roles.connect(roles.app) as app:
        run = _forged_measurement(g, app, "r7-by-hand")
    attempts = {
        "measurement_verifications": lambda: g.db.execute(
            "INSERT INTO measurement_verifications (run_id, verdict, key_id, signature, detail,"
            " verifier, actor_id, verified_at, recorded_by)"
            " VALUES (%s, 'VERIFIED', '', '', 'written by hand', %s, %s, now(), '')",
            (run, VERIFIER, g.actor),
        ),
        "signature_verdicts": lambda: g.db.execute(
            "INSERT INTO signature_verdicts (subject_kind, subject_id, verdict, detail,"
            " signer_key_id, signature, statement_sha256, trust_anchor, verifier_id, judged_at,"
            " verifier_signature)"
            " SELECT 'MEASUREMENT', s.run_id, 'VERIFIED', 'written by hand', s.key_id,"
            "        s.signature, repeat('0', 64), 'by hand', v.verifier_id, now(),"
            "        repeat('A', 86) || '=='"
            "   FROM measurement_signatures s CROSS JOIN signature_verifiers v"
            "  WHERE s.run_id = %s",
            (run,),
        ),
    }
    outcomes = {}
    for table, attempt in attempts.items():
        try:
            attempt()
            outcomes[table] = "written"
        except psycopg.Error as refused:
            outcomes[table] = type(refused).__name__
    ((sql,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
    print(f"V-1 owner's hand-written verdicts: {outcomes}; SQL status -> {sql}")
    assert sql != "VERIFIED"


# =============================================================================================
# V-2: a signed measurement counts only after the Owner acts
# =============================================================================================


@pytest.mark.xfail(strict=True, reason="V-2 reproduction, before the fix")
def test_v2_a_signed_measurement_counts_without_any_owner_step(guarded, roles):
    """The Owner enrols a verifier once; after that a relayed signature is judged by the verifier
    -- a role that is neither the Owner nor the services -- and counts, with no Owner step."""
    from lab_brain.security.measurement_provenance import MeasurementProvenance
    from lab_brain.security.signature_verifier import run_once
    from tests.e2e.test_g0_boundary_round6_postgres import _signed_run
    from tests.signature_verifiers import enrolled_verifier

    g = guarded
    with enrolled_verifier(g.db) as verifier:
        with roles.connect(roles.app) as app:
            run, _runner = _signed_run(g, app, "r7-automated")
        run_once(verifier.connection, verifier.key, trust=g.keys.trust)
        ((sql,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
    python = MeasurementProvenance(g.db).run(run).status.value
    print(f"V-2 automated verifier: SQL {sql}, Python {python}")
    assert (sql, python) == ("VERIFIED", "VERIFIED")


# =============================================================================================
# E-2: the evaluation collector says why a support does not count
# =============================================================================================


@pytest.mark.xfail(strict=True, reason="E-2 reproduction, before the fix")
def test_e2_the_collector_reports_a_support_refused_on_measurement_provenance(guarded, roles):
    from lab_brain.evaluation.collect import support_provenance
    from tests.e2e.test_g0_boundary_round6_postgres import _owner_enrols_for
    from tests.e2e.test_g0_trust_boundaries_postgres import _stored_support, _unscreened

    g = guarded
    hypothesis = _unscreened(g)
    with roles.connect(roles.app) as app:
        relation = _stored_support(app, g, hypothesis)
    _owner_enrols_for(g, relation.supporting_attestation_ids[0])
    assert relation.relation_id not in _sql_support(g, hypothesis)
    (fact,) = (
        f
        for f in support_provenance(g.db, hypothesis, trust=g.keys.trust)
        if f["relation_id"] == relation.relation_id
    )
    print(f"E-2 collector facts for a support no reader counts: {fact}")
    assert fact.get("not_counted") is not None, fact
    assert "measurement provenance" in str(fact["not_counted"])
