"""The automated signature verifier (G0 round 7, `003h`): the one judge of every signed record.

THE PROBLEM. PostgreSQL cannot verify an Ed25519 signature, and three kinds of signed record decide
what counts: a runner's measurement signature (`003f`), a person's verification authorization
(`011w`) and a reviewer's answer (`012p`). Round 6 had the Owner judge measurements by hand and
left the other two to Python alone, so the SQL readers counted what Python refused (T-1s) and a
signed measurement waited for the Owner (V-2); the Owner could also hand-write a VERIFIED verdict
for a bad signature that SQL counted (V-1).

THE DESIGN. This process -- its own Ed25519 key and its own least-privilege database role, enrolled
ONCE by the Owner (`enrol`, `lab-brain admin enrol-verifier`) -- judges each signed record with the
same Python verification every reader applies and records its verdict in `signature_verdicts`,
which only its enrolled role can write (the Owner's role and the services' role are refused by the
database). Every SQL reader counts a signed record only on that VERIFIED (`signature_verdict()`),
and every Python reader requires the same verdict on top of its own verification. It runs by
itself: `serve` LISTENs on `lab_brain_signature_verifier`, which `003h`'s triggers notify on every
signed record and every revocation, and judges what is pending.

SELF-VERIFYING VERDICTS. A verdict carries the digest of the exact bytes the judged signature
covers, the trust anchor it was judged under, and this verifier's own signature over all of it
(`verdict_statement`). `audit` re-checks every verdict outside the database's trust: the verifier's
signature under its public key (pinned by the caller, or the enrolled one) and the judgement
itself, re-derived now. A VERIFIED that no longer re-derives -- a key revoked with effect before it
signed, an authority no longer pinned, a hand-inserted row -- is reported, and when the auditor is
an enrolled verifier it appends a refusal, which outranks every VERIFIED in `signature_verdict()`:
every reader then stops counting the record. The Owner's recovery is to refuse (retire a verifier,
enrol another), never to admit.

WHAT REMAINS TRUSTED. The database superuser can write any row and impersonate any role; the audit
detects it (no valid verifier signature, or a judgement that does not re-derive), it cannot
prevent it. A verifier holding both its key and its role credential can record a wrong VERIFIED,
counted until an audit refuses it. The pinned review authorities and the enrolled measurement keys
are the anchors, as before. The database clock dates every verdict.
"""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from lab_brain.core.canonical_json import canonical_bytes
from lab_brain.security.reviewer_identity import ReviewerTrust, SigningKey

#: Domain separation: a verdict signature is never a valid measurement, answer or authorization.
STATEMENT_KIND = "lab-brain/signature-verdict"
STATEMENT_VERSION = 1
#: The channel `003h`'s triggers notify.
CHANNEL = "lab_brain_signature_verifier"

MEASUREMENT = "MEASUREMENT"
AUTHORIZATION = "VERIFICATION_AUTHORIZATION"
ANSWER = "WARRANT_ANSWER"
KINDS = (MEASUREMENT, AUTHORIZATION, ANSWER)
VERIFIED = "VERIFIED"


def verifier_id(public_key: str) -> str:
    """The verifier's id: `sv:` and the first 32 hex digits of the SHA-256 of its public key."""
    return "sv:" + hashlib.sha256(base64.b64decode(public_key, validate=True)).hexdigest()[:32]


@dataclass(frozen=True)
class Judgement:
    """A verifier's judgement of one signed record, and exactly what it judged."""

    verdict: str
    detail: str
    signer_key_id: str
    signature: str
    statement_sha256: str
    trust_anchor: str

    @property
    def verified(self) -> bool:
        return self.verdict == VERIFIED


def _instant(value: dt.datetime) -> str:
    return value.astimezone(dt.UTC).isoformat(timespec="microseconds")


def verdict_statement(
    *, kind: str, subject_id: str, judgement: Judgement, verifier: str, judged_at: dt.datetime
) -> bytes:
    """The exact bytes a verifier signs for a verdict: canonical JSON, versioned, its own kind."""
    return canonical_bytes(
        {
            "kind": STATEMENT_KIND,
            "version": STATEMENT_VERSION,
            "subject_kind": kind,
            "subject_id": subject_id,
            "verdict": judgement.verdict,
            "signer_key_id": judgement.signer_key_id,
            "signature": judgement.signature,
            "statement_sha256": judgement.statement_sha256,
            "trust_anchor": judgement.trust_anchor,
            "verifier_id": verifier,
            "judged_at": _instant(judged_at),
        }
    )


def _digest(statement: bytes) -> str:
    return hashlib.sha256(statement).hexdigest()


def _verify(public_key: str, signature: str, message: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key, validate=True)).verify(
            base64.b64decode(signature, validate=True), message
        )
    except (InvalidSignature, ValueError):
        return False
    return True


# -- judging one record ----------------------------------------------------------------------------


def judge_measurement(connection: Any, run_id: str) -> Judgement | None:
    """A relayed measurement signature, judged as `MeasurementProvenance` judges it (its own
    verification, before any verdict exists). None if the run carries no signature."""
    from lab_brain.security.measurement_provenance import (
        MeasurementProvenance,
        stored_statement,
    )

    stored = stored_statement(connection, run_id)
    if stored is None:
        return None
    statement, key_id, signature = stored
    judged = MeasurementProvenance(connection, strict=False).run(run_id, own_only=True)
    return Judgement(
        verdict=judged.status.value,
        detail=judged.detail,
        signer_key_id=key_id,
        signature=signature,
        statement_sha256=_digest(statement),
        trust_anchor=f"measurement-key:{key_id}",
    )


def judge_authorization(
    connection: Any, authorization_id: str, trust: ReviewerTrust
) -> Judgement | None:
    """A verification authorization, judged as `prospective.authorization_problem` judges it under
    the pinned review authorities. None if it is unsigned (it licenses nothing anyway)."""
    from lab_brain.verification.prospective import (
        SqlVerificationAuthorizations,
        _enrolment_of,
        authorization_problem,
    )

    found = SqlVerificationAuthorizations(connection).get(authorization_id)
    if found is None or found.signature is None or found.signed_at is None:
        return None
    enrolment = (
        None
        if found.enrolment_id is None
        else _enrolment_of(connection, found.project_id, found.enrolment_id)
    )
    problem = authorization_problem(connection, found, trust)
    return Judgement(
        verdict=VERIFIED if problem is None else "REFUSED",
        detail=problem or f"authorization {authorization_id} signed by {found.actor_id}",
        signer_key_id="" if enrolment is None else enrolment.key_id,
        signature=found.signature,
        statement_sha256=_digest(found.statement()),
        trust_anchor=(
            "no enrolment" if enrolment is None else f"authority:{enrolment.authority_key_id}"
        ),
    )


def judge_answer(connection: Any, grant_id: str, trust: ReviewerTrust) -> Judgement | None:
    """A reviewer's answer, judged as `ReviewerTrust.verify_grant` judges it. None if unsigned."""
    from lab_brain.core.repositories.warrants import SqlDiagnosticWarrantStore
    from lab_brain.security.reviewer_identity import IdentityUnverified

    row = connection.execute(
        "SELECT project_id FROM diagnostic_warrant_grants WHERE grant_id = %s", (grant_id,)
    ).fetchone()
    if row is None:
        return None
    store = SqlDiagnosticWarrantStore(connection)
    grant = store.grant(str(row[0]), grant_id)
    if grant is None or grant.signature is None or grant.enrolment_id is None:
        return None
    enrolment = store.enrolment(grant.project_id, grant.enrolment_id)
    revocations = (
        () if enrolment is None else store.revocations(grant.project_id, grant.enrolment_id)
    )
    try:
        trust.verify_grant(grant, enrolment, revocations)
        problem = None
    except IdentityUnverified as refused:
        problem = str(refused)
    return Judgement(
        verdict=VERIFIED if problem is None else "REFUSED",
        detail=problem or f"answer {grant_id} signed by {grant.granted_by_actor_id}",
        signer_key_id="" if enrolment is None else enrolment.key_id,
        signature=grant.signature,
        statement_sha256=_digest(grant.statement()),
        trust_anchor=(
            "no enrolment" if enrolment is None else f"authority:{enrolment.authority_key_id}"
        ),
    )


def judge(connection: Any, kind: str, subject_id: str, trust: ReviewerTrust) -> Judgement | None:
    if kind == MEASUREMENT:
        return judge_measurement(connection, subject_id)
    if kind == AUTHORIZATION:
        return judge_authorization(connection, subject_id, trust)
    if kind == ANSWER:
        return judge_answer(connection, subject_id, trust)
    raise ValueError(f"no signed record of kind {kind}")


# -- the Owner's one step -----------------------------------------------------------------------


def enrol(connection: Any, *, public_key: str, db_role: str, reason: str, actor_id: str) -> str:
    """The schema owner's enrolment of the verifier's key and database role (`003h`; refused for
    anyone else, and for a role that is the Owner's, a superuser's or one that writes what it would
    judge). Returns the verifier id."""
    identity = verifier_id(public_key)
    connection.execute(
        "INSERT INTO signature_verifiers (verifier_id, db_role, public_key, reason, actor_id,"
        " enrolled_at, recorded_by) VALUES (%s, %s, %s, %s, %s, now(), '')",
        (identity, db_role, public_key, reason, actor_id),
    )
    return identity


def retire(
    connection: Any,
    *,
    verifier: str,
    reason: str,
    actor_id: str,
    effective_at: dt.datetime | None = None,
) -> None:
    """The schema owner's retirement of a verifier: its verdicts recorded at or after
    `effective_at` (default: now; it may be in the past) count for nothing."""
    connection.execute(
        "INSERT INTO signature_verifier_retirements (verifier_id, effective_at, reason, actor_id,"
        " recorded_at, recorded_by) VALUES (%s, %s, %s, %s, now(), '')",
        (verifier, effective_at, reason, actor_id),
    )


# -- the verifier's work ---------------------------------------------------------------------------


def record(
    connection: Any,
    key: SigningKey,
    kind: str,
    subject_id: str,
    judgement: Judgement,
    *,
    detail_prefix: str = "",
) -> None:
    """Record a signed verdict as the enrolled verifier (the database refuses any other role)."""
    identity = verifier_id(key.public_key)
    judged_at = dt.datetime.now(dt.UTC)
    signed = verdict_statement(
        kind=kind,
        subject_id=subject_id,
        judgement=judgement,
        verifier=identity,
        judged_at=judged_at,
    )
    connection.execute(
        "INSERT INTO signature_verdicts (subject_kind, subject_id, verdict, detail,"
        " signer_key_id, signature, statement_sha256, trust_anchor, verifier_id, judged_at,"
        " verifier_signature, recorded_at, recorded_by)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, now(), '')",
        (
            kind,
            subject_id,
            judgement.verdict,
            detail_prefix + judgement.detail,
            judgement.signer_key_id,
            judgement.signature,
            judgement.statement_sha256,
            judgement.trust_anchor,
            identity,
            judged_at,
            key.sign(signed),
        ),
    )


_PENDING = """
SELECT kind, subject FROM (
SELECT 'MEASUREMENT' AS kind, s.run_id AS subject FROM measurement_signatures s
 WHERE NOT EXISTS (SELECT 1 FROM signature_verdicts d WHERE d.subject_kind = 'MEASUREMENT'
                    AND d.subject_id = s.run_id AND d.verifier_id = %(v)s)
UNION ALL
SELECT 'VERIFICATION_AUTHORIZATION', a.authorization_id FROM verification_authorizations a
 WHERE a.signature IS NOT NULL AND a.signed_at IS NOT NULL
   AND NOT EXISTS (SELECT 1 FROM signature_verdicts d
                    WHERE d.subject_kind = 'VERIFICATION_AUTHORIZATION'
                      AND d.subject_id = a.authorization_id AND d.verifier_id = %(v)s)
UNION ALL
SELECT 'WARRANT_ANSWER', g.grant_id FROM diagnostic_warrant_grants g
 WHERE g.signature IS NOT NULL AND g.enrolment_id IS NOT NULL
   AND NOT EXISTS (SELECT 1 FROM signature_verdicts d WHERE d.subject_kind = 'WARRANT_ANSWER'
                    AND d.subject_id = g.grant_id AND d.verifier_id = %(v)s)
) p
ORDER BY kind, subject COLLATE "C"
"""


def pending(connection: Any, verifier: str) -> list[tuple[str, str]]:
    """Every signed record this verifier has not judged yet, as (kind, id)."""
    return [(str(k), str(i)) for k, i in connection.execute(_PENDING, {"v": verifier}).fetchall()]


def run_once(
    connection: Any,
    key: SigningKey,
    *,
    trust: ReviewerTrust,
    kinds: Iterable[str] = KINDS,
) -> list[tuple[str, str, str]]:
    """Judge and record everything pending for this verifier (of `kinds`). Returns
    (kind, id, verdict) for each verdict recorded."""
    wanted = frozenset(kinds)
    recorded: list[tuple[str, str, str]] = []
    for kind, subject_id in pending(connection, verifier_id(key.public_key)):
        if kind not in wanted:
            continue
        judgement = judge(connection, kind, subject_id, trust)
        if judgement is None:
            continue
        record(connection, key, kind, subject_id, judgement)
        recorded.append((kind, subject_id, judgement.verdict))
    return recorded


@dataclass(frozen=True)
class Finding:
    """A verdict the audit does not stand behind."""

    verdict_id: int
    kind: str
    subject_id: str
    recorded: str
    problem: str


def audit(
    connection: Any,
    *,
    trust: ReviewerTrust,
    pinned: Iterable[str] | None = None,
    key: SigningKey | None = None,
) -> list[Finding]:
    """Re-check every verdict of every enrolled, unretired verifier: its verifier's signature
    (under `pinned` public keys if given -- held outside the database -- else the enrolled ones)
    and its judgement, re-derived now. With `key` (an enrolled verifier's), a refusal is recorded
    for every record a finding says should not count, so every reader stops counting it."""
    pinned_keys = None if pinned is None else {verifier_id(k): k for k in pinned}
    rows = connection.execute(
        "SELECT d.verdict_id, d.subject_kind, d.subject_id, d.verdict, d.detail,"
        " d.signer_key_id, d.signature, d.statement_sha256, d.trust_anchor, d.verifier_id,"
        " d.judged_at, d.verifier_signature, s.public_key"
        " FROM signature_verdicts d JOIN signature_verifiers s ON s.verifier_id = d.verifier_id"
        " WHERE NOT EXISTS (SELECT 1 FROM signature_verifier_retirements r"
        "                    WHERE r.verifier_id = d.verifier_id"
        "                      AND r.effective_at <= d.recorded_at)"
        " ORDER BY d.verdict_id"
    ).fetchall()
    findings: list[Finding] = []
    for (
        verdict_id,
        kind,
        subject_id,
        verdict,
        _detail,
        signer_key_id,
        signature,
        digest,
        anchor,
        verifier,
        judged_at,
        verifier_signature,
        enrolled_key,
    ) in rows:
        recorded = Judgement(verdict, "", signer_key_id, signature, digest, anchor)
        public_key = enrolled_key if pinned_keys is None else pinned_keys.get(verifier)
        statement = verdict_statement(
            kind=kind,
            subject_id=subject_id,
            judgement=recorded,
            verifier=verifier,
            judged_at=judged_at,
        )
        problem: str | None = None
        if public_key is None:
            problem = f"verifier {verifier} is not pinned"
        elif not _verify(public_key, verifier_signature, statement):
            problem = f"the verdict's own signature does not verify under {verifier}'s key"
        elif verdict == VERIFIED:
            now = judge(connection, kind, subject_id, trust)
            if now is None:
                problem = "the record is no longer signed"
            elif not now.verified:
                problem = f"re-derived now: {now.verdict}: {now.detail}"
            elif (now.statement_sha256, now.signature) != (digest, signature):
                problem = "the record's signed bytes are not the ones judged"
        if problem is not None:
            findings.append(Finding(int(verdict_id), kind, subject_id, verdict, problem))
    if key is not None:
        refused = {(f.kind, f.subject_id) for f in findings if f.recorded == VERIFIED}
        for kind, subject_id in sorted(refused):
            now = judge(connection, kind, subject_id, trust)
            if now is None:
                continue
            if now.verified:
                # The record verifies; the finding was about the verdict row itself.
                now = Judgement(
                    "REFUSED",
                    "an earlier VERIFIED on it does not audit",
                    now.signer_key_id,
                    now.signature,
                    now.statement_sha256,
                    now.trust_anchor,
                )
            elif kind != MEASUREMENT:
                now = Judgement(
                    "REFUSED",
                    now.detail,
                    now.signer_key_id,
                    now.signature,
                    now.statement_sha256,
                    now.trust_anchor,
                )
            record(connection, key, kind, subject_id, now, detail_prefix="audit: ")
    return findings


def serve(
    connection: Any,
    key: SigningKey,
    *,
    trust: ReviewerTrust,
    poll_seconds: float = 30.0,
    stop: Callable[[], bool] = lambda: False,
    report: Callable[[str], None] = lambda _line: None,
) -> None:
    """Run until `stop()`: LISTEN on `CHANNEL`, judge what is pending on every notification (and
    every `poll_seconds` regardless, so a lost notification delays a verdict, never loses it),
    and audit after every revocation. `connection` is the verifier's own, in autocommit."""
    connection.execute(f"LISTEN {CHANNEL}")
    audit_due = True
    while not stop():
        for kind, subject, verdict in run_once(connection, key, trust=trust):
            report(f"judged   {kind} {subject}  {verdict}")
        if audit_due:
            for finding in audit(connection, trust=trust, key=key):
                report(f"audit    {finding.kind} {finding.subject_id}: {finding.problem}")
            audit_due = False
        # Wait for the first notification (or the poll interval), then drain what else arrived.
        received = list(connection.notifies(timeout=poll_seconds, stop_after=1))
        received += list(connection.notifies(timeout=0.05))
        if not received or any(n.payload.startswith("AUDIT:") for n in received):
            audit_due = True


def verdict_problem(connection: Any, kind: str, subject_id: str) -> str | None:
    """Why the database does not count a signed record (`003h`'s `signature_verdict` through the
    kind's status function), or None; None also on a database without `003h`."""
    function = {
        MEASUREMENT: "measurement_run_status",
        AUTHORIZATION: "verification_authorization_status",
        ANSWER: "warrant_answer_status",
    }[kind]
    present = connection.execute(
        "SELECT to_regprocedure(%s)", (f"public.{function}(text)",)
    ).fetchone()
    if present is None or present[0] is None:
        return None
    row = connection.execute(f"SELECT {function}(%s)", (subject_id,)).fetchone()
    status = None if row is None else str(row[0])
    if status in (VERIFIED, "NOT_REQUIRED"):
        return None
    return (
        f"the database counts {kind} {subject_id} as {status}: the enrolled verifier has not "
        "recorded it as VERIFIED (003h)"
    )


__all__ = [
    "ANSWER",
    "AUTHORIZATION",
    "CHANNEL",
    "KINDS",
    "MEASUREMENT",
    "Finding",
    "Judgement",
    "audit",
    "enrol",
    "judge",
    "pending",
    "record",
    "retire",
    "run_once",
    "serve",
    "verdict_problem",
    "verdict_statement",
    "verifier_id",
]
