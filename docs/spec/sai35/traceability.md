# SAI 3.5 — Appendix K: Traceability matrix (requirement → component → test → gate → phase)

Version: `3.5.0-master-candidate.10`. Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`.
Authority: normative. Every row is generated from, and checked against, the
[registry](normative-statements.yaml) by the [candidate checker](check_candidate.py). Supersedes the
`3.5.0-discovery-candidate.1` version of this file (kept in git history).

## 1. How to use this matrix

- **Owner component**: the component of [Appendix B](architecture-end-to-end.md) §2 that must
  implement the requirement and own its test.
- **Planned test**: `T-S35-<AREA>-NNN`, specified by the acceptance clause of the statement in
  [SAI 3.5](../SAI_3.5.md) §3. Planned tests are obligations, never evidence; none is implemented.
- **Gates**: the SAI 3.4 G gates and SAI 3.5 G-D levels whose evidence would show the requirement in
  operation. A gate here is never satisfied by the requirement's test alone.
- **L gates**: `L0-GATE` to `L5-GATE` and `LR-GATE` are the Owner gates at which each L stage of
  the [roadmap](roadmap.md) §5 ends (S35-COM-002); they name an Owner decision, never test
  evidence, and the evidence each requires is decided under OD-21 (candidate.9, LIB-C8 M-4).
- **Phase**: the [roadmap](roadmap.md) phase in which the requirement must be built.
- **Status**: complete, partial, proposed, blocked or untested, with evidence in
  [implementation status](implementation-status.md).
- Inherited SAI 3.3 and SAI 3.4 links are in [compatibility.md](compatibility.md) §4.

## 2. Matrix

| Requirement | Key | Owner component | Planned test | Gates | Phase | Status |
|---|---|---|---|---|---|---|
| S35-GOV-001 | `gov.precedence` | SpecMaintenance | T-S35-GOV-001 | G-D0 | P35-0 | complete |
| S35-GOV-002 | `gov.product_target` | SpecMaintenance | T-S35-GOV-002 | G-D1, G-D2, G-D3, G-D4 | P35-0 | complete |
| S35-GOV-003 | `gov.product_category` | CampaignOrchestrator | T-S35-GOV-003 | G9, G-D1 | P35-4 | proposed |
| S35-GOV-004 | `gov.claim_discipline` | SpecMaintenance | T-S35-GOV-004 | G-D0, G-D1, G-D2, G-D3, G-D4 | P35-0 | partial |
| S35-GOV-005 | `gov.not_active` | SpecMaintenance | T-S35-GOV-005 | G-D0 | P35-0 | complete |
| S35-LIFE-001 | `life.persisted_stages` | CampaignOrchestrator | T-S35-LIFE-001 | G8, G-D1 | P35-2 | partial |
| S35-LIFE-002 | `life.campaign_states` | CampaignOrchestrator | T-S35-LIFE-002 | G8, G-D1 | P35-2 | proposed |
| S35-LIFE-003 | `life.termination` | CampaignOrchestrator | T-S35-LIFE-003 | G8, G-D1 | P35-2 | partial |
| S35-PROB-001 | `prob.research_problem` | ProblemDiscovery | T-S35-PROB-001 | G-D1, G-D2 | P35-2 | proposed |
| S35-PROB-002 | `prob.valuation` | ProblemDiscovery | T-S35-PROB-002 | G-D1, G-D2 | P35-2 | proposed |
| S35-PROB-003 | `prob.anomaly_registry` | ProblemDiscovery | T-S35-PROB-003 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-PROB-004 | `prob.contradictions_gaps` | ProblemDiscovery | T-S35-PROB-004 | G-D1, G-D2 | P35-2 | partial |
| S35-HYP-001 | `hyp.epistemic_stages` | DiscoveryLoop | T-S35-HYP-001 | G6, G-D1 | P35-2 | partial |
| S35-HYP-002 | `hyp.testable_mechanistic` | HypothesisBrain | T-S35-HYP-002 | G-D1, G-D2 | P35-2 | partial |
| S35-HYP-003 | `hyp.claim_states` | ValidationLoop | T-S35-HYP-003 | G6, G-D1 | P35-2 | proposed |
| S35-HYP-004 | `hyp.generation` | HypothesisBrain | T-S35-HYP-004 | G0, G-D1, G-D2 | P35-2 | partial |
| S35-MECH-001 | `mech.distinguishable_classes` | MechanismExplorer | T-S35-MECH-001 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-MECH-002 | `mech.search_space_expansion` | MechanismExplorer | T-S35-MECH-002 | G-D1, G-D2 | P35-2 | partial |
| S35-REF-001 | `ref.triggers_and_kinds` | ResearchReframing | T-S35-REF-001 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-REF-002 | `ref.failure_history` | ResearchReframing | T-S35-REF-002 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-REF-003 | `ref.accounting` | ResearchReframing | T-S35-REF-003 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-SEL-001 | `sel.discrimination_per_cost` | VerificationPlanner | T-S35-SEL-001 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-SEL-002 | `sel.competing_explanations` | ValidationLoop | T-S35-SEL-002 | G6, G-D1, G-D2 | P35-2 | partial |
| S35-MOD-001 | `mod.from_scratch` | PhysicalModelBuilder | T-S35-MOD-001 | G1, G9 | P35-6 | proposed |
| S35-MOD-002 | `mod.typed_operations` | PhysicalModelBuilder | T-S35-MOD-002 | G1, G8 | P35-6 | proposed |
| S35-MOD-003 | `mod.qualification` | ModelQualification | T-S35-MOD-003 | G1, G3, G-D3 | P35-6 | proposed |
| S35-SIM-001 | `sim.licensed_internal` | SimulatorWorkers | T-S35-SIM-001 | G2, G8 | P35-7 | blocked |
| S35-SIM-002 | `sim.per_product_qualification` | ModelQualification | T-S35-SIM-002 | G2, G7-SITE, G8 | P35-7 | blocked |
| S35-SIM-003 | `sim.worker_contract` | SimulatorWorkers | T-S35-SIM-003 | G8 | P35-6 | proposed |
| S35-VAL-001 | `val.sweeps` | NumericalValidation | T-S35-VAL-001 | G2, G3 | P35-6 | proposed |
| S35-VAL-002 | `val.convergence` | NumericalValidation | T-S35-VAL-002 | G3, G-D3 | P35-7 | partial |
| S35-VAL-003 | `val.uncertainty` | NumericalValidation | T-S35-VAL-003 | G4, G5, G-D2, G-D3 | P35-2 | partial |
| S35-VAL-004 | `val.bounded_refinement` | PhysicalModelBuilder | T-S35-VAL-004 | G3, G6, G8 | P35-6 | proposed |
| S35-VAL-005 | `val.physical_validation` | PhysicalValidation | T-S35-VAL-005 | G4, G5, G-D4 | P35-8 | blocked |
| S35-LOOP-001 | `loop.propose_never_confirm` | DiscoveryLoop | T-S35-LOOP-001 | G6, G8, G-D1 | P35-2 | partial |
| S35-LOOP-002 | `loop.feedback` | ValidationLoop | T-S35-LOOP-002 | G-D1, G-D2, G-D3 | P35-2 | partial |
| S35-LOOP-003 | `loop.stop_insufficient` | ValidationLoop | T-S35-LOOP-003 | G-D1, G-D2, G-D3, G-D4 | P35-2 | partial |
| S35-CWG-001 | `cwg.exclusive_confirmation` | CausalWarrantGate | T-S35-CWG-001 | G6, G-D1, G-D2, G-D3, G-D4 | P35-2 | partial |
| S35-CWG-002 | `cwg.consequential_authorization` | CausalWarrantGate | T-S35-CWG-002 | G6, G-D2, G-D4 | P35-4 | partial |
| S35-REG-001 | `reg.prospective` | RegistrationRegistry | T-S35-REG-001 | G0, G6, G-D1 | P35-2 | partial |
| S35-REG-002 | `reg.envelope_registration` | RegistrationRegistry | T-S35-REG-002 | G8, G-D1 | P35-4 | proposed |
| S35-REG-003 | `reg.envelope_limits` | RegistrationRegistry | T-S35-REG-003 | G6, G-D1 | P35-4 | proposed |
| S35-REG-004 | `reg.no_retrospective_support` | ValidationLoop | T-S35-REG-004 | G0, G6, G-D1 | P35-2 | partial |
| S35-NOV-001 | `nov.prior_art_bound` | NoveltyAuditor | T-S35-NOV-001 | G-D2, G-D3, G-D4 | P35-2 | partial |
| S35-NOV-002 | `nov.classification` | NoveltyAuditor | T-S35-NOV-002 | G-D2, G-D3, G-D4 | P35-5 | proposed |
| S35-NOV-003 | `nov.literature` | NoveltyAuditor | T-S35-NOV-003 | G0, G-D2 | P35-5 | partial |
| S35-EVI-001 | `evi.proposals_not_evidence` | ValidationLoop | T-S35-EVI-001 | G6, G-D1 | P35-2 | partial |
| S35-EVI-002 | `evi.provenance` | GovernancePlane | T-S35-EVI-002 | G0, G6, G-D1 | P35-2 | partial |
| S35-EVI-003 | `evi.independence` | ValidationLoop | T-S35-EVI-003 | G4, G6, G-D2 | P35-2 | partial |
| S35-EVI-004 | `evi.contamination` | EvaluationPlane | T-S35-EVI-004 | G4, G-D1, G-D2 | P35-3 | partial |
| S35-RPT-001 | `rpt.bilingual_traceable` | ReportGenerator | T-S35-RPT-001 | G0, G9, G-D2 | P35-4 | partial |
| S35-RPT-002 | `rpt.reproducible_bundle` | ReportGenerator | T-S35-RPT-002 | G7-SITE, G9, G-D1 | P35-4 | partial |
| S35-RPT-003 | `rpt.terminology_language` | ReportGenerator | T-S35-RPT-003 | G0, G9 | P35-4 | proposed |
| S35-RPT-004 | `rpt.researcher_ux` | ResearcherWorkspace | T-S35-RPT-004 | G0, G9 | P35-4 | partial |
| S35-AUTO-001 | `auto.no_external_coding_agent` | DeploymentOperations | T-S35-AUTO-001 | G9, G-D3 | P35-4 | untested |
| S35-AUTO-002 | `auto.deployment_composition` | DeploymentOperations | T-S35-AUTO-002 | G8, G9 | P35-4 | untested |
| S35-AUTO-003 | `auto.out_of_envelope_stop` | CampaignOrchestrator | T-S35-AUTO-003 | G9 | P35-4 | proposed |
| S35-SEC-001 | `sec.autonomy_levels` | GovernancePlane | T-S35-SEC-001 | G8, G9 | P35-4 | proposed |
| S35-SEC-002 | `sec.owner_gates` | GovernancePlane | T-S35-SEC-002 | G8, G-D1, G-D3, G-D4 | P35-4 | partial |
| S35-SEC-003 | `sec.project_isolation` | GovernancePlane | T-S35-SEC-003 | G8, G-D1 | P35-2 | partial |
| S35-SEC-004 | `sec.identity` | GovernancePlane | T-S35-SEC-004 | G0, G8, G-D0 | P35-2 | partial |
| S35-SEC-005 | `sec.least_privilege` | GovernancePlane | T-S35-SEC-005 | G8 | P35-2 | proposed |
| S35-SEC-006 | `sec.owner_stop` | GovernancePlane | T-S35-SEC-006 | G8 | P35-4 | proposed |
| S35-COST-001 | `cost.realized_consumption` | CostGovernance | T-S35-COST-001 | G8, G-D1 | P35-2 | partial |
| S35-COST-002 | `cost.ceilings` | CostGovernance | T-S35-COST-002 | G8 | P35-4 | partial |
| S35-GD-001 | `gd.independence` | EvaluationPlane | T-S35-GD-001 | G-D0, G-D1, G-D2, G-D3, G-D4 | P35-3 | blocked |
| S35-GD-002 | `gd.levels` | EvaluationPlane | T-S35-GD-002 | G-D0, G-D1, G-D2, G-D3, G-D4 | P35-3 | blocked |
| S35-GD-003 | `gd.no_substitution` | EvaluationPlane | T-S35-GD-003 | G-D2, G-D3, G-D4 | P35-3 | proposed |
| S35-CMP-001 | `cmp.three_arms` | EvaluationPlane | T-S35-CMP-001 | G-D1, G-D2, G-D3, G-D4 | P35-3 | partial |
| S35-CMP-002 | `cmp.matching` | EvaluationPlane | T-S35-CMP-002 | G-D1, G-D2, G-D3, G-D4 | P35-3 | partial |
| S35-CMP-003 | `cmp.blinding` | EvaluationPlane | T-S35-CMP-003 | G-D1, G-D2, G-D3, G-D4 | P35-3 | proposed |
| S35-CMP-004 | `cmp.hidden_worlds` | EvaluationPlane | T-S35-CMP-004 | G-D0, G-D1, G-D2, G-D3, G-D4 | P35-3 | proposed |
| S35-CMP-005 | `cmp.metrics` | EvaluationPlane | T-S35-CMP-005 | G-D1, G-D2, G-D3, G-D4 | P35-3 | partial |
| S35-CMP-006 | `cmp.statistics` | EvaluationPlane | T-S35-CMP-006 | G-D0, G-D1, G-D2, G-D3, G-D4 | P35-3 | partial |
| S35-CMP-007 | `cmp.contamination` | EvaluationPlane | T-S35-CMP-007 | G-D0, G-D1, G-D2 | P35-3 | partial |
| S35-CMP-008 | `cmp.stopping` | EvaluationPlane | T-S35-CMP-008 | G-D1, G-D2, G-D3, G-D4 | P35-3 | partial |
| S35-CMP-009 | `cmp.zero_cost_first` | EvaluationPlane | T-S35-CMP-009 | G-D1, G-D2 | P35-3 | partial |
| S35-GOV-006 | `gov.amendment_classes` | SpecMaintenance | T-S35-GOV-006 | L0-GATE | P35-0 | proposed |
| S35-GOV-007 | `gov.no_auto_activation` | SpecMaintenance | T-S35-GOV-007 | L0-GATE | P35-0 | proposed |
| S35-GOV-008 | `gov.history_preserved` | SpecMaintenance | T-S35-GOV-008 | L0-GATE | P35-0 | proposed |
| S35-GOV-009 | `gov.no_retroactive_relaxation` | SpecMaintenance | T-S35-GOV-009 | L0-GATE, G0 | P35-0 | proposed |
| S35-GOV-010 | `gov.amendment_record` | SpecMaintenance | T-S35-GOV-010 | L0-GATE | P35-0 | proposed |
| S35-GOV-011 | `gov.state_entry` | SpecMaintenance | T-S35-GOV-011 | L0-GATE | P35-0 | proposed |
| S35-GOV-012 | `gov.improvement_protocol` | SpecMaintenance | T-S35-GOV-012 | L0-GATE | P35-0 | proposed |
| S35-GOV-013 | `gov.onboarding` | SpecMaintenance | T-S35-GOV-013 | L0-GATE | P35-0 | proposed |
| S35-GOV-014 | `gov.unavailable_evidence` | SpecMaintenance | T-S35-GOV-014 | L0-GATE, G0 | P35-0 | proposed |
| S35-GOV-015 | `gov.activation_binding` | SpecMaintenance | T-S35-GOV-015 | L0-GATE | P35-0 | proposed |
| S35-GOV-016 | `gov.pending_decisions_not_binding` | SpecMaintenance | T-S35-GOV-016 | L0-GATE | P35-0 | proposed |
| S35-GOV-017 | `gov.lines_and_entry_point` | SpecMaintenance | T-S35-GOV-017 | L0-GATE | P35-0 | proposed |
| S35-GOV-018 | `gov.activation_scope` | SpecMaintenance | T-S35-GOV-018 | L0-GATE | P35-0 | proposed |
| S35-LOOP-004 | `loop.discovery_v16_experimental` | DiscoveryLoop | T-S35-LOOP-004 | LR-GATE | P35-3 | proposed |
| S35-SEC-007 | `sec.privilege_change_review` | GovernancePlane | T-S35-SEC-007 | G0 | P35-0 | proposed |
| S35-SEC-008 | `sec.write_precondition` | GovernancePlane | T-S35-SEC-008 | L0-GATE | P35-0 | proposed |
| S35-SEC-009 | `sec.owner_trust_anchor` | GovernancePlane | T-S35-SEC-009 | L4-GATE | P35-4 | proposed |
| S35-SEC-010 | `sec.owner_key_rotation` | GovernancePlane | T-S35-SEC-010 | L4-GATE | P35-4 | proposed |
| S35-SEC-011 | `sec.owner_key_suspension_loss_compromise` | GovernancePlane | T-S35-SEC-011 | L4-GATE | P35-4 | proposed |
| S35-SEC-012 | `sec.owner_signature_history` | GovernancePlane | T-S35-SEC-012 | L4-GATE | P35-4 | proposed |
| S35-SEC-013 | `sec.owner_succession` | GovernancePlane | T-S35-SEC-013 | L4-GATE | P35-4 | proposed |
| S35-SEC-014 | `sec.owner_recovery_failure` | GovernancePlane | T-S35-SEC-014 | L4-GATE | P35-4 | proposed |
| S35-SEC-015 | `sec.owner_no_silent_appointment` | GovernancePlane | T-S35-SEC-015 | L4-GATE | P35-4 | proposed |
| S35-SEC-016 | `sec.authority_classes` | GovernancePlane | T-S35-SEC-016 | L4-GATE | P35-4 | proposed |
| S35-SEC-017 | `sec.governance_threshold` | GovernancePlane | T-S35-SEC-017 | L4-GATE | P35-4 | proposed |
| S35-SEC-018 | `sec.authority_transition_records` | GovernancePlane | T-S35-SEC-018 | L4-GATE | P35-4 | proposed |
| S35-SEC-019 | `sec.atomic_authority_transition` | GovernancePlane | T-S35-SEC-019 | L4-GATE | P35-4 | proposed |
| S35-SEC-020 | `sec.rollback_external_anchor` | GovernancePlane | T-S35-SEC-020 | L4-GATE | P35-4 | proposed |
| S35-SEC-021 | `sec.key_ceremony_governance_key_lifecycle` | GovernancePlane | T-S35-SEC-021 | L4-GATE | P35-4 | proposed |
| S35-SEC-022 | `sec.signature_status_dimensions` | GovernancePlane | T-S35-SEC-022 | L4-GATE | P35-4 | proposed |
| S35-SEC-023 | `sec.compromise_quarantine` | GovernancePlane | T-S35-SEC-023 | L4-GATE | P35-4 | proposed |
| S35-SEC-024 | `sec.authority_adversarial_acceptance` | GovernancePlane | T-S35-SEC-024 | L4-GATE | P35-4 | proposed |
| S35-SEC-025 | `sec.possession_identity_separation` | GovernancePlane | T-S35-SEC-025 | L4-GATE | P35-4 | proposed |
| S35-SEC-026 | `sec.identity_binding_out_of_band` | GovernancePlane | T-S35-SEC-026 | L4-GATE | P35-4 | proposed |
| S35-SEC-027 | `sec.owner_key_change_procedures` | GovernancePlane | T-S35-SEC-027 | L4-GATE | P35-4 | proposed |
| S35-SEC-028 | `sec.bounded_emergency_suspension` | GovernancePlane | T-S35-SEC-028 | L4-GATE | P35-4 | proposed |
| S35-SEC-029 | `sec.threshold_narrowing_bounded_holds` | GovernancePlane | T-S35-SEC-029 | L4-GATE | P35-4 | proposed |
| S35-SEC-030 | `sec.checkpoint_log_startup_validity` | GovernancePlane | T-S35-SEC-030 | L4-GATE | P35-4 | proposed |
| S35-SEC-031 | `sec.purpose_key_enrolment` | GovernancePlane | T-S35-SEC-031 | L4-GATE | P35-4 | proposed |
| S35-SEC-032 | `sec.owner_narrowing_session` | GovernancePlane | T-S35-SEC-032 | L4-GATE | P35-4 | proposed |
| S35-SEC-033 | `sec.planned_succession_consent` | GovernancePlane | T-S35-SEC-033 | L4-GATE | P35-4 | proposed |
| S35-SEC-034 | `sec.containment_second_authorisation` | GovernancePlane | T-S35-SEC-034 | L4-GATE | P35-4 | proposed |
| S35-SEC-035 | `sec.hold_counting_rule` | GovernancePlane | T-S35-SEC-035 | L4-GATE | P35-4 | proposed |
| S35-SEC-036 | `sec.suspension_bounds_every_state` | GovernancePlane | T-S35-SEC-036 | L4-GATE | P35-4 | proposed |
| S35-COM-001 | `com.positioning` | SpecMaintenance | T-S35-COM-001 | L0-GATE | P35-0 | proposed |
| S35-COM-002 | `com.phase_sequence` | SpecMaintenance | T-S35-COM-002 | L0-GATE | P35-0 | proposed |
| S35-COM-003 | `com.phase_exit_evidence` | SpecMaintenance | T-S35-COM-003 | L0-GATE | P35-0 | proposed |
| S35-DOM-001 | `dom.engine_agnostic` | DomainExtension | T-S35-DOM-001 | L1-GATE | P35-1 | proposed |
| S35-DOM-002 | `dom.device_structure_compat` | DomainExtension | T-S35-DOM-002 | L1-GATE | P35-1 | proposed |
| S35-DOM-003 | `dom.semantic_mapping` | DomainExtension | T-S35-DOM-003 | L1-GATE | P35-1 | proposed |
| S35-DOM-004 | `dom.step1_seams` | DomainExtension | T-S35-DOM-004 | L1-GATE | P35-1 | proposed |
| S35-DOM-005 | `dom.install_check` | DomainExtension | T-S35-DOM-005 | L1-GATE | P35-1 | proposed |
| S35-DOM-006 | `dom.freeze_before_second` | DomainExtension | T-S35-DOM-006 | L1-GATE | P35-1 | proposed |
| S35-DOM-007 | `dom.reference_domain` | DomainExtension | T-S35-DOM-007 | L1-GATE | P35-1 | proposed |
| S35-DOM-008 | `dom.coexistence` | DomainExtension | T-S35-DOM-008 | L1-GATE | P35-1 | proposed |
| S35-DOM-009 | `dom.photonics_regression` | DomainExtension | T-S35-DOM-009 | L1-GATE | P35-1 | proposed |
| S35-DOM-010 | `dom.no_synthetic_science_claims` | DomainExtension | T-S35-DOM-010 | L1-GATE | P35-1 | proposed |
| S35-MET-001 | `met.definitions` | EvaluationPlane | T-S35-MET-001 | L2-GATE, G-D0 | P35-1 | proposed |
| S35-MET-002 | `met.separate_metrics` | EvaluationPlane | T-S35-MET-002 | L2-GATE, G-D0 | P35-1 | proposed |
| S35-MET-003 | `met.proposed_targets` | EvaluationPlane | T-S35-MET-003 | L2-GATE, G-D0 | P35-1 | proposed |
| S35-MET-004 | `met.relation_to_protocols` | EvaluationPlane | T-S35-MET-004 | L2-GATE, G-D0 | P35-1 | proposed |
| S35-PRD-001 | `prd.positioning_card` | SpecMaintenance | T-S35-PRD-001 | L0-GATE | P35-0 | proposed |
| S35-PRD-002 | `prd.deployment_tenancy` | SpecMaintenance | T-S35-PRD-002 | L4-GATE | P35-4 | proposed |
| S35-PRD-003 | `prd.time_to_first_project` | ResearcherWorkspace | T-S35-PRD-003 | L4-GATE | P35-4 | proposed |
| S35-PRD-004 | `prd.discovery_records` | SpecMaintenance | T-S35-PRD-004 | L4-GATE | P35-4 | proposed |
| S35-PRD-005 | `prd.lab_pilot` | SpecMaintenance | T-S35-PRD-005 | L5-GATE | P35-8 | proposed |
| S35-PRD-006 | `prd.pricing_decision` | ResearcherWorkspace | T-S35-PRD-006 | L4-GATE | P35-4 | proposed |
| S35-PRD-007 | `prd.claims_by_stage` | SpecMaintenance | T-S35-PRD-007 | L0-GATE, L1-GATE, L2-GATE, L3-GATE, L4-GATE, L5-GATE | P35-0 | proposed |
| S35-PRD-008 | `prd.sellability_conditions` | SpecMaintenance | T-S35-PRD-008 | L4-GATE | P35-4 | proposed |
| S35-UXP-001 | `uxp.navigation` | ResearcherWorkspace | T-S35-UXP-001 | L4-GATE | P35-4 | proposed |
| S35-UXP-002 | `uxp.click_budget` | ResearcherWorkspace | T-S35-UXP-002 | L4-GATE | P35-4 | proposed |
| S35-UXP-003 | `uxp.global_search` | ResearcherWorkspace | T-S35-UXP-003 | L4-GATE | P35-4 | proposed |
| S35-UXP-004 | `uxp.url_state` | ResearcherWorkspace | T-S35-UXP-004 | L4-GATE | P35-4 | proposed |
| S35-UXP-005 | `uxp.screen_cards` | ResearcherWorkspace | T-S35-UXP-005 | L4-GATE | P35-4 | proposed |
| S35-UXP-006 | `uxp.home` | ResearcherWorkspace | T-S35-UXP-006 | L4-GATE | P35-4 | proposed |
| S35-UXP-007 | `uxp.onboarding` | ResearcherWorkspace | T-S35-UXP-007 | L4-GATE | P35-4 | proposed |
| S35-UXP-008 | `uxp.projects` | ResearcherWorkspace | T-S35-UXP-008 | L4-GATE | P35-4 | proposed |
| S35-UXP-009 | `uxp.import` | ResearcherWorkspace | T-S35-UXP-009 | L4-GATE | P35-4 | proposed |
| S35-UXP-010 | `uxp.campaign_wizard` | ResearcherWorkspace | T-S35-UXP-010 | L4-GATE | P35-4 | proposed |
| S35-UXP-011 | `uxp.campaign_list` | ResearcherWorkspace | T-S35-UXP-011 | L4-GATE | P35-4 | proposed |
| S35-UXP-012 | `uxp.campaign_detail` | ResearcherWorkspace | T-S35-UXP-012 | L4-GATE | P35-4 | proposed |
| S35-UXP-013 | `uxp.claims_evidence` | ResearcherWorkspace | T-S35-UXP-013 | L4-GATE | P35-4 | proposed |
| S35-UXP-014 | `uxp.anomaly_registry` | ResearcherWorkspace | T-S35-UXP-014 | L4-GATE | P35-4 | proposed |
| S35-UXP-015 | `uxp.authorization_inbox` | ResearcherWorkspace | T-S35-UXP-015 | L4-GATE | P35-4 | proposed |
| S35-UXP-016 | `uxp.per_item_signature` | ResearcherWorkspace | T-S35-UXP-016 | L4-GATE | P35-4 | proposed |
| S35-UXP-017 | `uxp.envelope_page` | ResearcherWorkspace | T-S35-UXP-017 | L4-GATE | P35-4 | proposed |
| S35-UXP-018 | `uxp.report_view` | ReportGenerator | T-S35-UXP-018 | L4-GATE | P35-4 | proposed |
| S35-UXP-019 | `uxp.notifications` | ResearcherWorkspace | T-S35-UXP-019 | L4-GATE | P35-4 | proposed |
| S35-UXP-020 | `uxp.tools_workers` | ResearcherWorkspace | T-S35-UXP-020 | L3-GATE | P35-7 | proposed |
| S35-UXP-021 | `uxp.system_status` | ResearcherWorkspace | T-S35-UXP-021 | L4-GATE | P35-4 | proposed |
| S35-UXP-022 | `uxp.domain_admin` | ResearcherWorkspace | T-S35-UXP-022 | L4-GATE | P35-4 | proposed |
| S35-UXP-023 | `uxp.accounts_admin` | ResearcherWorkspace | T-S35-UXP-023 | L4-GATE | P35-4 | proposed |
| S35-UXP-024 | `uxp.dangerous_actions` | ResearcherWorkspace | T-S35-UXP-024 | L4-GATE | P35-4 | proposed |
| S35-UXP-025 | `uxp.quantity_display` | ResearcherWorkspace | T-S35-UXP-025 | L4-GATE | P35-4 | proposed |
| S35-UXP-026 | `uxp.date_number_format` | ResearcherWorkspace | T-S35-UXP-026 | L4-GATE | P35-4 | proposed |
| S35-UXP-027 | `uxp.message_catalog` | ResearcherWorkspace | T-S35-UXP-027 | L1-GATE | P35-1 | proposed |
| S35-UXP-028 | `uxp.error_messages` | ResearcherWorkspace | T-S35-UXP-028 | L1-GATE | P35-1 | proposed |
| S35-UXP-029 | `uxp.accessibility` | ResearcherWorkspace | T-S35-UXP-029 | L4-GATE | P35-4 | proposed |
| S35-UXP-030 | `uxp.responsive` | ResearcherWorkspace | T-S35-UXP-030 | L4-GATE | P35-4 | proposed |
| S35-UXP-031 | `uxp.design_system` | ResearcherWorkspace | T-S35-UXP-031 | L4-GATE | P35-4 | proposed |
| S35-UXP-032 | `uxp.sign_in_identity` | GovernancePlane | T-S35-UXP-032 | L4-GATE | P35-4 | proposed |
| S35-UXP-033 | `uxp.key_enrollment` | GovernancePlane | T-S35-UXP-033 | L4-GATE | P35-4 | proposed |
| S35-UXP-034 | `uxp.datasets` | ResearcherWorkspace | T-S35-UXP-034 | L4-GATE | P35-4 | proposed |
| S35-UXP-035 | `uxp.hypothesis_detail` | ResearcherWorkspace | T-S35-UXP-035 | L4-GATE | P35-4 | proposed |
| S35-UXP-036 | `uxp.next_experiment_flow` | ResearcherWorkspace | T-S35-UXP-036 | L4-GATE | P35-4 | proposed |
| S35-UXP-037 | `uxp.search_results` | ResearcherWorkspace | T-S35-UXP-037 | L4-GATE | P35-4 | proposed |
| S35-UXP-038 | `uxp.personal_settings` | ResearcherWorkspace | T-S35-UXP-038 | L4-GATE | P35-4 | proposed |
| S35-UXP-039 | `uxp.progress_page` | ResearcherWorkspace | T-S35-UXP-039 | L4-GATE | P35-4 | proposed |
| S35-UXP-040 | `uxp.evidence_graph` | ResearcherWorkspace | T-S35-UXP-040 | L4-GATE | P35-4 | proposed |
| S35-UXP-041 | `uxp.help_and_problem_reports` | ResearcherWorkspace | T-S35-UXP-041 | L4-GATE | P35-4 | proposed |
| S35-UXP-042 | `uxp.suspect_investigation` | ResearcherWorkspace | T-S35-UXP-042 | L4-GATE | P35-4 | proposed |
| S35-UXP-043 | `uxp.custodian_suspension_roles` | ResearcherWorkspace | T-S35-UXP-043 | L4-GATE | P35-4 | proposed |
| S35-FEN-001 | `fen.progressive_enhancement` | ResearcherWorkspace | T-S35-FEN-001 | L4-GATE | P35-4 | proposed |
| S35-FEN-002 | `fen.csp` | ResearcherWorkspace | T-S35-FEN-002 | L4-GATE | P35-4 | proposed |
| S35-FEN-003 | `fen.cookies` | ResearcherWorkspace | T-S35-FEN-003 | L4-GATE | P35-4 | proposed |
| S35-FEN-004 | `fen.output_escaping` | ResearcherWorkspace | T-S35-FEN-004 | L4-GATE | P35-4 | proposed |
| S35-FEN-005 | `fen.csrf_post` | ResearcherWorkspace | T-S35-FEN-005 | L4-GATE | P35-4 | proposed |
| S35-FEN-006 | `fen.typed_api_client` | ResearcherWorkspace | T-S35-FEN-006 | L4-GATE | P35-4 | proposed |
| S35-FEN-007 | `fen.browser_matrix` | ResearcherWorkspace | T-S35-FEN-007 | L4-GATE | P35-4 | proposed |
| S35-FEN-008 | `fen.test_pyramid` | ResearcherWorkspace | T-S35-FEN-008 | L4-GATE | P35-4 | proposed |
| S35-FEN-009 | `fen.web_vitals` | ResearcherWorkspace | T-S35-FEN-009 | L4-GATE | P35-4 | proposed |
| S35-FEN-010 | `fen.server_latency` | ResearcherWorkspace | T-S35-FEN-010 | L4-GATE | P35-4 | proposed |
| S35-FEN-011 | `fen.long_running_progress` | ResearcherWorkspace | T-S35-FEN-011 | L4-GATE | P35-4 | proposed |
| S35-FEN-012 | `fen.rum_error_reporting` | ResearcherWorkspace | T-S35-FEN-012 | L4-GATE | P35-4 | proposed |
| S35-FEN-013 | `fen.static_assets` | ResearcherWorkspace | T-S35-FEN-013 | L4-GATE | P35-4 | proposed |
| S35-FEN-014 | `fen.cross_origin_opener_policy` | ResearcherWorkspace | T-S35-FEN-014 | L4-GATE | P35-4 | proposed |
| S35-BEN-001 | `ben.versioned_api` | ResearcherWorkspace | T-S35-BEN-001 | L4-GATE | P35-4 | proposed |
| S35-BEN-002 | `ben.openapi_pagination` | ResearcherWorkspace | T-S35-BEN-002 | L4-GATE | P35-4 | proposed |
| S35-BEN-003 | `ben.problem_details` | ResearcherWorkspace | T-S35-BEN-003 | L4-GATE | P35-4 | proposed |
| S35-BEN-004 | `ben.idempotency` | ResearcherWorkspace | T-S35-BEN-004 | L4-GATE | P35-4 | proposed |
| S35-BEN-005 | `ben.api_tokens` | GovernancePlane | T-S35-BEN-005 | L4-GATE | P35-4 | proposed |
| S35-BEN-006 | `ben.api_csrf` | GovernancePlane | T-S35-BEN-006 | L4-GATE | P35-4 | proposed |
| S35-BEN-007 | `ben.rate_limits` | GovernancePlane | T-S35-BEN-007 | L4-GATE | P35-4 | proposed |
| S35-BEN-008 | `ben.session_lifecycle` | GovernancePlane | T-S35-BEN-008 | L4-GATE | P35-4 | proposed |
| S35-BEN-009 | `ben.identity_mfa` | GovernancePlane | T-S35-BEN-009 | L4-GATE | P35-4 | proposed |
| S35-BEN-010 | `ben.tenant_isolation` | GovernancePlane | T-S35-BEN-010 | L4-GATE | P35-4 | proposed |
| S35-BEN-011 | `ben.durable_jobs` | CampaignOrchestrator | T-S35-BEN-011 | L4-GATE | P35-4 | proposed |
| S35-BEN-012 | `ben.evidence_export` | ReportGenerator | T-S35-BEN-012 | L4-GATE | P35-4 | proposed |
| S35-BEN-013 | `ben.structured_logs` | DeploymentOperations | T-S35-BEN-013 | L4-GATE | P35-4 | proposed |
| S35-BEN-014 | `ben.security_audit` | GovernancePlane | T-S35-BEN-014 | L4-GATE | P35-4 | proposed |
| S35-BEN-015 | `ben.migrations` | DeploymentOperations | T-S35-BEN-015 | L4-GATE | P35-4 | proposed |
| S35-BEN-016 | `ben.encryption_secrets` | GovernancePlane | T-S35-BEN-016 | L4-GATE | P35-4 | proposed |
| S35-BEN-017 | `ben.worker_isolation` | SimulatorWorkers | T-S35-BEN-017 | L3-GATE | P35-7 | proposed |
| S35-BEN-018 | `ben.integrations` | ReportGenerator | T-S35-BEN-018 | L4-GATE | P35-4 | proposed |
| S35-BEN-019 | `ben.signing_key_custody` | GovernancePlane | T-S35-BEN-019 | L4-GATE | P35-4 | proposed |
| S35-BEN-020 | `ben.upload_safety` | ResearcherWorkspace | T-S35-BEN-020 | L4-GATE | P35-4 | proposed |
| S35-NFR-001 | `nfr.availability_slo` | DeploymentOperations | T-S35-NFR-001 | L4-GATE | P35-4 | proposed |
| S35-NFR-002 | `nfr.data_volume` | DeploymentOperations | T-S35-NFR-002 | L4-GATE | P35-4 | proposed |
| S35-NFR-003 | `nfr.observability` | DeploymentOperations | T-S35-NFR-003 | L4-GATE | P35-4 | proposed |
| S35-NFR-004 | `nfr.alerting_incidents` | DeploymentOperations | T-S35-NFR-004 | L4-GATE | P35-4 | proposed |
| S35-NFR-005 | `nfr.backup_restore` | DeploymentOperations | T-S35-NFR-005 | L4-GATE | P35-4 | proposed |
| S35-NFR-006 | `nfr.offline_deployment` | DeploymentOperations | T-S35-NFR-006 | L4-GATE | P35-4 | proposed |
| S35-NFR-007 | `nfr.upgrade` | DeploymentOperations | T-S35-NFR-007 | L4-GATE | P35-4 | proposed |
| S35-NFR-008 | `nfr.retention` | DeploymentOperations | T-S35-NFR-008 | L4-GATE | P35-4 | proposed |
| S35-NFR-009 | `nfr.org_exit` | DeploymentOperations | T-S35-NFR-009 | L4-GATE | P35-4 | proposed |
| S35-NFR-010 | `nfr.self_hosting` | DeploymentOperations | T-S35-NFR-010 | L4-GATE | P35-4 | proposed |
| S35-NFR-011 | `nfr.background_work_performance` | DeploymentOperations | T-S35-NFR-011 | L4-GATE | P35-4 | proposed |
| S35-QAB-001 | `qab.traceability` | SpecMaintenance | T-S35-QAB-001 | L0-GATE, L1-GATE, L2-GATE, L3-GATE, L4-GATE, L5-GATE | P35-0 | proposed |
| S35-QAB-002 | `qab.ci_gates` | DeploymentOperations | T-S35-QAB-002 | L4-GATE | P35-4 | proposed |
| S35-QAB-003 | `qab.heuristic_review` | ResearcherWorkspace | T-S35-QAB-003 | L4-GATE | P35-4 | proposed |
| S35-QAB-004 | `qab.user_research` | ResearcherWorkspace | T-S35-QAB-004 | L5-GATE | P35-8 | proposed |
| S35-QAB-005 | `qab.asvs` | GovernancePlane | T-S35-QAB-005 | L4-GATE | P35-4 | proposed |

## 3. Coverage by capability

| Capability | Requirements | Statuses |
|---|---|---|
| CAP-01 | S35-PROB-001, S35-PROB-002, S35-PROB-003, S35-PROB-004 | partial 2, proposed 2 |
| CAP-02 | S35-HYP-002, S35-HYP-004, S35-MECH-001, S35-NOV-001, S35-NOV-002, S35-NOV-003 | partial 5, proposed 1 |
| CAP-03 | S35-MECH-001, S35-MECH-002 | partial 2 |
| CAP-04 | S35-REF-001, S35-REF-002, S35-REF-003 | partial 3 |
| CAP-05 | S35-SEL-001, S35-SEL-002, S35-LOOP-001 | partial 3 |
| CAP-06 | S35-MOD-001, S35-MOD-002, S35-MOD-003 | proposed 3 |
| CAP-07 | S35-SIM-001, S35-SIM-002, S35-SIM-003 | blocked 2, proposed 1 |
| CAP-08 | S35-VAL-001, S35-VAL-002, S35-VAL-003, S35-VAL-004, S35-VAL-005 | blocked 1, partial 2, proposed 2 |
| CAP-09 | S35-HYP-001, S35-HYP-003, S35-LOOP-001, S35-LOOP-002, S35-LOOP-003, S35-EVI-001, S35-CWG-001, S35-CWG-002, S35-REG-001, S35-REG-004 | partial 9, proposed 1 |
| CAP-10 | S35-RPT-001, S35-RPT-002, S35-RPT-003, S35-RPT-004, S35-VAL-003 | partial 4, proposed 1 |
| CAP-11 | S35-AUTO-001, S35-AUTO-002, S35-AUTO-003, S35-GOV-003, S35-LIFE-001, S35-LIFE-002, S35-LIFE-003 | partial 2, proposed 3, untested 2 |
| CAP-12 | S35-SEC-001, S35-SEC-002, S35-SEC-003, S35-SEC-004, S35-SEC-005, S35-SEC-006, S35-COST-001, S35-COST-002, S35-EVI-002, S35-EVI-003, S35-EVI-004, S35-REG-002, S35-REG-003 | partial 8, proposed 5 |

## 4. Coverage by gate

| Gate | Requirements whose evidence it would carry |
|---|---|
| G0 | S35-HYP-004, S35-REG-001, S35-REG-004, S35-NOV-003, S35-EVI-002, S35-RPT-001, S35-RPT-003, S35-RPT-004, S35-SEC-004 |
| G1 | S35-MOD-001, S35-MOD-002, S35-MOD-003 |
| G2 | S35-SIM-001, S35-SIM-002, S35-VAL-001 |
| G3 | S35-MOD-003, S35-VAL-001, S35-VAL-002, S35-VAL-004 |
| G4 | S35-VAL-003, S35-VAL-005, S35-EVI-003, S35-EVI-004 |
| G5 | S35-VAL-003, S35-VAL-005 |
| G6 | S35-HYP-001, S35-HYP-003, S35-SEL-002, S35-VAL-004, S35-LOOP-001, S35-CWG-001, S35-CWG-002, S35-REG-001, S35-REG-003, S35-REG-004, S35-EVI-001, S35-EVI-002, S35-EVI-003 |
| G7-SITE | S35-SIM-002, S35-RPT-002 |
| G7-WORKER | — |
| G8 | S35-LIFE-001, S35-LIFE-002, S35-LIFE-003, S35-MOD-002, S35-SIM-001, S35-SIM-002, S35-SIM-003, S35-VAL-004, S35-LOOP-001, S35-REG-002, S35-AUTO-002, S35-SEC-001, S35-SEC-002, S35-SEC-003, S35-SEC-004, S35-SEC-005, S35-SEC-006, S35-COST-001, S35-COST-002 |
| G9 | S35-GOV-003, S35-MOD-001, S35-RPT-001, S35-RPT-002, S35-RPT-003, S35-RPT-004, S35-AUTO-001, S35-AUTO-002, S35-AUTO-003, S35-SEC-001 |
| G-D0 | S35-GOV-001, S35-GOV-004, S35-GOV-005, S35-SEC-004, S35-GD-001, S35-GD-002, S35-CMP-004, S35-CMP-006, S35-CMP-007 |
| G-D1 | S35-GOV-002, S35-GOV-003, S35-GOV-004, S35-LIFE-001, S35-LIFE-002, S35-LIFE-003, S35-PROB-001, S35-PROB-002, S35-PROB-003, S35-PROB-004, S35-HYP-001, S35-HYP-002, S35-HYP-003, S35-HYP-004, S35-MECH-001, S35-MECH-002, S35-REF-001, S35-REF-002, S35-REF-003, S35-SEL-001, S35-SEL-002, S35-LOOP-001, S35-LOOP-002, S35-LOOP-003, S35-CWG-001, S35-REG-001, S35-REG-002, S35-REG-003, S35-REG-004, S35-EVI-001, S35-EVI-002, S35-EVI-004, S35-RPT-002, S35-SEC-002, S35-SEC-003, S35-COST-001, S35-GD-001, S35-GD-002, S35-CMP-001, S35-CMP-002, S35-CMP-003, S35-CMP-004, S35-CMP-005, S35-CMP-006, S35-CMP-007, S35-CMP-008, S35-CMP-009 |
| G-D2 | S35-GOV-002, S35-GOV-004, S35-PROB-001, S35-PROB-002, S35-PROB-003, S35-PROB-004, S35-HYP-002, S35-HYP-004, S35-MECH-001, S35-MECH-002, S35-REF-001, S35-REF-002, S35-REF-003, S35-SEL-001, S35-SEL-002, S35-VAL-003, S35-LOOP-002, S35-LOOP-003, S35-CWG-001, S35-CWG-002, S35-NOV-001, S35-NOV-002, S35-NOV-003, S35-EVI-003, S35-EVI-004, S35-RPT-001, S35-GD-001, S35-GD-002, S35-GD-003, S35-CMP-001, S35-CMP-002, S35-CMP-003, S35-CMP-004, S35-CMP-005, S35-CMP-006, S35-CMP-007, S35-CMP-008, S35-CMP-009 |
| G-D3 | S35-GOV-002, S35-GOV-004, S35-PROB-003, S35-MECH-001, S35-REF-001, S35-REF-002, S35-REF-003, S35-SEL-001, S35-MOD-003, S35-VAL-002, S35-VAL-003, S35-LOOP-002, S35-LOOP-003, S35-CWG-001, S35-NOV-001, S35-NOV-002, S35-AUTO-001, S35-SEC-002, S35-GD-001, S35-GD-002, S35-GD-003, S35-CMP-001, S35-CMP-002, S35-CMP-003, S35-CMP-004, S35-CMP-005, S35-CMP-006, S35-CMP-008 |
| G-D4 | S35-GOV-002, S35-GOV-004, S35-VAL-005, S35-LOOP-003, S35-CWG-001, S35-CWG-002, S35-NOV-001, S35-NOV-002, S35-SEC-002, S35-GD-001, S35-GD-002, S35-GD-003, S35-CMP-001, S35-CMP-002, S35-CMP-003, S35-CMP-004, S35-CMP-005, S35-CMP-006, S35-CMP-008 |

## 5. Namespaces

| Namespace | Meaning | Defined in |
|---|---|---|
| `S35-<AREA>-NNN` | SAI 3.5 requirements | [SAI 3.5](../SAI_3.5.md) §3; scheme in the [change register](change-register.md) §1 |
| `T-S35-<AREA>-NNN` | planned tests (obligations, not evidence) | the acceptance clause of each statement |
| `CAP-01`…`CAP-12` | the twelve final capabilities | [SAI 3.5](../SAI_3.5.md) §2.2 |
| `G-D0`…`G-D4` | discovery acceptance levels | [acceptance-gd.md](acceptance-gd.md) |
| `P35-0`…`P35-9` | SAI 3.5 roadmap phases | [roadmap.md](roadmap.md) |
| `OD-01`…`OD-16` | SAI 3.5 Owner decisions | [decisions-and-review.md](decisions-and-review.md) |
| `S35-ISSUE-NN` | SAI 3.5 spec issues | [open-spec-issues.md](open-spec-issues.md) |
| `D-001`…`D-046` | retired discovery-candidate requirements | [change register](change-register.md), [requirement audit](requirement-audit.md) |
| `D-01`…`D-08` | SAI 3.4 Owner decisions (unchanged) | [SAI 3.4 decisions](../sai34/decisions-and-review.md) |
| `ASM-001`…`ASM-018`, `G0`…`G9` | SAI 3.4 obligations and gates (unchanged) | [SAI 3.4 candidate](../SAI_3.4_Candidate.md) |
