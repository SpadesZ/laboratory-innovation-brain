"""Apply versioned SQL migrations.

AGT-004 forbids silent schema drift, so this runner is deliberately strict:

**Order is declared, not alphabetical.** ``008_conditions.sql`` must run before
``003_claims_observations_attestations.sql``, because attestations carry a foreign key to a
registered condition schema version. Appendix A's numbering is an index, not an apply order, so
the order lives in ``APPLY_ORDER`` below where it can be read and reviewed.

**Applied migrations are checksummed.** If a file changes after it has been applied, the run
fails. Editing an applied migration is the most common way two environments end up with
divergent schemas while both believing they are up to date.

**Every run checks what the migrations leave** (SEC-007 review of `003j`, N7-1 and N7-4). From
`003j` on, `003j`'s own final check is no longer a one-off: at the end of every run -- also when
nothing is pending -- this runner requires every function in `public` (outside an extension) to
name ``search_path = pg_catalog, public, pg_temp`` and to read system catalogs as
``pg_catalog.<name>``, and PUBLIC to have no TEMPORARY privilege on the database. A database copied
from a template or restored with ``pg_dump``/``pg_restore`` comes back with PUBLIC's TEMP, because
a database's own privileges travel only with ``pg_dump -C`` or ``pg_dumpall``; the run revokes it
(the migrator owns the database) and says so. A function without that search_path is refused
(exit 1), and a migration declared after `003j` that leaves one is rolled back before it is
recorded. See docs/implementation/L1/06-migrate-selfcheck-monitor-roles.zh-TW.md.

**TEMP is taken first** (review of `ab3881f`, R-1). When the ledger already records `003j`, the
run revokes PUBLIC's TEMP right after the ledger table is ensured -- before the rename carry, the
drift check and any pending migration -- so a run refused at any of those steps does not leave it
granted either. (`bootstrap.sh` stops at a refused `migrate.py`, so `db-roles` would not take it.)
Before `003j` is recorded, `003j` itself revokes it. A grant made by another role cannot be removed
by this REVOKE; it is named and refuses the run. ``--status`` does not revoke it.

**The "database :" line names host, port and database only** (review of `ab3881f`): read from the
open connection, so no password is printed whether it came in a URI's userinfo, a ``?password=``
query, a keyword DSN or the environment.

Usage:
    python scripts/migrate.py                 # apply pending
    python scripts/migrate.py --status        # report without changing anything
    python scripts/migrate.py --database-url postgresql://...
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lab_brain.spec import repo_root

#: Apply order. Numbers follow Appendix A; the sequence here reflects real dependencies.
APPLY_ORDER: tuple[str, ...] = (
    "001_actors_projects.sql",
    "002_artifacts_sourceworks.sql",
    # P4 / M0b-1. Extends 002 by moving project scope off the global artifact row
    # (R-7, ADR-0010). Needs 001 for the `projects` and `actors` foreign keys.
    "002a_artifact_occurrences.sql",
    # Before 003: observations and attestations reference condition_schemas(schema_ref).
    "008_conditions.sql",
    "003_claims_observations_attestations.sql",
    "004_relations.sql",
    # P7 / M0b-4. The events half of Appendix A's 005 slot (EPI-003); the transition-policy half
    # lands as 005b. After 003/004: a triggering reference is a foreign key into `attestations`
    # and `relation_judgments`, so those tables must exist first.
    "005a_belief_revision_events.sql",
    # P7 / Phase B. The transition-policy half of the 005 slot (EPI-005). After 005a: it adds the
    # foreign key that makes an event cite a *registered* policy version.
    "005b_transition_policies.sql",
    # P7-fix. Governance hardening found by audit: an admission is a separate path, an event must
    # record the transition its policy governs, a cross-project trigger reference becomes
    # unrepresentable, and an orphan event cannot be written by raw SQL. After 005b: the policy
    # governance trigger reads `transition_policies`.
    "005c_belief_event_governance.sql",
    # P8 / `v3.3-a12`. SPEC-ISSUE-011: the §17.14.1 Decision that authorised a transition, stored
    # with the six §8.2.1 inputs that produced it, plus the event's required back-reference. After
    # 005c: the linkage trigger is named to fire *after* 005c's policy trigger, so a policy
    # mismatch is still reported by the guard that owns it.
    "005d_belief_transition_decisions.sql",
    # After 003: bundle members reference attestations. `a` suffixes mark additions beyond
    # Appendix A's index, whose 001-012 numbers are reserved for the canonical migrations.
    "004a_evidence_bundles.sql",
    # After 004a: makes the bundle tables append-only. Separate from 004a because storability and
    # immutability are distinct guarantees, and 004a shipped without the second one.
    "004b_evidence_bundle_immutability.sql",
    # After 003: the EVI-005 payload triggers attach to observations and attestations.
    "008a_condition_payload_validation.sql",
    # P5 / M0b-2. The cost half of Appendix A's 007 slot (COST-001); the capabilities
    # half lands with VER-002 in M2. Needs 001 for the project and actor foreign keys.
    "007a_cost_ledger.sql",
    # P5-fix / v3.3-a10. Adds §9.4's `token_count` to the three cost tables. Separate from 007a
    # because 007a is applied: an applied migration is checksummed and must not be edited.
    "007b_cost_token_dimension.sql",
    # M1-P2 / OPS-001. Appendix A's whole `006` slot, both halves, which is why this takes the
    # bare number rather than a suffix. After 001 for the `projects` foreign key and nothing
    # else: Jobs and Runs are execution records, not scientific ones, and a dependency on the
    # evidence tables would be a coupling neither §17.16 nor §17.4 declares. Placed here rather
    # than at numeric position because `010a`'s header records that its `job_id` carries no
    # foreign key *because this migration did not exist*; it exists now, and the ordering makes
    # that legible.
    "006_jobs_runs.sql",
    # M1-P4 / OPS-001 repair. Two audit findings against `006`: `job_complete` persisted a
    # SUBSET of §17.4 (seven fields silently replaced by column defaults, so the two stores
    # disagreed about what a Run is), and `add_run` was a second, weaker completion path that
    # permitted a durable Run whose Job did not resolve to it. Separate from `006` because
    # `006` is applied and an applied migration is checksummed.
    "006a_run_completion_integrity.sql",
    # M1 final / OPS-001. The minimum §17.3 ResearchEpisode the exit gate's "delayed mock
    # job resumes EPISODE" needs. Extends 006 because `jobs.episode_id` is the reference it
    # resolves, and turns that column into a checked foreign key. After 006.
    "006b_research_episodes.sql",
    # P6 / M0b-3. The observability third of Appendix A's 010 slot (OPS-003); the review and
    # benchmark halves land with OPS-002 and §17.19.2. After 007a/007b: span cost refs are a
    # foreign key into `cost_entries`.
    "010a_execution_spans.sql",
    # P6-fix. Makes closing a span atomic with its cost refs, and requires a parent span to be in
    # the same trace. Separate from 010a because 010a is applied.
    "010b_execution_span_close_atomicity.sql",
    # P11 / EPI-006. Appendix A's `011_predictions_conflicts.sql` slot, conflict half only --
    # Prediction is a later migration. After 005c: `conflicts.resolution_event_id` is a composite
    # foreign key into `belief_revision_events (event_id, project_id)`, and that UNIQUE came from
    # 005c. After 001: `project_id` references `projects`.
    "011a_conflicts.sql",
    # P11 / EPI-004. §26's M0b row lists "ReviewItem minimum schema" in this range. After 011a:
    # it turns `conflicts.review_id` into a checked composite foreign key and adds the trigger
    # that makes an AUTHORITY_CONFLICT review name a conflict in the same project. A shared
    # foundation with UX-005, which it does NOT discharge -- see the migration header.
    "011b_review_items.sql",
    # P12 / `v3.3-a14`. The P11 audit's P0: a review had to actually resolve before its conflict
    # could close. Adds `review_resolutions` (what §17.19.1's `decision_ref` points at), makes
    # `conflict_close` consult the linked review, and adds the atomic resolve-and-close path.
    # Also completes 011a's immutability and makes 011b's escalation idempotent. After 011b:
    # `decision_ref` becomes a deferred composite foreign key into the new table.
    "011c_review_resolutions.sql",
    # P13 / `v3.3-a14`. The P12 audit's P0: every guard `011c` added lives inside a function, and a
    # writer can decline to call one -- so raw SQL could still commit a terminal review beside an
    # unresolved conflict, or a closed conflict behind a QUEUED review. Moves the whole cross-table
    # invariant to the COMMIT boundary with deferred constraint triggers, which is what lets the one
    # valid operation pass through its necessary intermediate half-state. After 011c: it reads
    # `review_resolutions` and the `decision_ref` reference that migration created.
    "011d_review_conflict_commit_invariant.sql",
    # M0b closure / OPS-002. §14.4's ReviewQueue: capacity, stakes and an SLA/expiry policy, so an
    # uncertain item cannot park in PENDING forever. `011b` shipped `review_items` as a minimum
    # schema with nullable `due_at`/`expires_at` and nothing setting them, and said so. After 011c:
    # it replaces `authority_conflict_escalate` again to price the item from the declared policy,
    # preserving that version's idempotence and one-winner concurrency guarantees unchanged.
    "011e_review_queue_policy.sql",
    # M0b gate / `v3.3-a15` (SPEC-ISSUE-012). An automatically expired ReviewItem had no
    # closure event anyone could author: `v3.3-a14` routes every closure through a
    # BeliefRevisionEvent, and a timeout is not a belief transition. Adds `governance_events`,
    # generalises the closure reference to a typed (kind, id) pair on both
    # `review_resolutions` and `conflicts`, and adds the atomic `review_expire`. After 011e:
    # the GovernanceEvent cites the exact queue policy version the item was priced by.
    "011f_governance_event_closure.sql",
    # M0b gate / `v3.3-a16`. `011f` checks that the Conflict and the ReviewResolution agree on
    # (kind, id); it never loads the referenced GovernanceEvent to ask whether that event was
    # written for *this* review. So a genuine REVIEW_EXPIRY event for review A could be presented
    # as closure proof for review B in the same project -- the `v3.3-a14` substitution, one
    # indirection further out. Binds the event to the exact review, conflict, queue-policy version,
    # policy declarer and executor, requires `declared_by_actor_id` on a REVIEW_EXPIRY, and refuses
    # an inactive executor. After 011f: it extends that migration's commit-boundary invariant
    # rather than adding a second notion of closure validity.
    "011g_governance_event_chain_binding.sql",
    # M1 / UX-005. Adds EXTRACTION_UNCERTAINTY to `review_items.subject_type`. An extension
    # of the vocabulary, not a change to M0b semantics: UX-005 forbids a parallel review
    # surface because ReviewQueue depth is what prices human attention in §14.4.1, so a
    # second queue would consume the same reviewers while being invisible to the planner.
    "011h_review_subject_extraction.sql",
    # M1 final / UX-001, UX-002, UX-003. Appendix A's 012 slot, with its exact slug.
    # `ingestion_items` has NO state column -- §17.22 derives it. After 006b (stage results
    # reference jobs), 010a (spans), 002/002a (artifacts) and 011h (review items).
    "012_ingestion_items_errors.sql",
    # M1 second audit / UX-001, ART-001. Drops one CHECK from 012 that content addressing makes
    # unsatisfiable: identical bytes are the SAME artifact, so a duplicate item's
    # `duplicate_of_artifact_id` necessarily equals its `raw_artifact_id`. Forward-only, because
    # editing an applied file is what the checksum guard exists to catch.
    "012a_duplicate_is_content_identity.sql",
    # M1 third audit / UX-003, §17.24. The row `error_records.technical_detail_ref` points at.
    # A separate table rather than columns, because the default payload is built FROM the error
    # record -- a detail column would put restricted material into the object the untrusted tier
    # is rendered from. After 012 (error_records) and 001 (projects).
    "012b_technical_details.sql",
    # M1-P1 / EVI-010 (`v3.3-a17`). The canonical evidence body. Extends 003 rather than taking
    # Appendix A's 012, which is reserved for `ingestion_items_errors` (UX-001, a later slice).
    # After 002 and 003: foreign keys into `artifacts` and `source_works`, and it is what an
    # Attestation is made from.
    "003a_evidence_units.sql",
    # M1-P1 / EVI-010, ADR-0011. What an index holds about a unit. A SEPARATE migration on
    # purpose: dropping every row for an `index_id` must be expressible without touching
    # `evidence_units`, which is the schema-level form of "rebuilding an index changes no
    # scientific evidence identity". The 'a' extension of Appendix A's 009 `vectors` slot, where
    # EVI-007's dense index will later add columns -- nowhere near 003a. After 003a: the foreign
    # key points from the index to the evidence, never the reverse.
    "009a_retrieval_representations.sql",
    # M1-P1 repair / `v3.3-a18` (SPEC-ISSUE-014, SPEC-ISSUE-015). Splits project scope off the
    # content-derived evidence identity -- the ADR-0010 move one layer down -- and adds the
    # segmentation witness. After 003a and 002a: it backfills occurrences from the column it then
    # drops, and its occurrence trigger checks `artifact_occurrences`.
    "003b_evidence_unit_occurrences.sql",
    # M1-P1 repair / `v3.3-a18`. Consequence of the split: 009a's UNIQUE (unit, index) permitted
    # only one project to index evidence that several may now hold, and its trigger read the
    # column 003b drops. Must run after 003b for both reasons.
    "009b_representation_project_scope.sql",
    # M1-P1 repair / `v3.3-a18`. §17.25's durable-reference clause: the Attestation->EvidenceUnit
    # link existed only as an admission-call parameter, so a reloaded attestation could not name
    # the passage it read. After 003b: the column references `evidence_units` and its trigger
    # reads `evidence_unit_occurrences`.
    "003c_attestation_evidence_unit.sql",
    # M1 final / LLM-001. §17.14 InferenceProvenance, durable and append-only. Extends 003
    # because §17.2's Attestation carries `inference_provenance_id`. After 001 for the
    # project foreign key.
    "003d_inference_provenance.sql",
    # M2 / VER-002, §9.5, §17.18, §10.7. The capabilities half of Appendix A's `007` slot, which
    # `007a`'s header reserved for this milestone. Also carries the license/seat pool the M2 exit
    # gate's "license/resource queue mock" needs, because a seat ceiling enforced in Python is
    # correct for one scheduler and wrong for two -- the same argument `006` makes about duplicate
    # callbacks. After 008 (`conditions_schema_version` is a foreign key into `condition_schemas`)
    # and after 006 (`resource_leases.job_id` references `jobs`).
    "007c_capabilities.sql",
    # M3 / §7.3. `003d` constrained `logical_slot` to M1's function labels, so §7.3's own route
    # slots were unrecordable. Widens the CHECK additively; M1's rows and code are unchanged.
    "003e_model_route_slots.sql",
    # M3 / LLM-002, VER-004/008. The benchmark half of Appendix A's 010 slot: OutcomeSpace and
    # BenchmarkPolicy, both bound field-for-field to §17.19.2. No dependencies beyond 001.
    "010c_outcome_spaces_benchmark_policies.sql",
    # M3 / EPI-001, SRC-002, LLM-002. The Hypothesis certificate, competing sets, Position,
    # CritiqueReport and the debate record. After 006b (episodes), 004a (bundles), 003d
    # (inference provenance): every one of them is referenced by a foreign key.
    "005e_hypotheses_and_debate.sql",
    # M3 / EPI-001, VER-006, SRC-002. The Prediction half of Appendix A's 011 slot, and the
    # belief-revision guard for certificates admitted through M3's gate. After 010c (outcome
    # spaces), 005e (hypotheses, critiques) and 005a (the events it guards).
    "011i_predictions.sql",
    # M3 / SRC-003. PriorArtSearchRecord and NoveltyAssessment. After 006b (episodes) and 005e,
    # whose episode-in-project trigger function it reuses.
    "002b_prior_art_search.sql",
    # M3 / EPI-001 -- closes R-12. Re-keys `hypotheses` on (project_id, hypothesis_id), M0b's
    # identity for a history, and makes every belief event name an admitted hypothesis of its own
    # project. After 011i, whose two functions it replaces with project-scoped lookups.
    "011j_belief_event_targets.sql",
    # M4 / VER-001, VER-005. SelectionPolicy and VerificationPlan (§9.6, §17.14.1). After 006b
    # (episodes) and 005e, whose episode-in-project trigger function it reuses.
    "011k_verification_plans.sql",
    # M4 / EPI-002. FailureAnalysis and CandidateHeuristic, with the Run/Artifact trace in SQL.
    # After 011j (hypotheses keyed on the pair), 006 (runs), 003 (observations, attestations),
    # 004 and 005a (relations and the events that cite them).
    "011l_failure_analyses.sql",
    # M5 / GH-001, GH-002, GH-003. External snapshots and their lifecycle, and GH-003's guards on
    # attestations and source works. In Appendix A's 002 slot (artifacts / source works); applied
    # last because its attestation guard reads source_works and it references actors, projects and
    # artifacts only.
    "002c_external_snapshots.sql",
    # M5 / GH-002. Access scopes, and the guard that a snapshot was read under its own project's
    # scope. After 002c, whose table it guards and whose append-only function it reuses.
    "002d_external_access_scopes.sql",
    # M5 / GH-002, upgrade safety. Quarantines every pre-existing snapshot whose project and access
    # scope cannot be proven coherent, and keeps quarantined material out of use. After 002d, whose
    # scope table it reads, and after 003/004/004a/005a, whose tables it guards.
    "002e_external_snapshot_quarantine.sql",
    # Product vertical / episode continuation. The research runs of an episode: the opener
    # binding, one live run, one reasoning history. After 006b (episodes), 005e (hypothesis sets
    # and `m3_episode_is_in_project`), 001 (actors, projects) and 002 (artifacts).
    "012c_research_runs.sql",
    # Research workspace (web). The report each finished research run returned, bound to its
    # run. After 012c (research_runs) and 006b/001 (episodes, projects).
    "012d_research_run_reports.sql",
    # Research workspace V2. Model connections (credential references only), health, models,
    # capability probes, locks, runtimes and slot bindings. After 001 (actors).
    "012e_llm_runtime.sql",
    # Research workspace V2, closure. Deployment LLM administration apart from project egress
    # authorization; LOCAL may name the Docker host. After 012e (llm_*) and 001 (actors,
    # projects, memberships).
    "012f_llm_authority.sql",
    # Research data intake: the material kind a researcher declared for a file added outside a
    # research run, bound to its ingestion item. After 012 (ingestion_items) and 001.
    "012g_research_data_declarations.sql",
    # A pasted model-provider key kept in this deployment's credential directory: the reference
    # `file:lab-brain/llm/<uuid>` beside env: and wincred:. After 012e (llm_connections).
    "012h_llm_credential_directory.sql",
    # An ENABLED model connection reaches another host over https:// only; plaintext http:// only
    # on this machine (NOT VALID: older rows are refused where they are used). After 012f (the
    # this-machine host list it repeats).
    "012i_llm_transport.sql",
    # A provider reached but too slow for the call's deadline is TIMEOUT, not UNREACHABLE. After
    # 012e (llm_connection_health).
    "012j_llm_timeout_outcome.sql",
    # A debate that failed before admitting a hypothesis set is retried in the same episode: the
    # opening run's admitted statements by reference, and the set recorded once by whichever run
    # debated it. After 012c (research_runs) and 001 (attestations).
    "012k_research_debate_retry.sql",
    # What a capability probe demanded (ROLE_HYPOTHESIS: the minimum it asked for) and an
    # append-only record of every lock a model has had. After 012e (llm_capability_probes,
    # llm_models).
    "012l_llm_qualification.sql",
    # The qualification-semantics digest each capability probe ran under; a lock counts only probes
    # run under the digest in force. After 012l (llm_capability_probes.parameters).
    "012m_llm_probe_semantics.sql",
    # Every admitted hypothesis designates a typed falsifier: its own CONTRADICTS predictions,
    # checked at its genesis event. After 011j (the genesis function it restates) and 011i
    # (predictions).
    "012n_typed_falsifier.sql",
    # Causal Warrant Gate: the policy flag, DIAGNOSTIC_WARRANT reviews and their grants, the
    # WARRANT_GRANT closure kind, and the warrants a confirmation names. After 011f (closure
    # kinds), 011h (review subjects), 011l (failure_analyses) and 005b (transition_policies).
    "012o_causal_warrant_gate.sql",
    # Causal Warrant Gate V1.1: signed answers under authority-enrolled reviewer keys, the
    # registered declaration sets and the confirmation rule for every writer, and flags on
    # recorded conclusions. After 012o (grants, warrant refs) and 011a (conflicts).
    "012p_causal_warrant_gate_v1_1.sql",
    # The research question's classification on every research run, carried by every
    # continuation. After 012c/012k (research_runs).
    "012q_question_classification.sql",
    # A relation's invalidation is final and keeps its author; relations are never deleted.
    # After 012o (whose immutability rule it restates).
    "012r_relation_invalidation.sql",
    # Every scientific reference resolves within its own project: observations, attestations,
    # relation support, bundle members, heuristic sources. After 012r and every table it names.
    "012s_project_scoped_provenance.sql",
    # Accounts: sign-in, two system roles, states, sessions, single-use tokens and the
    # append-only account and administrator-access records. After 012s.
    "012u_accounts.sql",
    # Verify first: a password only on an account whose address is confirmed. After 012u.
    "012v_password_after_verification.sql",
    # The last active administrator under concurrency; a session's bounds for every writer.
    "012w_account_races_and_sessions.sql",
    # A debate record's reliability: its policy, every reply attempt, the coverage review. After
    # 005e (debate_records).
    "012x_debate_reliability.sql",
    "012y_exploratory_screening.sql",
    # A fail-closed refusal is recorded as REFUSED (ADR-0015). After 012y.
    "012z_screening_fail_closed.sql",
    # Screened bytes cannot SUPPORT under another backend, parameter or capability. After 012z.
    "011m_screening_repeat_by_content.sql",
    # A research run declares its origin; a signed-in person's names its session's audit ref.
    "011n_research_session_provenance.sql",
    # A post-screening SUPPORTS is judged on its source AND every observation it cites. After 011n.
    "011o_screening_guard_reads_the_cited_basis.sql",
    # Post-screening support must be prospective in time and kind, not only in row time. After 011o.
    "011p_screening_support_is_prospective_in_time.sql",
    # A web-started run carries a signed interaction statement bound to its row. After 011p.
    "011q_research_interaction_attestation.sql",
    # A monetary ceiling reserved atomically before every metered model request. After 011q.
    "011r_llm_spend_ceiling.sql",
    # Budgets, prices and circuits belong to an Owner role; the services only reserve. After 011r.
    "011t_llm_spend_administration.sql",
    # Account role, status and membership changes leave a chained audit row. After 011t.
    "011u_account_change_audit.sql",
    # Post-screening support needs declared, pre-registered, new-lineage evidence. After 011u.
    "011s_prospective_evidence_authorization.sql",
    # A model server on this machine is not presumed free: exact free declarations only, and a
    # declared-free endpoint that answers like a paid proxy loses its exemption. After 011s.
    "011v_llm_spend_local_is_not_free.sql",
    # A verification authorization is signed by its person under an authorizer key a pinned
    # review authority enrolled; rule (l) admits only the signed frame. After 011v.
    "011w_signed_verification_authorizations.sql",
    # G0 F2: a transition policy is registered by the schema owner only (a BEFORE INSERT guard on
    # 005b's table, the 011s boundary); rows already registered are untouched. After 011w.
    "011x_transition_policies_are_the_owners.sql",
    # G0 R-2: a diagnostic declaration set is registered by the schema owner only (the 011x guard
    # on 012p's table, which the SQL confirmation rule reads); rows already there untouched.
    "011y_diagnostic_declaration_sets_are_the_owners.sql",
    # G0 T-2: a belief decision and its event are written through the migrator's gate, which checks
    # the snapshot against the database (conflicts, relations, matches, classes, independence) and
    # bounds the writer's times; the read-time checks stay. After 011y.
    "011z_belief_transitions_are_written_through_a_gate.sql",
    # G0 T-3 / T-2(d): the schema owner's append-only quarantine of a policy, a declaration set or
    # a belief event that may no longer decide anything; the row it names is kept unchanged, and
    # `diagnostic_declarations` leaves a quarantined set out. After 011z and 012p.
    "012t_owner_quarantine.sql",
    # G0 R-4: a review-queue policy (whose declaring person every automatic expiry is attributed
    # to) is written by the schema owner only; rows already there untouched. After 011f.
    "010d_review_queue_policies_are_the_owners.sql",
    # G0 round 5: one definition of a belief event that counts -- the owner's quarantine (012t)
    # and the stored external-snapshot selection (002e) -- read by every SQL reader of a belief
    # history (cwg_state, 011l, 012o, 012n's competing set, the 011z gate) and by the Python
    # projection; the gate bounds independence by the product's own count. After 012t and 010d.
    "005f_one_definition_of_a_counted_belief_event.sql",
    # G0 round 5, Q8 (time sources): an automatic review expiry is not dated after the database
    # clock (plus the 011z skew); a trigger on the governance event it writes. After 005f.
    "010e_review_expiry_is_judged_at_the_database_clock.sql",
    # G0 T-1 prototype: owner-enrolled measurement signing keys, database-issued nonces per job,
    # relayed runner signatures (verified by the readers in Python). After 010e.
    "003f_measurement_provenance.sql",
    # G0 round 6, T-1r: measurement provenance in SQL -- the owner's mode, the owner-run
    # verifier's verdicts, and the SQL readers (cwg_evidence, belief_replay, the 011z snapshot
    # check) applying the rule the Python reader applies. After 003f and 005f.
    "003g_measurement_provenance_in_sql.sql",
    # G0 round 6, Q-r: a new external-snapshot quarantine (which demotes beliefs since 005f) is
    # the schema owner's decision, recorded with the deciding person and why. After 002e, 005f.
    "002f_external_snapshot_quarantine_is_decided_by_the_owner.sql",
    # G0 round 6, Q-x: quarantined external evidence counts nowhere -- an event whose decision
    # counted a relation resting on it is excluded (005f's view), and no reader admits such a
    # relation (cwg_evidence, the 011z snapshot check, SqlRelationStore). After 003g and 002f.
    "005g_quarantined_evidence_counts_nowhere.sql",
    # G0 round 6, C-1: the confirmation path's single-row picks (cwg_bound_class, the candidate's
    # own declaration, the recorded class name) break text ties byte-wise, as Python does.
    "005h_counted_readers_break_ties_bytewise.sql",
    # G0 round 7, T-1s/V-1/V-2: one automated verifier, enrolled once by the Owner, judges every
    # signed record (measurement, verification authorization, reviewer answer); every SQL reader
    # counts a signed record only on its VERIFIED verdict (signature_verdict). After 005h.
    "003h_automated_signature_verifier.sql",
    # G0 safety (SEC-007 privilege review 13, F-1/F-2): every SECURITY DEFINER function and every
    # function that names a search_path searches pg_temp last, and the functions that read a
    # system catalog name it pg_catalog.<name>. Last: it redefines functions from 011u to 003h.
    "003i_search_path_ends_with_pg_temp.sql",
    # G0 safety (SEC-007 review of 003i, N-1/N-3): every other function in `public` names
    # `pg_catalog, public, pg_temp` too, and PUBLIC's TEMPORARY privilege on the database is revoked
    # here rather than only by `db-roles`. Last: it alters every function the migrations create.
    "003j_every_function_names_its_search_path.sql",
)

#: From this migration on, every run checks what the migrations leave (review of `003j` N7-1, N7-4).
SELF_CHECK_FROM = "003j_every_function_names_its_search_path.sql"

#: `003j`'s final check, run by every run. Functions in `public` (outside an extension) that do not
#: name the safe search_path: they would run under the caller's, and a caller's path that does not
#: name `pg_temp` searches the session's temporary tables first.
_FUNCTIONS_WITHOUT_THE_SAFE_SEARCH_PATH = """
SELECT p.oid::pg_catalog.regprocedure::text
  FROM pg_catalog.pg_proc p
  JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
 WHERE n.nspname = 'public'
   AND p.prokind IN ('f', 'p')
   AND NOT EXISTS (SELECT 1 FROM pg_catalog.pg_depend d
                    WHERE d.classid = 'pg_catalog.pg_proc'::pg_catalog.regclass
                      AND d.objid = p.oid AND d.deptype = 'e')
   AND NOT EXISTS (SELECT 1 FROM pg_catalog.unnest(p.proconfig) c
                    WHERE c = 'search_path=pg_catalog, public, pg_temp')
 ORDER BY 1
"""

#: `003j`'s final check: functions in `public` that name a system catalog without `pg_catalog.`.
_FUNCTIONS_READING_A_CATALOG_UNQUALIFIED = """
WITH catalogs AS (
    SELECT pg_catalog.string_agg(c.relname, '|') AS names
      FROM pg_catalog.pg_class c
     WHERE c.relnamespace = 'pg_catalog'::pg_catalog.regnamespace AND c.relkind IN ('r', 'v', 'm')
)
SELECT p.oid::pg_catalog.regprocedure::text
  FROM pg_catalog.pg_proc p
  JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
 CROSS JOIN catalogs
 WHERE n.nspname = 'public'
   AND p.prosrc OPERATOR(pg_catalog.~)
       ('(^|[^[:alnum:]_."])(' || catalogs.names || ')([^[:alnum:]_]|$)')
 ORDER BY 1
"""

#: `003j`'s final check: who granted PUBLIC the TEMPORARY privilege on this database, if anyone.
#: A NULL ACL is the default, in which PUBLIC has TEMP -- what a template copy or a restore leaves.
_PUBLIC_TEMP_GRANTORS = """
SELECT pg_catalog.pg_get_userbyid(a.grantor)
  FROM pg_catalog.pg_database d,
       pg_catalog.aclexplode(COALESCE(d.datacl, pg_catalog.acldefault('d', d.datdba))) a
 WHERE d.datname = pg_catalog.current_database()
   AND a.grantee = 0 AND a.privilege_type = 'TEMPORARY'
 ORDER BY 1
"""

_BOOTSTRAP = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    filename    TEXT PRIMARY KEY,
    checksum    TEXT NOT NULL,
    applied_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    apply_index INTEGER NOT NULL
);
"""


@dataclass(frozen=True)
class RenamedMigration:
    """Where an applied migration moved to, and what its ledger row must already say.

    ``expected_old_checksum`` is what the file hashed to **when it was applied under the old
    name**. It is written out literally rather than computed from the file on disk: computing it
    would make the check tautological, since the whole point is to detect a file that no longer
    matches what ran.
    """

    new_filename: str
    expected_old_checksum: str


@dataclass(frozen=True)
class Migration:
    filename: str
    path: Path
    sql: str

    @property
    def checksum(self) -> str:
        return hashlib.sha256(self.sql.encode("utf-8")).hexdigest()


#: Migrations renamed AFTER being applied somewhere.
#:
#: A rename is a real event and pretending it did not happen is how two environments end up with
#: different schemas while both report themselves up to date. Deleting the old ledger row would make
#: the renamed file look pending and re-run it -- here that means `CREATE TABLE
#: artifact_occurrences` against a database that already has it. Editing the row silently would
#: leave no trace that the rename occurred.
#:
#: A RENAME MOVES THE FILENAME AND NOTHING ELSE. `expected_old_checksum` is the checksum of the file
#: **as it was applied under the old name**, and the carry refuses unless the ledger matches it
#: exactly. The first version of this took the *current* file's checksum and wrote that into the
#: ledger, which meant a rename that also edited the migration would launder the edit past the
#: drift check -- the one guard that exists to catch exactly that. The carry now preserves the
#: recorded checksum, so an edited file still fails drift afterwards, as it should.
#:
#: Entries are permanent. Removing one would make the rename invisible to a database that has not
#: yet seen it, which is the same failure one release later.
RENAMED: dict[str, RenamedMigration] = {
    # P4 / M0b-1. `005` is reserved by Appendix A for epistemic events and transition policies;
    # artifact occurrences extend 002. Caught by tests/spec/test_migration_numbering.py, which now
    # fails on any bare-numbered migration whose slug disagrees with Appendix A.
    #
    # The file is byte-identical to what was applied under the old name -- deliberately, so this is
    # a pure rename. The explanation of *why* it was renamed lives in ADR-0010 and in the numbering
    # test, not in the migration, because editing an applied migration to document its own rename is
    # the thing this mechanism must not normalise.
    "005_artifact_occurrences.sql": RenamedMigration(
        new_filename="002a_artifact_occurrences.sql",
        expected_old_checksum=("7e47e2fd8cf75a7aaab30de8c220f3bb9b5dcfb422ec77af6e4c384da2b91030"),
    ),
}


class MigrationError(RuntimeError):
    pass


def migrations_dir() -> Path:
    return repo_root() / "migrations"


def load_migrations() -> tuple[Migration, ...]:
    directory = migrations_dir()
    on_disk = {path.name for path in directory.glob("*.sql")}
    declared = set(APPLY_ORDER)

    undeclared = sorted(on_disk - declared)
    if undeclared:
        raise MigrationError(
            f"migration files exist but are not in APPLY_ORDER: {undeclared}. "
            "Dependency order must be explicit -- add them deliberately."
        )
    missing = sorted(declared - on_disk)
    if missing:
        raise MigrationError(f"APPLY_ORDER names missing files: {missing}")

    return tuple(
        Migration(
            filename=name,
            path=directory / name,
            sql=(directory / name).read_text(encoding="utf-8"),
        )
        for name in APPLY_ORDER
    )


def _carry_renames(connection: object, migrations: tuple[Migration, ...]) -> list[str]:
    """Move ledger rows for migrations renamed after they were applied. See ``RENAMED``.

    Moves the filename and **preserves the recorded checksum**, so a rename cannot launder an edit
    to an applied migration past the drift check that runs immediately after.

    Fails closed on anything unexpected: a ledger checksum that does not match what was declared to
    have been applied, both names present at once, or a target missing from APPLY_ORDER. Idempotent
    -- a row is only moved when the old name is present and the new one is not.
    """
    by_name = {migration.filename: migration for migration in migrations}
    moved: list[str] = []
    for old_name, rename in RENAMED.items():
        new_name = rename.new_filename
        rows = connection.execute(  # type: ignore[attr-defined]
            "SELECT filename, checksum FROM schema_migrations WHERE filename IN (%s, %s)",
            (old_name, new_name),
        ).fetchall()
        recorded = {str(row[0]): str(row[1]) for row in rows}
        if old_name not in recorded:
            continue
        if new_name in recorded:
            raise MigrationError(
                f"ledger holds both {old_name!r} and {new_name!r}; a rename left two rows for one "
                "migration and this cannot be resolved automatically"
            )
        if new_name not in by_name:
            raise MigrationError(
                f"{old_name!r} was renamed to {new_name!r}, which is not in APPLY_ORDER"
            )
        actual = recorded[old_name]
        if actual != rename.expected_old_checksum:
            raise MigrationError(
                f"refusing to carry {old_name!r} -> {new_name!r}: the ledger records checksum "
                f"{actual}, but the rename declares {rename.expected_old_checksum}. Either the "
                "migration was edited after it was applied, or this database ran a different "
                "version of it. A rename moves a filename; it must not overwrite history."
            )
        connection.execute(  # type: ignore[attr-defined]
            "UPDATE schema_migrations SET filename = %s WHERE filename = %s",
            (new_name, old_name),
        )
        connection.commit()  # type: ignore[attr-defined]
        moved.append(f"{old_name} -> {new_name}")
    return moved


def function_problems(connection: object) -> list[str]:
    """What `003j`'s final check refuses among the functions, one line each; empty when none.

    Run at the end of every run, and before a migration declared after `003j` is recorded.
    """
    problems: list[str] = []
    unsafe = [
        str(row[0])
        for row in connection.execute(  # type: ignore[attr-defined]
            _FUNCTIONS_WITHOUT_THE_SAFE_SEARCH_PATH
        ).fetchall()
    ]
    if unsafe:
        problems.append(
            "these functions in public do not name search_path = pg_catalog, public, pg_temp, so "
            "a temporary table could stand in for what they read: " + ", ".join(unsafe) + ". "
            "Write a new migration that gives each one that search_path (ALTER FUNCTION ... SET "
            "search_path = pg_catalog, public, pg_temp, or SET it in CREATE OR REPLACE FUNCTION)."
        )
    unqualified = [
        str(row[0])
        for row in connection.execute(  # type: ignore[attr-defined]
            _FUNCTIONS_READING_A_CATALOG_UNQUALIFIED
        ).fetchall()
    ]
    if unqualified:
        problems.append(
            "these functions in public read a system catalog without pg_catalog.: "
            + ", ".join(unqualified)
            + ". Name it pg_catalog.<catalog> in a new migration."
        )
    return problems


def public_temp_grantors(connection: object) -> list[str]:
    """The roles that granted PUBLIC the TEMPORARY privilege on this database (none: empty)."""
    return [
        str(row[0])
        for row in connection.execute(_PUBLIC_TEMP_GRANTORS).fetchall()  # type: ignore[attr-defined]
    ]


def revoke_public_temp(connection: object) -> tuple[list[str], list[str]]:
    """Take TEMPORARY on this database from PUBLIC, as `003j` did, when it is granted again.

    Returns (who had granted it, who still has it granted after the revoke); a grantor in both
    lists was not removed. A database copied from a template or restored with pg_dump/pg_restore
    comes back with the default ACL, in which PUBLIC has TEMP; `003j` is already in its ledger, so
    nothing else would take it away. The migrator owns the database (or is a superuser), so its
    REVOKE removes the owner's grant. A grant made by another role stays -- PostgreSQL only warns
    -- and is reported, not guessed at.
    """
    before = public_temp_grantors(connection)
    if not before:
        return [], []
    (database,) = connection.execute(  # type: ignore[attr-defined]
        "SELECT pg_catalog.quote_ident(pg_catalog.current_database())"
    ).fetchone()
    connection.execute(f"REVOKE TEMPORARY ON DATABASE {database} FROM PUBLIC")  # type: ignore[attr-defined]
    connection.commit()  # type: ignore[attr-defined]
    return before, public_temp_grantors(connection)


def take_public_temp(connection: object) -> tuple[list[str], list[str]]:
    """Revoke PUBLIC's TEMP on this database; returns (what was done, what refuses the run).

    Says "revoked" only for the grants the REVOKE actually removed (review of `ab3881f`, R-5): a
    grant made by another role stays -- PostgreSQL only warns -- and is reported as refusing the
    run, never as revoked.
    """
    done: list[str] = []
    refused: list[str] = []
    (database,) = connection.execute(  # type: ignore[attr-defined]
        "SELECT pg_catalog.current_database()"
    ).fetchone()
    before, after = revoke_public_temp(connection)
    removed = [grantor for grantor in before if grantor not in after]
    if removed:
        done.append(
            f"revoked  TEMPORARY ON DATABASE {database} FROM PUBLIC (granted by "
            f"{', '.join(removed)}; 003j had revoked it, and a database's own privileges do not "
            "travel with a template copy or a pg_dump/pg_restore)"
        )
    if after:
        refused.append(
            f"PUBLIC may still create temporary tables in database {database} (granted by "
            f"{', '.join(after)}); this migrator's REVOKE did not remove that grant: "
            f"revoke it as that role (REVOKE TEMPORARY ON DATABASE {database} FROM PUBLIC "
            "GRANTED BY ...), or run the migrations as the database's owner"
        )
    return done, refused


def self_check(connection: object, *, revoke: bool) -> tuple[list[str], list[str]]:
    """`003j`'s final check, at the end of every run (review of `003j` N7-1, N7-4).

    Returns (what was done, what refuses the run). TEMP is taken from PUBLIC before the functions
    are checked, on its own and committed, so a run the function check refuses does not leave it
    granted. ``main`` also takes it at the start of a run whose ledger records `003j` (R-1), before
    the rename carry, the drift check and the pending migrations, so a run refused at one of those
    does not leave it granted either; this second call then normally finds nothing to revoke. A
    grant made by another role is not removed by the REVOKE and refuses the run. With
    ``revoke=False`` (``--status``) nothing is changed: a PUBLIC TEMP grant is reported as what
    the next run will revoke.
    """
    done: list[str] = []
    refused: list[str] = []
    (database,) = connection.execute(  # type: ignore[attr-defined]
        "SELECT pg_catalog.current_database()"
    ).fetchone()
    if revoke:
        done, refused = take_public_temp(connection)
    else:
        grantors = public_temp_grantors(connection)
        if grantors:
            done.append(
                f"PUBLIC may create temporary tables in database {database} (granted by "
                f"{', '.join(grantors)}); a run without --status revokes it"
            )
    refused.extend(function_problems(connection))
    return done, refused


def database_url(explicit: str | None) -> str:
    url = explicit or os.environ.get("LAB_BRAIN_DATABASE_URL")
    if not url:
        raise MigrationError(
            "no database URL. Pass --database-url or set LAB_BRAIN_DATABASE_URL (see .env.example)."
        )
    return url


def connection_target(connection: object) -> str:
    """``host:port/dbname`` of an open connection, for the "database :" line.

    Read from the connection, not from the string it was opened with, so that no password is
    printed whichever form carried it: a URI's userinfo, a ``?password=`` query, a keyword DSN
    (``password=...``) or ``PGPASSWORD``. The user name is left out too.
    """
    info = connection.info  # type: ignore[attr-defined]
    return f"{info.host}:{info.port}/{info.dbname}"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-url", default=None)
    parser.add_argument(
        "--status", action="store_true", help="report state without applying anything"
    )
    args = parser.parse_args(argv)

    try:
        migrations = load_migrations()
        url = database_url(args.database_url)
    except MigrationError as exc:
        print(f"FAIL  {exc}")
        return 1

    try:
        import psycopg
    except ImportError:
        print("FAIL  psycopg is not installed; install with the 'postgres' extra")
        return 1

    with psycopg.connect(url, autocommit=False) as connection:
        connection.execute(_BOOTSTRAP)
        connection.commit()

        # TEMP first (review of `ab3881f`, R-1): once `003j` is recorded, a run refused below --
        # rename carry, drift, a failing migration -- must not leave PUBLIC's TEMP granted on a
        # copied or restored database. Only takes a privilege away; `--status` does not revoke.
        temp_refused: list[str] = []
        if not args.status and (
            connection.execute(
                "SELECT 1 FROM schema_migrations WHERE filename = %s", (SELF_CHECK_FROM,)
            ).fetchone()
            is not None
        ):
            temp_done, temp_refused = take_public_temp(connection)
            for line in temp_done:
                print(f"  {line}")

        def refuse(message: str) -> int:
            print(f"FAIL  {message}")
            for line in temp_refused:
                print(f"FAIL  self-check: {line}")
            return 1

        try:
            carried = _carry_renames(connection, migrations)
        except MigrationError as exc:
            connection.rollback()
            return refuse(str(exc))
        for line in carried:
            print(f"  renamed  {line}")

        applied = {
            str(row[0]): str(row[1])
            for row in connection.execute(
                "SELECT filename, checksum FROM schema_migrations"
            ).fetchall()
        }

        # A changed checksum means an applied migration was edited. Two environments would now
        # have different schemas while both reporting themselves up to date (AGT-004).
        drifted = [
            migration.filename
            for migration in migrations
            if migration.filename in applied and applied[migration.filename] != migration.checksum
        ]
        if drifted:
            return refuse(
                "applied migrations have been modified on disk: "
                f"{drifted}\n      Write a new migration instead of editing an applied one."
            )

        pending = [m for m in migrations if m.filename not in applied]

        print(f"database : {connection_target(connection)}")
        print(f"declared : {len(migrations)}")
        print(f"applied  : {len(applied)}")
        print(f"pending  : {len(pending)}")

        checked_from = next(
            (i for i, m in enumerate(migrations) if m.filename == SELF_CHECK_FROM), len(migrations)
        )

        if args.status:
            for migration in migrations:
                mark = "applied" if migration.filename in applied else "PENDING"
                print(f"  {mark:>7}  {migration.filename}")
            if SELF_CHECK_FROM not in applied:
                return 0
            notes, refused = self_check(connection, revoke=False)
            for line in notes:
                print(f"  {line}")
            for line in refused:
                print(f"FAIL  self-check: {line}")
            return 1 if refused else 0

        for index, migration in enumerate(migrations):
            if migration.filename in applied:
                continue
            try:
                connection.execute(migration.sql)  # type: ignore[arg-type]
                if index > checked_from:
                    # A migration after `003j` that leaves a function without the safe search_path
                    # is rolled back here, before it is recorded (review of `003j` N7-4).
                    problems = function_problems(connection)
                    if problems:
                        raise MigrationError("refused, nothing recorded: " + " ".join(problems))
                connection.execute(
                    "INSERT INTO schema_migrations (filename, checksum, apply_index) "
                    "VALUES (%s, %s, %s)",
                    (migration.filename, migration.checksum, index),
                )
                connection.commit()
            except Exception as exc:
                connection.rollback()
                return refuse(f"{migration.filename}: {exc}")
            print(f"  applied  {migration.filename}")

        # Every run, not only one that applied something (review of `003j` N7-1, N7-4).
        done, refused = self_check(connection, revoke=True)
        for line in done:
            print(f"  {line}")
        if refused:
            for line in refused:
                print(f"FAIL  self-check: {line}")
            return 1
        print(
            "self-check: every function in public names search_path = pg_catalog, public, "
            "pg_temp; PUBLIC has no TEMPORARY on this database"
        )

    print("migrations up to date" if not pending else f"applied {len(pending)} migration(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
