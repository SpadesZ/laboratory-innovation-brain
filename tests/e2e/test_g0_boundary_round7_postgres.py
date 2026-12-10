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
import uuid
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
    # The `011z` gate is what refuses it (`003h`), not only the readers after it.
    assert written is None and refused is not None, (written, refused)
    assert "authorization" in str(refused) and "not support now" in str(refused), refused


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


# =============================================================================================
# After the fix (`003h`): who may be the verifier, who may write a verdict, and what the
# Owner can still do (refuse, never admit)
# =============================================================================================


def _enrol_role(g: Guarded, role: str) -> BaseException | None:
    from lab_brain.security.signature_verifier import enrol

    return _write(
        lambda: enrol(
            g.db,
            public_key=SigningKey.generate().public_key,
            db_role=role,
            reason="who may be the verifier (G0 round 7)",
            actor_id=g.actor,
        )
    )[1]


def test_v1_the_owner_a_superuser_or_the_services_cannot_be_the_verifier(guarded, roles):
    g = guarded
    ((owner,),) = g.db.execute(
        "SELECT pg_get_userbyid(relowner) FROM pg_class WHERE oid = 'signature_verdicts'::regclass"
    ).fetchall()
    refusals = {
        "the schema owner": _enrol_role(g, str(owner)),
        "the services": _enrol_role(g, roles.app),
        "a member of the owner": None,
    }
    g.db.execute(f'GRANT "{owner}" TO "{roles.owner}"')
    refusals["a member of the owner"] = _enrol_role(g, roles.owner)
    # In this suite the schema owner is also a superuser; a deployment's owner need not be. A
    # non-superuser owner of the verdicts is refused for owning them, not for being a superuser.
    plain = f"lbt_r7_own_{uuid.uuid4().hex[:8]}"
    g.db.execute(f'CREATE ROLE "{plain}" NOLOGIN NOSUPERUSER')
    try:
        g.db.execute(f'ALTER TABLE signature_verdicts OWNER TO "{plain}"')
        refusals["a non-superuser schema owner"] = _enrol_role(g, plain)
    finally:
        g.db.execute(f'ALTER TABLE signature_verdicts OWNER TO "{owner}"')
        g.db.execute(f'DROP ROLE "{plain}"')
    assert "schema owner" in str(refusals["a non-superuser schema owner"])
    print(f"V-1 enrolment refusals: { {k: str(v).splitlines()[0] for k, v in refusals.items()} }")
    for who, refused in refusals.items():
        assert isinstance(refused, psycopg.errors.InsufficientPrivilege), (who, refused)
    with roles.connect(roles.app) as app:
        refused = _write(
            lambda: __import__("lab_brain.security.signature_verifier", fromlist=["enrol"]).enrol(
                app,
                public_key=SigningKey.generate().public_key,
                db_role="lbt_nobody",
                reason="the services pick their verifier",
                actor_id=g.actor,
            )
        )[1]
    assert isinstance(refused, psycopg.errors.InsufficientPrivilege), refused
    # Not only the grants: a deployment that has not applied the revocation still refuses it, in
    # the enrolment trigger itself.
    g.db.execute(f'GRANT INSERT ON signature_verifiers TO "{roles.app}"')
    with roles.connect(roles.app) as app:
        refused = _write(
            lambda: __import__("lab_brain.security.signature_verifier", fromlist=["enrol"]).enrol(
                app,
                public_key=SigningKey.generate().public_key,
                db_role="lbt_nobody",
                reason="the services pick their verifier",
                actor_id=g.actor,
            )
        )[1]
    assert isinstance(refused, psycopg.errors.InsufficientPrivilege), refused
    assert "schema owner's decision" in str(refused), refused
    # A superuser that is not the schema owner is refused for being a superuser.
    superuser = f"lbt_r7_su_{uuid.uuid4().hex[:8]}"
    g.db.execute(f'CREATE ROLE "{superuser}" NOLOGIN SUPERUSER')
    try:
        refused = _enrol_role(g, superuser)
    finally:
        g.db.execute(f'DROP ROLE "{superuser}"')
    assert isinstance(refused, psycopg.errors.InsufficientPrivilege), refused
    assert "superuser" in str(refused), refused


def test_v1_only_the_enrolled_role_writes_a_verdict_and_nobody_edits_one(guarded, roles):
    from lab_brain.security.signature_verifier import MEASUREMENT, judge_measurement, record
    from tests.e2e.test_g0_boundary_round6_postgres import _signed_run
    from tests.signature_verifiers import enrolled_verifier

    g = guarded
    with enrolled_verifier(g.db) as verifier, roles.connect(roles.app) as app:
        run, _runner = _signed_run(g, app, "r7-writers")
        judged = judge_measurement(g.db, run)
        assert judged is not None and judged.verified
        for who, connection in (("services", app), ("owner", g.db)):
            refused = _write(
                lambda c=connection: record(c, verifier.key, MEASUREMENT, run, judged)
            )[1]
            assert isinstance(refused, psycopg.errors.InsufficientPrivilege), (who, refused)
        other = dataclasses.replace(judged, signature=SigningKey.generate().sign(b"another"))
        refused = _write(
            lambda: record(verifier.connection, verifier.key, MEASUREMENT, run, other)
        )[1]
        assert refused is not None and "another signature" in str(refused), refused
        record(verifier.connection, verifier.key, MEASUREMENT, run, judged)
        for statement in (
            "UPDATE signature_verdicts SET verdict = 'BAD_SIGNATURE'",
            "DELETE FROM signature_verdicts",
        ):
            for connection in (verifier.connection, app, g.db):
                assert isinstance(
                    _write(lambda s=statement, c=connection: c.execute(s))[1], psycopg.Error
                )
        # A verifier that is later given the means to write what it judges is refused from then on.
        g.db.execute(f'GRANT INSERT ON relation_judgments TO "{verifier.role}"')
        refused = _write(
            lambda: record(verifier.connection, verifier.key, MEASUREMENT, run, judged)
        )[1]
        assert refused is not None and "can write what it would judge" in str(refused), refused
        ((sql,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
    assert sql == "VERIFIED"


def test_v1_the_owner_recovers_by_retiring_a_verifier_never_by_admitting(guarded, roles):
    """A verifier that recorded a wrong VERIFIED is retired from before it: the verdict stops
    counting, the verifier records nothing more, and the Owner still writes no verdict."""
    from lab_brain.security.signature_verifier import MEASUREMENT, judge_measurement, record, retire
    from tests.signature_verifiers import enrolled_verifier

    g = guarded
    with enrolled_verifier(g.db) as verifier, roles.connect(roles.app) as app:
        run = _forged_measurement(g, app, "r7-retire")
        judged = judge_measurement(g.db, run)
        assert judged is not None and judged.verdict == "BAD_SIGNATURE"
        lying = dataclasses.replace(judged, verdict="VERIFIED")
        record(verifier.connection, verifier.key, MEASUREMENT, run, lying)
        ((before,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
        retire(
            g.db,
            verifier=verifier.verifier_id,
            reason="it verified a bad signature (G0 round 7)",
            actor_id=g.actor,
            effective_at=dt.datetime.now(dt.UTC) - dt.timedelta(minutes=5),
        )
        ((after,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
        refused = _write(
            lambda: record(verifier.connection, verifier.key, MEASUREMENT, run, lying)
        )[1]
    print(
        f"V-1 retirement: before {before}, after {after}; a retired verifier's verdict: {refused!r}"
    )
    assert (before, after) == ("VERIFIED", "PENDING_VERIFICATION")
    assert isinstance(refused, psycopg.errors.InsufficientPrivilege), refused


def test_v1_a_verdict_the_superuser_forces_in_is_found_and_refused_by_the_audit(guarded, roles):
    """The residual trust, made explicit: the superuser can step past every trigger and write a
    VERIFIED the readers count. It cannot sign it as the verifier, so the audit finds it, and the
    verifier's refusal ends the count."""
    from lab_brain.security.signature_verifier import audit
    from tests.signature_verifiers import shared_verifier

    g = guarded
    verifier = shared_verifier(g.db)
    with roles.connect(roles.app) as app:
        run = _forged_measurement(g, app, "r7-forced")
    with g.db.transaction():
        g.db.execute("SET LOCAL session_replication_role = replica")
        g.db.execute(
            "INSERT INTO signature_verdicts (subject_kind, subject_id, verdict, detail,"
            " signer_key_id, signature, statement_sha256, trust_anchor, verifier_id, judged_at,"
            " verifier_signature, recorded_at, recorded_by)"
            " SELECT 'MEASUREMENT', s.run_id, 'VERIFIED', 'forced in', s.key_id, s.signature,"
            "        repeat('0', 64), 'by hand', %s, now(), %s, now(), %s"
            "   FROM measurement_signatures s WHERE s.run_id = %s",
            (verifier.verifier_id, SigningKey.generate().sign(b"x"), verifier.role, run),
        )
    ((forced,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
    findings = audit(verifier.connection, trust=g.keys.trust, key=verifier.key)
    ((after,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
    print(f"V-1 forced verdict: SQL {forced}; audit {[f.problem for f in findings]}; then {after}")
    assert forced == "VERIFIED"
    assert [f.subject_id for f in findings] == [run]
    assert "own signature does not verify" in findings[0].problem
    assert after == "BAD_SIGNATURE"


def test_v2_the_verifier_process_judges_what_is_committed_without_being_called(guarded, roles):
    """`serve`: the database notifies the verifier on every signed record; nobody calls it."""
    import threading
    import time

    from lab_brain.security.signature_verifier import serve
    from tests.e2e.test_g0_boundary_round6_postgres import _signed_run
    from tests.signature_verifiers import enrolled_verifier

    g = guarded
    with enrolled_verifier(g.db) as verifier:
        stop = threading.Event()
        lines: list[str] = []
        worker = threading.Thread(
            target=serve,
            args=(verifier.connection, verifier.key),
            kwargs={
                "trust": g.keys.trust,
                "poll_seconds": 60.0,
                "stop": stop.is_set,
                "report": lines.append,
            },
            daemon=True,
        )
        worker.start()
        time.sleep(0.5)
        with roles.connect(roles.app) as app:
            run, _runner = _signed_run(g, app, "r7-served")
        deadline = time.monotonic() + 20
        status = None
        while time.monotonic() < deadline:
            ((status,),) = g.db.execute("SELECT measurement_run_status(%s)", (run,)).fetchall()
            if status == "VERIFIED":
                break
            time.sleep(0.2)
        stop.set()
        g.db.execute("SELECT pg_notify('lab_brain_signature_verifier', 'AUDIT:stop')")
        worker.join(timeout=10)
    print(f"V-2 served: {status}; the verifier reported {lines}")
    assert status == "VERIFIED"
    assert any(run in line for line in lines), lines


def test_t1s_an_audit_ends_the_count_of_an_authorization_whose_authority_is_no_longer_pinned(
    guarded, roles
):
    """A verdict that no longer re-derives -- the deployment stopped pinning the authority that
    enrolled the signer -- is refused by the audit, and every reader stops counting it."""
    from lab_brain.security.reviewer_identity import ReviewerTrust
    from lab_brain.security.signature_verifier import audit
    from tests.e2e.test_g0_forged_authorization_read_path_postgres import _support_as
    from tests.signature_verifiers import shared_verifier, verify_all

    g = guarded
    authorization = g.authorize("r7-unpinned")
    observation, evidence = g.measured("r7-unpinned", authorization=authorization)
    with roles.connect(roles.app) as app:
        relation = _support_as(app, g, observation, evidence)
    verify_all(g.db, g.keys.trust)
    assert relation in _sql_support(g, g.hypothesis)
    verifier = shared_verifier(g.db)
    findings = audit(verifier.connection, trust=ReviewerTrust(), key=verifier.key)
    assert authorization in {f.subject_id for f in findings}
    assert relation not in _sql_support(g, g.hypothesis)
    ((status,),) = g.db.execute(
        "SELECT verification_authorization_status(%s)", (authorization,)
    ).fetchall()
    assert status == "REFUSED"


def test_t1s_a_promotion_stops_counting_when_its_authorization_stops_counting(guarded, roles):
    """A promotion written while its post-screening support counted (the authorization VERIFIED)
    is refused whole by SQL and Python alike once the authorization no longer counts -- here
    because the audit, under a deployment that no longer pins the authority, refused it."""
    from lab_brain.security.reviewer_identity import ReviewerTrust
    from lab_brain.security.signature_verifier import audit
    from tests.e2e.test_g0_forged_authorization_read_path_postgres import _support_as
    from tests.signature_verifiers import shared_verifier, verify_all

    g = guarded
    policy = _owner_registers(g, SUPPORT_ONLY)
    authorization = g.authorize("r7-history")
    observation, evidence = g.measured("r7-history", authorization=authorization)
    verify_all(g.db, g.keys.trust)
    with roles.connect(roles.app) as app:
        _support_as(app, g, observation, evidence)
        written, refused = _write(
            lambda: _attempt(_services_episode(app, g), g, g.hypothesis, policy)
        )
    assert refused is None and written.event is not None, refused
    assert _read(_honest(g), g.hypothesis) == "SUPPORTED"
    ((before,),) = g.db.execute("SELECT cwg_state(%s, %s)", (PROJECT, g.hypothesis)).fetchall()
    verifier = shared_verifier(g.db)
    audit(verifier.connection, trust=ReviewerTrust(), key=verifier.key)
    python = _read(_honest(g), g.hypothesis)
    ((after,),) = g.db.execute("SELECT cwg_state(%s, %s)", (PROJECT, g.hypothesis)).fetchall()
    print(f"T-1s history: cwg_state {before} -> {after}; projection -> {python}")
    assert before == "SUPPORTED"
    assert python == "REFUSED:SUPPORT_UNVERIFIED"
    assert after is None


def test_v2_the_deployments_verifier_role_is_accepted_and_the_services_lose_the_verdicts(
    guarded, roles
):
    """`db-roles --verifier-role` (REQUIRES OWNER APPROVAL): the role it grants is one `003h`
    accepts as the verifier -- it reads and records verdicts, nothing else -- and the services'
    role holds no write on the verifier's tables."""
    import secrets

    from psycopg.conninfo import conninfo_to_dict, make_conninfo

    from lab_brain.interfaces.deployment import grant_database_roles
    from lab_brain.security.signature_verifier import enrol, run_once
    from tests.integration.test_g0_spend_admin_postgres import _drop, _service_roles
    from tests.postgres_fixtures import database_url

    g = guarded
    role, password = f"lbt_r7_ver_{secrets.token_hex(4)}", secrets.token_hex(24)
    key = SigningKey.generate()
    try:
        _service_roles().ensure_verifier_role(g.db, password, role=role)
        grant_database_roles(g.db, app_role=roles.app, reader_role=roles.reader, verifier_role=role)
        ((writes,),) = g.db.execute(
            "SELECT bool_or(has_table_privilege(%s, t, 'INSERT, UPDATE, DELETE, TRUNCATE'))"
            " FROM unnest(ARRAY['signature_verdicts', 'signature_verifiers',"
            " 'signature_verifier_retirements']) t",
            (roles.app,),
        ).fetchall()
        assert writes is False
        enrol(
            g.db,
            public_key=key.public_key,
            db_role=role,
            reason="the deployment's verifier role (G0 round 7)",
            actor_id=g.actor,
        )
        with roles.connect(roles.app) as app:
            from tests.e2e.test_g0_boundary_round6_postgres import _signed_run

            run, _runner = _signed_run(g, app, "r7-deployed")
        dsn = make_conninfo(
            **{**conninfo_to_dict(database_url()), "user": role, "password": password}
        )
        with psycopg.connect(dsn, autocommit=True) as verifier:
            judged = run_once(verifier, key, trust=g.keys.trust)
        assert ("MEASUREMENT", run, "VERIFIED") in judged
    finally:
        _drop(g.db, role)
