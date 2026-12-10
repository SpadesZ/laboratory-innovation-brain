"""G0 round 7 (`003h`): SQL, Python and an independent oracle count the same signed records.

Round 6 held SQL == Python == oracle for measurements (`test_g0_measurement_provenance_
differential_postgres`). This file does the same for the two kinds of signed record only Python
could verify before `003h` -- a verification authorization (`011w`) behind a post-screening
SUPPORTS, and a reviewer's answer (`012p`) -- by enumerating every combination of:

    signature  valid (the person's enrolled key, over this record) | forged (another key)
    verdict    none | the honest verifier's | a LYING verifier's VERIFIED | VERIFIED by a verifier
               the Owner then retired from before it
    phase      before the audit | after the audit (an enrolled verifier's `audit(..., key=...)`)

and asserting, for each, that the SQL reader (`cwg_evidence` / `cwg_counted_grant`), the SQL
status (`verification_authorization_status` / `warrant_answer_status`), the Python reader
(`SqlRelationStore.admitted_for_subject` with the product's verifier / `grant_authenticator`)
and the oracle -- written here from the rule, not from either implementation -- agree. The one
case where they do not is stated and asserted as such: a lying verifier's VERIFIED on a forged
signature is counted by SQL and refused by Python until the audit; after it, by neither.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
from typing import Any

import pytest

from lab_brain.core.models import RelationType
from lab_brain.security import signature_verifier as sv
from lab_brain.security.reviewer_identity import SigningKey
from tests.e2e.test_g0_screening_independence_postgres import guarded as guarded
from tests.e2e.test_g0_screening_independence_postgres import standin as standin
from tests.e2e.test_g0_security_assurance_postgres import _product_relations
from tests.e2e.test_research_episode_postgres import PROJECT
from tests.integration import test_g0_spend_admin_postgres as _roles
from tests.signature_verifiers import enrolled_verifier, shared_verifier

pytestmark = pytest.mark.postgres

su = _roles.su
roles = _roles.roles

SIGNATURES = ("valid", "forged")
VERDICTS = ("none", "honest", "lying", "retired")
PHASES = ("before_audit", "after_audit")


def oracle(signature: str, verdict: str, phase: str, reader: str) -> bool:
    """The rule, independently: a signed record counts iff an unretired verifier said VERIFIED
    and no unretired verifier refused it; Python additionally verifies the signature itself. An
    audit refuses every VERIFIED whose signature does not verify."""
    if verdict in ("none", "retired"):
        return False
    if verdict == "honest":
        return signature == "valid"
    # lying: VERIFIED whatever the signature
    if signature == "valid":
        return True
    return reader == "sql" and phase == "before_audit"


def _record(g: Any, verifier: Any, kind: str, subject: str, verdict: str) -> None:
    judged = sv.judge(verifier.connection, kind, subject, g.keys.trust)
    assert judged is not None
    if verdict == "lying":
        judged = dataclasses.replace(judged, verdict="VERIFIED", detail="a lying verifier")
    sv.record(verifier.connection, verifier.key, kind, subject, judged)


# -- verification authorizations --------------------------------------------------------------


def test_authorizations_sql_python_and_an_oracle_agree(guarded, roles):
    from tests.e2e.test_g0_forged_authorization_read_path_postgres import _forge, _support_as

    g = guarded
    shared = shared_verifier(g.db)
    cases: dict[tuple[str, str], tuple[str, str]] = {}
    with enrolled_verifier(g.db) as retiring, roles.connect(roles.app) as app:
        for n, (signature, verdict) in enumerate((s, v) for s in SIGNATURES for v in VERDICTS):
            name = f"vd-auth-{n}"
            if signature == "valid":
                authorization = g.authorize(name)
            else:
                authorization = _forge(app, g, name, SigningKey.generate().sign(b"not this"))
            observation, evidence = g.measured(name, authorization=authorization)
            relation = _support_as(app, g, observation, evidence)
            if verdict in ("honest", "lying"):
                _record(g, shared, sv.AUTHORIZATION, authorization, verdict)
            elif verdict == "retired":
                _record(g, retiring, sv.AUTHORIZATION, authorization, "honest")
            cases[(signature, verdict)] = (authorization, relation)
        sv.retire(
            g.db,
            verifier=retiring.verifier_id,
            reason="its host was compromised (differential)",
            actor_id=g.actor,
            effective_at=dt.datetime.now(dt.UTC) - dt.timedelta(hours=1),
        )
        seen = set()
        for phase in PHASES:
            if phase == "after_audit":
                findings = sv.audit(shared.connection, trust=g.keys.trust, key=shared.key)
                assert {f.subject_id for f in findings} == {cases[("forged", "lying")][0]}
            python = {
                r.relation_id
                for r in _product_relations(g).admitted_for_subject(PROJECT, g.hypothesis)
                if r.relation_type is RelationType.SUPPORTS
            }
            listed = {
                str(r[0])
                for r in g.db.execute(
                    "SELECT relation_id FROM cwg_evidence(%s, %s) WHERE relation_type = 'SUPPORTS'",
                    (PROJECT, g.hypothesis),
                ).fetchall()
            }
            for (signature, verdict), (authorization, relation) in sorted(cases.items()):
                ((status,),) = g.db.execute(
                    "SELECT verification_authorization_status(%s)", (authorization,)
                ).fetchall()
                got = {
                    "sql_status": status == "VERIFIED",
                    "sql_reader": relation in listed,
                    "python": relation in python,
                }
                expected = {
                    "sql_status": oracle(signature, verdict, phase, "sql"),
                    "sql_reader": oracle(signature, verdict, phase, "sql"),
                    "python": oracle(signature, verdict, phase, "python"),
                }
                print(f"{phase} {signature}/{verdict}: status={status} got={got}")
                assert got == expected, (phase, signature, verdict, status)
                seen.add((phase, got["python"], got["sql_reader"]))
    # The enumeration reaches both outcomes in both phases, and the one stated divergence.
    assert ("before_audit", True, True) in seen
    assert ("after_audit", True, True) in seen
    assert ("before_audit", False, False) in seen
    assert ("before_audit", False, True) in seen  # lying verifier, forged signature
    assert ("after_audit", False, True) not in seen


# -- reviewer answers ---------------------------------------------------------------------------


@pytest.mark.parametrize("answer_signature", SIGNATURES)
def test_answers_sql_python_and_an_oracle_agree(db, answer_signature):
    """One run per signature: the fixture's episode has four relations to ask about."""
    from lab_brain.core.models.review_resolution import ReviewOutcome
    from lab_brain.core.repositories.evidence import SqlRelationStore
    from lab_brain.core.repositories.warrants import SqlDiagnosticWarrantStore
    from lab_brain.security.reviewer_identity import ReviewerTrust, grant_authenticator
    from tests.debate_fixtures import PROJECT as WP
    from tests.e2e.test_causal_warrant_counterexample_postgres import SIGNER, T0
    from tests.e2e.test_causal_warrant_v1_1_adversarial_postgres import _novel, _write_answer
    from tests.reviewer_keys import TRUST, key_for

    @dataclasses.dataclass
    class _G:
        keys: Any
        actor: str

    g = _G(keys=type("K", (), {"trust": TRUST})(), actor="act:pi")
    run = _novel(db)
    store = SqlDiagnosticWarrantStore(db)
    (first,) = store.outstanding(WP)
    relations = [first.subject_id] + [
        r.relation_id
        for h in run.certificates_by_mechanism.values()
        for r in SqlRelationStore(db).admitted_for_subject(WP, h)
        if r.relation_type.value in ("SUPPORTS", "CONTRADICTS")
        and r.relation_id != first.subject_id
    ]
    combos = [(answer_signature, v) for v in VERDICTS]
    assert len(relations) >= len(combos), f"only {len(relations)} relations to answer on"
    shared = shared_verifier(db)
    cases: dict[tuple[str, str], tuple[str, str]] = {}
    with enrolled_verifier(db) as retiring:
        for n, ((signature, verdict), relation) in enumerate(zip(combos, relations, strict=False)):
            if relation != first.subject_id:
                db.execute(
                    "SELECT diagnostic_warrant_review_enqueue(%s, %s, %s, 'NORMAL', 'x',"
                    " 'trc:x', %s, %s, 15)",
                    (f"rvw:vd-{n}", WP, relation, run.request.episode_id, T0),
                )
            (review,) = (r for r in store.outstanding(WP) if r.subject_id == relation)
            grant = f"dwg:vd-{n}"
            if signature == "valid":
                store.resolve(
                    resolution_id=f"res:vd-{n}",
                    grant_id=grant,
                    review_id=review.review_id,
                    project_id=WP,
                    outcome=ReviewOutcome.APPROVED,
                    signer=SIGNER,
                    rationale="approved (differential)",
                    considered_rival_ids=(),
                    resolved_at=T0,
                )
            else:
                _write_answer(
                    db,
                    review,
                    grant_id=grant,
                    signature=key_for("act:junk").sign(b"x"),
                    identifies=None,
                )
            if verdict in ("honest", "lying"):
                _record(g, shared, sv.ANSWER, grant, verdict)
            elif verdict == "retired":
                _record(g, retiring, sv.ANSWER, grant, "honest")
            cases[(signature, verdict)] = (grant, relation)
        sv.retire(
            db,
            verifier=retiring.verifier_id,
            reason="its host was compromised (differential)",
            actor_id="act:pi",
            effective_at=dt.datetime.now(dt.UTC) - dt.timedelta(hours=1),
        )
        authenticate = grant_authenticator(store, TRUST)
        assert ReviewerTrust is not None
        for phase in PHASES:
            if phase == "after_audit":
                findings = sv.audit(shared.connection, trust=TRUST, key=shared.key)
                lying = cases[(answer_signature, "lying")][0]
                assert {f.subject_id for f in findings} == (
                    {lying} if answer_signature == "forged" else set()
                )
            for (signature, verdict), (grant, relation) in sorted(cases.items()):
                ((status, counted),) = db.execute(
                    "SELECT warrant_answer_status(%s),"
                    " (SELECT (cwg_counted_grant(r)).grant_id FROM relation_judgments r"
                    "   WHERE r.relation_id = %s)",
                    (grant, relation),
                ).fetchall()
                stored = store.grant(WP, grant)
                assert stored is not None
                got = {
                    "sql_status": status == "VERIFIED",
                    "sql_reader": counted == grant,
                    "python": authenticate(stored) is None,
                }
                expected = {
                    "sql_status": oracle(signature, verdict, phase, "sql"),
                    "sql_reader": oracle(signature, verdict, phase, "sql"),
                    "python": oracle(signature, verdict, phase, "python"),
                }
                print(f"{phase} {signature}/{verdict}: status={status} got={got}")
                assert got == expected, (phase, signature, verdict, status)
