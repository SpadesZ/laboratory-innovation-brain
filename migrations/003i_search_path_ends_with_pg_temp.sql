-- 003i_search_path_ends_with_pg_temp.sql
--
-- G0 safety, SEC-007 privilege review 13 (F-1 Critical, F-2 High). Not an Owner-authorised
-- privilege change: S35-SEC-007 requires a privilege review and the Owner's authorisation before
-- it is applied anywhere but a throwaway database; the integration line runs neither `init` nor
-- `db-roles` (docs/implementation/L1/03-search-path-pg-temp.zh-TW.md).
--
-- THE GAP. When `pg_temp` is not named in a function's search_path, PostgreSQL searches the
-- session's temporary schema FIRST -- before `pg_catalog` and `public` -- for tables, views and
-- types. Every function below said `search_path = pg_catalog, public` (or nothing), and any role
-- holding the database's TEMP privilege (PUBLIC, by default) could put a table of the same name
-- in front of the real one. Reproduced at afa3966 with the services' role (lab_brain_app):
--   F-1  the migrator's SECURITY DEFINER functions (`011u` audit, `011z` gates) wrote into, and
--        read from, the attacker's temporary tables: account changes went unaudited, a decision
--        under a superseded policy passed the gate, and a trigger on the temporary table ran as
--        the migrator -- a superuser in the compose deployment;
--   F-2  the owner-only triggers read `FROM pg_class` unqualified, so a temporary `pg_class`
--        made the services the owner: a forged gate record, an owner quarantine, an enrolled
--        signature verifier.
-- (tests/e2e/test_g0_search_path_pg_temp_postgres.py; docs/implementation/L1/evidence/.)
--
-- THE FIX. Every SECURITY DEFINER function, and every function that names a search_path at all,
-- now names `pg_catalog, public, pg_temp`: the temporary schema is searched last, so it can
-- never hide a catalog or a `public` object. The twelve functions that read a system catalog are
-- redefined with each catalog written as `pg_catalog.<name>` as well (their bodies are otherwise
-- exactly as before; the two that named no search_path get one). The 011t/011v spend functions
-- (`public, pg_temp`) were already safe; they are normalised to the same path.
-- `db-roles` additionally revokes the database's TEMP privilege from PUBLIC and from the
-- services' and auditors' roles, and refuses to grant while any SECURITY DEFINER function's
-- search_path does not end in pg_temp. CREATE OR REPLACE keeps each function's owner and
-- privileges; nothing here grants or revokes anything.
--
-- The last block re-checks the result in the database and refuses the migration if any function
-- in `public` still searches the temporary schema before the others, or reads a system catalog
-- unqualified.

-- -- the twelve functions that read a system catalog: redefined, catalogs qualified -------------

CREATE OR REPLACE FUNCTION public.account_change_audit_owner()
 RETURNS name
 LANGUAGE sql
 STABLE
 SET search_path = pg_catalog, public, pg_temp
AS $function$
    SELECT pg_get_userbyid(relowner) FROM pg_catalog.pg_class
     WHERE oid = 'public.account_change_audit'::regclass
$function$;

CREATE OR REPLACE FUNCTION public.belief_write_records_are_the_gates()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION 'belief_write_records is append-only: % refused (011z)', TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'belief_write_records: written by the gate functions only (belief_transition_record, '
            'belief_admission_record), not by % (011z)', current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    NEW.recorded_at := clock_timestamp();
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.capability_declarations_are_the_packs()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
    v_cap   capabilities%ROWTYPE;
    v_decl  JSONB;
BEGIN
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'capability %: a capability''s kind is declared by its domain pack and registered by '
            'the schema owner (the operator''s migrator), not by %; a kind the services could '
            'write would let a lookup call itself a measurement (011s)',
            NEW.capability_id, current_user;
    END IF;
    NEW.registered_by := current_user;
    NEW.registered_at := now();
    IF NEW.declaration_hash
       <> 'sha256:' || encode(sha256(convert_to(NEW.declaration, 'UTF8')), 'hex') THEN
        RAISE EXCEPTION 'capability %: the declaration hash is not the SHA-256 of the declaration',
            NEW.capability_id;
    END IF;
    v_decl := NEW.declaration::jsonb;
    SELECT * INTO v_cap FROM capabilities WHERE capability_id = NEW.capability_id;
    IF v_decl ->> 'pack_id' IS DISTINCT FROM NEW.pack_id
       OR v_decl ->> 'pack_version' IS DISTINCT FROM NEW.pack_version
       OR v_decl ->> 'version' IS DISTINCT FROM NEW.capability_version
       OR v_decl ->> 'action_type' IS DISTINCT FROM NEW.action_type
       OR v_decl -> 'specification_media_types' IS DISTINCT FROM
          to_jsonb(NEW.specification_media_types)
       OR (v_decl - 'pack_id' - 'pack_version' - 'specification_media_types') IS DISTINCT FROM
          jsonb_build_object(
              'capability_id', v_cap.capability_id, 'domain', v_cap.domain,
              'action_type', v_cap.action_type, 'backend_id', v_cap.backend_id,
              'requires', to_jsonb(v_cap.requires), 'produces', to_jsonb(v_cap.produces),
              'authority_class', v_cap.authority_class,
              'conditions_schema_version', v_cap.conditions_schema_version,
              'privacy_constraints', to_jsonb(v_cap.privacy_constraints),
              'license_constraints', to_jsonb(v_cap.license_constraints),
              'irreversible', v_cap.irreversible,
              'estimate_cost_contract', v_cap.estimate_cost_contract,
              'version', v_cap.version)
    THEN
        RAISE EXCEPTION
            'capability %: the declaration does not describe the registered capability (its '
            'kind, contract or pack fields differ); a declaration is the pack''s code, exactly',
            NEW.capability_id;
    END IF;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.diagnostic_declaration_sets_are_registered_by_the_owner()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
BEGIN
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'declaration set %@%: a diagnostic declaration set is registered by the schema owner '
            '(the operator''s migrator, `lab-brain admin register-policies`), not by %; a set the '
            'services could write would decide what the confirmation rule counts as warranted (011y)',
            NEW.set_id, NEW.version, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.external_snapshot_quarantine_is_decided()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
BEGIN
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'external snapshot %: a quarantine is the schema owner''s decision, not %''s; since '
            '005f it demotes every belief its evidence triggered (002f)', NEW.snapshot_id,
            current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF NEW.decided_by_actor_id IS NULL OR length(btrim(coalesce(NEW.reason, ''))) < 10 THEN
        RAISE EXCEPTION
            'external snapshot %: a quarantine records the person who decided it and why, in at '
            'least ten characters (002f)', NEW.snapshot_id;
    END IF;
    NEW.quarantined_at := clock_timestamp();
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.measurement_keys_are_the_owners()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION '% is append-only: % refused; a later decision is a new row (003f)',
            TG_TABLE_NAME, TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            '%: a measurement signing key is enrolled or revoked by the schema owner, not by %; '
            'a key the services could enrol would let them sign their own measurements (003f)',
            TG_TABLE_NAME, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF TG_TABLE_NAME = 'measurement_signing_keys' THEN
        NEW.enrolled_at := clock_timestamp();
    ELSE
        NEW.revoked_at := clock_timestamp();
    END IF;
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.measurement_provenance_is_the_owners()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
    v_sig   measurement_signatures%ROWTYPE;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION '% is append-only: % refused; a later decision is a new row (003g)',
            TG_TABLE_NAME, TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            '%: the measurement-provenance mode and the verifier''s verdicts are the schema '
            'owner''s, not %''s; a verdict or a mode the services could write would let them count '
            'their own measurements (003g)', TG_TABLE_NAME, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF TG_TABLE_NAME = 'measurement_verifications' THEN
        SELECT * INTO v_sig FROM measurement_signatures WHERE run_id = NEW.run_id;
        NEW.key_id := v_sig.key_id;
        NEW.signature := v_sig.signature;
        NEW.verified_at := clock_timestamp();
    ELSE
        NEW.decided_at := clock_timestamp();
    END IF;
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.owner_quarantines_are_the_owners()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
    v_found BOOLEAN;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION 'owner_quarantines is append-only: % refused; a quarantine is a record of '
            'a decision, and a later decision is a new row (012t)', TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'quarantine of % %: recorded by the schema owner (the operator''s migrator, '
            '`lab-brain admin quarantine`), not by %; a quarantine the services could write would '
            'let them hide any recorded belief change (012t)',
            NEW.subject_kind, NEW.subject_id, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    IF NEW.subject_kind = 'TRANSITION_POLICY' THEN
        v_found := EXISTS (SELECT 1 FROM transition_policies
                            WHERE policy_id = NEW.subject_id AND version = NEW.subject_version);
    ELSIF NEW.subject_kind = 'DECLARATION_SET' THEN
        v_found := EXISTS (SELECT 1 FROM diagnostic_declaration_sets
                            WHERE set_id = NEW.subject_id AND version = NEW.subject_version);
    ELSE
        v_found := EXISTS (SELECT 1 FROM belief_revision_events WHERE event_id = NEW.subject_id);
    END IF;
    IF NOT v_found THEN
        RAISE EXCEPTION 'quarantine: no % %@% is recorded; only a recorded row is quarantined',
            NEW.subject_kind, NEW.subject_id, NEW.subject_version;
    END IF;
    NEW.quarantined_at := clock_timestamp();
    NEW.recorded_by := session_user;
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.review_queue_policies_are_the_owners()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
BEGIN
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'review queue policy %@%: declared by the schema owner (the operator''s migrator, '
            '`lab-brain admin review-queue`), not by %; a queue the services could declare would '
            'decide when reviews expire, in a person''s name (010d)',
            COALESCE(NEW.policy_id, OLD.policy_id), COALESCE(NEW.version, OLD.version),
            current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$function$;

CREATE OR REPLACE FUNCTION public.signature_verifier_role_problem(p_role text)
 RETURNS text
 LANGUAGE plpgsql
 STABLE
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_role   pg_catalog.pg_roles%ROWTYPE;
    v_owner  OID;
    v_writes TEXT;
BEGIN
    SELECT * INTO v_role FROM pg_catalog.pg_roles WHERE rolname = p_role;
    IF NOT FOUND THEN
        RETURN format('database role %s does not exist', p_role);
    END IF;
    IF v_role.rolsuper OR EXISTS (
        SELECT 1 FROM pg_catalog.pg_roles s WHERE s.rolsuper AND pg_has_role(p_role, s.oid, 'MEMBER')
    ) THEN
        RETURN format('%s is or acts as a superuser, who can write anything', p_role);
    END IF;
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = 'public.signature_verdicts'::regclass;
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
$function$;

CREATE OR REPLACE FUNCTION public.signature_verifiers_are_the_owners()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner   OID;
    v_problem TEXT;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        RAISE EXCEPTION '% is append-only: % refused; a later decision is a new row (003h)',
            TG_TABLE_NAME, TG_OP
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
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
$function$;

CREATE OR REPLACE FUNCTION public.transition_policies_are_registered_by_the_owner()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path = pg_catalog, public, pg_temp
AS $function$
DECLARE
    v_owner OID;
BEGIN
    SELECT relowner INTO v_owner FROM pg_catalog.pg_class WHERE oid = TG_RELID;
    IF NOT pg_has_role(current_user, v_owner, 'MEMBER') THEN
        RAISE EXCEPTION
            'transition policy %@%: a policy is registered by the schema owner (the operator''s '
            'migrator, `lab-brain admin register-policies`), not by %; a policy the services '
            'could write would let them choose the rule their own transitions are judged by (011x)',
            NEW.policy_id, NEW.version, current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    RETURN NEW;
END;
$function$;

-- -- every other SECURITY DEFINER function, and every function that names a search_path ---------

ALTER FUNCTION public.account_change_audit_record_row() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_change_audit_record_truncate() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_change_audit_seal() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.authorization_support_problem(text,text,text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_admission_record(text,text,text,text,text,text[],text[],text,text,text,text,text,timestamp with time zone,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_counted_state(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_evidence_lines(text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_history_problem(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_policy_problem(text,text,boolean) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_replay(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_snapshot_problem(text,text,jsonb) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_snapshot_problem_003g(text,text,jsonb) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_snapshot_problem_005f(text,text,jsonb) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_snapshot_problem_005g(text,text,jsonb) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_transition_record(text,text,text,text,text,text,text,text,text,text,text,text,text,text,text,text,timestamp with time zone,text,text,text[],text[],text,text,text,timestamp with time zone,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_write_time_problem(text,text,timestamp with time zone,boolean) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.governance_review_expiry_is_not_in_the_future() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_declare_budget(text,text,numeric,text,numeric,integer,integer) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_declare_free(text,text,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_declare_price(text,text,text,text,numeric,numeric,text,date,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_endpoint_is_free(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_report_paid_proxy(text,text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_reserve(text,text,text,text,bigint,integer,bigint) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_retain(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_revoke_free(text,text,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_set_ceiling(text,numeric,text,text,boolean) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_settle(text,bigint,bigint,bigint) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.measurement_nonces_are_the_databases() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.measurement_provenance_mode() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.measurement_run_status(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.measurement_signatures_are_relayed_once() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.measurement_support_problem(text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.quarantined_evidence_problem(text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.signature_subject(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.signature_verdict(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.signature_verdicts_are_the_verifiers() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.signature_verifier_notify() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.signed_support_problem(text,text,text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_authorization_status(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.warrant_answer_status(text) SET search_path = pg_catalog, public, pg_temp;

-- -- the result, checked in the database ---------------------------------------------------------

DO $$
DECLARE
    v_bad TEXT;
    v_catalogs TEXT;
BEGIN
    SELECT string_agg(p.oid::pg_catalog.regprocedure::text, ', ' ORDER BY 1) INTO v_bad
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
     WHERE n.nspname = 'public'
       AND (p.prosecdef
            OR EXISTS (SELECT 1 FROM pg_catalog.unnest(p.proconfig) c WHERE c LIKE 'search_path=%'))
       AND NOT EXISTS (SELECT 1 FROM pg_catalog.unnest(p.proconfig) c
                        WHERE c = 'search_path=pg_catalog, public, pg_temp');
    IF v_bad IS NOT NULL THEN
        RAISE EXCEPTION '003i: these functions still search the temporary schema before the '
            'others (search_path must be pg_catalog, public, pg_temp): %', v_bad;
    END IF;
    SELECT string_agg(c.relname, '|') INTO v_catalogs
      FROM pg_catalog.pg_class c
     WHERE c.relnamespace = 'pg_catalog'::pg_catalog.regnamespace AND c.relkind IN ('r', 'v', 'm');
    SELECT string_agg(p.oid::pg_catalog.regprocedure::text, ', ' ORDER BY 1) INTO v_bad
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
     WHERE n.nspname = 'public'
       AND p.prosrc ~ ('(^|[^[:alnum:]_."])(' || v_catalogs || ')([^[:alnum:]_]|$)');
    IF v_bad IS NOT NULL THEN
        RAISE EXCEPTION '003i: these functions read a system catalog without pg_catalog.: %', v_bad;
    END IF;
END
$$;
