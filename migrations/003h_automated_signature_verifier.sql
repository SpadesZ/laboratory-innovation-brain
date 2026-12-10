-- 003h_automated_signature_verifier.sql
--
-- G0 round 7 (docs/audit/g0-boundary-round7-2026-12-09/REPORT.md).
--
-- THE GAPS. PostgreSQL cannot verify an Ed25519 signature, and three kinds of signed record
-- decide what counts: a runner's measurement signature (`003f`), a person's verification
-- authorization (`011w`) and a reviewer's answer (`012p` grant). Round 6 (`003g`) made the SQL
-- readers count a signed measurement only on a verdict the schema owner recorded by hand
-- (`lab-brain admin verify-measurements`), and left the other two to Python alone. Reproduced
-- (tests/e2e/test_g0_boundary_round7_postgres.py, evidence/reproduction_before.log):
--   T-1s (a) `cwg_evidence` counted a SUPPORTS resting on a forged authorization Python refuses;
--   T-1s (b) `cwg_evidence` gave a REVIEW warrant on an answer whose signature does not verify;
--   T-1s (c) `cwg_state` read SUPPORTED on a promotion that counted such a SUPPORTS, and the
--            `011z` gate accepted its snapshot;
--   V-1      the Owner could hand-write a VERIFIED verdict for a bad signature, and SQL counted it;
--   V-2      a signed measurement counted only after the Owner ran the verifier by hand.
--
-- THE DESIGN. One automated verifier judges every signed record, and the SQL readers count a
-- signed record only on its VERIFIED verdict -- the `003g` pattern, extended from measurements to
-- the other two kinds and moved from the Owner to an identity the Owner enrols ONCE:
--   * `signature_verifiers`: the Owner's enrolment of the verifier -- its Ed25519 public key and
--     the database role it connects as. Owner only, append-only. The role is refused if it is or
--     acts as a superuser, is the schema owner or a member of it (the Owner is not the verifier,
--     so the Owner cannot hand-write a counted verdict: V-1), or can write any record it judges
--     (the services' role writes those, so it is not the verifier either).
--   * `signature_verifier_retirements`: the Owner's retirement of a verifier, from an instant
--     the Owner chooses (it may be in the past): its verdicts recorded at or after it count for
--     nothing. The Owner's recovery is to REFUSE (retire a verifier, enrol another), never to
--     ADMIT: no Owner path makes a signature count.
--   * `signature_verdicts`: the verifier's verdicts, written only by the enrolled role (session
--     and current user), append-only, bound to the signature and key they judged (the guard
--     compares them with the record), stamped with the database clock and login role. Each is
--     SELF-VERIFYING: it carries the digest of the exact bytes the judged signature covers, the
--     trust anchor it was judged under (the measurement key, or the review authority that
--     enrolled the signer) and the verifier's own Ed25519 signature over the verdict
--     (`security.signature_verifier.verdict_statement`), so anyone holding the verifier's public
--     key and the pinned authorities can re-check it outside the database
--     (`lab-brain verifier audit`).
--   * `signature_verdict(kind, id)`: THE ONE DEFINITION. PENDING_VERIFICATION until a verdict of
--     an unretired verifier exists; the first refusal among those verdicts if there is one (a
--     refusal outranks any VERIFIED, so an auditor that finds a verdict wrong later -- a key
--     revoked with effect before it signed, an authority unpinned -- appends a refusal and every
--     reader stops counting); otherwise VERIFIED. Read by `measurement_run_status` (`003g`,
--     replacing the owner's `measurement_verifications`), `verification_authorization_status`,
--     `warrant_answer_status` and, through them, every SQL reader; Python's readers require the
--     same VERIFIED on top of their own verification (Python refuses more, never counts more).
--   * Automation: an AFTER INSERT trigger on every signed record (and on every revocation, for
--     the auditor) notifies channel `lab_brain_signature_verifier`; the verifier process listens
--     (`lab-brain verifier serve`) and judges what is pending, so a record is judged seconds
--     after it is committed, with no Owner step.
--
-- THE READERS. `cwg_evidence` leaves out a SUPPORTS whose measurement or post-screening
-- authorization does not count (`signed_support_problem`); `cwg_counted_grant` counts only an
-- answer whose verdict is VERIFIED; `belief_history_problem` refuses a history whose counted
-- decision counted such a SUPPORTS (so `belief_replay`, `cwg_state`, `011l`, `012o`, `012n` follow,
-- as Python's `verified_history`); the `011z` snapshot check refuses a snapshot counting one.
--
-- WHAT STAYS TRUSTED, STATED. The database superuser (the migrator) can disable any trigger,
-- impersonate any role and write any row: the verdict's own signature and the out-of-database
-- auditor detect such a row, they cannot prevent it. The verifier's key and role credential: a
-- verifier that holds both can record a wrong VERIFIED, which counts until an auditor (another
-- enrolled verifier, or the same process re-deriving) refuses it. The pinned review authorities
-- and measurement keys, as before. The database clock stamps every verdict.
--
-- `measurement_verifications` (`003g`) is kept as written and read by nothing; new rows are
-- refused.

-- -- the verifier's identity, enrolled once by the Owner ------------------------------------------

CREATE TABLE signature_verifiers (
    verifier_id TEXT PRIMARY KEY,
    db_role     TEXT NOT NULL CHECK (db_role ~ '^[a-z_][a-z0-9_]*$'),
    public_key  TEXT NOT NULL CHECK (public_key ~ '^[A-Za-z0-9+/]{42}[AEIMQUYcgkosw048]=$'),
    reason      TEXT NOT NULL CHECK (length(btrim(reason)) >= 10),
    actor_id    TEXT NOT NULL REFERENCES actors (actor_id),
    enrolled_at TIMESTAMPTZ NOT NULL,
    recorded_by TEXT NOT NULL,
    CONSTRAINT signature_verifiers_id_is_the_key CHECK (
        verifier_id = 'sv:' || left(encode(sha256(decode(public_key, 'base64')), 'hex'), 32)
    )
);

CREATE TABLE signature_verifier_retirements (
    verifier_id  TEXT PRIMARY KEY REFERENCES signature_verifiers (verifier_id),
    -- Verdicts this verifier recorded at or after this instant count for nothing.
    effective_at TIMESTAMPTZ NOT NULL,
    reason       TEXT NOT NULL CHECK (length(btrim(reason)) >= 10),
    actor_id     TEXT NOT NULL REFERENCES actors (actor_id),
    recorded_at  TIMESTAMPTZ NOT NULL,
    recorded_by  TEXT NOT NULL
);

-- The tables whose rows a verifier judges, or which decide what its judgement is about: a role
-- that can write any of them could make the records it then verifies.
CREATE FUNCTION signature_verifier_judged_tables() RETURNS TEXT[] AS $$
    SELECT ARRAY[
        'measurement_signatures', 'measurement_signing_keys', 'measurement_signing_key_revocations',
        'measurement_nonces', 'runs', 'artifacts', 'observations', 'attestations',
        'relation_judgments', 'verification_authorizations', 'verification_authorization_jobs',
        'verification_authorizer_enrolments', 'verification_authorizer_revocations',
        'diagnostic_warrant_grants', 'warrant_reviewer_enrolments', 'warrant_reviewer_revocations',
        'signature_verifiers', 'signature_verifier_retirements'
    ]
$$ LANGUAGE sql IMMUTABLE;

-- Why a database role may not be the verifier, or NULL.
CREATE FUNCTION signature_verifier_role_problem(p_role TEXT) RETURNS TEXT AS $$
DECLARE
    v_role   pg_roles%ROWTYPE;
    v_owner  OID;
    v_writes TEXT;
BEGIN
    SELECT * INTO v_role FROM pg_roles WHERE rolname = p_role;
    IF NOT FOUND THEN
        RETURN format('database role %s does not exist', p_role);
    END IF;
    IF v_role.rolsuper OR EXISTS (
        SELECT 1 FROM pg_roles s WHERE s.rolsuper AND pg_has_role(p_role, s.oid, 'MEMBER')
    ) THEN
        RETURN format('%s is or acts as a superuser, who can write anything', p_role);
    END IF;
    SELECT relowner INTO v_owner FROM pg_class WHERE oid = 'signature_verdicts'::regclass;
    IF pg_has_role(p_role, v_owner, 'MEMBER') THEN
        RETURN format('%s is the schema owner or acts as it: the Owner is not the verifier, so '
                      'no verdict the Owner writes counts', p_role);
    END IF;
    SELECT string_agg(t, ', ' ORDER BY t COLLATE "C") INTO v_writes
      FROM unnest(signature_verifier_judged_tables()) t
     WHERE to_regclass('public.' || t) IS NOT NULL
       AND has_table_privilege(p_role, 'public.' || t, 'INSERT, UPDATE, DELETE, TRUNCATE');
    IF v_writes IS NOT NULL THEN
        RETURN format('%s can write what it would judge (%s): the services are not the verifier',
                      p_role, v_writes);
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

CREATE FUNCTION signature_verifiers_are_the_owners() RETURNS TRIGGER AS $$
DECLARE
    v_owner   OID;
    v_problem TEXT;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION '% is append-only: % refused; a later decision is a new row (003h)',
            TG_TABLE_NAME, TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT relowner INTO v_owner FROM pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            '%: which verifier the readers trust is the schema owner''s decision, not %''s (003h)',
            TG_TABLE_NAME, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF TG_TABLE_NAME = 'signature_verifiers' THEN
        v_problem := signature_verifier_role_problem(NEW.db_role);
        IF v_problem IS NOT NULL THEN
            RAISE EXCEPTION 'verifier % may not connect as %: % (003h)', NEW.verifier_id,
                NEW.db_role, v_problem
                USING ERRCODE = 'insufficient_privilege';
        END IF;
        NEW.enrolled_at := clock_timestamp();
    ELSE
        NEW.recorded_at := clock_timestamp();
        NEW.effective_at := coalesce(NEW.effective_at, NEW.recorded_at);
    END IF;
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SET search_path = pg_catalog, public;

-- -- the verdicts --------------------------------------------------------------------------------

CREATE TABLE signature_verdicts (
    verdict_id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    subject_kind       TEXT NOT NULL CHECK (subject_kind IN (
                           'MEASUREMENT', 'VERIFICATION_AUTHORIZATION', 'WARRANT_ANSWER')),
    subject_id         TEXT NOT NULL,
    verdict            TEXT NOT NULL CHECK (verdict IN (
                           'VERIFIED', 'REFUSED', 'UNKNOWN_KEY', 'KEY_REVOKED', 'OUT_OF_SCOPE',
                           'NONCE_MISMATCH', 'DIGEST_MISMATCH', 'TIME_MISMATCH',
                           'BAD_SIGNATURE')),
    detail             TEXT NOT NULL,
    -- What was judged: the signer's key, the signature, the digest of the exact signed bytes,
    -- and the anchor it was judged under.
    signer_key_id      TEXT NOT NULL,
    signature          TEXT NOT NULL,
    statement_sha256   TEXT NOT NULL CHECK (statement_sha256 ~ '^[0-9a-f]{64}$'),
    trust_anchor       TEXT NOT NULL CHECK (btrim(trust_anchor) <> ''),
    verifier_id        TEXT NOT NULL REFERENCES signature_verifiers (verifier_id),
    -- The verifier's own clock, inside its signature; `recorded_at` is the database's.
    judged_at          TIMESTAMPTZ NOT NULL,
    verifier_signature TEXT NOT NULL CHECK (verifier_signature ~ '^[A-Za-z0-9+/]{85}[AQgw]==$'),
    recorded_at        TIMESTAMPTZ NOT NULL,
    recorded_by        TEXT NOT NULL
);

CREATE INDEX signature_verdicts_subject ON signature_verdicts (subject_kind, subject_id);

COMMENT ON TABLE signature_verdicts IS
    'G0 round 7 (003h): the enrolled verifier''s verdicts on signed records (measurements, '
    'verification authorizations, reviewer answers). Written only by the enrolled verifier role, '
    'append-only, self-verifying; read through signature_verdict().';

-- The signer's key and the signature a record carries, as recorded now.
CREATE FUNCTION signature_subject(p_kind TEXT, p_subject TEXT,
                                  OUT signer_key_id TEXT, OUT signature TEXT) AS $$
BEGIN
    IF p_kind = 'MEASUREMENT' THEN
        SELECT s.key_id, s.signature INTO signer_key_id, signature
          FROM measurement_signatures s WHERE s.run_id = p_subject;
    ELSIF p_kind = 'VERIFICATION_AUTHORIZATION' THEN
        SELECT e.key_id, a.signature INTO signer_key_id, signature
          FROM verification_authorizations a
          LEFT JOIN verification_authorizer_enrolments e
                 ON e.enrolment_id = a.enrolment_id AND e.project_id = a.project_id
         WHERE a.authorization_id = p_subject;
    ELSIF p_kind = 'WARRANT_ANSWER' THEN
        SELECT e.key_id, g.signature INTO signer_key_id, signature
          FROM diagnostic_warrant_grants g
          LEFT JOIN warrant_reviewer_enrolments e
                 ON e.enrolment_id = g.enrolment_id AND e.project_id = g.project_id
         WHERE g.grant_id = p_subject;
    END IF;
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

CREATE FUNCTION signature_verdicts_are_the_verifiers() RETURNS TRIGGER AS $$
DECLARE
    v_verifier signature_verifiers%ROWTYPE;
    v_problem  TEXT;
    v_subject  RECORD;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION 'signature_verdicts is append-only: % refused; a later judgement is a '
            'new row (003h)', TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT * INTO v_verifier FROM signature_verifiers WHERE verifier_id = NEW.verifier_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'verifier % is not enrolled (003h)', NEW.verifier_id
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF session_user <> v_verifier.db_role OR current_user <> v_verifier.db_role THEN
        RAISE EXCEPTION
            'a verdict of verifier % is written by its enrolled role %, not by % (as %): no other '
            'writer, the Owner included, records a verdict the readers count (003h)',
            NEW.verifier_id, v_verifier.db_role, session_user, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    v_problem := signature_verifier_role_problem(v_verifier.db_role);
    IF v_problem IS NOT NULL THEN
        RAISE EXCEPTION 'verifier % may not record verdicts now: % (003h)', NEW.verifier_id,
            v_problem
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF EXISTS (SELECT 1 FROM signature_verifier_retirements r
                WHERE r.verifier_id = NEW.verifier_id AND r.effective_at <= clock_timestamp()) THEN
        RAISE EXCEPTION 'verifier % is retired (003h)', NEW.verifier_id
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT * INTO v_subject FROM signature_subject(NEW.subject_kind, NEW.subject_id);
    IF v_subject.signature IS NULL THEN
        RAISE EXCEPTION '% % carries no signature to judge (003h)', NEW.subject_kind,
            NEW.subject_id;
    END IF;
    IF NEW.signature IS DISTINCT FROM v_subject.signature
       OR NEW.signer_key_id IS DISTINCT FROM coalesce(v_subject.signer_key_id, '') THEN
        RAISE EXCEPTION 'the verdict on % % judges another signature or key than the one '
            'recorded (003h)', NEW.subject_kind, NEW.subject_id;
    END IF;
    NEW.recorded_at := clock_timestamp();
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SET search_path = pg_catalog, public;

CREATE TRIGGER signature_verifiers_are_the_owners
    BEFORE INSERT OR UPDATE OR DELETE ON signature_verifiers
    FOR EACH ROW EXECUTE FUNCTION signature_verifiers_are_the_owners();
CREATE TRIGGER signature_verifier_retirements_are_the_owners
    BEFORE INSERT OR UPDATE OR DELETE ON signature_verifier_retirements
    FOR EACH ROW EXECUTE FUNCTION signature_verifiers_are_the_owners();
CREATE TRIGGER signature_verdicts_are_the_verifiers
    BEFORE INSERT OR UPDATE OR DELETE ON signature_verdicts
    FOR EACH ROW EXECUTE FUNCTION signature_verdicts_are_the_verifiers();

-- `003g`'s owner-written verdicts: kept as written, read by nothing, no new row.
CREATE FUNCTION measurement_verifications_are_superseded() RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'measurement_verifications is superseded (003h): a verdict is the enrolled '
        'verifier''s, recorded in signature_verdicts; % refused', TG_OP
        USING ERRCODE = 'insufficient_privilege';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER measurement_verifications_are_superseded
    BEFORE INSERT ON measurement_verifications
    FOR EACH ROW EXECUTE FUNCTION measurement_verifications_are_superseded();

-- -- THE ONE DEFINITION ----------------------------------------------------------------------------

-- VERIFIED, PENDING_VERIFICATION, UNSIGNED, or the first refusal of an unretired verifier.
CREATE FUNCTION signature_verdict(p_kind TEXT, p_subject TEXT) RETURNS TEXT AS $$
DECLARE
    v_subject  RECORD;
    v_row      RECORD;
    v_verified BOOLEAN := FALSE;
BEGIN
    SELECT * INTO v_subject FROM signature_subject(p_kind, p_subject);
    IF v_subject.signature IS NULL THEN
        RETURN 'UNSIGNED';
    END IF;
    FOR v_row IN
        SELECT d.verdict
          FROM signature_verdicts d
          JOIN signature_verifiers s ON s.verifier_id = d.verifier_id
         WHERE d.subject_kind = p_kind AND d.subject_id = p_subject
           AND d.signature = v_subject.signature
           AND d.signer_key_id = coalesce(v_subject.signer_key_id, '')
           AND d.recorded_by = s.db_role
           AND NOT EXISTS (SELECT 1 FROM signature_verifier_retirements r
                            WHERE r.verifier_id = d.verifier_id
                              AND r.effective_at <= d.recorded_at)
         ORDER BY d.recorded_at, d.verdict_id
    LOOP
        IF v_row.verdict <> 'VERIFIED' THEN
            RETURN v_row.verdict;
        END IF;
        v_verified := TRUE;
    END LOOP;
    RETURN CASE WHEN v_verified THEN 'VERIFIED' ELSE 'PENDING_VERIFICATION' END;
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

COMMENT ON FUNCTION signature_verdict(TEXT, TEXT) IS
    'G0 round 7 (003h): the one definition of whether a signed record counts in SQL. Python''s '
    'readers require the same VERIFIED on top of their own verification.';

-- `003g`'s rule, the verdict now the enrolled verifier's.
CREATE OR REPLACE FUNCTION measurement_run_status(p_run_id TEXT) RETURNS TEXT AS $$
DECLARE
    v_run     runs%ROWTYPE;
    v_sig     measurement_signatures%ROWTYPE;
    v_key     measurement_signing_keys%ROWTYPE;
    v_revoked TIMESTAMPTZ;
BEGIN
    SELECT * INTO v_run FROM runs WHERE run_id = p_run_id;
    IF NOT FOUND THEN
        RETURN 'NO_RUN';
    END IF;
    SELECT * INTO v_sig FROM measurement_signatures WHERE run_id = p_run_id;
    IF NOT FOUND THEN
        IF measurement_provenance_mode() = 'strict' OR EXISTS (
            SELECT 1 FROM measurement_signing_keys k
             WHERE k.instrument_id = v_run.backend_id AND v_run.capability_id = ANY (k.capability_ids)
        ) THEN
            RETURN 'UNSIGNED';
        END IF;
        RETURN 'NOT_REQUIRED';
    END IF;
    IF v_sig.job_id IS DISTINCT FROM v_run.job_id OR NOT EXISTS (
        SELECT 1 FROM measurement_nonces n WHERE n.nonce = v_sig.nonce AND n.job_id = v_run.job_id
    ) THEN
        RETURN 'NONCE_MISMATCH';
    END IF;
    SELECT * INTO v_key FROM measurement_signing_keys WHERE key_id = v_sig.key_id;
    IF NOT FOUND THEN
        RETURN 'UNKNOWN_KEY';
    END IF;
    SELECT revoked_at INTO v_revoked FROM measurement_signing_key_revocations
     WHERE key_id = v_sig.key_id;
    IF v_revoked IS NOT NULL AND v_revoked <= v_sig.recorded_at THEN
        RETURN 'KEY_REVOKED';
    END IF;
    IF v_key.instrument_id <> v_run.backend_id
       OR NOT (v_run.capability_id = ANY (v_key.capability_ids)) THEN
        RETURN 'OUT_OF_SCOPE';
    END IF;
    RETURN signature_verdict('MEASUREMENT', p_run_id);
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

-- `011w`'s frame on an authorization as recorded now, then the verifier's verdict.
CREATE FUNCTION verification_authorization_status(p_authorization_id TEXT) RETURNS TEXT AS $$
DECLARE
    v_auth verification_authorizations%ROWTYPE;
BEGIN
    SELECT * INTO v_auth FROM verification_authorizations
     WHERE authorization_id = p_authorization_id;
    IF NOT FOUND THEN
        RETURN 'NO_AUTHORIZATION';
    END IF;
    IF v_auth.signature IS NULL OR v_auth.enrolment_id IS NULL OR v_auth.signed_at IS NULL THEN
        RETURN 'UNSIGNED';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM verification_authorizer_enrolments e
                    WHERE e.enrolment_id = v_auth.enrolment_id
                      AND e.project_id = v_auth.project_id
                      AND e.actor_id = v_auth.actor_id
                      AND e.enrolled_at <= v_auth.signed_at) THEN
        RETURN 'NOT_ENROLLED';
    END IF;
    IF EXISTS (SELECT 1 FROM verification_authorizer_revocations v
                WHERE v.enrolment_id = v_auth.enrolment_id
                  AND v.effective_at <= v_auth.signed_at) THEN
        RETURN 'KEY_REVOKED';
    END IF;
    RETURN signature_verdict('VERIFICATION_AUTHORIZATION', p_authorization_id);
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

-- `012p`'s frame on an answer as recorded now, then the verifier's verdict.
CREATE FUNCTION warrant_answer_status(p_grant_id TEXT) RETURNS TEXT AS $$
DECLARE
    v_grant diagnostic_warrant_grants%ROWTYPE;
BEGIN
    SELECT * INTO v_grant FROM diagnostic_warrant_grants WHERE grant_id = p_grant_id;
    IF NOT FOUND THEN
        RETURN 'NO_ANSWER';
    END IF;
    IF v_grant.signature IS NULL OR v_grant.enrolment_id IS NULL THEN
        RETURN 'UNSIGNED';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM warrant_reviewer_enrolments en
                    WHERE en.enrolment_id = v_grant.enrolment_id
                      AND en.project_id = v_grant.project_id
                      AND en.actor_id = v_grant.granted_by_actor_id
                      AND en.enrolled_at <= v_grant.granted_at) THEN
        RETURN 'NOT_ENROLLED';
    END IF;
    IF EXISTS (SELECT 1 FROM warrant_reviewer_revocations v
                WHERE v.enrolment_id = v_grant.enrolment_id
                  AND v.effective_at <= v_grant.granted_at) THEN
        RETURN 'KEY_REVOKED';
    END IF;
    RETURN signature_verdict('WARRANT_ANSWER', p_grant_id);
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

-- `verification.prospective.bound_authorization_problem`: for a SUPPORTS of a post-screening
-- hypothesis resting on an observation and the cited attestations, the first authorization a
-- basis run is bound to that does not count, or NULL.
CREATE FUNCTION authorization_support_problem(
    p_project TEXT, p_hypothesis TEXT, p_observation TEXT, p_attestation_ids TEXT[]
) RETURNS TEXT AS $$
    SELECT format('authorization %s: %s', b.authorization_id, b.status)
      FROM (
          SELECT x.authorization_id, verification_authorization_status(x.authorization_id) AS status
            FROM (
                SELECT DISTINCT j.authorization_id
                  FROM observations o
                  JOIN runs u ON u.run_id = o.run_id
                  JOIN verification_authorization_jobs j ON j.job_id = u.job_id
                 WHERE o.observation_id = p_observation
                    OR o.observation_id IN (
                        SELECT a.observation_id FROM attestations a
                         WHERE a.attestation_id = ANY (coalesce(p_attestation_ids, '{}')))
            ) x
      ) b
     WHERE EXISTS (SELECT 1 FROM screening_conditioned_hypotheses c
                    WHERE c.project_id = p_project AND c.hypothesis_id = p_hypothesis)
       AND b.status <> 'VERIFIED'
     ORDER BY b.authorization_id COLLATE "C"
     LIMIT 1
$$ LANGUAGE sql STABLE SET search_path = pg_catalog, public;

-- Why a SUPPORTS is not support on its signed records -- the measurements it rests on (`003g`),
-- then the authorizations of a post-screening hypothesis -- or NULL.
CREATE FUNCTION signed_support_problem(
    p_project TEXT, p_hypothesis TEXT, p_observation TEXT, p_attestation_ids TEXT[]
) RETURNS TEXT AS $$
    SELECT coalesce(
        measurement_support_problem(p_project, p_attestation_ids),
        authorization_support_problem(p_project, p_hypothesis, p_observation, p_attestation_ids))
$$ LANGUAGE sql STABLE SET search_path = pg_catalog, public;

-- -- the readers --------------------------------------------------------------------------------

-- `012p`'s counted answer: its frame, and (003h) the verifier's VERIFIED.
CREATE OR REPLACE FUNCTION cwg_counted_grant(p_relation relation_judgments)
RETURNS diagnostic_warrant_grants AS $$
    SELECT g.*
      FROM diagnostic_warrant_grants g
      JOIN warrant_reviewer_enrolments en
        ON en.enrolment_id = g.enrolment_id AND en.project_id = g.project_id
       AND en.actor_id = g.granted_by_actor_id
     WHERE g.project_id = p_relation.project_id
       AND g.relation_id = p_relation.relation_id
       AND g.hypothesis_id = p_relation.to_entity_id
       AND g.relation_type = p_relation.relation_type
       AND g.prediction_id IS NOT DISTINCT FROM p_relation.attributes ->> 'prediction_id'
       AND g.signature IS NOT NULL
       AND g.granted_at >= en.enrolled_at
       AND NOT EXISTS (
           SELECT 1 FROM warrant_reviewer_revocations v
            WHERE v.enrolment_id = g.enrolment_id AND v.effective_at <= g.granted_at
       )
       AND warrant_answer_status(g.grant_id) = 'VERIFIED'
     ORDER BY (g.verdict = 'NOT_WARRANTED') DESC, g.grant_id COLLATE "C"
     LIMIT 1
$$ LANGUAGE sql STABLE;

-- `005g`'s admitted relations; 003h: a SUPPORTS whose signed records do not count is not
-- admitted (measurements as in 003g, and a post-screening authorization's verdict).
CREATE OR REPLACE FUNCTION cwg_evidence(p_project TEXT, p_hypothesis TEXT)
RETURNS TABLE (
    relation_id TEXT, relation_type TEXT, from_entity_id TEXT,
    warrant TEXT, ref TEXT, identifies TEXT
) AS $$
    SELECT r.relation_id, r.relation_type, r.from_entity_id, w.warrant, w.ref, w.identifies
      FROM relation_judgments r
     CROSS JOIN LATERAL cwg_relation_warrant(r) w
     WHERE r.project_id = p_project AND r.to_entity_id = p_hypothesis AND r.valid_to IS NULL
       AND r.relation_type IN ('SUPPORTS', 'CONTRADICTS')
       AND (r.relation_type <> 'SUPPORTS'
            OR signed_support_problem(r.project_id, r.to_entity_id, r.from_entity_id,
                                      r.supporting_attestation_ids) IS NULL)
       AND quarantined_evidence_problem(r.project_id, r.supporting_attestation_ids) IS NULL
$$ LANGUAGE sql STABLE;

-- `003g`'s history check, on every signed record a counted SUPPORTS rests on (003h).
CREATE OR REPLACE FUNCTION belief_history_problem(p_project TEXT, p_target TEXT) RETURNS TEXT AS $$
    SELECT format('event %s: its decision %s counts %s as SUPPORTS, which is not support now: %s',
                  e.event_id, d.decision_id, rel ->> 'relation_id', p.problem)
      FROM belief_revision_events e
      JOIN belief_transition_decisions d ON d.decision_id = e.authorization_decision_id
     CROSS JOIN LATERAL jsonb_array_elements(
           coalesce(d.decision_input_snapshot::jsonb -> 'admitted_relations', '[]')) rel
     CROSS JOIN LATERAL (
         SELECT signed_support_problem(p_project, p_target, rel ->> 'from_entity_id', ARRAY(
                    SELECT jsonb_array_elements_text(
                        coalesce(rel -> 'supporting_attestation_ids', '[]')))) AS problem
     ) p
     WHERE e.project_id = p_project AND e.target_id = p_target
       AND rel ->> 'relation_type' = 'SUPPORTS'
       AND NOT EXISTS (SELECT 1 FROM belief_event_exclusions x
                        WHERE x.event_id = e.event_id AND x.reason = 'OWNER_QUARANTINED')
       AND p.problem IS NOT NULL
     ORDER BY e.occurred_at, e.event_id COLLATE "C"
     LIMIT 1
$$ LANGUAGE sql STABLE SET search_path = pg_catalog, public;

-- The `011z` snapshot check: 005f's, 003g's and 005g's, then (003h) no SUPPORTS the snapshot
-- counts may rest on a post-screening authorization that does not count.
ALTER FUNCTION belief_snapshot_problem(TEXT, TEXT, JSONB)
    RENAME TO belief_snapshot_problem_005g;

CREATE FUNCTION belief_snapshot_problem(
    p_project_id TEXT, p_subject_id TEXT, p_snapshot JSONB
) RETURNS TEXT AS $$
DECLARE
    v_problem  TEXT := belief_snapshot_problem_005g(p_project_id, p_subject_id, p_snapshot);
    v_relation JSONB;
BEGIN
    IF v_problem IS NOT NULL THEN
        RETURN v_problem;
    END IF;
    FOR v_relation IN
        SELECT r FROM jsonb_array_elements(coalesce(p_snapshot -> 'admitted_relations', '[]')) r
         WHERE r ->> 'relation_type' = 'SUPPORTS'
    LOOP
        v_problem := signed_support_problem(p_project_id, p_subject_id,
            v_relation ->> 'from_entity_id', ARRAY(
                SELECT jsonb_array_elements_text(
                    coalesce(v_relation -> 'supporting_attestation_ids', '[]'))));
        IF v_problem IS NOT NULL THEN
            RETURN format('relation %s is not support now: %s', v_relation ->> 'relation_id',
                          v_problem);
        END IF;
    END LOOP;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql STABLE SET search_path = pg_catalog, public;

-- -- automation: the verifier is told as soon as there is something to judge ----------------------

CREATE FUNCTION signature_verifier_notify() RETURNS TRIGGER AS $$
DECLARE
    v_subject TEXT := 'AUDIT:' || TG_TABLE_NAME;
BEGIN
    IF TG_TABLE_NAME = 'measurement_signatures' THEN
        v_subject := 'MEASUREMENT:' || NEW.run_id;
    ELSIF TG_TABLE_NAME = 'verification_authorizations' THEN
        v_subject := 'VERIFICATION_AUTHORIZATION:' || NEW.authorization_id;
    ELSIF TG_TABLE_NAME = 'diagnostic_warrant_grants' THEN
        v_subject := 'WARRANT_ANSWER:' || NEW.grant_id;
    END IF;
    PERFORM pg_notify('lab_brain_signature_verifier', v_subject);
    RETURN NULL;
END;
$$ LANGUAGE plpgsql SET search_path = pg_catalog, public;

CREATE TRIGGER signature_verifier_notify AFTER INSERT ON measurement_signatures
    FOR EACH ROW EXECUTE FUNCTION signature_verifier_notify();
CREATE TRIGGER signature_verifier_notify AFTER INSERT ON verification_authorizations
    FOR EACH ROW EXECUTE FUNCTION signature_verifier_notify();
CREATE TRIGGER signature_verifier_notify AFTER INSERT ON diagnostic_warrant_grants
    FOR EACH ROW EXECUTE FUNCTION signature_verifier_notify();
CREATE TRIGGER signature_verifier_notify AFTER INSERT ON measurement_signing_key_revocations
    FOR EACH ROW EXECUTE FUNCTION signature_verifier_notify();
CREATE TRIGGER signature_verifier_notify AFTER INSERT ON verification_authorizer_revocations
    FOR EACH ROW EXECUTE FUNCTION signature_verifier_notify();
CREATE TRIGGER signature_verifier_notify AFTER INSERT ON warrant_reviewer_revocations
    FOR EACH ROW EXECUTE FUNCTION signature_verifier_notify();
