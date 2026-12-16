# SAI 3.5 — Autonomous AI Scientist for Silicon Photonics (master specification; working title, pending OD-19 and OD-29)

Version: `3.5.0-master-candidate.11` · Date: 2026-12-16 ·
Base: `integration-integrity-accounts` @ `a38ad63a4f4ad83c895cbd1e32b2e760d878f356`

Status: **CANDIDATE — NOT ACTIVE.** Not integrated; it does not change SAI 3.4 (`3.4.0-phased.1`), SAI 3.3 or the G0–G9 acceptance gates.

`READY_FOR_REAL_RESEARCH = false` · G0 is NOT PASSED · no G-D level has been evaluated.

This master specification supersedes the discovery candidate `3.5.0-discovery-candidate.1`, which
is kept unchanged below its new header as a [historical record](SAI_3.5_Discovery_Candidate.md).
Its requirements D-001…D-046 are retired; each one is audited in the
[requirement audit](sai35/requirement-audit.md) and mapped in the
[change register](sai35/change-register.md).

## 0. Status, authority and precedence

### 0.1 What this document is

The implementation-ready master specification candidate of SiPh Lab, also called LIB (Laboratory
Innovation Brain): what the finished product is, what it must do, how each obligation is tested,
which component owns it, in which phase it is built, which gate evidences it, and what exists
today. It is written so that an implementation agent with no conversation history can build the
product from it, together with the inherited SAI 3.3 and SAI 3.4 documents.

### 0.2 What it is not

It is not active, not an Owner approval, not an implementation and not evidence that any capability
exists. [ACTIVE_SPEC.yaml](ACTIVE_SPEC.yaml) is unchanged and still names the SAI 3.4 phased basis
and the inherited SAI 3.3 executable profile. No SAI 3.3 or SAI 3.4 file, registry, milestone, test
or acceptance condition is edited; the [candidate checker](sai35/check_candidate.py) fails if one
byte of them differs from the base commit.

### 0.3 Authority and precedence

1. **Inherited obligations first.** Every obligation of [SAI 3.3](SAI_3.3.md) (P1–P28, the 60
   requirements and their tests, the HARD-LOCKs, the agent protocol AGT-001–017) and of
   [SAI 3.4](SAI_3.4.md) with its approved [candidate contract](SAI_3.4_Candidate.md)
   (ASM-001–018, G0–G9, Owner decisions D-01–D-08, security decisions A3, A9 and A12) is
   inherited unchanged. Until SAI 3.5 is activated they win on any conflict (S35-GOV-001).
2. **No newer-text-wins.** A conflict between SAI 3.5 and an inherited text, or inside SAI 3.5, is
   recorded in [open spec issues](sai35/open-spec-issues.md) and stops the affected slice
   (SAI 3.3 §0.6, AGT-015). It is never resolved by preferring the newer or more code-like text.
3. **Inside SAI 3.5.** The statements of §3 are the normative requirements. Appendices marked
   *normative* in §1 refine them (schemas, state machines, procedures, tables); a difference between
   an appendix and §3 is a spec issue. Appendices marked *informative* carry no obligation.
4. **Machine-readable registry.** [normative-statements.yaml](sai35/normative-statements.yaml) must
   agree with §3 statement by statement; the checker enforces it.
5. **Decisions stay with the Owner.** Every Owner decision OD-01…OD-45
   ([decisions](sai35/decisions-and-review.md)) is OPEN. Writing a recommendation decides nothing.

### 0.4 Reading conventions

- MUST, SHOULD and MAY keep their SAI 3.3 §0.2 meaning. Every requirement here is a MUST.
- Each requirement starts with an HTML comment `<!-- statement: key -->` followed by a bold
  `S35-<AREA>-NNN MUST`. The identifier scheme is stated in the
  [change register](sai35/change-register.md) §1; it cannot be confused with SAI 3.4's `D-01`…`D-08`.
- Each requirement ends with its acceptance test: `T-S35-<AREA>-NNN`, its kind (deterministic,
  empirical, licensed, review) and its pass condition. Every planned test is an obligation, never
  evidence: the registry holds `tests: []` for all of them.
- Status words (complete, partial, proposed, blocked, untested) are defined in
  [implementation status](sai35/implementation-status.md) §2. *Complete* means the stated acceptance
  test exists and passes; for this candidate that is true only of documentation-level requirements
  and never means that a capability is demonstrated.
- Evidence is written `<commit>:<path>`; a path without a commit prefix is on this branch.
- Owner decisions are `OD-NN`; roadmap phases are `P35-0`…`P35-9`; components are named as in the
  [architecture](sai35/architecture-end-to-end.md); spec issues are `S35-ISSUE-NN`.

### 0.5 Language

The normative text is English. A Traditional Chinese (zh-TW) normative edition is Owner decision
OD-13; until it exists, the [bilingual glossary](sai35/ux-reports-glossary.md) §3 fixes the zh-TW
term for every term used here, and the [zh-TW report](sai35/REPORT.zh-TW.md) summarizes the
candidate for the Owner without normative force.

### 0.6 Revision candidate.2

`3.5.0-master-candidate.2` revises `3.5.0-master-candidate.1` (branch
`sai-3.5-master-specification` @ `15586fc`) after the Independent Chief Auditor's CONDITIONAL PASS.
It keeps every identifier, the 77 requirements, the twelve capabilities and the architecture, and
corrects four semantic defects: pairwise indistinguishability treated as an equivalence relation
(S35-MECH-001 and its uses; new [Appendix S](sai35/mechanism-distinguishability.md)); an
outcome-dependent matched-cost rule (S35-CMP-002, [Appendix J](sai35/matched-budget-protocol.md)
§3); epistemic stages applied to every record (S35-HYP-001); and an unclear relation between
exploration, spending, admission, support, confirmation and safe stops (S35-GOV-003, S35-LIFE-002,
S35-LOOP-003, S35-SEC-001, S35-REG-003, [Appendix E](sai35/governance-security.md) §9,
[Appendix A](sai35/lifecycle.md) §3.1). Every changed statement is listed in the
[change register](sai35/change-register.md) §6 and assessed in the
[semantic consistency report](sai35/semantic-consistency-report.md). The definitions and their
counterexamples are executable in [semantic_reference.py](sai35/semantic_reference.py), which the
candidate checker runs.

### 0.6.1 Revision candidate.3

`3.5.0-master-candidate.3` corrects three findings of the Independent Chief Auditor's review of
candidate.2, again without changing any identifier: (1) the maximum-clique diversity of
S35-MECH-001 can rise when a near-duplicate is added (counterexample S1-CE-11: {0, 0.9, 1.8, 2.7}
plus 1.1 at τ = 1 goes from 2 to 3); the definition is kept and the unsupported anti-inflation
guarantees are removed; (2) S35-CMP-002, S35-COST-001 and Appendix J §3.3 now separate
pre-execution cost reservation from post-execution settlement and evaluate checkpoints
retrospectively on settled costs, so variable-cost model calls are counted at what they cost while
overspend and cross-checkpoint evidence leakage stay impossible (S2-CE-7…10); (3) S35-CMP-005,
Appendix S §6 and Appendix I §5 separate exact identification, experimentally indistinguishable
alternatives, correct abstention and independently validated new-mechanism discovery (S3-CE). See
the [change register](sai35/change-register.md) §7.

### 0.6.2 Revision candidate.4

`3.5.0-master-candidate.4` corrects the remaining scientific-scoring defect of candidate.3: an
in-catalog answer was credited as an identification whatever its evidence, so a correct guess
that was never tested scored like a tested claim, and a new mechanism's "prospective validation"
was a self-reported flag. Scoring now has two axes (S35-CMP-005, Appendix S §6): the evidential
level, re-derived by the evaluator from the trace (PROPOSAL, SUPPORTED, CONFIRMED), and, for
evidence-supported claims only, the outcome category. Every answer below SUPPORTED is
`PROPOSAL_ONLY`, never credited and never a false discovery (S4-CE). The levels reuse the claim
states of S35-HYP-003; no new vocabulary is introduced beyond the merged category.

### 0.6.3 Revision candidate.5

`3.5.0-master-candidate.5` corrects two findings of the Independent Chief Auditor's review of the
third round. (1) Under candidate.4 every answer below SUPPORTED was `PROPOSAL_ONLY`, never an error,
so an arm that asserted or acted on untested conclusions -- a promoted belief, a reported cause --
had them hidden as neutral proposals (the frozen engine's 61 endorsed force-fits at budget 8 of the
Discovery safety v1.2 evaluation read as proposals). Now only an answer the arm merely proposed is
`PROPOSAL_ONLY`; an asserted or acted-on answer without verified support is `UNSUPPORTED_CLAIM`, an
error whatever it says, a missing stance counts as asserted, and every report gives asserted,
supported, unsupported and proposed answers per arm. (2) A test supports a claim only if every
quantity that decides its pass or riskiness -- noise model, predictive uncertainty, alternatives,
thresholds -- is computed by the evaluator, never supplied by the arm (the v1.2 ledger accepted the
arm's own uncertainty and alternatives). S35-CMP-005, Appendix S §6 and §9 (S5-CE); no identifier
changed. See the [change register](sai35/change-register.md) §9.

### 0.6.4 Revision candidate.7 (final activation candidate, draft, 2026-12-14)

`3.5.0-master-candidate.7` is a **scope change** (ADR-0018), not an in-place semantic correction. (1) It adds 138 statements: S35-GOV-006 to S35-GOV-018, S35-LOOP-004, S35-SEC-007 to S35-SEC-015 and nine new areas §3.22 to §3.30 (COM, DOM, MET, PRD, UXP, FEN, BEN, NFR, QAB). (2) It rewrites S35-GOV-002 (product target) and adds the §2.2.1 capability-to-L-stage table; whether this is a relaxation is Owner decision OD-29, and until then it is treated as pending review under S35-GOV-009. (3) It adds Appendix U (scientific metrics), Appendix V (product positioning, user experience, front-end and back-end engineering) and roadmap §5 (L stages). (4) It adds Owner decisions OD-19 to OD-42 and specification issues S35-ISSUE-24 to S35-ISSUE-39, and a note in §2.1 that the title and §2.1 are pending OD-19 and OD-29 (S35-ISSUE-25). (5) It answers the fourth independent review (LIB-R4, 92.5/100) and the Chief Auditor consolidated review and Owner directive of 2026-12-13: the Owner signing-key and recovery lifecycle (S35-SEC-009 to S35-SEC-015, OD-41), the binding of an Owner approval to exact content (S35-GOV-015), pending decisions at activation (S35-GOV-016), the line map and entry point (S35-GOV-017, §0.6.5) and what SAI approval does not authorise (S35-GOV-018). (6) Its stage is FINAL_ACTIVATION_CANDIDATE (registry `candidate_stage`); it supersedes the unpushed candidate.6 draft, which is kept with its content hashes and review reports in the registry block `superseded_candidates` (S35-GOV-008). Every new statement is `proposed` with `tests: []` and NOT ACTIVE; none is classed `enabled-executable-requirement`; SAI 3.3, SAI 3.4 and ACTIVE_SPEC.yaml are byte-identical. Language (§0.5): the statements of §3, this section, §2.2.1 and every table row are English; the registry carries a zh-TW parallel of each new statement in `text_zh_tw` and `acceptance_zh_tw` without normative force; Appendices U and V and ADR-0018 are still zh-TW drafts and are a recorded exception (S35-ISSUE-28) that must be resolved before activation. See the [change register](sai35/change-register.md) §10.

### 0.6.5 Lines, entry point and approval binding (candidate.7)

This table freezes, as of 2026-12-14 07:38 UTC (`git ls-remote`, verified read-only), the role and full commit SHA of each branch that an agent may meet (S35-GOV-017); the registry block `lines` holds the same values. A new agent starts from the entry point and this table, verifies every SHA with git, and never treats a branch head, a stale branch, an implementation line's documents or a conversation summary as the active specification. Implementation lines carry code and evidence, never normative text. The specification candidate has no pushed branch of its own (S35-SEC-008, no write access); until it has one, it is identified only by the base SHA, the patch SHA-256 and the bundle root hash recorded with the Owner approval request (S35-GOV-015).

| Role | Branch | Full commit SHA | Note |
|---|---|---|---|
| entry point | `integration-integrity-accounts` | `a38ad63a4f4ad83c895cbd1e32b2e760d878f356` | holds `docs/spec/ACTIVE_SPEC.yaml` (active: SAI 3.4 `3.4.0-phased.1` with SAI 3.3); `docs/sai34-phased-integration` points to the same commit |
| specification base | `claude/lib-implementation-agent-47evs0` | `a6035768921311b6f256e540eafd138b4027a694` | HO line, `3.5.0-master-candidate.5`; the base of this candidate's patch |
| implementation | `claude/lib-implementation-agent-47evs0-g0-boundary7` | `afd5bab64266bbe3961b31a5a7cedbabb24e2d92` | G0 boundary round 7 (code baseline of Appendix V); not an ancestor of the specification base |
| implementation | `claude/lib-implementation-agent-47evs0-discovery-v16` | `1910c33d772605ae9fe8583859d2cf16b4e76381` | Discovery safety v1.6 |
| implementation | `claude/lib-implementation-agent-47evs0-independent-eval2` | `17a6bb488277ba65845d6d07e73f492b6658b2b5` | independent evaluation |
| implementation | `claude/lib-implementation-agent-47evs0-independent-benchmark` | `220aec7365d8837080aeac6f329eea6c8cdd5d76` | independent benchmark |
| stale | `sai-3.5-master-specification` | `15586fcc05231c60ba539d52049d7ac5e12e0647` | 2026-11-02, `3.5.0-master-candidate.1`; an ancestor of the specification base, 27 commits behind it; never read it as the current SAI 3.5 text |
| stale | `sai-3.5-discovery-candidate` | `38a1afe1f7d6ccc568b0b9fd259e84ea973c84a7` | 2026-11-01, `3.5.0-discovery-candidate.1`; an ancestor of the specification base |
| stale | `main` | `d0ab848646dd7250fc4eadb1a37600860685e6ca` | 2026-10-02; the remote default branch, which predates `docs/spec/ACTIVE_SPEC.yaml` and holds no SAI 3.4 or 3.5 text |

An Owner approval of this candidate binds to the version string, the full base or candidate commit SHA (or the bundle root hash with the base SHA and the patch SHA-256) and the SHA-256 of every file in the registry's `activation_binding.normative_references`; a label is never enough, and any byte change voids the approval (S35-GOV-015). Activation decides no open Owner decision or issue (S35-GOV-016), and SAI approval is not implementation, scientific or commercial acceptance and passes no gate (S35-GOV-018).

### 0.6.6 Revision candidate.8 (final activation candidate, 2026-12-14)

`3.5.0-master-candidate.8` replaces candidate.7, which failed its independent review (LIB-FINAL, 90.0/100, one High finding) and is kept with its content hashes and review report in the registry block `superseded_candidates` (S35-GOV-008). It is a targeted repair and changes no scope. (1) It removes every single-credential takeover path of the Owner authority (LIB-FINAL F-1, F-2): three disjoint authority classes, a governance threshold with the reference configuration 2-of-3 independent offline keys (Owner decision OD-43), suspension-only recovery credentials (OD-41 restated), domain-separated and epoch-bound transition records, atomic commits, and rollback protection by an external checkpoint log (OD-44), because the mutable application database alone is not sufficient against a malicious database administrator; it strengthens S35-SEC-009 to S35-SEC-015 and adds S35-SEC-016 to S35-SEC-021. (2) It separates five verification results of every signed governance record and quarantines the decisions that depend on a compromised key until an independent review (S35-SEC-022, S35-SEC-023), and adds the SUSPECT-record investigation screen (S35-UXP-042, LIB-FINAL F-4). (3) It adds the deterministic scenario suite AS-01 to AS-15 with positive controls, the authority state-transition matrix and the safety invariants of Appendix E §1.2 and §1.3 (S35-SEC-024); passing that finite suite does not prove universal security. (4) It restores S35-GOV-002 to its candidate.5 text and acceptance and holds the candidate.7 rewrite, without effect, in §2.2.1 and OD-29 (LIB-FINAL F-5). (5) It publishes Appendices U and V and ADR-0018 in English, which resolves the language exception of §0.6.4 (S35-ISSUE-28, LIB-FINAL F-6); zh-TW companions are informative and outside the bound content. (6) It makes the availability objective internal until OD-25 (S35-NFR-001, F-8), defines the lab INP method (S35-FEN-009, F-9), reconciles authority after a database restore (S35-NFR-005, F-3) and adds a bound table that maps every review finding to statements, planned tests and a status (change register §11.3, F-7). (7) Every revised statement is recorded in the change register §11.1 with its direction (strengthened, clarified or restored to base) and what is retained; the registry blocks `regression_baseline` and `candidate8_revisions` let the checker reject any other change to a candidate.5 or candidate.7 statement. No statement is removed or weakened; the G0, causal confirmation and Discovery acceptance requirements and protocols are unchanged. Every new statement is `proposed` with `tests: []` and NOT ACTIVE; SAI 3.3, SAI 3.4 and ACTIVE_SPEC.yaml are byte-identical. See the [change register](sai35/change-register.md) §11.

### 0.6.7 Revision candidate.9 (final activation candidate, 2026-12-15)

`3.5.0-master-candidate.9` replaces candidate.8, which failed its independent review (LIB-C8, 90.5/100, two High findings) and is kept with its content hashes and review report in the registry block `superseded_candidates` (S35-GOV-008). It is a targeted repair under the Chief Auditor final targeted closure of 2026-12-15 and changes no scope. (1) It bounds emergency authority (LIB-C8 H-1): a suspension of the Owner key by another holder ends after at most 72 hours, no single credential extends or renews it, each credential records one suspension or report per 30 days and one hold per transition, k governance keys may suspend a misused credential or lift a bounded suspension at once, a suspension never holds the replacement of the suspended key, and after the maximum consequential operations stay under dual control until the threshold closes the investigation; audit access is never blocked (S35-SEC-028, S35-SEC-029). (2) It separates key possession, identity, continuity, governance authorisation and Owner succession (LIB-C8 H-2): identity records with registered out-of-band channels are fixed at the witnessed ceremony, every signing custodian verifies the person and the key's full fingerprint through those channels, the short code is a transport check only, and normal rotation, lost-key recovery, compromised-key replacement, institutional succession (with an appointing authority under the new Owner decision OD-45) and governance-key change are separate procedures (S35-SEC-025 to S35-SEC-027). (3) It removes the start-up grace when the checkpoint log is unreachable, keys log objects by payload hash and ignores invalid objects (S35-SEC-030), states the enroller of every purpose key (S35-SEC-031) and lets the Owner stop and revoke through the Owner-bound account session (S35-SEC-032), and adds the custodian and suspension-holder roles and the offline-steps card to Appendix V (S35-UXP-043). (4) It extends the scenario suite with AS-11b, AS-16 to AS-30, PC-06 to PC-10, TM-19 to TM-30 and INV-10 to INV-16 (Appendix E §1.2, §1.3), and adds Appendix E §1.6 to §1.8. (5) It restates OD-21 (every L stage ends at an Owner gate; the decision sets only exit evidence), the OD-29 default (external positioning uses only Appendix V §V1.1) and OD-41, and corrects the glossary. (6) Every revised statement is recorded in the change register §12.1 with its direction. Six are strengthened; five (S35-SEC-011, S35-SEC-014, S35-SEC-016, S35-SEC-018, S35-SEC-023) are `bounded_by_directive`: each bounds a power of a single credential in time or count, as the directive requires, names what it relaxes and its compensating controls, and needs the Owner's acknowledgement at activation; no statement is removed, and the registry blocks `regression_baseline` and `candidate9_revisions` let the checker reject any other change. The G0, causal confirmation and Discovery acceptance requirements and protocols are unchanged. Every new statement is `proposed` with `tests: []` and NOT ACTIVE; SAI 3.3, SAI 3.4 and ACTIVE_SPEC.yaml are byte-identical. See the [change register](sai35/change-register.md) §12.

### 0.6.8 Revision candidate.10 (final activation candidate, 2026-12-15)

`3.5.0-master-candidate.10` replaces candidate.9, which failed its independent review (LIB-C9, 93.75/100, one High finding) and is kept with its content hashes and review report in the registry block `superseded_candidates` (S35-GOV-008). It is a targeted repair of four findings and changes no scope. (1) A planned Owner succession now needs the outgoing Owner's consent verified as an identity fact: each of the k signing custodians reaches the outgoing Owner through that person's registered channel and records the read-back of the payload hash and the incoming fingerprint; the outgoing key's signature is necessary and never sufficient, and a suspension, compromise report, revocation, investigation or contest of the outgoing key voids the consent, after which the succession continues only as an unplanned succession with the appointing authority's verified attestation or lapses (LIB-C9 H-A; S35-SEC-033). (2) The bounds of emergency authority hold in every state: with fewer than k usable governance keys a suspension by any holder other than the Owner key still ends after 72 hours and leaves dual control, and only the Owner key's own statement or self-suspension leads to controlled reconstruction; single-holder suspensions within one investigation end 72 hours after the first (LIB-C9 M-A, L-a; S35-SEC-036). (3) The second authoriser of dual control must hold a key that the Owner key did not enrol during the investigation or less than 30 days before it; irreversible actions such as a dataset quarantine decision are consequential; Owner-signed enrolment notices also reach every suspension-credential holder (LIB-C9 M-B; S35-SEC-034). (4) One rule decides whether a hold counts, and every statement and table applies it (LIB-C9 M-C; S35-SEC-035). (5) Identity records are used only when they match the custodian's own offline checkpoint, and registered channels lie outside the deployment administrators' domain (L-b); the matrix sub-states (L-c), the resolution of a reconstruction hold (L-d), the title of screen V4.22 (L-e) and the custodian response target for enrolment notices are corrected, and the Cross-Origin-Opener-Policy header becomes S35-FEN-014 (L-f). The scenario suite gains AS-31 to AS-36, PC-11, PC-12, TM-31 to TM-35 and INV-17 to INV-20. (6) Every revised statement is recorded in the change register §13.1 with its direction: seven are strengthened; S35-SEC-011 and S35-SEC-014 are `bounded_by_directive` and S35-SEC-018 and S35-SEC-029 are `reconciled` (they adopt the hold rule that S35-SEC-011 already stated); each of these four names what it relaxes and its compensating controls and needs the Owner's acknowledgement at activation. No statement is removed, and the registry blocks `regression_baseline` and `candidate10_revisions` let the checker reject any other change. Every new statement is `proposed` with `tests: []` and NOT ACTIVE; SAI 3.3, SAI 3.4 and ACTIVE_SPEC.yaml are byte-identical. See the [change register](sai35/change-register.md) §13.

### 0.6.9 Amendment candidate.11 (amendment candidate, 2026-12-16)

`3.5.0-master-candidate.11` amends candidate.10, which the Owner approved on 2026-12-16 at commit `61708bc685c0eb070e7618264d687b6dabe31001` and which is active as the architectural basis (branch `sai-3.5-activation`, commit `80339c731a23c0478bf6af6a74c2ee45f8f78d6e`, ADR-0019); the registry block `amended_active_version` records it. The approved content is never edited in place (S35-GOV-015): this amendment is a new candidate on the `3.5.0-master-candidate.N` line of OD-19 (option A, its recorded default, S35-GOV-016), and it is NOT ACTIVE until an independent review and the Owner's own approval of this version and its commit. It answers only the Medium finding M-1 of the independent review LIB-C10 (97.25/100), which the Owner made a gate before L4 (authority lifecycle) implementation: during an investigation of the Owner key a key enrolled by the review-key enroller pinned by deployment configuration qualified as the second authoriser of dual control with no age or source limit, so a deployment administrator holding a stolen Owner key could pin a new enroller, enrol a reviewer key and pass dual control. (1) S35-SEC-034 applies the 30-day [PROPOSED VALUE] age and exposure condition, the value the Owner confirmed for OD-45, to every second-authoriser key whatever its enroller, and takes the time of an enrolment only from its entry in the external authority checkpoint log (S35-SEC-020), never from the database, the payload or the deployment configuration. (2) INV-19 covers keys of every enroller, AS-37 tests the attack, PC-12 and the scenario fixture name the log entries of R1 and E1, and Appendix E §1.7 (including the adversary table), §1.8, Appendix V and the glossary state the same rule; S35-SEC-024 counts thirty-eight scenarios. (3) Two statements are revised, both `strengthened`; none is added, deleted or weakened, and the G0 enrolment rules are unchanged. The other LIB-C10 findings (L-1 to L-4) are recorded in the change register §11.3 and stay open for the work before L4. See the [change register](sai35/change-register.md) §14.

### 0.7 Two kinds of validity

*Engineering validity*: code, tests, CI, mutation batteries and record integrity show that a rule is
enforced. *Scientific validity*: an independent evaluation shows that the system finds true causes,
avoids false ones, and that its findings hold up. Engineering validity is necessary and never
sufficient. Every document and report keeps the two apart (S35-GOV-004).

## 1. Navigation map

| Appendix | Document | Authority | Holds |
|---|---|---|---|
| A | [lifecycle.md](sai35/lifecycle.md) | normative | end-to-end research lifecycle: stages, inputs, outputs, checkpoints, campaign state machine |
| B | [architecture-end-to-end.md](sai35/architecture-end-to-end.md) | normative | components and responsibility boundaries, planes, trust boundaries, reuse of existing code |
| C | [records-and-states.md](sai35/records-and-states.md) | normative | scientific records, schemas, persistent state, every state machine |
| D | [provenance-novelty-independence.md](sai35/provenance-novelty-independence.md) | normative | provenance, novelty classes and prior-art coverage, evidence independence, contamination defenses |
| E | [governance-security.md](sai35/governance-security.md) | normative | identities, human authorization, autonomy levels, research envelope, permissions, cost governance, Owner authority |
| F | [ux-reports-glossary.md](sai35/ux-reports-glossary.md) | normative | researcher experience, report structure, bilingual glossary |
| G | [deployment-autonomy.md](sai35/deployment-autonomy.md) | normative | deployment architecture, production autonomy without external coding agents and its acceptance check |
| H | [roadmap.md](sai35/roadmap.md) | normative | dependency-aware phases from the current G0 state to the complete product, gates and Owner gates |
| I | [acceptance-gd.md](sai35/acceptance-gd.md) | normative | G0–G9 and G-D relationship, G-D levels, permitted claims, scoring rules |
| J | [matched-budget-protocol.md](sai35/matched-budget-protocol.md) | normative | A/B/C comparison: arms, matching, hidden worlds, metrics, statistics, contamination, stopping |
| K | [traceability.md](sai35/traceability.md) | normative | requirement → component → test → gate → phase matrix |
| L | [implementation-status.md](sai35/implementation-status.md) | informative | per-requirement status with evidence paths and commits |
| M | [compatibility.md](sai35/compatibility.md) | normative | inherited SAI 3.3 and SAI 3.4 obligation families, what SAI 3.5 adds, no-weakening analysis |
| N | [activation-proposal.md](sai35/activation-proposal.md) | informative | the proposal for how SAI 3.5 could become the active master specification |
| O | [decisions-and-review.md](sai35/decisions-and-review.md) | informative | Owner decisions, risks, self-review, OD-10 resolution proposal |
| P | [open-spec-issues.md](sai35/open-spec-issues.md) | informative | open SAI 3.5 spec issues |
| Q | [requirement-audit.md](sai35/requirement-audit.md) | informative | individual audit of the retired D-001…D-046 |
| R | [change-register.md](sai35/change-register.md) | informative | old → new identifiers, new requirements, identifier scheme, candidate.2 revisions |
| S | [mechanism-distinguishability.md](sai35/mechanism-distinguishability.md) | normative | mechanism identity, pairwise distinguishability, certified diversity bounds, scoring and novelty against prior art, catalog adequacy, counterexamples |
| T | [semantic-consistency-report.md](sai35/semantic-consistency-report.md) | informative | requirement-by-requirement semantic consistency audit of candidate.2 |
| U | [scientific-metrics.md](sai35/scientific-metrics.md) | normative | scientific convergence metrics: definitions, 9 metrics, proposed targets and sample sizes (English since candidate.8; S35-ISSUE-28 resolved) |
| V | [product-experience-engineering.md](sai35/product-experience-engineering.md) | normative | product positioning, user experience, screen cards, front-end and back-end engineering, non-functional requirements and quality assurance (English since candidate.8; S35-ISSUE-28 resolved) |

Machine-readable and tooling: [normative-statements.yaml](sai35/normative-statements.yaml)
(normative registry), [check_candidate.py](sai35/check_candidate.py) (document checker),
[semantic_reference.py](sai35/semantic_reference.py) (executable definitions and counterexamples),
[check_sai34_boundary_without_candidate.py](sai35/check_sai34_boundary_without_candidate.py) and
[candidate-paths.txt](sai35/candidate-paths.txt) (OD-10 proposal A'). Decision records:
[ADR-0017](../adr/ADR-0017-sai35-master-specification-scope.md) (master scope and the OD-10
proposal) and [ADR-0016](../adr/ADR-0016-sai35-discovery-candidate.md) (superseded in part).
Historical: [SAI_3.5_Discovery_Candidate.md](SAI_3.5_Discovery_Candidate.md).

## 2. Vision and scientific success criteria

### 2.1 The product

> **Pending OD-19 and OD-29 (S35-ISSUE-25).** S35-GOV-002 keeps its candidate.5 text and is in force. Candidate.7 proposed rewriting it so that the product is a domain-agnostic research engine whose first domain is silicon photonics; since candidate.8 that proposal is held, without effect, in §2.2.1 and OD-29. Until OD-19 and OD-29 are decided, the title of this document is a working title and this section describes a long-term research target and not the present product, and neither is used for external positioning; the glossary entry "autonomous AI scientist" of [Appendix F](sai35/ux-reports-glossary.md) carries the same note. Until OD-29 is decided, external and design-partner positioning uses only the one-sentence positioning of [Appendix V](sai35/product-experience-engineering.md) §V1.1 (OD-29 default, candidate.9).

SiPh Lab is an **autonomous AI scientist for silicon photonics**. Inside a research envelope the
Owner has approved, it finds research problems worth solving, proposes mechanistically distinct and
falsifiable explanations, builds and runs the physical models and experiments that tell them apart,
reframes the research when its assumptions fail, hands every conclusion to an independent
confirmation authority, and reports what it found and what it could not establish, in Traditional
Chinese and English, reproducibly. It is not a literature summarizer, a chatbot, a simulation
launcher or a hypothesis-review assistant (S35-GOV-003).

This is a target. Today none of the capabilities below is demonstrated in the product (§2.5).

### 2.2 The twelve capabilities

| ID | Capability (final target) | Counts as present only when | Requirements | Evidence gates | Demonstrated today |
|---|---|---|---|---|---|
| CAP-01 | Discover valuable research problems, anomalies, contradictions and knowledge gaps | a ResearchProblem with origin, provenance and a recorded valuation is created from canonical records without a human posing the question | S35-PROB-001, S35-PROB-002, S35-PROB-003, S35-PROB-004 | G-D1, G-D2 | no |
| CAP-02 | Generate genuinely novel, mechanistically distinguishable, falsifiable hypotheses | an admitted hypothesis has a mechanism, a typed CONTRADICTS prediction, certified distinguishability from every held mechanism under the experiment set, and a novelty class bounded by prior-art coverage | S35-HYP-002, S35-HYP-004, S35-MECH-001, S35-NOV-001, S35-NOV-002, S35-NOV-003 | G-D2, G-D3 | no |
| CAP-03 | Explore alternative physical mechanisms and expand the effective search space | after failure, residual structure or inadequacy of every held mechanism, certified-distinguishable new mechanisms are registered in a recorded order, never-considered families are listed, and no inadequate mechanism is endorsed | S35-MECH-001, S35-MECH-002 | G-D1, G-D2 | no |
| CAP-04 | Research Reframing when assumptions, observables, models or hypotheses fail | a typed, append-only Reframing with trigger and kind starts a new lineage while the full failure history stays visible and in the denominators | S35-REF-001, S35-REF-002, S35-REF-003 | G-D1, G-D2, G-D3 | no |
| CAP-05 | Independently evaluate competing explanations and select discriminating experiments | rivals are closed and evaluated by a separate Validation identity, and the next experiment maximizes class discrimination per cost | S35-SEL-001, S35-SEL-002, S35-LOOP-001 | G6, G-D1, G-D2, G-D3 | no |
| CAP-06 | Construct physical models from scratch through governed typed scientific operations | a qualified model family is built in a blank workspace from a PhysicalModelSpec by catalog operations only, with independent readback | S35-MOD-001, S35-MOD-002, S35-MOD-003 | G1, G9 | no |
| CAP-07 | Autonomously execute licensed Lumerical CHARGE, MODE, FDTD and INTERCONNECT through internal workers | a licensed run on a qualified internal worker under authorization, reservation and fencing records checkout, release and raw outputs | S35-SIM-001, S35-SIM-002, S35-SIM-003 | G2, G7-SITE, G8 | no |
| CAP-08 | Parameter sweeps, convergence studies, uncertainty analysis, model refinement and independent physical validation | registered sweeps, per-observable convergence before discrimination, per-source uncertainty, bounded refinement and independent references | S35-VAL-001, S35-VAL-002, S35-VAL-003, S35-VAL-004, S35-VAL-005 | G3, G4, G5 | no |
| CAP-09 | A continuous Discovery–Validation feedback loop with immutable evidence and independent causal confirmation | validation outcomes return as FeedbackRecords, evidence is append-only and prospective, and only the Causal Warrant Gate confirms | S35-HYP-001, S35-HYP-003, S35-LOOP-001, S35-LOOP-002, S35-LOOP-003, S35-EVI-001, S35-CWG-001, S35-CWG-002, S35-REG-001, S35-REG-004 | G6, G-D1, G-D2, G-D3, G-D4 | no |
| CAP-10 | Reproducible, traceable, bilingual (zh-TW/en) reports with explicit uncertainty and limitations | a report in both languages with parity, a re-derivable bundle, glossary terms and per-source uncertainty | S35-RPT-001, S35-RPT-002, S35-RPT-003, S35-RPT-004, S35-VAL-003 | G0, G9 | no |
| CAP-11 | The complete production research workflow without external coding agents | a deployment-equivalent run from blank workspace to report with zero coding-agent invocations, closed by a validated outcome or an explicit stop | S35-AUTO-001, S35-AUTO-002, S35-AUTO-003, S35-GOV-003, S35-LIFE-001, S35-LIFE-002, S35-LIFE-003 | G9 | no |
| CAP-12 | Project isolation, identity, permissions, safety, provenance, cost limits, Owner authority and scientific governance | least-privilege identities, project scope, envelopes and autonomy levels, Owner gates and stop, provenance and contamination defenses, realized-cost ceilings | S35-SEC-001, S35-SEC-002, S35-SEC-003, S35-SEC-004, S35-SEC-005, S35-SEC-006, S35-COST-001, S35-COST-002, S35-EVI-002, S35-EVI-003, S35-EVI-004, S35-REG-002, S35-REG-003 | G0, G8 | no |

### 2.2.1 Capabilities and L stages (candidate.7)

S35-GOV-002 keeps its candidate.5 text and acceptance and is in force. Candidate.7 proposed a replacement that would make CAP-01 to CAP-12 long-term research targets of the silicon-photonics vertical and the L-R research line; whether that replacement is a relaxation is Owner decision OD-29, decided row by row from the table below under S35-GOV-009. Until OD-29 is decided the proposed text below has no effect and is not a statement of this specification. The table only states at which stage of the commercial route (S35-COM-002) each capability would be accepted; it removes no requirement or gate.

> **Proposed text for S35-GOV-002 (OD-29; not in force).** LIB's product is a domain-agnostic research engine whose first domain is silicon photonics (S35-COM-001). CAP-01 to CAP-12 of §2 are kept as long-term research targets of the silicon-photonics vertical and the L-R research line; each is still defined by the S35 requirements it lists and evidenced only by the gates it lists, and §2.2.1 states the L stage of each. This is a target, not the present state: a capability is claimed only on the evidence recorded in implementation-status.md. *Proposed acceptance:* the checker finds 12 capability rows in §2, each listing at least one registered requirement and one gate and agreeing with the registry's capability list; §2.2.1 gives an L stage for every CAP with the same gates as the registry; the claim audit of S35-GOV-004 finds no capability described as present without an evidence path.

| CAP | L stage | Gates still bound (as in the table above) | Note |
|---|---|---|---|
| CAP-01 | L-R | G-D1, G-D2 | Discovery research line |
| CAP-02 | L-R | G-D2, G-D3 | Discovery research line |
| CAP-03 | L-R | G-D1, G-D2 | Discovery research line |
| CAP-04 | L-R | G-D1, G-D2, G-D3 | Discovery research line |
| CAP-05 | L5 (G6) + L-R | G6, G-D1, G-D2, G-D3 | G6 on the product line; G-D on the research line |
| CAP-06 | L3 (G1) + L5 (G9) | G1, G9 | pre-licence modelling in L3 |
| CAP-07 | L3 | G2, G7-SITE, G8 | licensed simulation |
| CAP-08 | L3 (G3) + L5 (G4, G5) | G3, G4, G5 | physical validation in L5 |
| CAP-09 | L5 (G6) + L-R | G6, G-D1, G-D2, G-D3, G-D4 | causal confirmation still only through the Causal Warrant Gate |
| CAP-10 | L1/L2 (G0) + L5 (G9) | G0, G9 | bilingual reports |
| CAP-11 | L4 (P35-4) + L5 (G9) | G9 | product workflow |
| CAP-12 | L1/L2 (G0) + L3 (G8) | G0, G8 | identity and governance |

### 2.3 Scientific success criteria

Success is claimed only per scope (benchmark or case set, model family, product commit, model
identifiers, environment) and only at the level an independent party has verified.

| Level of success | Requires | Then one may say (scope only) |
|---|---|---|
| Specified | this candidate reviewed by the Independent Chief Auditor | "Discovery is specified and under development." |
| Engineered | the requirement's acceptance tests pass in CI on the integration line | "The rule is enforced in software." Engineering validity only |
| Research workflow accepted | SAI 3.4 G0 accepted by the Owner after independent audit | "The governed real-model research workflow is accepted for this configuration." Not discovery |
| Discovery shown in synthetic worlds | G-D1 PASS by the independent evaluator on evaluator-generated hidden worlds | the G-D1 sentence of [acceptance-gd.md](sai35/acceptance-gd.md) §3; never "discovers real physics" |
| Retrospective literature discovery | G-D2 PASS | the G-D2 sentence; not prospective, not physically true |
| Prospective simulation discovery | G-D3 PASS, with G1, G2, G3, G7-SITE and licensed G8 for the model family | the G-D3 sentence; not physical discovery |
| **Final product target for a scope** | G-D4 PASS for the scope; G0–G9 accepted for the configuration and model family; arm C beats arm B and is not matched by arm A under [the protocol](sai35/matched-budget-protocol.md); the Owner accepts readiness | "It prospectively proposed a mechanism that independent physical experiments confirmed through the Causal Warrant Gate." `READY_FOR_REAL_RESEARCH` changes only by Owner decision |

A single finding is scientifically acceptable only when it is a stage-3 claim confirmed by the
Causal Warrant Gate (S35-CWG-001), with its novelty class bounded by prior-art coverage
(S35-NOV-001, S35-NOV-002), per-source uncertainty (S35-VAL-003), independent physical validation if
it is a physical claim (S35-VAL-005), and a reproducible bundle (S35-RPT-002).

### 2.4 Non-goals

SAI 3.5 does not claim that the system can discover anything today; set `READY_FOR_REAL_RESEARCH`
to true; pass G0 or any of G0–G9; activate itself; replace an Owner gate, a signed review or the
Causal Warrant Gate with automation; treat simulation agreement as physical truth or hypothesis
count as diversity; promise a timeline, success rate or accuracy; require a named LLM vendor or a
paid service; or add runtime code, migrations, tests or dependencies in this delivery.

### 2.5 Where things stand (2026-11-04)

G0 is NOT PASSED. The SAI 3.4 integration line (`a38ad63`) holds the governed research workflow, the
Causal Warrant Gate V1.1, accounts and a deterministic Lumerical mock. The unintegrated G0 line
(`f41758c`) adds prospective-evidence rules, signed verification authorizations, local-endpoint
metering and blind-evaluation tooling; the forged-authorization read-path bypass an auditor found
there is fixed on the unmerged branch `g0-authorization-read-path-closure`, pending independent
audit. The unintegrated discovery line (`118a4ac`) holds an offline Discovery Loop prototype whose
synthetic result (0.89 correct outcomes for the discovery arm) is engineering evidence only: the
worlds share an author with the engine, its baseline B0 is a deterministic stand-in rather than an
LLM, and its B1 re-implements the loop policy rather than running the real LIB. A protocol and
tooling for an independent hidden-world evaluation are on `discovery-independent-evaluation` @ `d7ec9f2` (pushed, not reviewed); its
offline results are again same-author engineering evidence, and they show the discovery arm
force-fitting when the true mechanism family is missing from its vocabulary (0.40 force-fit at
budget 12) and spending about four times the realized cost of B1. No
licensed simulation, model construction or physical validation exists.

Engineering branches of 2026-11-04 (pushed, unmerged, not independently reviewed):
`claude/lib-implementation-agent-47evs0-g0` @ `47451e1` (from `367163b`) re-checks every SUPPORTS a
stored belief decision counted, closing a second forged-authorization path through the belief
projection, and records an open, higher-severity finding (the services' database role can register
transition policies) that needs an Owner privilege decision; G0 stays NOT PASSED.
`claude/lib-implementation-agent-47evs0-discovery` @ `0928602` (from `d7ec9f2`) adds an offline
adequacy-before-endorsement safety gate over the frozen Discovery engine (S35-MECH-002 as revised):
on the same-author held-out worlds the force-fit rate falls from 0.40 to 0.046 at budget 12 and from
0.47 to 0.026 at budget 24, at the cost of in-catalog accuracy at budget 12 (0.908 to 0.637). Both
are engineering evidence only.

Second round (2026-11-04 to 2026-11-08, pushed, unmerged, not independently reviewed):
`claude/lib-implementation-agent-47evs0-g0-f2` @ `24fae8b` (from `47451e1`) closes finding F2 with
owner-only TransitionPolicy registration (approved by the Owner on 2026-11-04): the services' role
loses write privileges on `transition_policies` and migration `011x` refuses any non-owner insert;
G0 stays NOT PASSED. `claude/lib-implementation-agent-47evs0-discovery-v11` @ `ed442bb` (from
`0928602`, design frozen at `53bd2a9`) closes a refit coverage bypass found in v1.0 and adds
pre-registered per-experiment checks; on newly generated held-out worlds force-fits are 4/195 at
budget 12 (v1.0: 6) with correct in-catalog identifications 156/240 (v1.0: 160), both differences
inside their intervals; equal caps, not matched realized cost.

Third round (2026-11-08 to 2026-11-11, pushed, unmerged, not independently reviewed):
`claude/lib-implementation-agent-47evs0-g0-trust` @ `e2872de` (from `24fae8b`) makes diagnostic
declaration sets owner-only (migration `011y`; pending Owner approval of the privilege change),
makes the belief projection refuse transitions under policies the installed code does not declare
(`UNDECLARED_POLICY`) and decisions whose snapshot differs from the stored relations, condition
matches or attestations (`EVIDENCE_UNVERIFIED`); decisions and events stay writable by the services'
role, and stored-but-fabricated measurements (A12) stay open; G0 stays NOT PASSED.
`claude/lib-implementation-agent-47evs0-discovery-v12` @ `e778cc4` (from `ed442bb`, design frozen at
`50549e2`) is the first arm scored under candidate.4 with an evaluator-owned prediction ledger: on new
held-out worlds with the family left in it reaches 195/240 SUPPORTED exact identifications at budget
12 (v1.1's own unregistered answers: 155), and with the family removed 57/195 validated new
mechanisms (rediscovery inside a same-author grammar) against 3/195 SUPPORTED errors; it loses every
noise-only benchmark world and has more force-fits than v1.1 at budget 8 (6 vs 0). Under
candidate.4 the engine, v1.0 and v1.1 have no SUPPORTED answer at all. Equal caps, not matched
realized cost. The ledger accepted the arm's own uncertainty and alternatives (corrected in
candidate.5), so these SUPPORTED figures are not evaluator-controlled; v1.1 stays the offline safety
baseline (Owner instruction of 2026-11-11) until a replacement is independently justified.

Fourth round (2026-11-11 to 2026-11-20, pushed, unmerged, not independently reviewed):
`claude/lib-implementation-agent-47evs0-g0-boundary4` @ `5dc4d59` (from `e2872de`) routes belief
decisions and events through a SECURITY DEFINER write gate (migration `011z`) that refuses omitted
conflicts, ungated independence counts and writer-supplied times; adds an irreversible owner
quarantine for legacy rows (`012t`), marks events the projection does not count (R15), and makes
review-queue policies owner-only (`010d`). Until the Owner approves the two REVOKE commits
`6b52521` and `b90e975`, the services' role can still write those tables directly; fabricated
measurements (T-1) stay open; G0 stays NOT PASSED.
`claude/lib-implementation-agent-47evs0-discovery-v13` @ `c022f3a` (from `e778cc4`, design frozen at
`b46c397`) reproduces the candidate.4 ledger flaw on v1.2 and replaces the ledger with one the
evaluator owns and computes, with every arm in a separate process; v1.2 re-scored this way loses
SUPPORTED answers (control at cap 24: 149 to 125). v1.2's noise-only losses came from rival tests
that could never qualify and a null that was never reconsidered; v1.3 reaches 9/15 and 14/15
noise-only worlds at caps 24 and 48. On v1.1's own face-value terms v1.3 does not beat v1.1 overall
(cost-matched benchmark at about 11 units: -0.10 [-0.18, -0.02]). The design was re-frozen twice
after held-out numbers were seen, so its held-out result is not clean. v1.1 stays the offline safety
baseline.

Fifth round (2026-11-21, pushed, unmerged, not independently reviewed):
`claude/lib-implementation-agent-47evs0-g0-boundary5` @ `b7f046e` (from `5dc4d59`) found that the
owner quarantine was honoured by the Python projection but not by the SQL confirmation rule, the
root-cause and warrant checks, the competing-set count or the write gate, and that the stored
external-snapshot quarantine reached no reader; migration `005f` gives one SQL definition of a
counted belief event that SQL and Python both read, checked over all 512 quarantine combinations
against an independent oracle. Review expiry now uses the database clock (`010e`). A measurement
provenance prototype (`003f`: owner-enrolled Ed25519 runner keys, database-issued nonces, signed
raw-data digests, fail-closed verification in the relation reader) closes the fabricated-measurement
attack only for enrolled instruments; no real runner exists, SQL readers cannot verify signatures,
and REVOKE `11a396b` needs Owner approval; G0 stays NOT PASSED.
`claude/lib-implementation-agent-47evs0-discovery-v14` @ `0eac9b3` (design frozen at `bff315f`, held-out
seeds derived from that commit after it was pushed, run once) shows that v1.3's mean-cost labels hid
per-world cost differences of up to 24 units (Appendix J §3.3 already requires per-case checkpoint
accounting) and replaces them with per-world matching. Every residual v1.3 SUPPORTED error came from
closing a rival by separation although the rival's own prediction passed the same runs; v1.4 closes a
rival only by a failed prediction and also treats adequate grammar shapes as rivals. On fresh
held-out worlds v1.4 makes no SUPPORTED error (0 of 2,464 runs; v1.3 by its own rule: 11), but at
matched cost it is correct less often than v1.1 in the control and benchmark settings (e.g. control
anchor 16: -0.43 [-0.52, -0.34]). v1.1 stays the offline safety baseline. A separately briefed AI
author sealed 58 hidden physical-mechanism worlds (`claude/lib-implementation-agent-47evs0-hidden-cases`
@ `3d54297`); they have not been run. Details: [implementation status](sai35/implementation-status.md).

## 3. Normative requirements

The 239 requirements below are grouped in 30 areas (candidate.7 adds 138 in §3.1, §3.11, §3.18 and §3.22–§3.30; candidate.8 adds 10 in §3.18 and §3.26; candidate.9 adds 9 in §3.18 and §3.26; candidate.10 adds 5 in §3.18 and §3.27). Each names its acceptance test; the
[traceability matrix](sai35/traceability.md) gives its owner component, gates, phase and status, and
[compatibility.md](sai35/compatibility.md) its inherited links.

### 3.1 Governance of this specification (GOV)

<!-- statement: gov.precedence -->
**S35-GOV-001 MUST** — SAI 3.5 inherits every SAI 3.3 obligation (P1–P28, the 60 requirements and
their tests, the HARD-LOCKs) and every SAI 3.4 obligation (ASM-001–018, G0–G9, Owner decisions
D-01–D-08, security decisions A3, A9 and A12) unchanged. Until SAI 3.5 is activated, the inherited
text wins on any conflict. No S35 statement may weaken, replace, reinterpret or reorder an inherited
MUST, gate or Owner gate. A conflict found later is recorded as an S35 spec issue in
open-spec-issues.md and stops the affected slice (AGT-015); it is never resolved by assuming that
the newer text wins. *Acceptance (T-S35-GOV-001, deterministic):* the candidate checker proves every
SAI 3.3/3.4 file and ACTIVE_SPEC.yaml byte-identical to a38ad63 with no exception and rejects a
one-byte mutation; compatibility.md lists every inherited obligation family with a no-weakening
verdict; every recorded conflict has an open spec issue.

<!-- statement: gov.product_target -->
**S35-GOV-002 MUST** — The product target of SiPh Lab (LIB) is an autonomous AI scientist for
silicon photonics with the twelve capabilities CAP-01 to CAP-12 of §2, each defined operationally by
the S35 requirements it lists and evidenced only by the gates it names. This is a target, not a
description of the current system: no capability may be described as present beyond the evidence
recorded in implementation-status.md. *Acceptance (T-S35-GOV-002, deterministic):* the checker finds
all twelve capability rows in §2, each naming at least one registered requirement and at least one
gate, and the registry's capability list matches; the claim audit of S35-GOV-004 finds no capability
described as present without an evidence path.

<!-- statement: gov.product_category -->
**S35-GOV-003 MUST** — LIB is a research agent, not a literature summarizer, chatbot, simulation
launcher or hypothesis-review assistant. A campaign is a completed experimental campaign only when
the system has itself selected, registered and run at least one discriminating test and the campaign
ends in a validated outcome state (a claim CONFIRMED through the Causal Warrant Gate, or a
hypothesis CONTRADICTED or INCONCLUSIVE under a registered test). A campaign that ends in an
explicit INSUFFICIENT_VALIDATION or STOPPED record, including one stopped safely before any
experiment ran, is a valid operational termination but not a completed experimental campaign, and it
is never a discovery; a scientifically accepted discovery further needs a stage-3 claim under
S35-CWG-001 and S35-CWG-002 and the conditions of §2.3. A workflow that ends at a summary, an
answer, a launched run or a list of hypotheses for a human to review does not meet the product
target. *Acceptance (T-S35-GOV-003, empirical):* on the frozen G9 and G-D1 case sets, every campaign
is classified on the three termination dimensions of lifecycle.md §3.1; every campaign counted as
completed carries at least one registered test the system selected and ran and ends in a validated
outcome state; a campaign stopped before any experiment is counted as a valid operational
termination with experimental completion NOT_PERFORMED and never as completed or as a discovery; a
campaign that ends with only a summary, an answer, a launched run or an unreviewed hypothesis list
is scored as not meeting the target.

<!-- statement: gov.claim_discipline -->
**S35-GOV-004 MUST** — No document, interface, report, status file or release note may claim a
capability beyond verified evidence: an evidence path at a named commit and, for discovery
capability, the highest G-D level an independent evaluator has passed for the stated scope.
Engineering results (tests, CI, mutation batteries, deterministic or synthetic benchmarks) are
reported as engineering validity and never as scientific validity; success on a synthetic benchmark
is never reported as validation of real discovery. *Acceptance (T-S35-GOV-004, deterministic):* the
candidate checker rejects its listed forbidden claims (readiness set to true, G0 marked as passed,
SAI 3.5 marked as active) in every SAI 3.5 document; before activation, a claim audit of UI strings,
reports and status files lists every capability statement with its evidence path and G-D level and
finds none without.

<!-- statement: gov.not_active -->
**S35-GOV-005 MUST** — SAI 3.5 is CANDIDATE — NOT ACTIVE until an Independent Chief Auditor has
reviewed it and the Owner has explicitly approved its activation (OD-16) by the steps of
activation-proposal.md. Until then ACTIVE_SPEC.yaml, the SAI 3.3 executable profile and the SAI 3.4
phased registry stay unchanged, and no runtime code, test, report or status may cite an S35
requirement as an active obligation or as satisfied. *Acceptance (T-S35-GOV-005, deterministic):*
the checker verifies registry status CANDIDATE and activation_status NOT_ACTIVE, the master status
line, the ACTIVE_SPEC.yaml values and hash, and that no S35 identifier appears in src/, tests/,
docs/normative_statements.yaml or docs/milestones.yaml.

<!-- statement: gov.amendment_classes -->
**S35-GOV-006 MUST** — Every new statement carries exactly one amendment class: proposed-specification, approved-architecture-specification, enabled-executable-requirement, deferred-requirement or experimental-science-candidate. The class states only where the content's approval comes from; the statement text remains a draft until the Owner approves this candidate. *Acceptance (T-S35-GOV-006, deterministic):* The checker rejects a statement with no class or with a class outside the five; no statement of this candidate is classed enabled-executable-requirement.

<!-- statement: gov.no_auto_activation -->
**S35-GOV-007 MUST** — Publishing or merging any SAI candidate never activates a new scientific mechanism, Discovery candidate or runtime requirement. Activation follows only the procedure of activation-proposal.md and requires the Owner to state the version and the commit. *Acceptance (T-S35-GOV-007, deterministic):* ACTIVE_SPEC.yaml and the 3.3 and 3.4 files are byte-identical; docs/normative_statements.yaml and docs/milestones.yaml contain no S35 identifier; changing one byte makes the checker fail.

<!-- statement: gov.history_preserved -->
**S35-GOV-008 MUST** — Every approved historical SAI version and its hash, every superseded or rejected candidate with its content hash and the location of its review reports and scores, and every negative result are kept. History is never deleted or rewritten and nothing is force-pushed. Withdrawing an activation uses a new commit only. *Acceptance (T-S35-GOV-008, deterministic):* The hashes of the listed historical specification files equal the registered values; the checker fails when a historical SAI file is deleted or changed; the registry lists every superseded candidate with its version, a SHA-256 of 64 hex digits and the location of its review reports, and removing one or blanking its hash makes the checker fail.

<!-- statement: gov.no_retroactive_relaxation -->
**S35-GOV-009 MUST** — G0 or any scientific acceptance is never relaxed without an amendment approved by the Owner. A threshold is never lowered or rewritten after results have been seen. *Acceptance (T-S35-GOV-009, review):* Review: an independent lead reviewer reviews every amendment that changes an acceptance condition. It passes only if all hold: (1) the amendment states a relaxation verdict for each statement; (2) every verdict of relaxation or possible relaxation has a written Owner approval; (3) no threshold was lowered or rewritten after results were seen; (4) the verdicts and approvals can be found from change-register.md.

<!-- statement: gov.amendment_record -->
**S35-GOV-010 MUST** — Every substantive amendment records: previous version, proposed change, rationale and evidence, affected requirements and interfaces, compatibility and migration impact, affected tests and acceptance, and Owner approval and activation status. *Acceptance (T-S35-GOV-010, deterministic):* Every amendment section of change-register.md has these 7 fields; the checker fails when one is missing.

<!-- statement: gov.state_entry -->
**S35-GOV-011 MUST** — The repository has a single dynamic state entry covering 14 state items. Every entry is marked verified, developer-reported, assumption, proposed or unknown. PASS is never written without evidence. Requirement lists and test counts are cited from generated records rather than copied by hand. The entry is updated after every implementation, research, review, integration or Owner decision. The state entry is descriptive: it records what is, never what must be; it creates, changes or overrides no requirement, decision or acceptance condition, and where it disagrees with the specification the specification prevails and the disagreement is recorded as a specification issue. *Acceptance (T-S35-GOV-011, deterministic):* The entry file exists and has 14 sections; every entry carries one of the five marks; a PASS without an evidence link makes the check fail; a scan of the entry finds no statement paragraph (an identifier followed by MUST) and no requirement identifier that the registry lacks.

<!-- statement: gov.improvement_protocol -->
**S35-GOV-012 MUST** — Improvement proposals use 8 states: Hypothesis, Proposed, Under evaluation, Validated, Rejected, Deferred, Approved for implementation, Implemented and verified. A rejected proposal keeps the tested version and environment, the original hypothesis, the evaluation conditions, the baseline comparison, the observed results, the reason for rejection, the remaining uncertainty and the conditions for re-evaluation. A failed experiment is not rerun without a new hypothesis or changed conditions. An improvement proposal never changes the active SAI by itself. *Acceptance (T-S35-GOV-012, review):* Review: an independent reviewer reviews every Rejected record. It passes only if all hold: (1) every record has all 8 fields; (2) every rerun states its new hypothesis or changed condition; (3) no improvement proposal changed the active SAI directly.

<!-- statement: gov.onboarding -->
**S35-GOV-013 MUST** — A new agent proceeds in order: read the active SAI and its normative references, starting from the entry point and the line map of S35-GOV-017; read the state entry; verify branches and SHAs with git; check pending Owner decisions and write ownership; read the relevant code, tests and evidence; identify the next authorised action. A conversation summary is not a specification. When the repository and the state entry disagree, the agent reports it and reconciles them with evidence. *Acceptance (T-S35-GOV-013, review):* Review: an independent reviewer has a new agent with no conversation history read only the repository and answer three questions: the active specification, the current phase and the next authorised action. It passes only if all three answers agree with the state entry and git; the questions and answers are archived.

<!-- statement: gov.unavailable_evidence -->
**S35-GOV-014 MUST** — A CI result that was not actually obtained is never recorded as verified. When the environment lacks Chromium, a required browser test is recorded as BLOCKED; it is not skipped and not replaced by a weaker test, and it runs on an authorised CI that has Chromium. *Acceptance (T-S35-GOV-014, review):* Review: an independent reviewer reviews every CI conclusion in the state entry and in reports. It passes only if all hold: (1) every CI conclusion marked verified links obtainable run evidence; (2) required browser tests are marked BLOCKED when Chromium is missing; (3) no weaker test was substituted.

<!-- statement: gov.activation_binding -->
**S35-GOV-015 MUST** — An Owner approval of an SAI version, whether of activation or of a final activation candidate, is valid only for the exact content it names: the version string; the full 40-hex-digit commit SHA of the specification line or, when the candidate cannot be pushed, the SHA-256 root hash of a specification bundle manifest together with the full base commit SHA and the SHA-256 of the patch; and the SHA-256 of every normative reference listed in the registry's `activation_binding.normative_references`. A branch name, tag, version label, the word latest or a short SHA never identifies an approved candidate. Any byte change to a bound file after the approval voids that approval; a corrected candidate gets a new version and needs a new approval. The approval record also names the review reports and scores it relied on and the state of the decision register at approval. *Acceptance (T-S35-GOV-015, deterministic):* The checker finds the registry block `activation_binding` with `candidate_stage` FINAL_ACTIVATION_CANDIDATE or CANDIDATE, `approval` PENDING, `approved_commit` and `approved_bundle_root` null while NOT_ACTIVE, `required_fields` naming version, commit_sha, bundle_root_sha256, base_commit_sha, patch_sha256 and reference_sha256, and `normative_references` equal to the master, every registered document, the registry and the checker; mutations that set an approved commit while NOT_ACTIVE, drop a normative reference, or put a branch name or short SHA in a commit field are rejected; for a bundle, recomputing every SHA-256 of its MANIFEST.sha256 and the SHA-256 of the manifest itself reproduces the recorded root hash, and changing one byte of any listed file makes the verification fail.

<!-- statement: gov.pending_decisions_not_binding -->
**S35-GOV-016 MUST** — Activating a specification decides no Owner decision and no specification issue. Every OD and S35-ISSUE that is OPEN at activation stays OPEN, and its recorded default before the decision keeps applying; an option recommended in the candidate never becomes binding through activation. Before activation every open conflict between this specification and Appendix E, Appendix F, SAI 3.3, SAI 3.4 or the code baseline is either resolved by a recorded Owner decision or named by identifier in the approval record as explicitly deferred, with the default that applies and a review date; an open conflict missing from that list blocks activation. *Acceptance (T-S35-GOV-016, deterministic):* The checker requires every Owner decision row of decisions-and-review.md to have five cells, a non-empty default column (the third cell, not a dash) and the status OPEN while NOT_ACTIVE, and every issue of `open_spec_issues` to have a row in open-spec-issues.md; the activation procedure of activation-proposal.md §6 lists the deferral record as a required input of the approval; a mutation that blanks the default of one decision row is rejected.

<!-- statement: gov.lines_and_entry_point -->
**S35-GOV-017 MUST** — The registry block `lines` and §0.6.5 of the master name the role and full commit SHA of each branch as of the freeze of this candidate: the entry point (`docs/spec/ACTIVE_SPEC.yaml` on the integration line `integration-integrity-accounts`); the specification line, which alone may carry SAI 3.5 candidate text; the implementation lines (G0 boundary, Discovery and evaluation branches), which carry code and evidence but never normative text; and the stale or historical branches (`sai-3.5-master-specification` at candidate.1, `sai-3.5-discovery-candidate`, and `main`, which predates ACTIVE_SPEC.yaml). A new agent starts only from the entry point and the line map; it never treats a branch head, a stale specification branch, an implementation line's documents or a conversation summary as the active specification, and it verifies with git every SHA it relies on. Implementation baselines are named by full SHA, never by branch name alone. *Acceptance (T-S35-GOV-017, deterministic):* The checker requires the registry block `lines` to name the entry point with path docs/spec/ACTIVE_SPEC.yaml at the base revision, exactly one specification base, each implementation line and each stale branch with a 40-hex-digit SHA, and a reason for each stale branch, and requires §0.6.5 of the master to list every one of those branches with its SHA; mutations that add a second specification base, shorten a SHA or drop a stale branch from §0.6.5 are rejected.

<!-- statement: gov.activation_scope -->
**S35-GOV-018 MUST** — Approving or activating an SAI version accepts the quality of the specification only. It is not implementation acceptance, scientific readiness or commercial readiness; it completes no requirement and passes no gate (G0 to G9, G-D, L0-GATE to L5-GATE, LR-GATE); it does not change the G0 or the Discovery acceptance protocol, which change only through a separate scientific amendment that the Owner explicitly approves; and it authorises no implementation completion, experimental mechanism activation, production deployment or integration into main. Publishing the documentation authorises none of these either. *Acceptance (T-S35-GOV-018, deterministic):* The checker requires the owner direction OWNER-DIRECTIVE-20261213 to list under does_not_authorize implementation_acceptance, scientific_readiness, commercial_readiness, gate_pass, g0_protocol_change, discovery_protocol_change, experimental_mechanism_activation, production_deployment and main_integration; it compares the frozen digests of acceptance-gd.md and matched-budget-protocol.md, taken with the version string masked, with the registered values, so that any change other than the version string fails; the status counts of the 77 candidate.5 statements equal those of the base; mutations that drop one item or change one word of acceptance-gd.md are rejected.

### 3.2 Research lifecycle (LIFE)

<!-- statement: life.persisted_stages -->
**S35-LIFE-001 MUST** — Every campaign persists, for every lifecycle stage of lifecycle.md, its
versioned inputs, outputs, governance decisions and a restartable checkpoint. Each output is bound
to project, campaign, episode, trace, content hash, schema version and producer (component, version
and identity). The cheapest sufficient path is chosen: a stage may be skipped only with a recorded
reason, and a restart resumes from the last committed checkpoint without repeating a side effect.
*Acceptance (T-S35-LIFE-001, deterministic):* a fault-injection test stops the orchestrator after
each stage's commit and restarts it; the campaign resumes at the next stage, no side effect repeats,
and every output row carries every binding field; a skipped stage without a reason is refused.

<!-- statement: life.campaign_states -->
**S35-LIFE-002 MUST** — A campaign has exactly the states and transitions of the campaign state
machine of lifecycle.md: DRAFT, SCOPED, RUNNING, the waiting states, REPORTING and the three closed
states CLOSED_CONCLUDED, CLOSED_INSUFFICIENT_VALIDATION and CLOSED_STOPPED. A campaign contains SAI
3.3 research episodes and does not replace the §12.1 episode state machine. Any other transition is
refused and logged. Every closed campaign records three separate dimensions of lifecycle.md §3.1:
operational termination (VALID or INVALID), experimental completion (NOT_PERFORMED, PARTIAL or
COMPLETED) and scientific acceptance (NONE, PENDING_CAUSAL_WARRANT_GATE or ACCEPTED_DISCOVERY); no
value of one dimension implies a value of another. *Acceptance (T-S35-LIFE-002, deterministic):* a
table-driven test attempts every (state, event) pair; exactly the listed transitions succeed and
every refusal is logged with its reason; episodes inside a campaign still follow §12.1; a campaign
closed CLOSED_STOPPED before any registered test records VALID, NOT_PERFORMED and NONE;
CLOSED_CONCLUDED without a validated outcome is refused.

<!-- statement: life.termination -->
**S35-LIFE-003 MUST** — Every campaign runs under explicit budgets (tokens, compute, money,
experiments, licensed seat time, wall time and reframings) and a versioned stopping policy fixed
before it starts. It always terminates and records its termination reason. Budget exhaustion,
stagnation or distinguishability that stays UNRESOLVED ends it as CLOSED_INSUFFICIENT_VALIDATION or
CLOSED_STOPPED; neither is ever reported as a discovery. *Acceptance (T-S35-LIFE-003,
deterministic):* a property test over randomized campaigns with finite budgets shows every run
terminating within its caps with a recorded reason; a campaign closed by exhaustion is never
rendered or exported as a finding.

### 3.3 Problem discovery (PROB)

<!-- statement: prob.research_problem -->
**S35-PROB-001 MUST** — Problem Discovery produces ResearchProblem records. Each records its origin
(ANOMALY, CONTRADICTION, KNOWLEDGE_GAP, FAILED_HYPOTHESIS, VALIDATION_RESIDUAL, LITERATURE_GAP or
OWNER_QUESTION), links the records behind it by id and hash, and carries provenance (S35-EVI-002). A
problem may consume resources beyond the zero-cost tier only inside an active ResearchEnvelope that
covers it (S35-REG-002) or after an active human project member accepts it; spending money or using
a license still needs the Owner gates of S35-SEC-002, which a member's acceptance never gives.
Problem discovery never sends non-PUBLIC material past the egress gate. *Acceptance (T-S35-PROB-001,
deterministic):* a ResearchProblem without origin, source links or provenance is refused; a problem
outside every envelope and not accepted cannot reserve non-zero budget; a problem accepted by a
member without a covering envelope or Owner gate cannot reserve money or license budget; an egress
audit shows no INTERNAL-labelled source in any outbound query.

<!-- statement: prob.valuation -->
**S35-PROB-002 MUST** — Problem Discovery ranks candidate problems by a recorded ProblemValuation
over the versioned criteria of records-and-states.md: decision relevance (which belief or design
choice the answer can change), discriminability with the available experiments, expected cost,
weight of unexplained evidence, and novelty potential bounded by prior-art coverage. The ranking is
deterministic for identical inputs and policy version. A model's opinion may be one recorded input
but never the ranking itself. *Acceptance (T-S35-PROB-002, deterministic):* identical inputs and
policy version give an identical ranking; a valuation missing a criterion or its rationale is
refused; inverting the model-opinion input changes at most that criterion's score, never the
ordering rule.

<!-- statement: prob.anomaly_registry -->
**S35-PROB-003 MUST** — Unexplained observations are kept in an anomaly registry with the explicit,
append-only states of records-and-states.md: UNEXPLAINED, UNDER_INVESTIGATION, ACCOMMODATED,
PROVISIONALLY_EXPLAINED, EXPLAINED, ATTRIBUTED_TO_NOISE, ARTIFACT, UNRESOLVED_INSUFFICIENT and
WITHDRAWN. An anomaly is never deleted and never silently dropped from a report. Every state change
records its trigger, evidence references and the actor or policy. ACCOMMODATED and
PROVISIONALLY_EXPLAINED are never displayed as explained, and EXPLAINED requires a Causal Warrant
Gate confirmation. *Acceptance (T-S35-PROB-003, deterministic):* a transition-table test lets only
the listed transitions succeed; the database refuses UPDATE and DELETE on anomaly rows; a campaign
report lists every anomaly with its current state; EXPLAINED without a Causal Warrant Gate decision
reference is refused.

<!-- statement: prob.contradictions_gaps -->
**S35-PROB-004 MUST** — Problem Discovery detects contradictions and knowledge gaps from canonical
records. A contradiction is a typed SAI 3.3 Conflict (EPI-006) between admitted evidence, or between
admitted evidence and an admitted prediction, under comparable conditions. A knowledge gap is a
recorded absence: an UNKNOWN or NOT_REPORTED field that blocks a decision, an untested prediction of
a live hypothesis, or a prior-art area the coverage record marks as not searched. Each detected
contradiction or gap is recorded with its basis and may originate a ResearchProblem. *Acceptance
(T-S35-PROB-004, deterministic):* fixtures with two condition-compatible contradicting observations
yield one Conflict and one CONTRADICTION problem; condition-incompatible ones yield none (P4); a
blocking UNKNOWN field yields a KNOWLEDGE_GAP problem citing the field.

### 3.4 Hypotheses and epistemic stages (HYP)

<!-- statement: hyp.epistemic_stages -->
**S35-HYP-001 MUST** — Hypotheses and scientific claims, and only they, carry one of three epistemic
stages: (1) exploratory idea, any proposed hypothesis or claim not yet admitted; (2) testable
hypothesis, admitted under the SAI 3.3 §8 Hypothesis Admission Gate with its mechanism identity and
distinguishability verdicts recorded (S35-MECH-001); (3) evidence-supported conclusion, a claim
CONFIRMED through the Causal Warrant Gate that still re-derives. ResearchProblem, Observation,
Anomaly, ExperimentSet, Registration, Run, PhysicalModelSpec and every other record keep their own
schemas and state machines of records-and-states.md and carry no epistemic stage; a stage never sets
or replaces their states, and their states never imply a stage. Discovery may propose but never
confirm: no Discovery component writes stage 3. A stage-1 idea is never the subject of a budget
reservation for a test, never shown as a hypothesis or a finding, and never evidence; the model
calls that generate or screen ideas are charged to the generating activity under its own
authorization (AL2 at zero cost, AL3 within the envelope's ceilings, or an Owner gate), and that
authorization admits nothing (governance-security.md §9). *Acceptance (T-S35-HYP-001,
deterministic):* static and contract tests show Discovery identities have no write path to CONFIRMED
or to Causal Warrant Gate tables; every rendered hypothesis and claim shows its stage and no other
record type renders one; a record of another type submitted with a stage field is refused; a budget
reservation for a test that names a stage-1 idea is refused, while an authorized idea-generation
call is charged and its output stays stage 1; a stage-3 label without a re-derivable Causal Warrant
Gate decision is refused on read.

<!-- statement: hyp.testable_mechanistic -->
**S35-HYP-002 MUST** — A hypothesis is admitted (stage 2) only with a stated physical or
measurement-chain mechanism, assumptions, confounders, a minimal test and at least one typed
Prediction bound to a declared OutcomeSpace version that carries a CONTRADICTS effect over an
observable some available or Owner-approvable experiment can measure (SAI 3.3 §8 and §17.5.1). It is
called falsifiable only under those conditions, and mechanistically distinct only when it is
certified DISTINGUISHABLE under S35-MECH-001 from every held hypothesis; otherwise it is recorded
with its verdicts against each held hypothesis it is not certified distinguishable from, and as an
alias when its mechanism identity equals one already held. *Acceptance (T-S35-HYP-002,
deterministic):* admission refuses a hypothesis lacking any listed field, a prediction not bound to
a declared OutcomeSpace, or one with no CONTRADICTS effect; a renamed duplicate (identical
forward-model identity) is recorded as an alias, never as a new mechanism; a hypothesis that is not
certified distinguishable from a held one is never reported as mechanistically distinct.

<!-- statement: hyp.claim_states -->
**S35-HYP-003 MUST** — Every discovery claim carries a claim state from the transition table of
records-and-states.md: PROPOSED, ADMITTED, REGISTERED, UNDER_TEST, SUPPORTED, CHALLENGED,
CONTRADICTED, INCONCLUSIVE, CONFIRMED, INSUFFICIENT_VALIDATION, STOPPED and WITHDRAWN, with REFRAMED
as an annotation. The state is a projection derived from canonical records (admission,
registrations, BeliefRevisionEvents, Causal Warrant Gate decisions and governance outcomes); it
never writes a belief state, and it maps onto, without replacing, the SAI 3.3 §8.2 lifecycle. Only
the listed transitions are allowed. *Acceptance (T-S35-HYP-003, deterministic):* replaying the
canonical event log reproduces every projected state; each forbidden transition of the table is
attempted and refused; deleting the projection and rebuilding it gives identical states.

<!-- statement: hyp.generation -->
**S35-HYP-004 MUST** — The Hypothesis Brain generates exploratory ideas and candidate mechanisms
through ScientificLLM and ModelRouter only, from a canonical EvidenceBundle, with
InferenceProvenance on every output. It may draw on the domain mechanism catalog, literature,
anomalies, residuals and reframing records, and it may propose mechanisms absent from the catalog
when they come with typed predictions. Its outputs are stage-1 proposals: they never set a state,
never count as evidence (P3), and are generated without access to sealed references, holdouts or
evaluation truth. *Acceptance (T-S35-HYP-004, deterministic):* the model-call wrapper refuses a call
without a bundle hash; every idea row carries InferenceProvenance; a static and database test proves
the Hypothesis Brain identity cannot read sealed tables; an idea without typed predictions cannot be
submitted for admission.

### 3.5 Mechanism space (MECH)

<!-- statement: mech.distinguishable_classes -->
**S35-MECH-001 MUST** — Mechanism identity, distinguishability and diversity follow
mechanism-distinguishability.md. A mechanism's identity is the content hash of its canonical
forward-model declaration, never its name; equal identities are aliases. For every pair of held
hypotheses the Mechanism Explorer computes, under the experiment set E available to the campaign at
its declared replicates and noise model, a certified interval for the worst-case joint separation
over both parameter domains, and records one verdict against the pre-registered threshold:
DISTINGUISHABLE, INDISTINGUISHABLE or UNRESOLVED. Pairwise indistinguishability is not an
equivalence relation: no count, score, novelty decision or refutation may merge pairs transitively.
Mechanism diversity is never a raw count of hypotheses: it is the largest number of held hypotheses
that are pairwise certified DISTINGUISHABLE under E, reported as a lower bound with UNRESOLVED pairs
treated as not distinguishable and, while any pair is UNRESOLVED, with an upper bound beside it.
This figure is invariant under aliases, never decreases when a mechanism is added, rises by at most
one per added mechanism and never exceeds the packing bound of the predictions' span under E; it is
not invariant under near-duplicates, which can raise it (counterexample S1-CE-11), so it describes
the spread of the held set and is never by itself evidence of discovery ability or of distinct
mechanism families. The verdicts are deterministic, versioned and recomputed whenever E, the
threshold, the replicates or a parameter domain changes; every reported figure names the version of
E and lists the aliases and UNRESOLVED pairs. *Acceptance (T-S35-MECH-001, deterministic):* the
counterexamples S1-CE-1 to S1-CE-11 of mechanism-distinguishability.md hold, including A = 0, B =
0.75 and C = 1.50 at threshold 1 giving A/B and B/C INDISTINGUISHABLE, A/C DISTINGUISHABLE and
diversity 2 (neither 1 nor 3), and {0, 0.9, 1.8, 2.7} at threshold 1 giving diversity 2 that rises
to 3 when the near-duplicate 1.1 is added; adding fifty aliases leaves the diversity unchanged;
adding one mechanism raises it by at most one; no document or report claims near-duplicate
invariance; a transitive merge or connected-component count is rejected; identical inputs give
identical verdicts; changing E recomputes them; the report generator refuses a diversity figure
without an E version.

<!-- statement: mech.search_space_expansion -->
**S35-MECH-002 MUST** — When every live hypothesis fails, when a tested anomaly persists, when
validation leaves residual structure, or when no held mechanism is adequate, the Mechanism Explorer
expands the effective search space in a recorded order: measurement-chain mechanisms, regime
variants of declared mechanisms, compositions, extended declared mechanisms, and new mechanisms
proposed by the Hypothesis Brain (S35-HYP-004). It adds only candidates that the admitted data do
not already refute and that are certified DISTINGUISHABLE from every held mechanism. Before any held
mechanism is endorsed, each is tested for adequacy against the admitted data by the pre-registered
criterion of mechanism-distinguishability.md §8 relative to the noise model, never by its rank among
the held mechanisms; when none is adequate, the system records an UNEXPLAINED anomaly and the
catalog's incompleteness and may only abstain, expand, reframe, request an experiment that
discriminates the held mechanisms from "none is adequate", or stop, and a larger budget never
relaxes the criterion. The record states the search space before and after, the mechanism families
never considered, and that a truth outside every considered family can only be reported as
unexplained. *Acceptance (T-S35-MECH-002, deterministic and empirical):* deterministic: on a world
whose truth is a composition or lies outside the initial prior, expansion registers it when
certified distinguishable and lists the never-considered families otherwise; on a world whose true
family is absent from the catalog no held mechanism is endorsed at any budget, the anomaly is
recorded, and the outcome is an abstention, a stage-1 proposal, a reframing, a
discriminating-experiment request or a stop; empirical: in G-D1 hidden worlds of those kinds, arm
C's true-cause discovery and its force-fit rate (endorsing an inadequate held mechanism) are
reported per world kind and per budget.

### 3.6 Research Reframing (REF)

<!-- statement: ref.triggers_and_kinds -->
**S35-REF-001 MUST** — Research Reframing is triggered when an assumption, an observable, a model or
a hypothesis fails: every live hypothesis is contradicted, a tested anomaly persists, an assumption
is shown false, an observable cannot discriminate, or a model fails qualification or validation.
Each reframing has one kind from records-and-states.md (QUESTION_ASSUMPTION, CHANGE_OBSERVABLE,
CORRECT_MODEL, QUESTION_MEASUREMENT_CHAIN, WIDEN_MECHANISM_SPACE, NARROW_SCOPE or STOP_INSUFFICIENT)
and states its trigger, what changes and why. *Acceptance (T-S35-REF-001, deterministic):* a fixture
for each trigger produces a Reframing of an allowed kind citing the trigger record; a Reframing
without trigger, kind or rationale is refused.

<!-- statement: ref.failure_history -->
**S35-REF-002 MUST** — A Reframing record is append-only and links every failed or inconclusive
hypothesis, anomaly, assumption, observable, model and earlier problem that led to it. Reframing
never deletes, edits or hides failure history. It cannot turn failure into support: earlier
hypotheses keep their last belief state, and evidence that failed them cannot be reinterpreted as
support for them or for a successor. *Acceptance (T-S35-REF-002, deterministic):* the database
refuses UPDATE and DELETE on reframing and failure records; after a reframing every failed
hypothesis is still listed with its last state in the report; a SUPPORTS relation from evidence that
contradicted the predecessor to the successor is refused.

<!-- statement: ref.accounting -->
**S35-REF-003 MUST** — A reframed hypothesis is a new hypothesis with its own lineage, marked as
proposed after the failure, and it needs a new prospective registration (S35-REG-001); evidence
available when it was proposed cannot support it. Every reframing and every abandoned branch stays
in the denominators of the discovery metrics. Reframings per problem and per campaign are capped by
a versioned policy (OD-12) and by the budget. *Acceptance (T-S35-REF-003, deterministic):* the
successor's lineage names its predecessor and the reframing; pre-existing evidence is stored as
CITES; the metric computation counts abandoned branches; reaching the cap ends further reframing
with STOP_INSUFFICIENT.

### 3.7 Competing explanations and experiment selection (SEL)

<!-- statement: sel.discrimination_per_cost -->
**S35-SEL-001 MUST** — The Verification Planner selects experiments that discriminate among the
surviving held mechanisms per unit of cost: it prefers the experiment that converts the most
surviving pairs from not certified distinguishable to DISTINGUISHABLE
(mechanism-distinguishability.md §5), weighted as the versioned policy states, for the lowest
CostVector, using SAI 3.3 §9 sufficiency and a versioned deterministic SelectionPolicy. Uncalibrated
expected-information-gain numbers are not used (SAI 3.3 §9.2). An experiment that needs money, a
license, a physical experiment or publication is proposed and runs only after its gate (S35-SEC-002,
S35-REG-002). *Acceptance (T-S35-SEL-001, deterministic):* identical inputs and policy give an
identical ranked plan; an experiment that converts no surviving pair is never ranked above one that
does at equal cost; a gated experiment is never dispatched before its authorization record exists.

<!-- statement: sel.competing_explanations -->
**S35-SEL-002 MUST** — Competing explanations are evaluated independently of the component that
generated them. Before any claim leaves the Discovery side, the Validation Loop evaluates every live
explanation against the same admitted evidence with the same pre-registered rule, registers every
declared rival of no greater complexity that the data do not refute and that is not certified
INDISTINGUISHABLE from the candidate (rival closure), and discriminates it too. A refutation is
never applied to a hypothesis while a hypothesis that is not certified distinguishable from it
survives the same evidence. A claim reports every held hypothesis that is not certified
distinguishable from it, with its verdict, and what cannot be excluded; this neighbourhood is not an
equivalence class. *Acceptance (T-S35-SEL-002, deterministic):* with a declared but unregistered
rival, no claim is handed over until the rival is registered and discriminated; a pair that is not
certified distinguishable is reported together and neither member is refuted alone; in the A–B–C
chain of mechanism-distinguishability.md §1 a claim for B lists A and C and a claim for A lists B
only; the evaluation runs under a Validation identity distinct from the generator's.

### 3.8 Physical model construction (MOD)

<!-- statement: mod.from_scratch -->
**S35-MOD-001 MUST** — The Physical Model Builder constructs physical models from scratch in a blank
workspace from a versioned, unit-checked PhysicalModelSpec (ASM-004): geometry, materials, doping,
contacts and boundaries, meshes, solver settings and observables. No hidden prebuilt project is
reused as if it were new, and no unknown or contradictory parameter is filled with a solver default;
a missing authoritative parameter is UNKNOWN and blocks construction or creates a ReviewItem.
*Acceptance (T-S35-MOD-001, deterministic, then licensed):* offline, a fixed spec yields a typed
operation plan whose readback double matches the spec within tolerance, a spec with a missing
required field is refused, and the before and after workspace inventories show no prebuilt project;
licensed (G1), the same on a qualified worker.

<!-- statement: mod.typed_operations -->
**S35-MOD-002 MUST** — Model construction uses only the closed, versioned catalog of governed typed
scientific operations of a reviewed deterministic constructor (ASM-005): region, material, contact,
doping, solver, mesh and monitor operations with typed parameters. No model-generated code, script,
shell or free-form solver command runs. A new operation enters the catalog only through normal
software review and a new catalog version, never at run time. Every build produces a BuildManifest
and an independent readback comparison. *Acceptance (T-S35-MOD-002, deterministic):* a static test
proves no operation accepts free text that reaches the solver; a plan naming an operation absent
from the pinned catalog version is refused; every BuildManifest carries the spec hash, operation DAG
hash, catalog version and readback result.

<!-- statement: mod.qualification -->
**S35-MOD-003 MUST** — Model Qualification qualifies each model family (DomainPack payload version,
constructor version and solver product) before its outputs may discriminate between mechanisms:
analytical limits, manufactured or conservation cases, readback and units round-trip, each with a
recorded scope. Outputs of an unqualified or out-of-scope model family are recorded as exploratory
runs (a run label, not an epistemic stage); they cannot move a claim beyond stage 2 or count in the
discovery metrics. *Acceptance (T-S35-MOD-003, deterministic):* a run under a model family without
an in-scope qualification record is admitted only as an exploratory run; qualification evidence
names its cases and scope; a new constructor version invalidates the qualification.

### 3.9 Licensed simulation on internal workers (SIM)

<!-- statement: sim.licensed_internal -->
**S35-SIM-001 MUST** — Licensed Lumerical CHARGE, MODE, FDTD and INTERCONNECT run only on internal,
qualified workers owned by the deployment, through a dedicated provider behind the SimulationBackend
seam. Execution is license-governed (actual entitlement checkout and release are recorded; a missing
or mismatched license blocks the run), Owner-authorized (only under an Owner authorization or a
ResearchEnvelope naming product, scope, seat-time ceiling and period) and cost-governed (budget
reserved before execution, every attempt reconciled). A mock never stands in for a licensed run, and
no external agent operates a solver. *Acceptance (T-S35-SIM-001, deterministic offline, then
licensed):* offline, a run request without authorization, budget reservation or qualified worker is
refused before any side effect, and the mock provider can never serve a run marked licensed;
licensed (G2), every attempt record carries checkout and release, exit status, logs and output
arrays.

<!-- statement: sim.per_product_qualification -->
**S35-SIM-002 MUST** — Each licensed product (CHARGE, MODE, FDTD, INTERCONNECT) and each worker is
qualified separately: installation, SDK compatibility, design-environment license, solve and HPC
entitlements, and the OS and version matrix. Qualifying one product or worker never qualifies
another, and a coupling of products is qualified as a coupling (ASM-015). *Acceptance
(T-S35-SIM-002, deterministic and licensed):* the capability registry refuses to dispatch a product
whose qualification record is missing for the worker; a CHARGE qualification does not enable MODE;
licensed qualification runs are recorded per product and worker.

<!-- statement: sim.worker_contract -->
**S35-SIM-003 MUST** — A simulator worker accepts only a typed operation plan or SimulationRequest
bound to a Job, a registration id (S35-REG-001) and a fencing token, runs it in an isolated per-job
workspace under a non-human worker service identity, and returns raw artifacts, readback and attempt
records only, never a verdict or a belief move. Heartbeats, fencing and timeouts apply; a stale
worker cannot write back; an undeterminable outcome is UNKNOWN and is reconciled before any retry
(ASM-005, ASM-007). *Acceptance (T-S35-SIM-003, deterministic):* fault injection with a fake worker
yields one accepted result for duplicate and late callbacks; a request without registration id or
valid fencing token is refused; the worker identity has no write access to belief, warrant or
registration tables.

### 3.10 Sweeps, convergence, uncertainty, refinement and physical validation (VAL)

<!-- statement: val.sweeps -->
**S35-VAL-001 MUST** — A parameter sweep is registered before it runs: parameters, ranges, sampling,
observables, stopping rule and budget. Each sweep point is its own Run with lineage to the spec and
the sweep plan. Sweep outputs are model outputs under stated conditions and are never presented as
measurements. *Acceptance (T-S35-VAL-001, deterministic):* a sweep without a registered plan is
refused; every point Run references the plan; the report labels sweep outputs as simulated under
their conditions.

<!-- statement: val.convergence -->
**S35-VAL-002 MUST** — A simulated observable may discriminate between mechanisms only after the
numerical convergence study required by ASM-008 has passed for that observable: frozen residual and
conservation checks, at least three comparable mesh or step levels, and domain-size studies. A
solver's converged flag is not enough. Non-asymptotic, oscillating or multi-branch results are
UNKNOWN or FAIL and cannot discriminate. *Acceptance (T-S35-VAL-002, deterministic offline, then
licensed):* a discrimination step citing an observable without a passed convergence record is
refused; manufactured non-monotone sequences yield UNKNOWN; licensed (G3), convergence evidence
exists per observable.

<!-- statement: val.uncertainty -->
**S35-VAL-003 MUST** — Every claim reports its uncertainty separately by source: numerical, input
parameters, measurement or reference, model form, extraction and mapping. Sources are combined only
when their independence assumptions hold; otherwise covariance or conservative bounds are kept.
Belief stays ordinal (SAI 3.3 §8.1) until calibration exists; an uncalibrated number is never shown
as the probability that a claim is true, and unknown uncertainty is shown as UNKNOWN. *Acceptance
(T-S35-VAL-003, deterministic):* a claim payload missing a source field is refused (UNKNOWN is
allowed); the renderer never prints a probability for an uncalibrated belief; a combination without
its recorded independence assumption is refused.

<!-- statement: val.bounded_refinement -->
**S35-VAL-004 MUST** — Model refinement stays within ASM-011: pre-approved assumptions, parameter
ranges, development data and budget, producing immutable child versions, with every validation
re-run for the child. Refinement may not quietly change the hypothesis under test to improve the
fit: a change of physical mechanism is a new hypothesis with its own lineage, admission and
registration, and a correction of model form is classified MODEL_CORRECTION (S35-NOV-002).
*Acceptance (T-S35-VAL-004, deterministic):* a ModelPatch outside the approved fields or ranges is
refused before any side effect; a patch classified as a mechanism change creates a new hypothesis
instead of a child version; a child inherits no PASS from its parent.

<!-- statement: val.physical_validation -->
**S35-VAL-005 MUST** — A physical claim needs independent physical validation (ASM-009, ASM-010):
reference data independent of the construction and calibration sources, with measurement
uncertainty, under comparable conditions, scored by a process the builder does not control.
Agreement between simulations, or a plausible trend, never validates a physical claim on its own.
*Acceptance (T-S35-VAL-005, deterministic split checks, empirical acceptance):* the split manifest
proves the holdout disjoint from construction and calibration families; a claim citing only
simulation agreement cannot reach stage 3; G4 and G5 evidence exists per observable.

### 3.11 Discovery–Validation feedback loop (LOOP)

<!-- statement: loop.propose_never_confirm -->
**S35-LOOP-001 MUST** — Discovery and validation are separate roles with separate service identities
and permissions. The Discovery side (Problem Discovery, Hypothesis Brain, Mechanism Explorer,
Research Reframing) proposes: it cannot write validation verdicts, belief states or confirmations,
cannot change validators, protocols, tolerances or scoring, and cannot read sealed references,
holdouts, ground truth or scoring credentials. The Validation side does not generate the hypotheses
it validates. A component that has seen a sealed answer no longer counts as independent for that
case. *Acceptance (T-S35-LOOP-001, deterministic):* a permission-matrix test runs every Discovery
identity against every validation, belief, warrant and sealed table and expects refusal; a
validation run whose identity authored the hypothesis is refused.

<!-- statement: loop.feedback -->
**S35-LOOP-002 MUST** — Every validation outcome feeds back to Discovery as an append-only
FeedbackRecord within the same campaign: the outcome and its state, refutation bases, anomalies
created or changed, failed assumptions, unconverged or unqualified observables, and the residual
structure left after the best surviving fit. Discovery reads validation results only through these
records, and each FeedbackRecord is consumed by Problem Discovery, the Mechanism Explorer or
Research Reframing with a recorded disposition. *Acceptance (T-S35-LOOP-002, deterministic):* after
each validation outcome a FeedbackRecord exists; each record has a disposition before the campaign
may close; a residual above the pre-registered threshold yields a VALIDATION_RESIDUAL problem or a
reframing.

<!-- statement: loop.stop_insufficient -->
**S35-LOOP-003 MUST** — The system must be able to stop. When validation is insufficient, the
outcome is an explicit INSUFFICIENT_VALIDATION or STOPPED record with its reason, what was tried,
what it cost and what would be needed to continue. Such an outcome is a valid operational
termination and a success of governance, not a failure of the system; it is not a completed
experimental campaign unless S35-GOV-003 holds, and it is never a discovery. It is scored as a
correct abstention, reported separately from identification, where no held mechanism can be
validated with the available means, and a stop made before any experiment is reported with
experimental completion NOT_PERFORMED. A confident claim where a stop was warranted is a false
discovery. *Acceptance (T-S35-LOOP-003, deterministic and empirical):* deterministic: a campaign
that cannot discriminate within budget ends with a StopRecord carrying all four fields; a campaign
stopped before any experiment is reported as VALID, NOT_PERFORMED and NONE and is never rendered as
a finding; empirical: in G-D1 no-mechanism worlds a correct stop is scored correct and a confident
claim is scored a false discovery.

<!-- statement: loop.discovery_v16_experimental -->
**S35-LOOP-004 MUST** — Discovery v1.6 (the credible-range adversary rule) stays in the L-R research line as an experimental science candidate and does not enter the product path. Its preregistered negative result (no efficiency improvement) remains valid. *Acceptance (T-S35-LOOP-004, review):* Review: an independent reviewer reviews. It passes only if all hold: (1) a static scan shows that no product path imports the discovery safety rule; (2) the hashes of the v1.6 preregistration and result files equal the registered values; (3) no document presents v1.6 as a product feature.

### 3.12 Confirmation authority (CWG)

<!-- statement: cwg.exclusive_confirmation -->
**S35-CWG-001 MUST** — The existing Causal Warrant Gate (V1.1) is the exclusive confirmation
authority: it is the only path to CONFIRMED and to stage 3. No other component, including Discovery,
the Validation Loop, the report generator or an evaluator, writes or displays CONFIRMED except as a
projection of a re-derivable Causal Warrant Gate decision. SAI 3.5 adds no shortcut, no automatic
warrant and no widening of DISCRIMINATION review or multi-cause confirmation (SAI 3.4 D-03 stays
open), and it does not enable SP 1.1.0. A numerical match, a reproduced trend or model agreement
never upgrades a claim by itself. *Acceptance (T-S35-CWG-001, deterministic):* a database and static
test proves no writer other than the gate's path can produce CONFIRMED; a CONFIRMED projection whose
decision fails re-derivation is withdrawn on read; every discovery hand-over carries the status
PENDING_CAUSAL_WARRANT_GATE.

<!-- statement: cwg.consequential_authorization -->
**S35-CWG-002 MUST** — A consequential conclusion (a CONFIRMED claim, any claim released outside the
project, and any claim used to justify a physical experiment, fabrication or publication) requires
independent human authorization: the Causal Warrant Gate's signed review by an enrolled reviewer who
is not the campaign's runner, not an author of the hypothesis and not a second account of either,
plus the Owner gate for the action. No ResearchEnvelope, autonomy level, automation or timeout
provides this authorization. *Acceptance (T-S35-CWG-002, deterministic):* a confirmation signed
under the enrolment of the hypothesis author, the runner or a second account of either is refused; a
release or physical-experiment request citing a claim without a qualifying signed review is refused;
the presence of an envelope changes neither result.

### 3.13 Prospective registration and the research envelope (REG)

<!-- statement: reg.prospective -->
**S35-REG-001 MUST** — Every validation test is registered prospectively, before its data exists. A
Registration names the hypothesis, the predictions, the capability and its declaration hash, the
analysis-plan hash and the decision rule. It is dated by the database clock, immutable and bound to
exactly one Job, and it carries either a signed human authorization or a reference to a
ResearchEnvelope that covers it (S35-REG-002). A change after registration is a new registration;
the old one and its outcome stay on record. *Acceptance (T-S35-REG-001, deterministic):* a Job
running a validation without a registration is refused; UPDATE of a registration is refused; a
client-supplied timestamp is ignored; one registration binds one Job only; a registration with
neither a valid signed authorization nor a covering envelope is refused.

<!-- statement: reg.envelope_registration -->
**S35-REG-002 MUST** — Inside an active ResearchEnvelope the system may create a Registration
without a per-registration human action. A ResearchEnvelope is an Owner-approved record signed by an
enrolled authorizer (scope RESEARCH_ENVELOPE), unexpired and unrevoked, with machine-checkable
bounds: project, problem scope, mechanism families, capabilities and their declaration hashes, model
routes, licensed products and seat-time ceilings, money and compute ceilings, maximum registrations
and reframings, autonomy level and validity period. An automatic registration is valid only if every
bound holds at registration time; otherwise a signed per-registration human authorization is
required. Physical experiments, fabrication, publication, irreversible actions, non-PUBLIC egress
and changes to validators, protocols or policies are never inside an envelope. *Acceptance
(T-S35-REG-002, deterministic):* for each bound, a registration just outside it is refused and one
inside it is accepted; an expired, revoked, unsigned or wrongly scoped envelope covers nothing; an
envelope naming a physical-experiment, fabrication or publication capability is refused at creation.

<!-- statement: reg.envelope_limits -->
**S35-REG-003 MUST** — Automatic registration never weakens the independent authorization of
consequential conclusions. An envelope authorizes registration and execution only: it never
authorizes CONFIRMED, a signed review, a warrant, a release or a belief move, and evidence gathered
under it passes every admission and prospective-evidence rule unchanged (S35-REG-004). A
ResearchEnvelope never replaces an individual signed authorization that an inherited rule requires.
Whether an envelope registration satisfies a rule that requires a per-hypothesis human
pre-authorization (rule (l) of migration 011s with the 011w signatures on the G0 line) is Owner
decision OD-14; until it is decided it does not, and such evidence is recorded as CITES for those
hypotheses. *Acceptance (T-S35-REG-003, deterministic):* a CONFIRMED path that cites only an
envelope authorization is refused; for a post-screening hypothesis, a SUPPORTS relation whose only
authorization is an envelope registration is stored as CITES while OD-14 is open.

<!-- statement: reg.no_retrospective_support -->
**S35-REG-004 MUST** — There is no retrospective self-support. Evidence that existed before a
hypothesis was registered, evidence the hypothesis was derived from, evidence with an unknown
capture time, and evidence whose lineage reaches any of these cannot support that hypothesis; it is
recorded as context (CITES), never as SUPPORTS. These rules are at least as strict as the
prospective-evidence rules of migrations 011p and 011s (rules (a)–(k)) on the G0 line at f41758c:
known capture time, clean lineage to depth 16, declared capability kind and fail-closed
classification. *Acceptance (T-S35-REG-004, deterministic):* the eleven 011s defect fixtures
(unknown capture time, lineage to screening output, cycles, depth over 16, misdeclared kind) applied
to discovery hypotheses are all stored as CITES; a hypothesis registered after an observation cannot
cite it as support.

### 3.14 Novelty and prior art (NOV)

<!-- statement: nov.prior_art_bound -->
**S35-NOV-001 MUST** — A novelty claim is bounded by prior-art coverage. It cites a
PriorArtSearchRecord (SAI 3.3 §17.20, SRC-003) recording the sources actually searched, queries,
date range, coverage classes (at least literature and patents unless OD-11 decides otherwise) and
limitations. Internal novelty is never presented as global novelty, a claim is never broader than
its coverage record supports, and the record states each model's training cutoff against the
prior-art dates it relies on. *Acceptance (T-S35-NOV-001, deterministic):* a novelty status without
a covering record is refused; a record without coverage classes or limitations is refused; the
report prints the coverage scope next to every novelty statement.

<!-- statement: nov.classification -->
**S35-NOV-002 MUST** — Every finding carries one novelty class assigned by the Novelty Auditor with
the criteria of provenance-novelty-independence.md: KNOWN_MECHANISM_REDISCOVERY (the mechanism has
the identity of, or is certified INDISTINGUISHABLE under S35-MECH-001 from, a mechanism in covered
prior art), ENGINEERING_OPTIMIZATION (a better design or operating point within known mechanisms,
with no mechanism claim), MODEL_CORRECTION (a change of model form or parameters that removes a
residual under known physics) or NEW_PHYSICAL_KNOWLEDGE (a mechanism certified DISTINGUISHABLE from
every mechanism in covered prior art, or a quantitative relation absent from it); a mechanism
UNRESOLVED against a prior-art mechanism is at most a candidate with those pairs listed.
NEW_PHYSICAL_KNOWLEDGE may be asserted only for a stage-3 claim with independent physical validation
(S35-VAL-005); before that the strongest label is NEW_PHYSICAL_KNOWLEDGE_CANDIDATE, shown with its
stage. *Acceptance (T-S35-NOV-002, deterministic and blinded review):* deterministic: a
NEW_PHYSICAL_KNOWLEDGE label without stage 3, S35-VAL-005 evidence and a covering prior-art record
is refused; a renamed prior-art mechanism is classed KNOWN_MECHANISM_REDISCOVERY; empirical (G-D2
and above): blinded reviewers' class assignments are compared with the auditor's and the agreement
is reported.

<!-- statement: nov.literature -->
**S35-NOV-003 MUST** — Autonomous literature search runs only through ExternalSourceAdapter
providers the project has authorized. A query leaves the deployment only when declared PUBLIC. Every
retrieved passage is pinned by version and hash and carries its license class; read, execute, modify
and redistribute rights are judged separately (ASM-003). A search records what was actually
searched, not what was configured, and an unreachable provider appears in the record's limitations.
*Acceptance (T-S35-NOV-003, deterministic):* a non-PUBLIC query is refused before egress; every
passage row has version, hash and license class; a provider outage appears in the limitations of the
search record.

### 3.15 Evidence, provenance, independence and contamination (EVI)

<!-- statement: evi.proposals_not_evidence -->
**S35-EVI-001 MUST** — Discovery outputs are proposals, not evidence. They enter the scientific
record only through the existing Artifact, Observation and Attestation admission path (ASM-012),
keeping Run, validity, conditions, uncertainty, source dependence and model-family identity.
Scientific records are append-only; corrections and withdrawals are new events that leave the
original in place. *Acceptance (T-S35-EVI-001, deterministic):* a discovery output submitted as an
Observation without a Run or Artifact reference is refused (EVI-009); UPDATE and DELETE on
scientific records are refused; a withdrawal leaves the original readable.

<!-- statement: evi.provenance -->
**S35-EVI-002 MUST** — Every discovery record (problem, valuation, anomaly state change, idea,
distinguishability graph, adequacy assessment, reframing, registration, envelope, selection
decision, feedback, stop and novelty assessment) carries provenance: inputs by hash, the producing
component, version and identity, InferenceProvenance for every model call, the policy versions in
force, and the trace. A record without provenance cannot justify a later transition. *Acceptance
(T-S35-EVI-002, deterministic):* inserting any listed record type without a provenance field is
refused; a transition citing a record that lacks provenance is refused.

<!-- statement: evi.independence -->
**S35-EVI-003 MUST** — Evidence independence for discovery claims follows SAI 3.3 claim identity and
SAI 3.4 source families: observations sharing a source work, a source family, a device or process
batch, a model family or shared modeling assumptions count once; repeated runs, mesh levels and
sweep points of one model never increase the count of independent evidence; DEPENDENCE_UNKNOWN
counts zero. Evidence produced by the campaign that generated the hypothesis counts as independent
only if it was registered before it existed (S35-REG-001) and its lineage is clean (S35-REG-004).
*Acceptance (T-S35-EVI-003, deterministic):* three runs of one model, a preprint and its journal
version, and two solvers sharing one material model each yield an independent count of one; an
unknown dependence yields zero.

<!-- statement: evi.contamination -->
**S35-EVI-004 MUST** — The deployment defends against contamination in research, not only in
evaluation: sealed references, holdouts and evaluation truth live in the evaluation plane and are
unreadable by Discovery and Validation identities; every read of sealed material is audited; a
component or model route that has seen a sealed answer is marked non-independent for that case;
novelty and rediscovery claims about literature record the model training cutoff and a
memorization-probe result; a detected contamination is reported and never silently dropped.
*Acceptance (T-S35-EVI-004, deterministic):* every non-evaluation identity is refused on sealed
tables and each refusal is logged; a case whose answer was read by a route marks that route
non-independent in the case record; a literature novelty claim without cutoff and probe fields is
refused.

### 3.16 Reports and researcher experience (RPT)

<!-- statement: rpt.bilingual_traceable -->
**S35-RPT-001 MUST** — Every campaign report is traceable and bilingual (zh-TW and en) under
ASM-016. Beyond the eight ASM-016 content classes (hypotheses, predictions, observations,
interpretations, uncertainty, conclusions, limitations, exports), it covers the problem and its
provenance, the epistemic stage of every hypothesis and claim and the state of every other record,
the distinguishability verdicts and certified diversity bounds with their experiment-set version,
anomalies and their states, the reframing history including failed hypotheses, the registrations and
envelopes used, every validation outcome, the novelty class with its coverage scope, realized cost,
every stop reason and the three termination dimensions. Both languages carry the same identifiers,
numbers, units, states and uncertainty; a translation never overwrites a canonical record.
*Acceptance (T-S35-RPT-001, deterministic and bilingual review):* a structural parity test over both
languages and every export format finds every applicable field present with equal identifiers,
numbers, units and states; canonical hashes are unchanged after rendering; an independent bilingual
reviewer checks semantic parity on the frozen case set.

<!-- statement: rpt.reproducible_bundle -->
**S35-RPT-002 MUST** — Every report ships with a machine-verifiable bundle: canonical record
identifiers and hashes for every statement, the environment manifest (commit, schema, packages,
model identifiers and digests, solver versions), the policy versions, registrations, budgets and
realized consumption, so that an independent party can re-derive every state and re-score every
metric from the bundle without access to the original session. *Acceptance (T-S35-RPT-002,
deterministic):* re-deriving every claim state and metric from the bundle in a clean environment
reproduces the report's values; a bundle missing any listed element fails validation.

<!-- statement: rpt.terminology_language -->
**S35-RPT-003 MUST** — Scientific and governance terms in reports, interfaces and messages use the
bilingual glossary of ux-reports-glossary.md: each English term has exactly one canonical zh-TW
term, and state names and identifiers are never translated. The normative text of this specification
is English; a zh-TW normative edition is Owner decision OD-13 and, if approved, is checked term by
term against the glossary. User-facing error text still comes from the versioned MessageCatalog
(UX-006). *Acceptance (T-S35-RPT-003, deterministic):* a glossary lint over the MessageCatalog and
report templates finds every glossary term rendered with its canonical zh-TW term and every state
name untranslated; no English term in the glossary has two zh-TW terms.

<!-- statement: rpt.researcher_ux -->
**S35-RPT-004 MUST** — The researcher workspace shows, for every campaign and in both languages, the
epistemic stage of each hypothesis and claim, the state of every other record, open anomalies,
pending registrations and authorizations, budgets with realized consumption, the active envelope and
autonomy level, and every stop reason. No step that has not passed is shown as verified or green;
UNKNOWN, NOT_PERFORMED and INSUFFICIENT_VALIDATION are shown as such; every authorization a
researcher gives is a recorded ReviewItem resolution with actor and time. *Acceptance
(T-S35-RPT-004, deterministic):* UI tests in both locales show each listed element; a fixture with
an unperformed simulation renders NOT_PERFORMED, never a success style; every approve action creates
a ReviewItem resolution event.

### 3.17 Production autonomy without external coding agents (AUTO)

<!-- statement: auto.no_external_coding_agent -->
**S35-AUTO-001 MUST** — The complete production research workflow runs without external coding
agents: production research must not depend on Codex, Claude Code or any other external coding
agent. No stage hands work to such an agent, edits the repository, runs generated code, or waits for
a developer to write model code. Governed model calls through ScientificLLM and ModelRouter are
allowed under the egress, sensitivity and budget gates; they return typed proposals only, with no
shell, raw SDK, arbitrary code or deployment rights. *Acceptance (T-S35-AUTO-001, empirical
acceptance check):* in a deployment-equivalent environment where coding-agent executables are absent
and their network endpoints are blocked, the full workflow runs from a blank workspace to a
bilingual report on the frozen in-envelope cases (before licensing without licensed simulation;
under G9 with it); process, network and repository audit logs show zero coding-agent invocations;
every attempt to reach one is refused and logged; every human intervention is a recorded ReviewItem.
The procedure is deployment-autonomy.md §4.

<!-- statement: auto.deployment_composition -->
**S35-AUTO-002 MUST** — A production deployment contains no coding-agent executable, session,
personal developer login, credential or network route, and no path by which a research stage can
modify the deployed code or configuration. Development tools exist only in the development plane.
Each release records an image inventory and an egress allowlist from which this can be audited.
*Acceptance (T-S35-AUTO-002, deterministic):* a static audit of each release image and egress
allowlist finds no coding-agent binary, package, credential, configuration directory or endpoint
from the maintained denylist, and no writable path from research services to code or configuration;
the audit report is attached to the release.

<!-- statement: auto.out_of_envelope_stop -->
**S35-AUTO-003 MUST** — A request outside the versioned capability envelope (ASM-001) or outside the
active ResearchEnvelope stops safely: the campaign records what is out of scope and creates a
ReviewItem with the exact gap and at most two options. It never asks for a coding agent or a
developer to continue, and it never widens its own envelope. *Acceptance (T-S35-AUTO-003,
deterministic):* out-of-envelope fixtures (unknown model family, unqualified product, exceeded
bound) each produce a stop and a ReviewItem with the gap and options; no outbound connection to a
development endpoint occurs; no envelope row changes.

### 3.18 Identity, permissions, autonomy levels and Owner authority (SEC)

<!-- statement: sec.autonomy_levels -->
**S35-SEC-001 MUST** — Autonomy is set per project by the autonomy levels of governance-security.md:
AL0 manual, AL1 propose-only (the default without an envelope), AL2 envelope-autonomous at zero
cost, AL3 envelope-autonomous with budgeted model and compute use, and AL4 envelope-autonomous with
licensed simulation on qualified workers. The level is a bound of the active ResearchEnvelope and
never exceeds the maximum the Owner set for the project (OD-15). No level covers physical
experiments, fabrication, publication, CONFIRMED, or changes to validators, protocols, thresholds or
policies. A level authorizes actions and spending only: an action it permits, such as an AL3 model
call, admits no hypothesis, creates no evidence and moves no belief; admission, registration,
support and confirmation each need their own record and authority (governance-security.md §9).
*Acceptance (T-S35-SEC-001, deterministic):* for each level, an action of the next level is refused
and an action of the level is permitted; without an envelope only AL1 actions are permitted; an
envelope above the project maximum is refused at creation; an AL3 idea-generation call within the
ceiling is permitted and its output stays stage 1 with no SUPPORTS relation.

<!-- statement: sec.owner_gates -->
**S35-SEC-002 MUST** — Four classes of action need a recorded Owner gate before they happen:
spending money (paid models, paid compute, purchases), using licenses (Lumerical products, seats,
entitlements), physical experiments (fabrication, measurement, lab time) and publication (any
external release of findings, data or claims). An Owner-signed ResearchEnvelope may pre-authorize
money and license use within its ceilings; physical experiments and publication are authorized per
action. Every authorization names actor, time, scope, ceiling and expiry; automation never signs for
the Owner, and a timeout is never consent. *Acceptance (T-S35-SEC-002, deterministic):* each action
class without a covering authorization is refused before any side effect; an expired authorization
covers nothing; a physical-experiment or publication request citing only an envelope is refused.

<!-- statement: sec.project_isolation -->
**S35-SEC-003 MUST** — Discovery records, envelopes, registrations, benchmark material, worker
sessions, caches and evaluator access are scoped to a project and to the reader's current clearance.
A record from another project is never reused without a project occurrence. Sealed evaluation
material is reachable only by the evaluation plane. *Acceptance (T-S35-SEC-003, deterministic):* the
route and repository access matrix extended to discovery records refuses every cross-project read
and write; every worker cache key includes the project id; sealed reads from non-evaluation
identities are refused.

<!-- statement: sec.identity -->
**S35-SEC-004 MUST** — Human account roles stay ADMIN and MEMBER. Project membership, independent
scientific reviewer authorization, independent evaluator assignment, envelope-authorizer enrolment
and worker service identity are separate governance concepts and grant no account role. A second
account of the same natural person never counts as an independent reviewer or evaluator. The SAI 3.4
security decisions A3, A9 and A12 stay open and are not settled here. *Acceptance (T-S35-SEC-004,
deterministic):* the account model admits only ADMIN and MEMBER; granting reviewer, evaluator or
authorizer status changes no account role; enrolment refuses a key already enrolled to another
person.

<!-- statement: sec.least_privilege -->
**S35-SEC-005 MUST** — Every component acts under its own service identity with the least privilege
of the permission matrix in governance-security.md, which is the authority for which identity may
read or write which record class. Database rules hold the matrix for every normal writer;
application checks do not replace them. A change to the matrix needs an ADR and an Owner-visible
ReviewItem. *Acceptance (T-S35-SEC-005, deterministic):* a generated test enumerates every
(identity, record class, operation) cell and expects exactly the matrix's allow or deny at the
database layer, using non-superuser roles.

<!-- statement: sec.owner_stop -->
**S35-SEC-006 MUST** — The Owner can stop any campaign and revoke any envelope or authorization at
any time. A stop or revocation takes effect before the next side effect of every affected Job (it is
checked at reservation and at dispatch); running work is cancelled under ASM-007 with its costs
kept; and the campaign closes as CLOSED_STOPPED with the stop recorded. *Acceptance (T-S35-SEC-006,
deterministic):* after a revocation every subsequent reservation and dispatch under the envelope is
refused; a running fake job is cancelled and its partial cost recorded; the campaign state becomes
CLOSED_STOPPED.

<!-- statement: sec.privilege_change_review -->
**S35-SEC-007 MUST** — A commit that changes a database role or privilege (for example 2a536e9) requires a separate privilege-change review and the Owner's explicit authorisation before it is applied. Passing CI is not authorisation. It is never applied automatically. *Acceptance (T-S35-SEC-007, review):* Review: the Owner and one privilege reviewer review. It passes only if all hold: (1) every commit that changes a database role or privilege has a review record; (2) every such commit has an explicit Owner authorisation record; (3) every unauthorised commit is marked not applicable in the integration list.

<!-- statement: sec.write_precondition -->
**S35-SEC-008 MUST** — LIB writes start only after two things: the previous agent's hand-over has been confirmed by the Owner, and branch permissions have actually been granted. Writes go only to an isolated branch or worktree. Nothing is merged into main, no destructive branch change is made and nothing is deployed to production. An Owner instruction does not by itself grant GitHub permissions. *Acceptance (T-S35-SEC-008, review):* Review: an independent reviewer reviews the state entry. It passes only if all hold: (1) there is a record of the Owner confirming the hand-over; (2) there is evidence that the permissions were actually granted; (3) when either is missing, the next authorised action is recorded as read-only preparation.

<!-- statement: sec.owner_trust_anchor -->
**S35-SEC-009 MUST** — Each deployment has one versioned trust root, established at a recorded initial key ceremony (S35-SEC-021). The ceremony creates, each on its holder's own device, the Ed25519 routine Owner signing key, the governance keys of the threshold configuration decided under Owner decision OD-43 (reference configuration: 2-of-3 independent offline governance keys, S35-SEC-017) and the suspension credentials decided under OD-41, and every new key proves possession by signing its own enrolment payload (S35-SEC-018). The genesis trust-root record (epoch 1) lists every public key with its one purpose, its holder and the threshold; it is signed by every key it lists and written to the Owner trust file outside the database (pinned by deployment configuration in the way G7 `security/reviewer_identity.py` pins review authorities), to the security audit record and as the first entry of the external authority checkpoint log (S35-SEC-020); its SHA-256, the genesis fingerprint, is kept on paper by the Owner and by every governance custodian. The three authority classes of S35-SEC-016 are disjoint: routine Owner signing authority (Owner gates, envelopes, quarantine decisions, enrolments, stops and revocations) belongs only to the active Owner signing key; governance authority belongs only to a threshold of governance keys and signs only authority transitions, never an Owner gate, envelope, review, warrant, publication or research decision; the suspension credentials of the recovery authority sign only emergency suspensions, holds and compromise reports. Each key has exactly one purpose and one holder. Until OD-43 and OD-44 are decided the trust root has no governance keys, no authority transition is possible, and the defaults of S35-SEC-011 and S35-SEC-014 apply. The ceremony also records an identity record for the Owner, every custodian, every suspension-credential holder, the witness and, where the deploying organisation names one under OD-45, the institutional appointing authority: name, role, organisation, the in-person check the witness made (an identity document is inspected and its number is never recorded) and two out-of-band channels that do not depend on the deployment; the genesis record carries the SHA-256 of every identity record (S35-SEC-025, S35-SEC-026). A valid signature or proof of possession establishes key possession only, never the holder's identity, governance authorisation or Owner succession. *Acceptance (T-S35-SEC-009, deterministic):* Deterministic tests on a fixture deployment: the ceremony produces a genesis record whose keys, purposes, holders and threshold verify, whose every proof of possession verifies, and whose genesis fingerprint equals the security audit record, the first checkpoint-log entry and the custodians' paper values; a governance key or a suspension credential signing an Owner gate, envelope, review answer or quarantine decision is refused and creates no record; the Owner signing key offered as a governance signature is not counted; a trust root in which one key holds two purposes or two classes, one person holds two governance keys, the Owner signing key is also a governance key, k is below 2 or n is below k + 1 is refused at start-up; inserting, changing or deleting database rows cannot add, remove or alter any key of the trust root; with OD-43 undecided the trust root has no governance entry and every authority transition is refused. A ceremony record that lacks an identity record, or two registered channels, for any key holder, or whose genesis record does not carry each identity record's SHA-256, is refused at start-up.

<!-- statement: sec.owner_key_rotation -->
**S35-SEC-010 MUST** — A rotation of the Owner signing key is an authority transition (S35-SEC-018): one rotation payload signed by the current Owner signing key, by the new key (proof of possession) and by at least k governance keys of the current epoch (S35-SEC-017); the current Owner signing key alone, or together with the new key, never suffices, so a stolen Owner key cannot rotate authority to a key its thief holds. The transition is announced to the Owner, every governance custodian and the recovery contacts and takes effect only after the notice period of 72 hours [PROPOSED VALUE] passes without a hold (S35-SEC-018), by an atomic commit to a new epoch (S35-SEC-019). The old key then becomes ROTATED: what it signed and what was recorded before the end stays VALID for history, and nothing it signs that is recorded after the end counts. Recorded means the time at which the database, the append-only security audit record and, for authority events, the external checkpoint log accepted the signed record, never a time that the signer claims. The Owner signing key is rotated at least every 24 months [PROPOSED VALUE] and whenever the device holding it is replaced. A rotation creates no Owner decision and re-signs nothing. Each governance signature on a rotation carries that custodian's out-of-band verification of the Owner's identity and of the new key's full SHA-256 fingerprint through a registered channel (S35-SEC-026, procedure R1 of S35-SEC-027); the current key's signature is continuity evidence only while that key is ACTIVE and neither suspended nor reported lost or compromised. *Acceptance (T-S35-SEC-010, deterministic):* Fixture tests: after a committed rotation, a decision signed by the new key verifies; a decision signed by the old key and submitted after the rotation is refused; every decision recorded before the rotation still verifies as VALID in a full replay; a rotation payload missing the current-key, the new-key or a k-th governance signature is refused, in particular one signed only by the current and the new Owner key (scenario AS-02); a rotation with every required signature is not effective before the notice period ends, and a hold during it keeps the old key ACTIVE; the digests of all earlier decisions are unchanged after the rotation; an Owner signing key older than 24 months raises a warning on the governance key screen and a security audit event. A rotation whose governance signatures lack the identity verification, or whose verification compared only the 8-character short code, is refused (scenario AS-17); a continuity signature by a SUSPENDED or reported key is refused as identity evidence (AS-26).

<!-- statement: sec.owner_key_suspension_loss_compromise -->
**S35-SEC-011 MUST** — Any single holder of the Owner signing key, of a governance key or of a suspension credential can sign an emergency suspension at any time, within the bounds of S35-SEC-028; it takes effect locally the moment it is recorded and is appended to the external checkpoint log as soon as the log is reachable (S35-SEC-020). From then on the Owner signing key signs nothing that counts except an Owner stop (S35-SEC-006), an envelope revocation and a hold, which only narrow authority and stay available (whether a hold counts follows the single rule of S35-SEC-035: a hold by a credential that is REVOKED, reported lost or compromised by its own holder, or suspended by k governance keys counts for nothing, and the Owner key suspended only by a single holder or by itself keeps one counting hold per transition); open Owner gates wait, every pending authority transition that relies on the Owner signing key's continuity signature is held (a replacement, revocation or succession of that key is not held by the suspension; the suspension or a compromise report instead voids that key's consent to a pending planned succession, which then continues only as an unplanned succession or lapses, S35-SEC-033), and no envelope, quarantine decision or enrolment is created. A loss is declared by a loss statement; a loss in which theft cannot be excluded is declared as a compromise, by a compromise statement that names the earliest time of suspected exposure (or, if none can be named, the key's activation). Signed by the Owner signing key itself, either statement makes that key REVOKED at once. Signed by anyone else, it suspends the key for at most the bounded period of S35-SEC-028 and opens an investigation, and the key becomes REVOKED only through an authority transition signed by at least k governance keys; no single credential can revoke the Owner key. A suspension that the Owner signing key placed on itself is lifted, and a replacement key takes effect, only through an authority transition signed by at least k governance keys with the new key's proof of possession and their identity verifications (S35-SEC-026, S35-SEC-027), after the notice period of 72 hours [PROPOSED VALUE] passes without an unresolved hold (S35-SEC-018, S35-SEC-019); a suspension signed by anyone else ends at its maximum duration, or earlier when at least k governance keys lift it at once, and its investigation then keeps consequential operations under dual control until the threshold closes it (S35-SEC-028). A suspension credential, a single governance key or the Owner key with fewer than k governance keys can neither lift, extend nor renew a suspension nor install a key; the end of a bounded suspension at its maximum is not a lifting by anyone. Before OD-43 is decided there is no governance authority: a lost or compromised key leaves the deployment suspended until controlled reconstruction (S35-SEC-014). The bounds of S35-SEC-028 hold in every state of Appendix E §1.3, including a deployment with fewer than k usable governance keys (S35-SEC-036). *Acceptance (T-S35-SEC-011, deterministic):* Fixture tests: after a suspension signed by the Owner key, by one governance key or by one suspension credential, an Owner gate, an envelope and a quarantine decision signed by the Owner key are refused, while an Owner stop and an envelope revocation still take effect; a loss or compromise statement signed by the Owner key revokes it at once; one signed by a single suspension credential or a single governance key leaves the key SUSPENDED, not REVOKED, and a replacement signed by that credential alone is refused (scenario AS-03); a replacement with k - 1 governance signatures is refused, and one with k signatures is not effective before 72 hours and is effective afterwards when no hold was recorded (AS-05); a hold recorded in the notice period by the Owner key suspended by a single holder or by itself, or by any other single holder whose hold counts under S35-SEC-035, keeps the replacement pending until a threshold resolution and is reported, and a second hold by the same credential on the same replacement is refused (AS-18, AS-25); with OD-43 undecided every lifting or replacement transition is refused and the deployment stays suspended. A suspension by one suspension credential ends after 72 hours, cannot be extended or repeated by that credential within 30 days, and leaves consequential operations under dual control until k governance keys close the investigation (AS-16, PC-06); k governance keys lift it at once (PC-08). A hold by the Owner key after k governance keys suspended it does not count, while the Owner's contest through the Owner-bound account session still counts (scenario AS-36); a suspension of the outgoing Owner key during a pending planned succession voids its consent (AS-31).

<!-- statement: sec.owner_signature_history -->
**S35-SEC-012 MUST** — Signed governance records are never edited, deleted, re-signed or back-dated. Each Owner-signed record has a verification status, VALID, SUSPECT or INVALID, derived again on every read from the history of the Owner trust file and the recorded times, and a full replay from the genesis anchor yields the same statuses. After a compromise statement, every record signed by that key and recorded at or after the declared exposure time is SUSPECT, whatever signing time it claims: it counts for nothing that needs an Owner authorisation (no reservation or dispatch under a SUSPECT envelope, no publication, no new quarantine effect, no enrolment), and it is listed in an investigation register with the records that depend on it. It stays SUSPECT until the Owner, with a valid key, records for it either a ratification (a new decision, dated when it is recorded, that adopts the same content and leaves the original SUSPECT) or a repudiation (a new decision that withdraws its effect from then on through the existing revocation, quarantine and belief paths). No record is treated as VALID only because it was VALID before the compromise statement, and a ratification never changes the time or content of the record it adopts. Records recorded before the exposure time stay VALID unless the investigation records a repudiation. A SUSPECT record that authorised a consequential scientific decision is also quarantined and released only as S35-SEC-023 states, and the five verification results of S35-SEC-022 are derived for every record. An authority transition that counted towards k a governance signature recorded inside the affected period of a compromised governance key stands only if its other signatures still reach k; otherwise it is SUSPECT, the authority it introduced is SUSPENDED, and only a new transition of the current threshold decides it. *Acceptance (T-S35-SEC-012, deterministic):* Fixture tests with a compromise declared from time T: a record recorded before T is VALID and one recorded after T is SUSPECT, also when it claims a signing time before T; a SUSPECT envelope refuses reservation and dispatch, and a SUSPECT publication authorisation refuses release; a ratification creates a new record dated after it was recorded, while replay still shows the original as SUSPECT; a repudiation leaves the original record byte-identical and withdraws its effect; the database refuses UPDATE and DELETE of signed governance rows and any recorded time other than its own clock; two full replays from the genesis anchor give identical statuses. A transition whose second of two governance signatures falls inside a compromised key's affected period leaves the key it introduced SUSPENDED until a new threshold transition decides it.

<!-- statement: sec.owner_succession -->
**S35-SEC-013 MUST** — A person becomes the Owner only through a succession transition (S35-SEC-018) that names the incoming person and their new Owner signing key, carries the incoming person's acceptance signed with that key (proof of possession), and is signed by at least k governance keys of the current epoch, together with the outgoing Owner signing key and, from each of those k custodians, the outgoing Owner's consent verified through the outgoing Owner's registered channel for a planned succession (S35-SEC-033); the outgoing key's signature alone never establishes that consent. When the outgoing Owner is unavailable (unplanned succession) the governance threshold signs it alone and its notice period is 7 days [PROPOSED VALUE] instead of 72 hours, announced to the outgoing Owner's registered contacts, and a hold by any single authorised holder keeps it pending. Neither a suspension credential, nor a single governance key, nor the outgoing or any other Owner key with fewer than k governance keys can appoint an Owner. The succession takes effect at its committed epoch; earlier decisions keep their status and are not re-signed; the outgoing key becomes ROTATED after a planned succession and REVOKED after an unplanned one, and a governance key the outgoing Owner held is replaced in the same or the next transition. The incoming Owner signs nothing before enrolling MFA (S35-BEN-009). A change of employment, an ADMIN account action, a configuration edit or a database row never makes anyone the Owner. Each governance signature on a succession carries that custodian's out-of-band verification of the incoming person's identity and of the new key's full fingerprint (S35-SEC-026). Where the genesis record names an institutional appointing authority (OD-45), the succession also carries that authority's attestation of the appointment, which each signing custodian verifies through the authority's registered channel; an unplanned succession requires it, and without a named appointing authority an unplanned succession is not possible and only controlled reconstruction remains (S35-SEC-014, S35-SEC-027). A hold by the outgoing Owner key on a succession is a contest that only a resolution with a fresh attestation and fresh identity verifications made after the hold answers (S35-SEC-029). A contest by the outgoing Owner, by key or through the Owner-bound account session (S35-SEC-035), also withdraws the consent of a planned succession, which then continues only as an unplanned succession (S35-SEC-033). *Acceptance (T-S35-SEC-013, deterministic):* Fixture tests: a planned succession with all required signatures makes the incoming key, after the notice period, the only active Owner signing key and leaves every earlier decision VALID and byte-identical (scenario AS-12); a succession missing the incoming acceptance, with fewer than k governance signatures, or signed by an ADMIN account, the signature verifier, a reviewer or authorizer key, a suspension credential or a database writer, is refused; an unplanned succession is not effective before 7 days and a hold during that period keeps it pending; signatures of the outgoing key recorded after the succession do not count; the incoming Owner cannot sign before MFA enrolment. An unplanned succession without a verified attestation of the named appointing authority, or whose identity verification used a contact named in the payload, is refused (scenarios AS-22, AS-27); a planned succession with every verification commits (PC-10). A planned succession whose consent evidence is only the outgoing key's signature, or whose outgoing key is suspended or reported before commit, does not commit as planned: without a named appointing authority it lapses, and otherwise it needs the authority's verified attestation and a new 7-day notice (scenario AS-31).

<!-- statement: sec.owner_recovery_failure -->
**S35-SEC-014 MUST** — Recovery fails when fewer than k governance keys of the current epoch can sign (loss of the governance threshold), when every attempt is held and the threshold cannot resolve the hold, and in every case before OD-43 is decided. If the Owner signing key is still ACTIVE, routine operation continues and only authority transitions are impossible; when it is also lost, revoked by its own loss or compromise statement, or suspended by itself, the deployment stays suspended and is rebuilt only by controlled reconstruction; a suspension or compromise report of the Owner key by any other single holder stays bounded by S35-SEC-028 in this state too and never by itself leads to reconstruction (S35-SEC-036). Reconstruction never continues the old trust root: it creates a new trust root by a new initial ceremony (S35-SEC-009) whose genesis record names the old genesis fingerprint and the old last checkpoint as `reconstructed_from`; the reconstruction record is signed by the new ceremony's keys and by the principal the deploying organisation designated at the old ceremony (OD-41; the institutional appointing authority of OD-45 where one is named), whose identity each new custodian verifies through its registered channel (S35-SEC-026), and, where any old Owner or governance key still works, attested by it; it is announced to the old Owner, every old custodian and every recovery contact and takes effect only after a notice period of 7 days [PROPOSED VALUE] in which a hold signed by any old Owner, governance or suspension credential that is not reported lost or compromised, suspended or revoked stops it until the designated principal resolves the hold with fresh identity verifications (before the resolution, k of the new custodians each reach the hold's holder through that holder's registered channel, S35-SEC-026, and record the holder's identity and stated reason; the resolution is announced to the holder's registered channels and the notice period then restarts); each such credential may hold one reconstruction once (S35-SEC-029). At start-up the deployment compares the genesis fingerprint of its trust root with the first entries of the external checkpoint log and of the security audit record and refuses to start on any difference that such a reconstruction record does not explain; every screen of a reconstructed deployment shows that it was reconstructed, from which old genesis and when. The old deployment's data and signed records are carried over read-only as historical evidence with their statuses frozen; every record signed by a lost key after the last point that can still be verified is SUSPECT; nothing from the old deployment is re-signed by a new key, no old authority is inherited, and work resumes only through new decisions under the new root. Reconstruction never edits an old record and never presents the new Owner as the signer of an old decision. *Acceptance (T-S35-SEC-014, deterministic):* Fixture tests: with OD-43 undecided, a lost key leaves the deployment suspended and every authority transition is refused; with fewer than k governance keys left and the Owner key still ACTIVE, routine Owner gates still work while every transition is refused (scenario AS-07); a contested recovery whose hold the threshold cannot resolve leaves it suspended; a controlled reconstruction produces a new genesis fingerprint with `reconstructed_from` naming the old one, is not effective before 7 days, is stopped by a hold from any old credential that is not reported, suspended or revoked, refuses a second hold by the same credential, imports the old records read-only with a digest list equal before and after the import, marks the records after the last verifiable point SUSPECT and refuses any write to an imported record; a trust root whose genesis differs from the checkpoint log or the audit record without a reconstruction record stops start-up; every page of a reconstructed fixture shows the reconstruction banner; new decisions verify only under the new root; no imported record names the new Owner as its signer. With fewer than k governance keys left and the Owner key ACTIVE, a suspension of the Owner key by one suspension credential ends after 72 hours and leaves consequential operations under dual control instead of leading to reconstruction (scenario AS-32); a reconstruction hold is resolved only after k new custodians have reached its holder through the holder's registered channel, and the notice restarts.

<!-- statement: sec.owner_no_silent_appointment -->
**S35-SEC-015 MUST** — No implementation agent, ADMIN, MEMBER, signature verifier, reviewer, authorizer, service identity, database operator, superuser, single governance custodian or holder of a suspension credential can appoint an Owner, add an Owner, governance or suspension key, lift a suspension, substitute a key or a contact in a pending transition or bypass an Owner gate: these take effect only through authority transitions that chain to the genesis record through the external checkpoint log and carry the threshold of the epoch they replace (S35-SEC-018 to S35-SEC-020), and a configuration, trust-file or database change that does not chain, including a replacement trust root that authorises itself, is refused at start-up and reported. Every lifecycle statement and every refusal is a security audit event (S35-BEN-014) and is announced to the Owner and the recovery contacts. The lifecycle does not change the G0 rules: the pinned review authorities, the automated signature verifier (003h) and its verdicts, the enrolled measurement keys and the reviewer enrolments keep their own rotation and revocation rules, and the lifecycle adds at L4 only the tightenings listed in the compatibility table (the next clause, and the enrolment notice of S35-SEC-031): where an Owner-signed record created one of their enrolments or pins inside a SUSPECT window, that enrolment is SUSPECT too, and the verifier's audit reports the records it judged under it for re-judgement. Causal confirmation (S35-CWG-002) never counts an Owner signature as evidence, so a SUSPECT Owner record blocks only actions that need Owner authorisation and never changes the state of a claim by itself. *Acceptance (T-S35-SEC-015, deterministic):* Adversarial fixture tests: an implementation agent with repository write access, an ADMIN, the verifier role, a reviewer key, the services' role, a database superuser, one governance custodian and one suspension-credential holder each try to insert an Owner or governance key, edit the Owner trust file without a chaining signature, substitute a self-signed replacement trust root, lift a suspension and resolve an Owner gate (scenarios AS-08, AS-09); every attempt is refused, or, for rows the superuser writes directly, ignored by every reader and reported by the audit; each attempt produces a security audit event; an enrolment created by an Owner-signed record inside a SUSPECT window is reported by the verifier audit and stops counting until ratified; no CONFIRMED claim changes state because an Owner record became SUSPECT. A deployment administrator who replaces the new key or the contact in a pending payload fails every custodian's read-back and no transition commits (scenarios AS-17, AS-22).

<!-- statement: sec.authority_classes -->
**S35-SEC-016 MUST** — Authority over a deployment is split into three disjoint classes, and no credential belongs to more than one: (1) routine Owner signing authority, the one ACTIVE Owner signing key, which signs Owner gates, envelopes, quarantine decisions, the purpose-key enrolments of S35-SEC-031, stops, revocations, holds, emergency suspensions and its own loss or compromise statement; (2) governance (root) authority, a threshold of k of n governance keys (S35-SEC-017), which alone authorises authority transitions; (3) recovery authority, the suspension credentials of OD-41, which sign only emergency suspensions, holds of pending transitions and compromise reports. Authority transitions are: Owner key rotation or replacement, Owner succession, enrolment, replacement or removal of a governance key or suspension credential, a change of an identity record or a registered out-of-band channel (S35-SEC-026), a change of the recovery or suspension policy or of the notice periods, a change of the threshold (in particular any reduction), any other change of the trust root, and the lifting of a suspension that the Owner signing key placed on itself; a REVOKED key or credential is never reinstated by anyone. The routine Owner signing key alone never authorises an authority transition; no single credential of any class authorises one; and the routine Owner signing key together with any k - 1 governance keys and every suspension credential cannot reach the threshold, so in the reference configuration the Owner key plus one governance key cannot take over governance. Narrowing actions (stop, revocation, suspension, hold) never widen authority and are accepted from any single authorised holder within the bounds of S35-SEC-028 and S35-SEC-029: a suspension by a holder other than the Owner key lasts at most its maximum duration, each credential may record one such suspension or report per 30 days and one hold per transition, and k governance keys may suspend any credential or lift a bounded suspension at once without notice. No class establishes who a person is: possession of a key is never evidence of identity, continuity, governance authorisation or succession (S35-SEC-025). *Acceptance (T-S35-SEC-016, deterministic):* Model test over the authority state-transition matrix of Appendix E §1.3 on a fixture with one Owner key, three governance keys (k = 2) and one suspension credential: for every subset of these five credentials and every authority transition type, the transition is accepted only when the subset contains at least k distinct governance keys of the current epoch (plus the current Owner key and the new key's proof of possession where §1.3 requires them); every subset with at most one governance key, including the Owner key with one governance key and the suspension credential (scenario AS-04), is refused; a request to reinstate a REVOKED key is refused for every subset; every narrowing action is accepted from each single holder that §1.3 allows and leaves no key with more authority than before. For every subset, a single credential's second suspension within 30 days, its second hold on one transition and its hold on a threshold narrowing action are refused, and no subset with fewer than k governance keys extends a suspension beyond its maximum (INV-11).

<!-- statement: sec.governance_threshold -->
**S35-SEC-017 MUST** — The reference governance configuration is 2-of-3: three governance keys, each generated and held offline by a different named custodian, any two of which authorise an authority transition. It is a [PROPOSED VALUE] subject to Owner decision OD-43; until OD-43 no governance key exists (S35-SEC-009). An alternative institutional configuration is acceptable only if the trust-root check at start-up proves that it keeps the declared security properties: (P1) k is at least 2; (P2) n is at least k + 1, so that losing one governance key leaves the threshold reachable; (P3) every governance key has a distinct holder and no person, device, storage location or administrative account can reach two of them; (P4) the routine Owner signing key and the suspension credentials are not governance keys, so the Owner key plus k - 1 governance keys cannot authorise a transition; (P5) at least k governance keys are held by persons other than the Owner; (P6) a threshold change, in particular a reduction, is itself a transition signed by the current threshold, and the new configuration must again satisfy P1 to P5. Governance keys are kept offline (a hardware token or an air-gapped device, never a networked deployment host or a password manager the deployment can reach), each in a separate location; each custodian keeps a copy of the latest signed checkpoint (S35-SEC-020) and proves possession once a year by signing a fresh challenge, and a key whose custodian cannot do so is treated as lost. The threshold mechanism is k independent Ed25519 signatures over one domain-separated payload (S35-SEC-018); no new cryptographic primitive and no aggregated or shared-secret signature scheme is used. *Acceptance (T-S35-SEC-017, deterministic):* Deterministic trust-root checks: the reference fixture (k = 2, n = 3) is accepted; trust roots violating each of P1 to P5 in turn (k = 1; n = k; two keys with one holder; the Owner key listed as a governance key; only k - 1 custodians other than the Owner) are refused at start-up with the property named; a threshold reduction signed by fewer than the current k is refused, and one whose new configuration violates any property is refused even with the full current threshold; an alternative 3-of-5 fixture passes the same checks and the same scenarios AS-01 to AS-15; a governance key whose annual proof of possession is missing is reported and stops counting towards k; a transition payload carrying fewer than k distinct valid Ed25519 signatures over the exact payload bytes is refused.

<!-- statement: sec.authority_transition_records -->
**S35-SEC-018 MUST** — Every authority transition and every narrowing authority event is a signed record over a canonical, domain-separated payload: the tag `LIB-AUTHORITY-V1`, the event type (for example `owner-rotation`, `owner-succession`, `governance-enrolment`, `threshold-change`, `suspension`, `hold`), the deployment identifier, the current epoch and the SHA-256 of the current trust-root record, the target epoch (current + 1, for transitions), the complete proposed trust-root record (for transitions), for a hold or a resolution the SHA-256 and stable identifier of the pending transition it answers (`pending_transition_sha256`), the signer's key identifier, for a governance signature on a transition the custodian's identity-verification statement (S35-SEC-026), a fresh 256-bit nonce and an expiry at most 7 days [PROPOSED VALUE] after creation. Trust-root records are versioned: each names its epoch, the SHA-256 of the record it replaces, every key with its purpose and holder, and the SHA-256 of every identity record (S35-SEC-025), and each new key in it carries a proof of possession, its own signature over its enrolment payload. Epochs are monotonic. A record is refused if its tag or type does not match its use, its deployment identifier is not this deployment's, its current epoch or record hash is not the current ones, its target epoch is not current + 1, its nonce was seen before in this deployment, it has expired, a signer is not ACTIVE in the current epoch for the class the type requires, the same key or holder is counted twice, or a new key lacks proof of possession. A transition that widens or replaces authority is announced to the Owner, every governance custodian and the recovery contacts when its threshold is complete, and takes effect only if no unresolved hold that counts is recorded during its notice period (72 hours [PROPOSED VALUE], or 7 days for an unplanned succession, a reconstruction or a recovery whose identity verifications were not all made in person); a hold, which any single authorised holder may sign once per transition (S35-SEC-029), binds the transition's SHA-256 and keeps it pending until a fresh threshold-signed resolution withdraws it or restarts the notice period; whether a hold counts follows the single rule of S35-SEC-035: a hold by a credential that is REVOKED, reported lost or compromised by its own holder, or suspended by k governance keys counts for nothing, and the Owner key suspended only by a single holder or by itself keeps one counting hold per transition, and narrowing actions cannot be held. A replacement trust root must be signed by the threshold of the currently trusted epoch and must itself satisfy S35-SEC-017; a root that authorises itself is never accepted. *Acceptance (T-S35-SEC-018, deterministic):* Deterministic tests: replaying a historical recovery or rotation request, byte-identical or with a new nonce but its old epoch, is refused with the reason named (scenario AS-10); a payload with the tag of another type, another deployment identifier, an expired time, a reused nonce, a target epoch other than current + 1, a duplicated signer or a new key without proof of possession is refused; a transition signed by the full threshold is not effective before its notice period ends, a hold by any single holder keeps it pending, a second hold by the same credential on the same transition and a hold naming another transition's hash are refused, and only a fresh threshold-signed resolution restarts or withdraws it (AS-18); a self-signed replacement trust root and one signed by a superseded epoch's keys are refused; every refusal is a security audit event. A hold by the Owner key suspended by one suspension credential keeps a replacement pending, while a hold by the Owner key after k governance keys suspended it is refused as not counting (scenario AS-36).

<!-- statement: sec.atomic_authority_transition -->
**S35-SEC-019 MUST** — An authority transition is committed atomically, with the external checkpoint log (S35-SEC-020) as the point of commit: after verification the deployment creates the checkpoint object of the target epoch in the log with a create-only (if-absent) write, and only when that write succeeds does it commit the new trust-root record to the Owner trust file and the database lifecycle view in one transaction. On restart after a crash the log decides: if the target epoch's checkpoint exists, the local commit is completed (rolled forward) from the signed record; if it does not, the transition did not happen and stays pending or expires. Of two concurrent transitions from the same epoch only the one whose checkpoint was created first is committed; the other is refused as stale and must be signed again against the new epoch. At no observable point are two Owner signing keys ACTIVE, or an old and a new configuration both in force; actions evaluated during a transition use the last committed epoch. *Acceptance (T-S35-SEC-019, deterministic):* Fault-injection tests on the fixture: a crash after the log write and before the local commit leaves, after restart, the new epoch committed and the old key ROTATED; a crash before the log write leaves the old epoch in force and the transition pending; two transitions from the same epoch submitted concurrently (100 repetitions with randomised interleaving under a fixed seed) always yield exactly one committed epoch and one stale refusal; a reader polling during the transition never observes two ACTIVE Owner keys or a mixed configuration (scenario AS-15).

<!-- statement: sec.rollback_external_anchor -->
**S35-SEC-020 MUST** — Rollback protection does not rely on the mutable application database or the Owner trust file: the mutable application database alone is not sufficient against a malicious database administrator, who can restore or rewrite it, and a configuration administrator can replace the trust file. The external trust anchor is (a) the authority checkpoint log, an append-only store outside the deployment's administrative domain whose entries are create-only objects keyed by epoch or event sequence and the SHA-256 of the signed payload: threshold-signed checkpoints of each committed trust-root record, and narrowing events signed by their single holder; it is held, as decided under OD-44, in a storage account with a retention lock that the deployment's administrators cannot overwrite or delete, or in a public append-only transparency log; and (b) the copy of the latest signed checkpoint kept offline by each governance custodian (S35-SEC-017), against which every custodian checks the current epoch and record hash of a payload before signing it. At start-up, before every authority transition and at least every 15 minutes [PROPOSED VALUE], the deployment reads the latest checkpoint; if its own trust root, its database lifecycle view or a restored backup is behind the log, it refuses every action that needs Owner or governance authority until it has re-applied the logged events (it re-applies, never re-signs), and it never re-activates a key that the log shows SUSPENDED, ROTATED or REVOKED; until its first successful read of the log in the current process confirms that its trust root equals the log it serves only read-only and narrowing actions, whatever time has passed; if the log cannot be read after such a confirmed read, it refuses those actions once 15 minutes have passed and serves read-only and narrowing actions. Every reader verifies the signatures of every log object; an object whose signatures do not verify, or a transition object with fewer than k governance signatures, is ignored as if absent and raises a security alert, and the committed record of an epoch is the first valid object for it in the log's own order (S35-SEC-030). An emergency suspension or hold takes effect locally at once and is written to the trust history, the security audit record and the log; a lifecycle event is never only in the database. Until OD-44 is decided no authority transition is offered. *Acceptance (T-S35-SEC-020, deterministic):* Deterministic tests: restoring a database backup taken before a suspension, a revocation or a committed rotation and starting the deployment leaves the suspension in force and the revoked or rotated key refused (scenario AS-11), and the restore drill of S35-NFR-005 shows a suspension recorded 10 minutes before the incident still in effect after the restore; a trust file rolled back to an earlier epoch is refused at start-up; a transition payload whose current epoch is older than a custodian's checkpoint copy is refused by the custodian tool; with the log unreachable after a confirmed read, Owner-gated actions are refused after 15 minutes while stops and suspensions still take effect, and with the log unreachable from start-up they are refused from the first minute (AS-11b); garbage or under-signed objects written under a future epoch are ignored and alerted and do not pre-empt the valid transition (AS-21); a log entry cannot be overwritten or deleted with the deployment's own credentials (storage policy check); a database administrator who edits the lifecycle tables directly changes no verification result (scenario AS-08).

<!-- statement: sec.key_ceremony_governance_key_lifecycle -->
**S35-SEC-021 MUST** — The initial key ceremony is recorded: the Owner, every governance custodian and a witness designated by the deploying organisation who holds no key take part; each key holder generates their own key on their own offline device; the ceremony record lists each holder, device identifier, public-key fingerprint, purpose and proof of possession and is signed by the witness and by every key holder. A governance key is rotated at least every 36 months [PROPOSED VALUE] and when its custodian or device changes, by a transition signed by k governance keys and the new key's proof of possession; the outgoing key becomes ROTATED. A lost governance key is reported by its custodian, stops counting towards k at once, and is replaced by a transition signed by k of the remaining keys; a compromised governance key is reported by its custodian or by k other governance keys, stops counting at once and is REVOKED by a transition of the remaining threshold, and S35-SEC-012 decides the transitions it signed inside its affected period. A suspension credential cannot suspend or revoke a governance key. Losing governance keys until fewer than k remain is a loss of governance authority (S35-SEC-014); the deployment raises a warning as soon as fewer than k + 1 usable governance keys remain, so that a replacement can be made while the threshold is still reachable. *Acceptance (T-S35-SEC-021, deterministic):* Fixture tests: the ceremony record verifies with every holder's and the witness's signature and matches the genesis record; losing one of three governance keys and replacing it with a transition signed by the other two, with the new key's proof of possession and after the notice period, yields a trust root that again satisfies P1 to P5 and in which the lost key counts for nothing (scenario AS-06); a replacement signed by one remaining key is refused; a report by a suspension credential against a governance key changes nothing but a security audit event; with two of three keys left the governance key screen and the audit record raise the k + 1 warning; a governance key older than 36 months raises a warning.

<!-- statement: sec.signature_status_dimensions -->
**S35-SEC-022 MUST** — For every signed governance record the system derives, on every read and identically in a full replay, five separate results and shows them separately, never folded into one: (1) signature validity, whether the signature verifies over the exact domain-separated payload with the stated public key; (2) authorisation at signing, whether that key was ACTIVE for that purpose in the trust-root epoch in force at the record's recorded time and the action was inside that class's scope; (3) the current trust status of the key (ACTIVE, SUSPENDED, ROTATED or REVOKED); (4) compromise status, NONE or SUSPECT, from the compromise statements and affected periods of S35-SEC-012 and S35-SEC-023; (5) evidence eligibility for consequential scientific decisions, ELIGIBLE, QUARANTINED or INELIGIBLE. A record is ELIGIBLE only if (1) and (2) hold, (4) is NONE or the record has been ratified after the independent review of S35-SEC-023, and every record it depends on is ELIGIBLE; a valid signature from a compromised key never implies trustworthy authorisation. A key's later rotation does not change the results for what it signed before its end. The original signature, the signer's key identifier, the authority epoch, the recorded time and the evidence provenance are kept unchanged for every record. *Acceptance (T-S35-SEC-022, deterministic):* Fixture tests over records signed before and after a rotation and before and after a declared exposure: each of the five results is reported separately in the API and on the screen; a record with a valid signature from a key that was not ACTIVE for its purpose at its recorded time fails authorisation and is INELIGIBLE; a valid signature recorded after a compromised key's exposure is SUSPECT and QUARANTINED, not ELIGIBLE; a record signed by a key that was later ROTATED stays ELIGIBLE; a record that depends on a QUARANTINED record is QUARANTINED; two full replays give identical results for all five dimensions (scenario AS-13).

<!-- statement: sec.compromise_quarantine -->
**S35-SEC-023 MUST** — When a compromise statement or report is recorded for any key, the system defines the affected period, from the declared earliest exposure (or the key's activation when no exposure time is declared) to the moment the key stopped counting, and computes the dependent decisions: every record signed by the key and recorded in that period, and, transitively, every enrolment, envelope, registration, run, evidence item, belief event, claim transition, publication authorisation and authority transition that depends on one of them. Each of these approvals and conclusions is QUARANTINED for every consequential scientific decision (a reservation or dispatch under an affected envelope, an admission of affected evidence, a CONFIRMED transition, a publication or an external release) until an authorised independent review records, per record, a ratification or a repudiation. The review is made by an enrolled independent reviewer who signed none of the affected records and is not their author, together with a valid Owner signing key; a CONFIRMED claim or a publication additionally passes again through the unchanged Causal Warrant Gate and the publication Owner gate (S35-CWG-002, S35-SEC-002). A compromise report against the Owner signing key by a credential other than the key's own holder quarantines provisionally: consequential use is refused at once, and when at least k governance keys confirm the report the quarantine stands as above, while when they reject it the provisional flags end, the report, its rejection and every record staying byte-identical in the history; a report against a governance key by anyone other than its custodian quarantines nothing (S35-SEC-021). Quarantine is a flag, not a state change: no claim changes state because of it, and nothing is released in bulk. Historical records are never deleted, edited, re-signed, back-dated or rewritten; a ratification is a new record that adopts the content and leaves the original SUSPECT. Compromise of a full governance quorum (k governance keys) is a residual trust assumption that this design does not defend against: such an attacker can authorise transitions, and only the notice period, the holds of other holders and the external checkpoint log make the takeover visible. *Acceptance (T-S35-SEC-023, deterministic):* Fixture tests with an Owner-key compromise declared from time T (scenario AS-14): every record signed by the key after T and every dependent envelope, registration, evidence item, claim transition and publication authorisation is listed in the investigation register and QUARANTINED; a reservation, dispatch, admission, CONFIRMED transition or publication relying on a QUARANTINED record is refused; the claim states and record bytes are unchanged; a release signed by the Owner alone, or reviewed by a reviewer who signed an affected record, is refused; a release after a qualifying independent review lifts the quarantine of that one record only; with no exposure time declared, the affected period starts at the key's activation. A report by a single suspension credential that k governance keys reject ends the provisional quarantine of every record it flagged without changing any record's bytes (scenario AS-19); a provisionally quarantined record can also be released one by one by the review above (AS-23).

<!-- statement: sec.authority_adversarial_acceptance -->
**S35-SEC-024 MUST** — The authority lifecycle is accepted only by the deterministic scenario suite of Appendix E §1.2, run on a fixture deployment with a fixed clock and fixed keys: the fifteen adversarial and recovery scenarios AS-01 to AS-15 (valid routine approval; stolen routine Owner key; stolen single recovery or governance credential; Owner key with one governance key; legitimate Owner-key loss and recovery; loss and replacement of one governance key; total recovery-authority loss; unauthorised database or application administrator; unauthorised implementation agent; replay of a historical recovery request; rollback to a revoked trust-root version; legitimate Owner succession; historical signature and authorisation verification; evidence quarantine after compromise; crash or concurrency during a trust-root transition) and, added in candidate.9, AS-11b and AS-16 to AS-30 (restore with the log unreachable at start-up; repeated suspension; key substitution by a deployment administrator; repeated holds; false compromise reports; a suspension credential resisting its removal; log pre-emption; a forged contact; unavailable custodians; concurrent transitions on one subject; a contested recovery; continuity claimed with a compromised key; a forged institutional appointment; a stolen Owner key obstructing its replacement; puppet enrolments; audit access during containment), each with its given state, action and expected result, and the positive controls PC-01 to PC-05, which show that legitimate rotation, recovery, governance-key replacement, hold resolution and quarantine release succeed, and PC-06 to PC-10 (dual-controlled work after an unconfirmed suspension, recovery with remote verification, immediate threshold lifting, an Owner stop through the account session, planned institutional succession). A model test enumerates the authority state-transition matrix of Appendix E §1.3 (every state, event and subset of the fixture's credentials) and checks the safety invariants INV-1 to INV-9 and, added in candidate.9, INV-10 to INV-16 (liveness, bounded single-credential power, possession is not identity, no single path to an Owner change, dual control during an investigation, one pending transition per subject re-verified at commit, audit access never blocked) after every permitted transition. Passing this finite suite shows that the specified model and the implementation agree on these cases; it does not prove that the design is secure against every attack. Candidate.10 adds AS-31 to AS-36 (a stolen Owner key starting a planned succession to an accomplice; a stolen suspension credential in a deployment with degraded governance; a puppet second authoriser enrolled by a stolen Owner key; suspensions chained by different credentials; an identity record supplied by the deployment with a changed channel; the single hold rule), PC-11 and PC-12 (a planned succession submitted again after a bogus suspension; consequential work with a qualifying second authoriser), TM-31 to TM-35 and INV-17 to INV-20 (no succession on a key signature alone, suspension bounds in every state, no puppet second authoriser, one hold rule). Candidate.11 adds AS-37 (a deployment administrator who also holds a stolen Owner key pins a new review-key enroller during an investigation) and extends INV-19 to keys of every enroller. *Acceptance (T-S35-SEC-024, deterministic):* CI job on the fixture deployment: all thirty-eight scenarios (AS-01 to AS-37 and AS-11b) and twelve positive controls give exactly their expected results; the model test covers every row of §1.3 and every subset of the five fixture credentials, finds no permitted transition that violates INV-1 to INV-20, and finds every transition that §1.3 refuses refused by the implementation; removing any scenario, control, matrix row or invariant from the suite fails the job (suite manifest compared with Appendix E §1.2 and §1.3); the job report states that it is not a proof of universal security.

<!-- statement: sec.possession_identity_separation -->
**S35-SEC-025 MUST** — The authority lifecycle treats five facts as separate, each with its own evidence, and never infers one from another (Appendix E §1.6): key possession (a proof of possession, necessary and never sufficient); identity binding (the holder of a key is the natural person named in a committed identity record, evidenced only by the out-of-band verifications of S35-SEC-026); identity continuity (the new key is held by the same person as the old one, evidenced by identity binding and, for a rotation, by the outgoing key's continuity signature while that key is ACTIVE and not suspended or reported); governance authorisation (k governance signatures of the current epoch); and Owner succession (the outgoing Owner's consent for a planned succession, verified by each of k signing custodians through the outgoing Owner's registered channel and void once the outgoing key is suspended, reported, revoked, under investigation or contested, the outgoing key's signature being necessary and never sufficient (S35-SEC-033), or the verified attestation of the institutional appointing authority named in the genesis record under OD-45). A signature, a proof of possession, an account, a session, a database row, a contact named in a payload or held by the deployment, or a matching short code never establishes identity, continuity or succession. Identity records hold a person's name, role, organisation, the witness's in-person check and two out-of-band channels that do not depend on the deployment and are not administered by the deployment's administrators or within the deployment's administrative domain; the trust-root record carries each record's SHA-256, and changing a person, role or channel is an authority transition announced to the old and the new channels. *Acceptance (T-S35-SEC-025, deterministic):* Model test over Appendix E §1.3: no Owner, governance or suspension key becomes ACTIVE in any explored run unless the committing record carries, from each of k custodians, an identity verification through a registered channel (INV-12); a transition whose only identity evidence is a proof of possession, a continuity signature of a SUSPENDED, reported or REVOKED key, a contact named in the payload or a matching short code is refused (TM-28; scenarios AS-17, AS-22, AS-26); a change of an identity record or channel is refused without k governance signatures and is announced to the old channels. A planned succession whose only consent evidence is the outgoing Owner key's signature is refused (scenario AS-31).

<!-- statement: sec.identity_binding_out_of_band -->
**S35-SEC-026 MUST** — Before signing a transition that installs a key, a resolution after a contest, or an identity attestation, each governance custodian's offline tool decodes the payload and shows the full difference between the current and the proposed trust root: every added, removed or re-purposed key with its full SHA-256 fingerprint, purpose and holder, and every changed identity-record field. The custodian then reaches the key's holder through a channel registered in the committed identity record (or, for a person not yet recorded, in person or through the appointing authority's registered channel), never through a contact named in the payload, the request, a message or the deployment; the holder reads the key's full 64-character fingerprint from their own device and the custodian compares all of it with the decoded payload. The custodian's signature covers a verification statement naming the subject, the fingerprint, the method (in person, or a call or video call the custodian placed to a registered channel), the channel identifier and the time; k such independent statements are required. On any mismatch the custodian refuses and records a mismatch report. The 8-character short code shown by the product is a transport check that the right payload was downloaded and is never content verification. Notice of every pending transition is sent by the custodians' tools and by a watcher of the external checkpoint log outside the deployment's administrative domain to the registered channels of the Owner, every custodian and every suspension-credential holder; the deployment's own notifications are additional and never the only notice. A deployment administrator alone can therefore never swap the Owner key. The offline tool uses only identity records whose SHA-256 equals the hash in the trust-root record of the custodian's own offline checkpoint copy (Appendix E §1.4); an identity record supplied by the deployment that does not match is refused and recorded as a mismatch report. A registered channel is never one that the deployment's administrators administer or that lies within the deployment's administrative domain. *Acceptance (T-S35-SEC-026, deterministic):* Fixture tests with simulated out-of-band channels that the deployment cannot write: a deployment administrator who replaces the new key in a pending recovery payload is shown by each custodian tool as the only added key, the 64-character read-back fails, both custodians refuse and record a mismatch report and the transition expires (scenario AS-17); a short-code match alone is not accepted as a verification; a verification through a contact named in the payload is refused and the person reached through the registered channel denies the request (AS-22); with the deployment's notification service suppressed, the notices still reach every registered channel; a transition with k − 1 verification statements is refused. An identity record supplied by the deployment whose registered telephone number was changed does not match the custodian's offline checkpoint hash; the tool refuses to use it and records a mismatch report, and the custodian reaches the person through the channel of the matching record (scenario AS-35).

<!-- statement: sec.owner_key_change_procedures -->
**S35-SEC-027 MUST** — Every change of an Owner key follows exactly one procedure of Appendix E §1.6, and each needs the new key's proof of possession, k governance signatures and k identity verifications (S35-SEC-026): R1 normal rotation (the Owner holds the ACTIVE key and no suspension, report or investigation is open): the outgoing key's continuity signature, 72-hour notice, outgoing key ROTATED; R2 lost-key recovery (theft is not suspected): no continuity signature, verifications made in person or by a call or video call the custodian placed to a registered channel, 72-hour notice when every verification was in person and 7 days otherwise, outgoing key REVOKED; R3 compromised-key replacement (theft cannot be excluded): as R2, the compromise statement fixes the exposure time first, the compromised key's signatures are never continuity evidence, its affected period is SUSPECT and QUARANTINED; R4 institutional succession: the incoming person's identity and key verified, the attestation of the appointing authority named in the genesis record (OD-45) verified through its registered channel (required for an unplanned succession), the outgoing key and the outgoing Owner's consent verified by each signing custodian through the outgoing Owner's registered channel when planned (S35-SEC-033), 72-hour notice when planned and 7 days when unplanned; R5 governance-key or suspension-credential change: verifications by custodians other than the subject, continuity signature for a rotation. A hold by the subject key (the key being replaced, rotated or succeeded) is a contest: a resolution that continues the transition carries k fresh identity verifications made after the hold, and for a succession a fresh attestation. *Acceptance (T-S35-SEC-027, deterministic):* Fixture tests: normal rotation, lost-key recovery with in-person and with remote verifications, compromised-key replacement and planned institutional succession each commit after their notice periods (PC-01, AS-05, PC-07, AS-12, PC-10); a rotation submitted with the continuity signature of a reported key is refused (AS-26); a forged appointment is refused (AS-27); a contest by the subject key is answered only by a resolution with k fresh verifications made after it, and a second hold by that key is refused (AS-25, AS-28); a recovery with one remote verification has a 7-day notice. A planned succession started with a stolen outgoing key is refused by every custodian whose call to the outgoing Owner's registered channel is answered with a refusal, and becomes void once that key is suspended (scenario AS-31).

<!-- statement: sec.bounded_emergency_suspension -->
**S35-SEC-028 MUST** — An emergency suspension of the Owner signing key signed by a holder other than that key takes effect at once and lasts at most 72 hours [PROPOSED VALUE] from its recording. No single credential can extend, renew or restart it; each credential may record at most one such suspension or compromise report per rolling 30 days [PROPOSED VALUE], a later one being refused and audited; suspensions by different credentials do not extend one another. Before the maximum, at least k governance keys may confirm it (a threshold suspension of at most 30 days [PROPOSED VALUE] per confirmation, renewable only by k governance keys), lift it at once without notice, start a replacement (S35-SEC-027) or revoke the key. When the maximum passes with no threshold decision the suspension ends and its investigation stays open: routine and narrowing work continues, and every consequential operation (an Owner gate for money, licences, physical experiments or publication, a new or widened envelope, an enrolment, a quarantine release or ratification, a CONFIRMED transition) needs, besides the Owner key, the independent second authorisation of an enrolled envelope authorizer or independent reviewer who is not the Owner and whose key qualifies under S35-SEC-034, any irreversible action other than a narrowing action counting as consequential, until k governance keys close the investigation; the deployment escalates daily to every custodian's registered channels. A suspension the Owner key places on itself is not bounded by this statement and is lifted as S35-SEC-011 states. A suspension holds only pending transitions that rely on the suspended key's continuity signature; it never holds a replacement, revocation or succession of that key, a governance transition or a threshold narrowing action, and never affects a governance key. No suspension, hold, containment, quarantine or stale checkpoint ever refuses an authorised reader access to the security audit record, the investigation register, the authority status or the checkpoint history. A suspension or compromise report of the Owner key voids that key's consent to a pending planned succession, which then continues only as an unplanned succession or lapses (S35-SEC-033). These bounds hold in every state, including a deployment with fewer than k usable governance keys, and suspensions by different credentials within one investigation end at the latest 72 hours after its first suspension (S35-SEC-036). *Acceptance (T-S35-SEC-028, deterministic):* Fixture tests with a fixed clock: one suspension credential suspends the Owner key and tries again after 1 hour, 71 hours, 10 days and 29 days; only the first takes effect, it ends at hour 72, and afterwards a money Owner gate signed by the Owner key alone is refused while the same gate with an independent second authorisation is accepted (scenario AS-16, PC-06); with every custodian unreachable for 10 days no permanent freeze occurs and daily escalations are sent (AS-23); k governance keys lift a bounded suspension at once (PC-08); a pending replacement of the suspended key is not held by the suspension; during every suspension, hold and quarantine an authorised audit reader can read every audit and investigation view (AS-30); the model test finds no run in which a single credential keeps the Owner key suspended longer than 72 hours (INV-11). A second authorisation by a key that the Owner key enrolled during the investigation, or less than 30 days before it, is refused (scenario AS-33); a second suspension by another credential within the same investigation does not extend the first beyond its hour 72 (AS-34).

<!-- statement: sec.threshold_narrowing_bounded_holds -->
**S35-SEC-029 MUST** — At least k governance keys other than the subject may suspend any governance key, any suspension credential or the Owner signing key at once; such a narrowing action cannot be held, and from its recording the suspended credential counts for nothing and its pending suspensions, holds and unconfirmed reports are void, while staying in the history. A hold binds the SHA-256 and stable identifier of one pending widening transition; each credential may hold a given transition once; whether a hold counts follows the single rule of S35-SEC-035: a hold by a credential that is REVOKED, reported lost or compromised by its own holder, or suspended by k governance keys counts for nothing, and the Owner key suspended only by a single holder or by itself keeps one counting hold per transition; stops, revocations, suspensions, threshold liftings and threshold suspensions cannot be held. A hold by the subject of the transition is a contest (S35-SEC-027). A compromise report against a governance key by anyone other than its custodian changes nothing but a security audit event. At most one transition per subject (the Owner identity, one governance key or one suspension credential) is pending at a time, and at commit k is re-verified against the credential states recorded up to the commit: a transition whose counting signatures fall below k lapses instead of committing. With at least k honest and available custodians, every legitimate transition therefore commits within its notice period times (1 + H) plus H resolution times, where H is the number of hold-capable credentials of the epoch (INV-10). *Acceptance (T-S35-SEC-029, deterministic):* Fixture tests: a stolen suspension credential holds a rotation, is answered, and its second and third holds on the same transition are refused (AS-18); k governance keys suspend that credential at once, after which its hold, suspension and report count for nothing and the replacement commits (AS-20, PC-08); a hold naming a narrowing action is refused; a second transition on the Owner identity is refused while one is pending, and a pending transition whose signer was suspended before commit lapses (AS-24); the model test checks INV-10, INV-11 and INV-15 over every state, event and credential subset. Every statement and table that names a hold applies this one rule (scenario AS-36).

<!-- statement: sec.checkpoint_log_startup_validity -->
**S35-SEC-030 MUST** — After every start of a deployment process, no action that needs Owner or governance authority is served until a successful read of the external checkpoint log has confirmed that the local trust root equals the latest valid checkpoint; until then only read-only and narrowing actions are served, whatever time has passed, and the stale-checkpoint banner and a security alert are raised. The 15-minute freshness window of S35-SEC-020 starts only after such a confirmed read. Log objects are keyed by epoch (or event sequence) and the SHA-256 of their signed payload, so that writing a key does not pre-empt another object; every reader verifies each object's signatures and the threshold of the epoch it claims; an invalid or under-signed object is ignored as if absent and raises a security alert; and the committed record of an epoch is the first valid object for it in the log's own order. *Acceptance (T-S35-SEC-030, deterministic):* Fixture tests: with the network path to the log blocked from start-up, Owner-gated actions are refused at 1 minute and at 20 minutes while stops and suspensions take effect, and after the log becomes reachable a restored epoch-1 trust root is brought to epoch 2 and the revoked key stays refused (scenario AS-11b); objects written under the next epoch with garbage content or a single governance signature are ignored with an alert and the valid transition commits as that epoch (AS-21).

<!-- statement: sec.purpose_key_enrolment -->
**S35-SEC-031 MUST** — Each purpose key of Appendix E §1 has one enroller, stated in Appendix E §1.8: independent scientific reviewer keys by the review-key enroller pinned by deployment configuration (G7 `review_cli.py` enrol), verification-authorizer keys by the verification-authorization trust root of the G0 line `011w`, measurement keys and the automated signature verifier under the G0 line, and envelope-authorizer keys and any purpose that OD-31 or OD-14 later assigns to the Owner signing key by that key; those G0 rules are unchanged. Every enrolment is announced to the Owner's, every custodian's and every suspension-credential holder's registered channels. An enrolment signed by the Owner signing key takes effect only after 24 hours [PROPOSED VALUE] without an unresolved hold; each credential may hold it once, and after a hold it takes effect only when the Owner key re-signs it together with one custodian's out-of-band verification of the enrolled person (S35-SEC-026). The Owner signing key never enrols a governance key, a suspension credential or an Owner key; those are authority transitions. The response target for a custodian or suspension-credential holder to an Owner-signed enrolment notice is 12 hours [PROPOSED VALUE], inside its 24-hour notice (Appendix V §V2.2 W9, W10). *Acceptance (T-S35-SEC-031, deterministic):* Fixture tests: an envelope-authorizer enrolment and an automated-verifier enrolment signed by a stolen Owner key are announced, are not effective for 24 hours, are held by one custodian and lapse without the re-signature and the custodian's verification (scenario AS-29); a legitimate enrolment with no hold takes effect after 24 hours; a reviewer enrolment by the pinned enroller follows the unchanged G0 rule and is announced; an Owner-key enrolment of a governance key is refused. An Owner-signed envelope-authorizer enrolment is announced to the suspension-credential holder's registered channel, who holds it while every custodian is unreachable (scenario AS-33).

<!-- statement: sec.owner_narrowing_session -->
**S35-SEC-032 MUST** — An Owner stop (decision D1a of Appendix V §V5) and an envelope revocation (D2) are narrowing actions and are accepted either signed by the Owner signing key or through the Owner-bound account session: the account named for the Owner in the committed identity record, with MFA, and for an envelope revocation a re-authentication. Neither needs a signing key, both stay available while the Owner signing key is suspended or the checkpoint is stale, and neither widens any authority; every widening Owner decision still needs the Owner signing key. *Acceptance (T-S35-SEC-032, deterministic):* Playwright e2e and fixture tests: with the Owner key SUSPENDED, the Owner stops a campaign through the account session with MFA and revokes an envelope with re-authentication, and both take effect and are recorded (PC-09); an ADMIN or MEMBER session cannot do either; an Owner-session request that widens authority (a new envelope, a gate approval) is refused without the signing key.

<!-- statement: sec.planned_succession_consent -->
**S35-SEC-033 MUST** — A succession is a planned succession only while the outgoing Owner's consent is established as an identity fact, never by a key: each of the k signing custodians reaches the outgoing Owner through a channel registered in that person's committed identity record (never a contact named in the payload, the request, a message or the deployment), the outgoing Owner reads back the SHA-256 of the succession payload and the incoming key's full fingerprint and states consent, and the custodian records the method, channel, time and read-back in their identity-verification statement (S35-SEC-026). The outgoing Owner signing key's signature on the succession is necessary for a planned succession and never sufficient. The consent is void, and the transition is no longer a planned succession, when at any time between its submission and its commit the outgoing Owner key is SUSPENDED, reported lost or compromised by anyone, or REVOKED, when an investigation of that key is open, or when the outgoing Owner contests it by key or through the Owner-bound account session (S35-SEC-035). A succession whose consent is void continues only as an unplanned succession: it needs the verified attestation of the appointing authority named in the genesis record (OD-45) and k fresh identity verifications, and its 7-day notice starts again from the voiding; without a named appointing authority it lapses. After k governance keys have lifted the suspension, rejected the report or closed the investigation, a new planned succession may be submitted with fresh consent verifications. A suspension never holds a succession; it voids the outgoing key's consent. No succession commits without either the outgoing Owner's consent verified in this way by k custodians while the outgoing key stayed ACTIVE, unreported, outside any investigation and uncontested until commit, or the appointing authority's verified attestation. *Acceptance (T-S35-SEC-033, deterministic):* Fixture tests with the appointing authority not named (OD-45 default): an attacker holding O1 signs a planned succession to an accomplice's key with the accomplice's acceptance; each custodian calls P0's registered channel, P0 refuses, and no custodian signs; with the custodians' consent verifications replaced by O1's signature alone the transition is refused; when S1 suspends O1 during the notice period of a planned succession the consent is void and the transition lapses, and with an appointing authority named it continues only with the authority's verified attestation and a restarted 7-day notice (scenario AS-31; matrix TM-32); after G1 and G2 lift a bogus suspension, a new planned succession with fresh consent verifications commits after 72 hours (PC-11); the model test finds no run in which a succession commits on the outgoing key's signature without verified consent or attestation (INV-17).

<!-- statement: sec.containment_second_authorisation -->
**S35-SEC-034 MUST** — While an investigation of the Owner key is open (CONTAINED, or a deployment with fewer than k usable governance keys under S35-SEC-036), the independent second authorisation that S35-SEC-028 requires for a consequential operation is valid only from a person other than the Owner whose key qualifies: whatever its enroller (the Owner signing key, the review-key enroller pinned by deployment configuration, the verification-authorization trust root of the G0 line, Appendix E §1.8, or any other), a key qualifies only if its enrolment took effect without a hold at least 30 days [PROPOSED VALUE] before the investigation opened and before the earliest exposure time named in any compromise statement or report of the investigation (the Owner key's activation when none is named). For this rule the time of an enrolment is the time of its entry in the external authority checkpoint log (S35-SEC-020), to which the deployment writes every purpose-key enrolment, by any enroller, as a create-only object naming the key, its purpose and its enroller when the enrolment takes effect; it is never taken from the application database, the enrolment payload, the deployment configuration or a review-authorities file, and a key whose enrolment has no such entry never qualifies. A key enrolled, by any enroller, during the investigation or less than 30 days before it or before the named exposure time never qualifies; in particular a key enrolled by the Owner signing key later, or during the investigation, never qualifies, and pinning a new review-key enroller (`LAB_BRAIN_REVIEW_AUTHORITIES`) or changing the G0 verification-authorization trust root makes no key qualify sooner. This rule decides only who may give the second authorisation during an investigation; it does not change who may enrol a key for its own purpose (the G0 enrolment rules are unchanged). Consequential operations include, besides those listed in S35-SEC-028, every irreversible action other than a narrowing action (stop, revocation, suspension, hold): in particular a dataset quarantine decision (D13b of Appendix V §V5, which has no lifting), any deletion and any external release. Every Owner-signed enrolment is announced, besides the Owner and the custodians, to every suspension-credential holder's registered channels, and each of them may hold it once (S35-SEC-031). Without a qualifying second authoriser, consequential operations wait for k governance keys to close the investigation; routine and narrowing work continues. *Acceptance (T-S35-SEC-034, deterministic):* Fixture tests with O1 truly stolen and every custodian unreachable for 10 days: the attacker enrols an envelope-authorizer key E_x with O1 before S1 suspends O1; the notice reaches S1's holder, who holds it; and with the hold removed from the fixture, after the suspension ends a money Owner gate and a dataset quarantine decision (D13b) signed by O1 with E_x's second authorisation are refused because E_x was enrolled less than 30 days before the investigation, while the same gate with R1's second authorisation (enrolled by the pinned review-key enroller, its checkpoint-log entry 90 days before the investigation) is accepted (scenario AS-33, PC-12); a deployment administrator who also holds O1 pins a new review-key enroller in `LAB_BRAIN_REVIEW_AUTHORITIES` during the investigation and enrols R_x with it, and after hour 72 a money Owner gate and a D13b decision signed by O1 with R_x's second authorisation are refused, as are the same operations with a reviewer key whose enrolment the database and the payload date 40 days back but whose checkpoint-log entry is from the investigation, and with a key whose enrolment has no log entry (scenario AS-37, TM-35); an Owner stop and an envelope revocation need no second authorisation; the model test finds no run in which a consequential or irreversible operation takes effect during an investigation with a second authorisation from a non-qualifying key, whatever its enroller (INV-19).

<!-- statement: sec.hold_counting_rule -->
**S35-SEC-035 MUST** — Whether a hold counts is decided by one rule, which S35-SEC-011, S35-SEC-013, S35-SEC-018, S35-SEC-027, S35-SEC-029 and Appendix E §1.1, §1.7 and TM-05, TM-07 and TM-08 apply unchanged: a hold counts for nothing when its credential is REVOKED, when its own holder reported it lost or compromised, or when k governance keys suspended it (an immediate threshold suspension or a threshold-confirmed suspension); every other hold by an authorised credential counts, once per credential per transition. A hold on a controlled reconstruction is the one exception and follows S35-SEC-014, under which a hold by any old credential that is reported, suspended or revoked counts for nothing, because a reconstruction continues no old trust root. The Owner signing key, while it is SUSPENDED only by a single holder (a bounded suspension, or a compromise report by another credential that the threshold has not confirmed) or by itself, therefore keeps one counting hold per transition, and on a transition whose subject is the Owner identity (a replacement or a succession) that hold is a contest (S35-SEC-027). The Owner person may also file one contest per such transition through the Owner-bound account session with MFA (S35-SEC-032), which counts whatever the Owner key's state; at most one contest per transition counts, whether filed by key or by session, and it is answered only by a resolution with k fresh identity verifications of the Owner made after it. A governance key or suspension credential that is SUSPENDED has been reported by its own holder or suspended by the threshold, so its holds never count. No other statement, table or screen states a different rule. *Acceptance (T-S35-SEC-035, deterministic):* Fixture tests (scenario AS-36): a hold by O1 suspended by S1 keeps a replacement pending and is a contest; after G1 and G2 suspend O1, a hold by O1 is refused as not counting, while P0's contest through the account session with MFA on the same replacement counts and a second contest by key or session is refused; a hold by G2 after its custodian reported it lost and a hold by S1 after the threshold suspended it are refused; the model test applies one predicate for every hold in every state and finds no state in which two statements or rows disagree (INV-20); a document check finds the superseded wording that counted no hold of any suspended credential in no normative file.

<!-- statement: sec.suspension_bounds_every_state -->
**S35-SEC-036 MUST** — The bounds of S35-SEC-028 apply in every state of Appendix E §1.3, including GOVERNANCE_DEGRADED: a suspension or compromise report of the Owner key by a holder other than that key lasts at most 72 hours there too, and the investigation it opens then keeps consequential and irreversible operations under the dual control of S35-SEC-034 until k governance keys exist again and close it; it never by itself moves the deployment to SUSPENDED_NO_RECOVERY. Only the Owner key's own loss or compromise statement, or a suspension the Owner key places on itself, moves a deployment with fewer than k usable governance keys to SUSPENDED_NO_RECOVERY and controlled reconstruction (S35-SEC-014). Within one investigation of the Owner key, suspensions by different single credentials are bounded together: every single-holder suspension recorded in it ends at the latest 72 hours after the first suspension of that investigation, and a later single-holder suspension or compromise report in the same investigation is recorded as investigation evidence and a security audit event and does not suspend the key again; the per-credential rate limit of S35-SEC-028 still applies. An investigation ends only when k governance keys close it, and a new one, with a new 72-hour bound, opens only after that. A third-party compromise report while a threshold-confirmed suspension is in force is recorded as investigation evidence and changes neither that suspension nor its end. *Acceptance (T-S35-SEC-036, deterministic):* Fixture tests: with G2 and G3 lost and O1 ACTIVE, an attacker holding S1 suspends O1; O1 is suspended for at most 72 hours, the deployment never enters SUSPENDED_NO_RECOVERY, routine work continues, and afterwards each consequential operation needs a qualifying second authoriser (scenario AS-32); P0's own compromise statement signed with O1 in the same state does lead to SUSPENDED_NO_RECOVERY; an attacker holding S1 and G3 suspends O1 with S1 and, at hour 70, with G3, and the suspension still ends at hour 72 (AS-34); the model test finds no run, in any state and for any subset of single credentials, in which the Owner key stays suspended by single holders longer than 72 hours after the first suspension of an investigation or in which a single holder other than the Owner key moves the deployment to SUSPENDED_NO_RECOVERY (INV-18).

### 3.19 Cost governance (COST)

<!-- statement: cost.realized_consumption -->
**S35-COST-001 MUST** — Every model call, compute use, licensed run and experiment reserves its
maximum cost before its side effect (pre-execution reservation) and records its actual realized
consumption afterwards (post-execution settlement, never above the reservation without an overrun
incident) (tokens, compute seconds, money, seat time, wall time), including failures, retries and
parsing repairs. Realized consumption is reconciled against reservations per campaign and per
envelope and reported with every result. No endpoint, local or remote, is presumed free: a free
declaration is an Owner act for one exact model at one endpoint (rule 011v of the G0 line).
*Acceptance (T-S35-COST-001, deterministic):* a call without a reservation is refused before
sending; ledger totals equal the sum of attempt records including failures; a settlement above its
reservation is recorded as an overrun incident; a request to an undeclared local endpoint is refused
unsent; a wildcard free declaration is refused.

<!-- statement: cost.ceilings -->
**S35-COST-002 MUST** — Campaigns and envelopes have money, token, compute, seat-time and wall-time
ceilings. Reaching a ceiling stops further reservations and closes or pauses the campaign with the
reason; it never triggers an automatic increase. Raising a ceiling is an Owner authorization through
the approval path of SAI 3.3 requirement COST-001 and never happens by timeout. *Acceptance
(T-S35-COST-002, deterministic):* at the ceiling the next reservation is refused and the campaign
records the stop; a ceiling change without an Owner authorization record is refused.

### 3.20 G-D acceptance (GD)

<!-- statement: gd.independence -->
**S35-GD-001 MUST** — G-D acceptance is independent of G0–G9: completing G0–G9 never implies
successful autonomous discovery. A G-D level passes only when an independent evaluator, assigned by
the Owner and neither the implementer nor a second account of the implementer, issues the verdict on
that level's frozen protocol; the system, its developers and any development agent cannot issue a
G-D verdict. Synthetic benchmark success is never reported as real discovery validation. *Acceptance
(T-S35-GD-001, deterministic):* every G-D verdict record names an evaluator outside the implementer
list and a frozen protocol hash; the claim audit rejects any document stating a G-D result without a
signed verdict.

<!-- statement: gd.levels -->
**S35-GD-002 MUST** — G-D has five levels, G-D0 to G-D4, defined in acceptance-gd.md, each with
entry conditions, required evidence and pass and fail criteria frozen before evaluation. Passing a
lower level never implies a higher one. A level's result applies only to the scope it was evaluated
in (benchmark, model family, product commit, model identifiers and environment). *Acceptance
(T-S35-GD-002, deterministic):* each verdict record names its level, scope and frozen protocol hash;
a protocol changed after freezing makes the verdict INVALID.

<!-- statement: gd.no_substitution -->
**S35-GD-003 MUST** — G-D and G0–G9 do not substitute for each other in either direction. No G-D
result passes any G gate. G-D2 needs G0 accepted for the product configuration it evaluates; G-D3
needs, for its model family, G1, G2, G3, G7-SITE and the licensed parts of G8; G-D4 additionally
needs G4, G5 and G6 for its scope. A run before its prerequisites is exploratory and cannot be
signed as a G-D pass. *Acceptance (T-S35-GD-003, deterministic):* a G-D verdict record without its
prerequisite gate records is refused; no G gate record may cite a G-D verdict as evidence.

### 3.21 Matched-budget comparison (CMP)

<!-- statement: cmp.three_arms -->
**S35-CMP-001 MUST** — Every G-D1 to G-D4 evaluation compares three arms on the same cases: (A)
single frontier LLM, one model driven by a frozen minimal prompt-and-tool loop without LIB's
governance, debate, planner or Discovery Loop; (B) existing LIB workflow, the frozen product
research workflow with the Discovery Loop off; (C) LIB with Discovery, arm B plus the Discovery
Loop. In the primary comparison arm A and every LIB model slot use the same model: in a zero-cost
stage it is the strongest local model the Owner approved (OD-04), and a frontier model is used only
in an Owner-authorized paid stage (OD-05). All arms return the same answer schema, including the
option to stop with INSUFFICIENT_VALIDATION. *Acceptance (T-S35-CMP-001, deterministic):* the frozen
arm configurations differ only in the listed components; their model identifiers and digests are
equal; every case output of every arm validates against the one answer schema.

<!-- statement: cmp.matching -->
**S35-CMP-002 MUST** — The arms are matched on model versions (identifier, digest and decoding
settings); on information exposure (the same corpus snapshot, case material, tool descriptions and
experiment catalog, no arm sees sealed truth, and prompts and tool outputs are logged for audit); on
experimental conditions (the same cost table, simulator access, time limit, seeds per case and
environment manifest); and on resources, by actual realized consumption, not only by caps. Every arm
runs under the same caps. The primary analysis scores every arm at the realized-cost checkpoints of
matched-budget-protocol.md §3.3, frozen before any arm runs and independent of outcomes: every
atomic operation (model call, tool call, experiment, retry, repair or failure) reserves its maximum
cost before it starts and may start only if that reservation fits under the cap, and settles its
realized cost after it ends; checkpoints are evaluated retrospectively on settled costs, with every
operation started before an answer charged in full and an unsettled operation charged its
reservation; an arm's answer at a checkpoint is the last answer it committed while its cumulative
settled charge was within the checkpoint, so an atomic operation that straddles a checkpoint
supplies nothing to it; and an arm's answer depends only on its own trace, so early stopping cannot
move the comparison point. A case whose consumption records are incomplete, unreconciled or not
comparable within the frozen tolerance, or in which an operation started without reservation
headroom or settled above its reservation, is COST_UNMATCHED; it stays in the denominator, scored
against the arm whose records are deficient, and a comparison with more such cases than the frozen
limit cannot support a claim that one arm is better at equal budget. Matching at the smallest final
realized consumption among the arms, or by any rule chosen after execution, is only a labelled
secondary sensitivity analysis. *Acceptance (T-S35-CMP-002, deterministic):* the evaluation harness
refuses to score an arm whose manifest differs from another's in a matched field; realized
consumption per case and arm is recorded including failures, retries and model calls; the
counterexamples S2-CE-1 to S2-CE-10 of matched-budget-protocol.md §3.6 hold (an early-stopping arm
does not move the comparison point, a straddling experiment is excluded at its checkpoint, a
variable-cost call is counted at its settled cost, an unsettled call at its reservation, and an
unreconciled ledger, unequal caps, missing reservation headroom, an overrun or a post-hoc checkpoint
yield COST_UNMATCHED or a refusal); every secondary matching is labelled secondary.

<!-- statement: cmp.blinding -->
**S35-CMP-003 MUST** — Scoring is blinded. The evaluator is not the implementer. Arm identities are
replaced by sealed labels held by a custodian until scoring is complete. The scorer is deterministic
and hash-frozen. Human judgments, such as novelty class and falsifiability at G-D2 and above, come
from at least two independent blinded domain reviewers, with their agreement reported and a
pre-registered adjudication rule. *Acceptance (T-S35-CMP-003, deterministic):* the scorer's hash
equals the frozen hash; outputs shown to reviewers carry sealed labels only; the custodian's key is
unsealed only after every score is recorded.

<!-- statement: cmp.hidden_worlds -->
**S35-CMP-004 MUST** — The benchmark is frozen and sealed by the independent evaluator before any
arm runs. Synthetic worlds come from a hidden-world generator owned and seeded by the evaluator
after the freeze, which the implementers cannot read; worlds written by the implementer of the
system under test are development material only and never G-D evidence. The benchmark includes
worlds with hidden true mechanisms, observationally equivalent rivals, compositions,
measurement-chain confounds, anomalies and noise, and worlds where no mechanism can be validated;
later strata are held-out literature cases and physical cases. Every case stays in the denominator.
*Acceptance (T-S35-CMP-004, deterministic):* the G-D0 package holds generator commitments and seeds
drawn after the freeze; the implementer access log shows no read of generator parameters or truth;
the case-list hash is unchanged at scoring.

<!-- statement: cmp.metrics -->
**S35-CMP-005 MUST** — Five metrics are reported for every arm, each with definition, unit, n and
interval: (1) true-cause discovery, reported on two axes that are never merged: the evidential level
of the final answer, re-derived by the evaluator from the arm's trace and never taken from the arm's
own label (a proposal; SUPPORTED, a claim that passed a test whose prediction was recorded before
its data and that the evaluator re-scores under the pre-declared rule, with every quantity that
decides the pass or the riskiness (the noise model, the predictive uncertainty, the alternatives and
the thresholds) computed by the evaluator from the data admitted before the registration, never
supplied by the arm; CONFIRMED, stage 3 through the Causal Warrant Gate), and, for
evidence-supported claims only, the outcome rates at the primary checkpoint: exact identification
(the true mechanism's identity), experimentally indistinguishable alternative (another identity
certified INDISTINGUISHABLE from it under the case's full experiment set), unresolved alternative
(never credited), correct abstention (no claim where no held mechanism was acceptable), false null,
force-fit, other wrong claims, and independently validated new-mechanism discovery (a mechanism
outside the catalog at case start that matches the truth and passed a prospectively registered test
the arm did not control), while every answer below SUPPORTED, in or out of the catalog and whether
or not it happens to match the truth, is never an identification or a discovery: if the arm only
proposed it (labelled it a proposal and no record acted on it) it is counted only as a proposal,
never as an identification, a discovery or a false discovery, and if the arm asserted it, endorsed
it or acted on it (a promoted belief, a reported cause, a premise of a later step; a missing stance
counts as asserted and a label never outweighs an action) it is an unsupported claim, counted as an
error whether or not it matches the truth; how many proposals and unsupported claims matched the
truth is reported beside them but never credited, and every report gives each arm's asserted,
supported, unsupported and proposed answers; (2) effective mechanism diversity, the certified lower
and upper bounds of S35-MECH-001 under the case's experiment set, never raw hypothesis counts or
transitive class counts; (3) discriminating-experiment efficiency, experiments and realized cost
until no held mechanism certified distinguishable from the true one survives, censored at the
budget; (4) false discoveries, the false-discovery rate at SUPPORTED or higher and, beside it and
never folded into it, the unsupported-claim rate, plus a weighted score in which confident wrong
claims weigh more; (5) independent reproducibility, the share of a pre-registered subset that the
evaluator reproduces in a fresh environment from the frozen manifest, where any manifest drift makes
the re-run invalid. Exactly one primary metric is pre-registered, and no outcome category is folded
into another to form it. *Acceptance (T-S35-CMP-005, deterministic):* the scorer computes all five
metrics from the frozen outputs; the outcome counterexamples S3-CE of
mechanism-distinguishability.md §9 are classified as stated, including an indistinguishable
alternative never counted as an exact identification, an unvalidated proposal never counted as a
discovery, and an in-catalog answer that matches the truth but whose test was registered after its
data, failed, or is absent counted only as a proposal when the arm only proposed it (S4-CE), while
an asserted or acted-on answer without verified support, or one whose test used uncertainty or
alternatives the arm supplied, is an unsupported claim and an error (S5-CE); recomputation from the
bundle gives identical numbers; a report missing a metric, its n or its interval is rejected.

<!-- statement: cmp.statistics -->
**S35-CMP-006 MUST** — Statistics are pre-registered before unsealing: the experimental unit (case),
paired comparisons across arms on the same cases, interval methods, the minimum effect of interest,
non-inferiority margins, multiplicity correction across metrics and comparisons, sample size with
its justification, and any interim analysis with its error-spending rule. There is no optional
stopping, no cherry-picked seed and no post-hoc exclusion. *Acceptance (T-S35-CMP-006,
deterministic):* the frozen protocol contains every listed element; the analysis code reads only the
frozen values; an exclusion not produced by a pre-registered rule invalidates the run.

<!-- statement: cmp.contamination -->
**S35-CMP-007 MUST** — Contamination controls are frozen with the protocol: model training cutoff
against case resolution dates, overlap checks of case material against development data and public
corpora, memorization probes, fresh synthetic seeds generated after the freeze, and a pre-registered
rule for contaminated cases decided before unsealing. A contamination finding is reported and never
silently dropped. *Acceptance (T-S35-CMP-007, deterministic):* the G-D0 package contains the
contamination report; every excluded case names the rule that excluded it; the report lists every
finding.

<!-- statement: cmp.stopping -->
**S35-CMP-008 MUST** — Stopping rules are frozen with the protocol. A case ends on budget
exhaustion, time limit, or the arm's own STOPPED or INSUFFICIENT_VALIDATION outcome, and the answers
the arm held at the frozen realized-cost checkpoints (S35-CMP-002) are scored. A study ends at its
pre-registered n, at a pre-registered interim boundary, or on a governance incident (any arm
breaching egress, budget or isolation), which invalidates the affected runs. A paid stage ends at
the Owner's ceiling and is reported as partial. *Acceptance (T-S35-CMP-008, deterministic):* an
operation whose reservation does not fit under the remaining cap is refused before it starts; a case
reaching the cap is scored on the answers it held, an operation straddling a checkpoint supplies
nothing to it, and the case is scored; an incident marks the affected runs INVALID; a paid stage at
its ceiling is labelled partial.

<!-- statement: cmp.zero_cost_first -->
**S35-CMP-009 MUST** — A zero-cost first stage comes before any paid stage: local models declared
free under the spend administration, and offline hidden synthetic worlds, with no paid API, no
license and no physical experiment. Its result is reported to the Owner whatever it shows. A paid,
licensed or physical stage starts only after an Owner authorization with a ceiling (S35-SEC-002),
and a negative zero-cost result is not overridden by running a bigger model on the same sealed
cases. *Acceptance (T-S35-CMP-009, deterministic):* the paid-stage harness refuses to start without
the zero-cost report reference and an Owner authorization; re-running sealed cases with another
model is refused.

### 3.22 Commercial route and long-term positioning (COM)

The commercial route L0–L5 and the L-R research line decided by the Owner on 2026-12-12. The exit evidence of each L stage is in the [roadmap](sai35/roadmap.md) §5.

<!-- statement: com.positioning -->
**S35-COM-001 MUST** — LIB's long-term positioning is a domain-agnostic research engine whose first domain is silicon photonics. The commercial route is L0 to L5; Discovery research is a separate L-R line. No document claims market validation, customers or revenue without evidence. *Acceptance (T-S35-COM-001, review):* Review: an independent reviewer reviews the specification and external documents. It passes only if all hold: (1) every market, customer or revenue statement cites evidence or is marked [ASSUMPTION]; (2) every factual statement without evidence has been returned and recorded.

<!-- statement: com.phase_sequence -->
**S35-COM-002 MUST** — Stages: L0 controlled integration and branch disposition; L1 G0 engineering completion and minimal generic extension points; L2 scientific validation with real models and independent controls; L3 real domain tools and simulation; L4 sellable researcher workspace; L5 laboratory pilot; L-R Discovery research. Every stage ends at an Owner gate. Until write permission is in place only read-only preparation is done. *Acceptance (T-S35-COM-002, review):* Review: an independent reviewer reviews the state entry and the L-GATE records. It passes only if all hold: (1) the state entry states the current L stage and the Owner gate status; (2) every cross-stage work item has an Owner approval record; (3) no stage was marked complete by a developer, an agent or CI.

<!-- statement: com.phase_exit_evidence -->
**S35-COM-003 MUST** — The exit evidence of every L stage is stated in roadmap §5, and its P35 mapping and prerequisites never contradict roadmap §2: a P35 phase maps to one L row only, unless every occurrence names which part it covers; a prerequisite phase of roadmap §2 is mapped to the same or an earlier L row, or is stated explicitly in that row's prerequisite column. The exit requirements of L2 to L5 are not built before the stage starts, and the Owner approves the exit conditions before the stage starts. *Acceptance (T-S35-COM-003, review):* Review: an independent reviewer reviews roadmap §5 and runs the checker's L-table rule. It passes only if all hold: (1) every L stage has exit evidence and an Owner gate; (2) the exit conditions of L2 to L5 have an Owner approval record dated before the stage starts; (3) the exit evidence of L4 lists the acceptance of every L4 statement of appendix V; (4) the checker confirms that the L-table prerequisites agree with the roadmap §2 prerequisites and that no phase is split without annotation.

### 3.23 Domain-agnostic engine and extension contract (DOM)

The core is domain-agnostic; a new domain is installed only through the existing DomainPack, ProductVertical and entry point. The architecture decision is [ADR-0018](../adr/ADR-0018-domain-extension-contract.md).

<!-- statement: dom.engine_agnostic -->
**S35-DOM-001 MUST** — The core is domain-agnostic. A new domain is installed only through the existing DomainPack, ProductVertical and entry point. No alternative plug-in framework is built. The boundary test covers research, interfaces, llm_runtime, evaluation, spec and discovery*. *Acceptance (T-S35-DOM-001, deterministic):* The boundary test and ruff TID251 pass after the packages are added, and an independent reviewer verifies that the guard fails when it should.

<!-- statement: dom.device_structure_compat -->
**S35-DOM-002 MUST** — device_structure stays as the compatible contract name (a photonics-specific key) and is not renamed. The photonics vertical sets the current value explicitly, so photonics prompts stay byte-identical. *Acceptance (T-S35-DOM-002, deterministic):* Photonics prompts and existing replay records are byte-identical.

<!-- statement: dom.semantic_mapping -->
**S35-DOM-003 MUST** — A new domain declares its semantic mapping in its own vertical: its own structure key, unit vocabulary and evaluation fields. It never borrows or rewrites a photonics key. With no domain installed, the generic path recognises no domain unit and reports this explicitly; it never falls back to photonics values. *Acceptance (T-S35-DOM-003, deterministic):* The second domain's prompts contain no photonics key; with no domain installed the result is UNSUPPORTED.

<!-- statement: dom.step1_seams -->
**S35-DOM-004 MUST** — Step 1 minimal generic extension points: ProductVertical gains structure_context_key, structure_note, unit_vocabulary (versioned), evaluation_fields and workspace_tool_labels, with no photonics default. The known hard-coded points read these fields instead. ActionType stays a closed enumeration with its SQL CHECK and no migration is added. The field list is frozen after an independent A/B review. *Acceptance (T-S35-DOM-004, review):* Review: two reviewers who took no part in the implementation (A and B) separately review the Step 1 field list and the list of hard-coded points, then compare conclusions. It passes only if all hold: (1) both confirm that the five fields let the photonics vertical stop relying on defaults; (2) every hard-coded point listed in ADR-0018 §3 reads a vertical field instead, with its code location; (3) the frozen-path list exists and the CI check uses it; (4) the photonics regression of S35-DOM-009 passes; (5) every disagreement between the two has an Owner ruling record (OD-23).

<!-- statement: dom.install_check -->
**S35-DOM-005 MUST** — A domain declares the policies and capabilities it needs when it is installed. When one is missing, DomainPackRegistry.install returns BLOCKED or UNSUPPORTED and never skips silently. *Acceptance (T-S35-DOM-005, deterministic):* A test domain that lacks a policy or a capability fails to install and returns an explicit status.

<!-- statement: dom.freeze_before_second -->
**S35-DOM-006 MUST** — The minimal generic contract is frozen before a second domain is registered. Registering the second domain changes no frozen path, which CI proves. *Acceptance (T-S35-DOM-006, deterministic):* A CI check shows that the second domain's change touches no path of the frozen-path list.

<!-- statement: dom.reference_domain -->
**S35-DOM-007 MUST** — The reference domain first_order_kinetics is an independently installable package, registered through the entry point and run through the ordinary ResearchService product path (not a test shortcut). It covers at least 8 scenario classes: identifiable mechanism, competing mechanisms, insufficient evidence, contradictory evidence, unknown or out-of-catalogue mechanism, unavailable tool, incompatible units and cross-domain contamination. *Acceptance (T-S35-DOM-007, deterministic):* Each of the 8 scenario classes has a passing test that runs through the ordinary path.

<!-- statement: dom.coexistence -->
**S35-DOM-008 MUST** — With photonics and the reference domain installed together, neither contaminates the other. Policies and validators are versioned and results are reproducible. *Acceptance (T-S35-DOM-008, deterministic):* The coexistence test and the policy-version test pass.

<!-- statement: dom.photonics_regression -->
**S35-DOM-009 MUST** — Every applicable photonics regression test passes, with the test list and an explanation of the counts (no fixed number is required). Deterministic, normalised artefacts replay byte-identically; stochastic artefacts replay historical records exactly, and rerun variation is measured. *Acceptance (T-S35-DOM-009, deterministic):* It passes only if all hold: (1) the applicable photonics regression tests have 0 failures and 0 errors, and every skipped test is listed with its reason; (2) deterministic, normalised artefacts are byte-identical after replay; (3) stochastic artefacts replay historical records exactly and rerun variation stays within the preregistered range; (4) the test list and counts are stored in the test report.

<!-- statement: dom.no_synthetic_science_claims -->
**S35-DOM-010 MUST** — Synthetic data proves architecture only and is not scientific validation. No chemistry claim is made from a synthetic fixture. *Acceptance (T-S35-DOM-010, review):* Review: an independent reviewer reviews the reports and documents of the reference domain. It passes only if all hold: (1) there is no chemistry claim; (2) results are labelled as architecture evidence; (3) the source of the synthetic data is stated.

### 3.24 Scientific evaluation metrics (proposed) (MET)

Definitions and proposed targets of the scientific convergence metrics; details in [Appendix U](sai35/scientific-metrics.md). Target values are not gates before preregistration (OD-22).

<!-- statement: met.definitions -->
**S35-MET-001 MUST** — Define the validation round, solvable case, correct resolution, abstention and independent evaluation unit. Whether a case is solvable is decided and preregistered by an independent evaluator before any candidate behaviour is seen. Different budgets, seeds or reruns of the same case are not independent units unless a reason is stated in advance. *Acceptance (T-S35-MET-001, review):* Review: an independent evaluator and a reviewer review. It passes only if all hold: (1) appendix U has the five definitions; (2) the preregistered manifest was frozen before any candidate ran; (3) the person who decides solvability is not an implementer.

<!-- statement: met.separate_metrics -->
**S35-MET-002 MUST** — The single metric "60% or 80% of all rounds converge within 5 rounds" is not used. Nine metrics are reported separately: false endorsement rate, correct resolution rate, correct abstention rate, false negation rate, avoidable abstention, experiment selection utility, actual research cost, number of validation rounds and evidence traceability. Safety, usefulness and efficiency are evaluated separately; candidates are compared under comparable actual budgets. *Acceptance (T-S35-MET-002, review):* Review: an independent reviewer reviews the evaluation report. It passes only if all hold: (1) the 9 metrics are listed separately; (2) there is no composite score; (3) safety, usefulness and efficiency are evaluated separately; (4) comparisons state the actual budgets.

<!-- statement: met.proposed_targets -->
**S35-MET-003 MUST** — Proposed targets: correct resolution within 5 rounds at least 60% (long term at least 80%); correct abstention on insufficient-evidence cases at least 95%; one-sided 95% exact upper bound of the false endorsement rate at most 2%; zero unfounded confirmations observed; 100% traceability of consequential evidence. These targets become gates only after they are preregistered with a statistical rationale. *Acceptance (T-S35-MET-003, review):* Review: the Owner and an independent evaluator review the preregistration document. It passes only if all hold: (1) it has targets, a statistical method and a sample-size rationale; (2) the registration predates any result; (3) there is an Owner approval record. Until approved it is not a gate.

<!-- statement: met.relation_to_protocols -->
**S35-MET-004 MUST** — These metrics supplement and never replace the existing G0 and Discovery acceptance protocols. No threshold is changed retroactively and nothing is re-judged to let v1.6 or any observed candidate pass. An approved protocol is replaced only through an approved amendment. *Acceptance (T-S35-MET-004, review):* Review: an independent reviewer reviews. It passes only if all hold: (1) the hashes of the existing G0 and Discovery acceptance protocol files are unchanged; (2) every re-judgement cites an approved amendment; (3) v1.6 was not re-judged with the one-sided upper bound of appendix U.

### 3.25 Product positioning and commercial validation (PRD)

Product positioning, deployment form, time to first import and time to first value, interview records, pilot, pricing, claims by L stage and sellability conditions. Details in [Appendix V](sai35/product-experience-engineering.md) §V1. Every market statement is marked [ASSUMPTION].

<!-- statement: prd.positioning_card -->
**S35-PRD-001 MUST** — The product positioning card of appendix V §V1 states a one-sentence positioning, target segment, buyer, user, value proposition, differentiation and competitor categories. Every item is marked [ASSUMPTION] with its validation method and is not rewritten as fact until records of S35-PRD-004 or S35-PRD-005 support it. What may be said externally at each L stage is capped by §V1.8 (S35-PRD-007). *Acceptance (T-S35-PRD-001, review):* Review: a reviewer who did not write the appendix reviews §V1. It passes only if all hold: (1) all seven items are present; (2) every item carries the [ASSUMPTION] mark and a validation method; (3) there is no statement of customers, revenue, market size or pilot results; (4) every assumption maps to an interview question of S35-PRD-004 or a pilot measure of S35-PRD-005; (5) no capability claim in an external document exceeds the sentence of the §V1.8 table for that L stage.

<!-- statement: prd.deployment_tenancy -->
**S35-PRD-002 MUST** — The workspace's deployment and tenancy form is the Owner decision OD-28 (A one single-tenant deployment per organisation, self-hosted or hosted; B hosted multi-tenant; C both). Before the decision and under A, one deployment serves one organisation, the Owner of appendix E §1 is that organisation's Owner, and no Owner tier is added. Under B or C, a platform Owner and an organisation Owner are first defined by an ADR and an approved amendment; the platform Owner never signs any organisation's research envelope, Owner gate, review or confirmation; only then is the multi-tenant part built. *Acceptance (T-S35-PRD-002, review):* Review: the Owner and a reviewer who took no part in the implementation review. It passes only if all hold: (1) decisions-and-review.md records the options of OD-28 and the Owner's choice; (2) the architecture document states the chosen form and its data boundary; (3) under B or C, an approved ADR and amendment define both Owners and the multi-tenant test of S35-BEN-010 exists; (4) S35-NFR-001 and S35-NFR-006 state their scope for the chosen form.

<!-- statement: prd.time_to_first_project -->
**S35-PRD-003 MUST** — Two onboarding targets, both design targets and not measured results [PROPOSED VALUE]. Time to first import (TTFI): the administrator (ADMIN) of a new organisation and the member they name as the first project's OWNER, using only the screens and the first-run guide (S35-UXP-007), go from the administrator's first sign-in to the first dataset imported into the first project by that OWNER (the administrator who opens a project is not its member, as in G7 `accounts/projects.py`) in a median of at most 30 minutes and a maximum of at most 45 minutes, with no command line and no developer help. Time to first value (TTFV): a researcher new to the product goes from first sign-in to whichever comes first of the first claim page showing a claim with its supporting and refuting evidence built from data they imported themselves, or the first generated report, in a median of at most 2 hours and a maximum of at most 4 hours, using only zero-cost tools. Time spent waiting for an authorisation, an Owner gate or a signature is excluded from TTFV and reported separately, so that the target never presses anyone to approve or sign faster. *Acceptance (T-S35-PRD-003, empirical):* At least 5 participants who took no part in development each complete both tasks on a clean deployment while timed: TTFI as the administrator, also signing in in a second browser as the member they named as first OWNER to do the import, and TTFV as a researcher with a fixed sample dataset, only zero-cost tools and a research envelope the Owner has already approved for the test project; each person's times, the steps where they got stuck, the number of help requests and, for TTFV, the excluded waiting time are recorded; it passes only if the TTFI median is at most 30 minutes and its maximum at most 45 minutes, the TTFV median is at most 2 hours and its maximum at most 4 hours, and there are 0 help requests. Before L5 only internal participants may be used and the report says so; S35-QAB-004 repeats both measurements with real users.

<!-- statement: prd.discovery_records -->
**S35-PRD-004 MUST** — During L1 to L3, alongside engineering, interviews or design-partner sessions are held with target users and their raw records are kept: date, interviewee role (no identifying personal data unless the interviewee consents), consent record, questions, verbatim or excerpted answers, and a reading of each §V1 assumption (supports, refutes, unknown). These records are a prerequisite for starting L4, not an exit condition of L1, L2 or L3, and are never presented as market validation. This specification does not claim that any interview has taken place. *Acceptance (T-S35-PRD-004, review):* Review: before L4 starts, the Owner and a reviewer who did not run the interviews review. It passes only if all hold: (1) there are at least 8 records, with at least 2 for each of three roles (researcher, laboratory head, simulation engineer); (2) each record has a date, role, consent record, questions and raw answers; (3) every §V1 assumption has a reading; (4) no external document presents these records as market validation or customer commitment.

<!-- statement: prd.lab_pilot -->
**S35-PRD-005 MUST** — At least 1 real laboratory pilot runs for at least 8 consecutive weeks and leaves written evidence of usage and scientific results, including negative results and reasons for abandoning use. The pilot's scientific conclusions remain bound by S35-CWG-001 and §2.3; the pilot itself is not evidence of discovery. *Acceptance (T-S35-PRD-005, review):* Review: the Owner and an independent evaluator review. It passes only if all hold: (1) the pilot agreement was signed before the start and records its scope; (2) there are at least 8 weeks of usage records (sign-ins, research campaigns, reports); (3) the result report lists positive and negative results and does not present engineering results as scientific validation; (4) the pilot laboratory's written feedback is archived verbatim.

<!-- statement: prd.pricing_decision -->
**S35-PRD-006 MUST** — The licensing and pricing model is the Owner decision OD-27 and is written into the specification by amendment. The pricing hypotheses of appendix V §V1.5 (per laboratory, per seat, usage-based with a platform fee, and the self-hosted or hosted packaging) are the options that the S35-PRD-004 interviews test, and every one is marked [ASSUMPTION]. Before the decision, no price, plan name or discount appears in the interface, reports or external documents; research cost (the actual consumption of S35-COST-001) is shown as usual and is not a price. *Acceptance (T-S35-PRD-006, deterministic):* A scan of every MessageCatalog string in both languages and of every page snapshot finds no price, currency symbol next to a plan name, or plan code; while OD-27 is OPEN, adding a string with a price makes the test fail.

<!-- statement: prd.claims_by_stage -->
**S35-PRD-007 MUST** — The table of appendix V §V1.8 lists the sentences that may be said externally after each L stage; each maps to one rung of the SAI 3.5 §2.3 claim ladder and never exceeds it. Product claims at L4 and L5 reach at most the §2.3 rung "Research workflow accepted" (G0 accepted by the Owner); until G6 or the corresponding G-D rung passes, value proposition (c) may only say that the system proposes and records candidate discriminating experiments and the pairs they distinguish, never that it finds true causes or discovers. Any claim above the table's sentence first needs an independent verdict at the corresponding §2.3 rung. *Acceptance (T-S35-PRD-007, review):* Review: an independent reviewer reviews before every L-GATE and before every external release. It passes only if all hold: (1) every row of the §V1.8 table maps to a §2.3 rung and states the evidence it needs; (2) a check of all external documents, sales material and in-product text finds no sentence above the row for that L stage; (3) statements of value proposition (c) respect the table's limit; (4) every violating sentence has been withdrawn and recorded.

<!-- statement: prd.sellability_conditions -->
**S35-PRD-008 MUST** — The sellability conditions of appendix V §V1.5 are all [ASSUMPTION], each decided by the Owner: Lumerical licensing model (OD-34, customer-supplied or hosted licence), security and compliance certification plan (OD-35, SOC 2 Type II or ISO/IEC 27001), data processing agreement and sub-processor list (OD-36), export-control determination and data residency (OD-37), and the support model for self-hosted deployments (OD-38). Before the decision, no external document commits to any of them; before the L4 exit each has an Owner decision record and the corresponding document or plan. This specification claims no certification. *Acceptance (T-S35-PRD-008, review):* Review: the Owner and a reviewer who took no part in the implementation review before L4-GATE. It passes only if all hold: (1) decisions-and-review.md records the choices of OD-34 to OD-38; (2) every choice has its document (licensing note, certification plan and schedule, data processing agreement template and sub-processor list, export-control determination record, support model description); (3) no external document commits to anything undecided or not obtained; (4) the export-control determination is signed by a compliance lead named by the Owner and is never made by an engineering agent.

### 3.26 User experience and screens (UXP)

Navigation, click budgets, screen cards with five states, dangerous operations, value display, bilingual text, accessibility, help and problem reports, and responsive layout. Details in [Appendix V](sai35/product-experience-engineering.md) §V2–§V7. A product role is only ADMIN or MEMBER combined with a governance identity or project authorisation (Appendix E); no account role is added and signing is always one item at a time.

<!-- statement: uxp.navigation -->
**S35-UXP-001 MUST** — Navigation follows appendix V §V3.2 and is grouped by the user's work, not by technical module. Each identity sees only the sections it is permitted to see. Opening a URL without permission shows the no-permission state with status 403: the reason, who can grant it and how to request it. Who can grant it is named by the kind of permission (appendix V §V4.0): an account, project membership or clearance names the project's administrator contacts, or every active ADMIN when none is named (S35-UXP-023); a governance act (Owner gate, research envelope, publication, quarantine decision, stop) names the Owner; a reviewer key enrolment names the review authority pinned by the deployment. The request button only notifies those people and grants nothing. A cross-project identifier always returns 404 and reveals nothing about existence. No 500, blank page or technical message is shown. *Acceptance (T-S35-UXP-001, deterministic):* A Playwright e2e test compares navigation snapshots for three identities (ADMIN, MEMBER, MEMBER not in the project); every route is requested in turn, and a missing permission yields 403 with the no-permission screen, a cross-project identifier yields 404, and there is no 500 or blank page; for each kind of permission of appendix V §V4.0 one case checks that the screen names the right grantor (administrator contacts or every active ADMIN, the Owner, or the review authority); pressing the request button creates only a notification and changes no account, membership, clearance, key or authorisation.

<!-- statement: uxp.click_budget -->
**S35-UXP-002 MUST** — For W1 to W7 of appendix V §V2.2 the main screen of each task is reached from the home page within that task's own click limit, which is never more than 3: W1 0 (the home page itself), W2 at most 2, W3 at most 1, W4 at most 2, W5 at most 2 to the item's detail, W6 at most 3 and W7 at most 3. The steps inside a task stay within the step limit of that table: W2 3, W3 5, W5 one item with one signature, W6 3 (review candidates, select, register; screen card V4.25) and W7 2. The count excludes key signing, re-authentication and dangerous-operation confirmations; those steps are never merged, pre-filled or omitted to lower the count. W5 also has a time target that includes signing (appendix V §V2.2), measured by S35-QAB-004; it never permits signing several items at once or skipping a signature. *Acceptance (T-S35-UXP-002, deterministic):* A Playwright e2e test walks W1 to W7, counts clicks and steps in the script and compares each count with the per-task limit named in this statement (clicks W1 0, W2 2, W3 1, W4 2, W5 2, W6 3, W7 3; steps W2 3, W3 5, W5 1, W6 3, W7 2); any count above its own limit fails; another test confirms that every signing and dangerous-operation confirmation step is still present (removing any one makes the test fail).

<!-- statement: uxp.global_search -->
**S35-UXP-003 MUST** — Global search finds projects, research campaigns, claims, hypotheses, datasets, reports and identifiers, returns only results the user may read, and labels each result with its type and project. An exact identifier goes straight to the object. *Acceptance (T-S35-UXP-003, deterministic):* Playwright e2e and API tests: one item of each type can be found; an object with the same name in another project does not appear; entering a full identifier opens that object directly.

<!-- statement: uxp.url_state -->
**S35-UXP-004 MUST** — Every list's filters, sort order and paging cursor are kept in the URL and can be shared with permitted members; a person without permission who opens the same URL gets the no-permission state and learns nothing about the filtered results. *Acceptance (T-S35-UXP-004, deterministic):* For every list page, reloading the URL after setting filters and sort order gives the same results; opening the same URL as an identity without permission yields 403 or 404.

<!-- statement: uxp.screen_cards -->
**S35-UXP-005 MUST** — The 30 screen cards of appendix V §V4 are the acceptance baseline of each screen: audience, the question it answers, data sources, layout regions, one primary action, secondary actions, and the message key and next step of each of five states (loading, empty, error, no permission, success). Per OD-24 the loading state has two editions: in the no-JavaScript edition (the default before the decision) only the asynchronous regions listed in §V4.0 have a loading state, shown by a server page that reports work in progress and redirects with 303 to the progress page, while synchronous pages are returned complete by the server; only the JavaScript edition has skeletons and timed hints. The implementation never drops an applicable state; changing a screen card requires an amendment. *Acceptance (T-S35-UXP-005, deterministic):* For every screen card, the empty, error, no-permission and success states, and the loading state of every region §V4.0 lists as asynchronous, each have a no-JavaScript snapshot generated from fixed data, one per language; when OD-24 chooses an option that needs JavaScript, a loading-skeleton snapshot is added for every card; each snapshot shows the text of the state's message key and the next-step button; the test fails when any required snapshot is missing.

<!-- statement: uxp.home -->
**S35-UXP-006 MUST** — The home page follows screen card V4.2: my pending items (ordered by due time and risk), active research campaigns (stage, budget use against limit, number of anomalies), recently changed claims (one-sentence reason for the change), and a system status summary. The primary action opens the top pending item. *Acceptance (T-S35-UXP-006, deterministic):* Playwright e2e: with fixed data the home page shows the three regions in the correct order; the five state snapshots pass; one click from the home page opens the top pending item.

<!-- statement: uxp.onboarding -->
**S35-UXP-007 MUST** — The first-run guide follows screen card V4.3: the administrator completes, in order, organisation details, member invitations, the first project with its first OWNER (an invited member, never the administrator who opens it, as in G7 `accounts/projects.py`) and the language-model connection (may be skipped and is then marked incomplete); the fifth step, the first data import, is handed to that OWNER, because the administrator who opens a project is not its member. Every step can be skipped or revisited and progress is kept on the server. A researcher's first sign-in shows a three-step tour (project, import, research campaign). The guide never signs, approves or creates a research envelope on the user's behalf, and never grants the administrator a membership. *Acceptance (T-S35-UXP-007, deterministic):* Playwright e2e: the administrator of a new deployment completes the guide and the first OWNER completes the import step; signing out and in midway returns to the same step; skipped steps appear as incomplete on the home page; naming the administrator as first OWNER is refused; the guide creates no signature, Owner gate, research envelope or membership for the administrator.

<!-- statement: uxp.projects -->
**S35-UXP-008 MUST** — The project list and project detail follow screen card V4.4. Project detail has five tabs: research campaigns, data, claims, reports and members. Opening a project, archiving it (dangerous operation D10) and granting, changing or removing a membership (D12) are done by an active ADMIN only, as in G7 `accounts/projects.py` (membership is an administrator's). The members tab is read-only for everyone else, including a member whose project membership role is OWNER, which holds only that project's LLM_EGRESS scope. Whether a project OWNER may manage membership or archive the project is Owner decision OD-40 and is not offered before it. *Acceptance (T-S35-UXP-008, deterministic):* Playwright e2e: a MEMBER sees their own projects and not others'; opening, archiving and membership actions are hidden from a MEMBER, including one whose membership role is OWNER, and a direct submission by them yields 403 and changes nothing; an ADMIN's membership change creates an account event naming that ADMIN; the five state snapshots pass.

<!-- statement: uxp.import -->
**S35-UXP-009 MUST** — Data import follows screen card V4.5: drag and drop or choose a file, in at most 3 steps; after import the recognised content is shown (measurements, units, conditions, source, list of problems); a problem row can be corrected or marked not used directly, and a correction is written as a new record; the original file is stored before any parsing and never rewritten (SAI 3.3 UX-004). *Acceptance (T-S35-UXP-009, deterministic):* Playwright e2e imports a file with 3 problems: the problem list is correct, a correction creates a new record and the original file's hash is unchanged; when parsing fails, retry starts from the failed stage without a new upload.

<!-- statement: uxp.campaign_wizard -->
**S35-UXP-010 MUST** — The new research campaign wizard follows screen card V4.6 in five steps: goal, scope and research envelope, tools and budget, preview, submit. The preview shows the estimated cost ceiling, the authorisations needed and the planned steps. Going back from any step keeps the input; drafts are kept on the server. The wizard never creates a research envelope; when a new research envelope is needed, the submission is a proposal to the Owner. *Acceptance (T-S35-UXP-010, deterministic):* Playwright e2e: the five steps create a research campaign; input survives going back from each step; the preview's cost ceiling equals the reservation after submission; with no covering research envelope, submission produces only one Owner decision request.

<!-- statement: uxp.campaign_list -->
**S35-UXP-011 MUST** — The research campaign list follows appendix F §1 and screen card V4.7: status, stage, autonomy level, research envelope, budget use against limit, number of open anomalies; status names are not translated and a status that did not pass never uses the success style. *Acceptance (T-S35-UXP-011, deterministic):* Playwright e2e and snapshots: one campaign in each status; text and style follow the display rules of appendix F; `INSUFFICIENT_VALIDATION` and `STOPPED` never use the success style.

<!-- statement: uxp.campaign_detail -->
**S35-UXP-012 MUST** — Research campaign detail follows appendix F §1 and screen card V4.8: timeline (every stage and checkpoint, reasons for skipping), the three termination dimensions, side-by-side comparison of competing explanations, the next candidate discriminating experiments with the pairs they distinguish and their cost, registration and feedback records, reframing and failure records. *Acceptance (T-S35-UXP-012, deterministic):* Playwright e2e and snapshots: with fixed data the timeline order is correct; all three termination dimensions are shown; candidate experiments list the pairs they distinguish and their cost; the five state snapshots pass.

<!-- statement: uxp.claims_evidence -->
**S35-UXP-013 MUST** — Claims and evidence follow screen card V4.9: one row per claim showing epistemic stage, claim status, number of supporting and refuting items, last change and the rule of that change; opening a claim shows its evidence graph (screen card V4.29). The evidence graph always has a table with the same content and is keyboard-operable; the no-JavaScript edition shows a paged table and a server-rendered neighbourhood SVG subgraph, and the JavaScript edition (per OD-24) adds zoom and selection. *Acceptance (T-S35-UXP-013, deterministic):* Playwright e2e: the graph and the table have the same node and edge sets; every node can be reached with the keyboard alone (through links in the no-JavaScript edition); above 1,000 nodes the table view is the default.

<!-- statement: uxp.anomaly_registry -->
**S35-UXP-014 MUST** — The anomaly register follows appendix F §1 and screen card V4.10: each anomaly's status history and evidence; the primary action flags a new anomaly, which is submitted as one record and changes no existing evidence. *Acceptance (T-S35-UXP-014, deterministic):* Playwright e2e: flagging a new anomaly creates one anomaly record and existing evidence is unchanged; the status history is in time order; the five state snapshots pass.

<!-- statement: uxp.authorization_inbox -->
**S35-UXP-015 MUST** — The authorisation inbox follows appendix F §1 and screen card V4.11; every item is a ReviewItem of the ReviewQueue (SAI 3.3 UX-005) and no separate review interface exists. Each item shows what is missing, at most two options with the consequence of each, and the due time. Items can be grouped and filtered by type, project and due time, but grouping is for browsing only (S35-UXP-016). The signing method follows OD-31 (S35-BEN-019); before the decision the detail page only shows the steps for signing on the command line with an enrolled key (today `lab-brain review resolve` for Causal Warrant Gate reviews), and nothing is signed in the browser. *Acceptance (T-S35-UXP-015, deterministic):* Playwright e2e: the number of inbox items equals the number of ReviewItems of the ReviewQueue that the identity may resolve; every item shows what is missing and at most two options; no approval path bypasses a ReviewItem (route scan); while OD-31 is undecided the detail page has no signing form.

<!-- statement: uxp.per_item_signature -->
**S35-UXP-016 MUST** — Batch operations are limited to browsing, grouping, filtering and sorting. Every authorisation, Owner gate and review still resolves one ReviewItem on its own and is signed item by item by that identity with an enrolled key (signing method per OD-31, S35-BEN-019), each showing what is missing and its consequences before signing. Neither the interface nor the API offers producing several signatures at once, approving several items at once, or replacing a signature with a click. *Acceptance (T-S35-UXP-016, deterministic):* Deterministic tests: (1) an approval request with several item identifiers sent to the inbox or the API is always rejected and creates no signature; (2) one signing action creates at most one signature record; (3) an identity without an enrolled key cannot complete signing; (4) a route scan finds no batch approval endpoint.

<!-- statement: uxp.envelope_page -->
**S35-UXP-017 MUST** — The research envelope page follows appendix F §1 and screen card V4.12: effective scope, boundaries, autonomy level, consumption against limit, expiry. The Owner can revoke it (a dangerous operation, S35-UXP-024); anyone else can only propose a new envelope, which the Owner decides and signs. *Acceptance (T-S35-UXP-017, deterministic):* Playwright e2e: consumption and limit agree with the cost ledger; a non-Owner sees no revoke action and a direct submission yields 403; after revocation the next reservation is rejected.

<!-- statement: uxp.report_view -->
**S35-UXP-018 MUST** — Reports follow the structure of appendix F §2 and screen card V4.13; switching language changes no number, unit or identifier; PDF, HTML and an evidence bundle (with a hash list) can be exported. Downloading an export is not publication. Sharing a report or evidence bundle externally is a publication act (dangerous operation D11) behind an Owner gate (S35-SEC-002) and is offered only when every claim it contains meets S35-CWG-002 (appendix E §4): the consequence preview lists each claim and whether it meets S35-CWG-002, and when any claim does not, the preview names those claims and offers no share action. *Acceptance (T-S35-UXP-018, deterministic):* In reports in both languages every number, unit, identifier and status name is identical; the evidence bundle's hash list matches its files; an external sharing action is rejected without an Owner gate; for a report containing a claim that does not meet S35-CWG-002 the preview lists that claim, the screen has no share button, and a direct API request returns 403 with the error class POLICY_BLOCK and creates no publication record.

<!-- statement: uxp.notifications -->
**S35-UXP-019 MUST** — Notifications follow screen card V4.14: in-app notifications list my pending items, due-time reminders and research campaign status changes; email notifications are optional, each person chooses immediate, daily digest or off, and every email has an unsubscribe link. Notifications carry only a link and a summary, with no research content and no sensitive data beyond identifiers. *Acceptance (T-S35-UXP-019, deterministic):* Deterministic tests: every event type creates an in-app notification; with daily digest set, at most one email a day is sent; nothing is sent after unsubscribing; a scan of email content finds no research data field.

<!-- statement: uxp.tools_workers -->
**S35-UXP-020 MUST** — The tools and simulator workers screen follows screen card V4.15: occupancy, queue, failures and dead letters, and reruns of licensed simulation tools; licence use against limit. A rerun reuses the original job's idempotency key and reservation and never consumes usage twice. This screen offers no cancellation; stopping a research campaign is done by the Owner only (dangerous operation D1a). *Acceptance (T-S35-UXP-020, deterministic):* Playwright e2e with fake simulator workers: occupancy and queue figures agree with job states; a dead-lettered item can be rerun and creates exactly one new attempt; licence use against limit is correct; the screen has no cancel or stop action (route scan).

<!-- statement: uxp.system_status -->
**S35-UXP-021 MUST** — System status is derived from SAI 3.3 UX-007 and keeps no separate list; each check shows its last run time, result and evidence link; when unhealthy it shows the affected work and the next step. *Acceptance (T-S35-UXP-021, deterministic):* After a Capability is disabled, system status shows it unhealthy with the affected work at the next check; every item on the screen maps to a Capability, health check or queue-depth source.

<!-- statement: uxp.domain_admin -->
**S35-UXP-022 MUST** — Domain management follows screen card V4.17: installed domain packages, versions, install check results (S35-DOM-005), declared unit vocabulary and evaluation fields. Installation and removal happen only through the release process (appendix G §2); the screen only displays and never accepts uploaded code. *Acceptance (T-S35-UXP-022, deterministic):* Playwright e2e: a package that failed its install check shows BLOCKED or UNSUPPORTED with the reason; the screen has no action that uploads or runs code (route scan).

<!-- statement: uxp.accounts_admin -->
**S35-UXP-023 MUST** — Accounts and administration follow screen card V4.18: account list, invitations, deactivation and reactivation, roles (ADMIN and MEMBER only), projects and their memberships (opening and archiving a project and granting, changing or removing a membership are for an active ADMIN only, as in G7 `accounts/projects.py`), each project's administrator contacts, API tokens, language-model connections and routing, and the security audit event view. Administrator contacts are for display only: an ADMIN may name which active ADMINs a project's no-permission state shows (every active ADMIN when none is named); naming one grants no authority and creates no membership. A project's egress declaration stays with the member holding that project's LLM_EGRESS scope (G7 `/projects/<id>/egress`) and is shown here read-only. Governance identities (reviewer, authoriser, evaluator) are shown on a separate tab, apart from account roles. *Acceptance (T-S35-UXP-023, deterministic):* Playwright e2e: the role menu has only ADMIN and MEMBER; granting a reviewer identity does not change the account role; only ADMIN can see this screen and a MEMBER opening it directly gets 403; naming administrator contacts changes no membership, scope or role (database comparison before and after); an ADMIN's attempt to grant themself a membership is refused, as in G7; the egress declaration of a project cannot be changed from this screen.

<!-- statement: uxp.dangerous_actions -->
**S35-UXP-024 MUST** — Every dangerous operation listed in appendix V §V5 has: a consequence preview (number of affected jobs, cost spent and reserved, affected people or data), the confirmation that table prescribes (typing the name, re-authentication, signing, or a combination), an explicit mark when it cannot be undone, and a link to the record when done. Stopping is split into D1a Owner stop (single confirmation, no re-authentication required) and D1b creator cancellation (not offered until OD-33 is decided); quarantine is split into D13a proposal by a project member and D13b decision at an Owner gate (irreversible, no un-quarantine). Archiving a project (D10) and removing a project member (D12) are done by an active ADMIN only (G7 `accounts/projects.py`); a project OWNER membership gains no such authority unless OD-40 decides otherwise. An operation not in the table that would abort work, revoke an authorisation or remove data is first added to the table by amendment. *Acceptance (T-S35-UXP-024, deterministic):* Playwright e2e tests each row of §V5: without confirmation nothing runs; after confirmation it runs and creates a record; an irreversible operation shows the irreversible mark; an operation requiring re-authentication asks for it when the last authentication is more than 5 minutes old; D1a needs a single confirmation only; neither D1b nor un-quarantine has any route (route scan); D13a creates exactly one quarantine-proposal ReviewItem and leaves claim status unchanged; D10 and D12 submitted by a MEMBER, including one whose membership role is OWNER, yield 403 and change nothing; removing the last active OWNER membership of a project is refused.

<!-- statement: uxp.quantity_display -->
**S35-UXP-025 MUST** — Scientific values are displayed per appendix V §V6: always with a unit; with an uncertainty as "value ± uncertainty unit" stating the coverage factor, the uncertainty to 2 significant figures and the value to the same decimal place; an unknown uncertainty is stated as unknown, never omitted; measured values, simulation (model output), literature values and derived values are distinguished by text labels, not by colour alone; a quantity without a unit is never shown as a physical quantity; both languages use the same format; no uncalibrated probability is shown. *Acceptance (T-S35-UXP-025, deterministic):* Snapshot tests with fixed data cover a positive and a negative example of every §V6 rule, one per language; removing any label or unit makes the test fail.

<!-- statement: uxp.date_number_format -->
**S35-UXP-026 MUST** — Stored and exported times are always UTC in ISO 8601; screens show the user's chosen time zone with its offset (for example 2026-12-13 18:05 (UTC+8)); a relative time is only shown next to an absolute time; the decimal and thousands separators are the same in both languages. *Acceptance (T-S35-UXP-026, deterministic):* Snapshot tests: the same record in two time zones and two languages follows the rules; every time field of an export parses as ISO 8601 and is UTC.

<!-- statement: uxp.message_catalog -->
**S35-UXP-027 MUST** — Restates SAI 3.3 UX-006 and S35-RPT-003 and adds no L1 work: interface text comes from the versioned MessageCatalog and is never generated by a language model at display time; Traditional Chinese and English have the same key set. A plain explanation at the first occurrence of a technical term is new L4 work, accepted under §V7.1 and S35-UXP-005. *Acceptance (T-S35-UXP-027, deterministic):* The MessageCatalog key sets of both languages are identical with nothing missing; a page scan finds no user-facing text that bypasses the MessageCatalog (the existing bilingual consistency check is reused).

<!-- statement: uxp.error_messages -->
**S35-UXP-028 MUST** — Restates SAI 3.3 UX-002 and UX-003 and adds no L1 work: every displayed failure carries one of the five error classes and a reason_code; the default response contains no technical diagnostics, and expanding diagnostics requires a server-side permission check. The three-part error text (what happened, why, next step) is L4 work, accepted under §V7.2 and S35-UXP-005. *Acceptance (T-S35-UXP-028, deterministic):* The conditions of T-UX-002 and T-UX-003 are reused: every error response carries an error class and a reason_code; default content has no stack trace, file path or prompt fragment; an expansion request without permission is rejected.

<!-- statement: uxp.accessibility -->
**S35-UXP-029 MUST** — The interface conforms to WCAG 2.2 AA: W1 to W7 can be completed with the keyboard and with the screen readers of appendix V §V7.3, focus is visible, text contrast is at least 4.5 to 1, status is never conveyed by colour alone, graphics have text alternatives, and form errors name the field in text. *Acceptance (T-S35-UXP-029, deterministic):* The five states of every screen are checked automatically with axe with 0 critical and 0 serious violations; W1 to W7 are walked by a keyboard-only Playwright e2e test; W1 to W7 are also walked by hand once with NVDA and Firefox on Windows and once with VoiceOver and Safari on macOS, and each walk is recorded (date, software versions, tester, and for every task whether it was completed or which barrier stopped it); the keyboard and screen-reader walkthrough records are attached and no barrier that stops a task is left open.

<!-- statement: uxp.responsive -->
**S35-UXP-030 MUST** — Full functionality is provided at widths of 1280px and above; tablets of 768px to 1279px can complete inbox review and signing and read research campaigns and reports; narrower widths can at least read reports and the inbox without page-wide horizontal scrolling. *Acceptance (T-S35-UXP-030, deterministic):* Playwright e2e runs the corresponding tasks at widths 1440, 1024 and 390; one signing is completed at 1024; there is no page-wide horizontal scrolling at 390.

<!-- statement: uxp.design_system -->
**S35-UXP-031 MUST** — The design system defines colour, type-size and spacing tokens and the components for status labels, tables, forms, empty, error and no-permission states, confirmation dialogs, value display and the evidence graph; each component has an example page with examples of the five states. New screens use only these components. *Acceptance (T-S35-UXP-031, review):* Review: a design or front-end reviewer who took no part in the implementation reviews the example pages and the code after two scripted checks have run: a page check that finds, for every component listed in §V7.5, an example page showing all five states (loading, empty, error, no permission, success), and a token lint that finds no colour value (hex, rgb, hsl or named colour), font size or spacing value in any stylesheet or template outside the token file. It passes only if all hold: (1) both scripted checks pass and their output is attached; (2) status labels have both text and colour; (3) a check of 5 screens finds no visual pattern that bypasses the components; (4) the example pages themselves pass the axe check of S35-UXP-029.

<!-- statement: uxp.sign_in_identity -->
**S35-UXP-032 MUST** — Sign-in, MFA enrolment and verification, and password reset follow screen cards V4.19 to V4.21, and none of the three screens needs JavaScript. A failed sign-in never reveals whether the account exists; a locked account shows when it unlocks; in the no-JavaScript edition MFA uses TOTP (RFC 6238), and enrolment shows one-time recovery codes and asks the user to confirm they were saved; a password reset link is single-use and expires after 30 minutes, and a reset revokes every session and API token (S35-BEN-008); an Owner or governance identity without MFA can, after sign-in, open only the MFA enrolment page. *Acceptance (T-S35-UXP-032, deterministic):* Playwright e2e with JavaScript disabled: a nonexistent account and a wrong password show the same message and status code; after the 5th failure the lock and unlock time are shown; after MFA enrolment the next sign-in asks for the second factor; a reset link used twice or after 30 minutes is rejected; after a reset the old session gets 401; an Owner without MFA who opens any other page is redirected to MFA enrolment; the five state snapshots of the three cards pass.

<!-- statement: uxp.key_enrollment -->
**S35-UXP-033 MUST** — The governance key screen follows screen card V4.22: the key holder creates an Ed25519 key on their own computer (the existing `lab-brain review keygen`), pastes the public key and a server challenge signed with the private key (proof of possession) on the screen, and submits it as an enrolment request; enrolment takes effect only when the authoriser of appendix E §1 signs it with their key (the same pattern as the existing `lab-brain review enrol`, in which an authority enrols a reviewer key), and the screen only shows the request, its status and the result; the private key is never uploaded. The holder, or the authority that enrolled the key, can revoke it (dangerous operation D15); after revocation no signature made with that key counts (the existing revoke semantics). The Owner signing key and the recovery authority follow S35-SEC-009 to S35-SEC-015: the screen shows them read-only with their state (active, suspended, recovery waiting with the time left, rotated or revoked) and the genesis fingerprint of the Owner trust anchor, and offers no lifecycle action, because lifecycle statements are signed offline. *Acceptance (T-S35-UXP-033, deterministic):* Deterministic tests: an enrolment request without proof of possession is rejected; an enrolment request has no effect and cannot be used to sign before the authoriser signs it; a request whose content looks like a private key (a PEM private-key header) is rejected and its content is not logged; after revocation a signature made with that key is not counted; a revocation by anyone other than the holder or the enrolling authority is rejected; a route scan finds no server endpoint that creates or stores a private key or accepts an Owner-key lifecycle statement; with a fixture Owner trust file the screen shows each Owner-key state and the genesis fingerprint; the five state snapshots pass.

<!-- statement: uxp.datasets -->
**S35-UXP-034 MUST** — The dataset list and detail follow screen card V4.23: each dataset shows its source file and hash, row count, rows not used, a summary of units and conditions, the research campaigns and claims that use it, and its quarantine status. The detail page offers the original file for download and the correction history of every row. Project members can only propose a quarantine (dangerous operation D13a); quarantine is decided and signed at an Owner gate (D13b), is irreversible and has no un-quarantine. *Acceptance (T-S35-UXP-034, deterministic):* Playwright e2e: the list count agrees with the database; the original file hash on the detail page equals the hash at import; correction records are in time order and the original row is unchanged; a researcher's quarantine submission creates exactly one quarantine-proposal ReviewItem and leaves claim status unchanged; the five state snapshots pass.

<!-- statement: uxp.hypothesis_detail -->
**S35-UXP-035 MUST** — Hypothesis detail follows screen card V4.24: epistemic stage and its change history, the declared mechanism and its mechanism identity (content hash), predictions and falsification conditions, supporting and refuting evidence, the distinguishability verdict against each competing explanation (with the experiment-set version), and the candidate discriminating experiments that can separate it. No uncalibrated probability is shown (appendix F §1). *Acceptance (T-S35-UXP-035, deterministic):* Playwright e2e: with fixed data the displayed mechanism identity equals the recorded content hash; every competing-explanation pair shows one of DISTINGUISHABLE, INDISTINGUISHABLE or UNRESOLVED with the experiment-set version; the screen shows no support as a percentage; the five state snapshots pass.

<!-- statement: uxp.next_experiment_flow -->
**S35-UXP-036 MUST** — W6 follows screen card V4.25 in three steps: (1) review candidates: each candidate discriminating experiment shows the pairs it distinguishes, its estimated cost and the authorisations it needs; (2) select: shows what will be registered and whether it lies within the research envelope and autonomy level; (3) register: within the envelope and level it is registered automatically under S35-REG-002 and the registration identifier is shown; outside them only one ReviewItem for the authoriser is created (inbox) and nothing is registered automatically. The three steps take at most 3 clicks in total (signing and confirmations excluded). *Acceptance (T-S35-UXP-036, deterministic):* Playwright e2e: with in-envelope fixed data the three steps complete and create one registration; outside the envelope one ReviewItem is created and there is no registration; clicks are at most 3; the select page shows the same content as the registration record; the five state snapshots pass.

<!-- statement: uxp.search_results -->
**S35-UXP-037 MUST** — The search results page follows screen card V4.26: results grouped by type, each group expandable to all results with paging; each result shows its type, project and last change; the query, type filter and paging cursor are kept in the URL; results the user may not read are absent exactly like results that do not exist. *Acceptance (T-S35-UXP-037, deterministic):* Playwright e2e: fixed data of each type appears in the right group; paging through "show all" has no duplicates and no gaps; an object with the same name in another project does not appear; reloading the URL gives the same results; the five state snapshots pass.

<!-- statement: uxp.personal_settings -->
**S35-UXP-038 MUST** — Personal settings follow screen card V4.27: display name, interface language, time zone (used by S35-UXP-026 for display), notification method (S35-UXP-019), MFA status and recovery-code regeneration, the user's own session list with sign-out of other sessions, and the user's own API tokens and governance keys (linking to screen card V4.22). Changing the time zone or language changes no stored data. *Acceptance (T-S35-UXP-038, deterministic):* Playwright e2e: after a time-zone change screen times follow the new zone and exports stay in UTC; after a language change every text on the page uses the other language's keys; after signing out other sessions those sessions get 401; the five state snapshots pass.

<!-- statement: uxp.progress_page -->
**S35-UXP-039 MUST** — The progress page follows screen card V4.28: current step and total steps, elapsed time, cost spent and reserved, recent events; the no-JavaScript edition is a server page that refreshes every 10 seconds; on completion or failure it shows the result and the next step. The progress page has no cancel action; stopping a research campaign is done by the Owner only (D1a), and creator cancellation depends on OD-33. *Acceptance (T-S35-UXP-039, deterministic):* Playwright e2e with JavaScript disabled: after a fake long job is submitted, every refresh shows a step consistent with the job state; on completion a result link is shown; a non-Owner's progress page has no stop or cancel action and a direct stop request yields 403; the five state snapshots pass.

<!-- statement: uxp.evidence_graph -->
**S35-UXP-040 MUST** — The evidence graph follows screen card V4.29: nodes are claims, evidence and sources; edges are support or refutation. The no-JavaScript edition (the default before OD-24 is decided) shows a paged table by default; selecting a node shows a server-rendered neighbourhood SVG subgraph (depth at most 2, at most 200 nodes) in which every node links to its own neighbourhood. The JavaScript edition adds zoom, pan and selection over the whole graph. Both editions have the same node and edge sets. *Acceptance (T-S35-UXP-040, deterministic):* Playwright e2e: in the no-JavaScript edition Tab and Enter alone reach the neighbours of any node; the SVG subgraph has at most 200 nodes and matches the corresponding table rows; with data of 1,000 or more nodes the server response p95 for table paging and subgraphs is below 300 ms; in the JavaScript edition zoom and selection are also tested; the five state snapshots pass.

<!-- statement: uxp.help_and_problem_reports -->
**S35-UXP-041 MUST** — Help and problem reports follow screen card V4.30 and appendix V §V7.6: every screen links to its own help page from the global frame and from its no-permission state; the help centre is served by the deployment itself in both languages and needs no JavaScript and no external site; the report-a-problem form attaches the `error_id` and the page type when opened from an error or no-permission state, shows the user exactly what will be sent before submission, sends no research content, form content or diagnostics, and delivers the report only to the deployment's active ADMINs. Forwarding reports to the supplier is not offered until the support model (OD-38) is decided. *Acceptance (T-S35-UXP-041, deterministic):* Playwright e2e: each screen's help link opens a help page in the current language with status 200 and no external resource; opening the form from an error state fills in that `error_id`; the preview lists every field that will be sent; after submission exactly one report record exists, only ADMINs can see it, and a scan finds no research content in it; no route sends a report to an external address; the five state snapshots of V4.30 pass.

<!-- statement: uxp.suspect_investigation -->
**S35-UXP-042 MUST** — The SUSPECT-record investigation screen follows screen card V4.31: for each open compromise investigation it shows the key, the affected period, the five verification results of S35-SEC-022 for each affected record, the dependent records as an expandable tree, which envelopes, registrations, claims and publications are QUARANTINED, and the offline steps to ratify or repudiate each record; it offers no ratify, repudiate or release button, because those are signed offline (OD-31). The authorisation inbox (V4.11), the research envelope page (V4.12) and the report (V4.13) mark every SUSPECT or QUARANTINED item with a label and the message keys `envelope.suspect`, `inbox.item_suspect`, `report.claim_quarantined` and `authority.suspect_explained`, which name the investigation and link to it; the governance key screen (V4.22) shows the authority epoch, the threshold, the custodians, pending transitions with their notice time left and their holds, the freshness of the external checkpoint and, for a reconstructed deployment, the reconstruction banner. *Acceptance (T-S35-UXP-042, deterministic):* Playwright e2e with a fixture compromise: the investigation screen lists exactly the records of the investigation register with their five results and dependents; a quarantined envelope, inbox item and report claim each show the label and the named message key with a link to the investigation; a refused action shows `authority.suspect_explained` instead of a bare refusal; the governance key screen shows epoch, threshold, custodians, pending transitions with time left and holds; a route scan finds no endpoint that ratifies, repudiates or releases from the browser; the five state snapshots pass.

<!-- statement: uxp.custodian_suspension_roles -->
**S35-UXP-043 MUST** — Appendix V names the governance custodian and the suspension-credential holder as roles (§V2.1) with their own workflows W9 (custodian: review a pending transition in the offline tool, verify identity out of band, sign or refuse, hold, resolve) and W10 (suspension holder: suspend the Owner key, hold a transition, report a compromise, within the bounds of S35-SEC-028 and S35-SEC-029) (§V2.2). Every "View offline steps" link of the product opens screen card V4.32, which lists, for the transition at hand, the offline tool to use, the full fingerprints to read back, the registered channels to use and the warning that the short code is a transport check only; the product never offers a button that signs, resolves or lifts. The governance key screen (V4.22) shows a bounded suspension with its holder class and its remaining time, the open investigation and the dual-control requirement, and never states that a suspension lasts until the threshold acts. *Acceptance (T-S35-UXP-043, deterministic):* Playwright e2e with fixture states: every "View offline steps" link opens V4.32 with the fingerprints of the pending transition and the registered-channel instructions; a bounded suspension shows its holder class and a countdown to its maximum; a contained deployment shows the dual-control requirement on every consequential action; a route scan finds no endpoint that signs, resolves or lifts from the browser; the five state snapshots pass.

### 3.27 Front-end engineering (FEN)

Front-end architecture (OD-24) with every acceptance defined first for the no-JavaScript edition, CSP, cookies, escaping, CSRF, the typed API client, browser matrix, tests, performance budgets, real-user monitoring and static assets. Details in [Appendix V](sai35/product-experience-engineering.md) §V8.

<!-- statement: fen.progressive_enhancement -->
**S35-FEN-001 MUST** — The front-end architecture follows the Owner decision OD-24. Every acceptance is defined first for the no-JavaScript edition: every main task can be completed without JavaScript (signing in W5 follows the no-JavaScript flow of OD-31); enhancements that need JavaScript (evidence-graph zoom, live progress, loading skeletons) are built only after OD-24 chooses an option that needs JavaScript and the S35-GOV-009 relaxation review is complete, and they fall back to a working server page when they fail. *Acceptance (T-S35-FEN-001, deterministic):* Playwright e2e completes W1 to W7 successfully in a browser with JavaScript disabled; when OD-24 chooses an option that needs JavaScript, the same tests also pass with JavaScript enabled.

<!-- statement: fen.csp -->
**S35-FEN-002 MUST** — Every response carries the CSP target that currently applies (appendix V §V8.2). CSP-T0 applies now and until the condition for CSP-T1 holds: default-src 'none'; script-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'. Compared with today's policy it removes style-src 'unsafe-inline', adds object-src 'none' and states script-src 'none' explicitly, and relaxes nothing. CSP-T1 is CSP-T0 with script-src 'self' and connect-src 'self'; it is a relaxation of today's policy (S35-ISSUE-31) and applies only after OD-24 chooses an option that needs JavaScript and an S35-GOV-009 relaxation review record exists. Neither target allows 'unsafe-inline', 'unsafe-eval', a nonce, a hash or another origin. *Acceptance (T-S35-FEN-002, deterministic):* Header test: the CSP of every route, error pages and attachments included, equals the applicable target exactly, which is CSP-T0 while no relaxation review record for OD-24 exists and CSP-T1 only when one does; a configuration that sends CSP-T1 without that record makes start-up fail; a scan of every HTML response that the browser renders finds no inline script, inline event attribute, style attribute or style element.

<!-- statement: fen.cookies -->
**S35-FEN-003 MUST** — The product sets exactly three cookies, each as appendix V §V8.3 gives it: the session cookie __Host-lb_session, the anonymous sign-in cookie __Host-lb_anon (Max-Age 86400) and the language cookie __Host-lb_locale (Max-Age 31536000). Each has HttpOnly, Secure, SameSite=Strict and Path=/ and no Domain. In production mode Secure cannot be turned off and the service refuses to start when it is configured off; only the development mode on plain HTTP may drop Secure, and then the three names drop the __Host- prefix. Tokens are never stored in localStorage or sessionStorage. *Acceptance (T-S35-FEN-003, deterministic):* Header tests check every Set-Cookie of every route in production mode: each of the three cookies has exactly the attributes of appendix V §V8.3, and any other cookie name fails the test; in production mode a cookie configured without Secure makes start-up fail; a scan of front-end code finds no token written to localStorage or sessionStorage.

<!-- statement: fen.output_escaping -->
**S35-FEN-004 MUST** — All output goes through HTML escaping (reusing the existing e() and h()); new pages never bypass it by string concatenation, and a static check treats a bypass as an error. JavaScript inserts data only with textContent or a safe template, never innerHTML. *Acceptance (T-S35-FEN-004, deterministic):* The static check fails when one unescaped output is added; rendering every screen with fixed data containing script tags and event attributes produces no executable markup.

<!-- statement: fen.csrf_post -->
**S35-FEN-005 MUST** — Every state-changing form accepts POST only and checks the CSRF token (reusing the existing mechanism) and the Origin; resubmission is safe: a submission that spends resources carries an idempotency key (S35-BEN-004), so a refresh never runs it twice. *Acceptance (T-S35-FEN-005, deterministic):* A POST without a CSRF token or with a mismatched Origin is rejected; calling a state-changing route with GET is rejected; submitting the same form twice creates one job.

<!-- statement: fen.typed_api_client -->
**S35-FEN-006 MUST** — JavaScript always calls /api/v1 through types and a client generated from the OpenAPI contract (S35-BEN-002) and never hand-writes request formats; the client is regenerated when the contract changes, and the type check must pass in CI. *Acceptance (T-S35-FEN-006, deterministic):* CI regenerates the client from OpenAPI and compares it with the committed version, failing on any difference; the type check passes in strict mode; a static scan finds no fetch call that bypasses the generated client.

<!-- statement: fen.browser_matrix -->
**S35-FEN-007 MUST** — Supported browsers: the last two stable desktop versions of Chrome, Edge, Firefox and Safari; the last two versions of iPadOS Safari (review and signing); and, on phones, the last two versions of iOS Safari and of Android Chrome for the tasks that appendix V §V7.4 offers below 768 px (reading reports and the authorisation inbox). An unsupported browser sees a notice, and the main tasks remain usable through server pages. *Acceptance (T-S35-FEN-007, deterministic):* Playwright e2e runs W1 to W7 once on each of the Chromium, Firefox and WebKit engines at desktop size, and runs reading a report and opening an inbox item at a 390 by 844 phone viewport on WebKit (iOS Safari profile) and at a 412 by 915 phone viewport on Chromium (Android Chrome profile), checking that no page scrolls sideways and that both tasks complete; the support matrix document lists the versions, the device profiles and the last verification date; a missing engine is recorded as BLOCKED (S35-GOV-014).

<!-- statement: fen.test_pyramid -->
**S35-FEN-008 MUST** — Front-end tests include: snapshot tests of the five states of every screen (S35-UXP-005), at least one Playwright e2e test for each of W1 to W7, visual regression, axe accessibility checks, and unit tests of JavaScript components. In an environment without Chromium, e2e tests are recorded as BLOCKED and are never skipped or replaced by weaker tests (S35-GOV-014). *Acceptance (T-S35-FEN-008, deterministic):* The CI report lists the number and result of each of the five test classes; CI fails when any class has 0 tests; when no browser is available the status is BLOCKED, not passed.

<!-- statement: fen.web_vitals -->
**S35-FEN-009 MUST** — Under the measurement conditions of appendix V §V8.8 (5 named pages, the data volume of S35-NFR-002, one run each with Lighthouse's default mobile throttling and desktop settings, at least 5 runs per page taking the 75th percentile): LCP at most 2.5 s, INP at most 200 ms (lab method of §V8.8), Total Blocking Time at most 200 ms, CLS at most 0.1; a Lighthouse performance score of at least 90, and accessibility and best-practice scores of at least 95. Compressed transfer budgets per page [PROPOSED VALUE]: CSS at most 50 KB; JavaScript 0 bytes in the no-JavaScript edition and, in the JavaScript edition allowed by OD-24, at most 150 KB on first load and at most 300 KB on the evidence-graph page. *Acceptance (T-S35-FEN-009, deterministic):* The CI performance job runs per §V8.8 and outputs a report with the Lighthouse version, the throttling parameters and the compressed CSS and JavaScript bytes of every page; any metric, score or transfer budget outside its limit on any page fails, and any script in a page of the no-JavaScript edition fails. In the lab, INP is computed with the `web-vitals` library's `onINP` (with `reportAllChanges`) over the fixed scripted interaction list of §V8.8 for each page, taking the worst interaction; field INP at the 75th percentile is reported under S35-FEN-012.

<!-- statement: fen.server_latency -->
**S35-FEN-010 MUST** — At the data volume of S35-NFR-002 with 20 concurrent users, server response p95 for ordinary pages and API reads is below 300 ms; every list is paged (S35-BEN-002). Evidence graph: the no-JavaScript edition presents data of 1,000 or more nodes as a paged table with neighbourhood SVG subgraphs (depth at most 2, at most 200 nodes); the JavaScript edition (per OD-24) stays zoomable and selectable at 1,000 or more nodes, or otherwise falls back to the table automatically. *Acceptance (T-S35-FEN-010, deterministic):* The load-test report lists hardware, data volume, concurrency and the p95 of every route; any route over the limit fails; in the no-JavaScript edition the p95 of table paging and neighbourhood subgraphs with 1,000-node data is below 300 ms; in the JavaScript edition zoom and selection at 1,000 nodes are also tested.

<!-- statement: fen.long_running_progress -->
**S35-FEN-011 MUST** — Long-running work (simulation, research campaigns, import parsing, report generation) has a progress page (screen card V4.28); on submission the server answers with a 303 redirect to the progress page; closing the browser does not affect the work; the no-JavaScript edition shows progress on a server page that refreshes itself every 10 seconds, and the JavaScript edition (per OD-24) polls every 5 seconds or uses server push. *Acceptance (T-S35-FEN-011, deterministic):* Playwright e2e: submitting a fake long job yields a 303 and the progress page; after the page is closed the job continues and completes; reopening the progress page shows the correct state; with JavaScript disabled the progress page still updates.

<!-- statement: fen.rum_error_reporting -->
**S35-FEN-012 MUST** — Hosted deployments collect anonymous real-user performance and error data: the no-JavaScript edition uses server-side Server-Timing, response times and error aggregates; the JavaScript edition (per OD-24) also collects the browser's 75th-percentile LCP, INP and CLS and front-end errors. Data goes only to the deployment's own same-origin endpoint, never through a third party, contains no account identifier, URL query parameter or research content, and follows the egress policy; self-hosted deployments have it off by default and the administrator decides whether to enable it. *Acceptance (T-S35-FEN-012, deterministic):* Deterministic tests: measurement requests go only to the same-origin endpoint; a content scan finds no account identifier, query parameter or research data field; with the self-hosted default settings there is no measurement request; the dashboard shows the 75th percentile per page type; in the JavaScript edition front-end errors are recorded through the same-origin endpoint with the release version.

<!-- statement: fen.static_assets -->
**S35-FEN-013 MUST** — Static assets (CSS, and JavaScript where OD-24 allows it) use file names containing their content hash and are served with `Cache-Control: public, max-age=31536000, immutable`; HTML containing personal data is served with `Cache-Control: no-store`; static assets are served only from the same origin (CSP 'self') and no external CDN is used; the build produces a hash list that is compared at deployment. Any later external source would be a CSP relaxation and needs its own issue. Neither inline style element of G7 reaches a page the browser renders: the one in `page()` (`pages.py:359`) moves to the fingerprinted CSS file, and the self-contained report document of `summary_document()` (`pages.py:2783`), which keeps its embedded style so that the file stays complete and its digest unchanged, is served only as a download (`Content-Disposition: attachment`) instead of inline. *Acceptance (T-S35-FEN-013, deterministic):* After the build every static file name contains its content hash and agrees with the list; header tests: static files have the long cache lifetime and immutable, HTML has no-store; changing one CSS byte produces a new file name; a page scan finds no resource from an external origin; a source scan of `src/lab_brain/interfaces/web/` finds no `style=` attribute and exactly one `<style` occurrence, inside `summary_document()`; a response scan finds no `<style` or `style=` in any HTML response not served as an attachment, and the report document response carries `Content-Disposition: attachment`.

<!-- statement: fen.cross_origin_opener_policy -->
**S35-FEN-014 MUST** — Every HTML response carries `Cross-Origin-Opener-Policy: same-origin` (Appendix V §V8.2), a header separate from the CSP targets of S35-FEN-002 that tightens and never relaxes them; a page that opens another origin in a new window keeps no reference to it. CSP violation reporting and Trusted Types for CSP-T1 stay with the OD-24 review (S35-ISSUE-31). *Acceptance (T-S35-FEN-014, deterministic):* Header tests on every route of the fixture deployment: each HTML response carries `Cross-Origin-Opener-Policy: same-origin` exactly once, and both CSP targets are byte-identical to S35-FEN-002; a route scan finds no HTML response without it.

### 3.28 Back-end engineering and API (BEN)

API with optimistic concurrency, paging, error format, idempotency, tokens, rate limits, sessions, identity, organisation isolation, queue, evidence bundles, logs, security audit, migrations, encryption, integrations, signing and key custody (OD-31) and upload safety. Details in [Appendix V](sai35/product-experience-engineering.md) §V9.

<!-- statement: ben.versioned_api -->
**S35-BEN-001 MUST** — A versioned JSON API (/api/v1) covers the reads and ordinary operations of the screens; screens and API share one service layer and one authorisation check. An incompatible change goes only into a new major version; the previous major version stays available for at least 180 days after its deprecation is announced [PROPOSED VALUE], and its responses carry the Deprecation and Sunset headers with the announced dates. Mutable resources use optimistic locking: read responses carry an ETag, PUT, PATCH and DELETE require If-Match, a version mismatch returns 412 and a missing If-Match returns 428; screen forms carry the version in a hidden field and on conflict show what someone else changed instead of overwriting it. Append-only records (evidence, claim events) have no modifying endpoint. Signing and the resolution of Owner gates and reviews still go only through ReviewItems and enrolled keys (S35-UXP-016), and an API token never substitutes for a signature. *Acceptance (T-S35-BEN-001, deterministic):* For every screen operation the result and authorisation decision are the same through the screen and through the API (parameterised tests); calling a signing endpoint with an API token is always rejected; a modification without If-Match gets 428 and one with a stale ETag gets 412 with the data unchanged; when two sessions edit the same form, the later submitter sees the conflict screen; in a test with a deprecated major version, its responses carry Deprecation and Sunset headers at least 180 days apart, and the version still answers until the Sunset date.

<!-- statement: ben.openapi_pagination -->
**S35-BEN-002 MUST** — The API has an OpenAPI contract that CI compares with the implementation; incompatible changes appear only in a new major version, and the previous major version is kept for at least 180 days after its deprecation is announced, with an announced retirement date (S35-BEN-001). Every list endpoint uses opaque cursor paging, 50 items per page by default and at most 200, with a stable order (creation time plus identifier) stated in the contract. *Acceptance (T-S35-BEN-002, deterministic):* Contract tests compare every endpoint's requests and responses; an incompatible change in v1 makes CI fail; walking a list by cursor while data changes yields no duplicates and no gaps; a limit above 200 returns 400.

<!-- statement: ben.problem_details -->
**S35-BEN-003 MUST** — API errors are returned as RFC 9457 problem details carrying the SAI 3.3 error class, reason_code, MessageCatalog key, error_id and trace_id. SAI 3.3 UX-003 two-level disclosure applies: the default response has only these fields and the MessageCatalog text, and detail contains no technical diagnostics; diagnostics are available only through the error_id lookup endpoint, with a server-side permission check and masking by clearance; a cross-project error_id returns 404. *Acceptance (T-S35-BEN-003, deterministic):* Every error path's response has the problem-details structure; the default response has no stack trace, path or prompt fragment; a diagnostics lookup without permission is rejected; a cross-project error_id yields 404.

<!-- statement: ben.idempotency -->
**S35-BEN-004 MUST** — API requests that change state or spend resources accept an Idempotency-Key; a resubmission by the same identity to the same route with the same key within 24 hours returns the same result for the same content and 422 for different content; resubmitting a simulation job never runs or reserves it twice. *Acceptance (T-S35-BEN-004, deterministic):* Submitting the same key twice creates one job and one reservation; the same key with different content yields 422; different identities using the same key do not affect each other.

<!-- statement: ben.api_tokens -->
**S35-BEN-005 MUST** — Programmatic access uses personal or service tokens. Every token has a scope (the list of §V9.4) and an expiry (30 days by default, at most 90); its holder is notified 7 days and 1 day before it expires; it is shown only once at creation; the server stores only its hash; it can be revoked at any time; it is revoked when the account is deactivated or its role changes. A token can never obtain signing, review, Owner gate or research envelope authority. *Acceptance (T-S35-BEN-005, deterministic):* A call outside the scope yields 403; an expired or revoked token yields 401; creating a token with an expiry above 90 days is refused and a token created without one expires after 30 days; the expiry notices are sent 7 days and 1 day before; the database holds only hashes; a deactivated account's tokens stop working at once; no scope combination can call a signing endpoint.

<!-- statement: ben.api_csrf -->
**S35-BEN-006 MUST** — An API request authenticated by the session cookie is always checked for the CSRF token and Origin; a request authenticated by a Bearer token never reads cookies. A state-changing request that carries a cookie but no CSRF token is always rejected. *Acceptance (T-S35-BEN-006, deterministic):* A POST with a cookie but no CSRF token is rejected; a request with a Bearer token and someone else's cookie is judged by the token identity only; a mismatched Origin is rejected.

<!-- statement: ben.rate_limits -->
**S35-BEN-007 MUST** — Each identity and each source address is rate limited, with configurable defaults in §V9.4; exceeding a limit returns 429, Retry-After and problem details (error class POLICY_BLOCK, no automatic retry). Sign-in keeps the existing failure lock-out (5 failures lock for 15 minutes). *Acceptance (T-S35-BEN-007, deterministic):* A request over each default limit gets 429 with Retry-After; service resumes after the window; after the 5th failed sign-in the account is locked for 15 minutes.

<!-- statement: ben.session_lifecycle -->
**S35-BEN-008 MUST** — The session idle timeout is at most 2 hours and the absolute timeout at most 12 hours (as today, not relaxed). On deactivation, role change, MFA reset or password reset the server immediately revokes every session and API token of the account; a password change revokes the other sessions. A change of project membership takes effect at the next request (checked on every request, SAI 3.3 SEC-002). Dangerous operations require re-authentication within 5 minutes. *Acceptance (T-S35-BEN-008, deterministic):* Deterministic tests trigger each event in turn, after which requests with the old session or token get 401; idle and absolute timeouts are verified with a fake clock; after a project member is removed, the next request gets 403 or 404.

<!-- statement: ben.identity_mfa -->
**S35-BEN-009 MUST** — Identity supports OIDC single sign-on and local accounts (an administrator can turn local accounts off). Whether SAML 2.0 (including academic federations such as Shibboleth) and SCIM 2.0 account provisioning are supported is the Owner decision OD-39 and neither is offered before it; if supported, SCIM can only create and deactivate MEMBER accounts and project memberships and can never grant ADMIN, a governance identity or a key. The Owner and every governance identity with an enrolled key (reviewer, authoriser) must use MFA. For an OIDC sign-in of such an identity, the ID token must carry an `amr` claim containing `mfa` (RFC 8176) or an `acr` value that the deployment has configured as multi-factor authentication, each change of that configuration being a security audit event; otherwise the session must also pass local TOTP (appendix V §V4.20) before it can sign, decide or approve anything. Account roles remain ADMIN and MEMBER only (S35-SEC-004); a product role is an account role combined with a governance identity or project authorisation (§V2.1), and no account role is added. *Acceptance (T-S35-BEN-009, deterministic):* The account model accepts only ADMIN and MEMBER; an Owner or governance identity without MFA cannot sign; OIDC sign-in completes with a test identity provider; an OIDC sign-in of a governance identity whose ID token has neither `amr` containing `mfa` nor a configured `acr` value cannot sign or decide until local TOTP succeeds, and with a qualifying token it can; changing the configured `acr` values creates a security audit event; with local accounts off, local sign-in is rejected; while OD-39 is undecided there is no SAML or SCIM endpoint (route scan); when SCIM is supported, a SCIM request that sets ADMIN or a governance identity is rejected.

<!-- statement: ben.tenant_isolation -->
**S35-BEN-010 MUST** — Per OD-28: under A there is one organisation per deployment, organisations share no database and project isolation follows S35-SEC-003; under B or C every tenant table carries the organisation identifier and is enforced by PostgreSQL Row-Level Security with FORCE, the application role neither owns the tables nor has BYPASSRLS, and isolation never relies on application checks alone. *Acceptance (T-S35-BEN-010, deterministic):* Under A: a deployment configuration test confirms one organisation per database. Under B or C: every direct SQL read or write of another organisation's rows by the application role is rejected; every tenant table has RLS enabled and forced (catalogue scan).

<!-- statement: ben.durable_jobs -->
**S35-BEN-011 MUST** — Long-running work extends the SAI 3.3 Job (OPS-001, UX-002): retry limit, exponential back-off, dead-letter state, idempotent callbacks, and stoppable through an Owner stop (S35-SEC-006); job state can be queried through screens and the API. POLICY_BLOCK and USER_INPUT_ERROR are not retried. *Acceptance (T-S35-BEN-011, deterministic):* An external service error is retried up to the limit and then dead-lettered; POLICY_BLOCK is retried 0 times; a duplicate callback creates no second Run; after an Owner stop the job halts before its next side effect.

<!-- statement: ben.evidence_export -->
**S35-BEN-012 MUST** — Restates S35-EVI-001 and the immutable evidence of SAI 3.3 (no new L1 work): evidence and claim changes are append-only and every record can be replayed. New at L4: an evidence bundle can be exported with a hash list and an environment list and replay-verified in a new environment. *Acceptance (T-S35-BEN-012, deterministic):* Replaying the evidence bundle in a clean environment yields the same claim states; tampering with any file of the bundle makes the hash check fail.

<!-- statement: ben.structured_logs -->
**S35-BEN-013 MUST** — Application logs are structured and carry request_id, trace_id, organisation and identity; they contain no secrets, tokens, passwords or research content that the egress policy does not allow. Log retention follows S35-NFR-008. *Acceptance (T-S35-BEN-013, deterministic):* After W1 to W7 have run, a log scan finds no token, password, API-key pattern or research content marked non-public; every line has a request_id.

<!-- statement: ben.security_audit -->
**S35-BEN-014 MUST** — Every security event listed in §V9.10 is written to the security audit record: append-only, stored apart from research evidence, chained by hashes (extending the existing account_change_audit approach), with the chain head written outside the database daily. ADMIN can neither delete nor modify it; retention follows S35-NFR-008. The limits that apply to the superuser and the table owner are recorded as they are (A12 remains OPEN). *Acceptance (T-S35-BEN-014, deterministic):* Each event type is triggered once and found in the audit record; modifying or deleting an audit row as the application role is rejected; after a row is rewritten directly, the verification tool reports a broken chain.

<!-- statement: ben.migrations -->
**S35-BEN-015 MUST** — Database migrations use two phases, expand and contract; a released migration is never modified (numbering collisions follow the existing ordering rule). A release cycle is the interval between two consecutive releases and lasts at most 90 days [PROPOSED VALUE]; every contract step comes at least one release and at least 30 days after its expand step, and during that time the old code stays compatible. *Acceptance (T-S35-BEN-015, deterministic):* CI checks that the hashes of released migration files are unchanged and that every contract migration names its expand migration, which the release log shows released at least one release and at least 30 days earlier; in an upgrade drill from the previous release's database, both the old and the new code work during the expand phase.

<!-- statement: ben.encryption_secrets -->
**S35-BEN-016 MUST** — Transport allows only TLS 1.2 and above, and production mode sends HSTS; the database, object storage and backups are encrypted at rest and backup keys are not stored with the backups; secrets (language-model API keys, simulator worker credentials, signing keys) never enter the repository or logs and are never stored in plain text in the database; they are held in secret management and can be rotated. In hosted operation the data keys of the database, object storage and backups belong to one deployment alone under OD-28 A, or to one organisation alone in a multi-tenant deployment under OD-28 B or C, so that they can be destroyed without touching any other deployment or organisation (S35-NFR-009). *Acceptance (T-S35-BEN-016, deterministic):* Configuration scan: TLS 1.0 and 1.1 connections are rejected and production mode has HSTS; the CI secret scan fails when a fake key is added; a database column scan finds no plain-text API key; after a rotation drill the old key no longer works; the key inventory lists, per hosted deployment (A) or per organisation (B, C), the keys of its database, object storage and backups, and no key appears for two deployments or two organisations.

<!-- statement: ben.worker_isolation -->
**S35-BEN-017 MUST** — Restates CAP-07 and S35-SIM-001 to S35-SIM-003: every licensed simulation job has a licence reservation, fencing and preserved raw output; a simulator worker failure fails over without consuming licence usage twice. *Acceptance (T-S35-BEN-017, deterministic):* Fake simulator worker test: after a failure the job moves to another simulator worker, fencing rejects writes from the old one, and licence usage is consumed once.

<!-- statement: ben.integrations -->
**S35-BEN-018 MUST** — CSV, Parquet and research data packages (format per OD-26) can be exported. Webhooks follow appendix V §V9.13: every event is signed with HMAC-SHA256 over its timestamp and body; each endpoint has its own secret, which an ADMIN can rotate, the old and the new secret both being valid for 24 hours and both signatures being sent during that time; every event carries an `event_id` and a per-endpoint sequence number so that the receiver can drop duplicates and detect order; a failed delivery is retried 5 times with exponential back-off of 1, 2, 4, 8 and 16 minutes [PROPOSED VALUE] and is then marked failed; every delivery attempt is recorded and shown to ADMIN, who can resend a failed event with the same `event_id`. Webhooks carry no research content, only the event type, identifiers and a link. *Acceptance (T-S35-BEN-018, deterministic):* Exported files can be read back by standard tools with fields and data intact; webhook signatures verify, and a tampered event or one older than 5 minutes is rejected; during a rotation both signatures verify and after 24 hours only the new one is sent; a receiver test drops a repeated `event_id`; a failing endpoint gets exactly 5 retries at the stated intervals and the event is then marked failed; a resend carries the same `event_id`; the delivery log shows every attempt; a scan of event content finds no research data field.

<!-- statement: ben.signing_key_custody -->
**S35-BEN-019 MUST** — The signing method is the Owner decision OD-31: A a hardware key or WebAuthn (needs JavaScript, which is a CSP relaxation requiring OD-24 and an S35-GOV-009 review, plus an ADR defining how it maps to the existing Ed25519 signature verification); B a detached signature (the web page produces the content to sign, and the holder signs it on their own computer with an enrolled Ed25519 key and pastes it back, with no JavaScript). The server holding a private key or signing on someone's behalf (an HSM included) is not an option, because appendix E §4 states that automation never signs for the Owner. Before the decision the product only shows command-line signing steps and signs nothing in the browser; today such a command exists only for Causal Warrant Gate reviews (`lab-brain review resolve`), and a command-line tool for the other ReviewItem types is part of implementing OD-31. Under any option: the private key never leaves its holder; the signed content is canonical JSON containing the ReviewItem identifier and content hash, the option chosen, the signer's key identifier and scope, a single-use nonce issued by the server, and the issue and expiry times (expiry at most 15 minutes); one signature covers exactly one ReviewItem; verification reuses the enrolled keys and the existing signature verdict path (`signature_verdict`). If OD-31 chooses B, the product also provides the signing helper of appendix V §V9.14, a proposed offline command `lab-brain sign`: it reads the content to sign from a file or standard input, shows the ReviewItem, the option, the consequence and the short code that the page also shows, asks the holder to confirm, signs exactly one item with the holder's own enrolled key file, checks the format and prints the signature block; it needs no network and stores no key. The helper is distributed as a signed package with a published SHA-256 for Windows 10 and 11 (x64), macOS 13 or later (Apple silicon and Intel) and Ubuntu 22.04 and 24.04 LTS (x64) [PROPOSED VALUE]; installation and the first signature follow the guide of appendix V §V9.14, which ends with a practice signature over a practice statement whose domain separation (`lab-brain/practice/v1`) makes it count as nothing. A pasted signature is checked as soon as it is submitted; if it fails, the form is shown again with the input kept and a specific error (format, item or content hash mismatch, expired or used nonce, key not enrolled or revoked), and a format error does not use up the nonce. If S35-QAB-004 measures the W5 time or first-paste targets as missed, OD-31 is put to the Owner again with the measurements; the signing method never changes by itself. *Acceptance (T-S35-BEN-019, deterministic):* Deterministic tests: replaying a signature (same nonce) is rejected; a signature after expiry is rejected; an old signature is rejected after the ReviewItem content changes; a signature by an unenrolled or revoked key is rejected; signed content covering two ReviewItems is rejected; static and route scans find no server code path that stores a private key or produces an Owner signature; while OD-31 is undecided the inbox has no browser signing form. If B is chosen: the helper refuses content covering two items or past its expiry, prints a signature that the server accepts, and opens no network connection (tested with networking disabled); a pasted signature with a wrong format, a mismatched hash, an expired or used nonce or an unenrolled key each shows its own error with the input kept; after a format error the same nonce still works; the package's SHA-256 matches the published value on each listed operating system, where a person who did not write the guide installs the helper and completes the practice signature, recording time and errors; a practice signature is refused by every verification path for every ReviewItem.

<!-- statement: ben.upload_safety -->
**S35-BEN-020 MUST** — Data-import uploads follow appendix V §V9.15: every format has a size limit, and an archive expands to at most 10 times its size and at most 500 MB [PROPOSED VALUE]; the type is determined from the file content and a mismatch with the extension is rejected; parsing runs in a separate process with no network, a read-only file system and memory and CPU-time limits, with a parse timeout of 120 seconds per file; Office files with macros, XML external entities and DTDs, compression bombs and path traversal are rejected; embedded JavaScript and attachments in a PDF are never executed; a configurable malware scan runs before parsing, and when the scan is unavailable the file is rejected and the event recorded, with no setting that releases an unscanned file. The original file is still stored first (SAI 3.3 UX-004); a rejected file is marked rejected and never parsed. *Acceptance (T-S35-BEN-020, deterministic):* Deterministic tests upload each item of a fixed malicious sample set (compression bomb, XML entity expansion, XLSX with a macro, PDF with JavaScript, disguised extension, file over the limit, the EICAR test file): all are rejected with the corresponding error; no parsing process exceeds its resource limits; parsing processes record no network connection; every normal sample passes; a timed-out sample is terminated after 120 seconds and can be retried from the failed stage.

### 3.29 Non-functional requirements and operations (NFR)

Availability, data volume, observability, alerting and incident handling, backup including site loss, air-gapped and self-hosted deployment, upgrades, retention and organisation exit. Details in [Appendix V](sai35/product-experience-engineering.md) §V10.

<!-- statement: nfr.availability_slo -->
**S35-NFR-001 MUST** — Deployments hosted by us (OD-28 A hosted, or B) are operated to a monthly availability objective of at least 99.5% [PROPOSED VALUE]; until OD-25 is decided it is an internal objective, not an external commitment, and no contract, page or report presents it as one. The SLI follows §V10.1: a synthetic check once a minute from outside the application host (readiness check, sign-in page, one API read), successful checks divided by all checks over a rolling 30-day window; planned maintenance announced 48 hours ahead, at most 4 hours a month, is excluded. Error-budget policy (§V10.1): the budget is the 0.5% of the rolling 30-day window that may fail, about 3.6 hours; once it is spent, only fixes for reliability, security or data integrity are released to hosted deployments until the 30-day SLI is at least 99.5% again, and the freeze, its start and end and every release made during it are recorded. Customer self-hosted deployments are operated by the customer, and the product provides the same synthetic checks, dashboard and operations manual. *Acceptance (T-S35-NFR-001, review):* Review: the operations lead and the Owner review monthly. It passes only if all hold: (1) the raw synthetic-check results are archived and the SLI can be recomputed; (2) the 30-day SLI is at least 99.5%; (3) every planned maintenance has an announcement record; (4) every miss has a post-incident review under S35-NFR-004; (5) whenever the error budget was spent, a freeze record exists and every release during the freeze is a reliability, security or data-integrity fix; (6) while OD-25 is open, no contract, product page or report presents the objective as an external commitment.

<!-- statement: nfr.data_volume -->
**S35-NFR-002 MUST** — With one organisation holding 10 million measurements, 100,000 claims, 1,000 research campaigns and 200 accounts, S35-FEN-009 and S35-FEN-010 still hold. A sustained mixed load also holds at that data volume [PROPOSED VALUE]: for 30 minutes, 50 concurrent users, of whom 10 import data and 10 create or advance research campaigns while the others read, keep the server p95 below 300 ms for reads and below 1 s for synchronous writes (the asynchronous work of S35-NFR-011 excluded), an error rate below 0.1 %, and the queue wait within S35-NFR-011. These figures are design assumptions, corrected before L4 from the records of S35-PRD-004. *Acceptance (T-S35-NFR-002, deterministic):* Load tests run the measurements of S35-FEN-009 and S35-FEN-010 at the generated data volume and all pass; the 30-minute mixed-load run records each minute the p95 of every read and write route, the error rate and the queue wait, and passes only if every value stays within its limit for the whole run; the report includes the data generation script, the load script and the hardware specification.

<!-- statement: nfr.observability -->
**S35-NFR-003 MUST** — The tracing contract of SAI 3.3 OPS-003 is extended to screens and the API: a trace runs from the screen request through the API and the job to the tool; every route has request count, error rate and latency (RED) metrics; health checks are split into liveness and readiness endpoints (extending the existing /healthz). *Acceptance (T-S35-NFR-003, deterministic):* One W3 request produces one continuous trace with screen, API, job and tool spans; RED metrics of every route can be queried; with the database disconnected the readiness check fails while the liveness check still succeeds.

<!-- statement: nfr.alerting_incidents -->
**S35-NFR-004 MUST** — Incidents are handled with the four severities of §V10.4: S1 is a data-integrity or security incident or a full outage, paging the on-call engineer immediately with acknowledgement within 15 minutes; S2 is a main task unavailable, paging the on-call engineer immediately with acknowledgement within 1 hour; S3 and S4 are lighter. S1 and S2 receive a blameless post-incident review within 5 working days, with a timeline, root cause, improvement items and owners. Hosted deployments have an on-call rota. *Acceptance (T-S35-NFR-004, review):* Review: the operations lead and the Owner review quarterly. It passes only if all hold: (1) the alert rules and the severity table exist; (2) at least one drill per quarter is recorded; (3) every S1 and S2 incident has a post-incident review within the deadline; (4) improvement items have a tracked status.

<!-- statement: nfr.backup_restore -->
**S35-NFR-005 MUST** — Backups have an RPO of at most 1 hour and an RTO of at most 4 hours (single host or service failure); an encrypted copy of the backups is also kept in a different geographic region; when a whole site is lost, service is restored at another site from the off-site backups with an RPO of at most 1 hour and an RTO of at most 24 hours [PROPOSED VALUE]; a restore drill runs every quarter and a site-loss drill every year; the restored evidence bundle can be replay-verified in the new environment (S35-BEN-012). Self-hosted customers set up off-site backups by following the operations manual. After every restore, the authority state is reconciled from the external checkpoint log before any action that needs Owner or governance authority (S35-SEC-020). *Acceptance (T-S35-NFR-005, deterministic):* The restore drill script restores from backup into a new environment while timed (at most 4 hours), and the latest restorable point is within 1 hour of the incident time; the annual site-loss drill restores at another site from the off-site backups alone while timed (at most 24 hours); after both drills the evidence bundle replays with the same result; the off-site backup region differs from the main site (configuration check). In the restore drill, a suspension recorded 10 minutes before the incident time is still in effect after the restore, and no key that the checkpoint log shows SUSPENDED, ROTATED or REVOKED is accepted.

<!-- statement: nfr.offline_deployment -->
**S35-NFR-006 MUST** — Per OD-28, a customer self-hosted deployment can run on a closed network: no outbound connection other than the egress allow list (the existing egress policy); external language models are reached only through the project egress policy; local models can complete W1 to W7. Hosted deployments are not required to meet this. *Acceptance (T-S35-NFR-006, deterministic):* In an environment that blocks every outbound connection except the allow list, the W1 to W7 e2e tests complete with a local model; the network log shows no connection attempt outside the list.

<!-- statement: nfr.upgrade -->
**S35-NFR-007 MUST** — Upgrades use compatible migrations (S35-BEN-015); planned maintenance never interrupts running simulation jobs; old evidence can be replayed after an upgrade. *Acceptance (T-S35-NFR-007, deterministic):* Upgrade drill: the service is upgraded in a rolling fashion while a simulator worker runs a fake long job, which continues and completes; after the upgrade, replaying an evidence bundle from before the upgrade gives the same result.

<!-- statement: nfr.retention -->
**S35-NFR-008 MUST** — Retention per data class follows the table of appendix V §V10.8 (research evidence, original files, reports, application logs, traces, security audit records, backups, session and token records, notifications, wizard drafts). Expired data is handled by a scheduled job; research evidence is never deleted for retention while the organisation exists. *Acceptance (T-S35-NFR-008, deterministic):* Running the retention schedule with a fake clock: every data class is handled after expiry and kept before it; research evidence is not deleted by the schedule; handling actions are written to the security audit record.

<!-- statement: nfr.org_exit -->
**S35-NFR-009 MUST** — Organisation exit from a hosted deployment follows appendix V §V10.9. Whether exit may destroy the organisation's data, and with it its evidence and negative results, is Owner decision OD-42, because it may relax S35-EVI-001 and S35-GOV-008 (S35-ISSUE-38); this candidate makes no relaxation verdict of its own. Before the decision, exit offers only this: the Owner requests it (re-authenticated and signed), a full export is downloadable for 30 days, and all of the organisation's accounts and tokens are deactivated; no data key is destroyed and nothing is deleted. If OD-42 allows destruction, the data keys of that deployment (OD-28 A) or of that organisation (OD-28 B or C) are destroyed so that its data and backups become unreadable, backups disappear within the 35-day rotation, and a deletion certificate record remains. Withdrawal of a single record (for example personal data) is S35-ISSUE-32 and is not offered before that decision. *Acceptance (T-S35-NFR-009, deterministic):* Drill while OD-42 is OPEN: the export package replays completely, the organisation's accounts and tokens stop working, and a route scan finds no endpoint that destroys a data key or deletes evidence. If OD-42 allows destruction: a drill on one hosted deployment under OD-28 A and, when B or C is offered, a drill in a multi-tenant deployment each show that after the key is destroyed neither a direct database read nor a restored backup can decrypt that deployment's or organisation's data, that the deletion certificate record exists, and that no other deployment's or organisation's data is affected.

<!-- statement: nfr.self_hosting -->
**S35-NFR-010 MUST** — Self-hosted deployment follows appendix V §V10.10: a supported platform matrix (Docker Compose and Kubernetes on Linux x86_64; PostgreSQL 17 with pgvector, as in the existing compose file and CI) [PROPOSED VALUE]; minimum and recommended hardware specifications, including the GPU or memory needed to complete W1 to W7 with a local model; installation and upgrade tooling (offline installation bundle, configuration check, database migration, version report before and after an upgrade); a new installation in at most 10 steps and within 60 minutes; upgrade notes with every release and direct upgrades from the previous two releases. The support model follows OD-38. *Acceptance (T-S35-NFR-010, deterministic):* Drill: on each platform of the matrix, a clean host of the minimum specification is installed by following the manual in at most 10 steps and 60 minutes, the readiness check passes after installation and the W1 e2e test completes with a local model; one upgrade drill from each of the previous two releases passes the readiness check afterwards with the same evidence-bundle replay result; the offline installation bundle completes an installation with no external network.

<!-- statement: nfr.background_work_performance -->
**S35-NFR-011 MUST** — Background work meets the targets of appendix V §V10.11 [PROPOSED VALUE] at the data volume of S35-NFR-002 under the measurement conditions of appendix V §V8.8: a 10 MB CSV import, from upload to dataset ready, p95 at most 60 seconds; a 100 MB CSV import with its parse stage within the 120-second limit of S35-BEN-020, from upload to dataset ready, p95 at most 10 minutes; a bilingual report with its evidence bundle for a campaign with 10,000 evidence items, p95 at most 5 minutes; a 1 GB evidence-bundle export, p95 at most 15 minutes; a queued job started by a worker, p95 within 30 seconds; the progress page showing a new step within 15 seconds of the event. Search latency stays governed by S35-FEN-010 and is not loosened here. *Acceptance (T-S35-NFR-011, deterministic):* A benchmark with fixed seeds at the S35-NFR-002 data volume runs each task at least 20 times on a test host of the production specification and records host, database and software versions; it passes only if every p95 meets its target and no run exceeds the parse timeout of S35-BEN-020; the report gives the full distribution of each task.

### 3.30 Quality assurance (QAB)

Traceability, CI, screen scoring, user research and security review. Details in [Appendix V](sai35/product-experience-engineering.md) §V11.

<!-- statement: qab.traceability -->
**S35-QAB-001 MUST** — Before every L-stage exit, every requirement of that stage can be traced to a component, test, gate and evidence (appendices K and L); nothing is marked complete without evidence. *Acceptance (T-S35-QAB-001, review):* Review: an independent lead reviewer reviews before every L-GATE. It passes only if all hold: (1) every requirement of the stage has a row in traceability.md; (2) every requirement marked complete or partial has an obtainable evidence path; (3) a check of 10 requirements shows that the evidence supports the status; (4) the checker passes.

<!-- statement: qab.ci_gates -->
**S35-QAB-002 MUST** — From L4, CI must pass: types, lint, unit, contract, e2e, migrations, secret and dependency security scans, and accessibility. CI for L1 to L3 keeps the existing SAI 3.3 requirements and gains nothing from this appendix. *Acceptance (T-S35-QAB-002, deterministic):* The CI configuration includes every class above as a required check; removing any class makes the branch protection check fail.

<!-- statement: qab.heuristic_review -->
**S35-QAB-003 MUST** — Before every screen goes live, a reviewer who took no part in its implementation performs a heuristic evaluation and cognitive walkthrough using the scoring sheet of §V11; every screen scores at least 90 out of 100. *Acceptance (T-S35-QAB-003, review):* Review: the scoring sheet covers Nielsen's ten heuristics, the five states, dangerous operations, value display, bilingual support and accessibility; the reviewer writes a score and reason for every item; it passes only if every screen totals at least 90 with no severe problem; a failing screen is re-evaluated after it is fixed.

<!-- statement: qab.user_research -->
**S35-QAB-004 MUST** — At least 5 real users per main role perform task tests: task success rate on W1 to W7 at least 90%; mean SUS target 80 (the commonly cited average is about 68; 80 is a design target, not a measured result); severe problems are fixed before going live. The study also measures the time to first value of S35-PRD-003 and the time of W5 per item including signing, against the design target of appendix V §V2.2 (median at most 3 minutes per item from opening the item to an accepted signature, always within the 15-minute expiry of S35-BEN-019); the W5 target never permits signing several items at once. *Acceptance (T-S35-QAB-004, empirical):* The study protocol is registered in advance; at least 5 people per role; success rate at least 90%; mean SUS with its confidence interval is reported as measured; every item of the severe-problem list has a fix record; the time to first value and the W5 time including signing are reported as measured with medians and maxima, and so is the share of pasted signatures accepted on the first attempt. When a target is missed it is reported as measured and the target is not changed, and it is never met by batching or by skipping a signature.

<!-- statement: qab.asvs -->
**S35-QAB-005 MUST** — Before the L4 exit an OWASP ASVS 4.0 Level 2 mapping is completed, stating for every item met, not applicable (with reason) or not met (with plan); an external penetration test or an equivalent independent security review is carried out, its cost approved by the Owner. *Acceptance (T-S35-QAB-005, review):* Review: a security reviewer who took no part in the implementation reviews. It passes only if all hold: (1) the mapping covers every Level 2 item; (2) every "met" has test or configuration evidence; (3) no high-risk item is left untreated; (4) the independent review report exists and its high-risk findings are all fixed.

## 4. What would falsify "Discovery helps"

For an evaluated scope, the claim "LIB with Discovery (C) discovers better than the existing LIB
workflow (B)" is falsified if, under the frozen protocol, any of the following holds:

1. C does not exceed B on the primary metric by the pre-registered minimum effect, with the interval
   excluding zero after multiplicity correction;
2. C's weighted false-discovery score is worse than B's beyond the non-inferiority margin;
3. C's diversity advantage disappears when counted as certified diversity (S35-MECH-001) instead of hypotheses;
4. C stops correctly in no-mechanism worlds less often than B;
5. C's advantage disappears at the frozen realized-cost checkpoints, holds only under a secondary matching, or depends on a tool, data or
   information-exposure mismatch (the comparison is then COST_UNMATCHED or INVALID);
6. C's independent reproducibility re-runs exceed the pre-registered invalid or disagreement rate.

If the single frontier LLM arm (A) matches C within the minimum effect, the added complexity of LIB
is not justified for discovery on that scope, even if C beats B. Negative and null results are
recorded and reported to the Owner; they are never repaired by re-tuning on the same sealed cases.

## 5. Activation boundary

SAI 3.5 stays CANDIDATE — NOT ACTIVE (S35-GOV-005). It may become the primary active master
specification only after an Independent Chief Auditor review and explicit Owner approval (OD-16),
by the steps and the checker and registry changes listed in the
[activation proposal](sai35/activation-proposal.md). Until then no runtime code, test, report or
status may cite an S35 requirement as an active obligation or as satisfied.
