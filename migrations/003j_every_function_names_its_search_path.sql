-- 003j_every_function_names_its_search_path.sql
--
-- G0 safety, SEC-007 review of `003i` (N-1 Medium, N-3 Low). A privilege change under S35-SEC-007:
-- it needs that review and the Owner's authorisation before it is applied anywhere but a throwaway
-- database (docs/implementation/L1/05-search-path-all-functions.zh-TW.md). Nothing here grants.
--
-- THE GAP. `003i` gave every SECURITY DEFINER function, and every function that already named a
-- search_path, `pg_catalog, public, pg_temp`. The other 191 functions in `public` (137 of them
-- triggers) named none, so they ran under the caller's search_path -- and when `pg_temp` is not
-- named there, PostgreSQL searches the session's temporary schema FIRST for tables, views and
-- types. Their only defence was `db-roles` taking the database's TEMP privilege away, and that
-- lived in `db-roles` alone: a deployment where it never ran, or failed (`bootstrap.sh` is
-- `set -eu`, so a refused `db-roles` stops `init` with TEMP still granted to PUBLIC), left it open.
-- Reproduced with TEMP handed back to the services' role (lab_brain_app) at 296fa28:
--   a temporary `accounts` naming a non-administrator ADMIN/ACTIVE let `admin_access_is_by_an_admin`
--   record that person's oversight access in `admin_access_log`;
--   a temporary `llm_administrators` let a non-administrator register a language-model connection
--   (`llm_requires_administrator` -> `llm_is_administrator`).
-- (tests/e2e/test_g0_search_path_all_functions_postgres.py.)
--
-- THE FIX, in two parts, each one enough on its own:
--   1. every function in `public` names `search_path = pg_catalog, public, pg_temp`, so no
--      temporary table or type is ever found before the real one;
--   2. the database's TEMPORARY privilege is revoked from PUBLIC here, in the migrations, so it no
--      longer depends on `db-roles` (which still revokes it from PUBLIC and both service roles).
-- ALTER FUNCTION ... SET keeps each function's body, owner, privileges and every other setting
-- (`failure_analysis_digest` keeps TimeZone=UTC). The list below is every function in `public`
-- that named no search_path at 296fa28, generated from a database migrated there.
--
-- COST. A function with a SET clause is never inlined by the planner. Ten SQL functions were
-- (cwg_bound_class, cwg_evidence, cwg_state, prospective_lineage, prospective_computing_kind,
-- llm_slot_requirements, llm_spend_is_admin, belief_write_skew, signature_verifier_judged_tables,
-- verification_authorization_clock_skew); each call is now a function call that saves and restores
-- the setting. The three that take no argument and are IMMUTABLE (belief_write_skew,
-- signature_verifier_judged_tables, verification_authorization_clock_skew) are still folded to a
-- constant when a query is planned. Measured on PostgreSQL 16 (EXPLAIN before and after, and about
-- 1-2 microseconds more per call): docs/implementation/L1/05-search-path-all-functions.zh-TW.md.
--
-- The last block re-checks the result in the database and refuses the migration if any function
-- in `public` (outside an extension) names no search_path or one other than
-- `pg_catalog, public, pg_temp`, reads a system catalog unqualified, or if PUBLIC can still create
-- temporary tables in this database.

ALTER FUNCTION public.account_change_audit_digest_text(text,bigint,text,text,text,text,text,jsonb,jsonb,text,text,text,bigint,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_change_audit_head_moves_by_seal() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_change_audit_is_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_records_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_sessions_audit_ref_is_minted() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_sessions_stay_revoked() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.account_tokens_are_used_once() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.accounts_active_admin_exists(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.accounts_admin_changes_one_at_a_time() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.accounts_follow_their_rules() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.admin_access_is_by_an_admin() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.attestation_evidence_unit_is_present() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.attestations_cite_their_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.attestations_external_material_is_reported() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.attestations_not_from_quarantined_snapshot() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.authority_conflict_escalate(text,text,text,text,text,text,timestamp with time zone,text,text,integer) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_event_append(text,text,text,text,text,text,text[],text[],text,text,text,text,text,timestamp with time zone,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_events_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_events_cite_evidence() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_events_match_their_policy() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_events_not_under_a_superseded_policy() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_events_require_authorization() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revision_refs_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_revisions_are_adjudicated_by_evidence() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_transition_decisions_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.belief_write_skew() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.benchmark_policies_versions_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.candidate_heuristics_cite_their_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.candidate_heuristics_rest_on_confirmed_failures() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.capabilities_declared_contract_is_fixed() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.confirmation_rule_breaches(text,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.conflict_close(text,text,text,text,timestamp with time zone,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.conflicts_are_never_deleted() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.conflicts_cross_table_invariant() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.conflicts_only_close() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cost_entries_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.critique_reports_exhibit_their_independence() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_binds(text,text,text,text,text,text,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_bound_class(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_counted_grant(relation_judgments) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_evidence(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_member_key(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_observed_link(relation_judgments) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_relation_agrees(relation_judgments) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_relation_warrant(relation_judgments) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.cwg_state(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_declaration_sets_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_declaration_sets_are_well_formed() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_warrant_grants_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_warrant_grants_are_closures() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_warrant_grants_match_their_review() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_warrant_resolve(text,text,text,text,text,text,text,text[],timestamp with time zone,text,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.diagnostic_warrant_review_enqueue(text,text,text,text,text,text,text,timestamp with time zone,integer) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.episode_resume(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.episode_suspend(text,text,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.error_detail_must_resolve_in_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.evidence_bundle_members_share_its_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.evidence_unit_conditions_are_present() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.evidence_unit_expected_witness(text,text,text,text[],text[],text,text,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.evidence_unit_occurrence_artifact_matches() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.evidence_unit_witness_binds_contents() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.execution_span_close(text,text,timestamp with time zone,jsonb,text[]) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.execution_spans_are_not_deletable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.execution_spans_close_once() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_attestation_is_quarantined(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_provenance_is_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_quarantine_blocks_citation() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_snapshot_quarantine_in_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_snapshot_scope_problem(text,text,text,text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_snapshots_keep_what_they_say() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_snapshots_one_trusted_per_key() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_snapshots_read_under_own_scope() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.external_source_events_snapshot_in_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.extraction_review_enqueue(text,text,text,text,text,text,timestamp with time zone,integer) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.failure_analyses_confirmation_holds_the_rule() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.failure_analyses_confirmation_is_warranted() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.failure_analyses_trace_to_execution() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.failure_analysis_digest(failure_analyses) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.failure_analysis_flags_match_their_analysis() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.failure_memory_is_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.flag_known_false_confirmations() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.governance_events_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.governance_events_executor_is_active() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.hypotheses_belong_where_they_say() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.hypothesis_brain_rows_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.hypothesis_revisions_meet_m3_preconditions() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.hypothesis_sets_one_history_per_research_episode() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.inference_provenance_is_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.job_complete(text,text,text,text,text,text,text,text,text[],jsonb,jsonb,text,jsonb,text,jsonb,text,text[],text[],text[],timestamp with time zone,timestamp with time zone,text,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.jobs_match_their_episode() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.jobs_may_not_abandon_their_run() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.jobs_result_run_is_write_once() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.jobs_transition_is_legal() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.lab_brain_reject_bundle_member_mutation() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.lab_brain_reject_bundle_mutation() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.lab_brain_validate_bundle_positions() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.lab_brain_validate_conditions() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_administrators_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_capability_probes_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_connection_health_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_connections_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_is_administrator(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_model_in_use(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_model_locks_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_models_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_models_record_lock() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_requires_administrator() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_runtimes_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_slot_bindings_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_slot_requirements(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_budgets_guarded() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_free_endpoints_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_is_admin() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_ledger_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_paid_proxy_evidence_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_prices_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_require_admin(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_spend_writer() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.llm_verified_capabilities(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.m3_episode_is_in_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.measurement_verifications_are_superseded() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.novelty_rests_on_its_coverage() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.observations_cite_their_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.outcome_spaces_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.positions_are_formed_from_their_bundle() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.predictions_are_admissible() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.predictions_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prior_art_rows_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.project_llm_egress_policies_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_authorization_problem(screening_conditioned_hypotheses,runs,text,boolean) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_basis_problem(screening_conditioned_hypotheses,timestamp with time zone,text,text,boolean) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_capture_problem(runs,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_computing_kind(text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_declaration_problem(runs) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_existence_problem(runs,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_is_empirical(runs,artifacts) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_is_specification(runs,artifacts) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_kind_problem(runs,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_lineage(runs) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_lineage_problem(screening_conditioned_hypotheses,runs,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.prospective_rows_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.relation_judgments_are_never_deleted() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.relation_judgments_cite_their_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.relation_judgments_content_is_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.relation_judgments_describe_their_observation() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.relation_judgments_screening_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_data_declarations_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_run_reports_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_run_reports_are_their_runs() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_run_reports_carry_interaction() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_run_reports_carry_session_provenance() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_run_statements_guard() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_runs_carry_the_question_label() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_runs_continue_the_opener() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_runs_interaction_attestation() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_runs_record_once() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.research_runs_session_provenance() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.resource_lease_within_pool() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.retrieval_representation_project_matches_unit() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_conflict_invariant_assert(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_expire(text,text,text,text,text,text,text,text,text,timestamp with time zone,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_items_conflict_subject_exists() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_items_cross_table_invariant() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_items_have_stakes_and_a_deadline() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_items_terminal_needs_a_decision() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_items_warrant_subject_is_a_gated_relation() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_resolutions_cross_table_invariant() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_resolutions_warrant_kind_matches_subject() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.review_resolve_and_close_conflict(text,text,text,text,text,text,text,text,timestamp with time zone) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.runs_job_must_exist() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.runs_must_be_claimed_by_their_job() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.scoped_artifact(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.scoped_run(text,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.screening_basis_problem(screening_conditioned_hypotheses,timestamp with time zone,text) SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.screening_conditioned_is_consistent() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.screening_observation_is_its_plans() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.screening_rows_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.selection_policies_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.signature_verifier_judged_tables() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.source_works_repository_is_technical() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.stage_error_must_resolve_in_project() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.transition_policies_are_immutable() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_authorization_clock_skew() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_authorization_is_prospective() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_authorization_is_signed() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_authorizer_enrolments_are_for_members() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_job_is_bound_before_it_runs() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_plans_are_append_only() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.verification_plans_choose_the_first_sufficient() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.warrant_reviewer_enrolments_are_for_members() SET search_path = pg_catalog, public, pg_temp;
ALTER FUNCTION public.warrant_reviewer_records_are_append_only() SET search_path = pg_catalog, public, pg_temp;

-- -- no role creates a temporary table here by default (N-3: not only when `db-roles` ran) ---------
-- The database's name is not known to a migration, so the statement is built here. Revoking needs
-- the migrator to own the database (or to be a superuser); otherwise PostgreSQL only warns, and the
-- check below refuses the migration.

DO $$
BEGIN
    EXECUTE pg_catalog.format('REVOKE TEMPORARY ON DATABASE %I FROM PUBLIC',
                              pg_catalog.current_database());
END
$$;

-- -- the result, checked in the database ---------------------------------------------------------

DO $$
DECLARE
    v_bad TEXT;
    v_catalogs TEXT;
BEGIN
    SELECT pg_catalog.string_agg(p.oid::pg_catalog.regprocedure::text, ', ' ORDER BY 1) INTO v_bad
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
     WHERE n.nspname = 'public'
       AND p.prokind IN ('f', 'p')
       AND NOT EXISTS (SELECT 1 FROM pg_catalog.pg_depend d
                        WHERE d.classid = 'pg_catalog.pg_proc'::pg_catalog.regclass
                          AND d.objid = p.oid AND d.deptype = 'e')
       AND NOT EXISTS (SELECT 1 FROM pg_catalog.unnest(p.proconfig) c
                        WHERE c = 'search_path=pg_catalog, public, pg_temp');
    IF v_bad IS NOT NULL THEN
        RAISE EXCEPTION '003j: these functions do not name search_path = pg_catalog, public, '
            'pg_temp, so a temporary table could stand in for what they read: %', v_bad;
    END IF;
    SELECT pg_catalog.string_agg(c.relname, '|') INTO v_catalogs
      FROM pg_catalog.pg_class c
     WHERE c.relnamespace = 'pg_catalog'::pg_catalog.regnamespace AND c.relkind IN ('r', 'v', 'm');
    SELECT pg_catalog.string_agg(p.oid::pg_catalog.regprocedure::text, ', ' ORDER BY 1) INTO v_bad
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
     WHERE n.nspname = 'public'
       AND p.prosrc OPERATOR(pg_catalog.~) ('(^|[^[:alnum:]_."])(' || v_catalogs || ')([^[:alnum:]_]|$)');
    IF v_bad IS NOT NULL THEN
        RAISE EXCEPTION '003j: these functions read a system catalog without pg_catalog.: %', v_bad;
    END IF;
    IF EXISTS (SELECT 1
                 FROM pg_catalog.pg_database d,
                      pg_catalog.aclexplode(COALESCE(d.datacl, pg_catalog.acldefault('d', d.datdba))) a
                WHERE d.datname = pg_catalog.current_database()
                  AND a.grantee = 0 AND a.privilege_type = 'TEMPORARY') THEN
        RAISE EXCEPTION '003j: PUBLIC may still create temporary tables in database %; the '
            'migrator must own the database to revoke it', pg_catalog.current_database();
    END IF;
END
$$;
