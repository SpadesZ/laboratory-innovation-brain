# ADR-0018: Domain extension contract

Version: proposed with SAI `3.5.0-master-candidate.10`. Status: **Proposed**; the naming decision (option A) and the architectural direction were approved by the Owner on 2026-12-12; the rest awaits the independent L1 A/B review. NOT ACTIVE.
Authority: normative once SAI 3.5 is activated (it refines S35-DOM-001 to S35-DOM-010); until then a proposal.

- Number: the draft was first called ADR-0016, but the specification line at `a603576` already has `docs/adr/ADR-0016-sai35-discovery-candidate.md` and `ADR-0017-sai35-master-specification-scope.md`, so it is **ADR-0018**; repository path `docs/adr/ADR-0018-domain-extension-contract.md`.
- Statements: S35-DOM-001 to S35-DOM-010 (SAI 3.5 §3.23) and S35-COM-002 (L stages).
- Revisions: the first independent review (LIB-R1) made no deduction against this ADR; only the title, the number, this header and §10 changed. After the second review (LIB-R2, 77/100) the `vertical.py` line numbers and the boundary-test path of §2 were corrected against G7 `afd5bab`, the L table of §9 was aligned with roadmap §5 (OD-32) and the terms were unified. Candidate.8 publishes this ADR in English (S35-ISSUE-28 resolved, LIB-FINAL F-6); the content is unchanged. Every review finding is mapped in the SAI 3.5 change register §11.3.
- Language: the normative text is English (SAI 3.5 §0.5). A zh-TW companion may exist outside the repository; it is informative and has no normative force. Terms follow the glossary of SAI 3.5 Appendix F §3.

Code baseline: G7 (line g0-boundary7) `afd5bab`.

- Owner decision item 6 (LIB naming, option A) was approved on 2026-12-12: `device_structure` is kept as a compatibility name; a new domain declares its own semantic mapping.
- Writes to LIB stay blocked until the previous agent's hand-over is verified and branch permissions are actually obtained. Work happens only on isolated branches or worktrees; no merge into main, no destructive branch change and no production deployment. An Owner instruction by itself grants no GitHub permission.
- The rest of this ADR is frozen only after the independent L1 A/B review.

## 1 Decision

The LIB core is a domain-agnostic research engine. New domains are installed through the existing mechanisms; no new plug-in framework is built.

## 2 Existing mechanisms reused (not replaced)

- `domains/base.py:198-262` `DomainRegistries` and the `DomainPack` protocol (11 `register_*` methods)
- `domains/registry.py:47-101` `DomainPackRegistry.install`
- `research/vertical.py:40,75-116,153`: `:40` the entry-point group `ENTRY_POINT_GROUP = "lab_brain.domain_verticals"`, `:75-116` `ProductVertical`, `:153` `load_vertical_factory` (checked on 2026-12-13 with `git show afd5bab:src/lab_brain/research/vertical.py | grep -n`)
- permission policies, state-transition policies, the capability registry and the SAI contract
- the boundary test `tests/unit/test_extension_boundary.py` (the actual path at G7 `afd5bab`) and ruff TID251

## 3 Step 1: minimal generic extension points (frozen after the independent A/B review)

1. `ProductVertical` gains fields without photonic defaults: `structure_context_key`, `structure_note`, `unit_vocabulary` (versioned), `evaluation_fields` and `workspace_tool_labels`. The photonic vertical fills in the present values explicitly (`device_structure`, the present STRUCTURE_NOTE, the `_QUANTITY` unit set v1, the fields of `evaluation/packages.py:106-147` and the Lumerical labels), so photonic prompts stay byte-identical.
2. Hard-coded points are removed: `cognition/debate.py:1057`, `research/structure.py:62-64`, `ingestion/segmentation.py:106-110`, `evaluation/packages.py:106-147` and `interfaces/web/workspace_pages.py:599,631` read the vertical's fields instead. Without an installed domain pack the generic path recognises no unit and says so explicitly; it never silently uses the photonic values.
3. `device_structure` stays the compatibility contract name (the photonic key) and is not renamed (approved). A new domain declares its semantic mapping in its own vertical: its own `structure_context_key`, unit vocabulary and the way its evaluation fields map to the generic concepts; it never borrows or rewrites the photonic key.
4. Installation check: every domain declares the policies and capabilities it needs; when one is missing, `DomainPackRegistry.install` returns BLOCKED or UNSUPPORTED and never skips silently.
5. `ActionType` stays a closed enumeration with its SQL CHECK (007c, 011s, 011w) and is not changed; the reference domain uses only existing types (ANALYTICAL_RULE_CHECK, NUMERICAL_SURROGATE, HISTORICAL_CASE_COMPARISON, MEASUREMENT), so no new migration is needed.
6. The boundary test adds the packages it misses today: research, interfaces, llm_runtime, evaluation, spec and discovery*.
7. Freeze: a list of frozen paths (core, generic logic, migrations) is kept, and CI checks that Step 2 changes none of them.

## 4 Step 2: reference domain `first_order_kinetics`

- An independently installable package, registered through the `lab_brain.domain_verticals` entry point, running through the ordinary ResearchService product path (not a test shortcut).
- It changes no frozen generic logic and no migration.
- Eight kinds of situation: identifiable mechanism, competing mechanisms, insufficient evidence, contradictory evidence, unknown or out-of-catalogue mechanism, tool unavailable, incompatible units, and cross-domain contamination.
- Coexistence: photonics and kinetics installed together do not contaminate each other; policies and validators are versioned and results are reproducible.
- Synthetic data proves only the architecture and is not scientific validation; no chemical scientific claim is made from synthetic fixtures.
- No alternative plug-in framework is built. A second domain is registered only after the minimal generic contract is frozen.

## 5 Regression and replay

- Photonics: every applicable test passes, with a list of the tests and an explanation of the count (a fixed count of 3,735 is not required).
- Deterministic, normalised artefacts: byte-identical replay.
- Stochastic artefacts: exact replay of the historical records, and the variance of reruns is measured.

## 6 Outside this ADR

- Discovery v1.6 stays in the L-R research line (Owner decision rule B).
- `measurement_provenance.py`: the check found that it was not deleted by Discovery but added after the G0 fork by 5f594c8 (the merge base 58c68be has no such file, and Discovery 1910c33 has no deletion). The Owner accepted this correction, which still goes through ordinary integration verification. If the lines are integrated later, Discovery must carry this file.
- Acceptance with real models stays in L2 and is not moved into L1.

## 7 L1 acceptance (the six review items)

1. Independent verification of the boundary guard (including the added packages).
2. The reference domain runs through the ordinary path in at least eight different kinds of situation.
3. Registering a second domain changes no frozen generic logic (shown by CI).
4. Every applicable photonic regression test passes.
5. Cross-domain isolation and policy-version tests pass.
6. The G0 safety invariants and scientific criteria are kept.

## 8 Permission changes and browser tests

- 2a536e9 (a permission change) needs its own permission-change review and Owner authorisation and is not applied automatically; a CI pass is not an authorisation.
- Required browser tests: when the environment lacks Chromium the test is recorded as BLOCKED; it is never skipped or replaced by a weaker test. It is run on an authorised CI that has Chromium.
- Nothing is written as "verified" without an actual LIB CI result.

## 9 LIB sequence

| Stage | Content |
| --- | --- |
| L0 | controlled integration and branch disposition (starts only after write access and hand-over verification) |
| L1 | G0 engineering completion and the minimal generic extension points (Step 1 and Step 2 of this ADR) |
| L2 | scientific validation with real models and independent controls (scientific metrics in SAI 3.5 Appendix U, `docs/spec/sai35/scientific-metrics.md`) |
| L3 | real domain tools and simulation; under the default of OD-32 (option A) P35-2 is also in L3, so that the prerequisite of P35-4 in L4 holds |
| L4 | sellable researcher workspace |
| L5 | laboratory pilot |
| L-R | Discovery research line (P35-3, P35-5 and the G-D parts of P35-7 and P35-8; separate from L0 to L5, see roadmap §5) |

Each stage ends at an Owner gate.

## 10 Relation to Appendix V

- The L4 domain-management screen of Appendix V (S35-UXP-022) only **shows** the installed domains, their versions and the installation-check results (S35-DOM-004, S35-DOM-005); installation and removal go only through the release process (Appendix G §2), and the screen offers no action that uploads or runs code.
- Step 1 and Step 2 of this ADR are L1 work; Appendix V adds no work to L1 (Appendix V §V0.4), so it does not affect the scope of this ADR or the L1-GATE.
