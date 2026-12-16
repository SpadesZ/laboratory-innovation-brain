# SAI 3.5 — Change register (D-NNN → S35 identifiers)

Version: `3.5.0-master-candidate.11`. Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`.
Authority: informative record, enforced by the [candidate checker](check_candidate.py): every
retired `D-NNN` appears here, every new identifier it names is registered, and the counts below are
recomputed from this table and the [registry](normative-statements.yaml).

## 1. Identifier scheme

SAI 3.5 requirements are named `S35-<AREA>-NNN` (three digits), for example `S35-GOV-001`. The
prefix `S35-` cannot be confused with SAI 3.4's Owner decisions `D-01`…`D-08` (two digits), with
SAI 3.3 requirement families (`EPI-001`, `SEC-002`, …), with SAI 3.4 obligations (`ASM-001`…`ASM-018`)
or with the retired candidate IDs `D-001`…`D-046`. Planned tests are `T-S35-<AREA>-NNN`. Areas:

| Area | Section of [SAI 3.5](../SAI_3.5.md) | Scope |
|---|---|---|
| GOV | §3.1 | Governance of this specification |
| LIFE | §3.2 | Research lifecycle |
| PROB | §3.3 | Problem discovery |
| HYP | §3.4 | Hypotheses and epistemic stages |
| MECH | §3.5 | Mechanism space |
| REF | §3.6 | Research Reframing |
| SEL | §3.7 | Competing explanations and experiment selection |
| MOD | §3.8 | Physical model construction |
| SIM | §3.9 | Licensed simulation on internal workers |
| VAL | §3.10 | Sweeps, convergence, uncertainty, refinement and physical validation |
| LOOP | §3.11 | Discovery–Validation feedback loop |
| CWG | §3.12 | Confirmation authority |
| REG | §3.13 | Prospective registration and the research envelope |
| NOV | §3.14 | Novelty and prior art |
| EVI | §3.15 | Evidence, provenance, independence and contamination |
| RPT | §3.16 | Reports and researcher experience |
| AUTO | §3.17 | Production autonomy without external coding agents |
| SEC | §3.18 | Identity, permissions, autonomy levels and Owner authority |
| COST | §3.19 | Cost governance |
| GD | §3.20 | G-D acceptance |
| CMP | §3.21 | Matched-budget comparison |
| COM | §3.22 | Commercial route and long-term positioning (candidate.7) |
| DOM | §3.23 | Domain-agnostic engine and extension contract (candidate.7) |
| MET | §3.24 | Scientific evaluation metrics (proposed) (candidate.7) |
| PRD | §3.25 | Product positioning and commercial validation (candidate.7) |
| UXP | §3.26 | User experience and screens (candidate.7) |
| FEN | §3.27 | Front-end engineering (candidate.7) |
| BEN | §3.28 | Back-end engineering and API (candidate.7) |
| NFR | §3.29 | Non-functional requirements and operations (candidate.7) |
| QAB | §3.30 | Quality assurance (candidate.7) |

The retired `D-001`…`D-046` keep their historical meaning in the superseded
[discovery candidate](../SAI_3.5_Discovery_Candidate.md). No runtime code, test or report may use
them. Roadmap phases are `P35-0`…`P35-9` (the earlier `D0`…`D6` phase names are retired too).

## 2. Summary

| Action | Old requirements | Meaning |
|---|---|---|
| kept | 19 | meaning unchanged; new identifier, at most editorial wording |
| refined | 19 | same obligation, made precise or extended; one new identifier |
| split | 5 | one old requirement became two or more requirements with separate tests |
| merged | 2 | two or more old requirements became one |
| replaced | 1 | superseded by a requirement with a different scope |
| removed | 0 | dropped with a reason; no successor |

Totals: **46 old requirements → 239 SAI 3.5 requirements.** 50 identifiers carry
old content (one per kept or refined requirement, one or more per split, one per merge or
replacement); **189 requirements are new**. The count was not preserved: requirements were
split, merged or added wherever an external implementation agent needed a separate, testable
obligation.

## 3. Old → new

| Old | Old key | Action | New | Reason |
|---|---|---|---|---|
| D-001 | `candidate.additive` | refined | S35-GOV-001 | States precedence (inherited text wins until activation), the spec-issue register and a byte-identity acceptance test with no exception. |
| D-002 | `vision.target` | replaced | S35-GOV-002 | Replaced by the twelve-capability target CAP-01..CAP-12, each mapped to requirements and gates. |
| D-003 | `vision.claim_discipline` | refined | S35-GOV-004 | Extends the rule to every capability claim, names evidence paths at commits, and adds the synthetic-benchmark rule. |
| D-004 | `vision.novelty_falsifiability` | split | S35-HYP-002, S35-NOV-001 | Falsifiability and mechanistic admission go to S35-HYP-002; prior-art bounding goes to S35-NOV-001; novelty classes are new in S35-NOV-002. |
| D-005 | `e2e.chain` | refined | S35-LIFE-001 | Binds to the lifecycle appendix stage list, adds campaign binding and a fault-injection acceptance test; campaign states are new (S35-LIFE-002). |
| D-006 | `autonomy.no_external_coding_agent` | split | S35-AUTO-001, S35-AUTO-002 | Runtime independence with its acceptance check (S35-AUTO-001) and static deployment composition audit (S35-AUTO-002); safe out-of-envelope stop is new (S35-AUTO-003). |
| D-007 | `e2e.literature` | kept | S35-NOV-003 | Meaning unchanged; moved to the novelty and prior-art area under a new ID. |
| D-008 | `e2e.model_from_scratch` | split | S35-MOD-001, S35-MOD-002 | From-scratch construction (S35-MOD-001) and the governed typed operation catalog (S35-MOD-002); model qualification is new (S35-MOD-003). |
| D-009 | `e2e.licensed_internal_workers` | split | S35-SIM-001, S35-SIM-002 | Governed licensed execution (S35-SIM-001) and per-product, per-worker qualification (S35-SIM-002); worker contract is new (S35-SIM-003). |
| D-010 | `e2e.sweeps` | kept | S35-VAL-001 | Meaning unchanged; new ID. |
| D-011 | `e2e.convergence` | kept | S35-VAL-002 | Meaning unchanged; new ID. |
| D-012 | `e2e.refinement` | kept | S35-VAL-004 | Meaning unchanged; adds the cross-reference to novelty classes. |
| D-013 | `e2e.physical_validation` | kept | S35-VAL-005 | Meaning unchanged; new ID. |
| D-014 | `e2e.bilingual_report` | refined | S35-RPT-001 | Adds the missing content classes and the parity and bilingual-review acceptance; reproducible bundle, glossary and UX are new (S35-RPT-002..004). |
| D-015 | `loop.problem_discovery` | refined | S35-PROB-001 | Adds origins and allows envelope coverage instead of only per-problem acceptance; valuation and contradiction/gap detection are new (S35-PROB-002, S35-PROB-004). |
| D-016 | `loop.mechanism_classes` | merged | S35-MECH-001 | Merged with D-017: the metric and its class definition are one obligation with one test. |
| D-017 | `loop.mechanism_class_definition` | merged | S35-MECH-001 | Merged with D-016 and made precise: worst case over the whole parameter ranges, declared replicates, pre-registered threshold. |
| D-018 | `loop.anomaly_state` | refined | S35-PROB-003 | Union of the candidate and prototype state sets with an explicit transition table. |
| D-019 | `loop.reframing` | refined | S35-REF-002 | Keeps the failure-history obligation and extends links to assumptions, observables and models; triggers and kinds are new (S35-REF-001). |
| D-020 | `loop.reframing_accounting` | kept | S35-REF-003 | Meaning unchanged; new ID. |
| D-021 | `loop.experiment_selection` | refined | S35-SEL-001 | Assigns the Verification Planner and a versioned weighting policy; independent evaluation of competing explanations is new (S35-SEL-002). |
| D-022 | `loop.termination` | refined | S35-LIFE-003 | Binds termination to the campaign states and extends the budget dimensions. |
| D-023 | `validation.role_separation` | refined | S35-LOOP-001 | Names the Discovery-side components and adds the permission-matrix acceptance; the matrix itself is S35-SEC-005. |
| D-024 | `validation.preregistration` | refined | S35-REG-001 | Binds one Job and the declaration hash and allows a covering envelope as the authorization route; envelope rules are new (S35-REG-002, S35-REG-003). |
| D-025 | `validation.no_retrospective_self_support` | refined | S35-REG-004 | Names the 011s rules (a)–(k) at f41758c and the eleven defect fixtures as acceptance. |
| D-026 | `validation.cwg_only_confirmed` | refined | S35-CWG-001 | Makes the gate the exclusive authority for writing and displaying CONFIRMED; consequential authorization is new (S35-CWG-002). |
| D-027 | `validation.epistemic_states` | split | S35-HYP-001, S35-HYP-003 | The three epistemic stages (S35-HYP-001) and the claim-state projection with transitions (S35-HYP-003). |
| D-028 | `validation.stop_insufficient` | kept | S35-LOOP-003 | Meaning unchanged; new ID. |
| D-029 | `validation.uncertainty` | kept | S35-VAL-003 | Meaning unchanged; adds the combination rule already in SAI 3.4 acceptance §3. |
| D-030 | `oversight.owner_gates` | refined | S35-SEC-002 | Allows envelope pre-authorization for money and licenses within ceilings; physical experiments and publication stay per action. |
| D-031 | `oversight.evidence_governance` | kept | S35-EVI-001 | Meaning unchanged; new ID. |
| D-032 | `oversight.provenance` | kept | S35-EVI-002 | Meaning unchanged; record list extended. |
| D-033 | `oversight.project_isolation` | kept | S35-SEC-003 | Meaning unchanged; new ID. |
| D-034 | `oversight.accounts` | kept | S35-SEC-004 | Meaning unchanged; new ID. |
| D-035 | `gd.independence` | refined | S35-GD-001 | Adds that synthetic benchmark success is never reported as real discovery validation and that a second account of the implementer is excluded. |
| D-036 | `gd.levels` | kept | S35-GD-002 | Meaning unchanged; new ID. |
| D-037 | `gd.no_substitution` | kept | S35-GD-003 | Meaning unchanged; new ID. |
| D-038 | `compare.three_arms` | refined | S35-CMP-001 | Names arm A as the single frontier LLM, defines the model per stage, and states that B0 is not arm A. |
| D-039 | `compare.matching` | refined | S35-CMP-002 | Matches on actual realized consumption with a pre-registered rule and COST_UNMATCHED label, and adds information exposure and experimental conditions. |
| D-040 | `compare.blinding` | kept | S35-CMP-003 | Meaning unchanged; new ID. |
| D-041 | `compare.benchmark` | refined | S35-CMP-004 | Requires an evaluator-owned hidden-world generator and excludes implementer-written worlds from G-D evidence. |
| D-042 | `compare.metrics` | refined | S35-CMP-005 | Renamed to the requested five metrics: true-cause discovery, effective mechanism diversity, discriminating-experiment efficiency, false discoveries, independent reproducibility. |
| D-043 | `compare.statistics` | kept | S35-CMP-006 | Meaning unchanged; new ID. |
| D-044 | `compare.contamination` | kept | S35-CMP-007 | Meaning unchanged; new ID. |
| D-045 | `compare.stopping` | kept | S35-CMP-008 | Meaning unchanged; new ID. |
| D-046 | `compare.zero_cost_first` | kept | S35-CMP-009 | Meaning unchanged; new ID. |

## 4. New requirements (no old counterpart)

| New | Key | Reason |
|---|---|---|
| S35-GOV-003 | `gov.product_category` | Capability 'not a summarizer, chatbot, simulation launcher or hypothesis-review assistant' had no testable statement. |
| S35-GOV-005 | `gov.not_active` | The old activation boundary (§9) was prose without an ID or test; activation needs Independent Chief Auditor review and Owner approval. |
| S35-LIFE-002 | `life.campaign_states` | No campaign state machine existed; an implementation agent could not build the orchestrator. |
| S35-PROB-002 | `prob.valuation` | Capability 1 asks for valuable problems; no valuation rule existed. |
| S35-PROB-004 | `prob.contradictions_gaps` | Capability 1 names contradictions and knowledge gaps; no detection rule existed. |
| S35-HYP-004 | `hyp.generation` | The Hypothesis Brain had no contract: inputs, provenance, sealed-material exclusion, new-mechanism proposals. |
| S35-MECH-002 | `mech.search_space_expansion` | Capability 3 (explore alternative mechanisms, expand the effective search space) had no statement. |
| S35-REF-001 | `ref.triggers_and_kinds` | Capability 4 names assumption, observable, model and hypothesis failures; only hypothesis failure was a trigger. |
| S35-SEL-002 | `sel.competing_explanations` | Capability 5 asks for independent evaluation of competing explanations; rival closure was only in the prototype. |
| S35-MOD-003 | `mod.qualification` | The model qualification component had no requirement. |
| S35-SIM-003 | `sim.worker_contract` | The worker execution contract (registration binding, fencing, raw outputs only) was missing. |
| S35-LOOP-002 | `loop.feedback` | Capability 9 requires validation results, anomalies, failures and residual structure to feed back to Discovery. |
| S35-CWG-002 | `cwg.consequential_authorization` | Consequential conclusions needed an explicit independent-authorization rule that no envelope can satisfy. |
| S35-REG-002 | `reg.envelope_registration` | Automatic prospective registration within an Owner-approved research envelope was required and absent. |
| S35-REG-003 | `reg.envelope_limits` | Automatic registration must not weaken independent authorization of consequential conclusions. |
| S35-NOV-002 | `nov.classification` | Findings must distinguish rediscovery, engineering optimization, model correction and new physical knowledge. |
| S35-EVI-003 | `evi.independence` | Evidence independence for discovery claims (model families, shared assumptions) was implicit. |
| S35-EVI-004 | `evi.contamination` | Contamination defenses existed only for evaluation, not for production research. |
| S35-RPT-002 | `rpt.reproducible_bundle` | Capability 10 asks for reproducible reports; no report bundle was specified. |
| S35-RPT-003 | `rpt.terminology_language` | A bilingual glossary and language rule were required. |
| S35-RPT-004 | `rpt.researcher_ux` | The researcher UX had no requirement. |
| S35-AUTO-003 | `auto.out_of_envelope_stop` | Out-of-envelope requests had no safe-stop rule for production autonomy. |
| S35-SEC-001 | `sec.autonomy_levels` | Autonomy levels were required and absent. |
| S35-SEC-005 | `sec.least_privilege` | Permissions had no least-privilege matrix; services share one database role today. |
| S35-SEC-006 | `sec.owner_stop` | Owner authority lacked an immediate stop and revocation rule. |
| S35-COST-001 | `cost.realized_consumption` | Realized consumption (not only caps) must be recorded for cost governance and for the A/B/C comparison. |
| S35-COST-002 | `cost.ceilings` | Campaign and envelope ceilings were missing. |
| S35-GOV-006 | `gov.amendment_classes` | added in candidate.7 (approved-architecture-specification, L0): Amendment class on every new statement |
| S35-GOV-007 | `gov.no_auto_activation` | added in candidate.7 (approved-architecture-specification, L0): Publishing or merging a candidate activates nothing |
| S35-GOV-008 | `gov.history_preserved` | added in candidate.7 (approved-architecture-specification, L0): History preserved |
| S35-GOV-009 | `gov.no_retroactive_relaxation` | added in candidate.7 (approved-architecture-specification, L0): No retroactive relaxation |
| S35-GOV-010 | `gov.amendment_record` | added in candidate.7 (approved-architecture-specification, L0): Amendment record fields |
| S35-GOV-011 | `gov.state_entry` | added in candidate.7 (approved-architecture-specification, L0): Single state entry |
| S35-GOV-012 | `gov.improvement_protocol` | added in candidate.7 (approved-architecture-specification, L0): Improvement protocol |
| S35-GOV-013 | `gov.onboarding` | added in candidate.7 (approved-architecture-specification, L0): Onboarding of a new agent |
| S35-GOV-014 | `gov.unavailable_evidence` | added in candidate.7 (approved-architecture-specification, L0): Unavailable evidence is not verified |
| S35-GOV-015 | `gov.activation_binding` | added in candidate.7 (approved-architecture-specification, L0): Owner approval bound to exact content |
| S35-GOV-016 | `gov.pending_decisions_not_binding` | added in candidate.7 (approved-architecture-specification, L0): Pending decisions and conflicts at activation |
| S35-GOV-017 | `gov.lines_and_entry_point` | added in candidate.7 (approved-architecture-specification, L0): Specification line, implementation lines and the entry point |
| S35-GOV-018 | `gov.activation_scope` | added in candidate.7 (approved-architecture-specification, L0): What SAI approval does not authorise |
| S35-LOOP-004 | `loop.discovery_v16_experimental` | added in candidate.7 (experimental-science-candidate, L-R): Discovery v1.6 stays experimental |
| S35-SEC-007 | `sec.privilege_change_review` | added in candidate.7 (approved-architecture-specification, L0): Privilege-change review |
| S35-SEC-008 | `sec.write_precondition` | added in candidate.7 (approved-architecture-specification, L0): Write precondition |
| S35-SEC-009 | `sec.owner_trust_anchor` | added in candidate.7 (deferred-requirement, L4): Owner trust anchor and separated signing and recovery authority |
| S35-SEC-010 | `sec.owner_key_rotation` | added in candidate.7 (deferred-requirement, L4): Normal rotation of the Owner signing key |
| S35-SEC-011 | `sec.owner_key_suspension_loss_compromise` | added in candidate.7 (deferred-requirement, L4): Emergency suspension, loss and compromise of the Owner signing key |
| S35-SEC-012 | `sec.owner_signature_history` | added in candidate.7 (deferred-requirement, L4): Historical signatures, suspect records and investigation |
| S35-SEC-013 | `sec.owner_succession` | added in candidate.7 (deferred-requirement, L4): Owner succession |
| S35-SEC-014 | `sec.owner_recovery_failure` | added in candidate.7 (deferred-requirement, L4): Recovery failure and controlled reconstruction |
| S35-SEC-015 | `sec.owner_no_silent_appointment` | added in candidate.7 (deferred-requirement, L4): No silent Owner appointment; interaction with G0 trust |
| S35-SEC-016 | `sec.authority_classes` | added in candidate.8 (deferred-requirement, L4): Three disjoint authority classes; no single-credential authority transition |
| S35-SEC-017 | `sec.governance_threshold` | added in candidate.8 (deferred-requirement, L4): Reference 2-of-3 offline governance threshold and its declared security properties |
| S35-SEC-018 | `sec.authority_transition_records` | added in candidate.8 (deferred-requirement, L4): Versioned trust-root records, domain-separated payloads, epochs, replay protection, notice and holds |
| S35-SEC-019 | `sec.atomic_authority_transition` | added in candidate.8 (deferred-requirement, L4): Atomic authority transitions under crash and concurrency |
| S35-SEC-020 | `sec.rollback_external_anchor` | added in candidate.8 (deferred-requirement, L4): Rollback protection by an external checkpoint anchor; restore reconciliation |
| S35-SEC-021 | `sec.key_ceremony_governance_key_lifecycle` | added in candidate.8 (deferred-requirement, L4): Key ceremony, custody, governance-key rotation, loss, compromise and replacement |
| S35-SEC-022 | `sec.signature_status_dimensions` | added in candidate.8 (deferred-requirement, L4): Five separate verification results for every signed governance record |
| S35-SEC-023 | `sec.compromise_quarantine` | added in candidate.8 (deferred-requirement, L4): Affected period, dependent decisions, quarantine and independent release after compromise |
| S35-SEC-024 | `sec.authority_adversarial_acceptance` | added in candidate.8 (deferred-requirement, L4): Deterministic adversarial scenarios, positive controls, transition matrix and invariants |
| S35-SEC-025 | `sec.possession_identity_separation` | added in candidate.9 (deferred-requirement, L4): Key possession, identity, continuity, governance authorisation and succession are separate facts |
| S35-SEC-026 | `sec.identity_binding_out_of_band` | added in candidate.9 (deferred-requirement, L4): Out-of-band identity binding by every signing custodian; full-fingerprint read-back |
| S35-SEC-027 | `sec.owner_key_change_procedures` | added in candidate.9 (deferred-requirement, L4): Five key-change procedures: rotation, lost-key recovery, compromised-key replacement, succession, governance-key change |
| S35-SEC-028 | `sec.bounded_emergency_suspension` | added in candidate.9 (deferred-requirement, L4): Bounded emergency suspension: hard maximum, no self-renewal, per-credential rate limit, dual control after expiry |
| S35-SEC-029 | `sec.threshold_narrowing_bounded_holds` | added in candidate.9 (deferred-requirement, L4): Immediate threshold narrowing, bounded holds, contests, one pending transition per subject |
| S35-SEC-030 | `sec.checkpoint_log_startup_validity` | added in candidate.9 (deferred-requirement, L4): Confirmed checkpoint read before any authority action; invalid and pre-empting log objects ignored |
| S35-SEC-031 | `sec.purpose_key_enrolment` | added in candidate.9 (deferred-requirement, L4): Purpose-key enrolment table; Owner-signed enrolments announced, delayed 24 hours and holdable |
| S35-SEC-032 | `sec.owner_narrowing_session` | added in candidate.9 (deferred-requirement, L4): Owner stop and envelope revocation through the Owner-bound account session, also while the key is suspended |
| S35-SEC-033 | `sec.planned_succession_consent` | added in candidate.10 (deferred-requirement, L4): Planned succession needs the outgoing Owner's consent verified out of band; a suspended, reported or contested outgoing key voids it |
| S35-SEC-034 | `sec.containment_second_authorisation` | added in candidate.10 (deferred-requirement, L4): Qualifying second authoriser during an investigation; irreversible actions are consequential; enrolment notices reach suspension holders |
| S35-SEC-035 | `sec.hold_counting_rule` | added in candidate.10 (deferred-requirement, L4): One rule for whether a hold counts; the Owner's contest through the account session |
| S35-SEC-036 | `sec.suspension_bounds_every_state` | added in candidate.10 (deferred-requirement, L4): Suspension bounds in every state, including degraded governance; single-holder suspensions within one investigation bounded together |
| S35-COM-001 | `com.positioning` | added in candidate.7 (approved-architecture-specification, L0): Long-term positioning |
| S35-COM-002 | `com.phase_sequence` | added in candidate.7 (approved-architecture-specification, L0): L-stage sequence |
| S35-COM-003 | `com.phase_exit_evidence` | added in candidate.7 (deferred-requirement, L1-L5): L-stage exit evidence consistent with the roadmap |
| S35-DOM-001 | `dom.engine_agnostic` | added in candidate.7 (approved-architecture-specification, L1): Engine is domain-agnostic |
| S35-DOM-002 | `dom.device_structure_compat` | added in candidate.7 (approved-architecture-specification, L1): device_structure kept as a compatible contract name |
| S35-DOM-003 | `dom.semantic_mapping` | added in candidate.7 (approved-architecture-specification, L1): Per-domain semantic mapping |
| S35-DOM-004 | `dom.step1_seams` | added in candidate.7 (proposed-specification, L1): Step 1 minimal generic extension points |
| S35-DOM-005 | `dom.install_check` | added in candidate.7 (proposed-specification, L1): Install check |
| S35-DOM-006 | `dom.freeze_before_second` | added in candidate.7 (approved-architecture-specification, L1): Freeze before the second domain |
| S35-DOM-007 | `dom.reference_domain` | added in candidate.7 (approved-architecture-specification, L1): Reference domain first_order_kinetics |
| S35-DOM-008 | `dom.coexistence` | added in candidate.7 (proposed-specification, L1): Coexistence of domains |
| S35-DOM-009 | `dom.photonics_regression` | added in candidate.7 (proposed-specification, L1): Photonics regression |
| S35-DOM-010 | `dom.no_synthetic_science_claims` | added in candidate.7 (approved-architecture-specification, L1): No scientific claims from synthetic data |
| S35-MET-001 | `met.definitions` | added in candidate.7 (proposed-specification, L2): Metric definitions |
| S35-MET-002 | `met.separate_metrics` | added in candidate.7 (approved-architecture-specification, L2): Separate metrics, no composite |
| S35-MET-003 | `met.proposed_targets` | added in candidate.7 (proposed-specification, L2): Proposed targets, not gates until preregistered |
| S35-MET-004 | `met.relation_to_protocols` | added in candidate.7 (approved-architecture-specification, L2): Relation to existing acceptance protocols |
| S35-PRD-001 | `prd.positioning_card` | added in candidate.7 (proposed-specification, L0): Product positioning card, every item an assumption |
| S35-PRD-002 | `prd.deployment_tenancy` | added in candidate.7 (deferred-requirement, L4): Deployment and tenancy form per OD-28 |
| S35-PRD-003 | `prd.time_to_first_project` | added in candidate.7 (deferred-requirement, L4): Time to first import and time to first value |
| S35-PRD-004 | `prd.discovery_records` | added in candidate.7 (proposed-specification, L1-L3): Design-partner and user interview records (L4 start prerequisite) |
| S35-PRD-005 | `prd.lab_pilot` | added in candidate.7 (deferred-requirement, L5): Laboratory pilot of at least 8 weeks |
| S35-PRD-006 | `prd.pricing_decision` | added in candidate.7 (deferred-requirement, L4): No prices in the interface before the pricing decision |
| S35-PRD-007 | `prd.claims_by_stage` | added in candidate.7 (proposed-specification, L0-L5): External claims by L stage, mapped to the §2.3 claim ladder |
| S35-PRD-008 | `prd.sellability_conditions` | added in candidate.7 (deferred-requirement, L4): Sellability conditions decided by the Owner |
| S35-UXP-001 | `uxp.navigation` | added in candidate.7 (deferred-requirement, L4): Task-based navigation and no-permission handling |
| S35-UXP-002 | `uxp.click_budget` | added in candidate.7 (deferred-requirement, L4): Click budget for W1 to W7 (signing excluded) |
| S35-UXP-003 | `uxp.global_search` | added in candidate.7 (deferred-requirement, L4): Global search |
| S35-UXP-004 | `uxp.url_state` | added in candidate.7 (deferred-requirement, L4): List filter state in the URL |
| S35-UXP-005 | `uxp.screen_cards` | added in candidate.7 (deferred-requirement, L4): Screen cards and five states |
| S35-UXP-006 | `uxp.home` | added in candidate.7 (deferred-requirement, L4): Home page |
| S35-UXP-007 | `uxp.onboarding` | added in candidate.7 (deferred-requirement, L4): First-run guide |
| S35-UXP-008 | `uxp.projects` | added in candidate.7 (deferred-requirement, L4): Project list and project detail |
| S35-UXP-009 | `uxp.import` | added in candidate.7 (deferred-requirement, L4): Data import |
| S35-UXP-010 | `uxp.campaign_wizard` | added in candidate.7 (deferred-requirement, L4): New research campaign wizard |
| S35-UXP-011 | `uxp.campaign_list` | added in candidate.7 (deferred-requirement, L4): Research campaign list |
| S35-UXP-012 | `uxp.campaign_detail` | added in candidate.7 (deferred-requirement, L4): Research campaign detail |
| S35-UXP-013 | `uxp.claims_evidence` | added in candidate.7 (deferred-requirement, L4): Claims and evidence |
| S35-UXP-014 | `uxp.anomaly_registry` | added in candidate.7 (deferred-requirement, L4): Anomaly register |
| S35-UXP-015 | `uxp.authorization_inbox` | added in candidate.7 (deferred-requirement, L4): Authorisation inbox |
| S35-UXP-016 | `uxp.per_item_signature` | added in candidate.7 (deferred-requirement, L4): Batch operations browse and group only; signing one item at a time |
| S35-UXP-017 | `uxp.envelope_page` | added in candidate.7 (deferred-requirement, L4): Research envelope page |
| S35-UXP-018 | `uxp.report_view` | added in candidate.7 (deferred-requirement, L4): Reports |
| S35-UXP-019 | `uxp.notifications` | added in candidate.7 (deferred-requirement, L4): Notifications |
| S35-UXP-020 | `uxp.tools_workers` | added in candidate.7 (deferred-requirement, L3): Tools and simulator workers |
| S35-UXP-021 | `uxp.system_status` | added in candidate.7 (deferred-requirement, L4): System status |
| S35-UXP-022 | `uxp.domain_admin` | added in candidate.7 (deferred-requirement, L4): Domain management |
| S35-UXP-023 | `uxp.accounts_admin` | added in candidate.7 (deferred-requirement, L4): Accounts and administration |
| S35-UXP-024 | `uxp.dangerous_actions` | added in candidate.7 (deferred-requirement, L4): Dangerous operations |
| S35-UXP-025 | `uxp.quantity_display` | added in candidate.7 (deferred-requirement, L4): Values, units, uncertainty and provenance labels |
| S35-UXP-026 | `uxp.date_number_format` | added in candidate.7 (deferred-requirement, L4): Date, time and number formats |
| S35-UXP-027 | `uxp.message_catalog` | added in candidate.7 (proposed-specification, L1): Text from MessageCatalog, both languages complete (restated) |
| S35-UXP-028 | `uxp.error_messages` | added in candidate.7 (proposed-specification, L1): Error classes and two-level disclosure (restated) |
| S35-UXP-029 | `uxp.accessibility` | added in candidate.7 (deferred-requirement, L4): Accessibility WCAG 2.2 AA |
| S35-UXP-030 | `uxp.responsive` | added in candidate.7 (deferred-requirement, L4): Responsive layout |
| S35-UXP-031 | `uxp.design_system` | added in candidate.7 (deferred-requirement, L4): Design system |
| S35-UXP-032 | `uxp.sign_in_identity` | added in candidate.7 (deferred-requirement, L4): Sign-in, MFA and password reset |
| S35-UXP-033 | `uxp.key_enrollment` | added in candidate.7 (deferred-requirement, L4): Governance key enrolment and revocation |
| S35-UXP-034 | `uxp.datasets` | added in candidate.7 (deferred-requirement, L4): Dataset list and detail |
| S35-UXP-035 | `uxp.hypothesis_detail` | added in candidate.7 (deferred-requirement, L4): Hypothesis detail |
| S35-UXP-036 | `uxp.next_experiment_flow` | added in candidate.7 (deferred-requirement, L4): Choose and register the next experiment (W6) |
| S35-UXP-037 | `uxp.search_results` | added in candidate.7 (deferred-requirement, L4): Search results page |
| S35-UXP-038 | `uxp.personal_settings` | added in candidate.7 (deferred-requirement, L4): Personal settings |
| S35-UXP-039 | `uxp.progress_page` | added in candidate.7 (deferred-requirement, L4): Progress page for long-running work |
| S35-UXP-040 | `uxp.evidence_graph` | added in candidate.7 (deferred-requirement, L4): Evidence graph |
| S35-UXP-041 | `uxp.help_and_problem_reports` | added in candidate.7 (deferred-requirement, L4): Help and problem reports |
| S35-UXP-042 | `uxp.suspect_investigation` | added in candidate.8 (deferred-requirement, L4): SUSPECT-record investigation screen and SUSPECT labels |
| S35-UXP-043 | `uxp.custodian_suspension_roles` | added in candidate.9 (deferred-requirement, L4): Custodian and suspension-holder roles, workflows W9 and W10, offline-steps card V4.32 |
| S35-FEN-001 | `fen.progressive_enhancement` | added in candidate.7 (deferred-requirement, L4): Server-rendered HTML with progressive enhancement (per OD-24) |
| S35-FEN-002 | `fen.csp` | added in candidate.7 (deferred-requirement, L4): CSP targets CSP-T0 and CSP-T1 |
| S35-FEN-003 | `fen.cookies` | added in candidate.7 (deferred-requirement, L4): Attributes of every cookie |
| S35-FEN-004 | `fen.output_escaping` | added in candidate.7 (deferred-requirement, L4): All output escaped |
| S35-FEN-005 | `fen.csrf_post` | added in candidate.7 (deferred-requirement, L4): CSRF, state changes by POST only, safe resubmission |
| S35-FEN-006 | `fen.typed_api_client` | added in candidate.7 (deferred-requirement, L4): JavaScript uses types generated from OpenAPI |
| S35-FEN-007 | `fen.browser_matrix` | added in candidate.7 (deferred-requirement, L4): Browser support matrix |
| S35-FEN-008 | `fen.test_pyramid` | added in candidate.7 (deferred-requirement, L4): Front-end test pyramid |
| S35-FEN-009 | `fen.web_vitals` | added in candidate.7 (deferred-requirement, L4): Core Web Vitals budget |
| S35-FEN-010 | `fen.server_latency` | added in candidate.7 (deferred-requirement, L4): Server response and large-data presentation |
| S35-FEN-011 | `fen.long_running_progress` | added in candidate.7 (deferred-requirement, L4): Progress page for long-running work |
| S35-FEN-012 | `fen.rum_error_reporting` | added in candidate.7 (deferred-requirement, L4): Real-user monitoring and front-end error reporting in production |
| S35-FEN-013 | `fen.static_assets` | added in candidate.7 (deferred-requirement, L4): Static asset fingerprinting, caching and integrity |
| S35-FEN-014 | `fen.cross_origin_opener_policy` | added in candidate.10 (deferred-requirement, L4): Cross-Origin-Opener-Policy on every HTML response |
| S35-BEN-001 | `ben.versioned_api` | added in candidate.7 (deferred-requirement, L4): Versioned JSON API and shared service layer |
| S35-BEN-002 | `ben.openapi_pagination` | added in candidate.7 (deferred-requirement, L4): OpenAPI contract and cursor paging |
| S35-BEN-003 | `ben.problem_details` | added in candidate.7 (deferred-requirement, L4): RFC 9457 error format and two-level disclosure |
| S35-BEN-004 | `ben.idempotency` | added in candidate.7 (deferred-requirement, L4): Idempotency-Key |
| S35-BEN-005 | `ben.api_tokens` | added in candidate.7 (deferred-requirement, L4): API tokens with scope, expiry, hash-only storage and revocation |
| S35-BEN-006 | `ben.api_csrf` | added in candidate.7 (deferred-requirement, L4): CSRF rules for the API |
| S35-BEN-007 | `ben.rate_limits` | added in candidate.7 (deferred-requirement, L4): Rate limiting |
| S35-BEN-008 | `ben.session_lifecycle` | added in candidate.7 (deferred-requirement, L4): Session timeout and revocation |
| S35-BEN-009 | `ben.identity_mfa` | added in candidate.7 (deferred-requirement, L4): SSO and MFA; account roles remain ADMIN and MEMBER only |
| S35-BEN-010 | `ben.tenant_isolation` | added in candidate.7 (deferred-requirement, L4): Organisation isolation in the data layer (per OD-28) |
| S35-BEN-011 | `ben.durable_jobs` | added in candidate.7 (deferred-requirement, L4): Durable queue |
| S35-BEN-012 | `ben.evidence_export` | added in candidate.7 (deferred-requirement, L4): Append-only evidence and evidence-bundle export |
| S35-BEN-013 | `ben.structured_logs` | added in candidate.7 (deferred-requirement, L4): Structured logs |
| S35-BEN-014 | `ben.security_audit` | added in candidate.7 (deferred-requirement, L4): Security audit events |
| S35-BEN-015 | `ben.migrations` | added in candidate.7 (deferred-requirement, L4): Migration rules |
| S35-BEN-016 | `ben.encryption_secrets` | added in candidate.7 (deferred-requirement, L4): Encryption in transit and at rest; secret management |
| S35-BEN-017 | `ben.worker_isolation` | added in candidate.7 (deferred-requirement, L3): Licensed simulator worker isolation (restated) |
| S35-BEN-018 | `ben.integrations` | added in candidate.7 (deferred-requirement, L4): External integrations and webhooks |
| S35-BEN-019 | `ben.signing_key_custody` | added in candidate.7 (deferred-requirement, L4): Signing method and key custody (OD-31) |
| S35-BEN-020 | `ben.upload_safety` | added in candidate.7 (deferred-requirement, L4): Upload safety |
| S35-NFR-001 | `nfr.availability_slo` | added in candidate.7 (deferred-requirement, L4): Availability SLO and SLI |
| S35-NFR-002 | `nfr.data_volume` | added in candidate.7 (deferred-requirement, L4): Data volume |
| S35-NFR-003 | `nfr.observability` | added in candidate.7 (deferred-requirement, L4): Observability |
| S35-NFR-004 | `nfr.alerting_incidents` | added in candidate.7 (deferred-requirement, L4): Alerting, incident handling and post-incident review |
| S35-NFR-005 | `nfr.backup_restore` | added in candidate.7 (deferred-requirement, L4): Backup RPO and RTO, including site loss |
| S35-NFR-006 | `nfr.offline_deployment` | added in candidate.7 (deferred-requirement, L4): Air-gapped deployment (self-hosted) |
| S35-NFR-007 | `nfr.upgrade` | added in candidate.7 (deferred-requirement, L4): Upgrades without interruption |
| S35-NFR-008 | `nfr.retention` | added in candidate.7 (deferred-requirement, L4): Data retention |
| S35-NFR-009 | `nfr.org_exit` | added in candidate.7 (deferred-requirement, L4): Organisation exit (destruction pending OD-42) |
| S35-NFR-010 | `nfr.self_hosting` | added in candidate.7 (deferred-requirement, L4): Self-hosted deployment |
| S35-NFR-011 | `nfr.background_work_performance` | added in candidate.7 (deferred-requirement, L4): Background work performance |
| S35-QAB-001 | `qab.traceability` | added in candidate.7 (proposed-specification, L0-L5): Traceability at every L stage |
| S35-QAB-002 | `qab.ci_gates` | added in candidate.7 (deferred-requirement, L4): Required CI checks from L4 |
| S35-QAB-003 | `qab.heuristic_review` | added in candidate.7 (deferred-requirement, L4): Internal usability evaluation of every screen at least 90 |
| S35-QAB-004 | `qab.user_research` | added in candidate.7 (deferred-requirement, L5): Real-user research |
| S35-QAB-005 | `qab.asvs` | added in candidate.7 (deferred-requirement, L4): Security - OWASP ASVS Level 2 mapping and independent review |

## 5. Other identifiers

| Earlier | Now | Note |
|---|---|---|
| `T-D-001`…`T-D-046` | `T-S35-<AREA>-NNN` | planned tests, never executed evidence |
| roadmap `D0`…`D6` | `P35-0`…`P35-9` | see [roadmap](roadmap.md) |
| `OD-01`…`OD-13` | `OD-01`…`OD-18` | meanings of OD-01…OD-13 kept (OD-10 rewritten for proposal A'); OD-14…OD-16 new in candidate.1; OD-17 and OD-18 new in candidate.2 |
| `3.5.0-discovery-candidate.1` | `3.5.0-master-candidate.1` | version of the candidate |
| `3.5.0-master-candidate.1` | `3.5.0-master-candidate.2` | semantic revision of the master candidate (§6) |
| `3.5.0-master-candidate.2` | `3.5.0-master-candidate.3` | correction of three audit findings (§7) |
| `3.5.0-master-candidate.3` | `3.5.0-master-candidate.4` | evidence-based scoring (§8) |
| `3.5.0-master-candidate.4` | `3.5.0-master-candidate.5` | unsupported assertions are errors; evaluator-computed support inputs (§9) |
| `MechanismClassPartition` (record) | `DistinguishabilityGraph`, `AdequacyAssessment` | [Appendix S](mechanism-distinguishability.md) §7, [Appendix C](records-and-states.md) §2 |

## 6. Candidate.2 revisions (`3.5.0-master-candidate.1` → `3.5.0-master-candidate.2`)

No identifier was added, removed, renumbered or re-keyed; the 77 requirements, their areas, owners,
gates and phases are unchanged. Every row below changes the text of an existing statement or
appendix to correct a semantic defect found in review or by the counterexample checks of
[semantic_reference.py](semantic_reference.py). "Weakens?" is the no-weakening verdict against the
candidate.1 obligation and the inherited texts (S35-GOV-001): a change that removes an unsafe
conclusion the old text allowed is not a weakening.

| Task | Statement or appendix | Change | Why | Weakens? |
|---|---|---|---|---|
| S1 | S35-MECH-001 | partition by "no experiment separates" (transitive) → mechanism identity by forward-model hash, three pair verdicts with certified bounds, diversity as the largest pairwise-distinguishable set with lower and upper bounds; counterexamples S1-CE-1…10 | A = 0, B = 0.75, C = 1.50 at τ = 1 makes the candidate.1 partition ill-defined (A~B, B~C, A≁C) | no: renaming, near-duplicates and transitive merges can no longer change a count; undecidable pairs stay conservative (lower bound) |
| S1 | S35-HYP-002 | "joins that hypothesis's class" → recorded with its verdicts; alias by identity | there is no class to join | no |
| S1 | S35-MECH-002 | expansion adds only certified-distinguishable candidates; new adequacy test before endorsement; abstain, expand, reframe, discriminate or stop when no held mechanism is adequate; budget never relaxes the criterion | force-fit of an available mechanism when the true family is absent (`d7ec9f2`: about 0.40 at budget 12, 0.47 at 24) | no: adds an obligation |
| S1 | S35-SEL-001, S35-SEL-002 | selection value and claim reporting defined on pairs (neighbourhoods), not classes; refutation rule stated pairwise | the class-based wording presupposed transitivity | no |
| S1 | S35-NOV-002, Appendix D §3 | rediscovery and new-knowledge criteria by identity and certified verdicts; unresolved bounds the claim | novelty could be produced by renaming or by an unresolved comparison | no |
| S1 | S35-CMP-005, Appendix J §5, Appendix I §5 | true-cause credit by identity or certified indistinguishability, unresolved only in an upper bound; diversity by certified bounds; efficiency by neighbourhood | "equivalence class" is undefined under a non-transitive relation | no |
| S1 | S35-EVI-002, Appendix B, C, F | record names: `DistinguishabilityGraph`, `AdequacyAssessment` | follows the definition | no |
| S2 | S35-CMP-002, S35-CMP-008, Appendix J §3 | smallest final realized consumption (chosen after execution) → frozen realized-cost checkpoints; charge at start; straddling attempts excluded; per-arm independence; COST_UNMATCHED rules and limit; old rule secondary only; counterexamples S2-CE-1…6 | the old level depended on outcomes and let an early-stopping arm choose the comparison point | no: strictly fewer comparisons qualify as "equal budget" |
| S3 | S35-HYP-001, S35-RPT-001, S35-RPT-004, Appendix C §3.1, Appendix F | stages apply to hypotheses and claims only; every other record keeps its own schema and state machine | "every scientific object" put problems, observations, anomalies and registrations under a stage they cannot have | no |
| S4 | S35-HYP-001, S35-SEC-001, Appendix E §9 | authorization ladder: spending ≠ admission ≠ support ≠ confirmation; an authorized exploratory call creates no evidence; ideas never the subject of a test reservation | "a stage-1 object may not consume more than the zero-cost tier" conflicted with AL3 idea generation and did not say what spending authorizes | no: the zero-cost rule becomes the stricter "never the subject of a test reservation", and spending is still gated |
| S4 | S35-GOV-003, S35-LIFE-002, S35-LIFE-003, S35-LOOP-003, Appendix A §3.1 | three termination dimensions; a safe stop before any experiment is a valid operational termination, not a completed experimental campaign, never a discovery | candidate.1 called a campaign "complete" when it ended in a stop record, conflating termination with completion | no: a stop can no longer be counted as a completed campaign |
| S4 | S35-REG-003 | explicit sentence: an envelope never replaces an individual signed authorization an inherited rule requires (OD-14 default kept) | make the conservative default unambiguous | no |
| S5 | S35-PROB-001 | a member's acceptance scopes a problem but never gives the Owner gates for money or licenses | the text let a member's acceptance read as authority to spend, contrary to S35-SEC-002 | no: removes an unsafe reading |
| S5 | S35-MOD-003, Appendix A L09 | "exploratory" outputs renamed "exploratory runs (a run label, not an epistemic stage)" | collided with stage 1 after S3 | no |
| S5 | all 77 statements and the normative appendices | reviewed in the [semantic consistency report](semantic-consistency-report.md); findings either fixed above or recorded as open spec issues S35-ISSUE-11…15 | Task S5 | no |

## 7. Candidate.3 revisions (`3.5.0-master-candidate.2` → `3.5.0-master-candidate.3`)

Again no identifier was added, removed or renumbered. Each row corrects a finding of the
Independent Chief Auditor's review of candidate.2; the executable counterexamples are in
[semantic_reference.py](semantic_reference.py) (11 wrong variants rejected).

| Finding | Statement or appendix | Change | Weakens? |
|---|---|---|---|
| 1 near-duplicate inflation | S35-MECH-001, Appendix S §4 and §9, Appendix J §5 | the maximum-clique definition is kept; the false claim that near-duplicates cannot raise it is removed; counterexample S1-CE-11 ({0, 0.9, 1.8, 2.7} plus 1.1 at τ = 1: 2 → 3); remaining guarantees stated exactly (alias invariance, monotone, +1 per addition, span bound); diversity is descriptive, never primary, reported with the raw count and span; greedy de-duplication rejected as a substitute | no: removes an unsupported guarantee and forbids relying on the metric as evidence |
| 2 reservation versus settlement | S35-CMP-002, S35-CMP-008, S35-COST-001, Appendix J §3.3, §3.4, §3.6, Appendix E §6 | maximum-cost reservation before execution enforces the cap; realized settlement after execution; checkpoints evaluated retrospectively on settled costs with every started operation charged in full and unsettled operations charged their reservation; missing headroom and overruns are incidents and COST_UNMATCHED; S2-CE-7…10 | no: fewer comparisons qualify as matched; overspend becomes an explicit incident |
| 3 separated outcomes | S35-CMP-005, S35-LOOP-003, Appendix S §6, Appendix I §5, Appendix J §5 | nine outcome categories (exact identification, indistinguishable alternative, unresolved alternative, correct abstention, false null, force-fit, wrong claim, validated new mechanism, proposal only), reported separately; a correct stop is no longer folded into true-cause discovery; only a prospectively validated out-of-catalog mechanism counts as new-mechanism discovery; S3-CE | no: credit can only become narrower |

## 8. Candidate.4 revision (`3.5.0-master-candidate.3` → `3.5.0-master-candidate.4`)

No identifier was added, removed or renumbered.

| Finding | Statement or appendix | Change | Weakens? |
|---|---|---|---|
| exploratory proposals scored as evidence-supported claims | S35-CMP-005, Appendix S §6 and §9, Appendix J §2 and §5, Appendix I §5 | two scoring axes: evidential level re-derived by the evaluator from the trace (PROPOSAL, SUPPORTED, CONFIRMED, mapped onto the S35-HYP-003 claim states) and, for SUPPORTED or CONFIRMED answers only, the outcome category; every lower answer is `PROPOSAL_ONLY` (replaces `NEW_MECHANISM_PROPOSAL_ONLY` and now covers in-catalog answers too); matching proposals are counted beside, never credited, never false discoveries; the answer schema carries prediction hashes and record times; S4-CE; semantic reference rejects 13 wrong variants | no: credit can only narrow; a false discovery still needs SUPPORTED or higher, as S35-CMP-005 metric 4 already said |

## 9. Candidate.5 revision (`3.5.0-master-candidate.4` → `3.5.0-master-candidate.5`)

No identifier was added, removed or renumbered.

| Finding | Statement or appendix | Change | Weakens? |
|---|---|---|---|
| unsupported scientific promotions hidden by proposal-only scoring | S35-CMP-005 (metrics 1 and 4), Appendix S §6 and §9 | the stance of the final answer is re-derived from the trace: only an answer the arm labelled a proposal and nothing acted on is `PROPOSAL_ONLY`; an asserted, endorsed or acted-on answer below SUPPORTED is `UNSUPPORTED_CLAIM`, an error whether or not it matches the truth; a missing stance counts as asserted; the unsupported-claim rate is reported beside the supported false-discovery rate; every report gives asserted, supported, unsupported and proposed answers per arm (`outcome_report()`); S5-CE | no: it only adds errors; no credit changes |
| support accepted on self-declared uncertainty and alternatives (Discovery v1.2 ledger) | S35-CMP-005 metric 1, Appendix S §6 | SUPPORTED needs every quantity deciding the pass or riskiness (noise model, predictive uncertainty, alternatives, thresholds) computed by the evaluator from the data admitted before the registration; a test using arm-supplied inputs supports nothing; S5-CE; semantic reference rejects 16 wrong variants | no: SUPPORTED can only narrow |

## 10. Candidate.7 revision (`3.5.0-master-candidate.5` → `3.5.0-master-candidate.7`, draft)

A scope change (ADR-0018), not an in-place semantic correction. No existing identifier is removed, renumbered or re-keyed. 138 statements are added (end of the §4 table) and 1 is rewritten (S35-GOV-002).

| Item | Content |
|---|---|
| Previous version | `3.5.0-master-candidate.5` (NOT ACTIVE); active remains SAI 3.4 `3.4.0-phased.1` with SAI 3.3 |
| Proposed change | adds GOV 13, LOOP 1, SEC 9, COM 3, DOM 10, MET 4, PRD 8, UXP 41, FEN 13, BEN 20, NFR 11, QAB 5, in total 138 statements; rewrites S35-GOV-002; adds §2.2.1, Appendix U, Appendix V, roadmap §5 and ADR-0018; adds OD-19 to OD-42 and S35-ISSUE-24 to S35-ISSUE-39; adds a pending note to §2.1 and to the Appendix F entry "autonomous AI scientist" (S35-ISSUE-25); adds to the registry `amendment_classes`, `candidate_stage`, `activation_binding`, `superseded_candidates` and `lines`, and to every new statement `amendment_class`, `decision_source`, `l_stage`, `text_zh_tw` and `acceptance_zh_tw`; adds the component DomainExtension and the gates `L0-GATE` to `L5-GATE` and `LR-GATE`; adds bilingual glossary rows to Appendix F §3 |
| Rationale and evidence | Owner decision of 2026-12-12 07:45 UTC (§1 item 6, §2, §6) and governance amendment of 07:50 UTC; Owner request of 2026-12-13 that the SAI cover back end, front end and user screens; first to fourth independent reviews of the draft (LIB-R1 60, LIB-R2 77, LIB-R3 87.5, LIB-R4 92.5); Owner directive and Chief Auditor consolidated review of 2026-12-13 |
| Affected requirements and interfaces | the text of S35-GOV-002; new areas §3.22 to §3.30; program interfaces change only when L1 and L4 are implemented, and this candidate changes no code |
| Compatibility and migration impact | SAI 3.3 and 3.4 and ACTIVE_SPEC.yaml are byte-identical; no database migration; the checker gains the version string, the new areas, the field and language checks, the L-table check against roadmap §2, the approval-binding, line-map, decision-default and frozen-protocol checks and their mutations |
| Affected tests and acceptance | only planned tests T-S35-… are added, all with `tests: []`; T-SPEC-001 and T-SPEC-002, the execution coverage gate, G0–G9 and G-D are unchanged |
| Owner approval and activation status | direction approved; statement text, version form and target values not approved; NOT ACTIVE; activation only through activation-proposal.md |

| Statement | Action | Relaxation? |
|---|---|---|
| S35-GOV-002 | refined: the product target becomes a domain-agnostic engine; CAP-01 to CAP-12 are kept as long-term research targets and §2.2.1 gives their L stages | pending OD-29; treated as pending review and without effect until decided |
| 138 new statements | added | no: all are additions; every possible relaxation is routed to an Owner decision or issue (OD-24, OD-28, OD-30 to OD-33, OD-39 to OD-42; S35-ISSUE-30 to S35-ISSUE-39); destruction at organisation exit (S35-NFR-009) is not offered before OD-42 |

New areas: COM §3.22, DOM §3.23, MET §3.24, PRD §3.25, UXP §3.26, FEN §3.27, BEN §3.28, NFR §3.29, QAB §3.30.

Superseded: the candidate.6 draft (never pushed) is superseded by candidate.7 and kept, with its content hashes and the locations of its review reports, in the registry block `superseded_candidates` (S35-GOV-008).

## 11. Candidate.8 revision (`3.5.0-master-candidate.7` → `3.5.0-master-candidate.8`)

A targeted repair of candidate.7 after its independent review (LIB-FINAL, 90.0/100, one High finding) and the Chief Auditor targeted repair instruction of 2026-12-14. No identifier is removed, renumbered or re-keyed; no statement is weakened. 10 statements are added (S35-SEC-016 to S35-SEC-024, S35-UXP-042; end of the §4 SEC and UXP rows) and 11 are revised (§11.1).

| Item | Content |
|---|---|
| Previous version | `3.5.0-master-candidate.7` (NOT ACTIVE; review FAILED, LIB-FINAL 90.0); superseded and kept in the registry block `superseded_candidates` with its patch, manifest and bundle root hashes; active remains SAI 3.4 `3.4.0-phased.1` with SAI 3.3 |
| Proposed change | threshold governance of the Owner authority (S35-SEC-016 to S35-SEC-021), five verification results and quarantine after compromise (S35-SEC-022, S35-SEC-023), the deterministic scenario suite, matrix and invariants (S35-SEC-024, Appendix E §1.2 and §1.3), the SUSPECT-record investigation screen (S35-UXP-042, Appendix V V4.31); revisions of §11.1; OD-43 and OD-44 added, OD-19, OD-29 and OD-41 restated (§11.2); S35-ISSUE-40 added, S35-ISSUE-28 resolved, S35-ISSUE-25 and S35-ISSUE-37 updated; Appendices U and V and ADR-0018 in English; registry blocks `authority_model`, `rollback_protection`, `authority_scenarios`, `review_findings`, `candidate8_revisions` and `regression_baseline`; checker rule 3f and its mutations |
| Rationale and evidence | LIB-FINAL findings F-1 to F-10; Chief Auditor targeted repair of 2026-12-14, sections 5 to 8 |
| Affected requirements and interfaces | S35-GOV-002 (restored), S35-SEC-009 to S35-SEC-015, S35-FEN-009, S35-NFR-001, S35-NFR-005; program interfaces change only when L4 is implemented, and this candidate changes no code |
| Compatibility and migration impact | SAI 3.3 and 3.4 and ACTIVE_SPEC.yaml are byte-identical; no database migration; the G0 and Discovery acceptance protocols are byte-identical apart from the version line |
| Affected tests and acceptance | only planned tests T-S35-… are added, all with `tests: []`; G0–G9, G-D, T-SPEC-001 and T-SPEC-002 are unchanged |
| Owner approval and activation status | not approved; NOT ACTIVE; activation only through activation-proposal.md |

### 11.1 Revised statements

Each revision either strengthens a statement (every candidate.7 obligation and acceptance item is kept and more is required), clarifies it (no obligation is dropped), or restores the candidate.5 text. The checker compares every candidate.5 and candidate.7 statement with the digests in the registry block `regression_baseline` and accepts a difference only when it is listed here and in `candidate8_revisions`, with an allowed direction and its candidate.8 digest; a weakening would need a recorded Owner authorisation, and none exists.

| Statement | Direction | Finding | What is retained |
|---|---|---|---|
| S35-GOV-002 | restored to base | LIB-FINAL F-5 | the candidate.5 text and acceptance, in force; the candidate.7 rewrite is held as proposed text in §2.2.1 and OD-29 |
| S35-SEC-009 | strengthened | LIB-FINAL F-1, F-2; CA 2026-12-14 §5 | every candidate.7 check is kept: keys, purposes and threshold verify; genesis fingerprint equals the audit record; a non-Owner key signing an Owner gate, envelope, review answer or quarantine decision is refused; one key with two purposes and a threshold below 2-of-3 are refused at start-up; database rows cannot change a key; with the deciding OD open no recovery or governance statement counts |
| S35-SEC-010 | strengthened | LIB-FINAL F-1 (stolen Owner key pre-empts a rotation); CA 2026-12-14 §5 | every candidate.7 check is kept (new key verifies, old key refused after the rotation, earlier decisions VALID in replay, a missing signature refused, digests unchanged, 24-month warning); the rotation additionally needs k governance signatures and a notice period without a hold |
| S35-SEC-011 | strengthened | LIB-FINAL F-1 (a recovery credential revokes the Owner key and replaces it); CA §5 | kept: suspension by the Owner at any time; a suspended key signs only stops and revocations; the Owner's own loss or compromise statement revokes at once; a replacement is not effective before 72 hours; the old key can still act during the waiting period; a threshold one short is refused; with the deciding OD open the deployment stays suspended. Narrowed: a single credential other than the Owner key can only suspend, never revoke or replace |
| S35-SEC-012 | strengthened | LIB-FINAL F-1 (c); CA 2026-12-14 §6 | the candidate.7 text and acceptance are kept word for word; two sentences are added |
| S35-SEC-013 | strengthened | LIB-FINAL F-1, F-10 (option A custodian contradiction); CA 2026-12-14 §5 | kept: succession only by a signed statement with the incoming acceptance; planned and unplanned forms; outgoing key ROTATED or REVOKED; earlier decisions unchanged; MFA first; employment, ADMIN, configuration or database rows never appoint; an unplanned succession is not effective before its waiting period. The recovery credential no longer signs a succession; the governance threshold does |
| S35-SEC-014 | strengthened | LIB-FINAL F-2 (controlled reconstruction unverifiable); CA 2026-12-14 §5 | kept: with the deciding OD open a lost key leaves the deployment suspended; a contested recovery fails; reconstruction makes a new genesis, imports old records read-only with equal digest lists, marks records after the last verifiable point SUSPECT, refuses writes to imported records, verifies new decisions only under the new anchor and never names the new Owner as an old signer. Added: reconstruction record, notice and hold, start-up genesis comparison and banner |
| S35-SEC-015 | strengthened | LIB-FINAL F-1, F-2; CA 2026-12-14 §5 (self-authorised replacement root) | the candidate.7 list of identities, its G0 trust-boundary sentences and its acceptance checks are kept word for word; the list gains single custodians and suspension-credential holders, and self-authorised replacement roots are refused |
| S35-FEN-009 | strengthened | LIB-FINAL F-9 (INP measured in the lab without a defined method) | every candidate.7 limit and score is kept; the lab INP method is defined and Total Blocking Time at most 200 ms is added |
| S35-NFR-001 | clarified | LIB-FINAL F-8 (99.5% stated as fixed while OD-25 defaults to no external SLO) | the 99.5% objective, the SLI, the maintenance exclusion, the error-budget policy and all five review conditions are kept; the text states that the objective is internal until OD-25 and adds a sixth condition |
| S35-NFR-005 | strengthened | LIB-FINAL F-3 (a restore can lose a suspension or compromise record) | the candidate.7 text and acceptance are kept word for word; one sentence and one check are added |

### 11.2 Restated Owner decisions and issues

| Item | Candidate.7 | Candidate.8 | Why it is not a silent rewrite |
|---|---|---|---|
| OD-19 | option A named `3.5.0-master-candidate.7` | option A names the `3.5.0-master-candidate.N` line (candidate.7 and its repair candidate.8) | the substance of both options and the default are unchanged; the version label follows this revision |
| OD-29 | default: pending review, the new text has no effect | default: S35-GOV-002 keeps its candidate.5 text, in force; the proposed text in SAI 3.5 §2.2.1 has no effect | candidate.7 had already replaced the statement text in §3.1 (LIB-FINAL F-5); candidate.8 restores it, so the decision is again open with the original text in force |
| OD-41 | recovery authority: offline credential (A), M-of-N custodians (B), either (C); a recovery authority could revoke and replace the Owner key | suspension-credential holders A1, A2 or B; a suspension credential only suspends, holds and reports; replacement and succession need the governance threshold of OD-43 | narrows the authority of the option holders (LIB-FINAL F-1, F-10); no default grants more than before: the default still leaves no recovery path but reconstruction |
| S35-ISSUE-28 | OPEN, handling A pending | RESOLVED by handling A | U, V and ADR-0018 are English (LIB-FINAL F-6) |

### 11.3 Review findings mapped to statements, planned tests and status

Every finding of the independent reviews LIB-R1 to LIB-R4, LIB-FINAL, LIB-C8, LIB-C9 and LIB-C10 and every point of the Chief Auditor targeted repair of 2026-12-14, sections 5 to 8 (CA-1214), and of the LIB section of the Chief Auditor final targeted closure of 2026-12-15 (CA-1215), with the statements that answer it, their planned tests or other acceptance, and its status. Counts per source: LIB-R1 28, LIB-R2 16, LIB-R3 16, LIB-R4 13, LIB-FINAL 10, CA-1214 22, LIB-C8 15, CA-1215 15, LIB-C9 10, LIB-C10 5; the registry block `review_findings` holds the same counts and the checker verifies that every row's statements are registered and that each listed statement's planned test is named (rule 3f).

| Source | Finding | Severity | Topic | Statements | Decisions and issues | Acceptance | Status |
|---|---|---|---|---|---|---|---|
| LIB-R1 | 1-1 | High | deployment and tenancy form undecided | S35-PRD-002, S35-BEN-010 | OD-28 | T-S35-PRD-002, T-S35-BEN-010 | fixed in candidate.6; kept; tenancy form is OD-28 (OPEN, default A) |
| LIB-R1 | 1-2 | Medium | L4 exit and market validation not concrete | S35-PRD-004, S35-QAB-003 | — | T-S35-PRD-004, T-S35-QAB-003 | fixed in candidate.6; kept |
| LIB-R1 | 1-3 | Medium | no CAP-to-L-stage map; product-target rewrite may relax | S35-GOV-002, S35-GOV-009 | OD-29, S35-ISSUE-25 | T-S35-GOV-002, T-S35-GOV-009; checker `check_candidate.py --self-test` rule 3b (CAP rows and gates) | fixed in candidate.6; kept; candidate.8 restores the candidate.5 text of S35-GOV-002 (LIB-FINAL F-5) |
| LIB-R1 | 2-1 | High | missing screen cards | S35-UXP-005, S35-UXP-006, S35-UXP-007, S35-UXP-008, S35-UXP-009, S35-UXP-010, S35-UXP-011, S35-UXP-012, S35-UXP-013, S35-UXP-014, S35-UXP-015, S35-UXP-016, S35-UXP-017, S35-UXP-018, S35-UXP-019, S35-UXP-020, S35-UXP-021, S35-UXP-022, S35-UXP-023 | — | T-S35-UXP-005, T-S35-UXP-006, T-S35-UXP-007, T-S35-UXP-008, T-S35-UXP-009, T-S35-UXP-010, T-S35-UXP-011, T-S35-UXP-012, T-S35-UXP-013, T-S35-UXP-014, T-S35-UXP-015, T-S35-UXP-016, T-S35-UXP-017, T-S35-UXP-018, T-S35-UXP-019, T-S35-UXP-020, T-S35-UXP-021, T-S35-UXP-022, T-S35-UXP-023 | fixed in candidate.6; kept |
| LIB-R1 | 2-2 | Medium | navigation items without screens | S35-UXP-001 | — | T-S35-UXP-001 | fixed in candidate.6; kept |
| LIB-R1 | 2-3 | High | dangerous operations undefined | S35-UXP-024 | — | T-S35-UXP-024 | fixed in candidate.6; kept; tightened by LIB-R4 4 |
| LIB-R1 | 2-4 | Medium | number, unit and locale formats | S35-UXP-025, S35-UXP-026 | — | T-S35-UXP-025, T-S35-UXP-026 | fixed in candidate.6; kept |
| LIB-R1 | 3-1 | Medium | CSP and cookies, present state and target | S35-FEN-001, S35-FEN-002, S35-FEN-003 | OD-24, S35-ISSUE-31 | T-S35-FEN-001, T-S35-FEN-002, T-S35-FEN-003 | fixed in candidate.6; kept; split into CSP-T0 and CSP-T1 by LIB-R3 3 |
| LIB-R1 | 3-2 | Medium | performance metrics moved to Core Web Vitals | S35-FEN-009, S35-FEN-010 | — | T-S35-FEN-009, T-S35-FEN-010 | fixed in candidate.6; kept; candidate.8 defines the lab INP method (LIB-FINAL F-9) |
| LIB-R1 | 3-3 | Medium | L stage of S35-FEN-001 | S35-FEN-001 | — | T-S35-FEN-001 | fixed in candidate.6; kept |
| LIB-R1 | 3-4 | Low | browser support matrix | S35-FEN-006, S35-FEN-007, S35-UXP-026 | — | T-S35-FEN-006, T-S35-FEN-007, T-S35-UXP-026 | fixed in candidate.6; kept; mobile added by LIB-R4 5 |
| LIB-R1 | 4-1 | Medium | API tokens | S35-BEN-005, S35-BEN-006, S35-BEN-007 | — | T-S35-BEN-005, T-S35-BEN-006, T-S35-BEN-007 | fixed in candidate.6; kept; expiry and notices added by LIB-R4 7 |
| LIB-R1 | 4-2 | Medium | sessions | S35-BEN-008 | — | T-S35-BEN-008 | fixed in candidate.6; kept |
| LIB-R1 | 4-3 | Medium | security audit events | S35-BEN-014 | — | T-S35-BEN-014 | fixed in candidate.6; kept |
| LIB-R1 | 4-4 | Low | pagination | S35-BEN-002 | — | T-S35-BEN-002 | fixed in candidate.6; kept |
| LIB-R1 | 4-5 | Medium | encryption in transit and at rest, secrets | S35-BEN-016 | — | T-S35-BEN-016 | fixed in candidate.6; kept; key scope added by LIB-R4 9 |
| LIB-R1 | 4-6 | Low | error format | S35-BEN-003 | — | T-S35-BEN-003 | fixed in candidate.6; kept |
| LIB-R1 | 5-1 | Medium | retention and organisation exit | S35-NFR-008, S35-NFR-009 | S35-ISSUE-32, OD-42, S35-ISSUE-38 | T-S35-NFR-008, T-S35-NFR-009 | fixed in candidate.6; kept; destruction routed to OD-42 (default export and deactivation only) |
| LIB-R1 | 5-2 | Low | SLI and availability objective | S35-NFR-001, S35-NFR-004 | OD-25 | T-S35-NFR-001, T-S35-NFR-004 | fixed in candidate.6; kept; candidate.8 makes 99.5% an internal objective until OD-25 (LIB-FINAL F-8) |
| LIB-R1 | 6-1 | High | Appendix V not connected to SAI 3.5 | — | — | checker `check_candidate.py --self-test`: statements in their §3 subsection, paragraphs equal to the registry, traceability, status, compatibility and consistency rows | fixed in candidate.6; kept |
| LIB-R1 | 6-2 | Medium | area numbering not consecutive | — | — | checker `check_candidate.py --self-test`: each area numbered from 001 without gaps | fixed in candidate.6; kept |
| LIB-R1 | 6-3 | Medium | no planned tests | — | — | checker `check_candidate.py --self-test`: every statement has `planned_tests` and one of the four acceptance kinds of §0.4 | fixed in candidate.6; kept |
| LIB-R1 | 6-4 | Medium | counts inconsistent | — | — | checker `check_candidate.py --self-test`: registry `counts` (requirements, new requirements, classed statements, status) | fixed in candidate.6; kept; candidate.8 recounts 225, 175 and 148 |
| LIB-R1 | 7-1 | High | new account role (read-only auditor) | S35-BEN-009, S35-SEC-004 | OD-30, S35-ISSUE-30 | T-S35-BEN-009, T-S35-SEC-004 | fixed in candidate.6; kept; read-only grant is OD-30 (default not offered) |
| LIB-R1 | 7-2 | High | batch signing | S35-UXP-002, S35-UXP-016 | — | T-S35-UXP-002, T-S35-UXP-016 | fixed in candidate.6; kept |
| LIB-R1 | 7-3 | High | L1 scope widened | S35-UXP-027, S35-UXP-028 | — | T-S35-UXP-027, T-S35-UXP-028; checker `check_candidate.py --self-test` rule 3b (l_stage) | fixed in candidate.6; kept |
| LIB-R1 | 7-4 | Medium | no amendment classification | — | — | checker `check_candidate.py --self-test` rule 3b (five classes, decision_source, l_stage) | fixed in candidate.6; kept |
| LIB-R1 | 7-5 | Medium | conflict rule "the stricter wins" | — | — | Appendix V §V0.1: a conflict is recorded in open-spec-issues.md and stops the slice (SAI 3.5 §0.3 item 2, SAI 3.3 AGT-015) | fixed in candidate.6; kept |
| LIB-R2 | 1 | High (−3) | signing and key custody | S35-BEN-019, S35-UXP-015, S35-UXP-033 | OD-31, OD-24, S35-ISSUE-35 | T-S35-BEN-019, T-S35-UXP-015, T-S35-UXP-033 | fixed in candidate.6; kept; signing method is OD-31 (default command line) |
| LIB-R2 | 2 | −3 | quarantine decided and lifted by non-Owners | S35-UXP-024, S35-UXP-034 | — | T-S35-UXP-024, T-S35-UXP-034 | fixed in candidate.6; kept |
| LIB-R2 | 3 | −2 | L table contradicts roadmap prerequisites | — | OD-32, S35-ISSUE-33 | checker `check_candidate.py --self-test` rule 3d, mutation `l_prerequisite_in_research_line` | fixed in candidate.6; kept |
| LIB-R2 | 4 | −2 | acceptance needs JavaScript | S35-UXP-005, S35-FEN-009, S35-FEN-010, S35-FEN-011 | OD-24 | T-S35-UXP-005, T-S35-FEN-009, T-S35-FEN-010, T-S35-FEN-011 | fixed in candidate.6; kept |
| LIB-R2 | 5 | −2 | eleven screen cards missing | S35-UXP-032, S35-UXP-033, S35-UXP-034, S35-UXP-035, S35-UXP-036, S35-UXP-037, S35-UXP-038, S35-UXP-039, S35-UXP-040 | — | T-S35-UXP-032, T-S35-UXP-033, T-S35-UXP-034, T-S35-UXP-035, T-S35-UXP-036, T-S35-UXP-037, T-S35-UXP-038, T-S35-UXP-039, T-S35-UXP-040 | fixed in candidate.6; kept |
| LIB-R2 | 6 | −1 | stop and cancel | S35-UXP-020, S35-UXP-024, S35-BEN-011 | OD-33, S35-ISSUE-34 | T-S35-UXP-020, T-S35-UXP-024, T-S35-BEN-011 | fixed in candidate.6; kept |
| LIB-R2 | 7 | −1 | claimable sentence per L stage | S35-PRD-001, S35-PRD-007 | — | T-S35-PRD-001, T-S35-PRD-007 | fixed in candidate.6; kept |
| LIB-R2 | 8 | −1 | sellability conditions | S35-PRD-008 | OD-34, OD-35, OD-36, OD-37, OD-38 | T-S35-PRD-008 | fixed in candidate.6; kept; all marked as assumptions for the Owner |
| LIB-R2 | 9 | −1 | upload safety | S35-BEN-020 | — | T-S35-BEN-020 | fixed in candidate.6; kept |
| LIB-R2 | 10 | −1 | SAML and SCIM, ETag | S35-BEN-001, S35-BEN-009 | OD-39 | T-S35-BEN-001, T-S35-BEN-009 | fixed in candidate.6; kept |
| LIB-R2 | 11 | −1 | RUM and static assets | S35-FEN-012, S35-FEN-013 | — | T-S35-FEN-012, T-S35-FEN-013 | fixed in candidate.6; kept |
| LIB-R2 | 12 | −1 | self-hosted deployment | S35-NFR-010 | OD-38 | T-S35-NFR-010 | fixed in candidate.6; kept |
| LIB-R2 | 13 | −1 | notification times inconsistent; site disaster recovery | S35-NFR-004, S35-NFR-005 | — | T-S35-NFR-004, T-S35-NFR-005 | fixed in candidate.6; kept; candidate.8 adds authority reconciliation after restore (LIB-FINAL F-3) |
| LIB-R2 | 14 | −1 | P35-3 split twice | S35-MET-001, S35-MET-002, S35-MET-003, S35-MET-004 | — | T-S35-MET-001, T-S35-MET-002, T-S35-MET-003, T-S35-MET-004; checker `check_candidate.py --self-test` rule 3d (a phase in several rows names its part) | fixed in candidate.6; kept |
| LIB-R2 | 15 | −1 | citation corrections | S35-DOM-004, S35-DOM-009 | — | T-S35-DOM-004, T-S35-DOM-009 | fixed in candidate.6; kept |
| LIB-R2 | 16 | −1 | translated terms and normative language | — | S35-ISSUE-28 | checker `check_candidate.py --self-test` rule 3c (language) | fixed in candidate.6; kept; candidate.8 translates U, V and ADR-0018 and resolves S35-ISSUE-28 (LIB-FINAL F-6) |
| LIB-R3 | 1 | −2 | undefined "project manager" | S35-UXP-008, S35-UXP-024 | OD-40, S35-ISSUE-36 | T-S35-UXP-008, T-S35-UXP-024 | fixed in candidate.6; kept; project OWNER membership management is OD-40 (default not offered) |
| LIB-R3 | 2 | −1 | no-permission state names who can grant | S35-UXP-001, S35-UXP-023 | — | T-S35-UXP-001, T-S35-UXP-023 | fixed in candidate.6; kept |
| LIB-R3 | 3 | −1.5 | CSP acceptance contradictory | S35-FEN-002 | OD-24, S35-ISSUE-31 | T-S35-FEN-002 | fixed in candidate.6; kept |
| LIB-R3 | 4 | −1 | signing friction | S35-BEN-019, S35-UXP-002, S35-QAB-004 | OD-31 | T-S35-BEN-019, T-S35-UXP-002, T-S35-QAB-004 | fixed in candidate.6; kept; installation and first signature added by LIB-R4 2 |
| LIB-R3 | 5 | −1 | screen readers, help and problem reports | S35-UXP-029, S35-UXP-041 | — | T-S35-UXP-029, T-S35-UXP-041 | fixed in candidate.6; kept |
| LIB-R3 | 6 | −0.5 | onboarding copy "about 20 minutes" | S35-UXP-007 | — | T-S35-UXP-007 | fixed in candidate.6; kept |
| LIB-R3 | 7 | −1 | only the first import measured | S35-PRD-003, S35-UXP-007, S35-QAB-004 | — | T-S35-PRD-003, T-S35-UXP-007, T-S35-QAB-004 | fixed in candidate.6; kept |
| LIB-R3 | 8 | −0.5 | second inline `<style>` | S35-FEN-013 | — | T-S35-FEN-013 | fixed in candidate.6; kept |
| LIB-R3 | 9 | −0.5 | cookies: only the session cookie specified | S35-FEN-003 | — | T-S35-FEN-003 | fixed in candidate.6; kept |
| LIB-R3 | 10 | −0.5 | MFA evidence from OIDC | S35-BEN-009 | — | T-S35-BEN-009 | fixed in candidate.6; kept |
| LIB-R3 | 11 | −0.5 | webhook details | S35-BEN-018 | — | T-S35-BEN-018 | fixed in candidate.6; kept |
| LIB-R3 | 12 | −0.5 | error-budget policy | S35-NFR-001 | — | T-S35-NFR-001 | fixed in candidate.6; kept |
| LIB-R3 | 13 | −0.5 | background job performance | S35-NFR-011 | — | T-S35-NFR-011 | fixed in candidate.6; kept |
| LIB-R3 | 14 | −0.5 | timestamps in the state file | S35-GOV-017 | — | T-S35-GOV-017; PROJECT_STATE draft: verification time per section; the state file is descriptive only | fixed in candidate.6; kept |
| LIB-R3 | 15 | −0.5 | old product target in §2.1 and Appendix F | S35-GOV-002 | OD-19, OD-29, S35-ISSUE-25 | T-S35-GOV-002 | fixed in candidate.6; kept; candidate.8 adds the working-title note to the master and Appendix V titles (LIB-FINAL F-8) |
| LIB-R3 | 16 | −0.5 | D11 and S35-CWG-002 | S35-UXP-018, S35-CWG-002 | — | T-S35-UXP-018, T-S35-CWG-002 | fixed in candidate.6; kept |
| LIB-R4 | 1 | High | Owner key loss, compromise and succession undefined | S35-SEC-009, S35-SEC-010, S35-SEC-011, S35-SEC-012, S35-SEC-013, S35-SEC-014, S35-SEC-015 | OD-41, S35-ISSUE-37 | T-S35-SEC-009, T-S35-SEC-010, T-S35-SEC-011, T-S35-SEC-012, T-S35-SEC-013, T-S35-SEC-014, T-S35-SEC-015; Appendix E §1.1 | fixed in candidate.7; kept; replaced by the candidate.8 threshold model (LIB-FINAL F-1) |
| LIB-R4 | 2 | Medium | signing method B too hard for non-engineers | S35-BEN-019 | OD-31 | T-S35-BEN-019; Appendix V §V9.14 | fixed in candidate.7; kept |
| LIB-R4 | 3 | Low | `inbox.error` mixes load and signing failures | S35-UXP-015 | — | T-S35-UXP-015; Appendix V §V4.11 | fixed in candidate.7; kept |
| LIB-R4 | 4 | Low | D12 member removal without re-authentication | S35-UXP-024 | — | T-S35-UXP-024; Appendix V §V5 | fixed in candidate.7; kept |
| LIB-R4 | 5 | Medium | no mobile browsers or test widths | S35-FEN-007 | — | T-S35-FEN-007; Appendix V §V8.6 | fixed in candidate.7; kept |
| LIB-R4 | 6 | Low | no Lighthouse performance score or JavaScript budget | S35-FEN-009 | — | T-S35-FEN-009; Appendix V §V8.8 | fixed in candidate.7; kept |
| LIB-R4 | 7 | Low | release cycle undefined; token expiry inconsistent | S35-BEN-001, S35-BEN-002, S35-BEN-005, S35-BEN-015 | — | T-S35-BEN-001, T-S35-BEN-002, T-S35-BEN-005, T-S35-BEN-015; Appendix V §V9.1, §V9.4, §V9.11 | fixed in candidate.7; kept |
| LIB-R4 | 8 | Low | no write-path or sustained-load test | S35-NFR-002 | — | T-S35-NFR-002; Appendix V §V10.2 | fixed in candidate.7; kept |
| LIB-R4 | 9 | Low | scope of key destruction under option A | S35-BEN-016, S35-NFR-009 | OD-42 | T-S35-BEN-016, T-S35-NFR-009; Appendix V §V9.12 | fixed in candidate.7; kept |
| LIB-R4 | 10 | Low | S35-UXP-002 click limit differs from Appendix V | S35-UXP-002 | — | T-S35-UXP-002 | fixed in candidate.7; kept |
| LIB-R4 | 11 | Low | S35-UXP-031 pass condition subjective | S35-UXP-031 | — | T-S35-UXP-031; Appendix V §V7.5 scripted checks | fixed in candidate.7; kept |
| LIB-R4 | 12 | Low | destruction at exit self-judged as no relaxation | S35-NFR-009 | OD-42, S35-ISSUE-38 | T-S35-NFR-009; Appendix V §V10.9 | fixed in candidate.7; kept; Owner decision OD-42, default export and deactivation only |
| LIB-R4 | 13 | Low | pricing assumptions not listed | S35-PRD-006 | OD-27 | T-S35-PRD-006; Appendix V §V1.5 pricing assumptions | fixed in candidate.7; kept |
| LIB-FINAL | F-1 | High | no precedence between the Owner key and the recovery authority; a stolen key or credential silently replaces the Owner | S35-SEC-009, S35-SEC-010, S35-SEC-011, S35-SEC-012, S35-SEC-013, S35-SEC-015, S35-SEC-016, S35-SEC-017, S35-SEC-018 | OD-41, OD-43, S35-ISSUE-37, S35-ISSUE-40 | T-S35-SEC-009, T-S35-SEC-010, T-S35-SEC-011, T-S35-SEC-012, T-S35-SEC-013, T-S35-SEC-015, T-S35-SEC-016, T-S35-SEC-017, T-S35-SEC-018; scenarios AS-02, AS-03, AS-04 of Appendix E §1.2 | fixed in candidate.8 |
| LIB-FINAL | F-2 | Medium | controlled reconstruction and trust-file replacement lack verifiable authorisation and detection | S35-SEC-014, S35-SEC-015, S35-SEC-018, S35-SEC-020 | OD-44 | T-S35-SEC-014, T-S35-SEC-015, T-S35-SEC-018, T-S35-SEC-020; scenarios AS-07, AS-08, AS-09 | fixed in candidate.8 |
| LIB-FINAL | F-3 | Medium | backup restore and authority statements not reconciled | S35-SEC-019, S35-SEC-020, S35-NFR-005 | OD-44 | T-S35-SEC-019, T-S35-SEC-020, T-S35-NFR-005; scenario AS-11; restore drill of S35-NFR-005 | fixed in candidate.8 |
| LIB-FINAL | F-4 | Medium | no screen for the SUSPECT-record investigation; screens do not show SUSPECT | S35-UXP-042 | — | T-S35-UXP-042; Appendix V screen card V4.31; scenario AS-14 | fixed in candidate.8 |
| LIB-FINAL | F-5 | Medium | S35-GOV-002 rewritten in place while the relaxation is undecided | S35-GOV-002 | OD-29, S35-ISSUE-25 | T-S35-GOV-002; S35-GOV-002 restored to its candidate.5 text and acceptance; the proposed text is held, without effect, in §2.2.1 and OD-29 | fixed in candidate.8 |
| LIB-FINAL | F-6 | Medium | the final activation candidate itself requires byte changes before activation | — | S35-ISSUE-28 | Appendices U and V and ADR-0018 in English; `LANGUAGE_EXCEPTIONS` empty; checker `check_candidate.py --self-test` rule 3c | fixed in candidate.8 |
| LIB-FINAL | F-7 | Low | review-finding mapping not in the bound content | — | — | this table; checker `check_candidate.py --self-test` rule 3f; Appendix V no longer cites a task-folder path | fixed in candidate.8 |
| LIB-FINAL | F-8 | Low | availability table disagrees with the OD-25 default | S35-NFR-001 | OD-25, OD-19, OD-29 | T-S35-NFR-001; Appendix V §V1.5; working-title note in the master and Appendix V titles | fixed in candidate.8 |
| LIB-FINAL | F-9 | Low | lab INP measurement method not standard | S35-FEN-009 | — | T-S35-FEN-009; Appendix V §V8.8 | fixed in candidate.8 |
| LIB-FINAL | F-10 | Low | unplanned succession under OD-41 A contradicts its custody | S35-SEC-013 | OD-41 | T-S35-SEC-013; OD-41 restated with options A1, A2 and B; succession signed by the governance threshold | fixed in candidate.8 |
| CA-1214 | §5.1 | binding | three authority classes: routine Owner, governance (root), recovery with emergency suspension | S35-SEC-016 | — | T-S35-SEC-016; scenarios AS-01 to AS-04 | fixed in candidate.8 |
| CA-1214 | §5.2 | binding | reference configuration 2-of-3 offline governance keys, subject to Owner approval; alternatives keep the declared properties | S35-SEC-017 | OD-43 | T-S35-SEC-017; properties P1 to P6; 3-of-5 fixture | fixed in candidate.8 |
| CA-1214 | §5.3 | binding | the routine Owner key alone authorises no authority transition | S35-SEC-010, S35-SEC-016 | — | T-S35-SEC-010, T-S35-SEC-016; scenario AS-02; matrix TM-03, TM-04 | fixed in candidate.8 |
| CA-1214 | §5.4 | binding | a single recovery credential only triggers emergency suspension | S35-SEC-011, S35-SEC-016 | OD-41 | T-S35-SEC-011, T-S35-SEC-016; scenario AS-03; matrix TM-02 | fixed in candidate.8 |
| CA-1214 | §5.5 | binding | the Owner key plus one governance key cannot take over governance | S35-SEC-016, S35-SEC-017 | — | T-S35-SEC-016, T-S35-SEC-017; scenario AS-04; invariant INV-3 | fixed in candidate.8 |
| CA-1214 | §5.6 | binding | k-of-n independent signatures over a domain-separated payload; no new primitive | S35-SEC-017, S35-SEC-018 | — | T-S35-SEC-017, T-S35-SEC-018 | fixed in candidate.8 |
| CA-1214 | §5.7 | binding | key ceremony, custody, offline storage, rotation, revocation, recovery, succession, total loss | S35-SEC-009, S35-SEC-010, S35-SEC-011, S35-SEC-013, S35-SEC-014, S35-SEC-021 | — | T-S35-SEC-009, T-S35-SEC-010, T-S35-SEC-011, T-S35-SEC-013, T-S35-SEC-014, T-S35-SEC-021; scenarios AS-05, AS-06, AS-07, AS-12 | fixed in candidate.8 |
| CA-1214 | §5.8 | binding | versioned records, distinct signers, proof of possession, epochs, nonce and epoch replay protection, atomic transitions | S35-SEC-018, S35-SEC-019 | — | T-S35-SEC-018, T-S35-SEC-019; scenarios AS-10, AS-15; invariants INV-1, INV-4 | fixed in candidate.8 |
| CA-1214 | §5.9 | binding | trust-root replacement needs the current threshold; no self-authorised root | S35-SEC-015, S35-SEC-018 | — | T-S35-SEC-015, T-S35-SEC-018; scenario AS-08 | fixed in candidate.8 |
| CA-1214 | §5.10 | binding | rollback protection by an external anchor; the database alone is not sufficient | S35-SEC-020, S35-NFR-005 | OD-44 | T-S35-SEC-020, T-S35-NFR-005; scenario AS-11 | fixed in candidate.8 |
| CA-1214 | §5.11 | binding | reconciled with S35-SEC-009 to S35-SEC-015, OD-41 and OD-42 | S35-SEC-009, S35-SEC-010, S35-SEC-011, S35-SEC-012, S35-SEC-013, S35-SEC-014, S35-SEC-015 | OD-41, OD-42 | T-S35-SEC-009, T-S35-SEC-010, T-S35-SEC-011, T-S35-SEC-012, T-S35-SEC-013, T-S35-SEC-014, T-S35-SEC-015; change register §11.1; OD-42 (destruction at exit) is unaffected | fixed in candidate.8 |
| CA-1214 | §6.1 | binding | original signatures kept; five results kept separate | S35-SEC-022 | — | T-S35-SEC-022; scenario AS-13 | fixed in candidate.8 |
| CA-1214 | §6.2 | binding | affected period, dependent decisions, quarantine pending independent review | S35-SEC-023 | — | T-S35-SEC-023; scenario AS-14, control PC-05 | fixed in candidate.8 |
| CA-1214 | §6.3 | binding | no deletion, retroactive re-signing or rewriting of signed evidence | S35-SEC-012, S35-SEC-023 | — | T-S35-SEC-012, T-S35-SEC-023; invariant INV-8 | fixed in candidate.8 |
| CA-1214 | §6.4 | binding | additional independent authorisation for high-impact actions | S35-SEC-023, S35-CWG-002 | — | T-S35-SEC-023, T-S35-CWG-002; release needs an independent reviewer, the Causal Warrant Gate and the publication Owner gate | fixed in candidate.8 |
| CA-1214 | §6.5 | binding | residual: compromise of a full governance quorum is not defended against | S35-SEC-023 | — | T-S35-SEC-023; Appendix E §1.5 | fixed in candidate.8 |
| CA-1214 | §6.6 | binding | SUSPECT-record investigation screen | S35-UXP-042 | — | T-S35-UXP-042; Appendix V V4.31 | fixed in candidate.8 |
| CA-1214 | §7.1 | binding | fifteen deterministic scenarios and positive controls | S35-SEC-024 | — | T-S35-SEC-024; Appendix E §1.2 AS-01 to AS-15, PC-01 to PC-05 | fixed in candidate.8 |
| CA-1214 | §7.2 | binding | authority state-transition matrix and safety invariants | S35-SEC-024 | — | T-S35-SEC-024; Appendix E §1.3 TM-01 to TM-18, INV-1 to INV-9 | fixed in candidate.8 |
| CA-1214 | §7.3 | binding | a finite suite does not prove universal security | S35-SEC-024 | — | T-S35-SEC-024 | fixed in candidate.8 |
| CA-1214 | §7.4 | binding | checker mutations reject removal or weakening of the new statements | — | — | checker `check_candidate.py --self-test` rule 3f and its mutations | fixed in candidate.8 |
| CA-1214 | §8 | binding | candidate integrity: candidate.8, candidate.7 failed and superseded, regression comparison | — | — | registry `superseded_candidates`, `regression_baseline`, `candidate8_revisions`; checker `check_candidate.py --self-test` rule 3f | fixed in candidate.8 |
| LIB-C8 | H-1 | High | a stolen suspension credential could keep the Owner authority suspended indefinitely and hold every recovery; no path removed a misused narrowing credential | S35-SEC-011, S35-SEC-014, S35-SEC-016, S35-SEC-018, S35-SEC-023, S35-SEC-028, S35-SEC-029 | OD-41, OD-45, S35-ISSUE-41 | T-S35-SEC-011, T-S35-SEC-014, T-S35-SEC-016, T-S35-SEC-018, T-S35-SEC-023, T-S35-SEC-028, T-S35-SEC-029; scenarios AS-16, AS-18 to AS-20, AS-23, AS-24, PC-06, PC-08; matrix TM-19 to TM-27; invariants INV-10, INV-11, INV-14; checker `check_candidate.py --self-test` rule 3g | fixed in candidate.9 (five revisions bounded by the directive; Owner acknowledgement required) |
| LIB-C8 | H-2 | High | a new Owner key was not bound to the person; a deployment administrator could substitute the key in a pending payload | S35-SEC-009, S35-SEC-010, S35-SEC-013, S35-SEC-015, S35-SEC-025, S35-SEC-026, S35-SEC-027 | OD-45, S35-ISSUE-41 | T-S35-SEC-009, T-S35-SEC-010, T-S35-SEC-013, T-S35-SEC-015, T-S35-SEC-025, T-S35-SEC-026, T-S35-SEC-027; scenarios AS-17, AS-22, AS-25 to AS-28, PC-07, PC-10; matrix TM-28; invariants INV-12, INV-13 | fixed in candidate.9 |
| LIB-C8 | M-1 | Medium | 15-minute start-up grace with the checkpoint log unreachable | S35-SEC-020, S35-SEC-030 | OD-44 | T-S35-SEC-020, T-S35-SEC-030; scenario AS-11b | fixed in candidate.9 |
| LIB-C8 | M-2 | Medium | scope of Owner-signed enrolments undefined and contradictory | S35-SEC-016, S35-SEC-031 | OD-31 | T-S35-SEC-016, T-S35-SEC-031; Appendix E §1.8; Appendix V V4.22; scenario AS-29 | fixed in candidate.9 |
| LIB-C8 | M-3 | Medium | glossary keeps candidate.7 authority terms | — | — | Appendix F glossary: governance key, Owner trust anchor and recovery authority corrected; purpose key and six candidate.9 terms added; checker `check_candidate.py --self-test` rule 3g | fixed in candidate.9 |
| LIB-C8 | M-4 | Medium | OD-21 default contradicts S35-COM-002 and the L-GATE entries | — | OD-21 | OD-21 restated: every L stage ends at an Owner gate, the decision sets only exit evidence; traceability §1 defines the L gates; checker `check_candidate.py --self-test` rule 3g | fixed in candidate.9 |
| LIB-C8 | M-5 | Medium | two one-sentence positionings coexist | — | OD-29, OD-19 | OD-29 default and SAI 3.5 §2.1 note: external use of Appendix V §V1.1 only; checker `check_candidate.py --self-test` rule 3g | fixed in candidate.9 |
| LIB-C8 | M-6 | Medium | custodian and suspension-holder roles and the offline steps undefined | S35-UXP-043 | — | T-S35-UXP-043; Appendix V §V2.1 rows, §V2.2 W9 and W10, screen card V4.32 | fixed in candidate.9 |
| LIB-C8 | M-7 | Medium | Owner stop and revocation: session or signing key | S35-SEC-032 | — | T-S35-SEC-032; Appendix V §V5; Appendix E §1.8; control PC-09 | fixed in candidate.9 |
| LIB-C8 | L-1 | Low | hold payload not bound to the held transition | S35-SEC-018 | — | T-S35-SEC-018; `pending_transition_sha256` in the payload; scenario AS-18 | fixed in candidate.9 |
| LIB-C8 | L-2 | Low | checkpoint-log pre-emption and invalid objects | S35-SEC-020, S35-SEC-030 | OD-44 | T-S35-SEC-020, T-S35-SEC-030; scenario AS-21 | fixed in candidate.9 |
| LIB-C8 | L-3 | Low | S35-SEC-015 says the G0 boundaries are unchanged while tightening them | S35-SEC-015 | — | T-S35-SEC-015; Appendix E §1.5 G0 paragraph; compatibility §5 item 6 | fixed in candidate.9 |
| LIB-C8 | L-4 | Low | zh-TW amendment draft still holds candidate.7 content | — | — | bundle drafts: candidate.7 and candidate.8 parts marked superseded, candidate.9 companion added (informative, outside the bound content) | fixed in candidate.9 in the bundle drafts |
| LIB-C8 | L-5 | Low | no CSP violation reporting; no Trusted Types for CSP-T1 | — | OD-24, S35-ISSUE-31 | Appendix V §V8.2: Cross-Origin-Opener-Policy added; reporting and Trusted Types recorded for the OD-24 review because S35-FEN-002 fixes both CSP targets exactly | partly fixed in candidate.9; remainder residual until OD-24 |
| LIB-C8 | L-6 | Low | scenario suite lacks liveness and substitution scenarios | S35-SEC-024 | — | T-S35-SEC-024; Appendix E §1.2 AS-11b, AS-16 to AS-30, PC-06 to PC-10; §1.3 TM-19 to TM-30, INV-10 to INV-16 | fixed in candidate.9 |
| CA-1215 | LIB.1.1 | binding | bounded emergency suspension that cannot become a permanent denial of service | S35-SEC-011, S35-SEC-028 | OD-41, OD-45 | T-S35-SEC-011, T-S35-SEC-028; scenarios AS-16, AS-23; invariant INV-10 | fixed in candidate.9 |
| CA-1215 | LIB.1.2 | binding | a compromised suspension credential cannot extend a suspension repeatedly | S35-SEC-016, S35-SEC-028 | — | T-S35-SEC-016, T-S35-SEC-028; scenario AS-16; matrix TM-19, TM-24; invariant INV-11 | fixed in candidate.9 |
| CA-1215 | LIB.1.3 | binding | it cannot prevent its own revocation | S35-SEC-029 | — | T-S35-SEC-029; scenario AS-20; matrix TM-23, TM-27 | fixed in candidate.9 |
| CA-1215 | LIB.1.4 | binding | it cannot block legitimate governance recovery | S35-SEC-011, S35-SEC-018, S35-SEC-029 | — | T-S35-SEC-011, T-S35-SEC-018, T-S35-SEC-029; scenarios AS-18, AS-24; control PC-08 | fixed in candidate.9 |
| CA-1215 | LIB.1.5 | binding | it cannot seize Owner authority | S35-SEC-016, S35-SEC-028 | — | T-S35-SEC-016, T-S35-SEC-028; scenario AS-03; invariant INV-13 | fixed in candidate.9 |
| CA-1215 | LIB.1.6 | binding | containment, investigation, audit access and fail-closed consequential operations are kept | S35-SEC-023, S35-SEC-028 | — | T-S35-SEC-023, T-S35-SEC-028; scenarios AS-23, AS-30; control PC-06; invariants INV-14, INV-16 | fixed in candidate.9 |
| CA-1215 | LIB.2.1 | binding | key possession, identity continuity, governance authorisation and Owner succession are separate | S35-SEC-025 | — | T-S35-SEC-025; Appendix E §1.6; invariant INV-12 | fixed in candidate.9 |
| CA-1215 | LIB.2.2 | binding | a valid signature or proof of possession does not establish the legitimate Owner | S35-SEC-025, S35-SEC-026 | — | T-S35-SEC-025, T-S35-SEC-026; scenarios AS-17, AS-26; matrix TM-28 | fixed in candidate.9 |
| CA-1215 | LIB.2.3 | binding | normal rotation, lost-key recovery, compromised-key replacement and institutional succession | S35-SEC-010, S35-SEC-013, S35-SEC-027 | OD-45 | T-S35-SEC-010, T-S35-SEC-013, T-S35-SEC-027; controls PC-01, PC-07, PC-10; scenarios AS-05, AS-12, AS-27 | fixed in candidate.9 |
| CA-1215 | LIB.2.4 | binding | independently established identity and governance authority | S35-SEC-009, S35-SEC-026 | — | T-S35-SEC-009, T-S35-SEC-026; scenario AS-22 | fixed in candidate.9 |
| CA-1215 | LIB.3 | binding | threshold properties, historical integrity, rollback protection and scientific acceptance contracts preserved | S35-SEC-017, S35-SEC-020, S35-SEC-022, S35-SEC-030 | OD-43, OD-44 | T-S35-SEC-017, T-S35-SEC-020, T-S35-SEC-022, T-S35-SEC-030; registry `regression_baseline` (base, candidate.7, candidate.8); checker `check_candidate.py --self-test` rules 3f and 3g; G0, Causal Warrant Gate and Discovery protocols unchanged | fixed in candidate.9 |
| CA-1215 | LIB.4 | binding | no unnecessary human involvement in ordinary research workflows | S35-SEC-031, S35-SEC-032 | — | T-S35-SEC-031, T-S35-SEC-032; Appendix E §1.7 design rationale; Appendix V §V2.2 W1 to W8 unchanged, W9 and W10 occur only for authority actions | fixed in candidate.9 |
| CA-1215 | LIB.5 | binding | design chosen and justified; adversarial evaluation | S35-SEC-024 | — | T-S35-SEC-024; Appendix E §1.7 rejected alternatives and adversarial table; scenarios AS-16 to AS-30 | fixed in candidate.9 |
| CA-1215 | LIB.6 | binding | previous requirements and negative results preserved | — | — | registry `candidate9_revisions` with directions; change register §12.1; checker `check_candidate.py --self-test` rule 3g and its mutations | fixed in candidate.9 |
| CA-1215 | LIB.7 | binding | full specification regression and a fresh independent review | — | — | regression outputs in the candidate.9 bundle `checks/`; the independent review is outside this candidate's bound content | regression run in candidate.9; independent review pending |
| LIB-C9 | H-A | High | a planned succession treated a signature of the routine Owner key as the outgoing Owner's consent; a suspension did not stop it | S35-SEC-011, S35-SEC-013, S35-SEC-025, S35-SEC-027, S35-SEC-028, S35-SEC-033 | OD-45, S35-ISSUE-41 | T-S35-SEC-011, T-S35-SEC-013, T-S35-SEC-025, T-S35-SEC-027, T-S35-SEC-028, T-S35-SEC-033; scenarios AS-12 and AS-31, controls PC-10 and PC-11; matrix TM-11, TM-28, TM-31, TM-32; invariants INV-13, INV-17; checker `check_candidate.py --self-test` rule 3h | fixed in candidate.10 |
| LIB-C9 | M-A | Medium | in GOVERNANCE_DEGRADED one stolen suspension credential could move the deployment to SUSPENDED_NO_RECOVERY | S35-SEC-011, S35-SEC-014, S35-SEC-028, S35-SEC-036 | OD-43 | T-S35-SEC-011, T-S35-SEC-014, T-S35-SEC-028, T-S35-SEC-036; scenario AS-32; matrix TM-14 split into TM-14 and TM-33; invariants INV-11, INV-18; checker `check_candidate.py --self-test` rule 3h | fixed in candidate.10 (S35-SEC-014 bounded by the directive; Owner acknowledgement required) |
| LIB-C9 | M-B | Medium | the second authoriser of dual control could be a puppet key enrolled by a stolen Owner key; irreversible dataset quarantine was not a consequential operation | S35-SEC-028, S35-SEC-031, S35-SEC-034 | OD-45 | T-S35-SEC-028, T-S35-SEC-031, T-S35-SEC-034; scenario AS-23 restated, AS-29 restated, AS-33, control PC-12; matrix TM-29, TM-35; invariant INV-19; Appendix V §V5 note on D13b | fixed in candidate.10 |
| LIB-C9 | M-C | Medium | contradictory rules on whether a hold by a suspended Owner key counts | S35-SEC-011, S35-SEC-018, S35-SEC-029, S35-SEC-035 | — | T-S35-SEC-011, T-S35-SEC-018, T-S35-SEC-029, T-S35-SEC-035; scenarios AS-25 and AS-28 restated, AS-36; matrix TM-05, TM-08, TM-23; invariant INV-20; Appendix E §1.1 key-state table and Appendix V §V9.16; checker `check_candidate.py --self-test` rule 3h | fixed in candidate.10 (S35-SEC-018 and S35-SEC-029 reconciled; Owner acknowledgement required) |
| LIB-C9 | L-a | Low | suspensions by different credentials could be chained | S35-SEC-028, S35-SEC-036 | OD-41 | T-S35-SEC-028, T-S35-SEC-036; scenario AS-34; matrix TM-02, TM-19 and TM-34 | fixed in candidate.10 |
| LIB-C9 | L-b | Low | identity records not checked against the custodian's own offline checkpoint; registered channels could lie in the deployment administrators' domain | S35-SEC-025, S35-SEC-026 | — | T-S35-SEC-025, T-S35-SEC-026; scenario AS-35; Appendix E §1.6 identity records | fixed in candidate.10 |
| LIB-C9 | L-c | Low | matrix rows TM-23 and TM-30 left the Owner key's sub-state undefined | S35-SEC-024 | — | T-S35-SEC-024; matrix TM-23 and TM-30 restated, TM-34 | fixed in candidate.10 |
| LIB-C9 | L-d | Low | the resolution of a reconstruction hold did not say whom to verify and how | S35-SEC-014 | — | T-S35-SEC-014; matrix TM-15 restated | fixed in candidate.10 |
| LIB-C9 | L-e | Low | screen V4.22 still titled with the candidate.7 term for governance keys | — | — | Appendix V V4.22 renamed Keys and authority status; checker `check_candidate.py --self-test` rule 3h | fixed in candidate.10 |
| LIB-C9 | L-f | Low | custodian response target equal to the enrolment notice; Cross-Origin-Opener-Policy without a statement; byte-code file written into the bundle; CSP reporting, positioning and checkpoint-log outage handling open | S35-SEC-031, S35-FEN-014 | OD-24, OD-29, OD-44, S35-ISSUE-31 | T-S35-SEC-031, T-S35-FEN-014; Appendix V §V2.2 W9 and W10 (12-hour target for Owner-signed enrolment notices); Appendix V §V8.2; the bundle's REPRODUCE.sh runs Python with byte-code writing disabled | partly fixed in candidate.10; CSP reporting and Trusted Types stay with OD-24, the positioning with OD-29, and alerting for a long checkpoint-log outage with OD-44 |
| LIB-C10 | M-1 | Medium | during an investigation a key enrolled through the review-key enroller that deployment configuration pins (`LAB_BRAIN_REVIEW_AUTHORITIES`) qualified as the second authoriser of dual control with no age or source limit, so a deployment administrator holding a stolen Owner key could pin an enroller, enrol a key and pass dual control | S35-SEC-024, S35-SEC-034 | OD-45, S35-ISSUE-41 | T-S35-SEC-024, T-S35-SEC-034; scenario AS-37, control PC-12 and the scenario fixture restated; invariant INV-19 restated; Appendix E §1.7 (adversary table) and §1.8, Appendix V, glossary; checker `check_candidate.py --self-test` rule 3i | fixed in candidate.11 (both statements strengthened; NOT ACTIVE until reviewed and approved) |
| LIB-C10 | L-1 | Low | a contest through the Owner-bound account session voids a planned succession's consent and can be repeated | S35-SEC-033, S35-SEC-035 | OD-45 | T-S35-SEC-033, T-S35-SEC-035 | open; recorded for the work before L4; not changed by candidate.11 (M-1 only) |
| LIB-C10 | L-2 | Low | a degraded deployment with an open investigation is named CONTAINED in TM-33 but GOVERNANCE_DEGRADED in TM-34 and TM-35, and the wait until k governance keys exist again is unreachable in the matrix | S35-SEC-014, S35-SEC-024, S35-SEC-036 | OD-43 | T-S35-SEC-014, T-S35-SEC-024, T-S35-SEC-036 | open; recorded for the work before L4; not changed by candidate.11 (M-1 only) |
| LIB-C10 | L-3 | Low | no Appendix V decision row or screen for a contest through the account session; V4.32 lacks the planned-succession consent step | S35-SEC-035 | — | T-S35-SEC-035 | open; recorded for the work before L4; not changed by candidate.11 (M-1 only) |
| LIB-C10 | L-4 | Low | the checker did not reject a weakened INV-19, and no scenario covered M-1 or L-1 | S35-SEC-024 | — | T-S35-SEC-024; checker `check_candidate.py --self-test` rule 3i (INV-19 phrases), scenario AS-37 | partly answered in candidate.11 (INV-19 and AS-37 for M-1); a full-text check of the other invariants and the L-1 scenario stay open |

## 12. Candidate.9 revision (`3.5.0-master-candidate.8` → `3.5.0-master-candidate.9`)

A targeted repair of candidate.8 after its independent review (LIB-C8, 90.5/100, two High findings) and the Chief Auditor final targeted closure of 2026-12-15 (LIB section, CA-1215). No identifier is removed, renumbered or re-keyed. 9 statements are added (S35-SEC-025 to S35-SEC-032, S35-UXP-043; end of the §4 SEC and UXP rows) and 11 are revised (§12.1).

| Item | Content |
|---|---|
| Previous version | `3.5.0-master-candidate.8` (NOT ACTIVE; review FAILED, LIB-C8 90.5); superseded and kept in the registry block `superseded_candidates` with its patch, manifest and bundle root hashes; active remains SAI 3.4 `3.4.0-phased.1` with SAI 3.3 |
| Proposed change | separation of possession, identity, continuity, governance authorisation and succession (S35-SEC-025 to S35-SEC-027, Appendix E §1.6); bounded emergency authority, threshold narrowing and bounded holds (S35-SEC-028, S35-SEC-029, §1.7); confirmed checkpoint read and valid-object rule (S35-SEC-030); purpose-key enrolment table and Owner narrowing through the account session (S35-SEC-031, S35-SEC-032, §1.8); custodian and suspension-holder roles (S35-UXP-043, Appendix V §V2.1, §V2.2, V4.32); revisions of §12.1; OD-45 added, OD-21, OD-29 and OD-41 restated (§12.2); S35-ISSUE-41 added; glossary corrected; registry blocks `authority_model`, `rollback_protection`, `authority_scenarios`, `review_findings`, `candidate9_revisions` and `regression_baseline` extended; checker rule 3g and its mutations |
| Rationale and evidence | LIB-C8 findings H-1, H-2, M-1 to M-7 and L-1 to L-6; Chief Auditor final targeted closure of 2026-12-15, LIB section |
| Affected requirements and interfaces | S35-SEC-009, S35-SEC-010, S35-SEC-011, S35-SEC-013, S35-SEC-014, S35-SEC-015, S35-SEC-016, S35-SEC-018, S35-SEC-020, S35-SEC-023, S35-SEC-024; program interfaces change only when L4 is implemented, and this candidate changes no code |
| Compatibility and migration impact | SAI 3.3 and 3.4 and ACTIVE_SPEC.yaml are byte-identical; no database migration; the G0 and Discovery acceptance protocols are byte-identical apart from the version line; the G0 enrolment rules are unchanged (Appendix E §1.8) |
| Affected tests and acceptance | only planned tests T-S35-… are added, all with `tests: []`; G0–G9, G-D, T-SPEC-001 and T-SPEC-002 are unchanged |
| Owner approval and activation status | not approved; NOT ACTIVE; activation only through activation-proposal.md; the `bounded_by_directive` revisions of §12.1 need the Owner's explicit acknowledgement at activation |

### 12.1 Revised statements

Each revision either strengthens a statement (every candidate.8 obligation and acceptance item is kept and more is required) or is `bounded_by_directive`: it bounds, in time or count, a power that one credential held in candidate.8, because the Chief Auditor directive of 2026-12-15 requires that a compromised suspension credential cannot extend a suspension repeatedly, prevent its own revocation or block legitimate recovery (LIB-C8 H-1). Such a revision names exactly what it relaxes and the compensating controls, keeps every other obligation, records `owner_authorization: null` and the directive's file hash, and is flagged for the Owner's acknowledgement at activation; it is not presented as a strengthening. The checker compares every candidate.5, candidate.7 and candidate.8 statement with the digests in the registry block `regression_baseline` and accepts a difference only when it is listed here and in `candidate9_revisions` (or, for candidate.7 digests, in `candidate8_revisions`) with an allowed direction and its candidate.9 digest.

| Statement | Direction | Finding | What is retained | What it relaxes | Compensating controls |
|---|---|---|---|---|---|
| S35-SEC-009 | strengthened | LIB-C8 H-2; CA 2026-12-15 LIB item 2 | every candidate.8 sentence and check is kept unchanged; identity records and the separation of possession from identity are added | — | — |
| S35-SEC-010 | strengthened | LIB-C8 H-2; CA 2026-12-15 LIB item 2 | every candidate.8 sentence and check is kept unchanged; each governance signature on a rotation now also carries an out-of-band identity verification | — | — |
| S35-SEC-011 | bounded_by_directive | LIB-C8 H-1; CA 2026-12-15 LIB item 1 | any single holder can still suspend the Owner key at once; the Owner key's own loss or compromise statement still revokes it at once; no single credential can revoke the Owner key or install a key; a self-placed suspension is still lifted only by a threshold transition after notice; stops and revocations stay available; with OD-43 undecided the deployment stays suspended | a suspension signed by anyone other than the Owner key no longer lasts until a threshold transition: it ends after at most 72 hours, or earlier by an immediate threshold lifting without notice; a suspension no longer holds a pending replacement, revocation or succession of the suspended key | after the maximum every consequential operation needs an independent second authorisation until k governance keys close the investigation; one suspension or report per credential per 30 days; k governance keys can suspend the credential at once; audit access is never blocked; the Owner key's own suspension keeps the candidate.8 rule |
| S35-SEC-013 | strengthened | LIB-C8 H-2; CA 2026-12-15 LIB item 2 | every candidate.8 sentence and check is kept unchanged; identity verification and the appointing authority's attestation are added | — | — |
| S35-SEC-014 | bounded_by_directive | LIB-C8 H-1, H-2; CA 2026-12-15 LIB items 1 and 2 | recovery failure, controlled reconstruction under a new trust root, the 7-day notice, the start-up genesis comparison, the read-only import and the SUSPECT marking are unchanged; a hold by any working old credential still stops a reconstruction | a hold by an old credential that is suspended, reported lost or compromised, or revoked no longer stops a reconstruction; each old credential can hold one reconstruction once; the designated principal can resolve a hold with fresh identity verifications | 7-day notice sent to registered channels outside the deployment; the principal's identity is verified out of band by every new custodian; the new ceremony's in-person identity checks; the read-only import and SUSPECT marking are unchanged |
| S35-SEC-015 | strengthened | LIB-C8 L-3, H-2 | every candidate.8 actor, refusal, audit event and G0 rule is kept; the G0 sentence now states that the lifecycle adds only listed L4 tightenings, and key or contact substitution in a pending transition is added to the refused acts | — | — |
| S35-SEC-016 | bounded_by_directive | LIB-C8 H-1, H-2, M-2; CA 2026-12-15 LIB items 1 and 2 | the three disjoint classes, the transition list, the never-reinstated rule and every threshold sentence are kept; narrowing actions stay available to any single holder | narrowing actions of a single holder are bounded: a suspension by a holder other than the Owner key has a maximum duration, each credential records one suspension or report per 30 days and one hold per transition; the lifting of a suspension placed by someone other than the Owner key is no longer an authority transition with a notice period but an immediate threshold action or the end of the bounded period | dual control of consequential operations while an investigation is open; immediate threshold suspension of a misused credential; transitions still need k governance signatures and identity verifications; audit access never blocked |
| S35-SEC-018 | bounded_by_directive | LIB-C8 H-1, H-2, L-1; CA 2026-12-15 LIB items 1 and 2 | the canonical payload, the domain tag, replay protection, proof of possession, notice periods and the self-authorised-root refusal are kept; every holder can still hold a pending transition | each credential may hold a given transition once; holds by suspended, reported or revoked credentials no longer count; narrowing actions cannot be held | a hold binds the transition's hash; a contest by the subject key requires k fresh identity verifications made after the hold; one pending transition per subject; k is re-verified at commit; the notice period is 7 days when any verification was remote |
| S35-SEC-020 | strengthened | LIB-C8 M-1, L-2 | every candidate.8 check is kept; the 15-minute tolerance for an unreadable log now applies only after a confirmed read in the current process, so there is no start-up grace, and invalid or pre-empting log objects are ignored | — | — |
| S35-SEC-023 | bounded_by_directive | LIB-C8 H-1; CA 2026-12-15 LIB item 1 | the affected period, the dependency computation, the per-record independent review, the unchanged Causal Warrant Gate, quarantine as a flag, the never-edited history and the residual quorum assumption are kept; a statement by the key's own holder and a confirmed report quarantine exactly as before | a quarantine opened by a third-party compromise report against the Owner key no longer needs a per-record review when k governance keys reject the report | only k governance keys can reject; consequential use is refused until then; the per-record review path is unchanged; the Owner key's own statement and a confirmed report quarantine as before |
| S35-SEC-024 | strengthened | LIB-C8 L-6; CA 2026-12-15 LIB item 4 | every candidate.8 scenario, control, matrix row and invariant and the finite-suite disclaimer are kept; the suite grows | — | — |

### 12.2 Restated Owner decisions and issues

| Item | Candidate.8 | Candidate.9 | Why it is not a silent rewrite |
|---|---|---|---|
| OD-21 | default: L stages are not gates | every L stage ends at an Owner gate (S35-COM-002); the decision sets only each gate's exit evidence; until decided, the evidence listed in roadmap §5 | the candidate.8 default contradicted S35-COM-002 and the L-GATE entries (LIB-C8 M-4); the new default adds an Owner gate and drops none |
| OD-29 | default: S35-GOV-002 in force, proposed text without effect | the same, plus: external and design-partner positioning uses only Appendix V §V1.1 until decided | adds a restriction on external use (LIB-C8 M-5); the statement and its acceptance are unchanged |
| OD-41 | suspension-credential holders A1, A2 or B, suspension without a time bound | the same options and default, with the bounds of S35-SEC-028 and S35-SEC-029 under every option | bounds a single credential's power as the directive requires (LIB-C8 H-1); the options, the default and the recommendation are unchanged |
| OD-45 | — | added: institutional appointing authority and the bounds of emergency authority | new decision; its default (no appointing authority) adds no path to an Owner change |
| S35-ISSUE-41 | — | added | records LIB-C8 H-1 and H-2 and the chosen handling |

## 13. Candidate.10 revision (`3.5.0-master-candidate.9` → `3.5.0-master-candidate.10`)

A targeted repair of candidate.9 after its independent review (LIB-C9, 93.75/100, one High finding H-A and three Medium findings M-A to M-C). No identifier is removed, renumbered or re-keyed. 5 statements are added (S35-SEC-033 to S35-SEC-036 and S35-FEN-014; end of the §4 SEC and FEN rows) and 11 are revised (§13.1).

| Item | Content |
|---|---|
| Previous version | `3.5.0-master-candidate.9` (NOT ACTIVE; review FAILED, LIB-C9 93.75); superseded and kept in the registry block `superseded_candidates` with its patch, manifest and bundle root hashes; active remains SAI 3.4 `3.4.0-phased.1` with SAI 3.3 |
| Proposed change | planned-succession consent verified out of band and voided by a suspension, report, investigation or contest of the outgoing key (S35-SEC-033, Appendix E §1.6); qualifying second authoriser and irreversible actions as consequential operations (S35-SEC-034, §1.7, §1.8); one hold rule (S35-SEC-035); suspension bounds in every state and across credentials within one investigation (S35-SEC-036); identity records checked against the custodian's offline checkpoint; Cross-Origin-Opener-Policy as S35-FEN-014; revisions of §13.1; OD-45 extended and S35-ISSUE-41 updated (§13.2); Appendix E §1.1 to §1.3 and §1.6 to §1.8 and Appendix V W9, W10, V4.22, §V5, §V8.2 and §V9.16 aligned; registry blocks `authority_model`, `authority_scenarios`, `review_findings`, `candidate10_revisions` and `regression_baseline` extended; checker rule 3h and its mutations |
| Rationale and evidence | LIB-C9 findings H-A, M-A, M-B, M-C and L-a to L-f |
| Affected requirements and interfaces | S35-SEC-011, S35-SEC-013, S35-SEC-014, S35-SEC-018, S35-SEC-024, S35-SEC-025, S35-SEC-026, S35-SEC-027, S35-SEC-028, S35-SEC-029, S35-SEC-031; program interfaces change only when L4 is implemented, and this candidate changes no code |
| Compatibility and migration impact | SAI 3.3 and 3.4 and ACTIVE_SPEC.yaml are byte-identical; no database migration; the G0 and Discovery acceptance protocols are byte-identical apart from the version line; the G0 enrolment rules are unchanged (Appendix E §1.8) |
| Affected tests and acceptance | only planned tests T-S35-… are added, all with `tests: []`; G0–G9, G-D, T-SPEC-001 and T-SPEC-002 are unchanged |
| Owner approval and activation status | not approved; NOT ACTIVE; activation only through activation-proposal.md; the `bounded_by_directive` and `reconciled` revisions of §13.1 need the Owner's explicit acknowledgement at activation |

### 13.1 Revised statements

Each revision either strengthens a statement (every candidate.9 obligation and acceptance item is kept and more is required), is `bounded_by_directive` (it bounds a power that one credential held in candidate.9, as the Chief Auditor directive of 2026-12-15 requires), or is `reconciled` (it removes a contradiction between candidate.9 statements by adopting the rule that another candidate.9 statement already stated). A `bounded_by_directive` or `reconciled` revision names exactly what it relaxes and the compensating controls, keeps every other obligation, records `owner_authorization: null`, and is flagged for the Owner's acknowledgement at activation; it is not presented as a strengthening. The checker compares every candidate.5, candidate.7, candidate.8 and candidate.9 statement with the digests in the registry block `regression_baseline` and accepts a difference only when it is listed here and in `candidate10_revisions` with an allowed direction and its candidate.10 digest.

| Statement | Direction | Finding | What is retained | What it relaxes | Compensating controls |
|---|---|---|---|---|---|
| S35-SEC-011 | bounded_by_directive | LIB-C9 H-A, M-C; CA 2026-12-15 LIB items 1.3, 1.4 and 2.2 | every candidate.9 obligation is kept except the one named under relaxes: any single holder still suspends at once; the suspended Owner key still signs stops, envelope revocations and holds; a single credential still cannot revoke, lift, extend or install; a pending replacement, revocation or succession is still not held by the suspension. Added: a suspension or report voids the suspended key's consent to a planned succession, and the bounds hold in every state | a hold signed by the Owner key after k governance keys suspended it no longer counts (candidate.9 S35-SEC-011 counted every hold of a suspended Owner key, while S35-SEC-018 and S35-SEC-029 counted none; LIB-C9 M-C) | the Owner person's contest through the Owner-bound account session with MFA counts whatever the key's state (S35-SEC-035); a hold by the Owner key suspended only by a single holder or by itself still counts once per transition; a threshold suspension is itself a narrowing action of k governance keys |
| S35-SEC-013 | strengthened | LIB-C9 H-A; CA 2026-12-15 LIB items 2.1 to 2.3 | every candidate.9 sentence and check is kept; a planned succession additionally needs the outgoing Owner's consent verified through the outgoing Owner's registered channel by each signing custodian, and that consent is void once the outgoing key is suspended, reported, revoked, under investigation or contested | — | — |
| S35-SEC-014 | bounded_by_directive | LIB-C9 M-A, L-d; CA 2026-12-15 LIB items 1.1 and 1.4 | every candidate.9 obligation is kept except the one named under relaxes: reconstruction, its record, notice, holds, start-up comparison, banner, read-only import and SUSPECT marking are unchanged; the resolution of a reconstruction hold additionally reaches the holder through the holder's registered channel | a suspension or compromise report of the Owner key by a single holder other than that key, in a deployment with fewer than k usable governance keys, no longer leaves the deployment suspended until controlled reconstruction (candidate.9 TM-14); it ends after at most 72 hours | the investigation keeps every consequential and irreversible operation under dual control with a qualifying second authoriser (S35-SEC-034) until a threshold exists again and closes it; the Owner key's own loss or compromise statement or self-placed suspension still leads to reconstruction; daily escalation to every registered channel; scenario AS-32 and invariant INV-18 |
| S35-SEC-018 | reconciled | LIB-C9 M-C | every candidate.9 sentence and check is kept except the hold sentence named under relaxes: every hold that counted in candidate.9 still counts, holds stay bound to one transition and once per credential, and narrowing actions still cannot be held | a hold signed by the Owner key while a single holder or the Owner key itself has suspended it counts once per transition (candidate.9 S35-SEC-018 voided every hold of a suspended credential, while S35-SEC-011, AS-28 and TM-08 counted it; LIB-C9 M-C), aligning with S35-SEC-011 | the hold is bound to one pending transition and counts once; on a transition of the Owner identity it is a contest answered only by a resolution with k fresh identity verifications of the Owner made after it; narrowing actions cannot be held; a threshold suspension voids it; scenario AS-36 and invariant INV-20 |
| S35-SEC-024 | strengthened | LIB-C9 H-A, M-A, M-B, M-C, L-a, L-b | every candidate.9 scenario, control, matrix row and invariant is kept; six scenarios, two controls, five matrix rows and four invariants are added | — | — |
| S35-SEC-025 | strengthened | LIB-C9 H-A, L-b; CA 2026-12-15 LIB items 2.1 and 2.2 | every candidate.9 sentence and check is kept; the evidence of a planned succession's consent is now an identity fact verified out of band, and registered channels must lie outside the deployment administrators' domain | — | — |
| S35-SEC-026 | strengthened | LIB-C9 L-b | every candidate.9 sentence and check is kept; the offline tool additionally uses only identity records that match the custodian's own offline checkpoint, and registered channels must lie outside the deployment administrators' domain | — | — |
| S35-SEC-027 | strengthened | LIB-C9 H-A | every candidate.9 sentence and check is kept; R4 planned succession additionally needs the outgoing Owner's consent verified through the outgoing Owner's registered channel | — | — |
| S35-SEC-028 | strengthened | LIB-C9 H-A, M-A, M-B, L-a | every candidate.9 sentence and check is kept, including that a suspension never holds a replacement, revocation or succession of the suspended key; added: the suspension voids that key's consent to a planned succession, the second authoriser must qualify, irreversible actions are consequential, and the bounds hold in every state and across credentials within one investigation | — | — |
| S35-SEC-029 | reconciled | LIB-C9 M-C | every candidate.9 sentence and check is kept except the hold sentence named under relaxes: threshold narrowing stays immediate and unholdable, holds stay bound to one transition and once per credential, a subject hold is still a contest, one transition per subject, k re-verified at commit | a hold signed by the Owner key while a single holder or the Owner key itself has suspended it counts once per transition (candidate.9 S35-SEC-029 voided every hold of a suspended credential, while S35-SEC-011, AS-28 and TM-08 counted it; LIB-C9 M-C), aligning with S35-SEC-011 | the hold is bound to one pending transition and counts once; on a transition of the Owner identity it is a contest answered only by a resolution with k fresh identity verifications of the Owner made after it; narrowing actions cannot be held; a threshold suspension voids it; scenario AS-36 and invariant INV-20 |
| S35-SEC-031 | strengthened | LIB-C9 M-B, L-f | every candidate.9 sentence and check is kept; every enrolment is additionally announced to every suspension-credential holder, and the custodian response target for an Owner-signed enrolment notice is 12 hours | — | — |

### 13.2 Restated Owner decisions and issues

| Item | Candidate.9 | Candidate.10 | Why it is not a silent rewrite |
|---|---|---|---|
| OD-45 | appointing authority; bounds 72 hours, one per 30 days, 30-day confirmations, 24-hour enrolment notice, 7-day remote recovery notice | the same, plus the 30-day minimum age of an Owner-enrolled second-authoriser key (S35-SEC-034) and the 12-hour response target for Owner-signed enrolment notices (S35-SEC-031) | adds two proposed values; the options, the default and the recommendation are unchanged |
| S35-ISSUE-41 | records LIB-C8 H-1 and H-2 | also records LIB-C9 H-A, M-A and M-C and their handling | adds to the record; the chosen handling A is unchanged |

## 14. Candidate.11 amendment (`3.5.0-master-candidate.10` → `3.5.0-master-candidate.11`)

A targeted amendment of candidate.10, which the Owner approved on 2026-12-16 at commit `61708bc685c0eb070e7618264d687b6dabe31001` and which is active as the architectural basis (registry block `amended_active_version`; its bound files are never edited, S35-GOV-015). It answers only the Medium finding M-1 of the independent review LIB-C10 (97.25/100), which the Owner made a gate before L4 implementation. No identifier is added, removed, renumbered or re-keyed; 2 statements are revised, both strengthened (§14.1). Version name: the `3.5.0-master-candidate.N` line of OD-19 option A, its recorded default (OD-19 stays OPEN under S35-GOV-016).

| Item | Content |
|---|---|
| Previous version | `3.5.0-master-candidate.10` (ACTIVE as the architectural basis since 2026-12-16, branch `sai-3.5-activation`, commit `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`); recorded with its content hashes in the registry block `amended_active_version`; it stays active until the Owner approves another version |
| Proposed change | the second authoriser's 30-day age and exposure condition applies to keys of every enroller, and the time of an enrolment is taken only from its entry in the external authority checkpoint log (S35-SEC-034, Appendix E §1.7 and §1.8); INV-19 covers every enroller; scenario AS-37; S35-SEC-024 counts thirty-eight scenarios |
| Rationale and evidence | LIB-C10 finding M-1; the Owner's order of 2026-12-16 that both Medium findings be fixed before implementation |
| Affected requirements and interfaces | S35-SEC-024, S35-SEC-034; program interfaces change only when L4 is implemented (the deployment then writes every purpose-key enrolment to the external checkpoint log); this candidate changes no code |
| Compatibility and migration impact | SAI 3.3 and 3.4 and ACTIVE_SPEC.yaml are byte-identical to the base; no database migration; the G0 enrolment rules are unchanged; the 30-day and 12-hour values the Owner confirmed for OD-45 are unchanged |
| Affected tests and acceptance | planned tests T-S35-SEC-024 and T-S35-SEC-034 gain scenario AS-37; all keep `tests: []`; G0–G9, G-D, T-SPEC-001 and T-SPEC-002 are unchanged |
| Owner approval and activation status | not approved; NOT ACTIVE; candidate.10 stays active; activation only after an independent review and the Owner's own approval of this version and its full commit |

### 14.1 Revised statements

Each revision strengthens a statement: every candidate.10 obligation and acceptance item is kept and more is required. Nothing is relaxed.

| Statement | Direction | Finding | What is retained | What it relaxes | Compensating controls |
|---|---|---|---|---|---|
| S35-SEC-024 | strengthened | LIB-C10 M-1 | every candidate.10 sentence, scenario, control, matrix row and invariant is kept; AS-37 is added and the suite counts thirty-eight scenarios | — | — |
| S35-SEC-034 | strengthened | LIB-C10 M-1 | every candidate.10 sentence and check is kept, including that a key the Owner signing key enrolled later or during the investigation never qualifies and that R1 qualifies; added: the 30-day age and exposure condition holds for keys of every enroller, the enrolment time comes only from the external checkpoint log, a key without a log entry never qualifies, and pinning a new enroller makes no key qualify sooner | — | — |

### 14.2 Restated Owner decisions and issues

| Item | Candidate.10 | Candidate.11 | Why it is not a silent rewrite |
|---|---|---|---|
| OD-45 | the 30-day minimum age of an Owner-enrolled second-authoriser key and the 12-hour response target, both confirmed by the Owner on 2026-12-16 | the same 30 days applied to the second-authoriser key of every enroller, timed by the external checkpoint log; the 12-hour target unchanged | the confirmed values are kept; only the scope of the age rule widens, which removes no protection |
| S35-ISSUE-41 | records LIB-C8 H-1 and H-2 and LIB-C9 H-A, M-A and M-C | also records LIB-C10 M-1 and its handling | adds to the record; the chosen handling A is unchanged |
