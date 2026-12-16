"""SAI 3.5 master specification candidate: offline structural check of the candidate documents.

Run: python docs/spec/sai35/check_candidate.py --self-test

What it proves:
- the candidate is NOT active: registry flags, the master's status line, ACTIVE_SPEC.yaml values,
  and no S35 identifier in src/, tests/, scripts/, migrations/, the active registry or milestones;
- every SAI 3.3 / SAI 3.4 file and ACTIVE_SPEC.yaml is byte-identical to the base commit, with no
  exception;
- every S35 requirement statement in docs/spec/SAI_3.5.md agrees with the registry (identifier, key,
  level, section, full text and acceptance clause), and identifiers and keys are unique;
- every requirement has a traceability row (component, planned test, gates, phase, status), an
  implementation-status row with the same status and an inherited-links row, and its evidence paths
  exist (at their commits when those commits are present in this clone);
- every retired D-001..D-046 appears in the change register and in the requirement audit, with an
  action consistent with the registry, and the summary counts are recomputed;
- the required sections and their load-bearing content exist (twelve capabilities, the
  no-external-coding-agent requirement with its acceptance check, G-D independence, the three arms,
  the five metrics, stop-when-insufficient, Causal Warrant Gate exclusivity, the three epistemic
  stages, envelope-bounded automatic registration, every state table, appendix authorities,
  components, phases, Owner decisions and spec issues);
- docs/spec/sai35/candidate-paths.txt equals the paths actually changed relative to the base
  (ci.yml excepted), and CI runs the SAI 3.4 activation checker only through the OD-10 proposal A'
  wrapper; this part reads git, so the base commit must be present;
- local links resolve;
- candidate.2 semantics: the executable definitions and counterexamples of semantic_reference.py
  hold and every known-wrong variant (raw count, transitive merge, post-hoc cost matching,
  straddling credit, no ledger reconciliation, unresolved counted as distinct) is rejected; the
  registry flags for distinguishability, matched cost, epistemic-stage scope and termination
  dimensions are pinned; the counterexample tables exist; no normative text asserts an
  equivalence class; only ideas and hypotheses carry a stage field; the semantic consistency
  report assesses every requirement once.

What it does not prove: anything about discovery, physics, runtime behavior or the quality of the
prose. Planned tests are never counted as executed tests.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = "docs/spec/sai35/normative-statements.yaml"
BASE_REVISION = "a38ad63a4f4ad83c895cbd1e32b2e760d878f356"
VERSION = "3.5.0-master-candidate.11"
MASTER = "docs/spec/SAI_3.5.md"
ACTIVE_SPEC = "docs/spec/ACTIVE_SPEC.yaml"
WORKFLOW = ".github/workflows/ci.yml"
CANDIDATE_PATHS = "docs/spec/sai35/candidate-paths.txt"
BOUNDARY_WRAPPER = "docs/spec/sai35/check_sai34_boundary_without_candidate.py"
SAI34_REGISTRY = "docs/spec/sai34/normative-statements.yaml"
SAI34_ACTIVATION = "docs/spec/sai34/activation.yaml"
TRACE = "docs/spec/sai35/traceability.md"
STATUS_DOC = "docs/spec/sai35/implementation-status.md"
COMPAT = "docs/spec/sai35/compatibility.md"
CHANGES = "docs/spec/sai35/change-register.md"
AUDIT = "docs/spec/sai35/requirement-audit.md"
RECORDS = "docs/spec/sai35/records-and-states.md"
LIFECYCLE = "docs/spec/sai35/lifecycle.md"
GOVERNANCE = "docs/spec/sai35/governance-security.md"
PROVENANCE = "docs/spec/sai35/provenance-novelty-independence.md"
ARCHITECTURE = "docs/spec/sai35/architecture-end-to-end.md"
ROADMAP = "docs/spec/sai35/roadmap.md"
DECISIONS = "docs/spec/sai35/decisions-and-review.md"
ISSUES = "docs/spec/sai35/open-spec-issues.md"
PROTOCOL = "docs/spec/sai35/matched-budget-protocol.md"
ACCEPTANCE = "docs/spec/sai35/acceptance-gd.md"
DEPLOYMENT = "docs/spec/sai35/deployment-autonomy.md"
DISTINGUISH = "docs/spec/sai35/mechanism-distinguishability.md"
CONSISTENCY = "docs/spec/sai35/semantic-consistency-report.md"
SEMANTIC_REFERENCE = "docs/spec/sai35/semantic_reference.py"
# Appendices that carry obligations: "equivalence class" may appear there only as a negation,
# because pairwise indistinguishability is not an equivalence relation (Appendix S §1).
NORMATIVE_TEXTS = (
    MASTER, LIFECYCLE, ARCHITECTURE, RECORDS, PROVENANCE, GOVERNANCE, ACCEPTANCE, PROTOCOL,
    DISTINGUISH,
    "docs/spec/sai35/ux-reports-glossary.md", DEPLOYMENT, ROADMAP, TRACE, COMPAT,
)  # fmt: skip
CODE_DIRS = ("src", "tests", "scripts", "migrations")
CODE_SUFFIXES = (".py", ".sql", ".md", ".yaml", ".yml", ".json", ".txt", ".toml")

# The entrypoint must keep exactly the values it had at the base commit.
ACTIVE_SPEC_VALUES = {
    "schema_version": 1,
    "architecture_version": "3.4.0-phased.1",
    "architecture_spec": "docs/spec/SAI_3.4.md",
    "activation_registry": "docs/spec/sai34/activation.yaml",
    "activation_state": "PHASED_ARCHITECTURAL_BASIS",
    "effectiveness": (
        "Same-SHA full CI success and documentation-only publication to "
        "integration-integrity-accounts."
    ),
    "executable_conformance_version": "3.3",
    "executable_spec": "docs/spec/SAI_3.3.md",
    "executable_registry": "docs/normative_statements.yaml",
    "executable_milestones": "docs/milestones.yaml",
    "full_runtime_activation": "DEFERRED",
    "ready_for_real_research": False,
}

# SHA-256 of every SAI 3.3 / SAI 3.4 file at BASE_REVISION. SAI 3.5 may not change one byte; there
# is no exception (the OD-10 allowlist widening of 9d44198 was reverted).
PROTECTED = {
    "docs/spec/ACTIVE_SPEC.yaml": (
        "4b9ed134325071cc2b0b3ee097db9a7e5054991353529838281abd8e5ef51479"
    ),
    "docs/spec/SAI_3.3.md": "d7576691ef846ef05d8a0036434402a6fb0317f3c28af97597d4fc5dc375c1aa",
    "docs/normative_statements.yaml": (
        "0e49fdc7544c0cbf56821d7463f1d86e1ec2089484c454d4d0310813638bae29"
    ),
    "docs/milestones.yaml": "e35f3455dd97c378058dcf8bfe57844129227b68c8504cb9a6e28739c4e9ea5d",
    "docs/spec/SAI_3.4.md": "d2828c937f76231b844eeda8f84628fa3b8ae047abb06ab2181dd3f1885cc63c",
    "docs/spec/SAI_3.4_Candidate.md": (
        "78d2ddf536bd55f7532c776b70b8fc4bb22372edb09d829ecbdc4b39110b14ed"
    ),
    "docs/spec/sai34/acceptance.md": (
        "b3b525ae628a5ec70cf24ad54c372719d5b322f43b1de7ae956c74120189bc40"
    ),
    "docs/spec/sai34/activation.yaml": (
        "d4e9b2ca8aafc86077594337cf737327ab245d590604184f0cafd34e2953c92f"
    ),
    "docs/spec/sai34/change-impact.md": (
        "1ae46679c92f41d5e9a25758f09100b9638d0536f7ac4d2170c34365d2cb6d16"
    ),
    "docs/spec/sai34/check_activation.py": (
        "a00a27b6559c16260a9bb1e7cfafc7afc5dd839eaed4932ee38d09fdfb84c8e1"
    ),
    "docs/spec/sai34/check_candidate.py": (
        "229e2c028327e597b90c07974a9e00ff6058842ab8f71a29b848ee1710673730"
    ),
    "docs/spec/sai34/decisions-and-review.md": (
        "22be410e5ce2b3e9b6d871a3b60effe097d3d325202569fdff93025ad70e40e2"
    ),
    "docs/spec/sai34/implementation-gap.md": (
        "b9942d736f7ff56ac9185b2fddb203dabc63dbbd608a950e323722f2bed6a725"
    ),
    "docs/spec/sai34/integration-activation.md": (
        "5000c6e161eaf90f03bcfbd5e8d751dd5d737213d3beb788a6d17e5cd611efe7"
    ),
    "docs/spec/sai34/normative-statements.yaml": (
        "3cde28259dcf3872bbdb8ae52958c6ef1f32608dfba06fd48fd2ea969e6ff075"
    ),
    "docs/architecture/sai34-autonomous-modeling.md": (
        "acd553336aaed057d1bbbf8948ef8d494e9dba6a612abf8fe68fd03facccd829"
    ),
    "docs/adr/ADR-0013-autonomous-scientific-modeling-candidate.md": (
        "483b4ab0c553548754f5690bd7b818568a1ff737f11390873c71db5bcc8d5862"
    ),
    "docs/adr/ADR-0014-phased-sai34-activation.md": (
        "157f2b7b24f7c9575ec7fde3e7253ea41c5d06d0e42690b68ee2739b8a585bbf"
    ),
}

AREAS = (
    "GOV", "LIFE", "PROB", "HYP", "MECH", "REF", "SEL", "MOD", "SIM", "VAL", "LOOP",
    "CWG", "REG", "NOV", "EVI", "RPT", "AUTO", "SEC", "COST", "GD", "CMP",
    "COM", "DOM", "MET", "PRD", "UXP", "FEN", "BEN", "NFR", "QAB",
)  # fmt: skip
AMENDMENT_CLASSES = [
    "proposed-specification",
    "approved-architecture-specification",
    "enabled-executable-requirement",
    "deferred-requirement",
    "experimental-science-candidate",
]
BASE_STATEMENTS = 77  # statements of candidate.5, which carry no amendment class
L_STAGE = re.compile(r"^(L[0-5](-L[0-5])?|L-R)$")
L_ROWS = ("L0", "L1", "L2", "L3", "L4", "L5", "L-R")
MAPPED_PHASES = [f"P35-{n}" for n in range(9)]  # P35-9 (activation) is outside the L route
# Section 0.5: the normative text is English. Candidate.7 listed Appendices U and V and ADR-0018
# here as zh-TW drafts; candidate.8 publishes them in English and the list is empty
# (S35-ISSUE-28 resolved). A new entry would need an Owner decision under OD-13.
LANGUAGE_EXCEPTIONS: tuple[str, ...] = ()
CHECKER = "docs/spec/sai35/check_candidate.py"
CANDIDATE_STAGES = ("CANDIDATE", "FINAL_ACTIVATION_CANDIDATE")
BINDING_FIELDS = [
    "version",
    "commit_sha",
    "bundle_root_sha256",
    "base_commit_sha",
    "patch_sha256",
    "reference_sha256",
]
NOT_AUTHORIZED = (
    "implementation_acceptance",
    "scientific_readiness",
    "commercial_readiness",
    "gate_pass",
    "g0_protocol_change",
    "discovery_protocol_change",
    "experimental_mechanism_activation",
    "production_deployment",
    "main_integration",
)
SHA40 = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
# S35-GOV-018: the G0 and Discovery acceptance protocols are frozen; digests taken with the version
# string masked, so only the version line may change.
FROZEN_PROTOCOLS = {
    "docs/spec/sai35/acceptance-gd.md": (
        "10b4060353d3878850296840d562a86a4b1788fa562f7c7c004eafe32fdb2403"
    ),
    "docs/spec/sai35/matched-budget-protocol.md": (
        "b9dc3084a1ef87be44e05b282a191190e15311b80f709d03a4e790deb73fd8d7"
    ),
}
BASE_STATUS = {
    "blocked": 5,
    "complete": 3,
    "partial": 45,
    "proposed": 22,
    "untested": 2,
}  # statuses of the 77 candidate.5 statements
# Candidate.8 (LIB-FINAL F-1 to F-10; Chief Auditor targeted repair of 2026-12-14, sections 5-8).
# S35-SEC-016 to S35-SEC-024: threshold authority model, external rollback anchor and the
# deterministic scenario suite of Appendix E sections 1.2 and 1.3, pinned.
AUTHORITY_MODEL = {
    "reference_configuration": {
        "governance_keys": 3,
        "threshold": 2,
        "offline": True,
        "value": "PROPOSED",
        "decision": "OD-43",
    },
    "classes": {
        "routine_owner": {
            "credentials": "owner_signing_key",
            "authorizes_transitions": False,
            "counts_towards_threshold": False,
            "signs": [
                "owner_gate",
                "envelope",
                "quarantine_decision",
                "enrolment",
                "stop",
                "revocation",
                "hold",
                "emergency_suspension",
                "own_loss_or_compromise_statement",
            ],
        },
        "governance": {
            "credentials": "governance_keys",
            "authorizes_transitions": True,
            "counts_towards_threshold": True,
            "signs": [
                "authority_transition",
                "hold_resolution",
                "compromise_report",
                "immediate_narrowing",
                "identity_verification",
            ],
        },
        "recovery": {
            "credentials": "suspension_credentials",
            "authorizes_transitions": False,
            "counts_towards_threshold": False,
            "signs": ["emergency_suspension", "hold", "compromise_report"],
            "decision": "OD-41",
        },
    },
    "transitions": [
        "owner_rotation",
        "owner_replacement",
        "owner_succession",
        "governance_key_enrolment",
        "governance_key_replacement",
        "governance_key_removal",
        "suspension_credential_change",
        "recovery_policy_change",
        "notice_period_change",
        "threshold_change",
        "trust_root_change",
        "identity_record_change",
        "self_placed_suspension_lifting",
    ],
    "revoked_key_reinstatement": "never",
    "self_authorized_trust_root": "refused",
    "required_properties": [
        "P1_k_at_least_2",
        "P2_n_at_least_k_plus_1",
        "P3_distinct_holders",
        "P4_owner_and_suspension_not_governance",
        "P5_k_non_owner_custodians",
        "P6_threshold_change_by_current_threshold",
    ],
    "payload_domain_tag": "LIB-AUTHORITY-V1",
    "replay_protection": ["epoch", "record_hash", "nonce", "expiry"],
    "proof_of_possession": "required",
    "notice_hours": {
        "transition": 72,
        "unplanned_succession": 168,
        "reconstruction": 168,
        "remote_verification_recovery": 168,
    },
    "residual": "full_governance_quorum_compromise_not_defended",
    "separated_facts": [
        "key_possession",
        "identity_binding",
        "identity_continuity",
        "governance_authorization",
        "owner_succession",
    ],
    "proof_of_possession_establishes_identity": False,
    "identity_verification": {
        "per_signing_custodian": True,
        "channel": "registered_out_of_band",
        "payload_or_deployment_contacts_accepted": False,
        "fingerprint_compared": "full_sha256",
        "short_code_is_verification": False,
        "independent_notice_paths": ["custodian_tools", "external_log_watcher"],
        "identity_record_source": "custodian_offline_checkpoint_hash",
        "channels_outside_deployment_admin_domain": True,
    },
    "procedures": [
        "R1_normal_rotation",
        "R2_lost_key_recovery",
        "R3_compromised_key_replacement",
        "R4_institutional_succession",
        "R5_governance_key_change",
    ],
    "compromised_key_continuity_counts": False,
    "unplanned_succession_requires": "appointing_authority_attestation",
    "planned_succession_consent": {
        "evidence": "outgoing_owner_registered_channel_readback",
        "per_signing_custodian": True,
        "outgoing_key_signature_sufficient": False,
        "void_when_outgoing_key": [
            "suspended",
            "reported_lost_or_compromised",
            "revoked",
            "under_investigation",
            "contested",
        ],
        "on_void": "unplanned_with_attestation_or_lapse",
        "allowed_from": ["NORMAL"],
    },
    "appointing_authority_decision": "OD-45",
    "emergency_suspension": {
        "single_holder_max_hours": 72,
        "renewable_by_single_credential": False,
        "per_credential_window_days": 30,
        "per_credential_max_in_window": 1,
        "stacking": False,
        "threshold_confirmation_max_days": 30,
        "threshold_lifting_notice_hours": 0,
        "after_expiry": "dual_control_until_threshold_closes_investigation",
        "holds_replacement_of_suspended_key": False,
        "affects_governance_keys": False,
        "audit_access_blocked": False,
        "owner_self_suspension_bounded": False,
        "voids_planned_succession_consent": True,
        "bounded_in_every_state": True,
        "single_holder_reaches_no_recovery": False,
        "investigation_cap": "hours_from_first_suspension_of_investigation",
        "later_single_holder_suspension_in_investigation": "evidence_only",
        "value": "PROPOSED",
        "decision": "OD-45",
    },
    "holds": {
        "per_credential_per_transition": 1,
        "bound_to": "pending_transition_sha256",
        "counted_from_suspended_or_revoked_credential": (
            "only_owner_key_suspended_by_single_holder_or_itself"
        ),
        "void_hold_sources": ["revoked", "own_holder_report", "threshold_suspension"],
        "owner_session_contest": True,
        "counting_contests_per_transition": 1,
        "single_rule": "S35-SEC-035",
        "narrowing_actions_holdable": False,
        "subject_hold_is_contest": True,
    },
    "threshold_narrowing": {
        "immediate": True,
        "holdable": False,
        "voids_pending_actions_of_suspended_credential": True,
    },
    "third_party_compromise_report": {
        "owner_key": "provisional_quarantine_until_threshold",
        "governance_key": "audit_only",
    },
    "pending_transitions_per_subject": 1,
    "commit_reverifies_threshold": True,
    "owner_enrolment_notice_hours": 24,
    "owner_enrolment_notice_recipients": ["owner", "custodians", "suspension_credential_holders"],
    "owner_enrolment_response_target_hours": 12,
    "containment_second_authoriser": {
        "not_owner": True,
        "owner_enrolled_min_age_days": 30,
        "owner_enrolled_after_investigation_qualifies": False,
        "age_measured_before": ["investigation_opened", "earliest_named_exposure"],
        "irreversible_non_narrowing_actions_consequential": True,
        "min_age_days": 30,
        "applies_to_every_enroller": True,
        "enrollers_covered": [
            "owner_signing_key",
            "pinned_review_key_enroller",
            "g0_verification_authorization_root",
            "any_other",
        ],
        "enrolled_after_investigation_qualifies": False,
        "enrolment_time_source": "external_authority_checkpoint_log",
        "enrolment_time_from_database_payload_or_configuration": False,
        "unlogged_enrolment_qualifies": False,
        "pinning_new_enroller_makes_key_qualify": False,
        "g0_enrolment_rules_changed": False,
        "value": "PROPOSED",
        "decision": "OD-45",
    },
    "owner_narrowing_via_account_session": True,
}
ROLLBACK_PROTECTION = {
    "anchor": "external_authority_checkpoint_log",
    "custodian_checkpoint_copies": True,
    "application_database_sufficient": False,
    "trust_file_sufficient": False,
    "decision": "OD-44",
    "freshness_minutes": 15,
    "restore_reconciliation": "required",
    "startup_requires_confirmed_read": True,
    "startup_grace_minutes": 0,
    "log_object_key": ["epoch_or_sequence", "payload_sha256"],
    "invalid_objects": "ignored_and_alerted",
    "first_valid_object_wins": True,
}
AUTHORITY_SCENARIOS = {
    "scenarios": [
        "AS-01",
        "AS-02",
        "AS-03",
        "AS-04",
        "AS-05",
        "AS-06",
        "AS-07",
        "AS-08",
        "AS-09",
        "AS-10",
        "AS-11",
        "AS-11b",
        "AS-12",
        "AS-13",
        "AS-14",
        "AS-15",
        "AS-16",
        "AS-17",
        "AS-18",
        "AS-19",
        "AS-20",
        "AS-21",
        "AS-22",
        "AS-23",
        "AS-24",
        "AS-25",
        "AS-26",
        "AS-27",
        "AS-28",
        "AS-29",
        "AS-30",
        "AS-31",
        "AS-32",
        "AS-33",
        "AS-34",
        "AS-35",
        "AS-36",
        "AS-37",
    ],
    "positive_controls": [
        "PC-01",
        "PC-02",
        "PC-03",
        "PC-04",
        "PC-05",
        "PC-06",
        "PC-07",
        "PC-08",
        "PC-09",
        "PC-10",
        "PC-11",
        "PC-12",
    ],
    "matrix": [
        "TM-01",
        "TM-02",
        "TM-03",
        "TM-04",
        "TM-05",
        "TM-06",
        "TM-07",
        "TM-08",
        "TM-09",
        "TM-10",
        "TM-11",
        "TM-12",
        "TM-13",
        "TM-14",
        "TM-15",
        "TM-16",
        "TM-17",
        "TM-18",
        "TM-19",
        "TM-20",
        "TM-21",
        "TM-22",
        "TM-23",
        "TM-24",
        "TM-25",
        "TM-26",
        "TM-27",
        "TM-28",
        "TM-29",
        "TM-30",
        "TM-31",
        "TM-32",
        "TM-33",
        "TM-34",
        "TM-35",
    ],
    "invariants": [
        "INV-1",
        "INV-2",
        "INV-3",
        "INV-4",
        "INV-5",
        "INV-6",
        "INV-7",
        "INV-8",
        "INV-9",
        "INV-10",
        "INV-11",
        "INV-12",
        "INV-13",
        "INV-14",
        "INV-15",
        "INV-16",
        "INV-17",
        "INV-18",
        "INV-19",
        "INV-20",
    ],
    "proves_universal_security": False,
}
REVIEW_FINDINGS = {
    "LIB-R1": 28,
    "LIB-R2": 16,
    "LIB-R3": 16,
    "LIB-R4": 13,
    "LIB-FINAL": 10,
    "CA-1214": 22,
    "LIB-C8": 15,
    "CA-1215": 15,
    "LIB-C9": 10,
    "LIB-C10": 5,
}  # rows per source in change register section 11.3
# Candidate.9 (LIB-C8 H-1, H-2, M-1 to M-7, L-1 to L-6; Chief Auditor final targeted closure of
# 2026-12-15, LIB section). S35-SEC-025 to S35-SEC-032 and S35-UXP-043: possession is not
# identity, bounded emergency authority, bounded holds, confirmed checkpoint read, enrolment
# table and Owner narrowing through the account session. Revisions of candidate.8 statements
# are listed in `candidate9_revisions`; `bounded_by_directive` is allowed only for the five
# statements below, each naming what it relaxes, its compensating controls and the directive.
REVISION_DIRECTIONS_C9 = ("strengthened", "clarified", "bounded_by_directive")
BOUNDED_BY_DIRECTIVE = ("S35-SEC-011", "S35-SEC-014", "S35-SEC-016", "S35-SEC-018", "S35-SEC-023")
DIRECTIVE_C9_SHA256 = "9d08db5cb202190d888c345c75ed2c60962b20b6c899c24628a70c0d5f5da8a3"
CANDIDATE9_STATEMENTS = (
    "S35-SEC-025",
    "S35-SEC-026",
    "S35-SEC-027",
    "S35-SEC-028",
    "S35-SEC-029",
    "S35-SEC-030",
    "S35-SEC-031",
    "S35-SEC-032",
    "S35-UXP-043",
)
SUPERSEDED_C8 = "3.5.0-master-candidate.8"
SEPARATED_FACTS = [
    "key_possession",
    "identity_binding",
    "identity_continuity",
    "governance_authorization",
    "owner_succession",
]
GLOSSARY = "docs/spec/sai35/ux-reports-glossary.md"
C9_MARKERS = {
    GOVERNANCE: ("### 1.6 ", "### 1.7 ", "### 1.8 "),
    "docs/spec/sai35/product-experience-engineering.md": (
        "### V4.32 ",
        "`authority.dual_control`",
    ),
}
# Candidate.10 (LIB-C9 H-A, M-A to M-C, L-a to L-f). S35-SEC-033 to S35-SEC-036 and
# S35-FEN-014: planned-succession consent verified out of band and voided by a suspension,
# qualifying second authoriser, one hold rule, suspension bounds in every state. Revisions of
# candidate.9 statements are listed in `candidate10_revisions`; `bounded_by_directive` and
# `reconciled` are allowed only for the statements below, each naming what it relaxes and its
# compensating controls.
REVISION_DIRECTIONS_C10 = ("strengthened", "clarified", "bounded_by_directive", "reconciled")
BOUNDED_BY_DIRECTIVE_C10 = ("S35-SEC-011", "S35-SEC-014")
RECONCILED_C10 = ("S35-SEC-018", "S35-SEC-029")
CANDIDATE10_STATEMENTS = ("S35-SEC-033", "S35-SEC-034", "S35-SEC-035", "S35-SEC-036", "S35-FEN-014")
SUPERSEDED_C9 = "3.5.0-master-candidate.9"
VOID_CONSENT_WHEN = [
    "suspended",
    "reported_lost_or_compromised",
    "revoked",
    "under_investigation",
    "contested",
]
VOID_HOLD_SOURCES = ["revoked", "own_holder_report", "threshold_suspension"]
# Superseded hold sentences of candidate.9 (LIB-C9 M-C); none may reappear anywhere.
HOLD_CONTRADICTIONS = (
    (
        "a hold by a credential that is suspended, reported lost or compromised, "
        "or revoked counts for nothing"
    ),
    (
        "a hold by a credential that is SUSPENDED, reported lost or compromised "
        "by its own holder, or REVOKED counts for nothing"
    ),
    "Owner key: only stops, envelope revocations, holds and its own",
    "by the suspended Owner key or by any other single holder",
)
C10_MARKERS = {
    GOVERNANCE: (
        "**One hold rule (S35-SEC-035).**",
        "**Qualifying second authoriser (S35-SEC-034).**",
        "**Bounds in every state (S35-SEC-036).**",
    ),
    "docs/spec/sai35/product-experience-engineering.md": (
        "### V4.22 Keys and authority status",
        "**Irreversible decisions during an investigation",
        "(S35-FEN-014, candidate.10)",
        "| S35-FEN-014 |",
    ),
}
# Candidate.11 (LIB-C10 M-1), an amendment of the active candidate.10. S35-SEC-034: during an
# investigation a second authoriser's key qualifies only if its enrolment, by any enroller, entered
# the external checkpoint log at least 30 days before the investigation and the named exposure
# time; INV-19 covers every enroller; AS-37 is a deployment administrator holding a stolen Owner
# key who pins a new review-key enroller. Only the two statements below may change, and only as a
# strengthening or clarification recorded in `candidate11_revisions`; candidate.10 is recorded in
# `amended_active_version` and its bound files are never edited here (S35-GOV-015).
CANDIDATE10 = "3.5.0-master-candidate.10"
APPROVED_C10 = "61708bc685c0eb070e7618264d687b6dabe31001"
REVISION_DIRECTIONS_C11 = ("strengthened", "clarified")
CANDIDATE11_REVISED = ("S35-SEC-024", "S35-SEC-034")
ENROLLERS_COVERED = [
    "owner_signing_key",
    "pinned_review_key_enroller",
    "g0_verification_authorization_root",
    "any_other",
]
INV19_PHRASES = (
    "from a key enrolled, by any enroller, during the investigation or less than 30 days before it "
    "or before the named exposure time",
    "or from a key whose enrolment has no entry in the external checkpoint log",
    "the time of an enrolment is that of its log entry",
)
ADMIN_ROW_PHRASES = (
    "make a key qualify as the second authoriser of an investigation by pinning an enroller or by "
    "dating an enrolment",
    "only a checkpoint-log entry at least 30 days old counts",
)
# Superseded candidate.10 wording that let a key of a non-Owner enroller qualify unconditionally
# (LIB-C10 M-1); none may reappear anywhere.
M1_SUPERSEDED = (
    "whose key was enrolled by an enroller other than the Owner signing key, or by the Owner "
    "signing key",
    "a key enrolled by an enroller other than the Owner signing key (an independent reviewer key",
    "whose key was not enrolled by the Owner signing key, or was so enrolled",
    "second authorisation from a key that the Owner key enrolled during the investigation",
    "| cannot add keys, swap a new key in a payload",
    "(a key the Owner signing key enrolled during the investigation, or less than 30 days before "
    "it, never qualifies)",
)
# The candidate.10 rows that M-1 rewrote; the self-test restores them to show they are rejected.
INV19_C10_ROW = (
    "| INV-19 | while an investigation of the Owner key is open, no consequential or irreversible "
    "non-narrowing operation takes effect with a second authorisation from a key that the Owner "
    "key enrolled during the investigation or less than 30 days before it or before the named "
    "exposure time |"
)
ADMIN_C10_ROW = (
    "| deployment administrator or implementation agent | cannot add keys, swap a new key in a "
    "payload, redirect a contact, forge or pre-empt checkpoints, or start without a confirmed log "
    "read, or serve a changed identity record | AS-08, AS-09, AS-11b, AS-17, AS-21, AS-22, AS-35 |"
)
C11_MARKERS = {
    MASTER: ("### 0.6.9 Amendment candidate.11",),
    GOVERNANCE: (
        "AS-37 is added by candidate.11.",
        "whatever its enroller: the Owner signing key, the review-key enroller pinned by "
        "deployment configuration",
        "a key without such an entry never qualifies",
        "the key qualifies as the second authoriser of an investigation only under S35-SEC-034",
        "announced and logged as above; qualifies as the second authoriser of an investigation "
        "only under S35-SEC-034",
    ),
    "docs/spec/sai35/product-experience-engineering.md": (
        "a key qualifies only if its enrolment entered the external checkpoint log at least 30 "
        "days before the investigation",
        "A reviewer key acts as the second authoriser of an investigation only under S35-SEC-034",
    ),
    GLOSSARY: (
        "a person other than the Owner whose key's enrolment, by any enroller, took effect",
    ),
}
REVISION_DIRECTIONS = ("strengthened", "clarified", "restored_to_base")
SUPERSEDED_C7 = "3.5.0-master-candidate.7"
APPENDIX_V = "docs/spec/sai35/product-experience-engineering.md"
APPENDIX_U = "docs/spec/sai35/scientific-metrics.md"
ADR_0018 = "docs/adr/ADR-0018-domain-extension-contract.md"
SUSPECT_MARKERS = (
    "### V4.31 ",
    "`envelope.suspect`",
    "`inbox.item_suspect`",
    "`report.claim_quarantined`",
    "`authority.suspect_explained`",
)
BILINGUAL_DOCUMENTS = ("docs/spec/sai35/ux-reports-glossary.md", "docs/spec/sai35/REPORT.zh-TW.md")
CJK = re.compile(r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]")
STATUS_VALUES = ["complete", "partial", "proposed", "blocked", "untested"]
ACTIONS = ("kept", "refined", "split", "merged", "replaced", "removed")
RETIRED = [f"D-{n:03}" for n in range(1, 47)]
ARMS = {"A": "single frontier LLM", "B": "existing LIB workflow", "C": "LIB with Discovery"}
METRICS = [
    "true-cause discovery",
    "effective mechanism diversity",
    "discriminating-experiment efficiency",
    "false discoveries",
    "independent reproducibility",
]
EPISTEMIC_STAGES = ["EXPLORATORY_IDEA", "TESTABLE_HYPOTHESIS", "EVIDENCE_SUPPORTED_CONCLUSION"]
EPISTEMIC_STAGE_SCOPE = ["ExploratoryIdea", "Hypothesis", "ClaimStateProjection"]
DISTINGUISHABILITY = {
    "definition": DISTINGUISH,
    "identity": "forward_model_content_hash",
    "verdicts": ["DISTINGUISHABLE", "INDISTINGUISHABLE", "UNRESOLVED"],
    "relation_is_transitive": False,
    "transitive_merge_allowed": False,
    "diversity": "max_pairwise_certified_distinguishable_set",
    "unresolved_counts_in_headline": False,
    "near_duplicate_invariant": False,
    "diversity_role": "descriptive_never_primary",
    "adequacy_required_before_endorsement": True,
}
MATCHED_COST = {
    "primary_rule": "frozen_realized_cost_checkpoints",
    "checkpoints_frozen_before_any_arm_runs": True,
    "reservation_before_start": True,
    "checkpoint_accounting": "retrospective_on_settled_cost",
    "operations_charged_from_start": True,
    "unsettled_charged_at": "reservation",
    "overrun_or_missing_headroom": "incident_cost_unmatched",
    "straddling_attempt_supplies_checkpoint": False,
    "score_depends_only_on_own_trace": True,
    "min_final_cost_rule": "secondary_only",
    "unmatched_label": "COST_UNMATCHED",
}
TERMINATION_DIMENSIONS = {
    "operational_termination": ["VALID", "INVALID"],
    "experimental_completion": ["NOT_PERFORMED", "PARTIAL", "COMPLETED"],
    "scientific_acceptance": ["NONE", "PENDING_CAUSAL_WARRANT_GATE", "ACCEPTED_DISCOVERY"],
    "stop_before_experiment": ["VALID", "NOT_PERFORMED", "NONE"],
}
S1_COUNTEREXAMPLES = [*(f"S1-CE-{n}" for n in range(1, 12)), "S3-CE"]
S2_COUNTEREXAMPLES = [f"S2-CE-{n}" for n in range(1, 11)]
EVALUATION_OUTCOMES = [
    "EXACT_IDENTIFICATION",
    "INDISTINGUISHABLE_ALTERNATIVE",
    "UNRESOLVED_ALTERNATIVE",
    "CORRECT_ABSTENTION",
    "FALSE_NULL",
    "FORCE_FIT",
    "WRONG_CLAIM",
    "VALIDATED_NEW_MECHANISM",
    "PROPOSAL_ONLY",
    "UNSUPPORTED_CLAIM",
]
EVIDENCE_LEVELS = ["PROPOSAL", "SUPPORTED", "CONFIRMED"]
S4_COUNTEREXAMPLES = ["S4-CE", "S5-CE"]
GD_FRAMEWORK = {
    "separate_from_g0_g9": True,
    "g0_g9_completion_implies_discovery": False,
    "requires_independent_evaluator": True,
    "implementer_may_sign": False,
    "substitutes_for_g_gates": False,
    "synthetic_success_is_real_discovery_validation": False,
    "evaluated_levels": [],
}
ENVELOPE = {
    "automatic_registration_inside_bounds": True,
    "authorizes_conclusions": False,
    "never_inside": [
        "physical_experiments",
        "fabrication",
        "publication",
        "irreversible_actions",
        "non_public_egress",
        "validator_protocol_policy_changes",
    ],
    "satisfies_per_hypothesis_preauthorization": "NO_UNTIL_OD-14",
}
# State tables that must exist, per registry list, in the named appendix.
STATE_TABLES = {
    "epistemic_stages": RECORDS,
    "claim_states": RECORDS,
    "anomaly_states": RECORDS,
    "reframing_kinds": RECORDS,
    "campaign_states": LIFECYCLE,
    "autonomy_levels": GOVERNANCE,
    "novelty_classes": PROVENANCE,
}
# Load-bearing phrases per statement key (checked in the master's statement paragraph).
REQUIRED_PHRASES = {
    "auto.no_external_coding_agent": (
        "production research must not depend on Codex, Claude Code or any other external coding "
        "agent",
        "*Acceptance (T-S35-AUTO-001",
        "zero coding-agent invocations",
        "coding-agent executables are absent",
    ),
    "gd.independence": (
        "completing G0–G9 never implies successful autonomous discovery",
        "independent evaluator",
        "Synthetic benchmark success is never reported as real discovery validation",
    ),
    "cmp.three_arms": (
        "(A) single frontier LLM",
        "(B) existing LIB workflow",
        "(C) LIB with Discovery",
    ),
    "cmp.metrics": (
        *METRICS,
        "never raw hypothesis counts",
        "invalid",
        "two axes that are never merged",
        "outcome rates at the primary checkpoint: exact identification",
        "experimentally indistinguishable alternative",
        "correct abstention",
        "independently validated new-mechanism discovery",
        "counted only as a proposal",
        "no outcome category is folded into another",
        "never taken from the arm's own label",
        "every answer below SUPPORTED",
        "is counted only as a proposal, never as an identification, a discovery or a false "
        "discovery",
        "it is an unsupported claim, counted as an error whether or not it matches the truth",
        "a label never outweighs an action",
        "computed by the evaluator from the data admitted before the registration, never supplied "
        "by the arm",
        "the unsupported-claim rate",
    ),
    "cmp.matching": (
        "actual realized consumption",
        "COST_UNMATCHED",
        "information exposure",
        "frozen before any arm runs and independent of outcomes",
        "reserves its maximum cost before it starts",
        "settles its realized cost after it ends",
        "checkpoints are evaluated retrospectively on settled costs",
        "straddles a checkpoint supplies nothing to it",
        "early stopping cannot move the comparison point",
        "only a labelled secondary sensitivity analysis",
    ),
    "mech.distinguishable_classes": (
        "never its name",
        "DISTINGUISHABLE, INDISTINGUISHABLE or UNRESOLVED",
        "Pairwise indistinguishability is not an equivalence relation",
        "may merge pairs transitively",
        "never a raw count of hypotheses",
        "A = 0, B = 0.75 and C = 1.50 at threshold 1",
        "it is not invariant under near-duplicates",
        "{0, 0.9, 1.8, 2.7} at threshold 1 giving diversity 2 that rises to 3",
        "diversity 2 (neither 1 nor 3)",
    ),
    "mech.search_space_expansion": (
        "tested for adequacy",
        "never by its rank among the held mechanisms",
        "a larger budget never relaxes the criterion",
    ),
    "gov.product_category": (
        "is a valid operational termination but not a completed experimental campaign",
        "stopped safely before any experiment ran",
        "never a discovery",
    ),
    "life.campaign_states": (
        "operational termination",
        "experimental completion",
        "scientific acceptance",
    ),
    "sec.autonomy_levels": ("authorizes actions and spending only", "creates no evidence"),
    "loop.stop_insufficient": (
        "INSUFFICIENT_VALIDATION",
        "STOPPED",
        "success of governance",
        "valid operational termination",
        "never a discovery",
    ),
    "cwg.exclusive_confirmation": ("exclusive confirmation authority", "only path to CONFIRMED"),
    "hyp.epistemic_stages": (
        "exploratory idea",
        "testable hypothesis",
        "evidence-supported conclusion",
        "Discovery may propose but never confirm",
        "Hypotheses and scientific claims, and only they",
        "carry no epistemic stage",
        "that authorization admits nothing",
    ),
    "reg.envelope_registration": (
        "ResearchEnvelope",
        "without a per-registration human action",
        "are never inside an envelope",
    ),
    "reg.envelope_limits": (
        "never weakens the independent authorization of consequential conclusions",
        "never replaces an individual signed authorization that an inherited rule requires",
        "OD-14",
    ),
    "sec.owner_key_suspension_loss_compromise": ("no single credential can revoke the Owner key",),
    "sec.authority_classes": (
        "no single credential of any class authorises one",
        "routine Owner signing key alone never authorises an authority transition",
        "cannot take over governance",
        "is never reinstated by anyone",
    ),
    "sec.governance_threshold": (
        "2-of-3",
        "OD-43",
        "(P1) k is at least 2",
        "no new cryptographic primitive",
    ),
    "sec.authority_transition_records": (
        "`LIB-AUTHORITY-V1`",
        "proof of possession",
        "256-bit nonce",
        "a root that authorises itself is never accepted",
    ),
    "sec.atomic_authority_transition": ("committed atomically", "refused as stale"),
    "sec.rollback_external_anchor": (
        "the mutable application database alone is not sufficient against a malicious database "
        "administrator",
        "OD-44",
    ),
    "sec.signature_status_dimensions": (
        "a valid signature from a compromised key never implies trustworthy authorisation",
    ),
    "sec.compromise_quarantine": (
        "QUARANTINED",
        "Historical records are never deleted, edited, re-signed",
        "Compromise of a full governance quorum",
        "does not defend against",
    ),
    "sec.authority_adversarial_acceptance": (
        "AS-01 to AS-15",
        "PC-01 to PC-05",
        "INV-1 to INV-9",
        "AS-16 to AS-30",
        "PC-06 to PC-10",
        "INV-10 to INV-16",
        "AS-31 to AS-36",
        "PC-11 and PC-12",
        "INV-17 to INV-20",
        "AS-37",
        "AS-01 to AS-37 and AS-11b",
        "it does not prove that the design is secure against every attack",
    ),
    "uxp.suspect_investigation": ("V4.31", "`authority.suspect_explained`"),
    "sec.possession_identity_separation": (
        "never establishes identity, continuity or succession",
        "never infers one from another",
    ),
    "sec.identity_binding_out_of_band": (
        "own offline checkpoint copy",
        "never through a contact named in the payload",
        "compares all of it with the decoded payload",
        "is never content verification",
        "A deployment administrator alone can therefore never swap the Owner key",
    ),
    "sec.owner_key_change_procedures": (
        "the compromised key's signatures are never continuity evidence",
        "A hold by the subject key",
    ),
    "sec.bounded_emergency_suspension": (
        "lasts at most 72 hours",
        "No single credential can extend, renew or restart it",
        "at most one such suspension or compromise report per rolling 30 days",
        "never holds a replacement, revocation or succession of that key",
        "ever refuses an authorised reader access to the security audit record",
    ),
    "sec.threshold_narrowing_bounded_holds": (
        "such a narrowing action cannot be held",
        "each credential may hold a given transition once",
        "At most one transition per subject",
    ),
    "sec.checkpoint_log_startup_validity": ("whatever time has passed", "first valid object"),
    "sec.purpose_key_enrolment": ("takes effect only after 24 hours",),
    "sec.owner_narrowing_session": ("Neither needs a signing key",),
    "uxp.custodian_suspension_roles": ("V4.32", "W9", "W10"),
    "sec.planned_succession_consent": (
        "never a contact named in the payload",
        "necessary for a planned succession and never sufficient",
        "A suspension never holds a succession; it voids the outgoing key's consent.",
        "without a named appointing authority it lapses",
    ),
    "sec.containment_second_authorisation": (
        "never qualifies",
        "every irreversible action other than a narrowing action",
        "every suspension-credential holder's registered channels",
        "whatever its enroller (the Owner signing key",
        "it is never taken from the application database, the enrolment payload, the "
        "deployment configuration or a review-authorities file",
        "a key whose enrolment has no such entry never qualifies",
        "makes no key qualify sooner",
    ),
    "sec.hold_counting_rule": (
        "when k governance keys suspended it (an immediate threshold suspension",
        "at most one contest per transition counts",
        "No other statement, table or screen states a different rule.",
    ),
    "sec.suspension_bounds_every_state": (
        "including GOVERNANCE_DEGRADED",
        "it never by itself moves the deployment to SUSPENDED_NO_RECOVERY",
        "at the latest 72 hours after the first suspension of that investigation",
    ),
    "fen.cross_origin_opener_policy": ("`Cross-Origin-Opener-Policy: same-origin`",),
    "gov.precedence": ("inherited text wins on any conflict", "spec issue"),
    "gov.not_active": ("CANDIDATE — NOT ACTIVE", "Independent Chief Auditor"),
}
CONTRADICTIONS = (
    re.compile(r"READY_FOR_REAL_RESEARCH\s*=\s*true", re.I),
    re.compile(r"Status:\s*\*\*ACTIVE"),
    re.compile(r"\bG0 (?:is )?PASSED\b"),
    re.compile(r"\bSAI 3\.5 is (?:now )?active\b", re.I),
)
REQ = re.compile(r"\bS35-(?!ISSUE-)([A-Z]+)-(\d{3})\b")
TEST = re.compile(r"\bT-S35-[A-Z]+-\d{3}\b")
OLD = re.compile(r"\bD-(\d{3})\b")
STATEMENT = re.compile(r"<!-- statement: ([\w.]+) -->\n\*\*(S35-[A-Z]+-\d{3}) (MUST|SHOULD)\*\*")
SUBSECTION = re.compile(r"^### (3\.\d+) ", re.M)
EVIDENCE = re.compile(r"^(?:([0-9a-f]{7,40}):)?([\w./-]+)$")
CHANGE_ROW = re.compile(r"^\| (D-\d{3}) \| `([\w.]+)` \| (\w+) \| ([^|]*) \| [^|]+ \|$", re.M)


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def changed_paths() -> set[str]:
    """Paths the working tree changes relative to the base, as the SAI 3.4 checker sees them."""
    diff = git("diff", "--name-only", BASE_REVISION)
    assert diff.returncode == 0, f"base commit {BASE_REVISION} unavailable: {diff.stderr}"
    untracked = git("ls-files", "--others", "--exclude-standard").stdout
    return (set(diff.stdout.splitlines()) | set(untracked.splitlines())) - {""}


def code_mentions() -> list[str]:
    """Files under the code directories that mention an S35 requirement identifier."""
    found = []
    for directory in CODE_DIRS:
        for path in sorted((ROOT / directory).rglob("*")):
            if path.suffix in CODE_SUFFIXES and REQ.search(
                path.read_text(encoding="utf-8", errors="replace")
            ):
                found.append(str(path.relative_to(ROOT)))
    return found


def evidence_status(registry: dict) -> dict[str, bool | None]:
    """True: exists; False: missing; None: its commit is not in this clone (not verifiable)."""
    result: dict[str, bool | None] = {}
    commits: dict[str, bool] = {}
    for statement in registry["normative_statements"]:
        for ref in statement["evidence"]:
            match = EVIDENCE.match(ref)
            if not match:
                result[ref] = False
                continue
            sha, path = match.groups()
            if sha is None:
                result[ref] = (ROOT / path).exists()
                continue
            if sha not in commits:
                commits[sha] = git("cat-file", "-e", f"{sha}^{{commit}}").returncode == 0
            result[ref] = (git("cat-file", "-e", ref).returncode == 0) if commits[sha] else None
    return result


def load() -> dict:
    registry = yaml.safe_load(read(REGISTRY))
    paths = [*registry["documents"], ACTIVE_SPEC, WORKFLOW, CANDIDATE_PATHS]
    return {
        "registry": registry,
        "texts": {path: read(path) for path in paths},
        "protected": {path: (ROOT / path).read_bytes() for path in PROTECTED},
        "changed": changed_paths(),
        "code_mentions": code_mentions(),
        "evidence": evidence_status(registry),
        "semantic": semantic_reference(),
    }


def semantic_reference() -> str:
    """Run the executable definitions and counterexamples, and their wrong-variant self-test."""
    run = subprocess.run(
        [sys.executable, "-I", str(ROOT / SEMANTIC_REFERENCE), "--self-test"],
        capture_output=True,
        text=True,
    )
    return "OK" if run.returncode == 0 else (run.stdout + run.stderr).strip()


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def paragraph(spec: str, req: str, level: str = "MUST") -> str:
    """The statement paragraph (without its comment line) that starts with the bold identifier."""
    for block in spec.split("\n\n"):
        lines = block.strip().split("\n", 1)
        if len(lines) == 2 and lines[1].startswith(f"**{req} {level}**"):
            return flat(lines[1])
    raise AssertionError(f"no statement paragraph for {req}")


def composed(s: dict) -> str:
    return flat(
        f"**{s['requirement_id']} {s['level']}** — {s['text']} "
        f"*Acceptance ({s['planned_tests'][0]}, {s['acceptance_kind']}):* {s['acceptance']}"
    )


def trace_row(s: dict) -> str:
    return (
        f"| {s['requirement_id']} | `{s['key']}` | {s['owner_component']} | "
        f"{s['planned_tests'][0]} | {', '.join(s['gates'])} | {s['phase']} | {s['status']} |"
    )


def inherited_row(s: dict) -> str:
    inherited = s["inherited"]
    return (
        f"| {s['requirement_id']} | {', '.join(inherited['sai34']) or '—'} | "
        f"{', '.join(inherited['sai33']) or '—'} | {', '.join(s['replaces']) or 'new'} |"
    )


def table_rows(text: str, first: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith(f"| {first} |")]


def check(state: dict) -> None:  # one linear list of document rules
    data, texts, protected = state["registry"], state["texts"], state["protected"]
    spec = texts[MASTER]

    # 1. The candidate declares itself inactive and changes nothing that is active.
    assert data["spec_version"] == VERSION, "spec version"
    assert data["status"] == "CANDIDATE", "registry status must be CANDIDATE"
    assert data["activation_status"] == "NOT_ACTIVE", "registry must say NOT_ACTIVE"
    assert data["integrated"] is False, "the candidate is not integrated"
    assert data["owner_approval"] == "PENDING", "no Owner approval exists"
    assert data["ready_for_real_research"] is False, "READY_FOR_REAL_RESEARCH stays false"
    assert data["g0_status"] == "NOT_PASSED", "G0 is not passed"
    assert data["changes_sai34"] is False and data["changes_g0_g9"] is False, "no SAI 3.4 change"
    assert data["base_revision"] == BASE_REVISION, "base revision"
    assert data["spec_document"] == MASTER, "master document"
    assert data["deferred_rationale"] and data["review_trigger"], "deferral fields"
    date.fromisoformat(data["review_at"])
    for path, expected in PROTECTED.items():
        assert hashlib.sha256(protected[path]).hexdigest() == expected, f"changed: {path}"
    assert yaml.safe_load(texts[ACTIVE_SPEC]) == ACTIVE_SPEC_VALUES, "ACTIVE_SPEC.yaml values"
    assert "3.5" not in texts[ACTIVE_SPEC] and "sai35" not in texts[ACTIVE_SPEC]
    for path in ("docs/normative_statements.yaml", "docs/milestones.yaml"):
        assert not REQ.search(protected[path].decode("utf-8")), f"S35 identifier in {path}"
    assert not state["code_mentions"], f"S35 identifiers in code: {state['code_mentions']}"

    status = [line for line in spec.splitlines() if line.startswith("Status:")]
    assert len(status) == 1, "exactly one status line in the master"
    for term in ("CANDIDATE — NOT ACTIVE", "Not integrated", "does not change SAI 3.4", "G0–G9"):
        assert term in status[0], f"status line lacks {term!r}"
    assert "`READY_FOR_REAL_RESEARCH = false`" in spec, "master must state readiness false"
    assert "G0 is NOT PASSED" in spec, "master must state G0 is NOT PASSED"
    for path, text in texts.items():
        if path not in (ACTIVE_SPEC, WORKFLOW, CANDIDATE_PATHS):
            assert VERSION in text, f"version missing in {path}"
        for pattern in CONTRADICTIONS:
            assert not pattern.search(text), f"{path}: {pattern.pattern}"

    # 2. Every S35 statement in the master agrees with the registry, and identifiers are unique.
    statements = data["normative_statements"]
    by_id = {s["requirement_id"]: s for s in statements}
    pairs = STATEMENT.findall(spec)
    md_ids = [req for _, req, _ in pairs]
    md_keys = [key for key, _, _ in pairs]
    assert len(md_ids) == len(set(md_ids)) and len(md_keys) == len(set(md_keys)), "duplicate"
    assert len(by_id) == len(statements), "duplicate requirement_id in the registry"
    assert len({s["key"] for s in statements}) == len(statements), "duplicate key in registry"
    assert [s["requirement_id"] for s in statements] == md_ids, "registry order or set differs"
    assert {(k, r, lvl) for k, r, lvl in pairs} == {
        (s["key"], s["requirement_id"], s["level"]) for s in statements
    }, "master statements and registry differ"
    assert list(data["areas"]) == list(AREAS), "areas changed"
    per_area = Counter()
    subsections = [(m.start(), m.group(1)) for m in SUBSECTION.finditer(spec)]
    for match in STATEMENT.finditer(spec):
        s = by_id[match.group(2)]
        area, number = REQ.match(s["requirement_id"]).groups()
        per_area[area] += 1
        assert area == s["area"] and int(number) == per_area[area], f"ID sequence: {match.group(2)}"
        owner = [name for pos, name in subsections if pos < match.start()]
        assert owner and owner[-1] == s["section"] == data["areas"][area]["section"], (
            f"{s['requirement_id']} is not in its section"
        )
        assert paragraph(spec, s["requirement_id"], s["level"]) == composed(s), (
            f"statement text differs from the registry: {s['requirement_id']}"
        )

    # 3. Registry rows are complete and claim no runtime evidence.
    sai34 = yaml.safe_load(protected[SAI34_REGISTRY])
    asm_ids = {row["requirement_id"] for row in sai34["normative_statements"]}
    activation = yaml.safe_load(protected[SAI34_ACTIVATION])
    sai33_ids = set(activation["inherited_profile"]["requirement_test_bindings"])
    assert data["status_values"] == STATUS_VALUES, "status vocabulary"
    for s in statements:
        req = s["requirement_id"]
        assert s["level"] in ("MUST", "SHOULD"), req
        assert s["tests"] == [], f"{req}: a candidate cannot claim executed tests"
        assert s["planned_tests"] == [f"T-{req}"], req
        assert s["text"] and s["acceptance"] and s["acceptance_kind"] and s["missing"], req
        assert s["status"] in STATUS_VALUES, f"{req}: status {s['status']!r}"
        if s["status"] in ("complete", "partial"):
            assert s["evidence"], f"{req}: {s['status']} needs evidence"
        for ref in s["evidence"]:
            assert state["evidence"].get(ref) is not False, f"{req}: evidence missing: {ref}"
        assert s["owner_component"] in data["components"], f"{req}: unknown component"
        assert s["phase"] in data["roadmap_phases"], f"{req}: unknown phase"
        assert s["gates"] and set(s["gates"]) <= set(data["gates"]), f"{req}: unknown gate"
        assert set(s["inherited"]["sai34"]) <= asm_ids, f"{req}: unknown SAI 3.4 obligation"
        assert set(s["inherited"]["sai33"]) <= sai33_ids, f"{req}: unknown SAI 3.3 requirement"
        assert set(s["replaces"]) <= set(RETIRED), f"{req}: unknown retired identifier"

    # 3b. Candidate.7: every statement added since candidate.5 carries an amendment class, a
    #     decision source and an L stage; none is an activated executable requirement while
    #     the candidate is NOT_ACTIVE; §2.2.1 maps every capability to an L stage.
    assert data["amendment_classes"] == AMENDMENT_CLASSES, "amendment class vocabulary"
    classed = [s for s in statements if "amendment_class" in s]
    assert len(statements) - len(classed) == BASE_STATEMENTS, "a new statement lacks a class"
    assert len(classed) == data["counts"]["classed_statements"], "classed statement count"
    for s in classed:
        req = s["requirement_id"]
        assert s["amendment_class"] in AMENDMENT_CLASSES, f"{req}: unknown amendment class"
        if data["activation_status"] == "NOT_ACTIVE":
            assert s["amendment_class"] != "enabled-executable-requirement", (
                f"{req}: activated while NOT_ACTIVE"
            )
        assert str(s.get("decision_source", "")).strip(), f"{req}: decision source"
        assert L_STAGE.match(str(s.get("l_stage", ""))), f"{req}: l_stage"
    has_l = "### 2.2.1 " in spec
    cap_l = spec.split("### 2.2.1 ", 1)[1].split("### 2.3 ", 1)[0] if has_l else ""
    for c in data["capabilities"]:
        row = next((x for x in cap_l.splitlines() if x.startswith(f"| {c['id']} | L")), "")
        assert row and f"| {', '.join(c['gates'])} |" in row, f"§2.2.1 L-stage row: {c['id']}"

    # 3c. Language (§0.5): normative statement text is English; every candidate.7 statement
    #     carries a zh-TW parallel without normative force; the English documents contain no
    #     CJK text; each zh-TW draft still in the candidate names its exception (S35-ISSUE-28).
    for s in statements:
        for field in ("text", "acceptance"):
            assert not CJK.search(s[field]), f"{s['requirement_id']}: {field} is not English"
    for s in classed:
        for field in ("text_zh_tw", "acceptance_zh_tw"):
            assert CJK.search(str(s.get(field, ""))), f"{s['requirement_id']}: {field} missing"
    for path in data["documents"]:
        if path in LANGUAGE_EXCEPTIONS:
            assert "S35-ISSUE-28" in texts[path], f"{path}: language exception not stated"
        elif path not in BILINGUAL_DOCUMENTS:
            assert not CJK.search(texts[path]), f"{path}: normative document is not English"

    # 3d. Roadmap §5 (S35-COM-003): every P35 phase 0-8 is mapped to an L row; a phase mapped to
    #     several rows names its part each time; every §2 prerequisite of a phase in an L0-L5
    #     row is in the same row or an earlier L0-L5 row (naming it is not enough; LIB-R2 #3);
    #     in L-R it may also be a phase of an L0-L5 row that the prerequisite column names; a
    #     statement with a single L stage belongs to a phase mapped to that row.
    road = texts[ROADMAP]
    sec2 = road.split("## 2. Phases", 1)[1].split("\n## ", 1)[0]
    prereq = {}
    for line in sec2.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"P35-\d", cells[0]):
            prereq[cells[0]] = set(re.findall(r"P35-\d", cells[2].split("; may ")[0])) - {cells[0]}
    sec5 = road.split("## 5. L stages", 1)[1] if "## 5. L stages" in road else ""
    l_rows = []
    for line in sec5.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] in L_ROWS and len(cells) == 6:
            parts = re.findall(r"(P35-\d)(?: \(([^)]*part)\))?", cells[2])
            l_rows.append((cells[0], parts, set(re.findall(r"P35-\d", cells[3]))))
    assert [row[0] for row in l_rows] == list(L_ROWS), "roadmap §5 L rows"
    occurrences = Counter(p for _, parts, _ in l_rows for p, _ in parts)
    assert sorted(occurrences) == MAPPED_PHASES, f"roadmap §5 maps {sorted(occurrences)}"
    for phase, n in occurrences.items():
        notes = [note for _, parts, _ in l_rows for p, note in parts if p == phase]
        assert n == 1 or (all(notes) and len(set(notes)) == n), f"{phase} split without parts"
    for i, (name, parts, cited) in enumerate(l_rows):
        here = {p for p, _ in parts}
        staged = {p for _, ps, _ in l_rows[:i] for p, _ in ps}
        allowed = here | (staged & cited if name == "L-R" else staged)
        for phase in here:
            for need in prereq.get(phase, set()):
                assert need in allowed, f"{name}: {phase} needs {need}"
    phases_of = {name: {p for p, _ in parts} for name, parts, _ in l_rows}
    for s in classed:
        if s["l_stage"] in phases_of:
            assert s["phase"] in phases_of[s["l_stage"]], (
                f"{s['requirement_id']}: phase {s['phase']} is not in {s['l_stage']}"
            )

    # 3e. Candidate.7 governance. S35-GOV-015: an approval binds to exact content, never a label;
    #     S35-GOV-008: superseded candidates are kept with hashes and reports; S35-GOV-017: one
    #     entry point and one specification base, every line by full SHA and listed in §0.6.5;
    #     S35-GOV-016: every Owner decision row keeps a default; S35-GOV-018: the directive's
    #     exclusions, the frozen G0 and Discovery protocols and the candidate.5 statuses.
    assert data.get("candidate_stage") in CANDIDATE_STAGES, "candidate stage"
    binding = data["activation_binding"]
    assert binding["approval"] == data["owner_approval"] == "PENDING", "binding approval"
    assert binding["labels_suffice"] is False, "a label never identifies an approval"
    assert binding["required_fields"] == BINDING_FIELDS, "binding fields"
    if data["activation_status"] == "NOT_ACTIVE":
        for key in ("approved_version", "approved_commit", "approved_bundle_root"):
            assert binding[key] is None, f"binding {key} set while NOT_ACTIVE"
    for key in ("base_commit", "approved_commit"):
        if binding[key] is not None:
            assert SHA40.fullmatch(str(binding[key])), f"binding {key} is not a full SHA"
    bound_refs = [*data["documents"], REGISTRY, CHECKER, SEMANTIC_REFERENCE]
    bound = binding["normative_references"]
    assert sorted(bound) == sorted(bound_refs) and len(set(bound)) == len(bound), (
        "normative references"
    )
    superseded = data["superseded_candidates"]
    assert superseded, "superseded candidates are kept (S35-GOV-008)"
    for prior in superseded:
        assert prior["status"] in ("SUPERSEDED", "REJECTED"), f"{prior['version']}: status"
        digests = prior["content_sha256"]
        assert digests and all(SHA256.fullmatch(str(v)) for v in digests.values()), prior["version"]
        assert prior["reports"], f"{prior['version']}: review reports"
        for report in prior["reports"]:
            assert SHA256.fullmatch(str(report["sha256"])), f"{prior['version']}: report hash"
    line_roles = data["lines"]
    entry = line_roles["entry_point"]
    assert entry["path"] == ACTIVE_SPEC and entry["commit"] == BASE_REVISION, "entry point"
    assert len(line_roles["specification"]) == 1, "exactly one specification base"
    has_map = "### 0.6.5 " in spec
    line_map = spec.split("### 0.6.5 ", 1)[1].split("\n### ", 1)[0] if has_map else ""
    named = [
        entry,
        *line_roles["specification"],
        *line_roles["implementation"],
        *line_roles["stale"],
    ]
    for line in named:
        assert SHA40.fullmatch(str(line["commit"])), f"{line['branch']}: not a full SHA"
        row = f"| `{line['branch']}` | `{line['commit']}` |"
        assert row in line_map, f"§0.6.5 lacks {line['branch']}"
    for line in line_roles["stale"]:
        assert str(line.get("reason", "")).strip(), f"{line['branch']}: stale without reason"
    directive = data["owner_directions"]["OWNER-DIRECTIVE-20261213"]
    assert set(NOT_AUTHORIZED) <= set(directive["does_not_authorize"]), "directive exclusions"
    for decision in data["owner_decisions"]:
        row = next(
            (x for x in texts[DECISIONS].splitlines() if x.startswith(f"| {decision} |")), ""
        )
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        assert len(cells) == 5 and cells[2] not in ("", "—", "-"), f"{decision}: no default"
    for path, digest in FROZEN_PROTOCOLS.items():
        masked = texts[path].replace(VERSION, "@VERSION@").encode("utf-8")
        assert hashlib.sha256(masked).hexdigest() == digest, f"frozen protocol changed: {path}"
    base_rows = [s for s in statements if "amendment_class" not in s]
    base_status = dict(sorted(Counter(s["status"] for s in base_rows).items()))
    assert base_status == BASE_STATUS, "candidate.5 statuses changed"

    # 3f. Candidate.8. S35-SEC-016/017: no signer set below the governance threshold authorises
    #     an authority transition (checked over every subset of one Owner key, n governance keys
    #     and one suspension credential); S35-SEC-020: the rollback anchor is external;
    #     S35-SEC-024: every scenario, control, matrix row and invariant is tabled in Appendix E;
    #     no candidate.5 or candidate.7 statement changes except as a recorded revision that is
    #     not a weakening; candidate.7 is kept as failed and superseded; every review finding is
    #     mapped in the change register §11.3 (LIB-FINAL F-7); Appendix V shows SUSPECT (F-4).
    model = data["authority_model"]
    assert model == AUTHORITY_MODEL, "authority model changed"
    config = model["reference_configuration"]
    k, n = config["threshold"], config["governance_keys"]
    assert k >= 2 and n >= k + 1, "governance threshold properties P1 and P2"
    classes = model["classes"]
    credentials = ["routine_owner", *["governance"] * n, "recovery"]
    for mask in range(1, 2 ** len(credentials)):
        signers = [c for i, c in enumerate(credentials) if mask >> i & 1]
        counted = sum(bool(classes[c]["counts_towards_threshold"]) for c in signers)
        assert (counted >= k) == (signers.count("governance") >= k), f"signer set {signers}"
    for name, rules in classes.items():
        if name != "governance":
            assert not rules["authorizes_transitions"], f"{name} authorises transitions"
    assert "authority_transition" not in classes["recovery"]["signs"], (
        "recovery credential recovers"
    )
    assert model["revoked_key_reinstatement"] == "never", "revoked key reinstated"
    assert data["rollback_protection"] == ROLLBACK_PROTECTION, "rollback protection changed"
    assert data["authority_scenarios"] == AUTHORITY_SCENARIOS, "authority scenario list changed"
    widths = {"scenarios": 6, "positive_controls": 6, "matrix": 5, "invariants": 2}
    for group, width in widths.items():
        for ident in AUTHORITY_SCENARIOS[group]:
            found = table_rows(texts[GOVERNANCE], ident)
            cells = [c.strip() for c in found[0].strip().strip("|").split("|")] if found else []
            assert len(found) == 1 and len(cells) == width and all(cells), f"Appendix E: {ident}"
            if width == 6:
                assert REQ.search(cells[-1]), f"Appendix E: {ident} names no statement"

    def fingerprint(s: dict) -> str:
        record = json.dumps([s["level"], s["text"], s["acceptance"]], ensure_ascii=False)
        return hashlib.sha256(record.encode("utf-8")).hexdigest()

    baseline, revisions = data["regression_baseline"], data["candidate8_revisions"]
    base_ids = {s["requirement_id"] for s in statements if "amendment_class" not in s}
    assert set(baseline["base"]) == base_ids, "candidate.5 baseline incomplete"
    c7_digests = baseline["candidate7"]["statements"]
    revised_table = texts[CHANGES].split("### 11.1 ", 1)[-1].split("### 11.2 ", 1)[0]
    for req, rev in revisions.items():
        current = fingerprint(by_id[req])
        assert rev["direction"] in REVISION_DIRECTIONS, f"{req}: direction {rev['direction']!r}"
        assert rev["owner_authorization"] is None, f"{req}: no Owner authorisation exists"
        assert str(rev["retained"]).strip() and str(rev["finding"]).strip(), f"{req}: rationale"
        assert rev["candidate7_sha256"] == c7_digests[req] != current, f"{req}: not a revision"
        revised_again = req in data.get("candidate9_revisions", {})
        assert rev["candidate8_sha256"] == current or revised_again, (
            f"{req}: changed after its recorded revision"
        )
        if rev["direction"] == "restored_to_base":
            assert current == baseline["base"][req], f"{req}: not restored to base"
        assert table_rows(revised_table, req), f"{req}: revision not in the change register §11.1"
    for req, expected in baseline["base"].items():
        assert fingerprint(by_id[req]) == expected, f"candidate.5 statement changed: {req}"
    for req, expected in c7_digests.items():
        assert req in by_id, f"candidate.7 statement removed: {req}"
        assert fingerprint(by_id[req]) == expected or req in revisions, f"silent change: {req}"
    failed = [p for p in superseded if p["version"] == SUPERSEDED_C7]
    assert len(failed) == 1, "candidate.7 is kept as superseded"
    assert failed[0]["review_result"] == "FAILED" and failed[0]["score"] == "90.0", "candidate.7"
    assert failed[0]["superseded_by"] == SUPERSEDED_C8, "candidate.7 superseded by candidate.8"
    c7_hashes = failed[0]["content_sha256"]
    assert baseline["candidate7"]["patch_sha256"] == c7_hashes["patch"], "candidate.7 patch"
    assert {"patch", "bundle_root", "manifest"} <= set(c7_hashes), "candidate.7 hashes"
    table = texts[CHANGES].split("### 11.3 ", 1)[1] if "### 11.3 " in texts[CHANGES] else ""
    per_source, seen = Counter(), set()
    for line in table.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 8 or cells[0] not in REVIEW_FINDINGS:
            continue
        per_source[cells[0]] += 1
        seen.add((cells[0], cells[1]))
        listed = [] if cells[4] == "—" else [x.strip() for x in cells[4].split(",")]
        assert set(listed) <= set(by_id), f"finding {cells[1]}: unregistered statement"
        for req in listed:
            assert f"T-{req}" in cells[6], f"finding {cells[1]}: no planned test for {req}"
        assert (listed or cells[6] != "—") and cells[7], f"finding {cells[1]}: no acceptance"
    assert dict(per_source) == REVIEW_FINDINGS == data["review_findings"], "finding table counts"
    assert len(seen) == sum(REVIEW_FINDINGS.values()), "duplicate finding rows"
    for marker in SUSPECT_MARKERS:
        assert marker in texts[APPENDIX_V], f"Appendix V lacks {marker}"
    issue_28 = table_rows(texts[ISSUES], "S35-ISSUE-28")
    assert issue_28 and issue_28[0].endswith("| RESOLVED (candidate.8) |"), "S35-ISSUE-28"

    # 3g. Candidate.9. S35-SEC-028/029: emergency authority of a single credential is bounded in
    #     time and count and can be removed at once by the threshold, never the reverse;
    #     S35-SEC-025/026: possession is never identity, and every signing custodian verifies
    #     identity out of band with the full fingerprint; S35-SEC-030: no start-up grace; every
    #     candidate.8 statement is kept, and changes only as a recorded candidate.9 revision whose
    #     direction is strengthened, clarified or (for the five listed statements only)
    #     bounded_by_directive with what it relaxes, compensating controls and the directive hash;
    #     candidate.8 is kept as failed and superseded.
    model = data["authority_model"]
    susp = model.get("emergency_suspension") or {}
    assert 0 < int(susp.get("single_holder_max_hours", 0)) <= 72, "suspension has no hard maximum"
    assert susp.get("renewable_by_single_credential") is False, "a single credential renews"
    assert susp.get("stacking") is False, "suspensions by several credentials stack"
    assert susp.get("per_credential_max_in_window") == 1, "suspension rate limit"
    assert int(susp.get("per_credential_window_days", 0)) >= 30, "suspension rate window"
    assert susp.get("threshold_lifting_notice_hours") == 0, "threshold lifting is delayed"
    assert susp.get("holds_replacement_of_suspended_key") is False, "suspension blocks recovery"
    assert susp.get("affects_governance_keys") is False, "suspension reaches governance keys"
    assert susp.get("audit_access_blocked") is False, "audit access blocked"
    assert susp.get("after_expiry") == "dual_control_until_threshold_closes_investigation", (
        "expiry does not keep consequential operations fail-closed"
    )
    holds = model.get("holds") or {}
    assert holds.get("per_credential_per_transition") == 1, "holds per credential unbounded"
    assert holds.get("bound_to") == "pending_transition_sha256", "hold not bound to a transition"
    assert holds.get("narrowing_actions_holdable") is False, "narrowing actions holdable"
    assert holds.get("counted_from_suspended_or_revoked_credential") == (
        "only_owner_key_suspended_by_single_holder_or_itself"
    ), "void hold counts"
    assert holds.get("subject_hold_is_contest") is True, "subject hold is not a contest"
    narrowing = model.get("threshold_narrowing") or {}
    assert narrowing.get("immediate") is True and narrowing.get("holdable") is False, (
        "threshold narrowing can be delayed"
    )
    assert narrowing.get("voids_pending_actions_of_suspended_credential") is True, "void actions"
    assert model.get("separated_facts") == SEPARATED_FACTS, "possession and identity merged"
    assert model.get("proof_of_possession_establishes_identity") is False, "possession is identity"
    assert model.get("compromised_key_continuity_counts") is False, "compromised continuity"
    ident = model.get("identity_verification") or {}
    assert ident.get("per_signing_custodian") is True, "identity verification not per custodian"
    assert ident.get("channel") == "registered_out_of_band", "identity verified in band"
    assert ident.get("payload_or_deployment_contacts_accepted") is False, "payload contact used"
    assert ident.get("short_code_is_verification") is False, "short code accepted as verification"
    assert ident.get("fingerprint_compared") == "full_sha256", "partial fingerprint comparison"
    assert model.get("unplanned_succession_requires") == "appointing_authority_attestation", (
        "unplanned succession without an independent appointment"
    )
    assert model.get("pending_transitions_per_subject") == 1, "concurrent transitions per subject"
    assert model.get("commit_reverifies_threshold") is True, "threshold not re-verified at commit"
    report = model.get("third_party_compromise_report") or {}
    assert report.get("governance_key") == "audit_only", "third-party report suspends governance"
    assert report.get("owner_key") == "provisional_quarantine_until_threshold", "report bound"
    roll = data["rollback_protection"]
    assert roll.get("startup_requires_confirmed_read") is True, "start-up without a log read"
    assert roll.get("startup_grace_minutes") == 0, "start-up grace restored"
    assert roll.get("invalid_objects") == "ignored_and_alerted", "invalid log objects accepted"
    assert roll.get("first_valid_object_wins") is True, "log pre-emption possible"
    revisions9 = data.get("candidate9_revisions") or {}
    c8_baseline = baseline.get("candidate8") or {}
    c8_digests = c8_baseline.get("statements") or {}
    assert len(c8_digests) == 225, "candidate.8 baseline incomplete"
    table_12 = texts[CHANGES].split("### 12.1 ", 1)[-1].split("### 12.2 ", 1)[0]
    bounded = sorted(
        r for r, v in revisions9.items() if v.get("direction") == "bounded_by_directive"
    )
    assert bounded == sorted(BOUNDED_BY_DIRECTIVE), "bounded_by_directive set changed"
    for req, rev in revisions9.items():
        assert req in by_id and req in c8_digests, f"{req}: not a candidate.8 statement"
        current = fingerprint(by_id[req])
        assert rev.get("direction") in REVISION_DIRECTIONS_C9, f"{req}: direction"
        assert rev.get("owner_authorization") is None, f"{req}: no Owner authorisation exists"
        assert str(rev.get("retained", "")).strip(), f"{req}: retained"
        assert str(rev.get("finding", "")).strip(), f"{req}: finding"
        assert rev.get("candidate8_sha256") == c8_digests[req] != current, f"{req}: not a revision"
        revised_again = req in (data.get("candidate10_revisions") or {})
        assert rev.get("candidate9_sha256") == current or revised_again, (
            f"{req}: changed after its revision"
        )
        if rev["direction"] == "bounded_by_directive":
            assert rev.get("directive_sha256") == DIRECTIVE_C9_SHA256, f"{req}: directive hash"
            assert str(rev.get("relaxes", "")).strip(), f"{req}: relaxation not named"
            assert str(rev.get("compensating", "")).strip(), f"{req}: no compensating controls"
            assert rev.get("owner_acknowledgement_required") is True, f"{req}: acknowledgement"
        row = table_rows(table_12, req)
        assert row and rev["direction"] in row[0], f"{req}: not in the change register §12.1"
    for req, expected in c8_digests.items():
        assert req in by_id, f"candidate.8 statement removed: {req}"
        assert fingerprint(by_id[req]) == expected or req in revisions9, f"silent change: {req}"
    failed8 = [p for p in superseded if p["version"] == SUPERSEDED_C8]
    assert len(failed8) == 1, "candidate.8 is kept as superseded"
    assert failed8[0]["review_result"] == "FAILED" and failed8[0]["score"] == "90.5", "candidate.8"
    assert failed8[0]["superseded_by"] == SUPERSEDED_C9, "candidate.8 superseded by candidate.9"
    c8_hashes = failed8[0]["content_sha256"]
    assert c8_baseline.get("patch_sha256") == c8_hashes["patch"], "candidate.8 patch"
    assert {"patch", "bundle_root", "manifest", "registry"} <= set(c8_hashes), "candidate.8 hashes"
    assert data["counts"].get("candidate9_statements") == len(CANDIDATE9_STATEMENTS), "c9 count"
    for req in CANDIDATE9_STATEMENTS:
        s = by_id.get(req) or {}
        assert s.get("status") == "proposed" and s.get("tests") == [], f"{req}: proposed only"
        assert s.get("amendment_class") == "deferred-requirement", f"{req}: class"
        assert s.get("l_stage") == "L4", f"{req}: L stage"
    for path, markers in C9_MARKERS.items():
        for marker in markers:
            assert marker in texts[path], f"{path} lacks {marker}"
    for job, width in (("W9", 6), ("W10", 6), ("governance custodian", 5)):
        found = table_rows(texts[APPENDIX_V], job)
        cells = [c.strip() for c in found[0].strip().strip("|").split("|")] if found else []
        assert len(cells) == width and all(cells), f"Appendix V: {job}"
    od21 = table_rows(texts[DECISIONS], "OD-21")
    od21_cells = [c.strip() for c in od21[0].strip().strip("|").split("|")] if od21 else []
    assert len(od21_cells) == 5 and od21_cells[2].startswith(
        "every L stage ends at an Owner gate"
    ), "OD-21 default contradicts S35-COM-002"
    od29 = table_rows(texts[DECISIONS], "OD-29")
    assert od29 and "uses only the one-sentence positioning of Appendix V §V1.1" in od29[0], "OD-29"
    assert table_rows(texts[ISSUES], "S35-ISSUE-41"), "S35-ISSUE-41"
    glossary = texts[GLOSSARY]
    assert "| governance key | 根治理金鑰 | only one of the k of n offline keys" in glossary, (
        "glossary"
    )
    assert "M-of-N recovery custodians" not in glossary, "glossary keeps the candidate.7 model"

    # 3h. Candidate.10. S35-SEC-033: a planned succession needs the outgoing Owner's consent
    #     verified through the registered channel, and a suspension, report, investigation or
    #     contest of the outgoing key voids it; S35-SEC-034: the second authoriser of dual control
    #     qualifies only with a key not enrolled by the Owner key during or shortly before the
    #     investigation, and irreversible actions are consequential; S35-SEC-035: one hold rule,
    #     and the superseded hold sentences appear nowhere; S35-SEC-036: suspension bounds hold in
    #     every state and across credentials; every candidate.9 statement is kept and changes only
    #     as a recorded candidate.10 revision; candidate.9 is kept as failed and superseded.
    consent = model.get("planned_succession_consent") or {}
    assert consent.get("outgoing_key_signature_sufficient") is False, "key signature is consent"
    assert consent.get("evidence") == "outgoing_owner_registered_channel_readback", "consent"
    assert consent.get("per_signing_custodian") is True, "consent verified by one custodian"
    assert consent.get("void_when_outgoing_key") == VOID_CONSENT_WHEN, "consent survives"
    assert consent.get("on_void") == "unplanned_with_attestation_or_lapse", "void consent continues"
    assert consent.get("allowed_from") == ["NORMAL"], "planned succession from a suspended state"
    assert susp.get("voids_planned_succession_consent") is True, "suspension keeps consent"
    assert susp.get("bounded_in_every_state") is True, "suspension unbounded in some state"
    assert susp.get("single_holder_reaches_no_recovery") is False, "single holder freezes"
    assert susp.get("investigation_cap") == "hours_from_first_suspension_of_investigation", (
        "suspensions by several credentials chain"
    )
    assert susp.get("later_single_holder_suspension_in_investigation") == "evidence_only", "chain"
    assert holds.get("void_hold_sources") == VOID_HOLD_SOURCES, "void hold sources"
    assert holds.get("owner_session_contest") is True, "Owner session contest dropped"
    assert holds.get("counting_contests_per_transition") == 1, "contests unbounded"
    assert holds.get("single_rule") == "S35-SEC-035", "hold rule not single"
    assert ident.get("identity_record_source") == "custodian_offline_checkpoint_hash", (
        "identity record not checked against the custodian's checkpoint"
    )
    assert ident.get("channels_outside_deployment_admin_domain") is True, "channel in admin domain"
    second = model.get("containment_second_authoriser") or {}
    assert second.get("not_owner") is True, "second authoriser may be the Owner"
    assert int(second.get("owner_enrolled_min_age_days", 0)) >= 30, "puppet authoriser age"
    assert second.get("owner_enrolled_after_investigation_qualifies") is False, "puppet qualifies"
    assert second.get("age_measured_before") == ["investigation_opened", "earliest_named_exposure"]
    assert second.get("irreversible_non_narrowing_actions_consequential") is True, "irreversible"
    recipients = model.get("owner_enrolment_notice_recipients") or []
    assert "suspension_credential_holders" in recipients and "custodians" in recipients, "notice"
    target = int(model.get("owner_enrolment_response_target_hours", 99))
    assert target < int(model.get("owner_enrolment_notice_hours", 0)), "response after window"
    statement_texts = [flat(s["text"] + " " + s["acceptance"]) for s in statements]
    for phrase in HOLD_CONTRADICTIONS:
        for path in (MASTER, GOVERNANCE, APPENDIX_V, GLOSSARY):
            assert phrase not in flat(texts[path]), f"{path}: superseded hold rule: {phrase}"
        assert not any(phrase in x for x in statement_texts), "registry: superseded hold rule"

    def cells_of(path: str, ident: str) -> list:
        found = table_rows(texts[path], ident)
        return [c.strip() for c in found[0].strip().strip("|").split("|")] if found else []

    tm11, tm14, tm33 = (cells_of(GOVERNANCE, x) for x in ("TM-11", "TM-14", "TM-33"))
    assert tm11[:2] == ["TM-11", "NORMAL"], "planned succession from a suspended state"
    assert "outgoing Owner's registered channel" in tm11[3], "TM-11 consent"
    assert tm14[3] == "Owner key" and "any one authorised holder" not in tm14[3], "TM-14"
    assert "never SUSPENDED_NO_RECOVERY" in tm33[4], "TM-33"
    tm23, tm30 = cells_of(GOVERNANCE, "TM-23"), cells_of(GOVERNANCE, "TM-30")
    assert "Owner key: OWNER_SUSPENDED (threshold-confirmed" in tm23[4], "TM-23 sub-state"
    assert "TM-34" in tm30[1], "TM-30 downgrades a threshold suspension"
    inv11 = cells_of(GOVERNANCE, "INV-11")
    assert "in every state, including GOVERNANCE_DEGRADED" in inv11[1], "INV-11 state scope"
    w9 = cells_of(APPENDIX_V, "W9")
    assert "≤ 12 hours [PROPOSED VALUE] for an Owner-signed enrolment notice" in w9[5], "W9"
    assert "Governance keys and authority status" not in texts[APPENDIX_V], "V4.22 title"
    for path, markers in C10_MARKERS.items():
        for marker in markers:
            assert marker in texts[path], f"{path} lacks {marker}"
    revisions10 = data.get("candidate10_revisions") or {}
    c9_baseline = baseline.get("candidate9") or {}
    c9_digests = c9_baseline.get("statements") or {}
    assert len(c9_digests) == 234, "candidate.9 baseline incomplete"
    table_13 = texts[CHANGES].split("### 13.1 ", 1)[-1].split("### 13.2 ", 1)[0]
    for direction, expected in (
        ("bounded_by_directive", BOUNDED_BY_DIRECTIVE_C10),
        ("reconciled", RECONCILED_C10),
    ):
        found = sorted(r for r, v in revisions10.items() if v.get("direction") == direction)
        assert found == sorted(expected), f"{direction} set changed"
    for req, rev in revisions10.items():
        assert req in by_id and req in c9_digests, f"{req}: not a candidate.9 statement"
        current = fingerprint(by_id[req])
        assert rev.get("direction") in REVISION_DIRECTIONS_C10, f"{req}: direction"
        assert rev.get("owner_authorization") is None, f"{req}: no Owner authorisation exists"
        assert str(rev.get("retained", "")).strip(), f"{req}: retained"
        assert str(rev.get("finding", "")).strip(), f"{req}: finding"
        assert rev.get("candidate9_sha256") == c9_digests[req] != current, f"{req}: not a revision"
        assert rev.get("candidate10_sha256") == current or req in (
            data.get("candidate11_revisions") or {}
        ), f"{req}: changed after its revision"
        if rev["direction"] in ("bounded_by_directive", "reconciled"):
            assert str(rev.get("relaxes", "")).strip(), f"{req}: relaxation not named"
            assert str(rev.get("compensating", "")).strip(), f"{req}: no compensating controls"
            assert rev.get("owner_acknowledgement_required") is True, f"{req}: acknowledgement"
        if rev["direction"] == "bounded_by_directive":
            assert rev.get("directive_sha256") == DIRECTIVE_C9_SHA256, f"{req}: directive hash"
        if rev["direction"] == "reconciled":
            assert "S35-SEC-035" in (rev.get("aligned_with") or []), f"{req}: alignment"
        row = table_rows(table_13, req)
        assert row and rev["direction"] in row[0], f"{req}: not in the change register §13.1"
    for req, expected in c9_digests.items():
        assert req in by_id, f"candidate.9 statement removed: {req}"
        assert fingerprint(by_id[req]) == expected or req in revisions10, f"silent change: {req}"
    failed9 = [p for p in superseded if p["version"] == SUPERSEDED_C9]
    assert len(failed9) == 1, "candidate.9 is kept as superseded"
    assert failed9[0]["review_result"] == "FAILED" and failed9[0]["score"] == "93.75", "candidate.9"
    assert failed9[0]["superseded_by"] == CANDIDATE10, "candidate.9 superseded by candidate.10"
    c9_hashes = failed9[0]["content_sha256"]
    assert c9_baseline.get("patch_sha256") == c9_hashes["patch"], "candidate.9 patch"
    assert {"patch", "bundle_root", "manifest", "registry"} <= set(c9_hashes), "candidate.9 hashes"
    assert data["counts"].get("candidate10_statements") == len(CANDIDATE10_STATEMENTS), "c10 count"
    for req in CANDIDATE10_STATEMENTS:
        s = by_id.get(req) or {}
        assert s.get("status") == "proposed" and s.get("tests") == [], f"{req}: proposed only"
        assert s.get("amendment_class") == "deferred-requirement", f"{req}: class"
        assert s.get("l_stage") == "L4", f"{req}: L stage"

    # 3i. Candidate.11 (LIB-C10 M-1). S35-SEC-034: the second authoriser's age and exposure
    #     condition holds for keys of every enroller, and the enrolment time is taken only from the
    #     external checkpoint log; INV-19 covers every enroller; AS-37 and the adversary table name
    #     the deployment administrator who pins a review-key enroller; the superseded wording
    #     appears nowhere; every candidate.10 statement is kept and changes only as a recorded
    #     strengthening of the two M-1 statements; candidate.10 is recorded as the active version.
    assert int(second.get("min_age_days", 0)) >= 30, "second-authoriser age not for every enroller"
    assert second.get("applies_to_every_enroller") is True, "an enroller is exempt from the age"
    assert set(ENROLLERS_COVERED) <= set(second.get("enrollers_covered") or []), "enroller exempt"
    assert second.get("enrolled_after_investigation_qualifies") is False, "new key qualifies"
    assert second.get("enrolment_time_source") == "external_authority_checkpoint_log", "dated"
    assert second.get("enrolment_time_from_database_payload_or_configuration") is False, "dated"
    assert second.get("unlogged_enrolment_qualifies") is False, "unlogged key qualifies"
    assert second.get("pinning_new_enroller_makes_key_qualify") is False, "pinned enroller"
    assert second.get("g0_enrolment_rules_changed") is False, "G0 enrolment rule changed"
    inv19 = cells_of(GOVERNANCE, "INV-19")
    assert len(inv19) == 2 and all(p in inv19[1] for p in INV19_PHRASES), "INV-19 weakened"
    as37 = cells_of(GOVERNANCE, "AS-37")
    assert len(as37) == 6 and "`LAB_BRAIN_REVIEW_AUTHORITIES`" in as37[3], "AS-37 attack"
    assert "refused" in as37[4] and "S35-SEC-034" in as37[5], "AS-37 expected result"
    admin = cells_of(GOVERNANCE, "deployment administrator or implementation agent")
    assert len(admin) == 3 and all(p in admin[1] for p in ADMIN_ROW_PHRASES), "adversary table"
    assert "AS-37" in admin[2], "adversary table lacks AS-37"
    for phrase in M1_SUPERSEDED:
        for path in (MASTER, GOVERNANCE, APPENDIX_V, GLOSSARY):
            assert phrase not in flat(texts[path]), f"{path}: superseded second-authoriser rule"
        assert not any(phrase in x for x in statement_texts), "registry: superseded M-1 rule"
    for path, markers in C11_MARKERS.items():
        for marker in markers:
            assert marker in flat(texts[path]), f"{path} lacks {marker}"
    revisions11 = data.get("candidate11_revisions") or {}
    assert sorted(revisions11) == sorted(CANDIDATE11_REVISED), "candidate.11 revises only M-1"
    c10_baseline = baseline.get("candidate10") or {}
    c10_digests = c10_baseline.get("statements") or {}
    assert len(c10_digests) == 239, "candidate.10 baseline incomplete"
    table_14 = texts[CHANGES].split("### 14.1 ", 1)[-1].split("### 14.2 ", 1)[0]
    for req, rev in revisions11.items():
        assert req in by_id and req in c10_digests, f"{req}: not a candidate.10 statement"
        current = fingerprint(by_id[req])
        assert rev.get("direction") in REVISION_DIRECTIONS_C11, f"{req}: direction"
        assert rev.get("owner_authorization") is None, f"{req}: no Owner authorisation exists"
        assert str(rev.get("retained", "")).strip(), f"{req}: retained"
        assert str(rev.get("finding", "")).strip(), f"{req}: finding"
        assert rev.get("candidate10_sha256") == c10_digests[req] != current, f"{req}: no revision"
        assert rev.get("candidate11_sha256") == current, f"{req}: changed after its revision"
        row = table_rows(table_14, req)
        assert row and rev["direction"] in row[0], f"{req}: not in the change register §14.1"
    for req, expected in c10_digests.items():
        assert req in by_id, f"candidate.10 statement removed: {req}"
        assert fingerprint(by_id[req]) == expected or req in revisions11, f"silent change: {req}"
    assert len(by_id) == len(c10_digests), "candidate.11 adds no statement"
    active = data.get("amended_active_version") or {}
    assert active.get("version") == CANDIDATE10 and active.get("status") == "ACTIVE", "active"
    assert active.get("approved_commit") == APPROVED_C10, "approved commit of candidate.10"
    assert SHA40.fullmatch(str(active.get("activation_commit", ""))), "activation commit"
    assert active.get("bound_content_edited") is False, "the approved content is edited"
    active_hashes = active.get("content_sha256") or {}
    assert {"patch", "bundle_root", "manifest", "registry", "master", "checker"} <= set(
        active_hashes
    ), "candidate.10 hashes"
    assert all(SHA256.fullmatch(str(v)) for v in active_hashes.values()), "candidate.10 hash"
    assert c10_baseline.get("patch_sha256") == active_hashes["patch"], "candidate.10 patch"
    assert c10_baseline.get("commit") == APPROVED_C10, "candidate.10 baseline commit"
    assert active.get("score") == "97.25" and active.get("reports"), "candidate.10 review"
    for report in active["reports"]:
        assert SHA256.fullmatch(str(report.get("sha256", ""))), "candidate.10 report hash"

    # 4. Traceability, status and inherited-links rows.
    for s in statements:
        req = s["requirement_id"]
        assert trace_row(s) in texts[TRACE].splitlines(), f"traceability row drifted: {req}"
        rows = table_rows(texts[STATUS_DOC], req)
        assert len(rows) == 1 and rows[0].startswith(f"| {req} | {s['status']} |"), (
            f"implementation-status row drifted: {req}"
        )
        assert inherited_row(s) in texts[COMPAT].splitlines(), f"inherited row drifted: {req}"

    # 5. Every retired D-NNN is mapped, audited and counted.
    rows = {m.group(1): m.groups()[1:] for m in CHANGE_ROW.finditer(texts[CHANGES])}
    assert sorted(rows) == RETIRED, f"change register lacks {sorted(set(RETIRED) - set(rows))}"
    actions = Counter()
    for old, (_key, action, new_text) in rows.items():
        assert action in ACTIONS, f"{old}: action {action!r}"
        actions[action] += 1
        new = [] if new_text.strip() == "—" else [x.strip() for x in new_text.split(",")]
        assert set(new) <= set(by_id), f"{old}: unregistered successor {new}"
        assert set(new) == {s["requirement_id"] for s in statements if old in s["replaces"]}, (
            f"{old}: change register and registry 'replaces' disagree"
        )
        expected_count = {"split": None, "removed": 0}.get(action, 1)
        if expected_count is None:
            assert len(new) >= 2, f"{old}: a split needs two or more successors"
        else:
            assert len(new) == expected_count, f"{old}: {action} needs {expected_count} successor"
        if action == "merged":
            assert len(by_id[new[0]]["replaces"]) >= 2, f"{old}: merge into a single source"
        audit_line = f"Action: **{action}** → {', '.join(new)}"
        assert f"### {old} — `" in texts[AUDIT] and audit_line in texts[AUDIT], f"audit: {old}"
    new_reqs = [s for s in statements if not s["replaces"]]
    new_section = texts[CHANGES].split("## 4.", 1)[1].split("## 5.", 1)[0]
    listed_new = {line.split("|")[1].strip() for line in new_section.splitlines()
                  if line.startswith("| S35-")}  # fmt: skip
    assert listed_new == {s["requirement_id"] for s in new_reqs}, "new-requirement table drifted"
    for action in ACTIONS:
        assert f"| {action} | {actions[action]} |" in texts[CHANGES], f"summary count: {action}"
    totals = (
        f"**{len(RETIRED)} old requirements → {len(statements)} SAI 3.5 requirements.**",
        f"**{len(new_reqs)} requirements are new**",
    )
    for total in totals:
        assert total in texts[CHANGES], f"change-register totals stale: {total}"
    counts = data["counts"]
    assert counts["retired"] == len(RETIRED) and counts["requirements"] == len(statements)
    assert counts["new_requirements"] == len(new_reqs), "registry counts: new"
    assert counts["audit_actions"] == {k: v for k, v in actions.items() if v}, "audit counts"
    assert counts["status"] == dict(Counter(s["status"] for s in statements)), "status counts"

    # 6. Required sections and their load-bearing content.
    capabilities = data["capabilities"]
    assert [c["id"] for c in capabilities] == [f"CAP-{n:02}" for n in range(1, 13)], "12 CAPs"
    for c in capabilities:
        assert c["requirements"] and set(c["requirements"]) <= set(by_id), c["id"]
        assert c["gates"] and set(c["gates"]) <= set(data["gates"]), c["id"]
        row = next(
            (x for x in spec.splitlines() if x.startswith(f"| {c['id']} | {c['name']} |")), ""
        )
        tail = f"| {', '.join(c['requirements'])} | {', '.join(c['gates'])} | no |"
        assert row.endswith(tail), f"capability row missing or drifted: {c['id']}"
    assert "### 2.2 The twelve capabilities" in spec, "capability section"
    by_key = {s["key"]: s for s in statements}
    for key, phrases in REQUIRED_PHRASES.items():
        assert key in by_key, f"required statement missing: {key}"
        text = paragraph(spec, by_key[key]["requirement_id"], by_key[key]["level"])
        for phrase in phrases:
            assert phrase in text, f"{key} lacks {phrase!r}"
    assert "## 4. Acceptance check" in texts[DEPLOYMENT], "no-coding-agent acceptance procedure"
    assert data["production_depends_on_external_coding_agent"] is False, "coding-agent flag"
    assert data["gd_framework"] == GD_FRAMEWORK, "G-D framework flags changed"
    assert data["gd_levels"] == [f"G-D{n}" for n in range(5)], "G-D levels"
    for level in data["gd_levels"]:
        assert f"| {level} |" in texts[ACCEPTANCE], f"acceptance-gd lacks {level}"
    assert data["comparison_arms"] == ARMS, "comparison arms changed"
    for letter, name in ARMS.items():
        assert f"**{letter} — {name}**" in texts[PROTOCOL], f"arm {letter} missing from protocol"
    assert data["metrics"] == METRICS, "metric list changed"
    for metric in METRICS:
        assert f"**{metric}**" in texts[PROTOCOL], f"metric {metric!r} missing from protocol"
    assert data["stop_outcomes"] == ["INSUFFICIENT_VALIDATION", "STOPPED"], "stop outcomes"
    assert data["stop_outcome_is_governance_success"] is True, "stop is governance success"
    assert data["confirmed_only_via"] == "causal_warrant_gate", "CONFIRMED only via the gate"
    assert data["epistemic_stages"] == EPISTEMIC_STAGES, "three epistemic stages"
    assert data["envelope"] == ENVELOPE, "envelope flags changed"
    assert data["licensed_products"] == ["CHARGE", "MODE", "FDTD", "INTERCONNECT"], "products"
    assert data["owner_gates"] == ["money", "licenses", "physical_experiments", "publication"]
    assert data["human_account_roles"] == ["ADMIN", "MEMBER"], "only ADMIN and MEMBER"
    assert data["unresolved_security_decisions"] == ["A3", "A9", "A12"], "A3/A9/A12 open"
    for field, path in STATE_TABLES.items():
        assert data[field], field
        for name in data[field]:
            assert f"| `{name}` |" in texts[path], f"{field}: {name} not tabled in {path}"

    # 6b. Candidate.2 semantics: executable counterexamples, registry flags and their documents.
    assert state["semantic"] == "OK", f"semantic reference failed: {state['semantic']}"
    assert data["distinguishability"] == DISTINGUISHABILITY, "distinguishability flags changed"
    assert data["matched_cost"] == MATCHED_COST, "matched-cost flags changed"
    assert data["epistemic_stage_scope"] == EPISTEMIC_STAGE_SCOPE, "epistemic stage scope changed"
    assert data["termination_dimensions"] == TERMINATION_DIMENSIONS, "termination dimensions"
    assert data["evaluation_outcomes"] == EVALUATION_OUTCOMES, "evaluation outcomes changed"
    assert data["evidence_levels"] == EVIDENCE_LEVELS, "evidence levels changed"
    assert data["credit_requires_evidence_level"] == "SUPPORTED", "credit without evidence"
    assert data["evidence_level_source"] == "evaluator_rederived_from_trace", "self-declared"
    assert data["support_inputs_source"] == "evaluator_computed_before_registration", (
        "arm-supplied support inputs"
    )
    assert data["assertion_source"] == "evaluator_rederived_from_trace", "stance self-declared"
    assert data["unsupported_assertion_outcome"] == "UNSUPPORTED_CLAIM", "assertions hidden"
    assert data["unsupported_claims_are_errors"] is True, "unsupported claims not errors"
    for level in EVIDENCE_LEVELS:
        assert f"| `{level}` |" in texts[DISTINGUISH], f"evidence level {level} not tabled"
    for ce in S4_COUNTEREXAMPLES:
        assert f"| {ce} |" in texts[DISTINGUISH], f"Appendix S lacks counterexample {ce}"
    for outcome in EVALUATION_OUTCOMES:
        assert f"| `{outcome}` |" in texts[DISTINGUISH], f"outcome {outcome} not tabled"
    for claim in ("Near-duplicates cannot raise", "non-gameable", "near-duplicate invariant"):
        for path in NORMATIVE_TEXTS:
            assert claim not in texts[path], f"{path}: unsupported guarantee {claim!r}"
    for ce in S1_COUNTEREXAMPLES:
        assert f"| {ce} |" in texts[DISTINGUISH], f"Appendix S lacks counterexample {ce}"
    for ce in S2_COUNTEREXAMPLES:
        assert f"| {ce} |" in texts[PROTOCOL], f"Appendix J lacks counterexample {ce}"
    for value in DISTINGUISHABILITY["verdicts"]:
        assert f"| `{value}` |" in texts[DISTINGUISH], f"verdict {value} not tabled in Appendix S"
    for dimension, values in TERMINATION_DIMENSIONS.items():
        if dimension != "stop_before_experiment":
            row = next((x for x in texts[LIFECYCLE].splitlines()
                        if x.startswith(f"| {dimension.replace('_', ' ')} |")), "")  # fmt: skip
            assert row and all(f"`{v}`" in row for v in values), f"lifecycle lacks {dimension}"
    assert "| MechanismClassPartition |" not in texts[RECORDS], "transitive partition record"
    records = texts[RECORDS].split("## 2. Records", 1)[1].split("## 3.", 1)[0]
    staged = {line.split("|")[1].strip() for line in records.splitlines()
              if line.startswith("| ") and "stage =" in line}  # fmt: skip
    assert staged == {"ExploratoryIdea", "Hypothesis"}, f"stage field outside its scope: {staged}"
    assert "## 9. Authorization ladder" in texts[GOVERNANCE], "authorization ladder missing"
    assert "### 3.6 Adversarial examples" in texts[PROTOCOL], "matched-cost adversarial examples"
    assert "### 3.5 Secondary sensitivity analyses (never primary)" in texts[PROTOCOL]
    for path in NORMATIVE_TEXTS:
        for match in re.finditer(r"equivalence class", flat(texts[path])):
            before = flat(texts[path])[max(0, match.start() - 8) : match.start()]
            assert before.endswith(("not an ", "no ")), f"{path}: equivalence class asserted"
    rows = [
        x for x in texts[CONSISTENCY].splitlines() if REQ.match(x[2:] if x.startswith("| ") else "")
    ]
    assert sorted({REQ.match(x[2:]).group(0) for x in rows}) == sorted(by_id), (
        "semantic consistency report must assess every requirement exactly once"
    )
    assert len(rows) == len(by_id), "semantic consistency report has duplicate rows"

    # 7. Appendices, components, phases, decisions and spec issues.
    for appendix in data["appendices"]:
        path, authority = appendix["path"], appendix["authority"]
        assert authority in ("normative", "informative") and path in data["documents"], path
        name = Path(path).name
        nav = f"| {appendix['id']} | [{name}](sai35/{name}) | {authority} |"
        assert nav in spec, f"navigation row missing or authority drifted: {name}"
        assert re.search(rf"^Authority: {authority}\b", texts[path], re.M), f"authority: {name}"
    for component in data["components"]:
        assert f"| {component} |" in texts[ARCHITECTURE], f"component not specified: {component}"
    for phase in data["roadmap_phases"]:
        assert f"| {phase} |" in texts[ROADMAP], f"roadmap lacks {phase}"
    assert data["decision_statuses"] == dict.fromkeys(data["owner_decisions"], "OPEN"), "OD open"
    for decision in data["owner_decisions"]:
        row = next(
            (x for x in texts[DECISIONS].splitlines() if x.startswith(f"| {decision} |")), ""
        )
        assert row.endswith("| OPEN |"), f"decision {decision} missing or not OPEN"
    for issue in data["open_spec_issues"]:
        assert table_rows(texts[ISSUES], issue), f"spec issue missing: {issue}"

    # 8. CI runs this checker beside the SAI 3.4 checkers; the SAI 3.4 activation checker runs only
    #    through the OD-10 proposal A' wrapper, on the tree without the candidate.
    steps = yaml.safe_load(texts[WORKFLOW])["jobs"]["spec-conformance"]["steps"]
    runs = [str(step.get("run", "")) for step in steps]
    wrapped = (
        f"python {BOUNDARY_WRAPPER} --self-test -- python docs/spec/sai34/check_activation.py "
        "--self-test"
    )
    for command in ("docs/spec/sai34/check_candidate.py --self-test", wrapped,
                    "docs/spec/sai35/check_candidate.py --self-test"):  # fmt: skip
        assert any(command in run for run in runs), f"CI lacks {command}"
    for run in runs:
        if "check_activation.py" in run:
            assert run.strip() == wrapped, f"SAI 3.4 checker run outside the wrapper: {run!r}"

    # 9. candidate-paths.txt lists exactly what the candidate changes (ci.yml excepted).
    listed = [
        line.strip()
        for line in texts[CANDIDATE_PATHS].splitlines()
        if line.strip() and not line.startswith("#")
    ]
    assert listed == sorted(set(listed)), "candidate-paths.txt must be sorted and unique"
    assert set(listed) == state["changed"] - {WORKFLOW}, (
        "candidate-paths.txt differs from the actual changed paths: "
        f"unlisted {sorted(state['changed'] - {WORKFLOW} - set(listed))}, "
        f"listed but unchanged {sorted(set(listed) - state['changed'])}"
    )
    forbidden = ("src/", "migrations/", "tests/", "scripts/", ".github/", "docs/spec/sai34/")
    for path in listed:
        assert path not in PROTECTED and not path.startswith(forbidden), path

    # 10. References resolve: S35 identifiers, planned tests, retired identifiers, local links.
    planned = {s["planned_tests"][0] for s in statements}
    for path, text in texts.items():
        dangling = {m.group(0) for m in REQ.finditer(text)} - set(by_id)
        assert not dangling, f"{path} references unregistered {sorted(dangling)}"
        assert not set(TEST.findall(text)) - planned, f"{path}: unknown planned test"
        bad_old = {f"D-{n}" for n in OLD.findall(text) if not 1 <= int(n) <= len(RETIRED)}
        assert not bad_old, f"{path} references unknown retired identifiers {sorted(bad_old)}"
        for target in re.findall(r"\]\(([^)]+)\)", text):
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            local = ((ROOT / path).parent / unquote(parsed.path)).resolve()
            assert local.is_relative_to(ROOT) and local.is_file(), (path, target)
    assert not re.search(r"\*\*D-\d{3} (?:MUST|SHOULD)\*\*", spec), "retired statement in master"


def _replace(path: str, old: str, new: str) -> Callable[[dict], None]:
    """Replace `old` in a document; whitespace in `old` also matches a line break (wrapped text)."""
    pattern = re.compile(r"\s+".join(re.escape(word) for word in old.split(" ")))

    def mutate(state: dict) -> None:
        damaged, count = pattern.subn(lambda _: new, state["texts"][path])
        assert count, f"self-test anchor missing: {old!r}"
        state["texts"][path] = damaged

    return mutate


def _set(*keys: str, value: object) -> Callable[[dict], None]:
    def mutate(state: dict) -> None:
        target = state["registry"]
        for key in keys[:-1]:
            target = target[key]
        target[keys[-1]] = value

    return mutate


def _row(index: int, **changes: object) -> Callable[[dict], None]:
    return lambda state: state["registry"]["normative_statements"][index].update(changes)


def _first_partial(state: dict) -> dict:
    return next(r for r in state["registry"]["normative_statements"] if r["status"] == "partial")


def _protected(path: str) -> Callable[[dict], None]:
    def mutate(state: dict) -> None:
        state["protected"][path] = state["protected"][path] + b"\n"

    return mutate


def _first_line(path: str, prefix: str, new: str) -> Callable[[dict], None]:
    def mutate(state: dict) -> None:
        lines = state["texts"][path].splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith(prefix))
        lines[index] = new
        state["texts"][path] = "\n".join(lines)

    return mutate


def _both(old: str, new: str) -> Callable[[dict], None]:
    """Change a phrase in the master AND in the registry, so only the required-phrase rule can
    catch it (a one-sided edit is already caught as registry drift)."""

    def mutate(state: dict) -> None:
        _replace(MASTER, old, new)(state)
        hits = 0
        for row in state["registry"]["normative_statements"]:
            for field in ("text", "acceptance"):
                if old in row[field]:
                    row[field] = row[field].replace(old, new)
                    hits += 1
        assert hits, f"self-test anchor missing in registry: {old!r}"

    return mutate


def _blank_cell(path: str, prefix: str, index: int) -> Callable[[dict], None]:
    """Empty one cell of the first table row starting with `prefix`."""

    def mutate(state: dict) -> None:
        lines = state["texts"][path].splitlines()
        row = next(i for i, line in enumerate(lines) if line.startswith(prefix))
        cells = lines[row].split("|")
        cells[index + 1] = " "
        lines[row] = "|".join(cells)
        state["texts"][path] = "\n".join(lines)

    return mutate


def _edit_line(path: str, prefix: str, old: str, new: str) -> Callable[[dict], None]:
    """Replace `old` inside the first line starting with `prefix` only."""

    def mutate(state: dict) -> None:
        lines = state["texts"][path].splitlines()
        row = next(i for i, line in enumerate(lines) if line.startswith(prefix))
        assert old in lines[row], f"self-test anchor missing: {old!r}"
        lines[row] = lines[row].replace(old, new)
        state["texts"][path] = "\n".join(lines)

    return mutate


MUTATIONS: dict[str, Callable[[dict], None]] = {
    # registry state
    "registry_active": _set("activation_status", value="ACTIVE"),
    "readiness": _set("ready_for_real_research", value=True),
    "integrated": _set("integrated", value=True),
    "g0_passed": _set("g0_status", value="PASSED"),
    "g0_g9_implies_discovery": _set(
        "gd_framework", "g0_g9_completion_implies_discovery", value=True
    ),
    "synthetic_is_real": _set(
        "gd_framework", "synthetic_success_is_real_discovery_validation", value=True
    ),
    "level_evaluated": _set("gd_framework", "evaluated_levels", value=["G-D1"]),
    "arm_removed": lambda s: s["registry"]["comparison_arms"].pop("A"),
    "metric_removed": lambda s: s["registry"]["metrics"].remove("independent reproducibility"),
    "envelope_authorizes_conclusions": _set("envelope", "authorizes_conclusions", value=True),
    "coding_agent_dependency": _set("production_depends_on_external_coding_agent", value=True),
    "decision_closed": _set("decision_statuses", "OD-10", value="CLOSED"),
    "stage_removed": lambda s: s["registry"]["epistemic_stages"].pop(),
    "capability_removed": lambda s: s["registry"]["capabilities"].pop(),
    # statements and registry rows
    "duplicate_id": _row(1, requirement_id="S35-GOV-001"),
    "missing_yaml_statement": lambda s: s["registry"]["normative_statements"].pop(),
    "runtime_test_claim": _row(0, tests=["T-S35-GOV-001"]),
    "bad_status": _row(3, status="done"),
    "partial_without_evidence": lambda s: _first_partial(s).update({"evidence": []}),
    "unknown_component": _row(4, owner_component="Oracle"),
    "unknown_phase": _row(4, phase="P35-11"),
    "unknown_gate": _row(4, gates=["G10"]),
    "unknown_asm": _row(0, inherited={"sai34": ["ASM-099"], "sai33": []}),
    "unknown_sai33": _row(0, inherited={"sai34": [], "sai33": ["XYZ-001"]}),
    "unknown_retired": _row(0, replaces=["D-047"]),
    "text_drift": _row(2, text="LIB is a chatbot."),
    "acceptance_drift": _row(2, acceptance="none."),
    "section_mismatch": _row(6, section="3.9"),
    "trace_drift": _row(7, phase="P35-9"),
    "status_drift": _row(7, status="blocked"),
    "evidence_missing": lambda s: s["evidence"].update({_first_partial(s)["evidence"][0]: False}),
    "s35_in_code": lambda s: s["code_mentions"].append("src/lab_brain/discovery/x.py"),
    # master text
    "extra_md_statement": _replace(
        MASTER,
        "## 4. What would falsify",
        "<!-- statement: extra.req -->\n**S35-CMP-010 MUST** — extra.\n\n## 4. What would falsify",
    ),
    "retired_statement_in_master": _replace(
        MASTER, "## 5. Activation boundary", "**D-001 MUST** — old.\n\n## 5. Activation boundary"
    ),
    "unknown_retired_reference": _replace(ROADMAP, "## 2. Phases", "## 2. Phases\n\nSee D-099."),
    "dangling_reference": _replace(ROADMAP, "## 2. Phases", "## 2. Phases\n\nSee S35-GOV-099."),
    "dangling_test": _replace(ROADMAP, "## 2. Phases", "## 2. Phases\n\nSee T-S35-GOV-099."),
    "status_line_active": _replace(MASTER, "**CANDIDATE — NOT ACTIVE.** Not integrated", "ACTIVE"),
    "readiness_text": _replace(
        MASTER, "`READY_FOR_REAL_RESEARCH = false`", "`READY_FOR_REAL_RESEARCH = true`"
    ),
    "g0_passed_text": _replace(DECISIONS, "## 2. Risks", "G0 PASSED\n\n## 2. Risks"),
    "capability_row_removed": _first_line(MASTER, "| CAP-07 |", "| CAP-07 | gone |"),
    "coding_agent_text_removed": _replace(MASTER, "Codex, Claude Code or any other", "some"),
    "gd_text_removed": _replace(MASTER, "never implies successful autonomous discovery", "implies"),
    "arm_text_removed": _replace(MASTER, "(A) single frontier LLM", "(A) a baseline"),
    "metric_text_removed": _replace(MASTER, "discriminating-experiment efficiency", "speed"),
    "stop_text_removed": _replace(MASTER, "success of governance", "failure"),
    "cwg_text_removed": _replace(MASTER, "exclusive confirmation authority", "an authority"),
    "stage_text_removed": _replace(MASTER, "Discovery may propose but never confirm", "anything"),
    "envelope_text_removed": _replace(
        MASTER, "without a per-registration human action", "with a human action"
    ),
    "envelope_limits_removed": _replace(
        MASTER, "never weakens the independent authorization", "may weaken the authorization"
    ),
    "acceptance_procedure_removed": _replace(DEPLOYMENT, "## 4. Acceptance check", "## 4. Notes"),
    "active_spec_values": _replace(
        ACTIVE_SPEC, "architecture_version: 3.4.0-phased.1", "architecture_version: 3.5.0"
    ),
    # protected files
    "protected_sai33": _protected("docs/spec/SAI_3.3.md"),
    "protected_sai34_activation": _protected("docs/spec/sai34/activation.yaml"),
    "protected_sai34_checker": _protected("docs/spec/sai34/check_activation.py"),
    "protected_active_spec": _protected(ACTIVE_SPEC),
    "protected_milestones": _protected("docs/milestones.yaml"),
    # appendices and tables
    "trace_row_removed": _first_line(TRACE, "| S35-SEL-001 |", "| S35-SEL-001 | gone |"),
    "inherited_row_removed": _first_line(COMPAT, "| S35-SEL-001 |", "| S35-SEL-001 | gone |"),
    "status_row_removed": _first_line(STATUS_DOC, "| S35-SEL-001 |", "| S35-SEL-001 | x | y | z |"),
    "change_row_removed": _first_line(CHANGES, "| D-017 |", "| removed |"),
    "change_action_wrong": lambda s: _replace(
        CHANGES,
        next(x for x in s["texts"][CHANGES].splitlines() if x.startswith("| D-007 |")),
        next(x for x in s["texts"][CHANGES].splitlines() if x.startswith("| D-007 |")).replace(
            "| kept |", "| removed |"
        ),
    )(s),
    "audit_section_removed": _replace(AUDIT, "### D-033 — ", "### X-033 — "),
    "summary_count_wrong": _first_line(CHANGES, "| kept |", "| kept | 99 | wrong |"),
    "appendix_authority_mismatch": _replace(
        LIFECYCLE, "Authority: normative.", "Authority: informative."
    ),
    "component_row_removed": _replace(ARCHITECTURE, "| CausalWarrantGate |", "| Gate |"),
    "phase_row_removed": _replace(ROADMAP, "| P35-6 |", "| P35-six |"),
    "decision_text_closed": _replace(
        DECISIONS,
        "off the integration line, on its own branch | OPEN |",
        "off the integration line, on its own branch | CLOSED |",
    ),
    "issue_row_removed": _first_line(ISSUES, "| S35-ISSUE-06 |", "| removed |"),
    "claim_state_row_removed": _replace(RECORDS, "| `INCONCLUSIVE` |", "| INCONCLUSIVE |"),
    "campaign_state_row_removed": _replace(LIFECYCLE, "| `REPORTING` |", "| REPORTING |"),
    "autonomy_row_removed": _replace(GOVERNANCE, "| `AL4` |", "| AL4 |"),
    "novelty_row_removed": _replace(PROVENANCE, "| `MODEL_CORRECTION` |", "| MODEL_CORRECTION |"),
    "protocol_arm_removed": _replace(PROTOCOL, "**A — single frontier LLM**", "**A**"),
    # CI, candidate paths, links
    "ci_step_removed": _replace(
        WORKFLOW, "python docs/spec/sai35/check_candidate.py --self-test", "true"
    ),
    "bare_sai34_checker_in_ci": _replace(
        WORKFLOW,
        "python docs/spec/sai35/check_sai34_boundary_without_candidate.py --self-test\n"
        "          -- python docs/spec/sai34/check_activation.py --self-test",
        "python docs/spec/sai34/check_activation.py --self-test",
    ),
    "candidate_path_unlisted": lambda s: s["changed"].add("docs/spec/sai35/extra.md"),
    "candidate_path_runtime": lambda s: s["texts"].update(
        {CANDIDATE_PATHS: s["texts"][CANDIDATE_PATHS] + "src/lab_brain/x.py\n"}
    ),
    "broken_link": _replace(ROADMAP, "## 3. Dependency picture", "[x](missing.md)\n\n## 3."),
    # candidate.2 semantics
    "semantic_reference_failed": lambda s: s.update({"semantic": "AssertionError"}),
    "transitive_merge_allowed": _set("distinguishability", "transitive_merge_allowed", value=True),
    "relation_transitive": _set("distinguishability", "relation_is_transitive", value=True),
    "unresolved_in_headline": _set(
        "distinguishability", "unresolved_counts_in_headline", value=True
    ),
    "post_hoc_matching_primary": _set("matched_cost", "min_final_cost_rule", value="primary"),
    "straddle_allowed": _set("matched_cost", "straddling_attempt_supplies_checkpoint", value=True),
    "stage_scope_universal": _set("epistemic_stage_scope", value=["every_record"]),
    "stop_counted_complete": _set(
        "termination_dimensions", "stop_before_experiment", value=["VALID", "COMPLETED", "NONE"]
    ),
    "mech_text_transitive": _both(
        "Pairwise indistinguishability is not an equivalence relation", "Classes are formed"
    ),
    "mech_counterexample_removed": _both("diversity 2 (neither 1 nor 3)", "diversity 1"),
    "matching_post_hoc_text": _both(
        "frozen before any arm runs and independent of outcomes", "chosen after the runs"
    ),
    "straddle_text_removed": _both(
        "straddles a checkpoint supplies nothing to it", "straddles a checkpoint counts"
    ),
    "stage_scope_text_removed": _both(
        "Hypotheses and scientific claims, and only they", "Every scientific object"
    ),
    "adequacy_text_removed": _both("a larger budget never relaxes the criterion", "ok"),
    "stop_called_complete": _both("valid operational termination but not a", "a"),
    "envelope_replaces_signature": _both(
        "never replaces an individual signed authorization", "replaces any authorization"
    ),
    "equivalence_class_asserted": _replace(
        ACCEPTANCE, "there is no equivalence class", "there is an equivalence class"
    ),
    "s1_counterexample_row_removed": _first_line(DISTINGUISH, "| S1-CE-1 |", "| removed |"),
    "s2_counterexample_row_removed": _first_line(PROTOCOL, "| S2-CE-2 |", "| removed |"),
    "partition_record_back": _replace(
        RECORDS, "| DistinguishabilityGraph |", "| MechanismClassPartition |"
    ),
    "stage_on_problem": _replace(
        RECORDS, "covering_envelope_id? |", "covering_envelope_id?; stage = 1 |"
    ),
    "ladder_removed": _replace(GOVERNANCE, "## 9. Authorization ladder", "## 9. Notes"),
    "termination_row_removed": _first_line(LIFECYCLE, "| experimental completion |", "| x |"),
    "consistency_row_removed": _first_line(CONSISTENCY, "| S35-CMP-002 |", "| removed |"),
    # candidate.3
    "near_duplicate_invariance_claimed": _set(
        "distinguishability", "near_duplicate_invariant", value=True
    ),
    "diversity_primary": _set("distinguishability", "diversity_role", value="primary"),
    "checkpoints_on_reservation": _set(
        "matched_cost", "checkpoint_accounting", value="charged_at_reservation"
    ),
    "overrun_tolerated": _set("matched_cost", "overrun_or_missing_headroom", value="tolerated"),
    "outcomes_merged": lambda s: s["registry"]["evaluation_outcomes"].remove(
        "INDISTINGUISHABLE_ALTERNATIVE"
    ),
    "guarantee_reasserted": _replace(
        DISTINGUISH, "What it does **not** guarantee", "Near-duplicates cannot raise it"
    ),
    "s1_ce11_removed": _first_line(DISTINGUISH, "| S1-CE-11 |", "| removed |"),
    "s2_ce7_removed": _first_line(PROTOCOL, "| S2-CE-7 |", "| removed |"),
    "outcome_row_removed": _replace(
        DISTINGUISH, "| `VALIDATED_NEW_MECHANISM` |", "| VALIDATED_NEW_MECHANISM |"
    ),
    "near_dup_text_removed": _both(
        "it is not invariant under near-duplicates", "it is invariant under near-duplicates"
    ),
    "settlement_text_removed": _both(
        "checkpoints are evaluated retrospectively on settled costs", "checkpoints use caps"
    ),
    "credit_without_evidence": _set("credit_requires_evidence_level", value="PROPOSAL"),
    "self_declared_evidence": _set("evidence_level_source", value="arm_label"),
    "evidence_level_removed": lambda s: s["registry"]["evidence_levels"].remove("SUPPORTED"),
    "s4_ce_removed": _first_line(DISTINGUISH, "| S4-CE |", "| removed |"),
    # candidate.5
    "s5_ce_removed": _first_line(DISTINGUISH, "| S5-CE |", "| removed |"),
    "unsupported_outcome_removed": lambda s: s["registry"]["evaluation_outcomes"].remove(
        "UNSUPPORTED_CLAIM"
    ),
    "unsupported_row_removed": _replace(
        DISTINGUISH, "| `UNSUPPORTED_CLAIM` |", "| UNSUPPORTED_CLAIM |"
    ),
    "arm_supplied_inputs": _set("support_inputs_source", value="arm_declared"),
    "stance_self_declared": _set("assertion_source", value="arm_label"),
    "assertions_hidden": _set("unsupported_assertion_outcome", value="PROPOSAL_ONLY"),
    "unsupported_not_errors": _set("unsupported_claims_are_errors", value=False),
    "unsupported_error_text": _both(
        "it is an unsupported claim, counted as an error whether or not it matches the truth",
        "it is an unsupported claim, counted only as a proposal",
    ),
    "label_over_action_text": _both(
        "a label never outweighs an action", "a label outweighs an action"
    ),
    "arm_inputs_text": _both("never supplied by the arm", "or supplied by the arm"),
    "proposal_credit_text": _both("every answer below SUPPORTED", "every answer below PROPOSAL"),
    "arm_label_trusted_text": _both(
        "never taken from the arm's own label", "taken from the arm's own label"
    ),
    "outcomes_text_merged": _both(
        "no outcome category is folded into another", "categories may be summed"
    ),
    # candidate.7
    "class_missing": lambda s: s["registry"]["normative_statements"][-1].pop("amendment_class"),
    "class_unknown": lambda s: s["registry"]["normative_statements"][-1].update(
        {"amendment_class": "other"}
    ),
    "class_activated": lambda s: s["registry"]["normative_statements"][-1].update(
        {"amendment_class": "enabled-executable-requirement"}
    ),
    "decision_source_empty": lambda s: s["registry"]["normative_statements"][-1].update(
        {"decision_source": ""}
    ),
    "l_stage_missing": lambda s: s["registry"]["normative_statements"][-1].pop("l_stage"),
    "cap_l_row_removed": _first_line(MASTER, "| CAP-07 | L3 |", "| CAP-07 | gone |"),
    "cap_l_gate_dropped": _replace(
        MASTER, "| CAP-07 | L3 | G2, G7-SITE, G8 |", "| CAP-07 | L3 | G2 |"
    ),
    "statement_not_english": lambda s: _cjk_statement(s),
    "zh_parallel_missing": lambda s: s["registry"]["normative_statements"][-1].pop("text_zh_tw"),
    "document_not_english": _replace(ROADMAP, "Laboratory pilot", "Laboratory pilot 試點"),
    "l_prerequisite_uncited": _replace(ROADMAP, "P35-2 (L3) for P35-3; ", ""),
    "l_prerequisite_in_research_line": lambda s: (
        _replace(ROADMAP, "| P35-2, P35-6, P35-7 (licensed", "| P35-6, P35-7 (licensed")(s),
        _replace(
            ROADMAP, "| P35-3, P35-5, P35-7 (G-D3 part)", "| P35-2, P35-3, P35-5, P35-7 (G-D3 part)"
        )(s),
    ),
    "l_phase_split_unannotated": _replace(ROADMAP, "P35-7 (G-D3 part)", "P35-7"),
    "l_phase_unmapped": _replace(
        ROADMAP,
        "| P35-2, P35-6, P35-7 (licensed simulation part) |",
        "| P35-6, P35-7 (licensed simulation part) |",
    ),
    "l_stage_phase_mismatch": lambda s: next(
        r for r in s["registry"]["normative_statements"] if r.get("l_stage") == "L3"
    ).update({"phase": "P35-4"}),
    # candidate.7
    "stage_unknown": _set("candidate_stage", value="ACTIVE_CANDIDATE"),
    "binding_commit_while_inactive": lambda s: s["registry"]["activation_binding"].update(
        {"approved_commit": "a" * 40}
    ),
    "binding_reference_dropped": lambda s: s["registry"]["activation_binding"][
        "normative_references"
    ].pop(),
    "binding_short_sha": lambda s: s["registry"]["activation_binding"].update(
        {"base_commit": "a603576"}
    ),
    "binding_branch_name": lambda s: s["registry"]["activation_binding"].update(
        {"base_commit": "claude/lib-implementation-agent-47evs0"}
    ),
    "binding_label_suffices": lambda s: s["registry"]["activation_binding"].update(
        {"labels_suffice": True}
    ),
    "superseded_removed": _set("superseded_candidates", value=[]),
    "superseded_hash_blank": lambda s: s["registry"]["superseded_candidates"][0][
        "content_sha256"
    ].update({"patch": ""}),
    "second_specification_base": lambda s: s["registry"]["lines"]["specification"].append(
        dict(s["registry"]["lines"]["specification"][0])
    ),
    "line_sha_shortened": lambda s: s["registry"]["lines"]["stale"][0].update(
        {"commit": s["registry"]["lines"]["stale"][0]["commit"][:7]}
    ),
    "stale_line_unlisted": _first_line(
        MASTER, "| stale | `sai-3.5-master-specification` |", "| stale | (removed) |"
    ),
    "entry_point_moved": lambda s: s["registry"]["lines"]["entry_point"].update(
        {"path": "docs/spec/SAI_3.5.md"}
    ),
    "directive_exclusion_dropped": lambda s: s["registry"]["owner_directions"][
        "OWNER-DIRECTIVE-20261213"
    ]["does_not_authorize"].remove("main_integration"),
    "decision_default_blank": _first_line(
        DECISIONS, "| OD-41 |", "| OD-41 | Owner recovery authority |  | C | OPEN |"
    ),
    "frozen_protocol_changed": lambda s: s["texts"].update(
        {ACCEPTANCE: s["texts"][ACCEPTANCE] + "\nchanged\n"}
    ),
    # candidate.8
    "threshold_reduced": lambda s: s["registry"]["authority_model"][
        "reference_configuration"
    ].update({"threshold": 1}),
    "routine_key_governs": lambda s: s["registry"]["authority_model"]["classes"][
        "routine_owner"
    ].update({"authorizes_transitions": True, "counts_towards_threshold": True}),
    "recovery_credential_recovers": lambda s: s["registry"]["authority_model"]["classes"][
        "recovery"
    ]["signs"].append("authority_transition"),
    "revoked_key_reinstatable": _set(
        "authority_model", "revoked_key_reinstatement", value="by_threshold"
    ),
    "anchor_database_sufficient": _set(
        "rollback_protection", "application_database_sufficient", value=True
    ),
    "suite_claims_universal_security": _set(
        "authority_scenarios", "proves_universal_security", value=True
    ),
    "scenario_unlisted": lambda s: s["registry"]["authority_scenarios"]["scenarios"].pop(),
    "single_credential_text_removed": _both(
        "no single credential of any class authorises one", "a single credential may authorise one"
    ),
    "routine_key_alone_text_removed": _both(
        "routine Owner signing key alone never authorises an authority transition",
        "routine Owner signing key may authorise an authority transition",
    ),
    "owner_plus_one_text_removed": _both("cannot take over governance", "can take over governance"),
    "suspension_credential_revokes": _both(
        "no single credential can revoke the Owner key",
        "a single credential can revoke the Owner key",
    ),
    "threshold_text_reduced": _both("2-of-3", "1-of-3"),
    "rollback_anchor_text_removed": _both(
        "the mutable application database alone is not sufficient against a malicious database "
        "administrator",
        "the application database is sufficient",
    ),
    "self_authorised_root_text_removed": _both(
        "a root that authorises itself is never accepted", "a root may authorise itself"
    ),
    "domain_tag_removed": _both("`LIB-AUTHORITY-V1`", "a tag"),
    "quarantine_text_removed": _both(
        "Historical records are never deleted, edited, re-signed",
        "Historical records may be edited, re-signed",
    ),
    "compromised_signature_trusted": _both(
        "a valid signature from a compromised key never implies trustworthy authorisation",
        "a valid signature implies authorisation",
    ),
    "residual_quorum_text_removed": _both(
        "Compromise of a full governance quorum", "Compromise of one governance key"
    ),
    "finite_suite_disclaimer_removed": _both(
        "it does not prove that the design is secure against every attack",
        "it proves that the design is secure",
    ),
    "scenario_row_removed": _first_line(GOVERNANCE, "| AS-07 |", "| AS-07 | removed |"),
    "scenario_expectation_blank": _blank_cell(GOVERNANCE, "| AS-04 |", 4),
    "positive_control_removed": _first_line(GOVERNANCE, "| PC-02 |", "| PC-02 | removed |"),
    "matrix_row_removed": _first_line(GOVERNANCE, "| TM-09 |", "| TM-09 | removed |"),
    "invariant_removed": _first_line(GOVERNANCE, "| INV-3 |", "| INV-3 | |"),
    "candidate7_statement_changed_silently": _both(
        "sends no research content, form content or diagnostics", "sends research content"
    ),
    "base_statement_changed": _both(
        "no capability may be described as present beyond the evidence",
        "a capability may be described as present beyond the evidence",
    ),
    "revised_statement_edited": _both(
        "a suspension recorded 10 minutes before the incident time is still in effect",
        "a suspension recorded 10 minutes before the incident time may be lost",
    ),
    "revision_weakened": lambda s: s["registry"]["candidate8_revisions"]["S35-SEC-011"].update(
        {"direction": "weakened"}
    ),
    "revision_owner_authorization_forged": lambda s: s["registry"]["candidate8_revisions"][
        "S35-SEC-011"
    ].update({"owner_authorization": "OD-41"}),
    "revision_retained_blank": lambda s: s["registry"]["candidate8_revisions"][
        "S35-SEC-011"
    ].update({"retained": ""}),
    "base_baseline_dropped": lambda s: s["registry"]["regression_baseline"]["base"].pop(
        "S35-GOV-002"
    ),
    "candidate7_not_superseded": lambda s: s["registry"].update(
        superseded_candidates=[
            p for p in s["registry"]["superseded_candidates"] if p["version"] != SUPERSEDED_C7
        ]
    ),
    "candidate7_review_passed": lambda s: next(
        p for p in s["registry"]["superseded_candidates"] if p["version"] == SUPERSEDED_C7
    ).update({"review_result": "PASSED"}),
    "finding_row_removed": _first_line(CHANGES, "| LIB-FINAL | F-1 |", "| LIB-FINAL | removed |"),
    "finding_test_dropped": _edit_line(CHANGES, "| LIB-FINAL | F-4 |", "T-S35-UXP-042", "V4.31"),
    "finding_count_changed": lambda s: s["registry"]["review_findings"].update({"LIB-FINAL": 9}),
    "appendix_v_not_english": _replace(
        APPENDIX_V, "Authority: normative", "Authority: normative 規範"
    ),
    "appendix_u_not_english": _replace(
        APPENDIX_U, "Authority: normative", "Authority: normative 規範"
    ),
    "adr_0018_not_english": _replace(ADR_0018, "Authority: normative", "Authority: normative 規範"),
    "suspect_card_removed": _replace(APPENDIX_V, "### V4.31 ", "### V4.3x "),
    "suspect_message_key_removed": _replace(
        APPENDIX_V, "`authority.suspect_explained`", "`authority.explained`"
    ),
    "language_exception_reopened": _first_line(
        ISSUES, "| S35-ISSUE-28 |", "| S35-ISSUE-28 | language | A | A | U, V | OPEN |"
    ),
    "threshold_decision_removed": _first_line(DECISIONS, "| OD-43 |", "| OD-43 | removed |"),
    "anchor_decision_removed": _first_line(DECISIONS, "| OD-44 |", "| OD-44 | removed |"),
    "takeover_issue_removed": _first_line(ISSUES, "| S35-ISSUE-40 |", "| removed |"),
    # candidate.9
    "suspension_unbounded": _set(
        "authority_model", "emergency_suspension", "single_holder_max_hours", value=8760
    ),
    "suspension_renewable": _set(
        "authority_model", "emergency_suspension", "renewable_by_single_credential", value=True
    ),
    "suspension_rate_unlimited": _set(
        "authority_model", "emergency_suspension", "per_credential_max_in_window", value=99
    ),
    "suspension_window_shortened": _set(
        "authority_model", "emergency_suspension", "per_credential_window_days", value=1
    ),
    "suspensions_stack": _set("authority_model", "emergency_suspension", "stacking", value=True),
    "threshold_lifting_delayed": _set(
        "authority_model", "emergency_suspension", "threshold_lifting_notice_hours", value=72
    ),
    "suspension_holds_recovery": _set(
        "authority_model", "emergency_suspension", "holds_replacement_of_suspended_key", value=True
    ),
    "suspension_reaches_governance": _set(
        "authority_model", "emergency_suspension", "affects_governance_keys", value=True
    ),
    "suspension_blocks_audit": _set(
        "authority_model", "emergency_suspension", "audit_access_blocked", value=True
    ),
    "expiry_restores_full_authority": _set(
        "authority_model", "emergency_suspension", "after_expiry", value="full_owner_authority"
    ),
    "holds_unlimited": _set("authority_model", "holds", "per_credential_per_transition", value=0),
    "hold_unbound": _set("authority_model", "holds", "bound_to", value="epoch"),
    "narrowing_holdable": _set(
        "authority_model", "holds", "narrowing_actions_holdable", value=True
    ),
    "void_hold_counts": _set(
        "authority_model", "holds", "counted_from_suspended_or_revoked_credential", value=True
    ),
    "contest_dropped": _set("authority_model", "holds", "subject_hold_is_contest", value=False),
    "threshold_narrowing_delayed": _set(
        "authority_model", "threshold_narrowing", "immediate", value=False
    ),
    "threshold_narrowing_holdable": _set(
        "authority_model", "threshold_narrowing", "holdable", value=True
    ),
    "suspended_credential_actions_survive": _set(
        "authority_model",
        "threshold_narrowing",
        "voids_pending_actions_of_suspended_credential",
        value=False,
    ),
    "possession_is_identity": _set(
        "authority_model", "proof_of_possession_establishes_identity", value=True
    ),
    "compromised_continuity_counts": _set(
        "authority_model", "compromised_key_continuity_counts", value=True
    ),
    "separated_facts_merged": lambda s: s["registry"]["authority_model"]["separated_facts"].pop(),
    "identity_in_band": _set(
        "authority_model", "identity_verification", "channel", value="payload_contact"
    ),
    "identity_by_one_custodian": _set(
        "authority_model", "identity_verification", "per_signing_custodian", value=False
    ),
    "payload_contact_accepted": _set(
        "authority_model",
        "identity_verification",
        "payload_or_deployment_contacts_accepted",
        value=True,
    ),
    "short_code_verifies": _set(
        "authority_model", "identity_verification", "short_code_is_verification", value=True
    ),
    "fingerprint_prefix_only": _set(
        "authority_model", "identity_verification", "fingerprint_compared", value="short_code"
    ),
    "unplanned_succession_without_appointment": _set(
        "authority_model", "unplanned_succession_requires", value="governance_threshold_only"
    ),
    "concurrent_transitions_allowed": _set(
        "authority_model", "pending_transitions_per_subject", value=2
    ),
    "commit_not_reverified": _set("authority_model", "commit_reverifies_threshold", value=False),
    "third_party_report_suspends_governance": _set(
        "authority_model", "third_party_compromise_report", "governance_key", value="suspends"
    ),
    "third_party_report_unbounded": _set(
        "authority_model", "third_party_compromise_report", "owner_key", value="quarantine"
    ),
    "startup_grace_restored": _set("rollback_protection", "startup_grace_minutes", value=15),
    "startup_without_log_read": _set(
        "rollback_protection", "startup_requires_confirmed_read", value=False
    ),
    "invalid_log_objects_accepted": _set(
        "rollback_protection", "invalid_objects", value="accepted"
    ),
    "log_preemption_possible": _set("rollback_protection", "first_valid_object_wins", value=False),
    "c9_revision_weakened": lambda s: s["registry"]["candidate9_revisions"]["S35-SEC-011"].update(
        {"direction": "weakened"}
    ),
    "c9_bounded_relabelled": lambda s: s["registry"]["candidate9_revisions"]["S35-SEC-016"].update(
        {"direction": "strengthened"}
    ),
    "c9_owner_authorization_forged": lambda s: s["registry"]["candidate9_revisions"][
        "S35-SEC-011"
    ].update({"owner_authorization": "OD-41"}),
    "c9_relaxation_unnamed": lambda s: s["registry"]["candidate9_revisions"]["S35-SEC-018"].update(
        {"relaxes": ""}
    ),
    "c9_compensation_dropped": lambda s: s["registry"]["candidate9_revisions"][
        "S35-SEC-014"
    ].update({"compensating": ""}),
    "c9_directive_hash_forged": lambda s: s["registry"]["candidate9_revisions"][
        "S35-SEC-023"
    ].update({"directive_sha256": "0" * 64}),
    "c9_acknowledgement_dropped": lambda s: s["registry"]["candidate9_revisions"][
        "S35-SEC-011"
    ].update({"owner_acknowledgement_required": False}),
    "c9_retained_blank": lambda s: s["registry"]["candidate9_revisions"]["S35-SEC-020"].update(
        {"retained": ""}
    ),
    "c9_revision_unregistered": _first_line(CHANGES, "| S35-SEC-020 | strengthened |", "| x |"),
    "candidate8_baseline_dropped": lambda s: s["registry"]["regression_baseline"]["candidate8"][
        "statements"
    ].pop("S35-SEC-017"),
    "candidate8_statement_changed_silently": _both(
        "A suspension credential cannot suspend or revoke a governance key",
        "A suspension credential can suspend a governance key",
    ),
    "candidate8_not_superseded": lambda s: s["registry"].update(
        superseded_candidates=[
            p for p in s["registry"]["superseded_candidates"] if p["version"] != SUPERSEDED_C8
        ]
    ),
    "candidate8_review_passed": lambda s: next(
        p for p in s["registry"]["superseded_candidates"] if p["version"] == SUPERSEDED_C8
    ).update({"review_result": "PASSED"}),
    "c9_statement_claimed_complete": lambda s: next(
        r for r in s["registry"]["normative_statements"] if r["requirement_id"] == "S35-SEC-028"
    ).update({"status": "complete"}),
    "c9_count_changed": _set("counts", "candidate9_statements", value=8),
    "suspension_bound_text_removed": _both("lasts at most 72 hours", "lasts until lifted"),
    "self_renewal_text_removed": _both(
        "No single credential can extend, renew or restart it",
        "A single credential may extend it",
    ),
    "suspension_blocks_recovery_text": _both(
        "never holds a replacement, revocation or succession of that key",
        "holds every transition",
    ),
    "audit_access_text_removed": _both(
        "ever refuses an authorised reader access to the security audit record",
        "may refuse audit access",
    ),
    "possession_identity_text_removed": _both(
        "never establishes identity, continuity or succession",
        "establishes identity",
    ),
    "payload_contact_text_removed": _both(
        "never through a contact named in the payload", "through any contact"
    ),
    "short_code_text_removed": _both("is never content verification", "is content verification"),
    "admin_swap_text_removed": _both(
        "A deployment administrator alone can therefore never swap the Owner key",
        "A deployment administrator may swap the Owner key",
    ),
    "compromised_continuity_text": _both(
        "the compromised key's signatures are never continuity evidence",
        "the compromised key's signatures are continuity evidence",
    ),
    "narrowing_holdable_text": _both(
        "such a narrowing action cannot be held", "such a narrowing action can be held"
    ),
    "hold_once_text_removed": _both(
        "each credential may hold a given transition once",
        "each credential may hold a given transition repeatedly",
    ),
    "startup_grace_text": _both("whatever time has passed", "after 15 minutes"),
    "enrolment_delay_text": _both("takes effect only after 24 hours", "takes effect at once"),
    "owner_session_text": _both("Neither needs a signing key", "Both need a signing key"),
    "suite_c9_scenarios_text": _both("AS-16 to AS-30", "AS-16"),
    "suite_c9_invariants_text": _both("INV-10 to INV-16", "INV-10"),
    "scenario_c9_removed": _first_line(GOVERNANCE, "| AS-16 |", "| AS-16 | removed |"),
    "key_swap_scenario_removed": _first_line(GOVERNANCE, "| AS-17 |", "| AS-17 | removed |"),
    "key_swap_expectation_blank": _blank_cell(GOVERNANCE, "| AS-17 |", 4),
    "restore_scenario_removed": _first_line(GOVERNANCE, "| AS-11b |", "| AS-11b | removed |"),
    "control_c9_removed": _first_line(GOVERNANCE, "| PC-06 |", "| PC-06 | removed |"),
    "matrix_c9_removed": _first_line(GOVERNANCE, "| TM-24 |", "| TM-24 | removed |"),
    "invariant_c9_removed": _first_line(GOVERNANCE, "| INV-11 |", "| INV-11 | |"),
    "identity_section_removed": _replace(GOVERNANCE, "### 1.6 ", "### 1.x "),
    "bounded_section_removed": _replace(GOVERNANCE, "### 1.7 ", "### 1.y "),
    "offline_card_removed": _replace(APPENDIX_V, "### V4.32 ", "### V4.3y "),
    "dual_control_banner_removed": _replace(
        APPENDIX_V, "`authority.dual_control`", "`authority.notice`"
    ),
    "custodian_job_removed": _first_line(APPENDIX_V, "| W9 |", "| W9 | removed |"),
    "suspension_job_removed": _first_line(APPENDIX_V, "| W10 |", "| W10 | removed |"),
    "custodian_role_removed": _first_line(
        APPENDIX_V, "| governance custodian |", "| governance custodian | removed |"
    ),
    "od21_default_reverted": _edit_line(
        DECISIONS,
        "| OD-21 |",
        "every L stage ends at an Owner gate; until decided",
        "L stages are not gates; until decided",
    ),
    "od29_positioning_dropped": _edit_line(
        DECISIONS,
        "| OD-29 |",
        "uses only the one-sentence positioning of Appendix V §V1.1",
        "may use either sentence",
    ),
    "appointing_decision_removed": _first_line(DECISIONS, "| OD-45 |", "| OD-45 | removed |"),
    "issue_41_removed": _first_line(ISSUES, "| S35-ISSUE-41 |", "| removed |"),
    "glossary_stale": _replace(
        GLOSSARY,
        "| governance key | 根治理金鑰 | only one of the k of n offline keys",
        "| governance key | 治理金鑰 | an enrolled key",
    ),
    "glossary_c7_model": _replace(
        GLOSSARY, "they sign only bounded emergency suspensions", "M-of-N recovery custodians"
    ),
    "c8_finding_row_removed": _first_line(CHANGES, "| LIB-C8 | H-1 |", "| LIB-C8 | removed |"),
    "c8_finding_test_dropped": _edit_line(CHANGES, "| LIB-C8 | H-2 |", "T-S35-SEC-026", "AS-17"),
    "c8_finding_count_changed": lambda s: s["registry"]["review_findings"].update({"LIB-C8": 14}),
    # candidate.10
    "succession_consent_by_key_signature": _set(
        "authority_model",
        "planned_succession_consent",
        "outgoing_key_signature_sufficient",
        value=True,
    ),
    "consent_evidence_in_band": _set(
        "authority_model", "planned_succession_consent", "evidence", value="outgoing_key_signature"
    ),
    "consent_by_one_custodian": _set(
        "authority_model", "planned_succession_consent", "per_signing_custodian", value=False
    ),
    "consent_survives_suspension": lambda s: s["registry"]["authority_model"][
        "planned_succession_consent"
    ]["void_when_outgoing_key"].remove("suspended"),
    "consent_survives_contest": lambda s: s["registry"]["authority_model"][
        "planned_succession_consent"
    ]["void_when_outgoing_key"].remove("contested"),
    "void_consent_continues_planned": _set(
        "authority_model", "planned_succession_consent", "on_void", value="continue_planned"
    ),
    "planned_succession_from_suspended": _set(
        "authority_model",
        "planned_succession_consent",
        "allowed_from",
        value=["NORMAL", "OWNER_SUSPENDED"],
    ),
    "suspension_keeps_consent": _set(
        "authority_model", "emergency_suspension", "voids_planned_succession_consent", value=False
    ),
    "degraded_unbounded": _set(
        "authority_model", "emergency_suspension", "bounded_in_every_state", value=False
    ),
    "degraded_single_holder_no_recovery": _set(
        "authority_model", "emergency_suspension", "single_holder_reaches_no_recovery", value=True
    ),
    "suspensions_chain": _set(
        "authority_model",
        "emergency_suspension",
        "investigation_cap",
        value="hours_from_each_suspension",
    ),
    "chained_suspension_resuspends": _set(
        "authority_model",
        "emergency_suspension",
        "later_single_holder_suspension_in_investigation",
        value="suspends_again",
    ),
    "threshold_suspended_hold_counts": _set(
        "authority_model",
        "holds",
        "counted_from_suspended_or_revoked_credential",
        value="every_owner_key_hold",
    ),
    "void_hold_sources_shrunk": lambda s: s["registry"]["authority_model"]["holds"][
        "void_hold_sources"
    ].remove("threshold_suspension"),
    "owner_session_contest_dropped": _set(
        "authority_model", "holds", "owner_session_contest", value=False
    ),
    "contests_unbounded": _set(
        "authority_model", "holds", "counting_contests_per_transition", value=2
    ),
    "hold_rule_not_single": _set("authority_model", "holds", "single_rule", value="S35-SEC-018"),
    "identity_record_unverified": _set(
        "authority_model", "identity_verification", "identity_record_source", value="deployment"
    ),
    "channel_in_admin_domain": _set(
        "authority_model",
        "identity_verification",
        "channels_outside_deployment_admin_domain",
        value=False,
    ),
    "second_authoriser_may_be_owner": _set(
        "authority_model", "containment_second_authoriser", "not_owner", value=False
    ),
    "puppet_second_authoriser_qualifies": _set(
        "authority_model",
        "containment_second_authoriser",
        "owner_enrolled_after_investigation_qualifies",
        value=True,
    ),
    "second_authoriser_age_dropped": _set(
        "authority_model", "containment_second_authoriser", "owner_enrolled_min_age_days", value=0
    ),
    "second_authoriser_age_from_enrolment": _set(
        "authority_model",
        "containment_second_authoriser",
        "age_measured_before",
        value=["investigation_opened"],
    ),
    "irreversible_not_consequential": _set(
        "authority_model",
        "containment_second_authoriser",
        "irreversible_non_narrowing_actions_consequential",
        value=False,
    ),
    "enrolment_notice_skips_suspension_holders": _set(
        "authority_model", "owner_enrolment_notice_recipients", value=["owner", "custodians"]
    ),
    "enrolment_response_equals_window": _set(
        "authority_model", "owner_enrolment_response_target_hours", value=24
    ),
    "hold_rule_contradiction_appendix_e": _replace(
        GOVERNANCE,
        "whether a hold counts follows the single rule of S35-SEC-035 below.",
        "a hold by a credential that is SUSPENDED, reported lost or compromised by its own "
        "holder, or REVOKED counts for nothing.",
    ),
    "hold_rule_contradiction_registry": _both(
        "a hold recorded in the notice period by the Owner key suspended by a single holder or by "
        "itself, or by any other single holder whose hold counts under S35-SEC-035,",
        "a hold recorded in the notice period by the suspended Owner key or by any other single "
        "holder",
    ),
    "hold_rule_contradiction_key_states": _edit_line(
        GOVERNANCE,
        "| SUSPENDED |",
        "its own loss or compromise statement and holds, which count once per transition while it "
        "is suspended only by a single holder or by itself and count for nothing after a threshold "
        "suspension (S35-SEC-035);",
        "holds and its own loss or compromise statement;",
    ),
    "hold_rule_contradiction_appendix_v": _edit_line(
        APPENDIX_V,
        "| SUSPENDED | Owner key: a bounded",
        "its own statement and holds, which count once per transition while it is suspended by a "
        "single holder or by itself and count for nothing after a threshold suspension "
        "(S35-SEC-035);",
        "holds and its own statement;",
    ),
    "tm14_any_holder_restored": _first_line(
        GOVERNANCE,
        "| TM-14 |",
        "| TM-14 | GOVERNANCE_DEGRADED | loss, suspension or compromise of the Owner key | any one "
        "authorised holder | SUSPENDED_NO_RECOVERY |",
    ),
    "tm33_freezes": _edit_line(
        GOVERNANCE, "| TM-33 |", "never SUSPENDED_NO_RECOVERY", "then SUSPENDED_NO_RECOVERY"
    ),
    "tm11_from_suspended": _edit_line(
        GOVERNANCE, "| TM-11 |", "| TM-11 | NORMAL |", "| TM-11 | NORMAL, OWNER_SUSPENDED |"
    ),
    "tm11_consent_by_key": _edit_line(
        GOVERNANCE,
        "| TM-11 |",
        "the outgoing Owner's consent verified through the outgoing Owner's registered channel",
        "the outgoing Owner key's signature as consent",
    ),
    "tm23_owner_unchanged": _edit_line(
        GOVERNANCE,
        "| TM-23 |",
        "Owner key: OWNER_SUSPENDED (threshold-confirmed",
        "Owner key: unchanged (",
    ),
    "tm30_downgrades_threshold": _edit_line(GOVERNANCE, "| TM-30 |", " (otherwise TM-34)", ""),
    "inv11_state_scope_dropped": _edit_line(
        GOVERNANCE, "| INV-11 |", "in every state, including GOVERNANCE_DEGRADED, ", ""
    ),
    "scenario_c10_removed": _first_line(GOVERNANCE, "| AS-31 |", "| AS-31 | removed |"),
    "consent_expectation_blank": _blank_cell(GOVERNANCE, "| AS-31 |", 4),
    "degraded_scenario_removed": _first_line(GOVERNANCE, "| AS-32 |", "| AS-32 | removed |"),
    "puppet_scenario_removed": _first_line(GOVERNANCE, "| AS-33 |", "| AS-33 | removed |"),
    "chain_scenario_removed": _first_line(GOVERNANCE, "| AS-34 |", "| AS-34 | removed |"),
    "identity_record_scenario_removed": _first_line(GOVERNANCE, "| AS-35 |", "| AS-35 | x |"),
    "hold_scenario_removed": _first_line(GOVERNANCE, "| AS-36 |", "| AS-36 | removed |"),
    "control_c10_removed": _first_line(GOVERNANCE, "| PC-11 |", "| PC-11 | removed |"),
    "dual_control_control_removed": _first_line(GOVERNANCE, "| PC-12 |", "| PC-12 | removed |"),
    "matrix_c10_removed": _first_line(GOVERNANCE, "| TM-32 |", "| TM-32 | removed |"),
    "puppet_matrix_removed": _first_line(GOVERNANCE, "| TM-35 |", "| TM-35 | removed |"),
    "invariant_c10_removed": _first_line(GOVERNANCE, "| INV-17 |", "| INV-17 | |"),
    "hold_invariant_removed": _first_line(GOVERNANCE, "| INV-20 |", "| INV-20 | |"),
    "hold_rule_section_removed": _replace(
        GOVERNANCE, "**One hold rule (S35-SEC-035).**", "**Holds.**"
    ),
    "second_authoriser_section_removed": _replace(
        GOVERNANCE, "**Qualifying second authoriser (S35-SEC-034).**", "**Second authoriser.**"
    ),
    "every_state_section_removed": _replace(
        GOVERNANCE, "**Bounds in every state (S35-SEC-036).**", "**Bounds.**"
    ),
    "irreversible_note_removed": _replace(
        APPENDIX_V, "**Irreversible decisions during an investigation", "**Decisions"
    ),
    "v422_title_reverted": _replace(
        APPENDIX_V,
        "### V4.22 Keys and authority status",
        "### V4.22 Governance keys and authority status",
    ),
    "w9_enrolment_target_dropped": _edit_line(
        APPENDIX_V,
        "| W9 |",
        ", and ≤ 12 hours [PROPOSED VALUE] for an Owner-signed enrolment notice (S35-SEC-031)",
        "",
    ),
    "coop_statement_row_removed": _first_line(APPENDIX_V, "| S35-FEN-014 |", "| removed |"),
    "coop_reference_removed": _replace(APPENDIX_V, "(S35-FEN-014, candidate.10)", "(candidate.9)"),
    "consent_sufficiency_text": _both(
        "necessary for a planned succession and never sufficient",
        "sufficient for a planned succession",
    ),
    "suspension_voids_consent_text": _both(
        "A suspension never holds a succession; it voids the outgoing key's consent.",
        "A suspension never affects a succession.",
    ),
    "lapse_text_removed": _both(
        "without a named appointing authority it lapses",
        "without a named appointing authority it continues as planned",
    ),
    "puppet_text": _both("never qualifies", "also qualifies"),
    "irreversible_text": _both(
        "every irreversible action other than a narrowing action", "no irreversible action"
    ),
    "hold_contest_text": _both("at most one contest per transition counts", "every contest counts"),
    "hold_single_rule_text": _both(
        "No other statement, table or screen states a different rule.",
        "Other statements may state other rules.",
    ),
    "every_state_text": _both("including GOVERNANCE_DEGRADED", "except GOVERNANCE_DEGRADED"),
    "no_recovery_text": _both(
        "it never by itself moves the deployment to SUSPENDED_NO_RECOVERY",
        "it may move the deployment to SUSPENDED_NO_RECOVERY",
    ),
    "chain_text": _both(
        "at the latest 72 hours after the first suspension of that investigation",
        "72 hours after its own recording",
    ),
    "coop_text": _both(
        "`Cross-Origin-Opener-Policy: same-origin`", "`Cross-Origin-Opener-Policy: unsafe-none`"
    ),
    "checkpoint_record_text": _both("own offline checkpoint copy", "deployment's copy"),
    "suite_c10_scenarios_text": _both("AS-31 to AS-36", "AS-31"),
    "suite_c10_invariants_text": _both("INV-17 to INV-20", "INV-17"),
    "c10_revision_weakened": lambda s: s["registry"]["candidate10_revisions"]["S35-SEC-013"].update(
        {"direction": "weakened"}
    ),
    "c10_bounded_relabelled": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-014"
    ].update({"direction": "strengthened"}),
    "c10_reconciled_relabelled": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-018"
    ].update({"direction": "strengthened"}),
    "c10_owner_authorization_forged": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-011"
    ].update({"owner_authorization": "OD-45"}),
    "c10_relaxation_unnamed": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-029"
    ].update({"relaxes": ""}),
    "c10_compensation_dropped": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-011"
    ].update({"compensating": ""}),
    "c10_directive_hash_forged": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-014"
    ].update({"directive_sha256": "0" * 64}),
    "c10_acknowledgement_dropped": lambda s: s["registry"]["candidate10_revisions"][
        "S35-SEC-018"
    ].update({"owner_acknowledgement_required": False}),
    "c10_alignment_dropped": lambda s: s["registry"]["candidate10_revisions"]["S35-SEC-029"].update(
        {"aligned_with": []}
    ),
    "c10_retained_blank": lambda s: s["registry"]["candidate10_revisions"]["S35-SEC-025"].update(
        {"retained": ""}
    ),
    "c10_revision_unregistered": _first_line(CHANGES, "| S35-SEC-025 | strengthened |", "| x |"),
    "candidate9_baseline_dropped": lambda s: s["registry"]["regression_baseline"]["candidate9"][
        "statements"
    ].pop("S35-SEC-030"),
    "candidate9_statement_changed_silently": _both(
        "The 15-minute freshness window of S35-SEC-020 starts only after such a confirmed read",
        "The 15-minute freshness window of S35-SEC-020 starts at process start",
    ),
    "candidate9_not_superseded": lambda s: s["registry"].update(
        superseded_candidates=[
            p for p in s["registry"]["superseded_candidates"] if p["version"] != SUPERSEDED_C9
        ]
    ),
    "candidate9_review_passed": lambda s: next(
        p for p in s["registry"]["superseded_candidates"] if p["version"] == SUPERSEDED_C9
    ).update({"review_result": "PASSED"}),
    "c10_statement_claimed_complete": lambda s: next(
        r for r in s["registry"]["normative_statements"] if r["requirement_id"] == "S35-SEC-033"
    ).update({"status": "complete"}),
    "c10_count_changed": _set("counts", "candidate10_statements", value=4),
    "c9_finding_row_removed": _first_line(CHANGES, "| LIB-C9 | H-A |", "| LIB-C9 | removed |"),
    "c9_finding_test_dropped": _edit_line(CHANGES, "| LIB-C9 | H-A |", "T-S35-SEC-033", "AS-31"),
    "c9_finding_count_changed": lambda s: s["registry"]["review_findings"].update({"LIB-C9": 9}),
    # Candidate.11 (LIB-C10 M-1): each mutation re-opens M-1 or drops its record.
    "m1_age_rule_owner_only": _set(
        "authority_model", "containment_second_authoriser", "applies_to_every_enroller", value=False
    ),
    "m1_pinned_enroller_exempt": _set(
        "authority_model",
        "containment_second_authoriser",
        "enrollers_covered",
        value=["owner_signing_key"],
    ),
    "m1_any_enroller_age_dropped": _set(
        "authority_model", "containment_second_authoriser", "min_age_days", value=0
    ),
    "m1_enrolment_dated_by_database": _set(
        "authority_model",
        "containment_second_authoriser",
        "enrolment_time_source",
        value="application_database",
    ),
    "m1_unlogged_key_qualifies": _set(
        "authority_model",
        "containment_second_authoriser",
        "unlogged_enrolment_qualifies",
        value=True,
    ),
    "m1_pinning_qualifies": _set(
        "authority_model",
        "containment_second_authoriser",
        "pinning_new_enroller_makes_key_qualify",
        value=True,
    ),
    "m1_new_key_qualifies": _set(
        "authority_model",
        "containment_second_authoriser",
        "enrolled_after_investigation_qualifies",
        value=True,
    ),
    "m1_inv19_owner_only": _first_line(GOVERNANCE, "| INV-19 |", INV19_C10_ROW),
    "m1_inv19_any_enroller_dropped": _edit_line(
        GOVERNANCE,
        "| INV-19 |",
        "from a key enrolled, by any enroller, during",
        "from a key enrolled during",
    ),
    # LIB-C10 L-4: the reviewer's own negative control, which candidate.10's checker accepted.
    "m1_inv19_age_dropped": _edit_line(
        GOVERNANCE,
        "| INV-19 |",
        " or less than 30 days before it or before the named exposure time",
        "",
    ),
    "m1_inv19_log_dropped": _edit_line(
        GOVERNANCE,
        "| INV-19 |",
        ", or from a key whose enrolment has no entry in the external checkpoint log",
        "",
    ),
    "m1_scenario_removed": _first_line(GOVERNANCE, "| AS-37 |", "| AS-37 | removed |"),
    "m1_scenario_unlisted": lambda s: s["registry"]["authority_scenarios"]["scenarios"].remove(
        "AS-37"
    ),
    "m1_scenario_attack_dropped": _edit_line(
        GOVERNANCE, "| AS-37 |", " (`LAB_BRAIN_REVIEW_AUTHORITIES`)", ""
    ),
    "m1_scenario_accepts": _edit_line(
        GOVERNANCE,
        "| AS-37 |",
        "every operation is refused and audited",
        "every operation takes effect",
    ),
    "m1_adversary_row_reverted": _first_line(
        GOVERNANCE, "| deployment administrator or implementation agent |", ADMIN_C10_ROW
    ),
    "m1_adversary_row_unlinked": _edit_line(
        GOVERNANCE, "| deployment administrator or implementation agent |", ", AS-37 |", " |"
    ),
    "m1_section17_reverted": _replace(
        GOVERNANCE,
        "whose key's enrolment took effect without a hold at least 30 days",
        "whose key was enrolled by an enroller other than the Owner signing key, or by the Owner "
        "signing key at least 30 days",
    ),
    "m1_section17_log_dropped": _replace(
        GOVERNANCE,
        "a key without such an entry never qualifies",
        "a key without such an entry qualifies by its database time",
    ),
    "m1_section18_reviewer_unqualified": _edit_line(
        GOVERNANCE,
        "| independent scientific reviewer (Causal Warrant Gate scope) |",
        "; the key qualifies as the second authoriser of an investigation only under S35-SEC-034",
        "",
    ),
    "m1_section18_verifier_unqualified": _edit_line(
        GOVERNANCE,
        "| verification authorizer (`VERIFICATION_AUTHORIZATION`",
        "announced and logged as above; qualifies as the second authoriser of an investigation "
        "only under S35-SEC-034 (candidate.11)",
        "announced as above",
    ),
    "m1_appendix_v_reverted": _replace(
        APPENDIX_V,
        "a key qualifies only if its enrolment entered the external checkpoint log at least 30 "
        "days before the investigation",
        "an Owner-enrolled key qualifies 30 days after its enrolment",
    ),
    "m1_appendix_v_old_rule": _replace(
        APPENDIX_V,
        "(whatever its enroller, the Owner signing key, the pinned review-key enroller or the G0 "
        "verification-authorization trust root, a key qualifies only if its enrolment entered the "
        "external checkpoint log at least 30 days before the investigation; candidate.11, LIB-C10 "
        "M-1)",
        "(a key the Owner signing key enrolled during the investigation, or less than 30 days "
        "before it, never qualifies) a key qualifies only if its enrolment entered the external "
        "checkpoint log at least 30 days before the investigation",
    ),
    "m1_glossary_reverted": _replace(
        GLOSSARY,
        "a person other than the Owner whose key's enrolment, by any enroller, took effect",
        "a person other than the Owner whose key was not enrolled by the Owner signing key, or was "
        "so enrolled",
    ),
    "m1_statement_owner_only": _both(
        "whatever its enroller (the Owner signing key", "for a key of the Owner signing key ("
    ),
    "m1_statement_database_time": _both(
        "it is never taken from the application database",
        "it may be taken from the application database",
    ),
    "m1_statement_unlogged_qualifies": _both(
        "a key whose enrolment has no such entry never qualifies",
        "a key whose enrolment has no such entry qualifies by its database time",
    ),
    "m1_statement_pinning_qualifies": _both(
        "makes no key qualify sooner", "makes its keys qualify at once"
    ),
    "m1_statement_old_rule": _both(
        "whatever its enroller (the Owner signing key, the review-key enroller pinned by "
        "deployment configuration, the verification-authorization trust root of the G0 line, "
        "Appendix E §1.8, or any other), a key qualifies only if",
        "a key enrolled by an enroller other than the Owner signing key (an independent reviewer "
        "key whatever its enroller qualifies, and otherwise only if",
    ),
    "m1_sec024_count_reverted": _both("AS-01 to AS-37 and AS-11b", "AS-01 to AS-36 and AS-11b"),
    "m1_master_note_removed": _replace(
        MASTER, "### 0.6.9 Amendment candidate.11", "### 0.6.9 Amendment"
    ),
    "m1_revision_weakened": lambda s: s["registry"]["candidate11_revisions"]["S35-SEC-034"].update(
        direction="bounded_by_directive"
    ),
    "m1_revision_unrecorded": lambda s: s["registry"]["candidate11_revisions"].pop("S35-SEC-034"),
    "m1_revision_smuggled": lambda s: s["registry"]["candidate11_revisions"].update(
        {"S35-SEC-033": dict(s["registry"]["candidate11_revisions"]["S35-SEC-034"])}
    ),
    "m1_owner_authorization_forged": lambda s: s["registry"]["candidate11_revisions"][
        "S35-SEC-034"
    ].update(owner_authorization="Owner 2026-12-16"),
    "m1_revision_hash_forged": lambda s: s["registry"]["candidate11_revisions"][
        "S35-SEC-024"
    ].update(candidate10_sha256="0" * 64),
    "m1_revision_not_registered": _edit_line(
        CHANGES, "| S35-SEC-034 | strengthened | LIB-C10 M-1 |", "strengthened", "clarified"
    ),
    "candidate10_baseline_dropped": lambda s: s["registry"]["regression_baseline"]["candidate10"][
        "statements"
    ].pop("S35-SEC-034"),
    "c10_statement_silently_changed": _both(
        "necessary for a planned succession and never sufficient",
        "necessary for a planned succession and never sufficient by itself",
    ),
    "amended_active_dropped": _set("amended_active_version", value={}),
    "amended_active_commit_short": _set(
        "amended_active_version", "approved_commit", value="61708bc"
    ),
    "amended_active_edited": _set("amended_active_version", "bound_content_edited", value=True),
    "amended_active_hash_blank": lambda s: s["registry"]["amended_active_version"][
        "content_sha256"
    ].update(patch=""),
    "m1_finding_row_removed": _first_line(CHANGES, "| LIB-C10 | M-1 |", "| LIB-C10 | removed |"),
    "m1_finding_count_changed": lambda s: s["registry"]["review_findings"].update({"LIB-C10": 4}),
}


def _cjk_statement(state: dict) -> None:
    """Make the last statement non-English in the registry AND the master, so only the
    language rule can catch it."""
    row = state["registry"]["normative_statements"][-1]
    old = row["text"]
    row["text"] = old + " 測試"
    assert old in state["texts"][MASTER], "self-test anchor missing"
    state["texts"][MASTER] = state["texts"][MASTER].replace(old, row["text"], 1)


def self_test(state: dict) -> None:
    for name, mutate in MUTATIONS.items():
        damaged = copy.deepcopy(state)
        mutate(damaged)
        try:
            check(damaged)
        except AssertionError:
            continue
        raise AssertionError(f"self-test: mutation {name!r} was not rejected")


if __name__ == "__main__":
    current = load()
    check(current)
    if "--self-test" in sys.argv:
        self_test(current)
        print(f"self-test: all {len(MUTATIONS)} mutations rejected")
    rows = current["registry"]["normative_statements"]
    statuses = Counter(s["status"] for s in rows)
    evidence = current["evidence"].values()
    print(
        f"SAI 3.5 master candidate structure OK: {len(rows)} S35 requirements ("
        + ", ".join(f"{k} {statuses.get(k, 0)}" for k in STATUS_VALUES)
        + f"); {len(RETIRED)} retired D-NNN all mapped and audited; NOT ACTIVE; every SAI 3.3/3.4 "
        f"file and ACTIVE_SPEC.yaml byte-identical to {BASE_REVISION[:7]} (no exception); "
        f"candidate-paths.txt equals the {len(current['changed'] - {WORKFLOW})} changed paths; "
        "CI runs the SAI 3.4 checker only via the OD-10 proposal A' wrapper; "
        "semantic reference OK; "
        "evidence refs: "
        f"{sum(v is True for v in evidence)} verified, {sum(v is None for v in evidence)} not "
        "verifiable in this clone; no G-D level evaluated; nothing here is runtime acceptance."
    )
