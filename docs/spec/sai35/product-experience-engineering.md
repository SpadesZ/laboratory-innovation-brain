# SAI 3.5 Appendix V: Product positioning, user experience, front-end and back-end engineering

Version: `3.5.0-master-candidate.11` (FINAL_ACTIVATION_CANDIDATE). Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`. G0 not passed.
Authority: normative (once activated). This appendix details the 99 statements of SAI 3.5 §3.25 to §3.30 (S35-PRD, S35-UXP, S35-FEN, S35-BEN, S35-NFR, S35-QAB); the statements themselves are written in the amendment §3 and the registry, and this appendix holds only the detail tables they cite (positioning card, role mapping, screen cards, dangerous-operation table, numeric display rules, CSP, retention table and so on).

- Language: English is the normative text (SAI 3.5 §0.5). Candidate.7 wrote this appendix in zh-TW as a recorded language exception; candidate.8 translated it into English (S35-ISSUE-28, RESOLVED). The zh-TW version is an informative companion outside the bound content; where the two differ, this English text governs, and a difference is recorded as a specification issue under §V0.1. Terms follow the official names of Appendix F §3 (for example Owner gate, competing explanation, discriminating experiment, simulator worker, research envelope, signed review).
- Revisions: rewritten after independent review round 1 (LIB-R1, 2026-12-13, 60/100); revised after round 2 (LIB-R2, 77/100): signing and key custody (§V9.14), quarantine as proposal plus Owner decision (§V5), stop and cancel split into D1a and D1b, acceptance for the JavaScript and no-JavaScript variants (§V8.1), 11 more screen cards (§V4.19 to §V4.29), sellability conditions (§V1.5), claimable sentences per L stage (§V1.8), upload safety (§V9.15), concurrency control (§V9.1), RUM and static assets (§V8.10, §V8.11), site disaster recovery (§V10.5), self-hosted deployments (§V10.10).
- Revisions after round 3 (LIB-R3, 87.5/100): opening, archiving and memberships only by ADMIN, the undefined "project manager" removed (§V2.1, §V5 D10, D12, D13a; OD-40, S35-ISSUE-36); no-permission states name the grantor per permission kind (§V4.0); CSP split into CSP-T0 and CSP-T1 (§V8.2); signing helper and the W5 time target including signing (§V9.14, §V2.2); screen-reader walkthroughs, help and problem reports (§V7.3, §V7.6, §V4.30); time to first value (§V1.5); the two inline styles and scan acceptance (§V3.1, §V8.11); every cookie (§V8.3); MFA evidence for OIDC sign-in (§V9.5); webhook rotation, redelivery and deduplication (§V9.13); error budget (§V10.1); background job performance (§V10.11); D11 shares only claims meeting S35-CWG-002 (§V5).
- Revisions after round 4 (LIB-R4, 92.5/100) and the Chief Auditor review of 2026-12-13, as candidate.7: the Owner key lifecycle (§V9.16, §V4.22); signing helper installation and first-signature guide (§V9.14); phone browsers (§V8.6); inbox loading and signing errors separated (§V4.11); re-authentication for member removal (§V5 D12); Lighthouse scores and transfer budgets (§V8.8); release cycle and API retention (§V9.1, §V9.11); token expiry notices (§V9.4); sustained write load (§V10.2); which keys deployment A destroys (§V9.12); destruction at exit as Owner decision OD-42 (§V10.9); scripted design-system checks (§V7.5); pricing assumptions (§V1.5).
- Revisions in candidate.8 (after the final audit LIB-FINAL, 90.0/100, and the Chief Auditor targeted-repair instructions of 2026-12-14): English normative text (S35-ISSUE-28); the threshold authority model replacing single-credential recovery (§V9.16, §V4.22; S35-SEC-009 to S35-SEC-024, OD-41 restated, OD-43, OD-44, S35-ISSUE-40); the SUSPECT-record investigation card and integrity labels (§V4.31, §V4.0, §V4.11 to §V4.13; S35-UXP-042); the reconstruction banner (§V4.1); authority reconciliation after restore (§V10.5); the lab INP method and TBT budget (§V8.8); availability as an internal objective until OD-25 (§V1.5, §V10.1). The finding-by-finding mapping is in the change register §11.3.

## V0 How to read this appendix

### V0.1 Authority and conflicts

1. The formal requirements are the statements of SAI 3.5 §3 (§0.3 item 3). The tables and screen cards of this appendix are acceptance detail for those statements; a disagreement between this appendix and §3 is a specification issue.
2. When this appendix conflicts with Appendix F, Appendix E or any inherited text (SAI 3.3, SAI 3.4), **neither side wins**: the conflict is recorded in `open-spec-issues.md` and the affected slice stops (SAI 3.5 §0.3 item 2, SAI 3.3 AGT-015) until the Owner rules.
3. This appendix **relaxes no** existing SAI 3.3, 3.4 or 3.5 requirement. Every possible relaxation is written as an Owner decision or a specification issue: OD-24 (front-end architecture and CSP), OD-28 (deployment and tenancy), OD-30 (read-only project authorisation), OD-31 (signing method), OD-33 (creator cancellation), OD-34 to OD-38 (sellability conditions), OD-39 (SAML and SCIM), OD-40 (whether a project OWNER membership may manage members or archive the project), OD-42 (whether organisation exit may destroy data), S35-ISSUE-30 to 32, S35-ISSUE-34 to 36, S35-ISSUE-38. The governance threshold (OD-43), suspension credentials (OD-41) and the external checkpoint log (OD-44) are not relaxations, but until they are decided no authority transition exists, so a lost Owner key can only lead to controlled reconstruction (§V9.16).
4. Every statement is `proposed` with `tests: []`; this appendix activates nothing.

### V0.2 Current baseline

- Statements about the current state follow the G7 code baseline `afd5bab` (`claude/lib-implementation-agent-47evs0-g0-boundary7`), re-read on 2026-12-13 with `git show afd5bab:<path>` (commands and results in §V3.1).
- The round-1 draft and its review used the HO-line working directory `6915bcc`. Comparison: every current-state fact this appendix cites (CSP, cookies, session times, navigation, locales, no script, no `/api`) is the same in `6915bcc` and `afd5bab`; the differences are that G7 adds `bilingual_parity.py` and that `pages.py` line numbers differ. All line numbers below are G7's.
- "Today" describes code only; it is a gap, not something done.

### V0.3 Honesty rules

- Every market, customer, user and price statement is marked [ASSUMPTION] until the interview records of S35-PRD-004 or the pilot evidence of S35-PRD-005 support it (S35-COM-001).
- This specification **does not claim** that any interview, pilot or user study has taken place.
- Target numbers (clicks, Core Web Vitals, availability objective, onboarding time, time to first value, W5 time including signing, background job times, SUS) are design targets, not measurements; numbers this appendix proposes are marked [PROPOSED VALUE], and numbers from external literature name their source (for example the SUS benchmark of §V11.4).

### V0.4 Statement index (99 statements, numbered from 001)

| AREA | §3 subsection | Statements | Distribution over L stages |
|---|---|---|---|
| `PRD` | §3.25 Product positioning and commercial conditions | S35-PRD-001 to 008 (8) | L0 1, L1-L3 1, L4 4, L5 1, L0-L5 1 |
| `UXP` | §3.26 User experience, screens and flows | S35-UXP-001 to 042 (42) | L1 2, L3 1, L4 39 |
| `FEN` | §3.27 Front-end engineering | S35-FEN-001 to 013 (13) | L4 13 |
| `BEN` | §3.28 Back-end engineering and API | S35-BEN-001 to 020 (20) | L3 1, L4 19 |
| `NFR` | §3.29 Non-functional requirements and operations | S35-NFR-001 to 011 (11) | L4 11 |
| `QAB` | §3.30 Quality thresholds | S35-QAB-001 to 005 (5) | L4 3, L5 1, L0-L5 1 |
| total | | 99 | L0 1, L1 2, L1-L3 1, L3 2, L4 89, L5 2, L0-L5 2 |

Acceptance kinds are only the four of SAI 3.5 §0.4: deterministic 85, empirical 2, review 12, licensed 0. Browser end-to-end tests count as deterministic, and their text says "by Playwright e2e". Every review acceptance lists its checklist (who reviews, what they look at, what passes). Classes: proposed specification 6 (PRD-001, PRD-004, PRD-007, UXP-027, UXP-028, QAB-001), deferred requirement 93 (built at L3 or later). The source of every statement is "proposed by this candidate (answering the Owner request of 2026-12-13)", except S35-UXP-042, added in candidate.8 in answer to LIB-FINAL F-1 and the Chief Auditor instructions of 2026-12-14.

**No work added to L1 (answers review item 7-3).** The L1 the Owner approved is "G0 engineering completion and minimal generic extension points" (S35-COM-002). The full `/api/v1`, OpenAPI, RFC 9457, Idempotency-Key, durable queue, tracing, style refactoring, URL state, progress page and system-status extension that the round-1 draft put at L1 all moved to L4. Only S35-UXP-027 and S35-UXP-028 remain at L1: they only restate rules already enforced by SAI 3.3 UX-002, UX-003 and UX-006, state "no new L1 work", and their new parts (plain-language explanations, three-part text) are at L4. This appendix therefore does not delay L1-GATE and needs no separate Owner decision on the L1 scope.

Full index (each statement's title, detail section, L stage, class and test ID):

| ID | Title | Detail (this appendix) | L | Class | Acceptance |
|---|---|---|---|---|---|
| S35-PRD-001 | Product positioning card, every item an assumption | §V1.1 to V1.3 | L0 | proposed specification | T-S35-PRD-001 (review) |
| S35-PRD-002 | Deployment and tenancy form per OD-28 | §V1.4 | L4 | deferred requirement | T-S35-PRD-002 (review) |
| S35-PRD-003 | Time to first import and time to first value | §V1.5 | L4 | deferred requirement | T-S35-PRD-003 (empirical) |
| S35-PRD-004 | Design-partner and user interview records (L4 start prerequisite) | §V1.6 | L1-L3 | proposed specification | T-S35-PRD-004 (review) |
| S35-PRD-005 | Laboratory pilot of at least 8 weeks | §V1.7 | L5 | deferred requirement | T-S35-PRD-005 (review) |
| S35-PRD-006 | No prices in the interface before the pricing decision | §V1.5 | L4 | deferred requirement | T-S35-PRD-006 (deterministic) |
| S35-PRD-007 | External claims by L stage, mapped to the §2.3 claim ladder | §V1.8 | L0-L5 | proposed specification | T-S35-PRD-007 (review) |
| S35-PRD-008 | Sellability conditions decided by the Owner | §V1.5 | L4 | deferred requirement | T-S35-PRD-008 (review) |
| S35-UXP-001 | Task-based navigation and no-permission handling | §V3.2 | L4 | deferred requirement | T-S35-UXP-001 (deterministic) |
| S35-UXP-002 | Click budget for W1 to W7 (signing excluded) | §V2.2 | L4 | deferred requirement | T-S35-UXP-002 (deterministic) |
| S35-UXP-003 | Global search | §V4.1 | L4 | deferred requirement | T-S35-UXP-003 (deterministic) |
| S35-UXP-004 | List filter state in the URL | §V3.2 | L4 | deferred requirement | T-S35-UXP-004 (deterministic) |
| S35-UXP-005 | Screen cards and five states | §V4 | L4 | deferred requirement | T-S35-UXP-005 (deterministic) |
| S35-UXP-006 | Home page | §V4.2 | L4 | deferred requirement | T-S35-UXP-006 (deterministic) |
| S35-UXP-007 | First-run guide | §V4.3 | L4 | deferred requirement | T-S35-UXP-007 (deterministic) |
| S35-UXP-008 | Project list and project detail | §V4.4 | L4 | deferred requirement | T-S35-UXP-008 (deterministic) |
| S35-UXP-009 | Data import | §V4.5 | L4 | deferred requirement | T-S35-UXP-009 (deterministic) |
| S35-UXP-010 | New research campaign wizard | §V4.6 | L4 | deferred requirement | T-S35-UXP-010 (deterministic) |
| S35-UXP-011 | Research campaign list | §V4.7 | L4 | deferred requirement | T-S35-UXP-011 (deterministic) |
| S35-UXP-012 | Research campaign detail | §V4.8 | L4 | deferred requirement | T-S35-UXP-012 (deterministic) |
| S35-UXP-013 | Claims and evidence | §V4.9 | L4 | deferred requirement | T-S35-UXP-013 (deterministic) |
| S35-UXP-014 | Anomaly register | §V4.10 | L4 | deferred requirement | T-S35-UXP-014 (deterministic) |
| S35-UXP-015 | Authorisation inbox | §V4.11 | L4 | deferred requirement | T-S35-UXP-015 (deterministic) |
| S35-UXP-016 | Batch operations browse and group only; signing one item at a time | §V4.11 | L4 | deferred requirement | T-S35-UXP-016 (deterministic) |
| S35-UXP-017 | Research envelope page | §V4.12 | L4 | deferred requirement | T-S35-UXP-017 (deterministic) |
| S35-UXP-018 | Reports | §V4.13 | L4 | deferred requirement | T-S35-UXP-018 (deterministic) |
| S35-UXP-019 | Notifications | §V4.14 | L4 | deferred requirement | T-S35-UXP-019 (deterministic) |
| S35-UXP-020 | Tools and simulator workers | §V4.15 | L3 | deferred requirement | T-S35-UXP-020 (deterministic) |
| S35-UXP-021 | System status | §V4.16 | L4 | deferred requirement | T-S35-UXP-021 (deterministic) |
| S35-UXP-022 | Domain management | §V4.17 | L4 | deferred requirement | T-S35-UXP-022 (deterministic) |
| S35-UXP-023 | Accounts and administration | §V4.18 | L4 | deferred requirement | T-S35-UXP-023 (deterministic) |
| S35-UXP-024 | Dangerous operations | §V5 | L4 | deferred requirement | T-S35-UXP-024 (deterministic) |
| S35-UXP-025 | Values, units, uncertainty and provenance labels | §V6 | L4 | deferred requirement | T-S35-UXP-025 (deterministic) |
| S35-UXP-026 | Date, time and number formats | §V6.3 | L4 | deferred requirement | T-S35-UXP-026 (deterministic) |
| S35-UXP-027 | Text from MessageCatalog, both languages complete (restated) | §V7.1 | L1 | proposed specification | T-S35-UXP-027 (deterministic) |
| S35-UXP-028 | Error classes and two-level disclosure (restated) | §V7.2 | L1 | proposed specification | T-S35-UXP-028 (deterministic) |
| S35-UXP-029 | Accessibility WCAG 2.2 AA | §V7.3 | L4 | deferred requirement | T-S35-UXP-029 (deterministic) |
| S35-UXP-030 | Responsive layout | §V7.4 | L4 | deferred requirement | T-S35-UXP-030 (deterministic) |
| S35-UXP-031 | Design system | §V7.5 | L4 | deferred requirement | T-S35-UXP-031 (review) |
| S35-UXP-032 | Sign-in, MFA and password reset | §V4.19 to V4.21 | L4 | deferred requirement | T-S35-UXP-032 (deterministic) |
| S35-UXP-033 | Governance key enrolment and revocation | §V4.22 | L4 | deferred requirement | T-S35-UXP-033 (deterministic) |
| S35-UXP-034 | Dataset list and detail | §V4.23 | L4 | deferred requirement | T-S35-UXP-034 (deterministic) |
| S35-UXP-035 | Hypothesis detail | §V4.24 | L4 | deferred requirement | T-S35-UXP-035 (deterministic) |
| S35-UXP-036 | Choose and register the next experiment (W6) | §V4.25 | L4 | deferred requirement | T-S35-UXP-036 (deterministic) |
| S35-UXP-037 | Search results page | §V4.26 | L4 | deferred requirement | T-S35-UXP-037 (deterministic) |
| S35-UXP-038 | Personal settings | §V4.27 | L4 | deferred requirement | T-S35-UXP-038 (deterministic) |
| S35-UXP-039 | Progress page for long-running work | §V4.28 | L4 | deferred requirement | T-S35-UXP-039 (deterministic) |
| S35-UXP-040 | Evidence graph | §V4.29 | L4 | deferred requirement | T-S35-UXP-040 (deterministic) |
| S35-UXP-041 | Help and problem reports | §V4.30 | L4 | deferred requirement | T-S35-UXP-041 (deterministic) |
| S35-UXP-042 | SUSPECT-record investigation screen and SUSPECT labels | §V4.31 | L4 | deferred requirement | T-S35-UXP-042 (deterministic) |
| S35-FEN-001 | Server-rendered HTML with progressive enhancement (per OD-24) | §V8.1 | L4 | deferred requirement | T-S35-FEN-001 (deterministic) |
| S35-FEN-002 | CSP targets CSP-T0 and CSP-T1 | §V8.2 | L4 | deferred requirement | T-S35-FEN-002 (deterministic) |
| S35-FEN-003 | Attributes of every cookie | §V8.3 | L4 | deferred requirement | T-S35-FEN-003 (deterministic) |
| S35-FEN-004 | All output escaped | §V8.4 | L4 | deferred requirement | T-S35-FEN-004 (deterministic) |
| S35-FEN-005 | CSRF, state changes by POST only, safe resubmission | §V8.4 | L4 | deferred requirement | T-S35-FEN-005 (deterministic) |
| S35-FEN-006 | JavaScript uses types generated from OpenAPI | §V8.5 | L4 | deferred requirement | T-S35-FEN-006 (deterministic) |
| S35-FEN-007 | Browser support matrix | §V8.6 | L4 | deferred requirement | T-S35-FEN-007 (deterministic) |
| S35-FEN-008 | Front-end test pyramid | §V8.7 | L4 | deferred requirement | T-S35-FEN-008 (deterministic) |
| S35-FEN-009 | Core Web Vitals budget | §V8.8 | L4 | deferred requirement | T-S35-FEN-009 (deterministic) |
| S35-FEN-010 | Server response and large-data presentation | §V8.8 | L4 | deferred requirement | T-S35-FEN-010 (deterministic) |
| S35-FEN-011 | Progress page for long-running work | §V8.9 | L4 | deferred requirement | T-S35-FEN-011 (deterministic) |
| S35-FEN-012 | Real-user monitoring and front-end error reporting in production | §V8.10 | L4 | deferred requirement | T-S35-FEN-012 (deterministic) |
| S35-FEN-013 | Static asset fingerprinting, caching and integrity | §V8.11 | L4 | deferred requirement | T-S35-FEN-013 (deterministic) |
| S35-FEN-014 | Cross-Origin-Opener-Policy on every HTML response | §V8.2 | L4 | deferred requirement | T-S35-FEN-014 (deterministic) |
| S35-BEN-001 | Versioned JSON API and shared service layer | §V9.1 | L4 | deferred requirement | T-S35-BEN-001 (deterministic) |
| S35-BEN-002 | OpenAPI contract and cursor paging | §V9.1 | L4 | deferred requirement | T-S35-BEN-002 (deterministic) |
| S35-BEN-003 | RFC 9457 error format and two-level disclosure | §V9.2 | L4 | deferred requirement | T-S35-BEN-003 (deterministic) |
| S35-BEN-004 | Idempotency-Key | §V9.3 | L4 | deferred requirement | T-S35-BEN-004 (deterministic) |
| S35-BEN-005 | API tokens with scope, expiry, hash-only storage and revocation | §V9.4 | L4 | deferred requirement | T-S35-BEN-005 (deterministic) |
| S35-BEN-006 | CSRF rules for the API | §V9.4 | L4 | deferred requirement | T-S35-BEN-006 (deterministic) |
| S35-BEN-007 | Rate limiting | §V9.4 | L4 | deferred requirement | T-S35-BEN-007 (deterministic) |
| S35-BEN-008 | Session timeout and revocation | §V9.5 | L4 | deferred requirement | T-S35-BEN-008 (deterministic) |
| S35-BEN-009 | SSO and MFA; account roles remain ADMIN and MEMBER only | §V9.5 | L4 | deferred requirement | T-S35-BEN-009 (deterministic) |
| S35-BEN-010 | Organisation isolation in the data layer (per OD-28) | §V9.6 | L4 | deferred requirement | T-S35-BEN-010 (deterministic) |
| S35-BEN-011 | Durable queue | §V9.7 | L4 | deferred requirement | T-S35-BEN-011 (deterministic) |
| S35-BEN-012 | Append-only evidence and evidence-bundle export | §V9.8 | L4 | deferred requirement | T-S35-BEN-012 (deterministic) |
| S35-BEN-013 | Structured logs | §V9.9 | L4 | deferred requirement | T-S35-BEN-013 (deterministic) |
| S35-BEN-014 | Security audit events | §V9.10 | L4 | deferred requirement | T-S35-BEN-014 (deterministic) |
| S35-BEN-015 | Migration rules | §V9.11 | L4 | deferred requirement | T-S35-BEN-015 (deterministic) |
| S35-BEN-016 | Encryption in transit and at rest; secret management | §V9.12 | L4 | deferred requirement | T-S35-BEN-016 (deterministic) |
| S35-BEN-017 | Licensed simulator worker isolation (restated) | §V9.7 | L3 | deferred requirement | T-S35-BEN-017 (deterministic) |
| S35-BEN-018 | External integrations and webhooks | §V9.13 | L4 | deferred requirement | T-S35-BEN-018 (deterministic) |
| S35-BEN-019 | Signing method and key custody (OD-31) | §V9.14 | L4 | deferred requirement | T-S35-BEN-019 (deterministic) |
| S35-BEN-020 | Upload safety | §V9.15 | L4 | deferred requirement | T-S35-BEN-020 (deterministic) |
| S35-NFR-001 | Availability SLO and SLI | §V10.1 | L4 | deferred requirement | T-S35-NFR-001 (review) |
| S35-NFR-002 | Data volume | §V10.2 | L4 | deferred requirement | T-S35-NFR-002 (deterministic) |
| S35-NFR-003 | Observability | §V10.3 | L4 | deferred requirement | T-S35-NFR-003 (deterministic) |
| S35-NFR-004 | Alerting, incident handling and post-incident review | §V10.4 | L4 | deferred requirement | T-S35-NFR-004 (review) |
| S35-NFR-005 | Backup RPO and RTO, including site loss | §V10.5 | L4 | deferred requirement | T-S35-NFR-005 (deterministic) |
| S35-NFR-006 | Air-gapped deployment (self-hosted) | §V10.6 | L4 | deferred requirement | T-S35-NFR-006 (deterministic) |
| S35-NFR-007 | Upgrades without interruption | §V10.7 | L4 | deferred requirement | T-S35-NFR-007 (deterministic) |
| S35-NFR-008 | Data retention | §V10.8 | L4 | deferred requirement | T-S35-NFR-008 (deterministic) |
| S35-NFR-009 | Organisation exit (destruction pending OD-42) | §V10.9 | L4 | deferred requirement | T-S35-NFR-009 (deterministic) |
| S35-NFR-010 | Self-hosted deployment | §V10.10 | L4 | deferred requirement | T-S35-NFR-010 (deterministic) |
| S35-NFR-011 | Background work performance | §V10.11 | L4 | deferred requirement | T-S35-NFR-011 (deterministic) |
| S35-QAB-001 | Traceability at every L stage | §V11 | L0-L5 | proposed specification | T-S35-QAB-001 (review) |
| S35-QAB-002 | Required CI checks from L4 | §V11 | L4 | deferred requirement | T-S35-QAB-002 (deterministic) |
| S35-QAB-003 | Internal usability evaluation of every screen at least 90 | §V11 | L4 | deferred requirement | T-S35-QAB-003 (review) |
| S35-QAB-004 | Real-user research | §V11 | L5 | deferred requirement | T-S35-QAB-004 (empirical) |
| S35-QAB-005 | Security - OWASP ASVS Level 2 mapping and independent review | §V11 | L4 | deferred requirement | T-S35-QAB-005 (review) |

---

## V1 Product positioning (commercial)

### V1.1 One sentence [ASSUMPTION]

A research workspace in which **every research conclusion stays connected to its evidence**: researchers bring data, literature and simulation results; the system proposes falsifiable hypotheses, selects the next experiment that best tells right from wrong, and records the source and change history of every conclusion; people step in only where judgement and authorisation are needed. Silicon photonics is the first domain; the engine is domain-agnostic (S35-COM-001, S35-DOM-001).

**External use (OD-29 default, candidate.9, answers LIB-C8 M-5).** Until OD-29 is decided, this sentence is the only one-sentence positioning used externally and with design partners; the master's product target (S35-GOV-002) is described only as the long-term research target.

### V1.2 Positioning card (S35-PRD-001)

| # | Item | Content [ASSUMPTION] | How it is validated |
|---|---|---|---|
| 1 | target customers | first: university laboratories and corporate R&D groups in silicon photonics with a "model → simulation → experiment" loop; later: materials, chemical engineering, circuits and other domains with the same kind of loop | S35-PRD-004 interview questions Q1 to Q3; S35-PRD-005 pilot |
| 2 | buyer | laboratory head, R&D manager (budget owner) | interview question Q4 (who pays and how it is purchased) |
| 3 | users | graduate students, researchers, simulation engineers, independent reviewers, laboratory administrators | interview question Q5; whether the roles of §V2.1 are complete |
| 4 | pains | results scattered on personal computers; conclusions whose source cannot be stated; newcomers redo work when they take over; queues and waste on licensed simulation software | interview questions Q6 to Q8 (the interviewee gives a recent example) |
| 5 | value proposition | (a) traceable conclusions (claims connected to supporting and refuting evidence, changes replayable); (b) governed autonomous research (research envelopes, autonomy levels, human authorisation, Appendix E); (c) discrimination, not only generation (discriminating experiments, CAP-05); (d) auditable reports (bilingual, states never embellished, Appendix F) | interview question Q9: the four ranked by importance; pilot usage records |
| 6 | difference | compared with electronic laboratory notebooks (ELN), laboratory information management systems (LIMS), AI research assistants and simulation workflow tools: categories only, no comparative claim | interview question Q10: what is used today and what is missing |
| 7 | not served | users who want only chat-style answers and need no evidence record | interview question Q11 |

The full wording of interview questions Q1 to Q11 is approved by the Owner before L1 starts (S35-PRD-004); this table lists only their direction.

### V1.3 Competitor categories

Categories only, with no vendor names or comparison results: ELN, LIMS, AI literature and research assistants, simulation workflow and scheduling tools, data versioning tools. No comparison is written into any external document before the records of S35-PRD-004 exist.

### V1.4 Deployment and tenancy form (S35-PRD-002, Owner decision OD-28)

The Owner of Appendix E §1 is "the human decision owner of the specification and the deployment", and Appendix G §1 says "initial single-site deployment". Who the Owner is when there are several organisations is not defined, so the deployment form is an Owner decision, and the choice affects governance.

| Option | Approach | Organisation Owner and platform Owner | Benefits | Costs |
|---|---|---|---|---|
| **A (recommended)** | one single-tenant deployment per organisation; self-hosted or hosted by us (one installation per organisation) | a deployment has exactly one Owner, the organisation's Owner; Appendix E does not change. We (the supplier) are only the operator, not an Owner, and can sign nothing | existing governance unchanged; data isolated by construction; fits the closed-network need (S35-NFR-006); smallest L4 scope | one installation per organisation, so upgrades are pushed one by one; hosted operating cost grows linearly with customers [ASSUMPTION]; no shared large hardware |
| B | hosted multi-tenant: one deployment serves several organisations | two new layers: a platform Owner (specification and platform operation) and organisation Owners (that organisation's research authorisation). The platform Owner never signs any organisation's research envelope, Owner gate, review or confirmation. Needs an ADR and an amendment of Appendix E | efficient operation; sign-up-and-use onboarding | Appendix E amended and reviewed again; row-level security in the data layer (part B of S35-BEN-010); much larger security and penetration-test scope; L4 takes longer |
| C | both A and B | as B | widest coverage | two operating and test matrices; highest cost |

A is recommended: L4 and L5 start single-tenant (self-hosted or hosted), and the design does not exclude B (for example, tables keep an organisation identifier without enabling multi-tenancy); an ADR for B is opened only with evidence of real demand. Before B or C is chosen, neither the multi-tenant part of S35-BEN-010 nor the Appendix E amendment is built.

Statements affected by this decision: S35-PRD-002, S35-BEN-010, S35-NFR-001 (scope of the availability objective), S35-NFR-006 (closed network), S35-NFR-009 (organisation exit).

### V1.5 Commercial and sellability conditions (S35-PRD-008)

| Condition | Statement | Target or rule |
|---|---|---|
| time to first import (TTFI) | S35-PRD-003 | a new organisation's administrator (ADMIN) and the member they name as the first project OWNER, using only the screens, from the administrator's first sign-in to that OWNER's first data import: median ≤ 30 minutes, slowest ≤ 45 minutes (≥ 5 non-developer participants) [PROPOSED VALUE]. Under G7 the ADMIN who opens a project is not a member of it, so the first OWNER makes the import |
| time to first value (TTFV) | S35-PRD-003, S35-QAB-004 | a first-time researcher, from sign-in to "the first claim page built from data they imported, with supporting and refuting evidence" or "the first report" (whichever comes first): median ≤ 2 hours, slowest ≤ 4 hours, with zero-cost tools only [PROPOSED VALUE]; time spent waiting for authorisations, Owner gates and signatures is not counted and is reported separately, so the target never pushes anyone to approve or sign faster |
| deployment | S35-PRD-002 | per OD-28 |
| pricing | S35-PRD-006 | Owner decision OD-27; until then the interface and documents show no price. Research cost (realized consumption) is shown as usual |
| availability | S35-NFR-001 | hosted deployments: objective 99.5% per month [PROPOSED VALUE]; an internal objective, not an external commitment, until OD-25 is decided |
| data portability | S35-BEN-012, S35-NFR-009 | evidence bundles replay in a new environment; a complete export before an organisation exits |

Sellability conditions (S35-PRD-008). Every item is an [ASSUMPTION]: we have **no** evidence that customers require it, and no certification or agreement has been obtained. Each is an Owner decision; until it is decided no external document promises it; before the L4 exit each item has a decision record and its documents.

| Condition [ASSUMPTION] | Why it may affect sellability | Owner decision | Until decided |
|---|---|---|---|
| Lumerical licensing: customers bring their own licence, or we host the licence | licensed simulation (CAP-07) must run commercial software lawfully; whether the licence terms allow hosting must be confirmed first | OD-34 | nothing is promised; licensed simulation follows only the SAI 3.4 licensing decisions (D-02, D-04 to D-06) |
| security and compliance certification: SOC 2 Type II or ISO/IEC 27001 | corporate R&D purchasing may require it | OD-35 | no certification is claimed or promised; the ASVS mapping of S35-QAB-005 is done as specified |
| data processing agreement and sub-processor list | hosted deployments process customers' research data; purchasing and compliance may require it | OD-36 | not offered; hosted deployments are not sold |
| export-control determination and data residency | photonic design data may be export-controlled; customers may require data to stay in a region | OD-37 | nothing is promised; determinations are made by the compliance lead the Owner names, never by an engineering agent |
| support model for self-hosted deployments (response time, version support period) | self-hosting customers need to know whom to call and how fast | OD-38 | no support is promised; self-hosting requirements are in §V10.10 (S35-NFR-010) |

These five readings are also asked in the S35-PRD-004 interviews (as follow-ups under Q4 "how is it purchased"); interview records only inform the Owner's decision and are not market validation.

**Pricing assumptions (S35-PRD-006, OD-27; answers LIB-R4 item 13).** The table lists options to test in interviews; it is not a price and not a decision. Every row is an [ASSUMPTION], supported by no interview, quote or sale. Until the decision, no interface, report or external document shows a price or plan name from any row (S35-PRD-006).

| Option [ASSUMPTION] | Pricing unit | Who it might fit [ASSUMPTION] | Main risk [ASSUMPTION] |
|---|---|---|---|
| A per laboratory | a fixed yearly fee per laboratory (one deployment or one organisation) | academic laboratories budgeted per laboratory | large organisations find it unfair; small laboratories find it too expensive |
| B per seat | a yearly fee per researcher with an account; whether read-only or Owner identities are charged is decided separately | corporate R&D groups with a stable research team | discourages inviting members; clashes with a governance model in which few people decide |
| C usage plus platform fee | a platform base fee plus research usage (simulation hours, model calls) | teams with highly variable usage | research cost is already shown as realized (S35-COST-001), and a mark-up confuses it; usage is hard to forecast and to get approved |
| packaging: self-hosted or hosted | A, B or C with a self-hosted licence or a hosted service | self-hosting for customers with residency requirements (OD-37); hosting for laboratories without IT (OD-28) | self-hosting needs a support model (OD-38); hosting needs a DPA and an availability commitment (OD-36, OD-25) |

Follow-ups under Q4 (answers recorded only, never treated as commitments): how research software is paid for today (annual contract, per seat, per use), who approves it and up to what amount, whether self-hosting is wanted, and whether budgets are per laboratory or per project. Interview records are kept as §V1.6 states; OD-27 goes to the Owner only after the records of S35-PRD-004 exist.

### V1.6 Design partners and interview records (S35-PRD-004)

- When: during L1 to L3, in parallel with engineering; done by the Owner or a person the Owner names, not by an engineering agent, and not an exit condition of L1 to L3.
- How many: at least 8 records, at least 2 each from researchers, laboratory heads and simulation engineers.
- Each record: date, interviewee role, consent record, questions, raw answers (verbatim or excerpts), and a reading of each row of §V1.2 (supports, refutes, unknown).
- Use: before L4 starts, to correct §V1.2, §V2 and the data-volume assumptions of S35-NFR-002. Records are not market validation and are never written up as customers or commitments.
- This specification does not claim that any interview has taken place.

### V1.7 Laboratory pilot (S35-PRD-005)

At least one real laboratory for at least 8 consecutive weeks. A pilot agreement (scope, data handling, exit) is signed before the start; usage records, scientific results (including negative ones) and reasons for abandoning use are collected; the pilot's scientific conclusions remain bound by S35-CWG-001 and SAI 3.5 §2.3.

### V1.8 Claimable sentence after each L stage (S35-PRD-007)

This table maps the **most** that may be said externally after each L stage to the claim ladder of SAI 3.5 §2.3. The sentences are ceilings, not targets; any stronger statement first needs an independent judgement at the corresponding level of §2.3. Quoted sentences are the wording of §2.3.

| After stage | §2.3 level | Evidence needed | The most that may be said | Never said |
|---|---|---|---|---|
| L0 | Specified | this candidate reviewed by the independent Chief Auditor | "Discovery is specified and under development." | that any capability exists; any customer or market statement |
| L1 | Engineered (per requirement) | that requirement's acceptance test passes in CI on the integration line | "The rule is enforced in software." for the passing requirements only; for the second domain only "architectural evidence" (S35-ISSUE-26) | scientific validity; "supports multi-domain research" |
| L2 | Research workflow accepted | SAI 3.4 G0 accepted by the Owner after independent audit | "The governed real-model research workflow is accepted for this configuration." | "discovers"; any G-D level statement |
| L3 | Research workflow accepted (unchanged) plus G1 to G3, G7-SITE and G8 for that scope | the model-family qualification and site records of licensed simulation | the L2 sentence, plus "governed licensed simulation can run on {model family}" | "the simulation proves"; the G-D3 sentence (it belongs to L-R) |
| L4 | Research workflow accepted (unchanged) | the L4 exit evidence (roadmap §5) | the L2 sentence, plus factual descriptions of product features (for example "every conclusion is connected to supporting and refuting evidence, and changes are replayable"). Value proposition (c) may only be stated as "the system proposes and records candidate discriminating experiments and the pairs they can distinguish" | "finds the true cause", "can discover", "improves research efficiency N times"; customer or market statements not supported by S35-PRD-004 or S35-PRD-005 |
| L5 | Research workflow accepted (unchanged) plus G4 to G6 and G9 for that scope | pilot records (S35-PRD-005); physical validation records | the L4 sentence, plus "piloted at {laboratory} for {weeks} weeks" with the positive and negative results listed as they are in the pilot report | presenting the pilot as evidence of discovery; presenting engineering results as scientific validation |
| L-R | Discovery shown in synthetic worlds, Retrospective literature discovery, Prospective simulation discovery, Final product target | the independent judgement of the corresponding level G-D1 to G-D4 (acceptance-gd.md §3) | only the sentence of the level passed, for that scope | any sentence above the level passed; "discovers real physics" |

---

## V2 Users and jobs

### V2.1 Product roles (no new account role; answers review item 7-1)

S35-SEC-004 allows only the account roles ADMIN and MEMBER; everything else is a governance identity or a project authorisation that grants no account role (Appendix E §1). S35-SEC-005 requires an ADR for any change of the permission matrix. Each product role below is therefore written as "account role plus governance identity or project authorisation"; no account role is added and the permission matrix does not change.

| Product role | Account role | Plus (existing in Appendix E §1) | Most frequent work | Needs anything new? |
|---|---|---|---|---|
| researcher | MEMBER | project membership | import data, start campaigns, read claims and evidence, produce reports | no |
| laboratory head | MEMBER or ADMIN | project membership; if they are the deployment's Owner (the organisation's Owner under OD-28 A), also the Owner identity, the Owner signing key and enrolled envelope-authorizer or verification-authorizer keys | sign research envelopes and Owner gates, follow progress and budget, stop campaigns | no (under B or C an ADR defines the organisation Owner) |
| independent reviewer | MEMBER | independent scientific reviewer key (Causal Warrant Gate scope); never the campaign runner or a hypothesis author | assess competing explanations, sign reviews | no |
| simulation engineer | ADMIN (tool and simulator-worker settings) or MEMBER with project membership (queue view only) | simulator workers run under the non-human worker service identity of Appendix E, which no person holds | view occupancy and queues, rerun dead letters | no |
| laboratory administrator | ADMIN | — | accounts, opening projects and project memberships, language-model connections and routing, system status (cannot change a project's egress declaration, §V2.1) | no |
| domain-pack author | not a product role | development plane (Appendix G §2): writes packs, which are reviewed and released; inside the product only an ADMIN can view them on the domain-management screen | define a new domain's semantic mapping, tools and checks | no |
| independent evaluator | not in the workspace | assigned by the Owner (OD-02), in the evaluation plane | G-D and metric evaluation | no |
| read-only auditor or funder | MEMBER | would need a "read-only project membership": **Appendix E has no such concept** | read reports and evidence chains | **yes: proposed ADR-0019, issue S35-ISSUE-30, Owner decision OD-30. The role is not offered before the decision**; externally only through Owner-gated publication or an exported evidence bundle |
| governance custodian | MEMBER, or no account | a governance key of the threshold (Appendix E §1, OD-43) and an identity record with two registered channels; never an ADMIN of the deployment in the recommended configuration | review a pending authority transition in the offline tool, verify the person and the key's full fingerprint out of band, sign, refuse or hold (W9); keep the offline checkpoint copy | no new account role (added in candidate.9, S35-UXP-043) |
| suspension-credential holder | MEMBER, or no account | a suspension credential (OD-41) and an identity record with two registered channels | after a suspicious notice: suspend the Owner key, hold one transition or report a compromise, within the bounds of S35-SEC-028 and S35-SEC-029 (W10) | no new account role (added in candidate.9, S35-UXP-043) |

**Project membership and "administrator" in this appendix (answers LIB-R3 item 1).** This appendix has no "project manager" identity. G7 `src/lab_brain/accounts/projects.py:1-21` (module docstring) states: the system roles are only ADMIN and MEMBER; a project membership role (OWNER or MEMBER) is not a system role and carries no authority over memberships; an OWNER holds only that project's LLM_EGRESS scope (declaring whether the project's evidence may be sent to an external model, `/projects/<id>/egress`); who belongs to a project, its sensitivity level and egress grants are granted, changed and revoked only by an active ADMIN (`_authority()` at `:234-239` refuses everyone else: "only an administrator changes membership"); nobody grants themselves a membership, an ADMIN included; opening a project is also an ADMIN decision, and the ADMIN who opens it names the first OWNER, who cannot be themselves; a project keeps at least one active OWNER; memberships are only deactivated, never deleted. This appendix follows this entirely: opening and archiving a project (D10) and granting, changing and removing memberships (D12) are done only by an active ADMIN; proposing a quarantine (D13a) is a proposal any project member may make.

- The project OWNER membership and the Owner of Appendix E (the deployment's governance identity) are different things; screens always write the first as "project OWNER" and the second as "Owner".
- Letting a project OWNER membership manage that project's members or archive the project widens authority: it is S35-ISSUE-36 and Owner decision OD-40, needs an S35-GOV-009 relaxation review record, an ADR and an Appendix E §5 amendment first, and is not offered before the decision.
- "Administrator" in this appendix and in screen copy always means the account role ADMIN (Appendix F §3 entry administrator). An "administrator contact" is only an active ADMIN that an ADMIN names for a project on V4.18 so that no-permission states can show it; it grants no authority and is not a membership (S35-UXP-023).

### V2.2 Key jobs and click budgets (S35-UXP-002)

Clicks are counted from the home page to the job's main screen; "steps" are the screens or form steps inside the job. **Key signing, re-authentication and dangerous-operation confirmations are not counted, and are never merged, defaulted or skipped to save clicks** (answers review item 7-2).

| # | Job | Role | To the main screen | Step limit inside the job | Success criterion (design target) |
|---|---|---|---|---|---|
| W1 | first use: understand what the system can do | researcher | 0 (home) | — | one home screen shows my projects, what waits for me and the latest conclusion changes |
| W2 | import data or literature | researcher | ≤ 2 | 3 | right after import, the recognised measurements, units, sources and problems are shown |
| W3 | start a campaign | researcher | ≤ 1 | 5 | before submission, the estimated cost ceiling, the authorisations needed and the tools to be used are shown |
| W4 | understand what is known now | researcher, laboratory head | ≤ 2 | — | one screen shows each claim's state, its supporting and refuting counts and the reason for its last change |
| W5 | handle one authorisation | laboratory head, reviewer | ≤ 2 to the item's detail | one signature per item | the detail shows what is missing and at most two options with their consequences; signing is per item (S35-UXP-016); the signing method follows OD-31 and is the command line until then (§V9.14). Time target including signing: from opening the item to the signature being accepted, median ≤ 3 minutes [PROPOSED VALUE], always within the 15-minute expiry of the signed content; under option B with the signing helper (§V9.14); measured by S35-QAB-004. The target never allows batching, defaulting or skipping a signature |
| W6 | decide the next experiment and register it | researcher, laboratory head | ≤ 3 | 3 (view candidates, choose, register; V4.25) | candidate experiments are shown with the competing explanations each can distinguish and their cost; inside the research envelope it is registered directly, outside it a ReviewItem goes to the authoriser |
| W7 | produce a report | researcher | ≤ 3 | 2 | a bilingual report and evidence bundle are produced; tables and figures are exported |
| W8 | add a domain | pack author | not through screens | — | a toy domain passes S35-DOM-007 using the template and checker (development plane) |
| W9 | review and sign or hold one authority transition | governance custodian | outside the product: the notice from the custodian tool or the log watcher opens V4.32 | 6 offline steps: decode the payload, read the full difference, call the person (and, for a planned succession, the outgoing Owner for consent with the read-back of the payload hash) on a registered channel, compare the full fingerprint, sign with the verification statement or refuse, file a hold if needed | every added key's full fingerprint is compared with the holder's read-back over a registered channel before the signature; the short code is never accepted as verification; time target from notice to signed or refused verdict ≤ 24 hours [PROPOSED VALUE], always inside the notice period, and ≤ 12 hours [PROPOSED VALUE] for an Owner-signed enrolment notice (S35-SEC-031) |
| W10 | act on a suspicious authority notice | suspension-credential holder | outside the product, or ≤ 2 to V4.22 | 3 offline steps: compare the notice with the registered channels, sign one suspension, hold or report, tell the custodians | the action is taken within the bounds of S35-SEC-028 and S35-SEC-029; the holder sees the bounded duration and that only the threshold can extend or confirm it; Owner-signed enrolment notices reach the holder too and may be held once, with a response target of ≤ 12 hours [PROPOSED VALUE] (S35-SEC-031) |

The statement S35-UXP-002 lists each click limit of this table (W1 0, W2 2, W3 1, W4 2, W5 2, W6 3, W7 3) and each step limit (W2 3, W3 5, W5 1, W6 3, W7 2), and its acceptance compares each job with its own limit, not only with "at most 3" (answers LIB-R4 item 10).

W9 and W10 (added in candidate.9, S35-UXP-043) are governance jobs, not research jobs: they happen only when an authority transition or a suspicious notice exists, their signatures are offline and outside the click budget, and they add no step to W1 to W8.

---

## V3 Information architecture and navigation

### V3.1 Current gap (G7 `afd5bab`, code read on 2026-12-13)

| Current state | Source (G7) | How it was read |
|---|---|---|
| the server produces HTML; no web module contains `<script>` | `src/lab_brain/interfaces/web/*.py` | for each of the 15 files, `git show afd5bab:<file> \| grep -c "<script"`; total 0 |
| ordinary pages embed their CSS in `<style>` | `pages.py:359` (`page()` starts at `:324`) | `git show afd5bab:…/pages.py \| grep -n "<style"`: 2 places (`:359`, `:2783`) |
| the standalone report document has a second embedded `<style>`: `summary_document()` is called by `app.py:1554` and answers `200 OK` with `Content-Disposition: inline` and a `Repr-Digest` | `pages.py:2783` (`summary_document()` starts at `:2717`); `app.py:1554-1582` | `grep -c "<style"` over the 15 web modules: only `pages.py` (2 places); `grep -c 'style="'` is 0 everywhere |
| navigation: home, projects, inbox, data, new campaign, campaigns; ADMIN also sees administration and LLM settings; system status is visible to every signed-in user | `pages.py:299-321` | `_ACCOUNT_SECTIONS`, `_ADMIN_SECTIONS`, `_sections()` |
| locales en and zh-TW; bilingual parity module | `i18n.py:19`; `bilingual_parity.py` (G7 only) | `grep -n "^LOCALES"` |
| CSP `default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'` | `app.py:438-440` | `grep -n "Content-Security-Policy" -A2` |
| also `X-Content-Type-Options: nosniff` and `Referrer-Policy: same-origin`; no HSTS found | `app.py:442,445` | `grep -n "Strict-Transport"` prints nothing |
| session cookie `lb_session`: `Path=/; SameSite=Strict; HttpOnly`, `Secure` per the `cookie_secure` setting | `app.py:185`; `_cookie()` at `:2603-2607` | `grep -n "_cookie\|lb_session"` |
| anonymous cookie `lb_anon`: the same `_cookie()`, `Max-Age` 86400 | `app.py:186`; set at `:2550` | `grep -n "lb_anon"` |
| locale cookie `lb_locale`: `Path=/; Max-Age=31536000; SameSite=Strict; HttpOnly`, **no `Secure`** | `app.py:181`; set at `:577` | `grep -n "LOCALE_COOKIE"` |
| sessions: 12 hours absolute, 2 hours idle | `accounts/service.py:53-54` | `SESSION_LIFETIME`, `SESSION_IDLE` |
| deactivating an account and resetting a password revoke all sessions; changing one's password revokes the other sessions; **changing a role does not revoke sessions** | `accounts/service.py:373,670,729`; `set_role` at `:400-433` does not call `_revoke_sessions` | this is the gap S35-BEN-008 closes |
| 5 failed sign-ins lock the account for 15 minutes | `accounts/service.py:60-61` | `MAX_FAILURES`, `LOCKOUT` |
| system roles are only ADMIN and MEMBER; opening projects, memberships and sensitivity levels only by an active ADMIN; the project membership role OWNER holds only LLM_EGRESS and has no authority over memberships; an ADMIN cannot grant themselves a membership | `accounts/projects.py:1-21`; `_authority()` at `:234-239` | read the module docstring and `_authority()`; §V2.1 |
| tamper-evident record of account and project-membership changes (hash chain; does not constrain a superuser) | `migrations/011u_account_change_audit.sql:1-40` | S35-BEN-014 extends it |
| no `/api` routes | `app.py` | `grep -c '"/api'` → 0 |
| `/healthz` exists | `app.py:483` | — |
| none of Appendix F's campaign list and detail, research envelope page or anomaly register | `app.py` routes | grep finds no matching path |

Missing: the Appendix F screens above, global search, the evidence graph, a uniform five-state component, dangerous-operation confirmations, accessibility checks, the API, notifications and the first-use guide.

### V3.2 Target navigation (S35-UXP-001, S35-UXP-004)

Areas follow users' work, not technical modules. The global frame is screen card V4.1.

| Area | For whom | Content | Screen cards |
|---|---|---|---|
| Home | everyone | what waits for me, running campaigns, recently changed claims, system status summary | V4.2 |
| Projects | researchers, laboratory heads | project list → project detail (campaigns, data, claims, reports, members) | V4.4 |
| Campaigns | researchers, laboratory heads | list, detail, new-campaign wizard, choose and register the next experiment, long-running job progress | V4.6 to V4.8, V4.25, V4.28 |
| Evidence and data | researchers | import, datasets, hypotheses, claims and evidence, evidence graph, anomaly register | V4.5, V4.23, V4.24, V4.9, V4.29, V4.10 |
| Inbox | laboratory heads, verifiers | authorisations, Owner gates, review items (all are ReviewItems) | V4.11 |
| Research envelopes | laboratory head (Owner) | active envelopes, consumption, revocation, proposing a new envelope | V4.12 |
| Reports | per permission | report view and export | V4.13 |
| Administration (ADMIN only) | administrators, simulation engineers | accounts and administration, tools and simulator workers, domains, system status | V4.15 to V4.18 |
| Personal (account menu) | everyone | personal settings, MFA, my governance keys and authority status (enrolment requests, revocation) | V4.27, V4.20, V4.22 |
| Help (footer, and the no-permission and error states of every card) | everyone | help centre, report a problem | V4.30 |
| Before sign-in | everyone | sign-in, MFA verification, password reset | V4.19 to V4.21 |

The top bar also holds global search (S35-UXP-003, results page V4.26), notifications (V4.14), the language switch and the account menu. The first-use guide (V4.3) is shown at first sign-in.

---

## V4 Screen cards (S35-UXP-005 to 023, S35-UXP-032 to 042)

### V4.0 Rules shared by every card

- **One primary action**: each screen has exactly one visually dominant button; everything else is secondary.
- **Five states** (S35-UXP-005); each card states the message key, text and next step for each:
  - Loading, in two variants (per OD-24, §V8.1):
    - **No-JavaScript variant (default)**: synchronous pages are returned complete by the server and have no loading state; the "loading" row of a card applies only to the JavaScript variant. The only asynchronous blocks are V4.5 (import recognition), V4.13 (report generation), V4.16 (health check), V4.25 (registration) and V4.28 (progress page): after submission the server answers 303 to the progress page (V4.28), which refreshes every 10 seconds and shows the card's loading text.
    - **JavaScript variant (after OD-24 chooses an option that needs JavaScript)**: a skeleton within 300 milliseconds (never a blank page); text added after 2 seconds; after 10 seconds "taking longer than usual" and a refresh; the container carries `aria-busy`.
  - Empty: why it is empty, with one next-step button.
  - Error: carries one of the five SAI 3.3 error classes (UX-002); three-part text: what happened, why, next step (§V7.2); shows `error_id`; no technical diagnostics (UX-003).
  - No permission: the reason, who can grant it and how to ask; HTTP 403. An identifier from another project shows "not found" and answers 404, revealing nothing about existence (S35-UXP-001). "Who can grant it" depends on the kind of permission (answers LIB-R3 item 2):
    - account (not approved, deactivated), project membership, sensitivity level: the project's administrator contact (named by an ADMIN on V4.18); if none is named, or no project is involved, all active ADMINs. Under G7 only an active ADMIN grants these (§V2.1).
    - governance actions (Owner gates, research envelopes, publication, quarantine decisions, stopping campaigns): the Owner.
    - reviewer key enrolment: the review-key enroller pinned by the deployment (`LAB_BRAIN_REVIEW_AUTHORITIES`, the enrol command of G7 `review_cli.py`). A reviewer key acts as the second authoriser of an investigation only under S35-SEC-034: its enrolment must have entered the external checkpoint log at least 30 days before the investigation, whoever pinned its enroller (candidate.11, LIB-C10 M-1). Key enrolment for other purposes is part of the OD-31 implementation; until the decision the screen states "key enrolment for this purpose is not yet available".
    - [Request] only sends one notification to the people above (requester, subject, reason) and changes no account, membership, sensitivity level, key or authorisation.
    - The no-permission and error states of every card also carry [Help] linking to that screen's help page (§V7.6).
  - Success: the normal state with data; a completed action shows one confirmation line and a "view record" link.
- **Copy**: the texts in the tables below are the final zh-TW draft (shown here in English); English uses the same key (S35-UXP-027). `{}` marks parameters. State names and identifiers are never translated (Appendix F §1).
- **Display rules**: all of Appendix F §1 applies (nothing that did not pass uses a success style; `UNKNOWN`, `NOT_PERFORMED`, `INSUFFICIENT_VALIDATION` and `STOPPED` are shown as they are; uncalibrated probabilities are not shown). Numbers follow §V6.
- **Integrity labels (candidate.8, S35-SEC-022, S35-SEC-023)**: wherever a record, signature, claim or report is shown, a signature status of `SUSPECT` or `QUARANTINED` is shown beside it with the label text of §V4.31, in the attention style (never the success style), and the record is not offered for any action that would rely on it. The label never hides the record and never changes its stored content.
- **Acceptance**: no-JavaScript variant: one snapshot per language for each card's empty, error, no-permission and success states, plus the loading state of the 5 asynchronous blocks above; the JavaScript variant adds a loading-skeleton snapshot per card (S35-UXP-005, §V8.7); actions and click counts on each card are verified by Playwright e2e; performance per S35-FEN-009.

### V4.1 Global frame

```text
┌───────────────────────────────────────────────────────────────────────────────┐
│ LIB  [ Search projects, claims, IDs…        ]   (bell 3)  zh/EN  A. Wang ▾     │
├──────────────┬────────────────────────────────────────────────────────────────┤
│ Home         │  <Page title>                               [Primary action]   │
│ Projects     │  Breadcrumb: Project A › Campaign C-0012                        │
│ Campaigns    │ ┌────────────────────────────────────────────────────────────┐ │
│ Evidence     │ │  Page content (each screen card)                            │ │
│ Inbox (2)    │ └────────────────────────────────────────────────────────────┘ │
│ Envelopes    │                                                                │
│ Reports      │                                                                │
│ Admin (ADMIN)│  Footer: System status ● OK · version · Help · Report a problem │
└──────────────┴────────────────────────────────────────────────────────────────┘
```

Navigation shows only the areas the user may see (S35-UXP-001). Below 1280 px width the left navigation collapses into a menu (S35-UXP-030).

**Authority reconstruction banner (candidate.8, S35-SEC-021, S35-SEC-023).** While the deployment is in authority reconstruction (total loss of the governance threshold, Appendix E §1.4) or while any signature status is `SUSPECT` or `QUARANTINED` in the user's projects, a banner under the top bar is shown on every page with the key `authority.reconstruction_banner` ("Authority reconstruction in progress since {date}: new authority transitions wait for the recovery quorum; records signed after {epoch_start} are shown as SUSPECT until investigated.") or `authority.suspect_banner` ("{n} records in your projects are SUSPECT or QUARANTINED. They are kept and labelled; nothing relies on them until they are released."), with [View details] linking to V4.22 or V4.31. The banner cannot be dismissed while the condition holds.

**Global search (S35-UXP-003)**: typing an identifier (for example `C-0012`, `CL-88`, `R-221`) jumps straight to that record; typing text groups the results by type (projects, campaigns, claims, hypotheses, datasets, reports), each labelled with its project, at most 5 per group with "view all". Only records the user may read are returned; an identifier the user may not read and one that does not exist both show the same "not found". The query and filters are in the URL (S35-UXP-004).

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `search.loading` | Searching… | — |
| empty | `search.empty` | Nothing found for "{query}". Identifiers must be complete, for example C-0012. | [Clear search] |
| error | `search.error` | The search did not complete ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `search.not_found` | Nothing found for "{query}". | [Clear search] |
| success | `search.ready` | {n} results, grouped by type. | open a result |

### V4.2 Home (S35-UXP-006)

| Item | Content |
|---|---|
| for whom | every signed-in user |
| question answered | what is waiting for me? how is the research going? which conclusions just changed? |
| data sources | the ReviewItems this identity may handle (ReviewQueue); Campaign and cost ledger; change events of ClaimStateProjection; UX-007 health status |
| primary action | [Handle the top item]: opens the first-ranked item |
| secondary actions | view all items, start a new campaign, import data |
| acceptance | items are ordered by due time, then by risk; one click opens the first item; W1 completes in 0 clicks |

```text
Waiting for me (3)                                  [Handle the top item]
 ! Sign registration R-221 (C-0012)   missing: verification authorisation   due today 17:00
   Owner gate: authorise 2 h of simulation   missing: Owner decision   due tomorrow
Running campaigns
 C-0012 ring modulator loss   stage: discriminating experiment  budget 34% / ceiling   anomalies 1
Recently changed claims
 CL-88 SUPPORTED → INCONCLUSIVE   reason: new measurement M-551 contradicts the prediction
System status ● OK (last checked 2 minutes ago)
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `home.loading` | Loading your items and campaigns… | after 10 seconds show [Refresh] |
| empty | `home.empty` | Nothing is waiting for you, and there are no campaigns yet. | [Import data] [Start a campaign] |
| error | `home.error` | The home page could not be loaded ({error_class}). Reason: {reason}. Error code {error_id}. | [Retry] [View system status] |
| no permission | `home.forbidden` | Your account is not yet approved or has been deactivated, so no projects are visible. | show the names of all active ADMINs (§V4.0); [Contact an administrator] |
| success | `home.ready` | (the three blocks above) | [Handle the top item] |

### V4.3 First-use guide (S35-UXP-007)

| Item | Content |
|---|---|
| for whom | the first administrator of a new organisation (five steps); a researcher at first sign-in (three-step tour) |
| question answered | what do I need to do before my first research? |
| data sources | guide progress (server side, per account); organisation, project and language-model connection status |
| primary action | [Next] |
| secondary actions | skip this step (marked incomplete), go back, do it later |
| acceptance | from the administrator's first sign-in to the first OWNER's first import, median ≤ 30 minutes (S35-PRD-003); the first OWNER cannot be the administrator who opens the project; the guide creates no signature, Owner gate or research envelope and grants the administrator no membership |

```text
Getting started with LIB                       step 3 / 5  ■■■□□
 ✓ 1 Organisation   ✓ 2 Invite members   ● 3 Create the first project
 ○ 4 Language-model connection (optional)   ○ 5 Import the first data (by the first OWNER)
 Project name [ Ring modulator loss analysis   ]
 Domain       [ silicon photonics (silicon_photonics) ▾ ]
 First OWNER  [ D. Chen (invited in step 2) ▾ ]   cannot be yourself (G7)
                                  [Back]  Skip   [Next]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `onboarding.loading` | Reading your setup progress… | — |
| empty | `onboarding.empty` | This is a new organisation. Five steps take you to your first research. | [Start] |
| error | `onboarding.error` | This step was not saved ({error_class}). What you entered is still here. Error code {error_id}. | [Save again] |
| no permission | `onboarding.forbidden` | Only an administrator can complete the organisation setup. You can take the three-step tour first. | [Take the tour] |
| success | `onboarding.done` | Setup complete. Incomplete steps stay on the home page as reminders. | [Go to home] |

### V4.4 Project list and project detail (S35-UXP-008)

| Item | Content |
|---|---|
| for whom | researchers and laboratory heads; opening, archiving and membership management only for an active ADMIN (§V2.1) |
| question answered | which projects am I in? what does this project contain? |
| data sources | projects, project_memberships (only projects with a membership are listed), Campaign, datasets, claims, reports |
| primary action | list: [Open project]; detail: [Start a campaign] |
| secondary actions | ADMIN only: open a project (naming the first OWNER, never themselves), archive a project (dangerous operation D10), manage members (D12); everyone else sees a read-only member list and the administrator contact |
| acceptance | a MEMBER sees only projects with a membership; the members tab is read-only for everyone except ADMIN (including members whose role is OWNER), and a direct submission gets 403; five-state snapshots |

```text
Projects › Ring modulator loss analysis              [Start a campaign]
[Campaigns (4)] [Data (12)] [Claims (37)] [Reports (2)] [Members (5)]
 C-0012 running   C-0009 CLOSED_STOPPED   C-0007 completed …
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `projects.loading` | Loading projects… | — |
| empty | `projects.empty` | You have not joined any project yet. | ADMIN: [Create a project]; MEMBER: [Ask an administrator to invite you] |
| error | `projects.error` | The project list could not be loaded ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `projects.forbidden` | This project was not found, or you are not a member. | [Back to projects] |
| success | `projects.ready` | (list or detail) | [Open project] |

### V4.5 Data import (S35-UXP-009)

| Item | Content |
|---|---|
| for whom | researchers |
| question answered | what was my file recognised as? which problems need me? |
| data sources | the raw file (stored before parsing, SAI 3.3 UX-004); derived IngestionItem state (UX-001); extracted measurements, units, conditions and sources |
| primary action | [Import], then [Confirm and create dataset] |
| secondary actions | correct a row (written as a new record), mark as excluded, download the raw file, retry from the failed stage |
| acceptance | at most 3 steps; the raw file hash does not change; the problem list matches the fixture; a parsing failure never asks for a new upload |

```text
Import data          1 choose file ─ 2 recognition ─ 3 confirm
┌ Drop files here, or [Choose file]   CSV, XLSX, JSON, PDF supported ┐
└───────────────────────────────────────────────────────────────────┘
Recognition: ring_loss_2026-12.csv   124 rows   problems 3
 row  measurement        value                 unit   conditions       problem
 12   propagation loss   2.31 ± 0.08 (k=1)     dB/cm  1550 nm, 25 °C   —
 47   coupling coeff.    0.18                  ?      1550 nm          unit missing [Fix]
                                   [Mark excluded] [Confirm and create dataset]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `import.parsing` | The raw file is stored safely; recognising its content (stage {stage})… | you may leave this page; you will be notified when it finishes |
| empty | `import.empty` | No file selected yet. | [Choose file] |
| error | `import.error` | Stage {stage} failed ({error_class}): {reason}. The raw file is stored; no new upload is needed. | [Retry from the failed stage] |
| no permission | `import.forbidden` | You may not write data in this project. | show the project's administrator contact (§V4.0); [Request] |
| success | `import.done` | Dataset {dataset_id} created: {n} rows, {k} rows marked excluded. | [View dataset] [Start a campaign with it] |

### V4.6 New-campaign wizard (S35-UXP-010)

| Item | Content |
|---|---|
| for whom | researchers |
| question answered | what will this research do, within which scope, at what cost, and who must authorise it? |
| data sources | research envelope (ResearchEnvelope), autonomy-level ceiling (OD-15), capability and tool declarations, cost estimate |
| primary action | [Next] at each step; [Submit] at the end |
| secondary actions | go back (input kept), save draft, discard draft (not submitted; affects no campaign) |
| acceptance | 5 steps; the previewed cost ceiling equals the reservation after submission; without a covering research envelope only one decision request to the Owner is created |

```text
New campaign      1 goal ─ 2 scope and authorisation ─ 3 tools and budget ─ ● 4 preview ─ 5 submit
Preview
 Goal          find why loss at 1550 nm is 0.4 dB/cm above the model prediction
 Envelope      E-0003 (valid until 2027-01-31)   autonomy level AL2
 Tools         analytical rule checks, numerical surrogate (zero cost)
 Cost ceiling  0 (zero cost)     authorisations needed: none     expected steps: about 6
 ⚠ Licensed simulation needs a new research envelope: it will go to the Owner for decision
                                 [Back]  Save draft     [Next]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `wizard.loading` | Calculating the estimated cost and the authorisations needed… | — |
| empty | `wizard.empty_envelope` | This project has no active research envelope yet; it can only run at AL1 (propose only). | [Continue at AL1] [Propose an envelope to the Owner] |
| error | `wizard.error` | Could not submit ({error_class}): {reason}. What you entered is saved as a draft. | [Back to step {step} to fix it] |
| no permission | `wizard.forbidden` | You may not start campaigns in this project. | show the project's administrator contact (§V4.0); [Request] |
| success | `wizard.done` | Campaign {campaign_id} created; reserved cost {reserved}. | [Open campaign] |

### V4.7 Campaign list (S35-UXP-011)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads |
| question answered | which research is running, where is it stuck, how much has it spent? |
| data sources | Campaign state and stage (Appendix A), autonomy level, research envelope, cost ledger, anomalies |
| primary action | [Open] (click the row) |
| secondary actions | filters (state, project, envelope) in the URL; Owner stop (dangerous operation D1a; visible only to the Owner) |
| acceptance | the style of every campaign state follows the Appendix F display rules; `INSUFFICIENT_VALIDATION` and `STOPPED` never use a success style |

```text
Campaigns   filter: state [all ▾] project [all ▾]                 [New campaign]
 ID      state                    stage                      AL   envelope  budget used  anomalies
 C-0012  RUNNING                  discriminating experiment  AL2  E-0003    34%          1
 C-0009  CLOSED_STOPPED           —                          AL1  —         12%          0
 C-0005  INSUFFICIENT_VALIDATION  —                          AL2  E-0001    100%         2
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `campaigns.loading` | Loading campaigns… | — |
| empty | `campaigns.empty` | No campaigns match this filter. | [Clear filters] [New campaign] |
| error | `campaigns.error` | Campaigns could not be loaded ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `campaigns.forbidden` | This project was not found, or you are not a member. | [Back to projects] |
| success | `campaigns.ready` | (list) | [Open] |

### V4.8 Campaign detail (S35-UXP-012)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads |
| question answered | how far has this research got, which explanations compete, what should the next experiment be, and why? |
| data sources | every record listed for campaign detail in Appendix F §1: stages and checkpoints, epistemic stages and states of hypotheses and claims, discriminability judgements and certified-diversity bounds (with the experiment-set version), the three termination dimensions, registrations, FeedbackRecord, reframings |
| primary action | [Handle next step]: depending on the stage, "choose the next experiment" or "handle the registration awaiting signature" |
| secondary actions | produce a report, view timeline details, Owner stop (D1a; visible only to the Owner) |
| acceptance | all three termination dimensions are shown; candidate experiments list the pairs they can distinguish and their cost; W6 ≤ 3 clicks |

```text
C-0012 ring modulator loss   RUNNING   AL2   budget 34%            [Handle next step]
Termination: operational —   experimental completion PARTIAL   scientific acceptance NONE
Timeline  question ✓ ─ hypotheses ✓ ─ discriminating experiment ● ─ validation ○ ─ report ○
Competing explanations                   Next-experiment candidates
 H-31 sidewall scattering   stage 2      X-7 temperature sweep 20–80 °C  separates H-31/H-32  cost 0
 H-32 free-carrier absorption stage 2    X-9 bias sweep 0–2 V            separates H-32/H-33  cost 0
 H-33 measurement-chain bias stage 1     discriminability: H-31/H-33 UNRESOLVED (experiment set v4)
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `campaign.loading` | Loading campaign {campaign_id}… | — |
| empty | `campaign.empty_hypotheses` | No testable hypotheses yet. The system is in the hypothesis stage, or needs you to accept the research question. | [View research question] |
| error | `campaign.error` | The campaign could not be loaded ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `campaign.forbidden` | This campaign was not found, or you are not a member of its project. | [Back to campaigns] |
| success | `campaign.ready` | (as above) | [Handle next step] |

### V4.9 Claims and evidence (S35-UXP-013)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads |
| question answered | what is known now? what evidence does each claim rest on? why did it change recently? |
| data sources | ClaimStateProjection, RelationJudgment, BeliefRevisionEvent (SAI 3.3 SYS-001 path) |
| primary action | [Open evidence graph] (click a row) |
| secondary actions | switch between graph and table, filter by state, export CSV |
| acceptance | graph and table have the same node and edge sets; every node is reachable by keyboard; > 1,000 nodes defaults to the table; W4 ≤ 2 clicks; a claim whose supporting record is `SUSPECT` or `QUARANTINED` shows that label (§V4.31) |

```text
Claims (37)  filter: state [all ▾]      view: (•) table  ( ) graph
 ID    claim                               stage  state         support refute  last change
 CL-88 loss is dominated by sidewall scattering  2  INCONCLUSIVE  3       2       today: M-551 contradicts
 CL-71 coupling coefficient 0.18 ± 0.02 at 1550 nm 3 CONFIRMED  5       0       12-02: causal warrant gate
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `claims.loading` | Collecting claims and evidence… | — |
| empty | `claims.empty` | No claims yet. They appear here after you import data or start a campaign. | [Import data] |
| error | `claims.error` | Claims could not be loaded ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `claims.forbidden` | You may not read this project's claims, or your sensitivity level is not high enough. | show the project's administrator contact (sensitivity levels are granted by an ADMIN, §V4.0); [Request] |
| success | `claims.ready` | (table or graph) | [Open evidence graph] |

### V4.10 Anomaly register (S35-UXP-014)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads |
| question answered | which observations did no current hypothesis predict? how far has each been handled? |
| data sources | anomaly records and state history (anomaly states of Appendix C), related evidence |
| primary action | [Flag a new anomaly] |
| secondary actions | open an anomaly, filter by state |
| acceptance | flagging a new anomaly adds exactly one record and leaves existing evidence unchanged; state history is ordered by time |

```text
Anomaly register (3)                                  [Flag a new anomaly]
 ID    observation                         state         found in  last change
 AN-4  loss drops 0.2 dB/cm at 80 °C       OPEN          C-0012    today
 AN-2  unusual resonance shift at 1.5 V    ACCOMMODATED  C-0009    11-28
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `anomalies.loading` | Loading anomalies… | — |
| empty | `anomalies.empty` | No anomalies are registered. | [Flag a new anomaly] |
| error | `anomalies.error` | Anomalies could not be loaded ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `anomalies.forbidden` | This project was not found, or you are not a member. | [Back to projects] |
| success | `anomalies.flagged` | Anomaly {anomaly_id} registered. Existing evidence did not change. | [View anomaly] |

### V4.11 Authorisation inbox (S35-UXP-015, S35-UXP-016)

| Item | Content |
|---|---|
| for whom | laboratory heads (Owner, authorisers), independent verifiers |
| question answered | what waits for my signature or decision? what is missing for each item, and what follows from each option? |
| data sources | the ReviewItems in ReviewQueue this identity may handle (SAI 3.3 UX-005, OPS-002); registrations, Owner gate requests; authority transitions waiting for this governance key holder (S35-SEC-018) |
| primary action | list: [Open]; detail: after choosing one option, sign by the OD-31 method (per item, with an enrolled key; §V9.14) |
| secondary actions | group and filter by type, project and due time (browsing only); reject with a written reason (dangerous operation D4) |
| acceptance | the item count equals the number of ReviewItems this identity may handle; at most two options per item; **no batch approval**; W5 ≤ 2 clicks to the detail; a loading failure and a signing failure have different message keys and next steps (`inbox.error`, `inbox.sign_error`); an item that relies on a `SUSPECT` or `QUARANTINED` record shows `inbox.item_suspect` and cannot be signed until the record is released |

```text
Inbox (5)   group by: [type ▾]   browsing only; every item is signed on its own
 Verification authorisation (2)
  R-221  C-0012 register X-7 temperature sweep   missing: verification authorisation   due today 17:00  [Open]
 Owner gate (1)
  G-14   authorise CHARGE simulation for 2 h     missing: Owner decision               due tomorrow     [Open]
── Detail R-221 ──────────────────────────────────────────────────────────
 Missing: X-7 runs at temperatures outside E-0003 and needs a per-item verification authorisation
 Option A approve: run X-7 (zero cost); the result can separate H-31/H-32
 Option B reject: C-0012 uses X-9 instead; H-31/H-32 stays UNRESOLVED
 Signing follows OD-31. Until then the command-line signing tool for this type (verification
 authorisation) is not yet available, so this item cannot be signed yet; the system never signs
 for you and never approves automatically.
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `inbox.loading` | Loading the items waiting for you… | — |
| empty | `inbox.empty` | The inbox is empty; nothing waits for your signature or decision. | [Back to home] |
| error (loading) | `inbox.error` | The inbox could not be loaded ({error_class}, error {error_id}). No item was changed. | [Reload]; if it persists [Report a problem] (V4.30) |
| error (signing) | `inbox.sign_error` | The signature was not completed ({error_class}): {reason}. No signature was created; what you pasted is kept. | depending on the reason: [Paste again] or [Get new content to sign] (nonce expired or already used) |
| no permission | `inbox.forbidden_key` | This item must be signed with an enrolled {scope} key, which you do not hold. | reviewer key: show the review-key enroller; other purposes: state that enrolment per OD-31 is not yet available (§V4.0); [How to enrol] |
| suspect | `inbox.item_suspect` | This item relies on {record_id}, which is {status} (SUSPECT or QUARANTINED). It cannot be signed until the record is investigated and released. | [View investigation] (V4.31) |
| success | `inbox.signed` | Signed {item_id} (option {option}). Signature record {signature_id}. | [Next item] [View record] |

**Signing method (S35-UXP-015, S35-BEN-019, OD-31).** The product never holds private keys on the server and never signs for anyone (Appendix E §4: Automation never signs for the Owner). Until OD-31 is decided, the detail page shows only the hash of the content to sign and the steps to run on the holder's own computer; today (G7) only Causal Warrant Gate reviews have a command-line tool: `lab-brain review resolve <review_id> --key <key file> --outcome APPROVED|REJECTED --rationale <reason>` (`src/lab_brain/interfaces/review_cli.py`). Signing tools for other types (research envelopes, Owner gates, verification authorisations, quarantine decisions, authority transitions) are part of the OD-31 implementation; until then the screen states "the signing tool for this type is not yet available", the item stays pending, and it is not released by any other means. Once OD-31 chooses B, the detail page provides the content to sign (a copyable block and a download) and an 8-character short code (the first 8 hexadecimal characters of `content_sha256`); the holder signs with the signing helper (§V9.14) and pastes the signature back; the pasted signature is checked on submission, and a failure keeps the input and shows the specific error.

**Batch rule (S35-UXP-016)**: grouping, filtering and sorting change only the display. The screen has no "select all and approve"; the API refuses any approval request that contains more than one item; one signing action creates at most one signature; [Next item] only opens the next detail, where what is missing and the consequences are read again before signing. Authority transitions (S35-SEC-018) follow the same rule: each governance holder signs one transition record at a time with their own key.

### V4.12 Research envelopes (S35-UXP-017)

| Item | Content |
|---|---|
| for whom | the Owner (may revoke); researchers and laboratory heads (read-only, may propose) |
| question answered | what is the system authorised to do now, how much of it has been used, and when does it expire? |
| data sources | ResearchEnvelope, EnvelopeRevocation, consumption and reservations in the cost ledger; signature status of the envelope's signatures (S35-SEC-022) |
| primary action | Owner: [Revoke] (dangerous operation D2); everyone else: [Propose a new envelope] |
| secondary actions | view boundary details, view the campaigns using this envelope |
| acceptance | consumption and ceilings match the cost ledger; non-Owners do not see revocation and a direct submission gets 403; after revocation the next reservation is refused; an envelope whose signature is `SUSPECT` or `QUARANTINED` shows `envelope.suspect` and accepts no new reservation until it is released |

```text
Research envelope E-0003   active   AL2   expires 2027-01-31 (UTC+8)      [Revoke]
 Boundary: project P-2; mechanism families: scattering, absorption; capability: zero-cost analysis
 Money       0 / 0          Compute       3.2 / 10 hours (32%)
 Licensed simulation  not included        Registrations  14 / 50
 Campaigns using it: C-0012, C-0013
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `envelope.loading` | Loading research envelopes… | — |
| empty | `envelope.empty` | This project has no active research envelope; the system can only propose (AL1). | [Propose a new envelope] |
| error | `envelope.error` | Could not be loaded ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `envelope.forbidden` | Only the Owner can revoke or approve research envelopes. You can propose a new one. | [Propose a new envelope] |
| suspect | `envelope.suspect` | The signature of {envelope_id} is {status} (SUSPECT or QUARANTINED). No new reservation is accepted under it until the investigation releases it; consumption so far is kept as recorded. | [View investigation] (V4.31) |
| success | `envelope.revoked` | {envelope_id} revoked. Further reservations by {n} campaigns will be refused. | [View affected campaigns] |

### V4.13 Reports (S35-UXP-018)

| Item | Content |
|---|---|
| for whom | per permission: researchers, laboratory heads; external release only through an Owner-gated publication |
| question answered | what are this research's conclusions, evidence, uncertainties and limitations? |
| data sources | the 16 sections of Appendix F §2, all derived from canonical records; translations bound to the canonical hash (ASM-016) |
| primary action | [Generate report]; once generated [Export] |
| secondary actions | switch language, download the evidence bundle, share externally (dangerous operation D11, needs an Owner gate; offered only when every claim in the report meets S35-CWG-002) |
| acceptance | numbers, units, identifiers and state names are identical in both languages; the evidence-bundle hash list is correct; W7 ≤ 3 clicks; no share button when the report contains a claim that does not meet S35-CWG-002; a claim resting on a `QUARANTINED` record is shown with `report.claim_quarantined`, and a report containing one is not offered for external sharing |

```text
Report RP-3 (C-0012)   language [zh | EN]     [Export PDF/HTML] [Evidence bundle]
 1 Summary: result state INSUFFICIENT_VALIDATION; strongest claim CL-71 (stage 3)
 6 Observations: measurement M-551 2.31 ± 0.08 dB/cm (k=1) [measurement]
                 simulation S-17  2.05 ± 0.15 dB/cm (k=1) [simulation (model output)]
 13 Limitations: X-9 NOT_PERFORMED (needs licensed simulation)
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `report.generating` | Generating the bilingual report and evidence bundle… | you may leave this page; you will be notified when it finishes |
| empty | `report.empty` | This campaign has no report yet. | [Generate report] |
| error | `report.error` | The report was not generated ({error_class}): {reason}. Error code {error_id}. | [Retry] |
| no permission | `report.forbidden` | You may not read this report; external sharing needs the Owner's publication authorisation. | reading: show the project's administrator contact; external sharing: show the Owner (§V4.0) |
| quarantined claim | `report.claim_quarantined` | Claim {claim_id} rests on {record_id}, which is QUARANTINED. It is shown for the record only, is not counted as support, and this report cannot be shared externally until it is released. | [View investigation] (V4.31) |
| success | `report.ready` | Report {report_id} generated; evidence bundle hash {bundle_hash}. | [Export] |

### V4.14 Notifications (S35-UXP-019)

| Item | Content |
|---|---|
| for whom | every signed-in user |
| question answered | what new thing do I need to know about or handle? |
| data sources | new items, due reminders (24 hours and 1 hour before), campaign state changes, completed reports; authority transitions opened, held or committed (S35-SEC-018) |
| primary action | [Open] (click the notification) |
| secondary actions | mark all as read; notification settings (in-app always on; e-mail: immediate, daily digest, off) |
| acceptance | every event type creates an in-app notification; at most one daily digest per day; every e-mail has an unsubscribe; e-mails contain no research content |

```text
(bell 3) ▾
 ● R-221 due today 17:00                                10 minutes ago
 ● C-0012 entered "discriminating experiment"            1 hour ago
   Report RP-3 completed                                yesterday
 [Mark all as read]                         Notification settings ›
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `notify.loading` | Loading notifications… | — |
| empty | `notify.empty` | No new notifications. | — |
| error | `notify.error` | Notifications could not be loaded ({error_class}). | [Retry] |
| no permission | `notify.forbidden` | You no longer have permission to view the item this notification belongs to. | [Back to home] |
| success | `notify.settings_saved` | Changed to {mode}. | — |

### V4.15 Tools and simulator workers (S35-UXP-020, L3)

| Item | Content |
|---|---|
| for whom | simulation engineers (ADMIN may change settings; MEMBER sees only their projects' queues) |
| question answered | who occupies the licensed simulation tools? how long is the queue? which jobs failed, and can they be rerun? how much licence usage is left? |
| data sources | Job state (SAI 3.3 OPS-001), simulator worker records, licence reservations and fencing (ASM-005), seat time in the cost ledger |
| primary action | [Rerun] (dead-letter items) |
| secondary actions | view raw output, open the owning campaign. **There is no cancel or stop button**: stopping is done only by the Owner on the campaign detail page (D1a); cancellation by the creator follows OD-33 (D1b) |
| acceptance | occupancy and queue numbers match job state; a rerun keeps the idempotency key and the reservation and creates exactly one new attempt; neither the screen nor the API offers an action that cancels a queued job |

Simulator workers run under the non-human worker service identity (the Appendix E name); `w-01` in the wireframe below is a node identifier.

```text
Tools and simulator workers
 node   product  state    current job       queue  seat time today / ceiling
 w-01   CHARGE   busy     J-881 (C-0012)    2      1.4 / 4.0 hours
 w-02   MODE     offline  —                 0      0 / 2.0 hours
Dead letters (1)  J-870  CHARGE  licence server timed out 3 times        [Rerun]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `workers.loading` | Reading simulator workers and queues… | — |
| empty | `workers.empty` | No simulator worker is registered yet. Licensed simulation first needs the licensing decisions (SAI 3.4 D-02, D-04 to D-06). | [View deployment notes] |
| error | `workers.error` | Simulator worker status could not be read ({error_class}). | [Retry] [View system status] |
| no permission | `workers.forbidden` | Only an administrator can change simulator worker settings. | — |
| success | `workers.requeued` | {job_id} requeued (attempt {attempt}); usage was not charged twice. | [View job] |

### V4.16 System status (S35-UXP-021)

| Item | Content |
|---|---|
| for whom | every signed-in user (as today) |
| question answered | what in the system is unhealthy, and which of my work does it affect? |
| data sources | derived per SAI 3.3 UX-007: Capability.availability, external-source health checks, Job queue depth, ReviewQueue depth; freshness of the external authority checkpoint (S35-SEC-020) |
| primary action | [Check again] |
| secondary actions | view affected work, view check evidence |
| acceptance | every row maps to a source; after one Capability is disabled, the next check shows it unhealthy with the affected work; a checkpoint older than the freshness bound of S35-SEC-020 is shown as degraded with "authority transitions are paused" |

```text
System status   last checked 2026-12-13 18:05 (UTC+8)                 [Check again]
 ● Database               OK         18:05
 ● Language-model routing DEGRADED   18:05   local model timed out twice → affects C-0012 hypothesis generation
 ● ReviewQueue            OK         depth 5
 ● Authority checkpoint   OK         last anchored 18:01
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `status.loading` | Running health checks… | — |
| empty | `status.empty` | No health check has run yet. | [Check now] |
| error | `status.error` | The health check itself failed ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `status.forbidden_detail` | Only administrators see the details; you can see the overall status. | — |
| success | `status.ready` | (as above) | [View affected work] |

### V4.17 Domain management (S35-UXP-022)

| Item | Content |
|---|---|
| for whom | ADMIN |
| question answered | which domains are installed, at which version, did the install check pass, and what do they declare? |
| data sources | DomainPackRegistry, the declaration fields of ProductVertical (S35-DOM-004), install check results (S35-DOM-005) |
| primary action | [View install check] |
| secondary actions | view the unit vocabulary and evaluation fields; disable a domain (dangerous operation D9: removes it only as an option for new campaigns, deletes no data) |
| acceptance | a failed install check shows BLOCKED or UNSUPPORTED with the reason; the screen has no action that uploads or runs code |

```text
Domains
 domain                version  install check  unit vocabulary  campaigns
 silicon_photonics     1.4.0    ✓ passed       v1               12
 first_order_kinetics  0.1.0    BLOCKED        v1               0   reason: missing capability declaration tool.fit
 Domains are installed or removed only through the release process (Appendix G §2), not on this screen.
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `domains.loading` | Reading installed domains… | — |
| empty | `domains.empty` | No domain is installed. The generic path accepts no domain units (S35-DOM-003). | [View installation notes] |
| error | `domains.error` | Domain information could not be read ({error_class}). | [Retry] |
| no permission | `domains.forbidden` | Only administrators can view domain management. | [Back to home] |
| success | `domains.ready` | (list) | [View install check] |

### V4.18 Accounts and administration (S35-UXP-023)

| Item | Content |
|---|---|
| for whom | ADMIN |
| question answered | who can use the system and what can they do? are connections and egress settings correct? what security events happened recently? |
| data sources | accounts, projects, project_memberships, each project's administrator contact, governance identity enrolment (keys), API tokens, language-model connections and routing, each project's egress declaration (read-only; declared at `/projects/<id>/egress` by the member holding that project's LLM_EGRESS, G7), security audit records |
| primary action | [Invite member] |
| secondary actions | deactivate or reactivate (D5), change role (D6), revoke API token (D7), change language-model connections and routing (D8), open a project and name its first OWNER, archive a project (D10), grant, change or remove project memberships (D12), name a project's administrator contact (display only) |
| acceptance | the role menu has only ADMIN and MEMBER; governance identities are on a separate tab and do not change account roles; a MEMBER gets 403; an ADMIN cannot grant themselves a membership; naming an administrator contact changes no membership, scope or role; this screen cannot change a project's egress declaration; the governance identity tab is read-only for authority classes: enrolling, rotating or revoking governance and recovery credentials is done only by threshold authority transitions (S35-SEC-018, §V9.16), never by an account role |

```text
Administration › Accounts   [Accounts] [Projects and members] [Governance identities] [API tokens] [Language models] [Security events]
 name       e-mail             role     state    MFA   last sign-in       [Invite member]
 A. Wang    wang@lab.example   ADMIN    ACTIVE   ✓     today 09:12
 D. Chen    chen@lab.example   MEMBER   ACTIVE   ✓     yesterday
 Roles are only ADMIN and MEMBER. Governance identities such as reviewers and authorisers are on the "Governance identities" tab.
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `admin.loading` | Loading accounts… | — |
| empty | `admin.empty` | You are the only administrator. Members appear here after you invite them. | [Invite member] |
| error | `admin.error` | The change was not completed ({error_class}): {reason}. The account was not modified. | [Retry] |
| no permission | `admin.forbidden` | Only an ADMIN can manage accounts. | [Back to home] |
| success | `admin.role_changed` | {name} changed to {role}; all of that account's sessions and API tokens were revoked. | [View security events] |

### V4.19 Sign-in (S35-UXP-032)

| Item | Content |
|---|---|
| for whom | every user |
| question answered | how do I get into the workspace, and why can I not get in? |
| data sources | local accounts and OIDC configuration (S35-BEN-009); failure lockout state (S35-BEN-007, keeping G7 `accounts/service.py:60-61`: 5 failures lock for 15 minutes) |
| primary action | [Sign in] |
| secondary actions | [Sign in with organisation account] (OIDC, shown only once an administrator configures it); [Forgot password] (V4.21) |
| acceptance | no JavaScript needed; an unknown account and a wrong password show the same message and the same response code; a locked account shows the unlock time; an Owner or governance identity without MFA can only reach V4.20 after signing in |

```text
┌ LIB ─────────────────────────────────────────┐
│ E-mail   [                        ]           │
│ Password [                        ]           │
│                              [Sign in]        │
│ [Sign in with organisation account]  Forgot password? │
└──────────────────────────────────────────────┘
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page returned complete by the server (the no-JavaScript variant has no loading state) | — |
| empty | `signin.form` | Enter your e-mail and password. | [Sign in] |
| error | `signin.failed` | The e-mail or password is not correct. | [Retry] [Forgot password] |
| no permission | `signin.locked` | Too many failed sign-ins; you can try again after {unlock_at}. | [Forgot password] |
| success | `signin.ok` | (redirect to home, or to MFA verification V4.20) | — |

### V4.20 MFA enrolment and verification (S35-UXP-032)

| Item | Content |
|---|---|
| for whom | every user; mandatory for the Owner and for identities holding governance keys (S35-BEN-009) |
| question answered | how do I add a second factor? what if I do not have my phone? |
| data sources | the account's MFA state; the TOTP secret is shown only once, at enrolment (RFC 6238) |
| primary action | enrolment: [Confirm and enable]; verification: [Verify] |
| secondary actions | [Use a recovery code]; [Download recovery codes] (only at enrolment) |
| acceptance | no JavaScript needed (the QR code is an SVG produced by the server, with the secret for manual entry); enabling needs one correct 6-digit code and the "I have saved my recovery codes" box ticked; each recovery code works only once |

```text
Enable two-step verification
 1 Scan with an authenticator app: [QR code]   cannot scan? enter: JBSW Y3DP EHPK 3PXP
 2 Enter the 6 digits the app shows: [      ]
 3 Recovery codes (shown only this once): 8 codes   [Download recovery codes]
   [ ] I have saved my recovery codes
                                         [Confirm and enable]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `mfa.required` | Your identity needs two-step verification to continue. | [Start enrolment] |
| error | `mfa.code_invalid` | The code is not correct or has expired. Enter the 6 digits the app shows now. | [Retry] [Use a recovery code] |
| no permission | `mfa.locked` | Too many failed verifications; you can try again after {unlock_at}. | [Contact an administrator] |
| success | `mfa.enabled` | Two-step verification is enabled. {n} recovery codes left. | [Back to home] |

### V4.21 Password reset (S35-UXP-032)

| Item | Content |
|---|---|
| for whom | users of local accounts (OIDC accounts are handled by the identity provider) |
| question answered | how do I get back in when I forget my password? |
| data sources | reset requests (single use, expire after 30 minutes) |
| primary action | request page: [Send reset link]; reset page: [Set new password] |
| secondary actions | [Back to sign-in] |
| acceptance | the request page shows the same sentence whether or not the account exists; a link used a second time or expired is refused; a reset revokes all of the account's sessions and API tokens (S35-BEN-008, keeping G7 `accounts/service.py:670`) |

```text
Reset password
 E-mail [                        ]        [Send reset link]
 ── after the e-mail arrives ──
 New password [            ]  repeat [            ]   [Set new password]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `reset.request` | Enter your e-mail. If the account exists, we send a reset link. | [Send reset link] |
| error | `reset.link_invalid` | This reset link has been used or has expired. | [Request again] |
| no permission | `reset.oidc_account` | This account signs in through your organisation; reset the password in your organisation's system. | [Sign in with organisation account] |
| success | `reset.done` | New password set; every device has been signed out. | [Sign in] |

### V4.22 Keys and authority status (S35-UXP-033)

| Item | Content |
|---|---|
| for whom | the Owner, governance custodians, suspension-credential holders, authorisers and independent verifiers (the key holders of Appendix E §1 and §1.1); the authority status block is read-only and shown to these holders and to ADMINs |
| question answered | which keys do I hold and what may each sign? what is the deployment's current authority state: epoch, threshold, custodians, pending transitions, holds and checkpoint freshness? how do I enrol or revoke a key? |
| data sources | key enrolment and revocation records (keeping the keygen, enrol, revoke and keys pattern of G7 `interfaces/review_cli.py`); the committed trust-root record and its epoch history (S35-SEC-009, S35-SEC-018); pending authority transitions with their notice periods and holds (S35-SEC-018, S35-SEC-019); the external checkpoint log's last anchored epoch and time (S35-SEC-020); signature status dimensions (S35-SEC-022); the investigation register (S35-SEC-023) |
| primary action | [Submit enrolment request] (purpose keys of Appendix E §1 only) |
| secondary actions | [Revoke] own purpose key (dangerous operation D15); [View command-line steps]; for authority transitions only [View offline steps] (§V9.16) and, for a pending transition, [View the payload to sign], which shows the payload hash and its 8-character short code for an offline signature or hold (the short code is a transport check only, never a verification of the content: V4.32); the screen never signs and never commits a transition |
| acceptance | private keys are never uploaded: the screen accepts only a public key and a server challenge signed with the private key (proof of possession); an enrolment takes effect only when the enroller of that purpose in Appendix E §1.8 signs it (reviewer keys: the review-key enroller pinned by the deployment, G7 `review_cli.py` enrol, unchanged), an Owner-signed enrolment only after its 24-hour notice without an unresolved hold, and every enrolment is announced to the custodians' registered channels (S35-SEC-031; answers LIB-C8 M-2); a request whose content looks like a private key (PEM private-key header) is refused and not logged; the authority status block shows exactly the committed epoch, k and n, the custodians by name, the ACTIVE, SUSPENDED, ROTATED or REVOKED state of every authority key, every pending transition with its time left and holds, and the checkpoint's last anchored time; no control on this screen, for any account role, can add, replace, reinstate or remove an Owner key, a governance key or a suspension credential, change the threshold, lift a suspension or resolve a hold |

```text
Keys and authority status
── Authority status (read-only; S35-SEC-009 to S35-SEC-024) ──
 Epoch 2 (committed 2026-12-01, record 5d1c…e07a)   threshold 2 of 3 governance keys
 Owner signing key  O-02  ACTIVE   (rotated from O-01 at epoch 2)   genesis fingerprint 3f9a…c21e (check against paper)
 Governance keys    G-1 ACTIVE (custodian: A. Wang)  G-2 ACTIVE (custodian: L. Lin)  G-3 ACTIVE (custodian: M. Hsu)
 Suspension credentials  S-1 ACTIVE (institution custodian)   per OD-41
 Pending transitions  T-7 rotation of G-3 → G-3'   signed by G-1, G-2   time left 41 h 12 min   holds: none
 External checkpoint  last anchored epoch 2 at 18:01 (4 minutes ago)   ● fresh
── My purpose keys ──
 key   purpose (scope)                         state                 enroller   created
 K-07  verification authorisation (project A)  active                K-01       2026-12-02   [Revoke]
 K-09  independent review (project A)          awaiting enroller     —          today
── Enrol a new key ──
 1 Generate the key on your own computer: lab-brain review keygen --out <file>
 2 Paste the public key: [                                        ]
 3 Sign this challenge with the private key and paste the signature: challenge 7c1e…  [                ]
                                                 [Submit enrolment request]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `keys.empty` | You hold no enrolled keys. Only identities that sign reviews or authorisations need keys. | [View command-line steps] |
| error | `keys.proof_invalid` | The challenge signature did not verify; the enrolment request was not submitted. Check that you used the same private key. | [Retry] |
| no permission | `keys.forbidden` | Your identity may not hold a key for this purpose. | reviewer keys: show the review-key enroller; other purposes per OD-31, stated as not yet available until decided (§V4.0) |
| suspect | `authority.suspect_explained` | Records signed by {key_id} between {start} and {end} are SUSPECT: the key was reported compromised at epoch {epoch}. Their signatures are still mathematically valid, but they are not trusted as authorisation until an independent reviewer and the Owner ratify each one. Nothing has been deleted or changed. | [Open investigation register] (V4.31) |
| success | `keys.requested` | Enrolment request for {key_id} submitted; it takes effect once the enroller signs it. | [View status] |

**Authority status block (S35-UXP-033, S35-SEC-009 to S35-SEC-024).** Display only, never an action. It shows the committed epoch and its record hash, the threshold k of n and the custodians named in the committed trust-root record, the Owner signing key and every governance key and suspension credential with its state (ACTIVE, SUSPENDED, ROTATED or REVOKED), the creation date with a rotation warning after 24 months (Owner key) or 36 months (governance keys), the genesis fingerprint of the trust root (for the Owner and custodians to compare with paper), every pending authority transition with its type, the signatures collected so far, the time left in its notice period and every hold, and the external checkpoint log's last anchored epoch and time with its freshness against the 15-minute bound. Before OD-43 the block states "No governance keys: authority transitions are not possible; a lost Owner key leaves the deployment suspended until controlled reconstruction", and before OD-44 "No external checkpoint log: authority transitions are not offered". When the Owner key is SUSPENDED a top banner reads "Owner key suspended by {holder class} until {end} at the latest: Owner gates, research envelopes and quarantine decisions cannot be signed for now; Owner stop and envelope revocation remain available through your account session; the governance threshold can confirm, lift or replace earlier", message key `keys.owner_suspended`; a suspension the Owner key placed on itself reads "until the governance threshold lifts it" instead of the end time. While an investigation stays open after a bounded suspension ended, a banner reads "Investigation open: consequential actions need a second, independent authorisation until the governance threshold closes it", message key `authority.dual_control` (S35-SEC-028). When the checkpoint is stale, the block shows "Checkpoint not confirmed for {minutes} minutes: only read-only and narrowing actions are available", message key `authority.checkpoint_stale`. During authority reconstruction the banner of §V4.1 is shown. The screen has no action that appoints or adds an Owner, recovers a key, enrols a governance key, lifts a suspension or resolves a hold; an ADMIN has none either.

### V4.23 Dataset list and detail (S35-UXP-034)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads |
| question answered | which data does this project hold? where does each come from, who uses it, does it have problems or is it quarantined? |
| data sources | import records and raw-file hashes (SAI 3.3 UX-004); row correction records; the campaigns and claims using the dataset; quarantine proposals and Owner quarantine events (G7 `migrations/002f_…`, `012t_owner_quarantine.sql`); the compromise quarantine flag of S35-SEC-023 |
| primary action | list: [Open]; detail: [Download raw file] |
| secondary actions | [Propose quarantine] (dangerous operation D13a); [View corrections] |
| acceptance | the raw-file hash equals the one at import; corrections are ordered by time and the original row is unchanged; a researcher's quarantine creates only a proposal and changes no claim state; the screen has no "lift quarantine" action |

```text
Dataset DS-0031  mzi_temp_sweep.csv   sha256 4b2e…  1,240 rows (12 excluded)
 Units: nm, °C, dB   Conditions: TE, near 1550 nm
 Used by: C-0012 (claims CL-88, CL-91)
 Quarantine: none   [Propose quarantine]
 Corrections: R-3 2026-12-11 unit mW → dBm (A. Wang)  …
                                             [Download raw file]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `datasets.empty` | This project has no data yet. | [Import data] |
| error | `datasets.error` | The dataset could not be read ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `datasets.forbidden` | This dataset was not found, or you are not a member of its project. | [Back to projects] (answers 404, revealing nothing about existence) |
| success | `datasets.quarantine_proposed` | Quarantine of {dataset_id} proposed; it waits for the Owner's decision, and until then the data and claims are unchanged. | [View proposal] |

### V4.24 Hypothesis detail (S35-UXP-035)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads, independent verifiers |
| question answered | what mechanism does this hypothesis state? what result would refute it? which competing explanations can it be told apart from? |
| data sources | the Hypothesis record and its epistemic-stage history; mechanism identity (content hash); discriminability judgements and experiment-set versions (Appendix S); supporting and refuting evidence |
| primary action | [View experiments that can separate it] (to V4.25) |
| secondary actions | [View evidence graph] (V4.29); [View stage history] |
| acceptance | the mechanism identity equals the record's content hash; every pair of competing explanations shows one of DISTINGUISHABLE, INDISTINGUISHABLE or UNRESOLVED with the experiment-set version; no support is shown as a percentage |

```text
H-31  thermo-optic coefficient drift   TESTABLE_HYPOTHESIS (since 2026-12-10)   mechanism identity 9a0d…
 Prediction: resonance red-shifts 0.8 ± 0.1 nm (k=2) per 10 °C rise
 Falsification condition: shift < 0.3 nm over the range of X-7
 support 3 · refute 1
 competing explanation   discriminability   experiment set
  H-32 stress             UNRESOLVED         ES-4
  H-35 carrier effect     DISTINGUISHABLE    ES-4
                                     [View experiments that can separate it]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `hypothesis.no_rivals` | There are no competing explanations yet, so there is no discriminability judgement. | [Back to campaign] |
| error | `hypothesis.error` | The hypothesis could not be read ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `hypothesis.not_found` | This hypothesis was not found. | [Back to project] |
| success | `hypothesis.ready` | {hypothesis_id}: {stage}. | [View experiments that can separate it] |

### V4.25 Choose and register the next experiment (W6, S35-UXP-036)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads |
| question answered | which next experiment best tells right from wrong? what will it cost? can I register it directly, or must I ask for authorisation first? |
| data sources | candidate discriminating experiments and the pairs they can separate (Appendix S); estimated cost; research envelope and autonomy level (Appendix E §2, §3); registrations (S35-REG-002, S35-REG-003) |
| primary action | step 1 [Choose] → step 2 [Register] or [Request authorisation] |
| secondary actions | [Compare two candidates]; [Back to hypothesis] |
| acceptance | at most 3 clicks over the three steps (signing and confirmations excluded); inside the envelope and autonomy level the registration is made automatically and its identifier is shown; outside them only one ReviewItem for the authoriser is created and nothing is registered; the content shown on the choice page equals the registration record |

```text
Step 1 view candidates (C-0012)
 X-7  temperature sweep 20–80 °C   separates H-31/H-32   est. 0, 0.5 h compute       in scope        [Choose]
 X-9  polarisation rotation        separates H-31/H-35   est. 1.2 h licensed simulation  needs authorisation  [Choose]
Step 2 chose X-7: content to be registered (prediction, decision rule, stopping condition)……
 within research envelope E-0003 and autonomy level AL2
Step 3                                               [Register]
 Registered REG-0441.
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `next.registering` | Registering (asynchronous block; the no-JavaScript variant redirects with 303 to the progress page V4.28). | — |
| empty | `next.no_candidates` | No experiment can currently separate the remaining pairs. You can widen the experiment set or reframe the question. | [View reframing] |
| error | `next.error` | The registration was not completed ({error_class}): {reason}. Nothing was registered. | [Retry] |
| no permission | `next.needs_authorisation` | X-9 is outside research envelope E-0003; an authorisation request was sent to {authoriser} and nothing was registered. | [View inbox item] |
| success | `next.registered` | Registered {registration_id}. | [Back to campaign] |

### V4.26 Search results page (S35-UXP-037)

| Item | Content |
|---|---|
| for whom | every signed-in user |
| question answered | where is what I am looking for? |
| data sources | global search (S35-UXP-003), only records the user may read |
| primary action | open a result |
| secondary actions | type filter; [View all] (that type, paginated) |
| acceptance | the query, type filter and pagination cursor are in the URL; results the user may not read are absent exactly like non-existent ones; paging through gives no duplicates and no omissions |

```text
Search "thermo-optic"  type: [all ▾]
 Claims (2)      CL-88 thermo-optic drift explains the shift of X   project A · 2 hours ago
 Hypotheses (1)  H-31 thermo-optic coefficient drift                project A · 3 days ago
 Reports (1)     R-221 C-0012 interim report                        project A · yesterday   [View all]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `search.empty` | Nothing found for "{query}". Identifiers must be complete, for example C-0012. | [Clear search] |
| error | `search.error` | The search did not complete ({error_class}). Error code {error_id}. | [Retry] |
| no permission | `search.not_found` | Nothing found for "{query}". | [Clear search] |
| success | `search.ready` | {n} results, grouped by type. | open a result |

### V4.27 Personal settings (S35-UXP-038)

| Item | Content |
|---|---|
| for whom | every signed-in user |
| question answered | what are my language, time zone, notification and security settings? where am I signed in? |
| data sources | account settings; session list; own API tokens; MFA state; governance keys (V4.22) |
| primary action | [Save settings] |
| secondary actions | [Sign out other sessions]; [Regenerate recovery codes] (needs re-authentication); [Manage API tokens]; [Governance keys] |
| acceptance | changing the time zone changes only the display and exports stay in UTC; after a language change every text on the same page uses the other language's keys; other sessions get 401 after being signed out |

```text
Personal settings
 Display name [A. Wang     ]   language ( ) zh-TW (•) English   time zone [Asia/Taipei ▾]
 Notifications: e-mail ( ) immediate (•) daily digest ( ) off
 Two-step verification: enabled (6 recovery codes left)  [Regenerate recovery codes]
 Sessions: this device; another laptop (2 hours ago)  [Sign out other sessions]
                                                    [Save settings]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `settings.defaults` | Using the defaults: zh-TW, the deployment's time zone, daily digest. | [Save settings] |
| error | `settings.error` | Settings were not saved ({error_class}): {reason}. | [Retry] |
| no permission | `settings.reauth` | Re-authenticate before regenerating recovery codes. | [Re-authenticate] |
| success | `settings.saved` | Saved. | — |

### V4.28 Long-running job progress page (S35-UXP-039, S35-FEN-011)

| Item | Content |
|---|---|
| for whom | whoever submitted the long-running job; project members |
| question answered | how far has my job got? what has it cost? is it finished? |
| data sources | Job state (SAI 3.3 OPS-001); used and reserved amounts in the cost ledger |
| primary action | when finished: [View result] |
| secondary actions | [Back to campaign] |
| acceptance | after submission the server answers 303 to this page; the no-JavaScript variant refreshes every 10 seconds (`<meta http-equiv="refresh">`); the JavaScript variant (per OD-24) polls every 5 seconds; **there is no cancel or stop action**: stopping a campaign is done only by the Owner (D1a), and cancellation by the creator follows OD-33 |

```text
J-881  CHARGE simulation (C-0012)   step 3 / 5: solving
 elapsed 00:42   cost used 0.7 / reserved 2.0 hours of licence usage
 recent events: 11:02 mesh done · 11:05 solving started
 This page updates every 10 seconds. To stop the campaign, contact the Owner.
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | `progress.running` | Step {step} / {total}: {step_name}. This page updates every 10 seconds. | — |
| empty | `progress.queued` | The job is queued; {n} jobs are ahead of it. | [Back to campaign] |
| error | `progress.failed` | The job failed at "{step_name}" ({error_class}). It can be retried from the failed step. | [Retry] (reuses the idempotency key) |
| no permission | `progress.forbidden` | This job was not found, or you are not a member of its project. | [Back to home] |
| success | `progress.done` | Finished. | [View result] |

### V4.29 Evidence graph (S35-UXP-040)

| Item | Content |
|---|---|
| for whom | researchers, laboratory heads, independent verifiers |
| question answered | which evidence does this claim rest on? which evidence refutes it? where does the evidence come from? |
| data sources | claim events, evidence, provenance (append-only, S35-EVI-001) |
| primary action | select a node to view its neighbourhood |
| secondary actions | [Switch to table]; [Export (CSV)] |
| acceptance | no-JavaScript variant: a paginated table by default; selecting a node shows a server-generated neighbourhood SVG (depth ≤ 2, ≤ 200 nodes) in which every node links to its own neighbourhood; navigable with Tab and Enter only; the JavaScript variant (per OD-24) adds zoom, pan and whole-graph selection; both variants have the same node and edge sets; a `SUSPECT` or `QUARANTINED` node carries its label (§V4.31) |

```text
Evidence graph: CL-88 (table view, page 1 / 4)
 node        type          relation        source
 EV-120      measurement   supports CL-88  DS-0031 rows 3–40
 EV-131      simulation    supports CL-88  J-881 (model output)
 EV-140      literature    refutes CL-88   DOI 10.xxxx/…
 ── neighbourhood (depth 2, server SVG) ──
   [DS-0031]──supports──>[EV-120]──supports──>[CL-88]<──refutes──[EV-140]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page; only whole-graph drawing in the JavaScript variant has a skeleton | — |
| empty | `graph.empty` | This claim has no evidence yet. | [View campaign] |
| error | `graph.error` | The evidence graph could not be produced ({error_class}). The table view still works. | [Switch to table] |
| no permission | `graph.not_found` | This claim was not found. | [Back to project] |
| success | `graph.ready` | {claim_id}: {n} nodes, {m} edges. | select a node |

### V4.30 Help and problem reports (S35-UXP-041)

| Item | Content |
|---|---|
| for whom | every signed-in user; screens before sign-in (V4.19 to V4.21) link only to the public help pages |
| question answered | how is this screen used? when something goes wrong, whom do I tell and what is sent? |
| data sources | bilingual help pages served by the deployment itself (one page per screen card, with the same keys as the MessageCatalog); the `error_id`, page type and time of a problem report |
| primary action | help page: [Back to the screen]; report form: [Send report] |
| secondary actions | search help; the `error_id` is filled in automatically when opened from an error or no-permission state |
| acceptance | every card has a help page that answers 200 with no external resources; a preview lists every field to be sent before submission; reports go only to the deployment's active ADMINs; no research content, form content or diagnostics are included; there is no route that sends to an external address (S35-UXP-041) |

```text
Report a problem
 You are on: claims and evidence (CL-88)   error code err_7Q2M (filled in)
 What happened: [                                              ]
 Will be sent: page type, error code, time, your description, your account name
 Will not be sent: research data, form content, diagnostics
 Recipients: this deployment's administrators (ADMIN)
                                       [Cancel]  [Send report]
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `help.empty` | Help for this screen is not written yet. You can report a problem. | [Report a problem] |
| error | `help.report_error` | The report was not sent ({error_class}). What you wrote is still here. Error code {error_id}. | [Send again] |
| no permission | `help.forbidden` | Sign in to report a problem; help pages need no sign-in. | [Sign in] |
| success | `help.reported` | Report {report_id} sent to this deployment's administrators. | [Back to the screen] |

### V4.31 SUSPECT-record investigation (S35-UXP-042)

Added in candidate.8 (LIB-FINAL F-1, Chief Auditor 2026-12-14 §6). This card is the user-facing side of S35-SEC-022 and S35-SEC-023; it shows what a compromise affects and never decides anything itself.

| Item | Content |
|---|---|
| for whom | the Owner, enrolled independent reviewers, governance custodians, and the members of the affected projects (read-only, limited to projects they belong to) |
| question answered | which key was compromised, over which period, which records were signed in that period, what depends on them, what is QUARANTINED, and what must happen before each record is released? |
| data sources | the investigation register (S35-SEC-023): the compromised key, the affected period (from the declared earliest exposure, or the key's activation when none is declared, to the moment the key stopped counting), each affected record with its five verification results of S35-SEC-022 (signature validity, authorisation at signing time, current key status, compromise status, evidence eligibility), the dependent records computed transitively, and every ratification or repudiation already recorded |
| primary action | [View offline steps] for the selected record (the ratify or repudiate payload hash and short code, per OD-31) |
| secondary actions | expand the dependent tree; filter by record type (envelope, registration, run, evidence item, belief event, claim transition, publication authorisation, authority transition); open the record in its own screen |
| acceptance | the list equals the investigation register; each record shows all five results as separate columns, never one merged badge; the screen has no ratify, repudiate or release button and the route scan finds no browser endpoint that does so; quarantine changes no claim state and no record bytes; nothing is released in bulk; a release signed by the Owner alone, or reviewed by a reviewer who signed an affected record, is shown as refused with its reason |

```text
Investigation INV-3   key O-01 (Owner signing key)   compromise reported at epoch 3
 Affected period: 2026-12-04 09:00 → 2026-12-06 14:20 (UTC+8)   records 4   dependents 11
 record   type                 signature  authorised  key status  compromise  eligibility
 E-0007   research envelope    VALID      yes         REVOKED     SUSPECT     QUARANTINED
 REG-0450 registration         VALID      yes         REVOKED     SUSPECT     QUARANTINED
 EV-212   evidence admission   VALID      yes         REVOKED     SUSPECT     QUARANTINED   ▸ 6 dependents
 CL-93    CONFIRMED transition VALID      yes         REVOKED     SUSPECT     QUARANTINED
 Release of a record needs: an enrolled independent reviewer who signed none of these records,
 a valid Owner key, and for CL-93 the Causal Warrant Gate again. Signed offline only.
                                              [View offline steps]
```

Label texts used on other cards (§V4.0): `SUSPECT` — "Signed by a key reported compromised; kept as recorded and not relied on until reviewed"; `QUARANTINED` — "Held out of every consequential decision until an independent review releases it". An action refused because it relies on such a record shows `authority.suspect_explained` (V4.22) instead of a bare refusal.

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `investigation.empty` | No compromise investigation is open. Every signature in your projects is counted normally. | [Back to home] |
| error | `investigation.error` | The investigation register could not be read ({error_class}). Error code {error_id}. Nothing has been released. | [Retry] |
| no permission | `investigation.not_found` | This investigation was not found, or none of its records belongs to your projects. | [Back to home] |
| success | `investigation.ready` | Investigation {investigation_id}: {n} affected records, {m} dependents, {r} released. | [View offline steps] |

---

### V4.32 Offline steps for an authority action (S35-UXP-043)

Every "[View offline steps]" link of the product (V4.22, V4.31, the stale-checkpoint and suspension banners) opens this card for the transition or action at hand. The card informs; it never signs, resolves, lifts or commits, and it offers no button that does.

| Item | Content |
|---|---|
| for whom | governance custodians, suspension-credential holders and the Owner (Appendix E §1); read-only for ADMINs |
| question answered | what exactly am I asked to sign or hold, how do I verify it independently, and what must I refuse? |
| data sources | the pending transition's decoded difference (S35-SEC-018), the registered channels of the committed identity records (S35-SEC-025), the bounds of S35-SEC-028 and S35-SEC-029, the custodian's own checkpoint copy (S35-SEC-020) |
| primary action | none in the product; the steps are done in the offline tool |
| secondary actions | [Copy the payload hash]; [Download the payload] for the offline tool |
| acceptance | for a transition the card lists every added, removed or re-purposed key with its full 64-character fingerprint, purpose and holder, and every changed identity-record field; it names the registered channels to use by their identifiers and states that a contact in the request, a message or this product must not be used; it states that the 8-character short code only checks that the right payload was downloaded; for a suspension holder it shows the remaining bound (time left of a bounded suspension, whether the credential has used its suspension in the last 30 days, whether it already held this transition); a route scan finds no endpoint behind this card that signs, resolves, lifts or commits |

```text
Offline steps — transition T-9 (Owner key recovery R2, epoch 4 → 5)
 Added key   O-03  purpose: Owner signing  holder: P. Chen  fingerprint 9b41 07ce … (64 characters, shown in full)
 Removed     O-02  → REVOKED
 Notice      7 days (one verification remote)   time left 6 d 20 h   holds: none
 1 Download the payload and open it in your offline tool; check epoch 4 and record 5d1c… against your checkpoint copy.
 2 Call P. Chen on a registered channel of the identity record (institutional phone ID-PC-1 or office ID-PC-2).
   Never use a phone number, address or link in the request, an e-mail or this product.
 3 Ask P. Chen to read the full fingerprint from their own device; compare all 64 characters with the tool.
   The short code 9b4107ce only shows you downloaded the right payload; it is not a verification.
 4 If everything matches, sign with your verification statement; otherwise refuse and file a mismatch report.
 5 If you doubt the request, file one hold; the threshold resolves it.
```

| State | Message key | Text | Next step |
|---|---|---|---|
| loading | — | synchronous page, no loading state | — |
| empty | `offline.none_pending` | No authority action is pending for you. | [View authority status] (V4.22) |
| error | `offline.payload_unavailable` | The payload of this transition could not be loaded; do not sign from memory or from a message. | [Retry] |
| no permission | `offline.forbidden` | Only the Owner, custodians and suspension-credential holders see these steps. | — |
| success | `offline.ready` | The payload is ready for your offline tool. Verify through a registered channel before you sign. | [Download the payload] |

## V5 Dangerous operations (S35-UXP-024)

Each row is one e2e case, named `T-S35-UXP-024` plus the row number (for example `T-S35-UXP-024/D1a`). Shared rules:

- The **consequence preview** states actual numbers, never "may affect".
- **Confirmation methods**: "type the name" asks the user to type the target identifier; "re-authenticate" asks for the password again, or SSO plus MFA, when the user has not authenticated in the last 5 minutes (S35-BEN-008); "sign" means an enrolled key, by the method of OD-31 (S35-BEN-019, S35-UXP-016).
- When an operation **cannot be undone**, the dialog title starts with "Cannot be undone", uses the danger style, and the button names the action (for example [Revoke E-0003]), never "OK".
- On completion one result line and [View record] are shown; the record goes to the security audit record (S35-BEN-014) or to research evidence, according to the operation.
- Cancelling a dialog changes no state.

**Stop and cancel are two rows (answers LIB-R2 item 6).** Appendix E §7 lets only the Owner stop a campaign (S35-SEC-006). D1a is therefore the only stop; D1b is only a request asking the Owner to stop, and is not offered before OD-33 is decided. Throughout this appendix, for campaigns, "stop" means only D1a and "cancel" means only D1b (the [Cancel] of a dialog only closes the dialog and changes no state); the tool, progress and queue screens have no cancel or stop button of their own.

**Why D1a needs a single confirmation.** Stopping is a safe-direction action: it spends nothing and widens no authorisation, while a delayed stop may keep spending or writing. D1a therefore asks neither for the identifier nor for re-authentication (in an emergency each extra step is another minute lost), but it **relaxes no governance**: it is still Owner-only (Appendix E §7 unchanged); the Owner's session already requires MFA (S35-BEN-009) and the idle timeout is unchanged (S35-BEN-008); the full consequence preview, the cannot-be-undone label and the record remain. Appendix E does not prescribe how a stop is confirmed; the "type the identifier plus re-authenticate" of the round-1 draft was this appendix's own addition, so a single confirmation changes no existing statement.

**Owner stop and revocation do not need the signing key (answers LIB-C8 M-7).** D1a and D2 are narrowing actions (S35-SEC-032): each is accepted either signed by the Owner signing key or through the Owner-bound account session, the account named for the Owner in the committed identity record, with MFA (S35-BEN-009) and, for D2, re-authentication. Neither needs a signing key, both remain available while the Owner key is suspended or the checkpoint is stale (PC-09), and neither widens any authority; an ADMIN or MEMBER session can do neither.

**Irreversible decisions during an investigation (candidate.10, answers LIB-C9 M-B).** While an investigation of the Owner key is open, D13b and every other decision that cannot be undone and is not a narrowing action count as consequential operations: each needs a second authorisation from a person other than the Owner whose key qualifies under S35-SEC-034 (whatever its enroller, the Owner signing key, the pinned review-key enroller or the G0 verification-authorization trust root, a key qualifies only if its enrolment entered the external checkpoint log at least 30 days before the investigation; candidate.11, LIB-C10 M-1). D1a and D2 stay available without a second authorisation.

**Quarantine is two rows (answers LIB-R2 item 2).** G7 `migrations/002f_external_snapshot_quarantine_is_decided_by_the_owner.sql` and `012t_owner_quarantine.sql` state that quarantine is decided by the Owner, is append-only and irreversible, and has no lifting, because any writer could otherwise use quarantine for a denial-of-service attack on beliefs. Project members may therefore only propose (D13a); the Owner decides and signs at an Owner gate (D13b); this appendix has no lifting of a data quarantine. The compromise quarantine of S35-SEC-023 is a different flag: it is set by a compromise investigation and released per record only by the independent review of §V4.31, never from a screen.

**Archiving projects and removing members only by ADMIN (answers LIB-R3 item 1).** Per G7 `accounts/projects.py` (§V2.1), opening projects, memberships and sensitivity levels are decided only by an active ADMIN, and a project OWNER membership holds only LLM_EGRESS. D10 and D12 are therefore limited to an active ADMIN; the "project manager" of the round-2 draft is defined neither in Appendix E nor in G7 and was removed (a tightening). Letting a project OWNER manage members or archive the project waits for OD-40 (S35-ISSUE-36) and an S35-GOV-009 relaxation review.

**External sharing only for claims meeting S35-CWG-002 (answers LIB-R3 item 16).** Appendix E §4 limits publication to claims meeting S35-CWG-002 (signed Causal Warrant Gate review plus the external Owner gate). The consequence preview of D11 lists every claim in the report or evidence bundle and whether it meets the rule; if any does not, or rests on a `QUARANTINED` record (S35-SEC-023), the preview lists those claims, the screen has **no share button**, the API answers 403 `POLICY_BLOCK`, and no publication record is created.

**Language-model connections and egress declarations (self-check correction).** D8 changes only the deployment-level language-model connections and routing. A project's egress declaration (G7 `/projects/<id>/egress`) is made by the member holding that project's LLM_EGRESS; this appendix does not change its rules and an ADMIN cannot change it through D8. The round-2 draft let an ADMIN change the egress policy, which contradicted G7; this was corrected (a tightening).

**Authority keys are not dangerous operations of this table.** The Owner signing key, governance keys and suspension credentials are changed only by the authority transitions of Appendix E §1.1 (S35-SEC-010, S35-SEC-011, S35-SEC-018), signed offline (§V9.16); no row below, and no screen, revokes, replaces or reinstates them. D15 covers only the purpose keys of Appendix E §1 (reviewer, authoriser and verifier keys).

| Row | Operation | Who | Consequence preview | Confirmation | Undoable? | Record |
|---|---|---|---|---|---|---|
| D1a | stop a campaign (Owner stop; releases queued jobs and reservations) | Owner | running jobs, cost spent, cost reserved (to be released), registrations affected; the campaign becomes `CLOSED_STOPPED` | single confirmation (button [Stop C-0012]) | cannot be undone (only a new campaign) | Owner stop record (Appendix A, Appendix E §7) |
| D1b | creator's cancellation request | campaign creator | — | — | — | **not offered before OD-33** (S35-ISSUE-34). If the Owner chooses B: creates only one stop-request ReviewItem for the Owner, decided by the Owner through D1a; stops nothing directly |
| D2 | revoke a research envelope | Owner | campaigns using it, reservations that will be refused, reserved but unused amounts | type the envelope identifier + re-authenticate | cannot be undone (propose a new envelope) | EnvelopeRevocation |
| D3 | revoke a verification authorisation | authoriser | registrations depending on it that have not run | sign | cannot be undone (authorise again) | authorisation revocation record |
| D4 | reject a review item | reviewer, authoriser | the alternative path the campaign will take (for example X-9 instead; H-31/H-32 stays UNRESOLVED) | sign + mandatory reason (at least 20 characters) | cannot be undone (a signature cannot be withdrawn; only a new item) | ReviewItem resolution record |
| D5 | deactivate an account | ADMIN | the account's sessions, API tokens, governance identities held, pending items (to be reassigned) | type the e-mail + re-authenticate | undoable (reactivate; tokens are not restored) | security audit |
| D6 | change an account role | ADMIN | list of permission differences; all of the account's sessions and API tokens will be revoked | re-authenticate | undoable (change back; tokens are not restored) | security audit |
| D7 | revoke an API token | token owner, ADMIN | the token's calls in the last 7 days, last use | type the token name | cannot be undone (create a new token) | security audit |
| D8 | change language-model connections and routing (deployment level) | ADMIN | affected projects and campaigns; before and after of connections and routing; projects' egress declarations are unaffected | re-authenticate | undoable (restore the settings) | security audit + configuration version |
| D9 | disable a domain | ADMIN | new campaigns can no longer choose this domain; existing campaigns and data are unchanged | type the domain identifier | undoable (re-enable) | security audit |
| D10 | archive a project | active ADMIN (not a project OWNER membership, OD-40) | running campaigns (must be 0 to archive), members; after archiving, deployment operations refuse the project (G7 `interfaces/deployment.py:109-118` reads `archived_at`) | type the project name + re-authenticate | undoable (ADMIN unarchives) | security audit |
| D11 | share a report or evidence bundle externally | Owner (Owner gate) | recipients, content list, sensitivity level, whether unpublished data is included; every claim listed with whether it meets S35-CWG-002; if any does not, those claims are listed, there is **no share button**, and the API answers 403 `POLICY_BLOCK` | sign (Owner gate, per OD-31) | cannot be undone (shared content cannot be recalled) | publication authorisation record |
| D12 | remove a project member (deactivate the membership) | active ADMIN (G7 `accounts/projects.py:234-239`; not a project OWNER membership, OD-40) | the member's pending items in the project (to be reassigned); access lost from the next request; removing the last active OWNER is refused (G7) | type the member's e-mail + re-authenticate | undoable (ADMIN grants again, as a separate decision; memberships are only deactivated, never deleted) | account event (naming the ADMIN) + security audit |
| D13a | propose quarantining a dataset | members of the project (membership role OWNER or MEMBER) | claims depending on the dataset; the proposal goes to the Owner's inbox; data and claim states are unchanged until the Owner decides | type the dataset identifier + mandatory reason | the proposal can be withdrawn before the Owner decides | ReviewItem (quarantine proposal) |
| D13b | decide a dataset quarantine | Owner (Owner gate) | claims depending on the dataset; they will be re-evaluated and may change state | sign (per OD-31) | **cannot be undone: no lifting** (G7 `002f`, `012t`) | research evidence (quarantine event, append-only) |
| D14 | organisation exit | Owner | data volume, export bundle size and validity, deactivation date; when OD-42 allows destruction, also the key-destruction date and the date backups disappear (§V10.9) | type the organisation name + re-authenticate + sign | before OD-42 only export and deactivation, no destruction (the Owner can reactivate); when OD-42 allows destruction, cannot be undone after key destruction | exit record; with destruction also a deletion certificate record |
| D15 | revoke a purpose key | the key holder; the enroller of that key (reviewer keys: the review-key enroller, G7 `review_cli.py` revoke) | items awaiting this key's signature; time the revocation takes effect; later signatures with this key do not count | type the key identifier + re-authenticate | cannot be undone (enrol a new key, V4.22) | security audit + key revocation record |

Example dialog (D2, an irreversible operation that requires typing the name):

```text
┌ Cannot be undone: revoke research envelope E-0003 ──────────────┐
│ After revocation:                                               │
│  • further reservations by 2 campaigns (C-0012, C-0013) are refused │
│  • 6.8 hours of unused compute are released                     │
│  • it cannot be reactivated; a new envelope must be proposed and approved by the Owner │
│ Type E-0003 to confirm: [            ]                          │
│                               [Cancel]  [Revoke E-0003]         │
└─────────────────────────────────────────────────────────────────┘
```

Example dialog (D1a, single confirmation):

```text
┌ Cannot be undone: stop campaign C-0012 ─────────────────────────┐
│ After stopping: 2 running jobs stop before their next side effect; 1.4 hours spent; │
│ 0.6 hours reserved are released; 1 registration will not run; state becomes CLOSED_STOPPED │
│                               [Cancel]  [Stop C-0012]           │
└─────────────────────────────────────────────────────────────────┘
```

## V6 Numbers, units, uncertainty and provenance (S35-UXP-025, S35-UXP-026)

### V6.1 Rules

| No. | Rule | Correct | Incorrect (the test must fail) |
|---|---|---|---|
| N1 | every physical quantity carries a unit, using the symbol of the domain vocabulary | `2.31 dB/cm` | `2.31` |
| N2 | with an uncertainty, write "value ± uncertainty unit (k=coverage factor)" | `0.345 ± 0.010 pF/mm (k=1)` | `0.345 pF/mm` when the data has an uncertainty |
| N3 | the uncertainty has 2 significant digits and the value the same number of decimals | `2.31 ± 0.08 dB/cm`; `1530.42 ± 0.15 nm` | `2.3125 ± 0.0791 dB/cm` |
| N4 | an unknown uncertainty is stated | `2.31 dB/cm (uncertainty unknown)` | omitted |
| N5 | provenance uses a text label, not colour alone | `[measurement]`, `[simulation (model output)]`, `[literature]`, `[derived]` | colour alone |
| N6 | a quantity without a unit is not shown as a physical quantity; dimensionless quantities say "dimensionless" | `0.18 (dimensionless)` | `0.18` in a physical-quantity column |
| N7 | scientific notation uses `× 10^n`, never `e` | `3.2 × 10⁻⁴ cm⁻¹` | `3.2e-4` |
| N8 | numbers, units, symbols and identifiers are identical in both languages | `2.31 ± 0.08 dB/cm (k=1)` in both | different rounding in English |
| N9 | no uncalibrated probability is shown (Appendix F §1) | `SUPPORTED (stage 2)` | `support 87%` |
| N10 | a simulated value names its model and version | `2.05 ± 0.15 dB/cm (k=1) [simulation (model output): S-17, surrogate v3]` | the number alone |

### V6.2 Table columns

Numeric columns are right-aligned and aligned on the decimal point; when the unit is in the column header (`loss (dB/cm)`) it is not repeated in the cells; quantities with different units never share a column.

### V6.3 Date, time and number formats (S35-UXP-026)

- Storage and export: UTC, ISO 8601 (`2026-12-13T10:05:00Z`).
- Screens: in the user's time zone, `2026-12-13 18:05 (UTC+8)`; the same format in both languages.
- Relative times ("2 minutes ago") only beside the absolute time, never instead of it.
- Due times within 24 hours add "today" or "tomorrow".
- The decimal separator is always `.` and the thousands separator always `,` (for example `10,000,000`), in both languages.
- Date ranges are written `2026-12-01 to 2026-12-13`.

## V7 Text, errors, accessibility, responsiveness and the design system

### V7.1 Text comes from the MessageCatalog (S35-UXP-027, L1, restated)

Restates SAI 3.3 UX-006 and S35-RPT-003: every on-screen text comes from a key of the versioned MessageCatalog and is never generated by a language model at display time; zh-TW and English have the same key set. G7 already has `i18n.py` (defining `en` and `zh-TW`) and `bilingual_parity.py`, so this adds no new work at L1; it only requires the existing checks to keep passing. **Added at L4**: the first occurrence of a technical term carries a plain-language explanation (for example "research envelope (what the system may do automatically, and its limits)"), accepted through the snapshots of S35-UXP-005. The HO line `6915bcc` has no `bilingual_parity.py`; G7 is authoritative.

### V7.2 Error messages (S35-UXP-028, L1, restated)

Restates SAI 3.3 UX-002 and UX-003 (L1, no new work):

- every error carries one of the five error classes; `POLICY_BLOCK` is never retried automatically.
- every failure carries a reason_code.
- technical diagnostics (stack traces, paths, prompt fragments) are hidden by default; expanding diagnostics needs a server-side permission check; an `error_id` from another project answers "not found".

**Added at L4**: error text has three parts — **what happened**, **why** (the text for the reason_code) and **next step** (a button or whom to contact) — plus the `error_id`; accepted through the error-state snapshots of S35-UXP-005.

Example:

```text
The campaign could not be submitted (POLICY_BLOCK)
Why: the estimated 12 hours of compute exceed the 6.8 hours left in research envelope E-0003.
Next step: narrow the scope, or [Propose a larger envelope to the Owner].      error code err_7Q2M
```

### V7.3 Accessibility (S35-UXP-029)

WCAG 2.2 AA. Main checks: W1 to W7 completable by keyboard; visible focus (2.4.7, 2.4.11); targets at least 24×24 CSS pixels (2.5.8); text contrast ≥ 4.5:1; states carry text as well as colour; the evidence graph has a table alternative; form errors name the field in text, linked by `aria-describedby`; loading blocks carry `aria-busy`; dialogs trap focus and can be cancelled with Esc.

**Screen-reader walkthroughs (answers LIB-R3 item 5).** W1 to W7 are each walked through once by hand: NVDA with Firefox on Windows and VoiceOver with Safari on macOS (the latest versions in the §V8.6 matrix). Each walkthrough records the date, software versions, tester, and for each job whether it completed or which barrier stopped it; every barrier that prevents completing a job is fixed before the L4 exit (S35-UXP-029). Focus: landmarks and heading hierarchy, announcement of form labels and errors (`aria-describedby`), status messages after page load (`role="status"`), dialogs, the evidence graph's table alternative, and errors in the signature paste-back field.

### V7.4 Responsiveness (S35-UXP-030)

| Width | Must work | Layout |
|---|---|---|
| ≥ 1280px | everything | left navigation always shown |
| 768 to 1279px | inbox review and signing, reading campaigns and reports | navigation collapses into a menu; tables scroll horizontally, the page does not |
| < 768px | reading reports and the inbox | single column; tables become card lists |

### V7.5 Design-system components (S35-UXP-031)

Tokens: colour (including state and focus colours), type scale (6 levels), spacing (4px base), radius, shadow. Components: state label, buttons (primary, secondary, danger), table, filter bar, form field, step bar, empty state, error state, no-permission state, loading skeleton, dialog (ordinary, cannot-be-undone), numeric display (§V6), provenance label, evidence graph, timeline, notification list, breadcrumb, integrity label (`SUSPECT`, `QUARANTINED`, §V4.31). Each component has an example page and examples of the five states.

Scripted checks (S35-UXP-031, answers LIB-R4 item 11), run before human review, with results attached to the review record:

| Check | Method | Fails when |
|---|---|---|
| example pages complete | open the example page of every component in this section's list | any component lacks an example page, or an example page lacks any of the loading, empty, error, no-permission or success states |
| token lint | scan style sheets and templates other than the token file | any colour value (hex, rgb, hsl, colour name), type size or spacing number appears; `style=` attributes are scanned separately by S35-FEN-013 |
| state labels | scan the output of the state-label component | colour without text |

Human review judges only what the script cannot (spot-check 5 screens for visual code that bypasses the components).

### V7.6 Help and problem reports (S35-UXP-041)

Screen card V4.30. Answers LIB-R3 item 5: the round-2 draft only mentioned "help" in the footer.

| Item | Rule |
|---|---|
| entry points | [Help] and [Report a problem] in the global frame's footer; the no-permission and error states of every card have [Help] linking to that screen's help page |
| help centre | one page per screen card, bilingual, same keys (S35-UXP-027), served by the deployment itself, no JavaScript needed, no links to external sites; content: the card's "question answered", its primary action and the next step of each of the five states |
| problem reports | the form, opened from an error or no-permission state, carries the `error_id` and page type; every field to be sent is previewed before submission; no research content, form content or diagnostics are sent (SAI 3.3 UX-003) |
| recipients | only the deployment's active ADMINs (notifications V4.14); forwarding to the supplier is not offered before the support model OD-38 is decided |

## V8 Front-end engineering

### V8.1 Front-end architecture (S35-FEN-001, Owner decision OD-24)

| Option | Description | Benefits | Costs |
|---|---|---|---|
| A (recommended) | server-rendered HTML plus progressive enhancement; JavaScript only for evidence-graph interaction and live progress | continues the G7 approach (0 `<script>` today); the main work needs no JavaScript; small attack surface | limited interactivity; the evidence graph needs a little JavaScript, which relaxes `script-src` |
| B | single-page application (SPA) plus /api/v1 | best interactivity | every screen rewritten; more XSS and dependency risk; needs `script-src 'self'` and much front-end testing |
| C | mainly server pages with interactive components embedded in some screens (islands) | between A and B | two patterns side by side; higher maintenance cost |

If A needs no JavaScript at all (the evidence graph as server-generated SVG plus a table), CSP-T0 (`script-src 'none'`, §V8.2) is kept and nothing is relaxed.

**Acceptance for the two variants (answers LIB-R2 item 4).** All acceptance is first defined for the **no-JavaScript variant**, which is the default before OD-24 is decided and the baseline under A; the **JavaScript variant** applies only after OD-24 chooses an option that needs JavaScript and the S35-GOV-009 relaxation review is complete, and on failure it falls back to the no-JavaScript variant.

| Where JavaScript would be used | No-JavaScript variant (default, accepted first) | JavaScript variant (per OD-24) | Statements |
|---|---|---|---|
| loading states | only the asynchronous blocks (§V4.0): 303 to the progress page; synchronous pages are returned complete | 300 ms skeleton, timed hints, `aria-busy` | S35-UXP-005 |
| evidence graph | paginated table plus a server-generated neighbourhood SVG (depth ≤ 2, ≤ 200 nodes) | adds zoom, pan and whole-graph selection | S35-UXP-013, S35-UXP-040, S35-FEN-010 |
| long-running job progress | server page refreshing every 10 seconds | polling every 5 seconds or server push | S35-FEN-011, S35-UXP-039 |
| MFA | TOTP (RFC 6238) | adds WebAuthn (per OD-31) | S35-UXP-032, S35-BEN-009 |
| signing | before OD-31: command line; under B: detached signature pasted back | under A: WebAuthn or a hardware key | S35-BEN-019 |
| front-end performance | server p95, LCP, CLS, TBT; INP over the scripted interactions of §V8.8 | adds INP of the interactive components | S35-FEN-009 |
| real-user measurement | server-side Server-Timing and error aggregation | adds browser-side Web Vitals and front-end errors | S35-FEN-012 |

**Relation to the signing method (OD-31).** OD-31 option A (WebAuthn or a hardware key) needs JavaScript, which means relaxing to `script-src 'self'`; option B (detached signatures) does not. If OD-24 keeps the no-JavaScript variant, OD-31 can only choose B or keep the command line; server-held private keys or signing on behalf of a holder (HSM included) are never an option (Appendix E §4).

### V8.2 CSP (S35-FEN-002)

Today (G7 `src/lab_brain/interfaces/web/app.py:438-440`):

```text
default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'
```

Two named targets (answers LIB-R3 item 3). The text and acceptance of S35-FEN-002 require the policy to "equal the one that currently applies".

**CSP-T0** (required now; applies until the OD-24 relaxation review record exists):

```text
default-src 'none'; script-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'
```

**CSP-T1** (applies only after OD-24 chooses an option that needs JavaScript and the S35-GOV-009 relaxation review record exists):

```text
default-src 'none'; script-src 'self'; connect-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'
```

- **CSP-T0 only tightens**: `style-src` changes from `'unsafe-inline'` to `'self'`; `object-src 'none'` is added; `script-src 'none'` is stated explicitly (today it is not listed, but `default-src 'none'` already forbids every script). This assumes neither of G7's two inline `<style>` blocks appears in a page the browser renders (§V8.11): `pages.py:359` (`page()`) moves to a fingerprinted CSS file; `pages.py:2783` (the standalone report document of `summary_document()`) becomes a download only.
- **CSP-T1 is a relaxation**: `script-src 'self'` and `connect-src 'self'` (needed by the JavaScript variant's polling and the browser-side measurement of §V8.10) both relax today's policy (S35-ISSUE-31) and apply only once the conditions above hold; configuring CSP-T1 without the record makes the service refuse to start.
- Neither target uses nonces, hashes, `'unsafe-inline'`, `'unsafe-eval'` or other sources; acceptance compares the header verbatim (including error pages and downloads).
- A server-generated evidence-graph SVG is embedded directly in the HTML and needs no `img-src`; external images later would be another relaxation and need their own issue.
- Signing: OD-31 option A (WebAuthn or a hardware key) needs JavaScript and is reviewed together with the `script-src` relaxation (S35-ISSUE-35); option B and command-line signing need no CSP change. Signing by the server on a holder's behalf is not an option (§V9.14).
- Other headers: keep `X-Content-Type-Options: nosniff` (`app.py:442`) and `Referrer-Policy: same-origin` (`app.py:445`); add HSTS in production mode (S35-BEN-016; absent today).

**Additional header and deferred CSP items (candidate.9, LIB-C8 L-5).** Every HTML response also carries `Cross-Origin-Opener-Policy: same-origin` (S35-FEN-014, candidate.10), a separate header that tightens and does not change either CSP target. CSP violation reporting (`report-to` to a rate-limited same-origin endpoint recorded in the security audit record) and `require-trusted-types-for 'script'` for CSP-T1 are recorded for the OD-24 relaxation review that decides CSP-T1 (S35-ISSUE-31): S35-FEN-002 fixes both targets exactly, and changing them belongs to that review.

### V8.3 Cookies (S35-FEN-003)

Today, checked in G7 `afd5bab`: every cookie is produced by `_cookie()` (`src/lab_brain/interfaces/web/app.py:2603-2607`) with the attribute string `Path=/; Max-Age={max_age}; SameSite=Strict; HttpOnly`, and `Secure` added only when the `cookie_secure` setting is on; the locale cookie builds its own string at `:577`.

| Cookie | Today (G7) | Target |
|---|---|---|
| session `lb_session` (`:185`) | `Path=/; SameSite=Strict; HttpOnly`; `Secure` per `cookie_secure` (`:2607`) | renamed `__Host-lb_session`; `Path=/`, no Domain, `HttpOnly`, `SameSite=Strict`; always `Secure` in production mode, and the service refuses to start if the setting is off |
| anonymous `lb_anon` (`:186`, set at `:2550` when not signed in, `Max-Age` 86400) | as above, through `_cookie()` | renamed `__Host-lb_anon`; `Max-Age` 86400; other attributes as for the session cookie |
| locale `lb_locale` (`:181`, set at `:577`) | `Path=/; Max-Age=31536000; SameSite=Strict; HttpOnly`; **no `Secure`** | renamed `__Host-lb_locale`; `Max-Age` 31536000; `HttpOnly` (the server reads the locale), `Secure`, `SameSite=Strict`, `Path=/`, no Domain; carries no identifying data |

The product sets only these three cookies (answers LIB-R3 item 9); acceptance checks every Set-Cookie of every route in production mode, and any other name fails (S35-FEN-003). Development mode (plain HTTP, `cookie_secure` off) is the only case without `Secure`, and then none of the three names carries the `__Host-` prefix (browsers reject a `__Host-` cookie without `Secure`); production mode with the setting off refuses to start. Tokens are never stored in `localStorage` or `sessionStorage` (S35-FEN-003).

### V8.4 Output and forms (S35-FEN-004, S35-FEN-005)

The existing `e()` and `h()` escaping is kept; a new static check treats an f-string inserted directly into HTML as an error. State changes use POST only, with a CSRF token and an Origin check; a submission that consumes resources carries an idempotency key (S35-BEN-004).

### V8.5 Typed API client (S35-FEN-006)

Applies only if OD-24 chooses an option in which JavaScript calls the API. TypeScript types and the client are generated from OpenAPI; CI regenerates and compares them; strict type checking; no hand-written `fetch`.

### V8.6 Browser support matrix (S35-FEN-007)

| Browser | Versions | Automated engine |
|---|---|---|
| Chrome, Edge (desktop) | latest two stable | Chromium |
| Firefox (desktop) | latest two stable | Firefox |
| Safari (macOS) | latest two | WebKit |
| Safari (iPadOS) | latest two | WebKit (tablet size) |
| Safari (iOS, phone) | latest two | WebKit, 390×844 viewport |
| Chrome (Android, phone) | latest two | Chromium, 412×915 viewport |

Phones support only the work §V7.4 offers below 768 px: reading reports and the authorisation inbox (including opening an item). Phone e2e confirms that no page needs horizontal scrolling and that both jobs complete; signing still happens on the holder's own computer per OD-31 (§V9.14), and the phone version offers no signing. A missing engine is recorded as BLOCKED (S35-GOV-014).

### V8.7 Test pyramid (S35-FEN-008)

| Kind | Scope | Minimum count |
|---|---|---|
| snapshots (no-JavaScript variant) | each card × four states (empty, error, no permission, success) × two languages, plus the loading state of the 5 asynchronous blocks × two languages (§V4.0), plus the inbox signing error (§V4.11) and the integrity states (`inbox.item_suspect`, `envelope.suspect`, `report.claim_quarantined`, `authority.suspect_explained`) × two languages | 31 × 4 × 2 + 1 × 2 + 5 × 2 + 4 × 2 = 268 |
| snapshots (JavaScript variant, per OD-24) | each card's loading skeleton × two languages | 31 × 2 = 62 |
| e2e | at least one per W1 to W7; one per dangerous-operation row (§V5: D1a, D1b, D2 to D12, D13a, D13b, D14, D15); two phone jobs × two engines (§V8.6); the SUSPECT investigation flow of S35-UXP-042; both variants | 7 + 17 + 4 + 1 |
| visual regression | the success state of every card | 31 |
| accessibility | axe on every snapshot | as many as snapshots |
| unit | JavaScript components (if OD-24 chooses an option that needs JavaScript) | at least one per component |

Without Chromium, e2e is recorded as BLOCKED, never as passed (S35-GOV-014).

### V8.8 Performance budgets and measurement conditions (S35-FEN-009, S35-FEN-010)

| Metric | Budget |
|---|---|
| LCP | ≤ 2.5 s |
| INP (lab method below) | ≤ 200 ms |
| Total Blocking Time (TBT) | ≤ 200 ms |
| CLS | ≤ 0.1 |
| Lighthouse performance score | ≥ 90 |
| Lighthouse accessibility, best practices | ≥ 95 |
| CSS transfer (per page, compressed) | ≤ 50 KB [PROPOSED VALUE] |
| JavaScript transfer (per page, compressed) | 0 bytes in the no-JavaScript variant; in the JavaScript variant (OD-24) ≤ 150 KB on first load and ≤ 300 KB on the evidence-graph page [PROPOSED VALUE] |
| server p95 (20 concurrent users) | < 300 ms |

Measurement conditions:

1. Pages: home, campaign detail, claims and evidence, authorisation inbox, report.
2. Data volume: the scale of S35-NFR-002, generated with a fixed seed.
3. Lighthouse: one configuration with the default mobile throttling (simulated slow 4G, 4× CPU slowdown) and one with the desktop configuration; at least 5 runs per page per configuration, taking the 75th percentile. Lighthouse's navigation mode reports TBT, not INP; TBT is budgeted on its own.
4. Lab INP: a Playwright script runs a fixed, versioned list of scripted interactions per page (open the filter, switch tab, open one item, submit one form); the page loads the `web-vitals` library's `onINP` with `reportAllChanges` in the measurement build only, and the reported INP of a run is the worst interaction of the list; the page's lab INP is the 75th percentile over at least 5 runs. Field INP at the 75th percentile is reported separately under S35-FEN-012 (§V8.10).
5. The report records the Lighthouse version, browser version, throttling parameters, hardware, the interaction list version, and the compressed CSS and JavaScript bytes of every page (from Lighthouse's transfer breakdown).
6. Server p95: a test host with production specifications, recording CPU, memory and database specifications.

### V8.9 Progress page for long-running jobs (S35-FEN-011)

Screen card V4.28. On submission the server answers 303 to the progress page, which shows the current step, elapsed time, used and reserved cost and recent events. The no-JavaScript variant refreshes every 10 seconds; the JavaScript variant (per OD-24) polls every 5 seconds or uses server push. The progress page has **no** cancel or stop button: stopping a campaign is done only by the Owner (D1a), and cancellation by the creator follows OD-33 (D1b).

### V8.10 Real-user measurement and front-end error reporting (S35-FEN-012)

| Item | No-JavaScript variant | JavaScript variant (per OD-24) |
|---|---|---|
| performance | server-side `Server-Timing` and per-route response-time distributions | adds browser-side LCP, INP and CLS (75th percentile, field) |
| errors | server errors aggregated by error class and `reason_code` | adds front-end exceptions (message, release version, page type) |
| sent to | the deployment's own same-origin endpoint; no third party | as left (`connect-src 'self'` of CSP-T1, within the OD-24 relaxation review) |
| never sent | account identifiers, URL query parameters, research content, form content | as left |
| default | on for hosted deployments; off for self-hosted deployments, decided by the administrator | as left |

The dashboard shows the 75th percentile and the error rate per page type (home, campaign detail, claims and evidence, inbox, report) next to the lab measurements of §V8.8, without replacing them.

### V8.11 Static asset fingerprints, caching and integrity (S35-FEN-013)

- File names carry a content hash, for example `app.3f9c2a1e.css`; the build produces an `assets.sha256` list that deployment compares.
- Response headers: static assets `Cache-Control: public, max-age=31536000, immutable`; HTML with personal data `Cache-Control: no-store`; public pages before sign-in (sign-in, password reset) also `no-store`.
- Served only from the same origin (CSP `'self'`), **no external CDN**; subresource integrity (SRI) attributes are therefore not needed. An external source later would be a CSP relaxation with its own issue under S35-GOV-009.
- G7 has two inline `<style>` blocks (answers LIB-R3 item 8; checked with `git show afd5bab:src/lab_brain/interfaces/web/pages.py | grep -n "<style"`): `:359` in `page()` (every ordinary page) moves to a fingerprinted CSS file; `:2783` in `summary_document()` (the standalone report document, called by `app.py:1554`, today rendered in the browser with `Content-Disposition: inline`) keeps its embedded style so that the file stays complete and its `Repr-Digest` unchanged, but is served only as a download with `Content-Disposition: attachment`. Both are preconditions of CSP-T0 `style-src 'self'` in §V8.2.
- Scan acceptance (S35-FEN-013): a source scan of every module under `src/lab_brain/interfaces/web/` finds 0 `style=` attributes and exactly 1 `<style`, inside `summary_document()`; a response scan finds no `<style` or `style=` in any HTML response that is not served as an attachment; the report document's response carries `Content-Disposition: attachment`. Today (G7) only `pages.py` of the 15 web modules contains `<style` (2 places), and no module contains a `style="` attribute.

## V9 Back-end engineering

### V9.1 API and pagination (S35-BEN-001, S35-BEN-002)

- Paths `/api/v1/...`, with plural resource names (`/api/v1/campaigns`).
- Screens and the API call the same service-layer functions; authorisation is checked in the service layer.
- Lists: `GET /api/v1/campaigns?limit=50&cursor=…`, answering:

```json
{"items": [...], "next_cursor": "eyJ0IjoiMjAyNi0xMi0xM1QxMDowNTowMFoiLCJpZCI6IkMtMDAxMiJ9", "limit": 50}
```

- Default 50, maximum 200, above that 400; the order is fixed as (creation time, identifier).
- Incompatible changes only in a new major version (`/api/v2`); the previous major version stays for at least 180 days after its deprecation is announced [PROPOSED VALUE], and during that time responses carry the `Deprecation` and `Sunset` headers with the announced dates (S35-BEN-001, S35-BEN-002).
- **Concurrency control (optimistic locking, answers LIB-R2 item 10)**: modifiable resources (project settings, campaign drafts, members, token names, administration settings) answer reads with `ETag: "<version>"`; `PUT`, `PATCH` and `DELETE` must carry `If-Match`; a version mismatch answers `412 Precondition Failed` (problem details, error class `USER_INPUT_ERROR`, `reason_code` `version_conflict`) and a missing header `428 Precondition Required`. Screen forms carry the same version in a hidden `version` field; on a conflict the screen shows "This data was changed by {name} after you opened it" with both versions, overwrites nothing, and lets the user reload and edit again. Append-only records (evidence, claim events, audit) have no modifying endpoint and are not affected.

### V9.2 Error format (S35-BEN-003)

```json
{
  "type": "https://lib.example/errors/policy-block",
  "title": "Research envelope exceeded",
  "status": 403,
  "error_class": "POLICY_BLOCK",
  "reason_code": "ENVELOPE_BUDGET_EXCEEDED",
  "message_key": "campaign.submit.envelope_exceeded",
  "error_id": "err_7Q2M",
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736"
}
```

The domain of `type` is an example. Default responses carry no technical diagnostics; diagnostics are available only through `GET /api/v1/errors/{error_id}`, which needs a server-side permission check and masks per clearance; another project's identifier answers 404 (SAI 3.3 UX-003).

### V9.3 Idempotency keys (S35-BEN-004)

A key's scope is (identity, route, key); keys are kept for 24 hours; the same key with the same content returns the same result and status code; the same key with different content answers 422; a resubmission while processing answers 409 with `Retry-After`.

### V9.4 API tokens, CSRF and rate limits (S35-BEN-005 to 007)

Token scopes:

| Scope | Allows |
|---|---|
| `projects:read` | read projects and members |
| `data:read`, `data:write` | read and import data |
| `campaigns:read`, `campaigns:write` | read and create campaigns (bounded by research envelopes) |
| `claims:read` | read claims and evidence |
| `reports:read`, `reports:write` | read and generate reports (external sharing excluded) |
| `jobs:read` | read job state |

**No** scope can sign, resolve a ReviewItem, approve an Owner gate, create or revoke a research envelope, sign or hold an authority transition, or change accounts or policy.

Token expiry (S35-BEN-005): 30 days when unspecified, at most 90 days when specified; a creation request above the maximum is refused; holders are notified (V4.14) 7 days and 1 day before expiry; calls after expiry or revocation get 401.

Default rate limits [PROPOSED VALUES, the Owner may change them]:

| Subject | Limit |
|---|---|
| per token or session, reads | 600 per minute |
| per token or session, writes | 60 per minute |
| per project, campaign submissions | 10 per minute |
| per source address, not signed in | 60 per minute |
| failed sign-ins | 5 lock for 15 minutes (today `accounts/service.py:60-61`) |

### V9.5 Sessions and identity (S35-BEN-008, S35-BEN-009)

| Item | Today (G7 `accounts/service.py`) | Target |
|---|---|---|
| idle timeout | 2 hours (`:54`) | ≤ 2 hours (not relaxed) |
| absolute timeout | 12 hours (`:53`) | ≤ 12 hours (not relaxed) |
| revoke on deactivation | yes (`:373`) | yes, including API tokens |
| revoke on password reset | yes (`:670`) | yes |
| password change revokes other sessions | yes (`:729`) | yes |
| **revoke on role change** | **no** (`set_role`, `:400-433`) | yes (a gap today; the fix is a tightening) |
| revoke on MFA reset | no MFA today | yes |
| re-authentication for dangerous operations | no | within 5 minutes |
| SSO | no | OIDC; SAML 2.0 and SCIM 2.0 per OD-39, not offered before the decision; if offered, SCIM manages only MEMBER accounts and project memberships and can never assign ADMIN or any governance identity |
| MFA | no | TOTP (works without JavaScript, screen card V4.20); WebAuthn per OD-24 and OD-31; mandatory for the Owner and key holders |
| MFA evidence for OIDC sign-in | no OIDC | when the Owner or a key holder signs in by OIDC, the ID token must carry an `amr` containing `mfa` (RFC 8176), or an `acr` value the deployment configures as multi-factor (changing that setting is recorded in the security audit); without either, the session must pass local TOTP (V4.20) before it can sign, decide or approve (answers LIB-R3 item 10; otherwise SSO could bypass the MFA requirement) |

Account roles are only ADMIN and MEMBER; the product-role mapping is in §V2.1.

### V9.6 Organisation isolation (S35-BEN-010)

Per OD-28. Under A: one organisation per deployment, with project isolation per S35-SEC-003. Under B or C: tenant tables gain `org_id`, with PostgreSQL RLS and `FORCE ROW LEVEL SECURITY`; the application role is not the table owner and has no `BYPASSRLS`; a catalogue-scan test confirms that every tenant table has a policy.

### V9.7 Durable queue and simulator workers (S35-BEN-011, S35-BEN-017)

Extends the SAI 3.3 Job: at most 5 retries [PROPOSED VALUE], exponential backoff (from 10 seconds, at most 10 minutes), dead letters, idempotent callbacks, stoppable through the Owner stop (D1a; a stop releases queued jobs and reservations). The queue itself has no cancel action (cancellation by the creator follows OD-33). `POLICY_BLOCK` and `USER_INPUT_ERROR` are never retried. Licensed simulator workers (L3, P35-7) run under the worker service identity and keep the reservations and fencing of S35-SIM-001 to 003.

### V9.8 Evidence bundles (S35-BEN-012)

Content: evidence and claim events (JSON Lines), raw files, `MANIFEST.sha256`, an environment list (program version, domain version, unit-vocabulary version, model and routing versions), and the replay command. Whether the format is RO-Crate follows OD-26.

### V9.9 Structured logs (S35-BEN-013)

JSON format; mandatory fields `ts`, `level`, `request_id`, `trace_id`, `org`, `actor`, `route`, `status`, `duration_ms`; a masking filter removes tokens, passwords, `Authorization` headers and research content marked non-public.

### V9.10 Security audit events (S35-BEN-014)

| Category | Events |
|---|---|
| identity | sign-in success, sign-in failure, account lockout, sign-out, session revocation, MFA enrolment and reset, password change and reset, SSO link changes |
| accounts | invitation, approval, deactivation, reactivation, role change |
| tokens | creation (name and scope only), revocation, attempted use after expiry |
| projects | member added and removed, archived and unarchived |
| governance identities | key enrolment request, enrolment signed by the enroller, key revocation (D15), Owner gate decision, research envelope creation and revocation, verification authorisation revocation, refused signature (replay, expiry, scope mismatch) |
| authority (candidate.8) | authority transition proposed, signed, held, resolved, committed or refused (with the refusal reason), emergency suspension, loss or compromise statement, checkpoint write and checkpoint mismatch, start-up refusal of an unchained trust root, investigation opened, record ratified or repudiated (S35-SEC-015, S35-SEC-018, S35-SEC-020, S35-SEC-023) |
| configuration | language-model connections and routing, projects' egress declarations (made by the member holding LLM_EGRESS), rate limits, retention periods, domain enabling and disabling |
| data | export, external sharing, quarantine proposal and Owner quarantine decision (no lifting), refused upload (§V9.15), retention processing, each step of an organisation exit |
| access | diagnostic queries (error_id), permission refusals (sampled) |

Storage extends the hash chain of G7 `migrations/011u_account_change_audit.sql`; the chain head is written outside the database daily (object storage or an external time-stamping service), and authority events are also written to the external checkpoint log of S35-SEC-020. Database superusers and table owners can still bypass the chain; this is recorded as it is (A12 is still OPEN), and full tamper-proofing is not claimed.

### V9.11 Migrations (S35-BEN-015)

expand (add columns, add tables, dual-write) → at least one release and at least 30 days → contract (remove the old columns). Released migration files are never modified; CI compares their hashes. A "release cycle" in this appendix always means the interval between two adjacent releases, at most 90 days [PROPOSED VALUE] (S35-BEN-015); every other mention of "one release cycle" in this appendix (§V10.3 compatibility aliases, §V10.4 S4) uses this definition.

### V9.12 Encryption and secrets (S35-BEN-016)

TLS 1.2 or later; HSTS `max-age=31536000` in production mode; databases, object storage and backups encrypted at rest, with backup keys stored apart from the backups; secrets come from a key-management service or the operating-system keystore, are rotatable, and never appear in the repository, logs or plaintext database columns. Scope of data keys (S35-BEN-016, answers LIB-R4 item 9): under OD-28 A (one deployment per organisation), the database, object storage and backups of a hosted deployment each have data keys belonging only to that deployment; under OD-28 B or C (multi-tenant) each organisation has its own data keys. The key inventory lists every data key per deployment or organisation. Only when OD-42 allows destruction does §V10.9 destroy these keys; the Owner signing key, governance keys and suspension credentials are not among them (§V9.16).

### V9.13 External integrations (S35-BEN-018)

Exports: CSV, Parquet, research data packages (OD-26). Webhooks (answers LIB-R3 item 11):

| Item | Rule [PROPOSED VALUES] |
|---|---|
| signature | header `X-LIB-Signature: t=<unix seconds>,v1=<HMAC-SHA256(t.body)>`; receivers reject events more than 5 minutes off |
| secret | one per endpoint; ADMIN may rotate it, after which old and new secrets coexist for 24 hours and the header carries two `v1=` signatures; secrets are stored per S35-BEN-016 |
| deduplication and order | each event carries an `event_id` (globally unique) and a per-endpoint increasing sequence number `seq`; receivers deduplicate by `event_id` and detect order or gaps by `seq` |
| redelivery | a non-2xx answer or a 10-second timeout is a failure; 5 redeliveries with exponential backoff (1, 2, 4, 8, 16 minutes), then marked failed and the ADMINs notified |
| delivery records | each attempt records time, response code and duration; ADMINs view them on the administration screen and may redeliver manually with the same `event_id` |
| content | only the event type, identifiers and links, no research data |

### V9.14 Signing method and key custody (S35-BEN-019, Owner decision OD-31)

The Owner, authorisers and independent reviewers of Appendix E §1 all sign with enrolled Ed25519 keys; §4 states "Automation never signs for the Owner". Today (G7) the only signing tool is the command line: `lab-brain review keygen/enrol/resolve/revoke/keys` (`src/lab_brain/interfaces/review_cli.py`), and `resolve` covers only Causal Warrant Gate (DIAGNOSTIC_WARRANT) reviews; the web interface has no signing code.

| Option | Approach | Needs JavaScript | Relation to CSP | Allowed? |
|---|---|---|---|---|
| A | WebAuthn or a hardware key (for example a FIDO2 security key) signs in the browser | yes | needs the `script-src 'self'` relaxation (OD-24, S35-GOV-009); also needs an ADR defining how a WebAuthn assertion maps to the existing Ed25519 signature verification | yes, after OD-24 and the relaxation review |
| B | detached signature: the web page produces canonical content to sign, the holder signs it on their own computer with the enrolled Ed25519 key (command-line tool) and pastes the signature back | no | no CSP change | yes (recommended) |
| C | the server holds private keys or signs on a holder's behalf, HSM included | — | — | **not allowed**: Appendix E §4 forbids automation signing for the Owner, and a server holding the private key is automation that can sign |

Before the decision (default): the product does not sign in the browser. The inbox detail page (V4.11) shows the command-line steps with the item identifier, option and content hash; today only Causal Warrant Gate reviews have `lab-brain review resolve`, and command-line tools for other ReviewItem types (research envelopes, Owner gates, verification authorisations, quarantine) are part of the OD-31 implementation. Authority transitions are always signed offline by their holders (§V9.16), whatever OD-31 decides.

Every option must keep:

| Rule | Content |
|---|---|
| private-key location | always only with the holder; no private key on the server, in the database, logs or backups (S35-BEN-016) |
| content signed | canonical JSON (sorted keys, UTF-8, no extra whitespace): `review_item_id`, `content_sha256`, `option`, `signer_key_id`, `scope`, `nonce` (issued by the server, single use), `issued_at`, `expires_at` (≤ 15 minutes) |
| scope | one signature covers exactly one ReviewItem (S35-UXP-016); content with two items is refused |
| replay and expiry | a second use of a `nonce` is refused; expired content is refused; after the ReviewItem content changes (different hash) the old signature is refused |
| verification | keeps the enrolled keys and the existing signature verdict path (G7 `signature_verdict`, `security/signature_verifier.py`); unenrolled or revoked keys do not count |
| API tokens | never replace a signature (S35-BEN-001, S35-BEN-005) |

**Signing helper for option B (answers LIB-R3 item 4).** Offered only after OD-31 chooses B; the command name and interface are proposals. Its purpose is to keep per-item signing convenient without relaxing any rule of the table above.

| Item | Specification |
|---|---|
| command | `lab-brain sign --in <content file> --key <own key file>` (or from standard input); runs offline, does not connect to the network, store keys or read other files |
| obtaining the content | the detail page (V4.11) offers a copyable canonical JSON block and a download, and shows an 8-character short code (the first 8 hexadecimal characters of `content_sha256`) |
| confirmation before signing | the helper shows the ReviewItem identifier, option, consequence summary, expiry and the same short code; the holder checks the short code against the web page and types `yes`; one item at a time; content with two items, or expired, is refused |
| output | a one-line signature block (with `signer_key_id`, `nonce` and the Ed25519 signature); the helper checks the format and the signature itself before printing |
| paste-back verification | checked by the server on submission (no JavaScript); a failure redisplays the form with the input kept, with distinct errors: format error, item or content hash mismatch, nonce expired or already used, key not enrolled or revoked; a format error does not consume the nonce. The JavaScript variant (per OD-24) may only pre-check the format before submission; the verdict stays on the server |
| steps | 5 steps outside the click budget: copy or download the content, run the helper, check the short code and type `yes`, copy the signature, paste back and submit |
| time and error targets | W5 median per item including signing ≤ 3 minutes, and ≥ 90% of paste-backs accepted at the first try [PROPOSED VALUES], within the 15-minute expiry (§V2.2); measured by S35-QAB-004 and reported as found; batching, defaulting or skipping signatures is never allowed |
| relation to today | `resolve` in G7 `review_cli.py` covers only Causal Warrant Gate reviews; the helper is a new implementation under OD-31 B, using the same Ed25519 keys and `signature_verdict` |

**Installation, supported operating systems and first signature (answers LIB-R4 item 2).** Offered only after OD-31 chooses B; the operating-system list and steps are [PROPOSED VALUES].

| Item | Specification |
|---|---|
| supported operating systems | Windows 10 and 11 (x64), macOS 13 or later (Apple silicon and Intel), Ubuntu 22.04 and 24.04 LTS (x64) |
| distribution | one signed installer per operating system; the release page publishes each installer's SHA-256; installs into the user's directory without administrator rights; no automatic updates, no network connection |
| installation steps | 1 download the matching installer; 2 check that its SHA-256 equals the release page (the guide gives the command per operating system); 3 install; 4 run `lab-brain sign --version`, which shows the version and the same SHA-256 |
| keys | uses the enrolled Ed25519 key file (V4.22); a holder without a key first generates and enrols one per V4.22; the helper never generates, uploads or backs up keys |
| first-signature guide | [First time signing?] on the detail page links to the help page (V4.30), one picture per step; the last step is a practice signature over a practice statement whose domain separation is `lab-brain/practice/v1`; the server answers "practice signature correct", and it never counts for any ReviewItem |
| common errors | each paste-back error (format, hash mismatch, nonce expired or used, key not enrolled or revoked) has a section on the help page, linked directly from the error message |
| acceptance | for each operating system, a person who did not write the guide follows it from download to a completed practice signature, recording the time and any step where they got stuck (S35-BEN-019) |

**If the W5 target is missed.** If S35-QAB-004 measures a W5 median including signing above 3 minutes, or a first-try paste-back acceptance below 90%, the measurements go back to the Owner together with OD-31 (for example to choose A, or to accept a longer target); until the Owner decides, the signing method, the per-item rule and the expiry stay unchanged, and the target is never met by batching or skipping signatures.

**Short code (candidate.9, answers LIB-C8 H-2).** The 8-character short code only confirms that the helper and the web page hold the same downloaded content; it is never a verification of the content. For an authority transition every custodian compares the full 64-character fingerprints decoded by the offline tool with the holder's read-back over a registered out-of-band channel (S35-SEC-026, V4.32).

### V9.15 Upload safety (S35-BEN-020)

| Item | Rule [PROPOSED VALUES, the Owner may change them] |
|---|---|
| size limits | CSV, JSON, Parquet: 100 MB; XLSX, PDF: 50 MB; archives: expanded ≤ 10 times the original size and ≤ 500 MB |
| type detection | by the file's leading signature bytes; a mismatch with the extension is refused |
| execution environment | parsing runs in a separate process (sandbox): no network, read-only file system (writes only to a scratch area), 2 GB memory limit, a CPU-time limit; 120-second parsing timeout per file, after which the process is terminated and can be retried from the failed stage |
| archives | archive bombs (expansion ratio and total limits), path traversal (`../`, absolute paths) and symbolic links are refused |
| Office files | files with macros (VBA) are refused; XLSX is read as data only and external links are not evaluated |
| XML | external entities and DTDs are disabled (against XXE and entity expansion) |
| PDF | embedded JavaScript is never run, attachments and external actions are never opened; only text and tables are extracted |
| malware | a configurable malware scan runs before parsing; when the scanner is unavailable the file is refused and recorded in the security audit; no setting can let an unscanned file through (the round-2 draft's "flag and release by hand" option was removed, a tightening) |
| raw files | still stored first and never rewritten (SAI 3.3 UX-004); a refused file is marked refused, is not parsed, and never appears among the usable data of the dataset list |
| test samples | a fixed malicious sample set: archive bomb, XML entity expansion, XLSX with macros, PDF with JavaScript, disguised extension, over-limit file, EICAR test file |

### V9.16 Authority classes, threshold transitions and the trust root (S35-SEC-009 to S35-SEC-032, Owner decisions OD-41, OD-43, OD-44, OD-45)

Rewritten in candidate.8 and revised in candidate.9. Candidate.7 let one recovery credential, after a waiting period, revoke the Owner key and install a replacement (LIB-FINAL F-1). Candidate.8 required a governance threshold for every authority transition, but a single stolen suspension credential could keep the Owner authority suspended indefinitely, and a new Owner key was not bound to the person (LIB-C8 H-1, H-2). This section is the operational summary; the normative text is S35-SEC-009 to S35-SEC-032 and Appendix E §1.1 to §1.8, whose scenarios AS-01 to AS-30 and AS-11b, positive controls PC-01 to PC-10, transition matrix TM-01 to TM-30 and invariants INV-1 to INV-16 are the acceptance. Everything here is a deferred requirement (L4); this candidate builds nothing and changes no G0 code, protocol or migration. It applies established key-management practice (NIST SP 800-57 Part 1: one purpose per key, limited cryptoperiods, explicit key states, planned compromise recovery, public keys kept to verify old signatures), k-of-n independent signatures over one domain-separated payload and identity proofing through independent channels; it introduces no new cryptographic primitive.

**Three disjoint authority classes (S35-SEC-016).**

| Class | Credential | May sign | May never sign |
|---|---|---|---|
| routine Owner authority | the one ACTIVE Owner signing key | Owner gates, research envelopes, quarantine decisions, the purpose-key enrolments of Appendix E §1.8, stops, revocations, holds, emergency suspensions, and its own loss or compromise statement | any authority transition on its own; it counts towards nothing in k |
| governance (root) authority | k of n governance keys, held offline by distinct custodians (reference 2-of-3, OD-43) | authority transitions (Owner rotation, replacement, succession; enrolment, replacement or removal of governance keys and suspension credentials; identity-record and channel changes; threshold, recovery-policy or notice-period changes; lifting a self-placed suspension), immediate narrowing actions (suspending any credential, lifting or confirming a bounded suspension), holds and their resolution | Owner gates, envelopes, reviews, causal warrants, publications or research decisions |
| recovery authority | suspension credentials (OD-41: A1, A2 or B) | bounded emergency suspensions, holds and compromise reports only | any authority transition, any replacement, revocation, succession or extension, any research decision |

No credential belongs to two classes. The routine Owner key alone, any single credential of any class, and the Owner key together with k − 1 governance keys and every suspension credential can never authorise an authority transition. No class establishes who a person is.

**Possession is not identity (S35-SEC-025 to S35-SEC-027).** A signature or proof of possession shows only that someone holds a key. The ceremony fixes an identity record with two out-of-band channels for every key holder and for the appointing authority (OD-45); every custodian who signs a transition that installs a key reaches the person through those registered channels, has the full 64-character fingerprint read from the person's own device and compares it with the payload decoded by the offline tool, and signs that verification with the transition. The 8-character short code of §V9.14 and V4.22 only checks that the right payload was downloaded. Notices go out through the custodian tools and an external log watcher, not only through this product. The five procedures are: R1 normal rotation (continuity signature of the ACTIVE key, 72 hours), R2 lost-key recovery (no continuity, 72 hours if every verification was in person, otherwise 7 days), R3 compromised-key replacement (as R2, the compromised key's signatures never count as continuity), R4 institutional succession (the appointing authority's verified attestation where one is named; when planned also the outgoing Owner's consent verified through the outgoing Owner's registered channel by every signing custodian, void once the outgoing key is suspended, reported, revoked, under investigation or contested, S35-SEC-033; 72 hours planned, 7 days unplanned), R5 governance-key or suspension-credential change.

**Bounded emergency authority (S35-SEC-028, S35-SEC-029).** Any single holder can suspend the Owner key at once. A suspension by a holder other than the Owner key lasts at most 72 hours [PROPOSED VALUE]; no single credential extends or renews it; each credential records one suspension or report per 30 days and holds a given transition once; k governance keys can confirm it (up to 30 days at a time), lift it at once, suspend the misused credential at once, or replace the key. A suspension never holds a replacement of the suspended key; it voids the key's consent to a planned succession (S35-SEC-033), and its bounds hold in every state, also with fewer than k governance keys, where only the Owner key's own statement or self-suspension leads to reconstruction (S35-SEC-036). When the maximum passes without a threshold decision the investigation stays open and every consequential operation needs an independent second authorisation (dual control) until the threshold closes it. Reading the audit record, the investigation register and the authority status is never blocked.

**Transition records (S35-SEC-018, S35-SEC-019).** Every authority record signs one canonical payload: the tag `LIB-AUTHORITY-V1`, the event type, the deployment identifier, the current epoch and the SHA-256 of the current trust-root record, the target epoch (current + 1), the complete proposed trust-root record, for a hold or resolution the hash of the pending transition, the signer's key identifier, each custodian's identity-verification statement, a fresh 256-bit nonce and an expiry of at most 7 days. Each new key carries a proof of possession. A widening transition takes effect only after a notice period of 72 hours, or 7 days for an unplanned succession, a reconstruction or a recovery with a remote verification [PROPOSED VALUES], without an unresolved hold that counts; a hold by the subject key is a contest that only a resolution with fresh identity verifications answers. One transition per subject is pending at a time, and k is re-verified at commit. The commit is atomic: the target epoch's valid entry in the external checkpoint log is the commit point. A replacement trust root must be signed by the threshold of the currently trusted epoch; a root that authorises itself is refused.

**Rollback protection (S35-SEC-020, S35-SEC-030, OD-44).** The mutable application database alone is not sufficient: a malicious database administrator can restore or rewrite it, and a configuration administrator can replace the trust file. The external anchor is the authority checkpoint log outside the deployment's administrative domain (create-only objects keyed by epoch and payload hash, retention-locked, or a public append-only transparency log, per OD-44) together with each custodian's offline copy of the latest signed checkpoint. After every start, no Owner or governance action is served until a read of the log has confirmed the trust root; invalid or under-signed log objects are ignored and alerted; after 15 minutes without the log following a confirmed read, only read-only and narrowing actions are served (shown on V4.16 and V4.22).

**Ceremony and custody (S35-SEC-009, S35-SEC-021).** The initial ceremony is attended by the Owner, every custodian and a keyless witness, who checks each person in person and records their identity record; each holder generates their own key offline and proves possession; the genesis record (epoch 1) is signed by every key it lists, carries the hash of every identity record and is the first entry of the checkpoint log; its SHA-256 is the genesis fingerprint, kept on paper by the Owner and every custodian. Each governance key lives on a hardware token or air-gapped device in a separate location, never on a networked deployment host or in a password manager the deployment can reach. Governance keys prove possession at least yearly and rotate at least every 36 months; the Owner key rotates at least every 24 months [PROPOSED VALUES].

**Key states.**

| State | Meaning | What its signatures count for |
|---|---|---|
| ACTIVE | the current key for its one purpose | everything its class may sign |
| SUSPENDED | Owner key: a bounded, threshold-confirmed or self-placed suspension; governance key or suspension credential: its holder's report or an immediate threshold suspension | Owner key: only stops, envelope revocations, its own statement and holds, which count once per transition while it is suspended by a single holder or by itself and count for nothing after a threshold suspension (S35-SEC-035); governance key and suspension credential: nothing |
| ROTATED | replaced by a committed transition | records recorded before its end keep their results; later ones count for nothing |
| REVOKED | lost, compromised or ended by an unplanned succession; never reinstated | after a compromise, records recorded inside the affected period are SUSPECT and QUARANTINED |

"Recorded time" is always the time the database, the append-only security audit record and, for authority events, the external checkpoint log accepted the record, never a time its signer claims; a back-dated signature does not become valid.

**OD-41: suspension credentials.** A suspension credential stops for a bounded time; it never replaces. A1: one offline credential held by the Owner away from the deployment; A2: one credential held by a custodian the institution names at the ceremony; B: each governance custodian also holds a suspension credential. Recommendation: B for an institution, A2 for a single-Owner deployment with an institution behind it, A1 only for a single-Owner self-hosted deployment. Unplanned succession under every option is signed by the governance threshold (S35-SEC-013), not by a suspension credential.

**OD-43: governance threshold.** Reference configuration 2-of-3 independent offline governance keys, each held by a different named custodian (A); an institutional configuration such as 3-of-5 that the start-up check proves to keep P1 to P6 of S35-SEC-017 (B). Recommendation: A, with the Owner and two persons other than the Owner as custodians who are not ADMINs of the deployment. Before the decision no governance key exists: no authority transition is possible, and a lost or compromised Owner key leaves the deployment suspended until controlled reconstruction.

**OD-44: external checkpoint log location.** A storage account outside the deployment's administrative domain with a compliance-mode retention lock (A, recommended, administered by the institution or the Owner and not by the deployment's operators), or a public append-only transparency log (B). Before the decision no authority transition is offered.

**OD-45: appointing authority and bounds.** Whether an institutional appointing authority is named (recommended for an institution: its research office), and the bounds of emergency authority (72 hours, one per 30 days, 30-day confirmations, 24-hour enrolment notice; from candidate.10 also the 12-hour response target for Owner-signed enrolment notices and the 30-day minimum age of an Owner-enrolled second-authoriser key; from candidate.11 the same minimum age for a second-authoriser key of every enroller, timed by the external checkpoint log). Without an appointing authority an unplanned succession is impossible and only controlled reconstruction remains.

**Operational scenarios (each is part of the deterministic acceptance of Appendix E §1.2).**

| Situation | Result | Scenario | Statements |
|---|---|---|---|
| routine Owner-key rotation | the Owner key, the new key's proof of possession and k governance keys sign, each custodian having read back the new fingerprint with the Owner over a registered channel; after 72 hours without a hold the new epoch commits | PC-01 | S35-SEC-010, S35-SEC-027 |
| stolen Owner key | every authority transition the thief signs is refused and announced; any holder suspends the key; approvals signed before the suspension become SUSPECT once the compromise is declared; its continuity signature no longer counts | AS-02, AS-14, AS-26, AS-28 | S35-SEC-010, S35-SEC-016, S35-SEC-023, S35-SEC-027 |
| stolen suspension credential | one suspension of at most 72 hours and one hold per transition; repeats refused; k governance keys suspend the credential at once; afterwards consequential work needs dual control until the investigation is closed | AS-03, AS-16, AS-18 to AS-20, PC-06, PC-08 | S35-SEC-011, S35-SEC-028, S35-SEC-029 |
| Owner key plus one governance key stolen | every transition is refused: one governance signature is below k = 2 | AS-04 | S35-SEC-016, S35-SEC-017 |
| Owner key lost | suspended at once; k custodians verify the Owner and the new fingerprint, in person or by a call they place to a registered channel; effective after 72 hours, or 7 days with a remote verification | AS-05, PC-02, PC-07 | S35-SEC-011, S35-SEC-027 |
| administrator substitutes the new key or a contact | every custodian's tool shows the substituted key; the read-back over the registered channel fails; no one signs | AS-17, AS-22 | S35-SEC-026 |
| one governance key lost | it stops counting at once; the remaining k sign the enrolment of its replacement | AS-06, PC-03 | S35-SEC-021 |
| custodians unavailable | a bounded suspension ends after 72 hours; routine work continues; consequential work under dual control; daily escalation | AS-23 | S35-SEC-028 |
| fewer than k governance keys left | routine work continues while the Owner key is ACTIVE; every transition is refused; if the Owner key is then lost too, controlled reconstruction with a 7-day notice | AS-07 | S35-SEC-014 |
| ADMIN, database superuser or implementation agent edits keys, restores a backup, pre-empts the log or installs a self-signed root | refused at start-up or ignored by every reader, reported, and recorded as a security audit event | AS-08, AS-09, AS-11, AS-11b, AS-21 | S35-SEC-015, S35-SEC-020, S35-SEC-030 |
| replay of an old signed transition | refused: stale epoch and record hash, seen nonce | AS-10 | S35-SEC-018 |
| planned or unplanned succession | identity verified out of band; unplanned needs the appointing authority's verified attestation and 7 days; a forged appointment is refused | AS-12, AS-27, PC-10 | S35-SEC-013, S35-SEC-027 |
| historical replay | two full replays give identical five-dimensional results for every record | AS-13 | S35-SEC-012, S35-SEC-022 |
| compromise investigation | affected records and their dependents are QUARANTINED and listed on V4.31; release per record by an independent reviewer plus a valid Owner key; a report by another holder that the threshold rejects ends its provisional quarantine | AS-14, AS-19, PC-05 | S35-SEC-023, S35-UXP-042 |
| crash, concurrency or two transitions on one subject | exactly one transition commits per epoch; a second transition on the same subject is refused; k re-verified at commit | AS-15, AS-24 | S35-SEC-019, S35-SEC-029 |
| puppet enrolment by a stolen Owner key | announced, delayed 24 hours, held by a custodian and lapses | AS-29 | S35-SEC-031 |
| Owner stops while the key is suspended | through the Owner-bound account session with MFA | PC-09 | S35-SEC-032 |

**Relation to the G0 trust boundaries.** The pinned review-key enroller, the automated signature verifier (003h) and its verdicts, measurement keys and reviewer enrolment keep their own rotation and revocation rules; this section does not change them. It adds two L4 tightenings: an enrolment or pin created by an Owner record inside an affected period is SUSPECT too, and an Owner-signed purpose-key enrolment waits 24 hours and can be held (Appendix E §1.8). Candidate.11 adds a third that changes no G0 rule: during an investigation of the Owner key, a reviewer or verification-authorizer key acts as a second authoriser only if its enrolment entered the external checkpoint log at least 30 days before (S35-SEC-034). Causal confirmation (S35-CWG-002) never treats an Owner signature as evidence, so a SUSPECT Owner record blocks only the actions that need Owner authority and by itself changes no claim state.

**Residual risk (stated as it is).** A compromise of a full governance quorum (k governance keys) is not defended against; k custodians all deceived through the person's own registered channels, or an appointing authority colluding with k custodians, can install a key; a stolen suspension credential can still cause one 72-hour suspension and one hold per transition before the threshold removes it. Rows written directly by a database superuser are found only by audit (as the existing residual of Appendix E §8). Today (G7) the Owner acts through the database schema-owner role and has no Owner signing key; this section is the L4 target, not the current state.

## V10 Non-functional requirements

### V10.1 Availability (S35-NFR-001, Owner decision OD-25)

- Objective: monthly availability of hosted deployments ≥ 99.5% [PROPOSED VALUE, OD-25], about 3.6 hours of unavailability a month at most. Until OD-25 is decided this is an internal objective, not an external commitment: no contract, product page or report presents it as a service level the customer can rely on.
- SLI: from a location outside the application host, one synthetic check per minute covering three things: the readiness endpoint, the sign-in page and one API read. A check succeeds only if all three succeed. SLI = successful checks ÷ all checks over a rolling 30-day window.
- Excluded: planned maintenance announced 48 hours ahead, at most 4 hours a month.
- Raw check results are kept for 13 months and the SLI can be recomputed.
- Error-budget policy (answers LIB-R3 item 12): the budget is the 0.5% of the rolling 30-day window that may fail, about 3.6 hours (30 × 24 × 0.005). When it is spent, releases freeze: hosted deployments receive only fixes for reliability, security or data integrity until the 30-day SLI is at least 99.5% again; the freeze's start, end and every release made during it are recorded and checked in the monthly review (item (5) of the S35-NFR-001 review). Burn-rate alerts are in §V10.4.
- Self-hosted deployments: operated by the customer; the product provides the same synthetic-check configuration, dashboard and operations manual, and commits to no objective.

### V10.2 Data volume (S35-NFR-002)

Per organisation: 10 million measurements, 100,000 claims, 1,000 campaigns, 200 accounts [ASSUMPTION, corrected before L4 from the records of S35-PRD-004].

Sustained write load (answers LIB-R4 item 8) [PROPOSED VALUES]: 30 minutes at the data volume above with 50 concurrent users, of whom 10 import data continuously, 10 create or advance campaigns, and the rest read.

| Metric | Limit |
|---|---|
| server p95, reads | < 300 ms |
| server p95, synchronous writes (excluding the asynchronous work of §V10.11) | < 1 s |
| error rate | < 0.1% |
| queue wait | within §V10.11 (p95 ≤ 30 s) |

Recorded once a minute; the run passes only if every value stays within its limit for the whole period; the report attaches the data-generation script, the load script and the hardware specification.

### V10.3 Observability (S35-NFR-003)

- Tracing: OpenTelemetry; spans from the screen request → API → job → tool.
- Metrics: RED per route; queue depth, dead letters, ReviewQueue depth, cost reservations; age of the last external authority checkpoint (S35-SEC-020).
- Health checks: `/healthz/live` (process alive), `/healthz/ready` (database, queue and secrets available); the existing `/healthz` (`app.py:483`) stays as a compatibility alias for one release cycle.

### V10.4 Alerts and incident handling (S35-NFR-004)

| Level | Definition | Notification | Response | Post-incident review |
|---|---|---|---|---|
| S1 | data-integrity or security incident; total outage | page on-call immediately | acknowledged within 15 minutes | within 5 working days |
| S2 | a main job (any of W1 to W7) unusable | page on-call immediately | acknowledged within 1 hour | within 5 working days |
| S3 | partial degradation with a workaround | notify in working hours | 1 working day | optional |
| S4 | cosmetic or text problem | ticket | next release cycle | not needed |

Alert rules: SLI burn rate (14.4× over a 1-hour window, 6× over a 6-hour window), 3 consecutive readiness failures, growing dead letters, a failed audit hash-chain verification (always S1), and a checkpoint mismatch or an authority checkpoint older than 15 minutes (always S1, S35-SEC-020). Post-incident reviews are blameless and contain the timeline, root cause, improvement items, owners and deadlines.

### V10.5 Backup and site disaster recovery (S35-NFR-005)

| Situation | RPO | RTO | Approach |
|---|---|---|---|
| single host or service failure | ≤ 1 hour | ≤ 4 hours | continuous WAL archiving plus daily full backups; restore on the same site or a new host |
| **loss of a whole site** (data centre, cloud region) | ≤ 1 hour | ≤ 24 hours [PROPOSED VALUE] | an encrypted copy of the backups in a **different geographic region**; rebuild on another site from the off-site backups (infrastructure as code), restore the database and object storage, recover secrets (secret backups kept apart from data backups, S35-BEN-016) |

**Authority reconciliation after every restore (candidate.8, S35-SEC-020).** A restored database may hold an older authority state than the one in force. Before any action that needs Owner or governance authority, the restored deployment reads the external checkpoint log and re-applies every logged authority event after the restored point; until it has done so it serves only read-only and narrowing actions. A suspension, revocation or rotation recorded after the backup was taken is therefore still in force after the restore, and no key the checkpoint log shows SUSPENDED, ROTATED or REVOKED is accepted.

Backups are kept for 35 days; a restore drill runs every quarter and a site-loss drill (using only the off-site backups) once a year. Drill records contain the timings, the latest restorable point, the evidence-bundle replay result and the authority reconciliation result: in the drill, a suspension recorded 10 minutes before the incident time is still in effect after the restore (S35-NFR-005). Self-hosted customers configure off-site backups per the operations manual; the product provides configuration templates and drill scripts.

### V10.6 Closed networks (S35-NFR-006)

A self-hosted deployment can run on a network that allows only an egress allow-list; external language models are reached only through the project's egress policy; local models can complete W1 to W7. The external checkpoint log of S35-SEC-020 is reachable through the same allow-list, or, under OD-44 A, hosted in an account the institution administers inside its own network boundary but outside the deployment's administrative domain.

### V10.7 Upgrades (S35-NFR-007)

Rolling upgrades; simulator workers hand over with fencing; replaying the same evidence bundle before and after an upgrade gives the same result. Acceptance per S35-NFR-007: a rolling upgrade while a simulator worker runs a long fake job leaves the job uninterrupted and completed.

### V10.8 Retention (S35-NFR-008)

| Data | Retention [PROPOSED VALUES, the Owner may change them] | At expiry |
|---|---|---|
| research evidence and claim events | for the life of the organisation | never deleted for retention |
| raw files | for the life of the organisation | never deleted for retention |
| reports and evidence bundles | for the life of the organisation | never deleted for retention |
| authority records and checkpoint log entries | for the life of the organisation | never deleted for retention |
| application logs | 30 days | deleted |
| traces | 14 days | deleted |
| security audit records | at least 1 year (longer where regulation requires) | archived at expiry; the hash-chain head is kept |
| backups | 35 days | deleted on rotation |
| session and token records (expired) | 90 days | deleted |
| notifications | 90 days | deleted |
| wizard drafts | 30 days without update | deleted |
| raw synthetic-check results | 13 months | deleted |

Every expiry run is recorded in the security audit record.

### V10.9 Organisation exit (S35-NFR-009; destruction pending Owner decision OD-42)

Applies only to hosted deployments. Self-hosted customers handle it themselves.

**Before OD-42 is decided (default)**:

1. The Owner requests the exit: re-authentication plus signature (D14).
2. The system produces a complete export (evidence bundles, raw files, reports and audit records), downloadable for 30 days.
3. After 30 days, or earlier on the Owner's confirmation: all of the organisation's accounts and tokens are deactivated and an exit record is kept.
4. **No data key is destroyed and nothing is deleted**; data is kept per the retention periods (§V10.8).

**If OD-42 allows destruction**, after step 3:

5. The data keys (S35-BEN-016) of the deployment (OD-28 A: the data keys of one hosted deployment's database, object storage and backups) or of the organisation (OD-28 B, C: that organisation's data keys) are destroyed, so that neither online data nor backups can be decrypted again; the Owner signing key, governance keys and suspension credentials are outside the destruction, and public keys and signature history are handled per the OD-42 option.
6. Backups disappear within the 35-day rotation.
7. A deletion certificate record (date, scope, key identifiers, performer) is produced, given to the Owner and kept in the platform audit.

**Relation to "evidence is append-only" (answers LIB-R4 item 12)**: the round-3 draft decided by itself that "destruction at exit does not violate append-only". That judgement is not the candidate's to make: destruction ends evidence and negative results together and may relax S35-EVI-001 and S35-GOV-008, so it became Owner decision OD-42 and S35-ISSUE-38, with options and costs in `decisions-and-review.md` (A cryptographic erasure, B export and deactivation only, C destroy content but keep the hash list). Before the decision only steps 1 to 4 above are offered. **Per-record withdrawal** (for example a data subject's deletion request) conflicts with append-only and is S35-ISSUE-32; before a decision no per-record deletion is offered, and it is not worked around in any way.

### V10.10 Self-hosted deployments (S35-NFR-010)

| Item | Content [PROPOSED VALUES, corrected before L4 per S35-PRD-004 and OD-38] |
|---|---|
| platform matrix | Linux x86_64; Docker Compose (single host) and Kubernetes (multi-node); PostgreSQL 17 with pgvector (as the existing `compose.yaml` and the CI service `pgvector/pgvector:pg17`); Python ≥ 3.12 (`pyproject.toml`) |
| minimum specification (without local models) | 4 vCPU, 16 GB memory, 200 GB SSD |
| recommended specification (local models completing W1 to W7) | 16 vCPU, 64 GB memory, 1 TB SSD, plus one GPU with ≥ 24 GB memory; or external language models instead (through the project egress policy, S35-NFR-006). Actual needs depend on the chosen local model and are corrected by measurement before L4 [ASSUMPTION] |
| installation tools | offline installation bundle (container images, dependencies, migrations, hash list); `lab-brain admin check-config` (configuration check); database migrations; post-installation readiness check |
| installation target | a new installation in ≤ 10 steps and ≤ 60 minutes following the manual (clean host at the minimum specification) |
| upgrades | every release has upgrade notes; direct upgrades from the previous two versions are supported; the upgrade tool reports versions, migrations and readiness before and after; migrations per S35-BEN-015 |
| closed networks | see §V10.6 (S35-NFR-006) |
| backups | see §V10.5; off-site backups configured by the customer |
| support model | per OD-38; nothing is promised before the decision |

`lab-brain admin check-config` is a proposed new command and does not exist today.

### V10.11 Background job performance (S35-NFR-011)

Answers LIB-R3 item 13. Measurement conditions as in §V8.8 (the data volume of S35-NFR-002, a fixed seed, a test host with production specifications); each item runs at least 20 times, recording host, database and software versions. All numbers are design targets [PROPOSED VALUES], not measurements.

| Background job | Target (p95) | Related statements |
|---|---|---|
| 10 MB CSV import (upload to dataset available) | ≤ 60 s | S35-BEN-020 |
| 100 MB CSV import (upload to dataset available) | ≤ 10 minutes; the parsing stage within its 120-second limit | the size limit and parsing timeout of S35-BEN-020 |
| bilingual report and evidence bundle (campaign with 10,000 evidence items) | ≤ 5 minutes | S35-UXP-018 |
| 1 GB evidence-bundle export | ≤ 15 minutes | S35-BEN-012 |
| queued job starts running | ≤ 30 s | S35-BEN-011 |
| progress page shows a new step | ≤ 15 s after the event | S35-FEN-011 (the no-JavaScript variant refreshes every 10 seconds) |
| search | not separately set; per S35-FEN-010 (p95 < 300 ms), not relaxed here | S35-FEN-010 |

## V11 Quality assurance (S35-QAB-001 to 005)

### V11.1 Traceability checklist per L stage (S35-QAB-001)

1. Every requirement of the stage has a row in traceability.md.
2. Every complete or partial status has an obtainable evidence path.
3. A sample of 10 confirms that the evidence supports the status.
4. `check_candidate.py` passes.

### V11.2 CI must pass from L4 (S35-QAB-002)

Types, lint, unit, contract (OpenAPI), e2e, migrations, secret scanning, dependency security scanning, accessibility (axe). Nothing is added for L1 to L3.

### V11.3 Screen scoring sheet (S35-QAB-003)

| Item | Points | Focus |
|---|---|---|
| Nielsen's ten heuristics | 40 (4 each) | visibility of system status, match with the real world, user control, consistency, error prevention, recognition rather than recall, flexibility, minimalism, error recovery, help |
| five states | 15 (3 each) | copy and next steps match the screen card |
| dangerous operations | 10 | match §V5 |
| numeric display | 10 | match §V6 |
| bilingual | 10 | no missing text, no truncation, identical numbers |
| accessibility | 15 | axe finds 0 critical and serious violations; keyboard completion |

A screen passes only with ≥ 90 points and no severe problem. The reviewer may not be the screen's implementer.

### V11.4 Real-user research (S35-QAB-004, L5)

The study protocol is registered in advance (tasks, definition of success, SUS questionnaire version); at least 5 participants per main role; W1 to W7 success rate ≥ 90%; SUS target 80, reporting the mean and confidence interval as found; a missed target is never changed. Source of the SUS benchmark: Brooke (1996), the 10-item scale; Sauro (2011, *A Practical Guide to the System Usability Scale*) collected about 500 studies with a mean of about 68, with 80 near the top 10%. 68 is an external literature mean, not a measurement of this product. This appendix contains no user research results. The study also measures the time to first value of S35-PRD-003 and the W5 time including signing (§V2.2), reporting medians and maxima as found; a missed target is reported as it is, the target is not changed, and the target is never met by batching or skipping signatures.

### V11.5 Security (S35-QAB-005)

An OWASP ASVS 4.0 Level 2 mapping; an external penetration test or equivalent independent review, whose cost needs the Owner's approval; every high-risk finding is fixed.

## V12 Relation to existing specifications

| Existing specification | How this appendix treats it |
|---|---|
| SAI 3.3 UX-001 to UX-007 | all kept. UXP-027 and 028 restate them; screen cards cite UX-004 (store the raw file first), UX-005 (the single review surface), UX-007 (derived health) |
| SAI 3.3 SEC-001 to 004, OPS-001 to 004 | kept; BEN-008 cites SEC-002; BEN-011 extends OPS-001; NFR-003 extends OPS-003 |
| Appendix E (governance and security) | account roles are still only ADMIN and MEMBER; governance identities unchanged; read-only project authorisation is OD-30 / S35-ISSUE-30 and not offered before the decision |
| Appendix E §4 (Automation never signs for the Owner) | server-held private keys or signing on a holder's behalf (HSM included) are not allowed; the signing method is Owner decision OD-31 (§V9.14); no browser signing before the decision |
| G7 `accounts/projects.py` (memberships and opening projects only by an active ADMIN) | opening, archiving (D10) and memberships (D12) only by an active ADMIN; a project OWNER membership holds only LLM_EGRESS; a relaxation is OD-40 / S35-ISSUE-36 and not offered before the decision (§V2.1) |
| Appendix E §4 (publication only of claims meeting S35-CWG-002) | D11 is offered only when every claim meets S35-CWG-002, otherwise there is no share button (§V5) |
| Appendix E §1 (the Owner signs with an enrolled key) and §1.1 to §1.5 (candidate.8) | the three authority classes, the governance threshold, transition records, the external checkpoint log, signature status dimensions and compromise quarantine follow S35-SEC-009 to S35-SEC-024 (§V9.16, V4.22, V4.31); governance threshold OD-43, suspension credentials OD-41 and checkpoint log OD-44; before those decisions no authority transition is possible |
| S35-EVI-001, S35-GOV-008 (append-only, negative results kept) | destruction at organisation exit is OD-42 / S35-ISSUE-38; before the decision only export and deactivation (§V10.9); compromise quarantine never deletes, edits or re-signs a record (S35-SEC-023) |
| Appendix E §7 (only the Owner stops) | the only stop is D1a; creator cancellation D1b is not offered before OD-33, and under B is only a request for the Owner to decide; tools, queues and progress pages have no cancel button |
| G7 `migrations/002f_…`, `012t_owner_quarantine.sql` (Owner quarantine) | researchers only propose (D13a); the Owner decides and signs at an Owner gate (D13b); append-only and irreversible, with no lifting |
| SAI 3.5 §2.3 claim ladder | mapped row by row in §V1.8; each L stage may say only the sentence that table allows |
| Appendix F (interface) | every screen and display rule of §1 kept; this appendix adds the screen cards and states |
| Appendix G (release) | domains are installed only through the release process; single-site deployment corresponds to OD-28 option A |
| SAI 3.5 §0.3 | conflicts follow §V0.1: recorded as a specification issue and the affected work stopped, never resolved by "the stricter one wins" on one's own |

This appendix relaxes no existing governance. Every place that could be a relaxation became an Owner decision or an issue: `script-src` (OD-24, S35-ISSUE-31), browser signing (OD-31, S35-ISSUE-35), creator cancellation (OD-33, S35-ISSUE-34), read-only project authorisation (OD-30, S35-ISSUE-30), per-record withdrawal (S35-ISSUE-32), SAML and SCIM (OD-39), project OWNER managing members (OD-40, S35-ISSUE-36), destruction at organisation exit (OD-42, S35-ISSUE-38). The single confirmation of D1a replaces a step that the round-1 draft itself added, not an existing statement (§V5). The round-3 self-check reverted the round-2 draft's wordings that were wider than G7: "project manager" (D10, D12, D13a), ADMIN changing the egress policy (D8), reviewer keys revoked by the Owner (D15), manual release of unscanned files (§V9.15). Candidate.8 tightened the Owner-key lifecycle of candidate.7 (single-credential recovery) into the threshold model of §V9.16.

## V13 Index of Owner decisions and issues

| No. | Subject | Where in this appendix | Default before the decision |
|---|---|---|---|
| OD-24 | front-end architecture and CSP | §V8.1, §V8.2 | server pages; CSP-T0 (`script-src 'none'`) |
| OD-25 | hosted availability objective | §V1.5, §V10.1 | internal objective only; no external commitment |
| OD-26 | research data package format (RO-Crate or not) | §V9.8, §V9.13 | evidence bundles and CSV only |
| OD-27 | pricing model (every option is an [ASSUMPTION]) | §V1.5 | no price in the interface (S35-PRD-006) |
| OD-28 | deployment and tenancy form | §V1.4 | design for option A; no multi-tenant build |
| OD-29 | whether the proposed rewrite of S35-GOV-002 is a relaxation | SAI 3.5 §2.2.1 | S35-GOV-002 keeps its candidate.5 text and acceptance, in force; the proposed text in §2.2.1 has no effect |
| OD-30 | read-only project authorisation (proposed ADR-0019) | §V2.1 | no read-only role |
| OD-31 | signing method (WebAuthn or hardware key / detached signatures; server signing never allowed) | §V4.11, §V8.1, §V9.14 | no browser signing; command line (today only Causal Warrant Gate reviews) |
| OD-32 | which L stage P35-2 belongs to | amendment §4.1; roadmap §5 | option A: P35-2 at L3 |
| OD-33 | creator cancellation of campaigns | §V5 D1b | not offered; only the Owner stops |
| OD-34 | Lumerical licensing model | §V1.5 | nothing promised |
| OD-35 | SOC 2 or ISO/IEC 27001 | §V1.5 | nothing claimed or promised |
| OD-36 | data processing agreement (DPA) and sub-processor list | §V1.5 | not offered; hosted deployments not sold |
| OD-37 | export-control determination and data residency | §V1.5 | nothing promised |
| OD-38 | support model for self-hosted deployments | §V1.5, §V10.10 | nothing promised |
| OD-39 | SAML 2.0 and SCIM 2.0 | §V9.5 | not offered; OIDC and local accounts only |
| OD-40 | whether a project OWNER membership may manage the project's members or archive it | §V2.1, §V5 D10, D12 | no; only an active ADMIN (as G7) |
| OD-41 | holders of suspension credentials (A1 Owner offline credential / A2 institution custodian / B every governance custodian); suspension only, never replacement | §V9.16, §V4.22 | no suspension credential; only the Owner key and, after OD-43, governance keys can suspend |
| OD-42 | whether organisation exit may destroy data (may relax S35-EVI-001, S35-GOV-008) | §V10.9, §V5 D14 | export and deactivation only, no destruction |
| OD-43 | governance threshold configuration (reference 2-of-3 offline keys with named custodians / institutional k-of-n keeping P1 to P6) | §V9.16, §V4.22 | no governance key: no authority transition possible; a lost Owner key leaves the deployment suspended until controlled reconstruction |
| OD-44 | location of the external authority checkpoint log (retention-locked storage outside the deployment's administrative domain / public transparency log) | §V9.16, §V10.5, §V4.16 | no checkpoint log: no authority transition offered |
| S35-ISSUE-28 | language of normative text | header | RESOLVED in candidate.8: this appendix is English and normative; the zh-TW version is an informative companion |
| S35-ISSUE-30 | read-only role and authorisation granularity | §V2.1 | as OD-30 |
| S35-ISSUE-31 | `script-src` relaxation versus today | §V8.2 | today's prohibition kept |
| S35-ISSUE-32 | per-record withdrawal versus append-only | §V10.9 | no per-record deletion |
| S35-ISSUE-33 | L table and roadmap prerequisites disagree (P35-4 needs P35-2) | amendment §4.1 | as OD-32 |
| S35-ISSUE-34 | creator cancellation versus Appendix E §7 | §V5 | as OD-33 |
| S35-ISSUE-35 | browser signing, CSP and Appendix E §4 | §V8.2, §V9.14 | as OD-31 |
| S35-ISSUE-36 | the undefined "project manager" versus G7 "membership is an administrator's decision" | §V2.1, §V5 | as OD-40 |
| S35-ISSUE-37 | Appendix E did not define the Owner key lifecycle | §V9.16 | candidate.8 threshold model; transitions wait for OD-41, OD-43 and OD-44 |
| S35-ISSUE-38 | destruction at organisation exit versus append-only | §V10.9 | as OD-42 |
| S35-ISSUE-39 | stale branches may mislead new agents (`sai-3.5-master-specification`, `main`) | master §0.6.5 | follow the branch map; a pointer commit only with write access and the Owner's approval |
| S35-ISSUE-40 | single-credential takeover in candidate.7 (LIB-FINAL F-1, F-2) | §V9.16, §V4.22, §V4.31 | threshold model of S35-SEC-016 to S35-SEC-024; transitions wait for OD-43 and OD-44 |
