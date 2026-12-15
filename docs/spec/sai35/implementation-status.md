# SAI 3.5 — Appendix L: Implementation status

Version: `3.5.0-master-candidate.10` · Inspected: 2026-11-04, candidate.3 (candidate.1: 2026-11-02).
Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`. G0 is NOT PASSED.
Authority: informative. The status column is checked against the
[registry](normative-statements.yaml); evidence paths are checked to exist at their commits when
those commits are present. Supersedes the `3.5.0-discovery-candidate.1` version of this file (kept
in git history).

This page says what exists, by source inspection, and what does not. A file is evidence of code,
never of scientific capability. Nothing here was re-run for this document except the documentation
checkers; the test and mutation figures quoted below are those recorded by each line's own report.

## 1. Lines of development

| Line | Commit | Content | Integration |
|---|---|---|---|
| SAI 3.4 integration line | `integration-integrity-accounts` @ `a38ad63` (this candidate's base) | `f3fadf6` code plus the SAI 3.4 documents: governed research workflow, debate, admission, least-cost verification, Causal Warrant Gate V1.1, accounts, deterministic Lumerical mock | — |
| G0 line (WS1) | `g0-reliability-authenticity-closure` @ `f41758c` (from `58c68be`) | prospective evidence (`011p`, `011s`), spend administration (`011t`), account audit (`011u`), local endpoints not free (`011v`), signed verification authorizations (`011w`), frozen blind-evaluation inputs and environment checks; its report records 3567 passed / 0 failed on the full PostgreSQL suite and a 910/911 then 1/1 mutation battery | **not integrated**; awaits the Independent Chief Auditor; G0 NOT PASSED |
| G0 read-path closure | `g0-authorization-read-path-closure`, pushed (from `f41758c`; source code at `2a96ee8`, no source change after it; local head observed at `367163b`; the final head is reported by the lead) | fixes the forged-authorization read-path bypass an auditor found on WS1: a SUPPORTS of a post-screening hypothesis is admitted to decision inputs only when its authorization verifies, fail closed without a verifier; acceptance blind scores require both the runner's and an independent evaluator's environment verification, other scores are labelled diagnostic; as reported there, full PostgreSQL suite 3583 passed / 0 failed, complete mutation battery 928/929 at `2a96ee8` with the one survivor killed afterwards by an added test | **fixed on this pushed, unmerged branch, pending independent audit** |
| Discovery line (WS2) | `discovery-loop-offline` @ `118a4ac` (from `58c68be`) | offline Discovery Loop v0 (`src/lab_brain/discovery/`), ring-resonator catalog pinned by digest, seeded synthetic worlds, baselines B0/B1/B2, frozen benchmark evidence | not integrated; not independently reviewed |
| Independent discovery evaluation | `discovery-independent-evaluation` @ `d7ec9f2`, from `118a4ac` | protocol (roles, sealing, held-out families, realized-cost curves, arms A/B/C), hidden-world format and loader, cost–discovery curves and held-out-family runs on same-author worlds | pushed; not reviewed; no independent world author yet, so no independent result; same-author results show force-fitting on held-out families and no realized-cost-matched comparison |

| G0 security assurance | `claude/lib-implementation-agent-47evs0-g0` @ `47451e1` (from `367163b`) | reader inventory R1–R14 with negative and positive controls for forged, rogue-authority, tampered, replayed and revoked authorizations; fixes a forged SUPPORTS reaching belief through the belief projection (`SUPPORT_UNVERIFIED`); finding F2 open: the services' role can register transition policies and so make any hypothesis SUPPORTED; DB-trust analysis and evaluator-attestation design (`docs/audit/g0-security-assurance-2026-11-04/REPORT.md`); CI run `41786976679` success | pushed; not merged; not independently audited; G0 NOT PASSED |
| G0 F2 closure | `claude/lib-implementation-agent-47evs0-g0-f2` @ `24fae8b` (from `47451e1`) | owner-only TransitionPolicy registration (Owner-approved 2026-11-04): `grant_database_roles` revokes writes on `transition_policies`, migration `011x` refuses non-owner inserts, owner command `lab-brain admin register-policies`; strict-xfail regression test (commit `4f646bc`) then fix (`b56b5a6`); full PostgreSQL suite 3617 passed / 4 skipped and default suite 2348 passed at `ef5d713`; 6 `f2_*` mutants killed; residual risks R-1…R-8 (`docs/audit/g0-f2-closure-2026-11-04/REPORT.md`) | pushed; not merged; not independently audited; G0 NOT PASSED |
| Discovery safety v1.1 | `claude/lib-implementation-agent-47evs0-discovery-v11` @ `ed442bb` (from `0928602`; design frozen `53bd2a9`) | refit-coverage bypass reproduced in v1.0 and closed (signal set recomputed after every observation); Holm-corrected per-experiment checks; new held-out seeds drawn after the freeze: force-fit B2/B3/B4 = 80/6/4 of 195 at budget 12, correct in-catalog identifications 211/160/156 of 240; equal caps only (the frozen engine has no anytime answers, so checkpoint comparisons are COST_UNMATCHED); full PostgreSQL suite 3816 passed / 4 skipped; 8 mutants killed (`docs/reports/discovery-safety-v1.1.md`) | pushed; not merged; engineering evidence only; not connected to research execution |
| G0 trust boundaries | `claude/lib-implementation-agent-47evs0-g0-trust` @ `e2872de` (from `24fae8b`) | R-2: migration `011y` and a REVOKE make `diagnostic_declaration_sets` owner-only (the services' role could weaken the SQL confirmation gate, block confirmations and deny service); R-3: the belief projection re-derives only under policies the installed code declares, with equal content (`UNDECLARED_POLICY`); R-1: every stored decision's snapshot must equal the stored relations, condition matches and attestation authority classes (`EVIDENCE_UNVERIFIED`); strict-xfail reproductions at `176ef76` (6 attacks succeed), 15 trust tests pass after; full PostgreSQL suite 3632 passed / 4 skipped and default suite 2348 passed at `5965984`; 16 `trust_*` mutants killed; residual T-1…T-7 (`docs/audit/g0-trust-boundaries-2026-11-08/REPORT.md`) | pushed; not merged; not independently audited; the `011y` privilege change needs Owner approval; G0 NOT PASSED |
| Discovery safety v1.2 | `claude/lib-implementation-agent-47evs0-discovery-v12` @ `e778cc4` (from `ed442bb`; design frozen `50549e2`) | root cause of v1.1's low-budget losses: budget exhaustion by the engine's replicates (57 of 62 at budget 12), not false alarms; gate-led allocation (engine on an anytime ladder to half the budget through a replay laboratory, then the simplest adequate hypothesis is probed); evaluator-owned prediction ledger (registered before data, Holm, risky predictions); grammar-based discovery (2,892 shapes) with registered prospective tests; scored under candidate.4 on new held-out seeds: family left in, B5 SUPPORTED exact 125/195/226/229 of 240 at budgets 8/12/24/48 (B4 own answers 63/155/233/235); family removed, validated new 30/57/61/62 of 195 with SUPPORTED errors 6/3/3/5 (B4 own force-fits 0/3/1/1); noise-only benchmark lost (0/25 at 24 and 48); B2–B4 have no SUPPORTED answer; full PostgreSQL suite 3842 passed / 4 skipped; 8 mutants killed (`docs/reports/discovery-safety-v1.2.md`) | pushed; not merged; engineering evidence only; the grammar's author had read the catalog; not connected to research execution |
| G0 boundary round 4 | `claude/lib-implementation-agent-47evs0-g0-boundary4` @ `5dc4d59` (from `e2872de`) | T-2: SECURITY DEFINER write gate `belief_transition_record` / `belief_admission_record` (migration `011z`) refuses omitted conflicts, ungated independence counts and writer-supplied times; T-3: irreversible owner quarantine `lab-brain admin quarantine` (`012t`), rows kept; R15: events the projection does not count are marked; R-4: owner-only `review_queue_policies` (`010d`); strict-xfail reproductions at `fb89d36` (11 attacks succeed), 41 tests pass at `fd3ddec` on a fresh database (independently re-run by the lead); full PostgreSQL suite 3653 passed / 4 skipped; 23 mutants killed; residuals T-1 High, T-2r, T-3r, T-4, R-4r, R-5, T-6, T-7 (`docs/audit/g0-boundary-round4-2026-11-11/REPORT.md`) | pushed; not merged; not independently audited; REVOKE commits `6b52521` and `b90e975` approved by the Owner 2026-11-24, not deployed; G0 NOT PASSED |
| Discovery safety v1.3 | `claude/lib-implementation-agent-47evs0-discovery-v13` @ `c022f3a` (from `e778cc4`; design frozen `b46c397`, re-frozen twice after held-out numbers were seen) | ICA ledger finding reproduced on v1.2 (`8adc676`: arm-supplied SD, alternatives, thresholds, labels and new-mechanism records each decided SUPPORTED); evaluator-owned, hash-chained ledger: the arm registers identity, experiment, runs and data digest only, the evaluator refits and chooses noise, uncertainty and alternatives from data admitted before registration, and SUPPORTED needs no open rival; arms B2/B4/B5/B6 run in separate OS processes (same OS user); scored under candidate.5; v1.2 re-scored loses SUPPORTED answers (control cap 24: 149 to 125); noise-only root cause found on development seeds, noise-only SUPPORTED exact 9/15 and 14/15 at caps 24/48 (v1.2: 0/15); paired matched-cost B6 - B4 on v1.1's own terms: control +0.23 to +0.12 at 6 to 12 units, benchmark kinds +0.10 at about 6 units and -0.10 [-0.18, -0.02] at about 11 units, caps 24/48 cost-unmatched; full PostgreSQL suite 3870 passed / 4 skipped; 7/7 mutants killed after three added tests (`docs/reports/discovery-safety-v1.3.md`) | pushed; not merged; engineering evidence only; held-out result not clean (seen before re-freezes); v1.1 stays the offline safety baseline; not connected to research execution |
| G0 boundary round 5 | `claude/lib-implementation-agent-47evs0-g0-boundary5` @ `6415000` (from `5dc4d59`) | quarantine was honoured by the Python projection but not by `cwg_state`, `011l`, `012o`, `012n`, the `011z` time and policy checks or Python's EPI-001 and root-cause trace; the stored external-snapshot quarantine reached no reader; the gate's independence count differed from the product's (Q1–Q7, 8 strict xfail at `f1dc7ef`, re-run by the lead); `005f` gives one SQL definition of a counted event read by SQL and Python, equal over all 512 quarantine combinations and to an independent oracle; `010e` judges review expiry at the database clock (Q8); T-1 prototype `003f` (owner-enrolled Ed25519 runner keys, database-issued nonce, signed raw-data digest, fail-closed in `SqlRelationStore`, mode `enrolled` by default); full PostgreSQL suite 3695 passed / 4 skipped at `22a9488` (lead's run, fresh DB); 56 mutants killed (`docs/audit/g0-boundary-round5-2026-11-21/REPORT.md`) | pushed; not merged; not independently audited; REVOKE `11a396b` approved and `005f` adopted by the Owner 2026-11-24, not deployed; G0 NOT PASSED |
| G0 boundary round 6 | `claude/lib-implementation-agent-47evs0-g0-boundary6` @ `c5d6d7c` (from `6415000`) | inventory of every consequential SQL and Python reader; T-1r: SQL counted measurements Python refused (5 strict-xfail reproductions), closed by an owner-run verifier writing an owner-only verdict table and an owner-only mode SQL can read (`003g`), equal for SQL, Python, the relation reader and an oracle over 24 combinations; Q-r: only the owner may quarantine an external snapshot (`002f`); Q-x: quarantined external evidence counts nowhere (`005g`); E-1: the episode page reads the same relation store; C-1: byte-wise ties on the confirmation path (`005h`); round-5 fixes now held by reverting mutants; 81/81 targeted mutants killed; full PostgreSQL suite 3718 passed / 4 skipped / 1 xfailed at `0489b23`; the lead re-ran the reproductions before the fix (6 xfailed) and the round-6 tests at the head (297 passed, 1 xfailed) | pushed; not merged; not independently audited; T-1s open (SQL cannot verify signatures on verification authorizations or reviewer answers); a signed measurement counts only after the owner runs the verifier; G0 NOT PASSED |
| G0 boundary round 7 | `claude/lib-implementation-agent-47evs0-g0-boundary7` @ `afd5bab` (code `f35a9e0`, from `c5d6d7c`) | migration `003h`: the Owner enrols once an automated verifier with its own Ed25519 key and its own database login (never the Owner, a superuser, the schema owner or a service); it is notified by the database, judges each signed measurement, verification authorization and reviewer answer, and writes a verdict that carries its own signature; `signature_verdict` is the one definition both SQL and Python readers use; `lab-brain verifier audit` re-checks verdicts; closes T-1s (SQL counted authorizations and answers it could not verify), V-1 (an Owner-written verdict counted), V-2 (nothing counted without a manual Owner step), E-2 (collector now reports `not_counted`); 5 strict-xfail reproductions at `e1d3e78` re-run by the lead (5 xfailed) and the 13 round-7 tests at the head re-run by the lead (13 passed); targeted mutation battery 31/31 killed; full PostgreSQL suite 3735 passed / 4 skipped / 0 failed; 16 existing tests changed in setup only (verifier run before reading) | pushed; not merged; privilege commit `2a536e9` REQUIRES OWNER APPROVAL; open: a superuser can force a verdict (only the audit detects it), a compromised verifier's false VERIFIED counts in SQL until an audit, verifier down blocks new counting (fails safe), a forged reviewer answer can still close its review item, default measurement mode still `enrolled` with no real runner, no compose service runs the verifier, old round-6/V1.1 mutation entries on replaced code not re-run; G0 NOT PASSED |
| Discovery safety v1.4 | `claude/lib-implementation-agent-47evs0-discovery-v14` @ `0eac9b3` (from `c022f3a`; design frozen `bff315f`; held-out seeds derived from the freeze, run once, no re-freeze) | mean-cost matching shown misleading on v1.3's rows (per-world differences up to 24 units; cap censoring; v1.3's headline -0.100 COST_MATCHED is -0.077 [-0.171, +0.009] matched per world); per-world matching at the lower realized cost with unmatched worlds counted; root cause of every residual v1.3 SUPPORTED error: a rival closed by separation although its own prediction passed; rule: closure only by a failed prediction, adequate grammar shapes are rivals, "no effect" held against grammar shapes; held-out: B7 (v1.4) 0 SUPPORTED errors in 2,464 runs, B6 by its own rule 11; per-world matched B7 - B4 own-correct: held-out primary anchor 12 +0.045 [+0.011, +0.091], control anchor 16 -0.433 [-0.520, -0.339], benchmark anchor 24 -0.314 [-0.429, -0.214]; blind harness for sealed hidden worlds shown on the example file only; full PostgreSQL suite 3905 passed / 4 skipped at `7635925` (lead's run, fresh DB); 10/10 mutants killed after one added test (`docs/reports/discovery-safety-v1.4.md`) | pushed; not merged; engineering evidence only; much more abstention than v1.1; v1.1 stays the offline safety baseline; not connected to research execution |
| Discovery safety v1.5 | `claude/lib-implementation-agent-47evs0-discovery-v15` @ `d74a28b` (from `0eac9b3`), design frozen `dad7ed4` | evaluator-side diagnosis of B7's abstention (correct / noise-limited / budget-limited / avoidable); arm B8 runs rival-targeted tests first; refutation counted only by a failed prediction; pre-registered, frozen, one clean held-out (seeds 3034793000 / 3140118000, resumed once after a machine restart, per-world determinism shown); B8 − B7 own-correct per-world matched in control +0.07 to +0.13 at caps 12–24, catalog rivals refuted per run about twice B7; B8 still below the v1.1 baseline at matched cost; held-out `--check` reproduced by the lead; full PostgreSQL suite 3923 passed / 4 skipped at `ca1216d` (`docs/reports/discovery-safety-v1.5.md`) | pushed; not merged; pre-registered outcome SAFETY REGRESSION: B8 7 SUPPORTED errors, B7 3 (its first on clean data), B4 0, of 2464 runs; B8 did not reduce avoidable abstention; v1.1 stays the baseline |
| Discovery safety v1.6 (rule level) | `claude/lib-implementation-agent-47evs0-discovery-v16` @ `1910c33` (from `d74a28b`); pre-registration `9557b0c`, design freeze `b861432`, seeds 3195139000 / 3970872000, evidence `a018b09` | evaluator rule v1.6: rivals judged by 0.99 likelihood-ratio credible prediction sets (unconstrained grammar directions unbounded), "no effect" held against every shape's credible set, closure only by a failed prediction at alpha/m or Holm, evaluator reports required and excused classes, monotone against v1.4 (can only withhold); arm B9 picks experiments by expected resolution of the credible rival set per unit cost; one clean held-out run: B4/B7/B8/B9 each 0 SUPPORTED errors of 2464 runs (case-level CP95 upper 0.0104 over 352 worlds, lead recount from row files agrees), v1.4 would have endorsed 2 wrong B7 answers that v1.6 withheld; post hoc on the spent v1.5 seeds all 10 v1.5 SUPPORTED errors are withheld; `--check` byte-identical; 5 worlds re-run from nothing identical; 13 adversarial tests (re-run by the lead); full PostgreSQL suite 3936 passed / 4 skipped (`docs/reports/discovery-safety-v1.6.md`) | pushed; not merged; pre-registered efficiency outcome NO IMPROVEMENT (B9−B8 credited above 0 at 1 of 3 anchors in control and in benchmark, 2 needed); NEGATIVE: v1.6 withholds 58–61 % of B7/B8's correct v1.4 answers in control (≈35 % in benchmark), mostly noise-limited; B9 does not refute more distinct rival classes per run; guarantee covers the declared catalog and grammar only; credible level 0.99 set a priori, not tuned |
| Hidden physical-mechanism cases | `claude/lib-implementation-agent-47evs0-hidden-cases` @ `3d54297` (from `c022f3a`) | 58 worlds in `lab-brain/discovery-hidden-worlds@1` derived from written silicon-photonics physics models by a separately briefed author that did not read the safety gates, grammar or reports; validated and sealed with fresh salts; public commitments root `sha256:839ac011…db2dcf8b`; plaintext kept outside the repository, an encrypted archive committed, key outside the repository | pushed; not run; one author, same model family as the developers (procedural barrier, not institutional independence); uncalibrated linear sensitivities |
| Independent evaluation kit | `claude/lib-implementation-agent-47evs0-independent-eval` @ `f5ca411` (from `0eac9b3`), frozen `607bd66` | one run per case and arm at cap 48 in a fresh interpreter loaded from the arm's pinned commit; the evaluator holds world, cost meter and a hash-chained trace; the answer at checkpoint c is the last declared answer with cumulative cost ≤ c, and SUPPORTED is recomputed by the evaluator from evidence recorded before it; 44 adversarial tests (no-evidence claims, forged evidence, trace edits including a recomputed chain, file and process access, over-budget, crash); `verify` rebuilds pinned arms from git and hashes the encrypted archive without decrypting; dry run on the public example reproduces byte-identically; full PostgreSQL suite 3949 passed / 4 skipped at `607bd66` (an earlier run failed 1 test from a shared editable install, log kept); power: 58 cases detect only differences of about 0.15–0.38 and cannot show non-inferiority at 0.02 (`docs/reports/discovery-independent-eval-kit.md`) | pushed; not merged; never run on the sealed set; trace answers differ from fresh capped runs for B4/B6/B7 (they plan around their cap), so checkpoint scores measure a different quantity than v1.4; cap, ladder, margin and primary metric await Owner decision OD-03; OS-level isolation of arms is the evaluator's job; CI first failed on a shallow checkout and CPython 3.12 (fixed in the tests and `ci.yml` without changing the frozen kit; green at `91d5f2f`) |
| Independent evaluation kit v2 and protocol v1.0 | `claude/lib-implementation-agent-47evs0-independent-eval2` @ `17a6bb4` (from `f5ca411`), frozen `e16a73d` (freeze id `sha256:a6732245…cd7fc`, protocol id `sha256:5605947d…9c5ee`) | primary safety S1: exact one-sided 95% Clopper-Pearson bound on the candidate's case-level false-endorsement rate ≤ 0.02, every case counted once over checkpoints (pooling checkpoints as independent covered 0.74–0.79 in calibration); non-inferiority on the exact new-error bound; one utility table for every arm (+1 correct, −9 false endorsement, −1 unsupported, +1 correct abstention, 0 abstaining on an identifiable case) with a never-committing arm Z, sign test plus paired bootstrap, cost-grid sensitivity; ambiguity classes assigned by the evaluator after the reveal; calibration: Clopper-Pearson coverage 0.950 at n = 58/150/300, the round-6 paired bootstrap only 0.25–0.82 at n = 58; dry run on the public example byte-identical; full PostgreSQL suite 3977 passed / 4 skipped; CI green (`docs/reports/discovery-independent-eval-kit-v2.md`) | pushed; not merged; formal sealed set PENDING; B8/B9 slots empty; p_max 0.02, false-endorsement cost 9 and ambiguity band 2.0 await Owner decision OD-03; round-5 cases exploratory only (S1 cannot pass on 58 cases: zero events bound 0.050) |
| Independent benchmark preparation | `claude/lib-implementation-agent-47evs0-independent-benchmark` @ `220aec7` (from `f5ca411`) | authoring brief for an outside domain expert (states that same-family AI authorship is not independence); standalone author tool (standard library and openssl only; validate, simulate, seal; the outbox carries only commitments, ciphertext and hashes, public-key mode so no key is carried by hand); custody protocol H0–H9 with commitments published before any arm is frozen; 58 tests on synthetic and public data, re-run by the lead; full PostgreSQL suite 4008 passed / 4 skipped; CI green | no case written or sealed; needs Owner choice and funding of at least two independent authors and one evaluator; sample size ≥ 150 cases (≈300 recommended); independence rests on declarations and logs |
| Discovery safety | `claude/lib-implementation-agent-47evs0-discovery` @ `0928602` (from `d7ec9f2`) | offline safety gate `src/lab_brain/discovery_safety/` over the frozen engine: adequacy probes, pre-declared adequacy test, replication, catalog-completeness check, abstention with anomalies, reframing, stage-1 new-family proposals and pairwise discriminating-experiment requests; same-author worlds: force-fit 78→9 of 195 at budget 12 and 92→5 at budget 24, in-catalog accuracy 218→153 of 240 at budget 12 and 238→236 at 24 (`docs/reports/discovery-unknown-mechanism-safety.md`) | pushed; not merged; engineering evidence only; not connected to research execution |

Evidence written `<commit>:<path>` exists at that commit; a path without a prefix is on this branch.

## 2. Status words

- **complete** — the requirement's acceptance test exists and passes, with evidence. For this
  candidate only documentation-level requirements are complete; complete never means a capability is
  demonstrated.
- **partial** — reusable parts exist on some line (named), but the requirement is not met.
- **proposed** — specified only; nothing found by inspection and search.
- **blocked** — cannot progress until an external decision or resource exists (named).
- **untested** — a property is asserted or designed, but no test has ever exercised it.

## 3. Summary

| Status | Requirements |
|---|---|
| complete | 3 |
| partial | 45 |
| proposed | 184 |
| blocked | 5 |
| untested | 2 |
| **total** | **239** |

| Area | complete | partial | proposed | blocked | untested |
|---|---|---|---|---|---|
| GOV | 3 | 1 | 14 | 0 | 0 |
| LIFE | 0 | 2 | 1 | 0 | 0 |
| PROB | 0 | 2 | 2 | 0 | 0 |
| HYP | 0 | 3 | 1 | 0 | 0 |
| MECH | 0 | 2 | 0 | 0 | 0 |
| REF | 0 | 3 | 0 | 0 | 0 |
| SEL | 0 | 2 | 0 | 0 | 0 |
| MOD | 0 | 0 | 3 | 0 | 0 |
| SIM | 0 | 0 | 1 | 2 | 0 |
| VAL | 0 | 2 | 2 | 1 | 0 |
| LOOP | 0 | 3 | 1 | 0 | 0 |
| CWG | 0 | 2 | 0 | 0 | 0 |
| REG | 0 | 2 | 2 | 0 | 0 |
| NOV | 0 | 2 | 1 | 0 | 0 |
| EVI | 0 | 4 | 0 | 0 | 0 |
| RPT | 0 | 3 | 1 | 0 | 0 |
| AUTO | 0 | 0 | 1 | 0 | 2 |
| SEC | 0 | 3 | 33 | 0 | 0 |
| COST | 0 | 2 | 0 | 0 | 0 |
| GD | 0 | 0 | 1 | 2 | 0 |
| CMP | 0 | 7 | 2 | 0 | 0 |
| COM | 0 | 0 | 3 | 0 | 0 |
| DOM | 0 | 0 | 10 | 0 | 0 |
| MET | 0 | 0 | 4 | 0 | 0 |
| PRD | 0 | 0 | 8 | 0 | 0 |
| UXP | 0 | 0 | 43 | 0 | 0 |
| FEN | 0 | 0 | 14 | 0 | 0 |
| BEN | 0 | 0 | 20 | 0 | 0 |
| NFR | 0 | 0 | 11 | 0 | 0 |
| QAB | 0 | 0 | 5 | 0 | 0 |

## 4. Per-requirement status

| Requirement | Status | Evidence (path at commit; no prefix = this branch) | Missing or blocking |
|---|---|---|---|
| S35-GOV-001 | complete | `docs/spec/sai35/check_candidate.py`<br>`docs/spec/sai35/compatibility.md`<br>`docs/spec/sai35/open-spec-issues.md` | nothing for the documentation scope; the procedure is exercised only when a conflict is found |
| S35-GOV-002 | complete | `docs/spec/SAI_3.5.md`<br>`docs/spec/sai35/check_candidate.py` | specification scope only: no capability is demonstrated |
| S35-GOV-003 | proposed | — | no campaign aggregate, no closed loop from selection to registered test in the product |
| S35-GOV-004 | partial | `docs/spec/sai35/check_candidate.py` | the checker scans SAI 3.5 documents only; no claim audit of UI strings, reports or status files exists |
| S35-GOV-005 | complete | `docs/spec/sai35/check_candidate.py` | nothing for the candidate state; activation itself is OD-16 |
| S35-LIFE-001 | partial | `a38ad63:src/lab_brain/research/service.py`<br>`a38ad63:src/lab_brain/tools/execution.py` | research episodes and Jobs persist; campaign stages, discovery checkpoints and skip reasons do not exist |
| S35-LIFE-002 | proposed | — | no campaign record or state machine on any line |
| S35-LIFE-003 | partial | `118a4ac:src/lab_brain/discovery/loop.py`<br>`a38ad63:src/lab_brain/core/budget.py` | the offline loop terminates under a fixed budget; no product campaign with a versioned stopping policy exists |
| S35-PROB-001 | proposed | — | no ResearchProblem record on any line |
| S35-PROB-002 | proposed | — | no problem valuation on any line |
| S35-PROB-003 | partial | `118a4ac:src/lab_brain/discovery/model.py` | offline frozen anomaly records with four states only; no persistent registry, no CWG link |
| S35-PROB-004 | partial | `a38ad63:src/lab_brain/core/models/conflict.py`<br>`a38ad63:src/lab_brain/core/repositories/conflicts.py` | typed Conflict records exist; no detector turns conflicts or gaps into problems |
| S35-HYP-001 | partial | `118a4ac:tests/unit/test_discovery_governance.py`<br>`a38ad63:src/lab_brain/core/hypothesis_admission.py` | the offline loop has no CONFIRMED by design and the product has an admission gate; no stage field or projection exists |
| S35-HYP-002 | partial | `a38ad63:src/lab_brain/core/hypothesis_admission.py`<br>`a38ad63:src/lab_brain/core/models/prediction.py` | the §8 admission gate and typed predictions exist; mechanistic distinctness under an experiment set is not checked in the product |
| S35-HYP-003 | proposed | — | no claim-state projection over canonical records; the offline loop has its own six hypothesis states |
| S35-HYP-004 | partial | `a38ad63:src/lab_brain/cognition/debate.py`<br>`a38ad63:src/lab_brain/llm_runtime/runtime.py` | debate generates competing hypotheses with provenance; no real-model research is G0-accepted; no proposal of mechanisms outside a catalog |
| S35-MECH-001 | partial | `118a4ac:src/lab_brain/discovery/distinguish.py`<br>`118a4ac:src/lab_brain/discovery/metrics.py` | offline prototype on linear toy forward models; its `classes()` computes connected components (a transitive merge), which candidate.2 forbids, so only its pairwise separation oracle is reusable; the revised definition exists only as executable documentation (`docs/spec/sai35/semantic_reference.py`), not as product code; not integrated, not independently reviewed |
| S35-MECH-002 | partial | `118a4ac:src/lab_brain/discovery/loop.py` | offline widening draws only on declared classes and pairwise compositions; no model-proposed new mechanism; on `d7ec9f2` the discovery arm force-fits an available mechanism when the true family is absent (about 0.40 at budget 12, 0.47 at 24, same-author worlds); the adequacy-before-endorsement rule of candidate.2 is not in the product; an offline safety gate implementing it over the frozen engine is on `claude/lib-implementation-agent-47evs0-discovery` @ `0928602` (engineering evidence on same-author worlds, thresholds pending OD-18) |
| S35-REF-001 | partial | `118a4ac:src/lab_brain/discovery/loop.py` | offline reframing covers four kinds over hypotheses and anomalies; assumption, observable and model failures are not triggers |
| S35-REF-002 | partial | `118a4ac:src/lab_brain/discovery/model.py` | offline append-only records; no persistence, no relation-level refusal |
| S35-REF-003 | partial | `118a4ac:src/lab_brain/discovery/loop.py` | offline caps (two widening rounds) and prospective support rule; no product lineage or policy |
| S35-SEL-001 | partial | `a38ad63:src/lab_brain/verification/least_cost.py`<br>`118a4ac:src/lab_brain/discovery/loop.py` | least-cost sufficient verification exists over fixed rivals; class-level discrimination per cost exists only offline |
| S35-SEL-002 | partial | `118a4ac:src/lab_brain/discovery/loop.py`<br>`118a4ac:src/lab_brain/discovery/handover.py` | offline rival and class closure; no separate Validation identity |
| S35-MOD-001 | proposed | — | SPECIFIED in SAI 3.4 only; no PhysicalModelSpec, constructor or readback on any line |
| S35-MOD-002 | proposed | — | no operation catalog or constructor on any line |
| S35-MOD-003 | proposed | — | no model-family qualification record on any line |
| S35-SIM-001 | blocked | `a38ad63:src/lab_brain/tool_providers/lumerical/mock.py` | mock only; no licensed provider or worker; blocked by license, site entitlement and SAI 3.4 D-04 |
| S35-SIM-002 | blocked | `a38ad63:src/lab_brain/tool_providers/lumerical/__init__.py` | provider slot declares mock only; blocked by license and site qualification (SAI 3.4 D-04) |
| S35-SIM-003 | proposed | `a38ad63:src/lab_brain/tools/execution.py` | Job/Run and lease seams exist; no worker, fencing token or registration binding |
| S35-VAL-001 | proposed | `a38ad63:src/lab_brain/tool_providers/lumerical/mock_vertical.py` | a mock DC sweep only; no registered sweep plan |
| S35-VAL-002 | partial | `a38ad63:src/lab_brain/domains/silicon_photonics/validators.py` | trend validators and a mock mesh-sensitivity capability only; no convergence study on real runs |
| S35-VAL-003 | partial | `a38ad63:src/lab_brain/research/report.py` | reports keep UNKNOWN and unperformed checks visible; no per-source uncertainty record |
| S35-VAL-004 | proposed | — | no ModelPatch, refinement policy or lineage on any line |
| S35-VAL-005 | blocked | — | no independent reference data, holdout or validator; blocked by SAI 3.4 D-02 (data and accuracy thresholds) |
| S35-LOOP-001 | partial | `118a4ac:src/lab_brain/discovery/handover.py` | offline hand-over is always pending the gate; no separate service identities or database permissions |
| S35-LOOP-002 | partial | `118a4ac:src/lab_brain/discovery/loop.py` | offline loop feeds refutations and anomalies back in memory; no FeedbackRecord or disposition |
| S35-LOOP-003 | partial | `118a4ac:src/lab_brain/discovery/loop.py`<br>`a38ad63:src/lab_brain/research/report.py` | offline STOPPED_INSUFFICIENT_VALIDATION outcome; no typed product StopRecord |
| S35-CWG-001 | partial | `a38ad63:src/lab_brain/core/warrant.py`<br>`a38ad63:src/lab_brain/research/confirmation.py`<br>`118a4ac:src/lab_brain/discovery/handover.py` | the gate exists with limited scientific scope; it is not yet wired to discovery claims |
| S35-CWG-002 | partial | `a38ad63:src/lab_brain/security/reviewer_identity.py` | signed review exists for warrant answers; release and physical-experiment gating by claim does not; second-account detection depends on A3 |
| S35-REG-001 | partial | `f41758c:src/lab_brain/verification/prospective.py`<br>`f41758c:migrations/011s_prospective_evidence_authorization.sql`<br>`f41758c:migrations/011w_signed_verification_authorizations.sql` | signed per-hypothesis authorizations exist on the unintegrated G0 line; the forged-authorization read-path bypass found there is fixed on the pushed, unmerged branch g0-authorization-read-path-closure (source at 2a96ee8), pending independent audit; no envelope reference |
| S35-REG-002 | proposed | — | no ResearchEnvelope on any line |
| S35-REG-003 | proposed | — | no envelope; the rule (l) interaction is an open Owner decision (OD-14) |
| S35-REG-004 | partial | `f41758c:migrations/011p_screening_support_is_prospective_in_time.sql`<br>`f41758c:migrations/011s_prospective_evidence_authorization.sql`<br>`118a4ac:src/lab_brain/discovery/loop.py` | rules exist for post-screening hypotheses on the unintegrated G0 line and offline in the loop; not applied to discovery records |
| S35-NOV-001 | partial | `a38ad63:src/lab_brain/cognition/novelty.py` | SRC-003 records exist; coverage classes, cutoff fields and bounding of discovery claims do not |
| S35-NOV-002 | proposed | — | no novelty classification on any line |
| S35-NOV-003 | partial | `a38ad63:src/lab_brain/research/literature.py` | PUBLIC-query egress exists; the literature provider is a JSON fixture corpus, not a live API |
| S35-EVI-001 | partial | `a38ad63:src/lab_brain/research/service.py` | the admission path exists for the research workflow; discovery outputs are not wired to it |
| S35-EVI-002 | partial | `a38ad63:src/lab_brain/research/service.py`<br>`f41758c:src/lab_brain/research/run_provenance.py` | InferenceProvenance and run provenance exist; discovery record types do not |
| S35-EVI-003 | partial | `a38ad63:src/lab_brain/evidence/independence.py` | source-work independence exists; model-family and shared-assumption dependence do not |
| S35-EVI-004 | partial | `f41758c:src/lab_brain/evaluation/contamination.py`<br>`f41758c:src/lab_brain/evaluation/sealing.py` | G0 evaluation sealing and contamination tooling on the unintegrated G0 line; no production-side sealed plane |
| S35-RPT-001 | partial | `f41758c:src/lab_brain/research/render.py`<br>`a38ad63:src/lab_brain/interfaces/web/i18n.py` | zh-TW science export and structural parity on the G0 line (semantic quality not verified); no discovery content |
| S35-RPT-002 | partial | `f41758c:src/lab_brain/evaluation/environment.py` | an environment manifest exists for G0 blind evaluation; no report bundle |
| S35-RPT-003 | proposed | — | the glossary exists in this specification only; no lint |
| S35-RPT-004 | partial | `a38ad63:src/lab_brain/interfaces/web/i18n.py` | a bilingual research workspace exists; no campaign, envelope or discovery views |
| S35-AUTO-001 | untested | — | the product is not designed around coding agents, but no deployment-equivalent check has ever run |
| S35-AUTO-002 | untested | — | no release image audit exists |
| S35-AUTO-003 | proposed | — | no envelope or out-of-envelope stop |
| S35-SEC-001 | proposed | — | no autonomy levels on any line |
| S35-SEC-002 | partial | `f41758c:migrations/011t_llm_spend_administration.sql` | an Owner-only spend administration role on the unintegrated G0 line; no license, physical-experiment or publication gate |
| S35-SEC-003 | partial | `a38ad63:src/lab_brain/accounts/service.py` | project isolation exists for the current records; discovery records, workers and evaluator scope do not exist |
| S35-SEC-004 | partial | `a38ad63:src/lab_brain/accounts/service.py`<br>`f41758c:migrations/011w_signed_verification_authorizations.sql` | ADMIN/MEMBER and key enrolment exist; A3, A9 and A12 open; no evaluator or envelope-authorizer enrolment |
| S35-SEC-005 | proposed | — | services share one database role today; no per-component identities |
| S35-SEC-006 | proposed | — | no campaign or envelope to stop |
| S35-COST-001 | partial | `a38ad63:src/lab_brain/core/budget.py`<br>`f41758c:migrations/011v_llm_spend_local_is_not_free.sql` | BudgetGate and CostLedger exist; local metering is on the unintegrated G0 line; no campaign or envelope reconciliation |
| S35-COST-002 | partial | `a38ad63:src/lab_brain/core/budget.py` | session budgets with an approval path exist; campaign and envelope ceilings do not |
| S35-GD-001 | blocked | — | no evaluator assigned (OD-02); no G-D level evaluated |
| S35-GD-002 | blocked | — | no frozen protocol, evaluator or benchmark (OD-02, OD-03) |
| S35-GD-003 | proposed | — | no verdict records exist to check |
| S35-CMP-001 | partial | `118a4ac:src/lab_brain/discovery/baselines.py`<br>`118a4ac:src/lab_brain/discovery/benchmark.py` | offline arms B0, B1 and B2 only: B0 is a deterministic stand-in, not an LLM, so arm A does not exist; B1 re-implements the loop policy, not the real LIB workflow |
| S35-CMP-002 | partial | `118a4ac:src/lab_brain/discovery/benchmark.py` | the offline run matched worlds, seeds and caps, but not realized consumption: B2 spent about four times B1's budget; no evaluator implements the frozen realized-cost checkpoints, nor the reservation-before-execution and retrospective settlement of candidate.3 (the rules exist only in `docs/spec/sai35/semantic_reference.py`); equal caps on any line are not matched realized cost |
| S35-CMP-003 | proposed | — | no blinded scoring of discovery outputs; the offline run was scored by its author |
| S35-CMP-004 | proposed | — | the offline worlds share an author with the engine; protocol and tooling for an independent hidden-world evaluation are on discovery-independent-evaluation @ d7ec9f2 (pushed, not reviewed); no independent worlds yet |
| S35-CMP-005 | partial | `118a4ac:src/lab_brain/discovery/metrics.py` | offline correct outcome, false discovery, class diversity and budget metrics; its class diversity is a transitive count, not the certified diversity of candidate.2; no scorer separates the outcome categories of candidate.3 (Appendix S §6), and none re-derives the evidential level of candidate.4: the Discovery safety scorers credit an endorsement whose last tests were run by the arm itself, which is not yet a re-scored prospective test; no independent reproducibility |
| S35-CMP-006 | partial | `118a4ac:src/lab_brain/discovery/metrics.py`<br>`f41758c:src/lab_brain/evaluation/stats.py` | Wilson and bootstrap intervals exist; no evaluator-frozen statistical plan |
| S35-CMP-007 | partial | `f41758c:src/lab_brain/evaluation/contamination.py` | G0 contamination tooling on the unintegrated G0 line; no G-D contamination report |
| S35-CMP-008 | partial | `118a4ac:src/lab_brain/discovery/benchmark.py` | offline per-case budget stops; no study-level or incident rules |
| S35-CMP-009 | partial | `118a4ac:docs/audit/discovery-loop-offline-2026-11-01/REPORT.zh-TW.md` | the offline run was zero-cost engineering evidence, not a G-D stage reported to the Owner |
| S35-GOV-006 | proposed | — | all; this candidate is documents only |
| S35-GOV-007 | proposed | — | all; this candidate is documents only |
| S35-GOV-008 | proposed | — | all; this candidate is documents only |
| S35-GOV-009 | proposed | — | all; this candidate is documents only |
| S35-GOV-010 | proposed | — | all; this candidate is documents only |
| S35-GOV-011 | proposed | — | all; this candidate is documents only |
| S35-GOV-012 | proposed | — | all; this candidate is documents only |
| S35-GOV-013 | proposed | — | all; this candidate is documents only |
| S35-GOV-014 | proposed | — | all; this candidate is documents only |
| S35-GOV-015 | proposed | — | all; this candidate is documents only |
| S35-GOV-016 | proposed | — | all; this candidate is documents only |
| S35-GOV-017 | proposed | — | all; this candidate is documents only |
| S35-GOV-018 | proposed | — | all; this candidate is documents only |
| S35-LOOP-004 | proposed | — | all; this candidate is documents only |
| S35-SEC-007 | proposed | — | all; this candidate is documents only |
| S35-SEC-008 | proposed | — | all; this candidate is documents only |
| S35-SEC-009 | proposed | — | all; this candidate is documents only |
| S35-SEC-010 | proposed | — | all; this candidate is documents only |
| S35-SEC-011 | proposed | — | all; this candidate is documents only |
| S35-SEC-012 | proposed | — | all; this candidate is documents only |
| S35-SEC-013 | proposed | — | all; this candidate is documents only |
| S35-SEC-014 | proposed | — | all; this candidate is documents only |
| S35-SEC-015 | proposed | — | all; this candidate is documents only |
| S35-SEC-016 | proposed | — | all; this candidate is documents only |
| S35-SEC-017 | proposed | — | all; this candidate is documents only |
| S35-SEC-018 | proposed | — | all; this candidate is documents only |
| S35-SEC-019 | proposed | — | all; this candidate is documents only |
| S35-SEC-020 | proposed | — | all; this candidate is documents only |
| S35-SEC-021 | proposed | — | all; this candidate is documents only |
| S35-SEC-022 | proposed | — | all; this candidate is documents only |
| S35-SEC-023 | proposed | — | all; this candidate is documents only |
| S35-SEC-024 | proposed | — | all; this candidate is documents only |
| S35-SEC-025 | proposed | — | all; this candidate is documents only |
| S35-SEC-026 | proposed | — | all; this candidate is documents only |
| S35-SEC-027 | proposed | — | all; this candidate is documents only |
| S35-SEC-028 | proposed | — | all; this candidate is documents only |
| S35-SEC-029 | proposed | — | all; this candidate is documents only |
| S35-SEC-030 | proposed | — | all; this candidate is documents only |
| S35-SEC-031 | proposed | — | all; this candidate is documents only |
| S35-SEC-032 | proposed | — | all; this candidate is documents only |
| S35-SEC-033 | proposed | — | all; this candidate is documents only |
| S35-SEC-034 | proposed | — | all; this candidate is documents only |
| S35-SEC-035 | proposed | — | all; this candidate is documents only |
| S35-SEC-036 | proposed | — | all; this candidate is documents only |
| S35-COM-001 | proposed | — | all; this candidate is documents only |
| S35-COM-002 | proposed | — | all; this candidate is documents only |
| S35-COM-003 | proposed | — | all; this candidate is documents only |
| S35-DOM-001 | proposed | — | all; this candidate is documents only |
| S35-DOM-002 | proposed | — | all; this candidate is documents only |
| S35-DOM-003 | proposed | — | all; this candidate is documents only |
| S35-DOM-004 | proposed | — | all; this candidate is documents only |
| S35-DOM-005 | proposed | — | all; this candidate is documents only |
| S35-DOM-006 | proposed | — | all; this candidate is documents only |
| S35-DOM-007 | proposed | — | all; this candidate is documents only |
| S35-DOM-008 | proposed | — | all; this candidate is documents only |
| S35-DOM-009 | proposed | — | all; this candidate is documents only |
| S35-DOM-010 | proposed | — | all; this candidate is documents only |
| S35-MET-001 | proposed | — | all; this candidate is documents only |
| S35-MET-002 | proposed | — | all; this candidate is documents only |
| S35-MET-003 | proposed | — | all; this candidate is documents only |
| S35-MET-004 | proposed | — | all; this candidate is documents only |
| S35-PRD-001 | proposed | — | all; this candidate is documents only |
| S35-PRD-002 | proposed | — | all; this candidate is documents only |
| S35-PRD-003 | proposed | — | all; this candidate is documents only |
| S35-PRD-004 | proposed | — | all; this candidate is documents only |
| S35-PRD-005 | proposed | — | all; this candidate is documents only |
| S35-PRD-006 | proposed | — | all; this candidate is documents only |
| S35-PRD-007 | proposed | — | all; this candidate is documents only |
| S35-PRD-008 | proposed | — | all; this candidate is documents only |
| S35-UXP-001 | proposed | — | all; this candidate is documents only |
| S35-UXP-002 | proposed | — | all; this candidate is documents only |
| S35-UXP-003 | proposed | — | all; this candidate is documents only |
| S35-UXP-004 | proposed | — | all; this candidate is documents only |
| S35-UXP-005 | proposed | — | all; this candidate is documents only |
| S35-UXP-006 | proposed | — | all; this candidate is documents only |
| S35-UXP-007 | proposed | — | all; this candidate is documents only |
| S35-UXP-008 | proposed | — | all; this candidate is documents only |
| S35-UXP-009 | proposed | — | all; this candidate is documents only |
| S35-UXP-010 | proposed | — | all; this candidate is documents only |
| S35-UXP-011 | proposed | — | all; this candidate is documents only |
| S35-UXP-012 | proposed | — | all; this candidate is documents only |
| S35-UXP-013 | proposed | — | all; this candidate is documents only |
| S35-UXP-014 | proposed | — | all; this candidate is documents only |
| S35-UXP-015 | proposed | — | all; this candidate is documents only |
| S35-UXP-016 | proposed | — | all; this candidate is documents only |
| S35-UXP-017 | proposed | — | all; this candidate is documents only |
| S35-UXP-018 | proposed | — | all; this candidate is documents only |
| S35-UXP-019 | proposed | — | all; this candidate is documents only |
| S35-UXP-020 | proposed | — | all; this candidate is documents only |
| S35-UXP-021 | proposed | — | all; this candidate is documents only |
| S35-UXP-022 | proposed | — | all; this candidate is documents only |
| S35-UXP-023 | proposed | — | all; this candidate is documents only |
| S35-UXP-024 | proposed | — | all; this candidate is documents only |
| S35-UXP-025 | proposed | — | all; this candidate is documents only |
| S35-UXP-026 | proposed | — | all; this candidate is documents only |
| S35-UXP-027 | proposed | — | all; this candidate is documents only |
| S35-UXP-028 | proposed | — | all; this candidate is documents only |
| S35-UXP-029 | proposed | — | all; this candidate is documents only |
| S35-UXP-030 | proposed | — | all; this candidate is documents only |
| S35-UXP-031 | proposed | — | all; this candidate is documents only |
| S35-UXP-032 | proposed | — | all; this candidate is documents only |
| S35-UXP-033 | proposed | — | all; this candidate is documents only |
| S35-UXP-034 | proposed | — | all; this candidate is documents only |
| S35-UXP-035 | proposed | — | all; this candidate is documents only |
| S35-UXP-036 | proposed | — | all; this candidate is documents only |
| S35-UXP-037 | proposed | — | all; this candidate is documents only |
| S35-UXP-038 | proposed | — | all; this candidate is documents only |
| S35-UXP-039 | proposed | — | all; this candidate is documents only |
| S35-UXP-040 | proposed | — | all; this candidate is documents only |
| S35-UXP-041 | proposed | — | all; this candidate is documents only |
| S35-UXP-042 | proposed | — | all; this candidate is documents only |
| S35-UXP-043 | proposed | — | all; this candidate is documents only |
| S35-FEN-001 | proposed | — | all; this candidate is documents only |
| S35-FEN-002 | proposed | — | all; this candidate is documents only |
| S35-FEN-003 | proposed | — | all; this candidate is documents only |
| S35-FEN-004 | proposed | — | all; this candidate is documents only |
| S35-FEN-005 | proposed | — | all; this candidate is documents only |
| S35-FEN-006 | proposed | — | all; this candidate is documents only |
| S35-FEN-007 | proposed | — | all; this candidate is documents only |
| S35-FEN-008 | proposed | — | all; this candidate is documents only |
| S35-FEN-009 | proposed | — | all; this candidate is documents only |
| S35-FEN-010 | proposed | — | all; this candidate is documents only |
| S35-FEN-011 | proposed | — | all; this candidate is documents only |
| S35-FEN-012 | proposed | — | all; this candidate is documents only |
| S35-FEN-013 | proposed | — | all; this candidate is documents only |
| S35-FEN-014 | proposed | — | all; this candidate is documents only |
| S35-BEN-001 | proposed | — | all; this candidate is documents only |
| S35-BEN-002 | proposed | — | all; this candidate is documents only |
| S35-BEN-003 | proposed | — | all; this candidate is documents only |
| S35-BEN-004 | proposed | — | all; this candidate is documents only |
| S35-BEN-005 | proposed | — | all; this candidate is documents only |
| S35-BEN-006 | proposed | — | all; this candidate is documents only |
| S35-BEN-007 | proposed | — | all; this candidate is documents only |
| S35-BEN-008 | proposed | — | all; this candidate is documents only |
| S35-BEN-009 | proposed | — | all; this candidate is documents only |
| S35-BEN-010 | proposed | — | all; this candidate is documents only |
| S35-BEN-011 | proposed | — | all; this candidate is documents only |
| S35-BEN-012 | proposed | — | all; this candidate is documents only |
| S35-BEN-013 | proposed | — | all; this candidate is documents only |
| S35-BEN-014 | proposed | — | all; this candidate is documents only |
| S35-BEN-015 | proposed | — | all; this candidate is documents only |
| S35-BEN-016 | proposed | — | all; this candidate is documents only |
| S35-BEN-017 | proposed | — | all; this candidate is documents only |
| S35-BEN-018 | proposed | — | all; this candidate is documents only |
| S35-BEN-019 | proposed | — | all; this candidate is documents only |
| S35-BEN-020 | proposed | — | all; this candidate is documents only |
| S35-NFR-001 | proposed | — | all; this candidate is documents only |
| S35-NFR-002 | proposed | — | all; this candidate is documents only |
| S35-NFR-003 | proposed | — | all; this candidate is documents only |
| S35-NFR-004 | proposed | — | all; this candidate is documents only |
| S35-NFR-005 | proposed | — | all; this candidate is documents only |
| S35-NFR-006 | proposed | — | all; this candidate is documents only |
| S35-NFR-007 | proposed | — | all; this candidate is documents only |
| S35-NFR-008 | proposed | — | all; this candidate is documents only |
| S35-NFR-009 | proposed | — | all; this candidate is documents only |
| S35-NFR-010 | proposed | — | all; this candidate is documents only |
| S35-NFR-011 | proposed | — | all; this candidate is documents only |
| S35-QAB-001 | proposed | — | all; this candidate is documents only |
| S35-QAB-002 | proposed | — | all; this candidate is documents only |
| S35-QAB-003 | proposed | — | all; this candidate is documents only |
| S35-QAB-004 | proposed | — | all; this candidate is documents only |
| S35-QAB-005 | proposed | — | all; this candidate is documents only |

## 5. Notes on the evidence

- **Offline Discovery Loop (`118a4ac`).** 200 worlds, matched budget caps of 12 units, Wilson 95%
  intervals: correct outcome B0 0.08, B1 0.31, B2 0.89; false discovery B0 0.37, B1 0.25, B2 0.01;
  B2 spent about four times B1's budget and was worse per correct outcome. The worlds and the engine
  share an author and the forward models are toy linear models. This is **engineering evidence about
  synthetic worlds**: not a G-D1 verdict, not independent or blind, and not evidence of discovery
  capability (S35-GOV-004). B0 is a deterministic stand-in, not an LLM; B1 re-implements the loop
  policy, not the real LIB workflow. The loop never invokes the Causal Warrant Gate; it emits a
  hand-over packet with status pending.
- **G0 line (`f41758c`) and the read-path closure.** Engineering evidence: each rule has failing-then-
  passing tests and mutation entries. No real-LLM research result, no blind evaluation and no
  physical validation exists on either branch. The read-path fix is unmerged and unaudited.
- **Licensed simulation, model construction, refinement, physical validation.** Absent on every line.
  This is a gap in implementation and also an external gate (license, data); not only the external
  gate.

## 6. Open risks

| Risk | State |
|---|---|
| G0 line unintegrated and unaudited | P35-1 cannot start until the audit and OD-09 |
| forged-authorization read path on WS1 | fixed on the unmerged branch, pending audit; S35-REG-001, S35-REG-004 and S35-CWG-002 depend on it |
| A3, A9, A12 open | identity independence and database-authority limits unresolved (SAI 3.4) |
| implementer-written synthetic worlds | not G-D evidence; the independent evaluation is still in design |
| arm A missing | no single-LLM arm exists on any line |
| matched budget by caps only | realized consumption differed fourfold offline; S35-CMP-002 (candidate.2) requires scoring at frozen realized-cost checkpoints; no evaluator implements it |
| transitive mechanism classes in the prototype | `118a4ac` and its descendants count connected components; any metric computed that way is not an S35-MECH-001 figure |
| force-fit when the true family is absent | measured on `d7ec9f2` (same-author worlds); S35-MECH-002 now forbids it; the offline safety gate cuts it about tenfold but lowers low-budget in-catalog accuracy; parameters OD-18 open |
| services' role can register transition policies (G0 finding F2) | closed on the unmerged branch `claude/lib-implementation-agent-47evs0-g0-f2` @ `24fae8b` (Owner-approved owner-only registration); open on every other line until integrated; residual R-2 (`diagnostic_declaration_sets`) closed on `claude/lib-implementation-agent-47evs0-g0-trust` @ `e2872de`, pending Owner approval and audit |
| belief decisions and events written by the services' role (G0 trust T-2) | refused at read time on `claude/lib-implementation-agent-47evs0-g0-trust`; a SECURITY DEFINER write gate exists on `claude/lib-implementation-agent-47evs0-g0-boundary4` @ `5dc4d59`, and REVOKE `6b52521` closing the direct-write path was approved by the Owner on 2026-11-24 (on the branch, not applied to any deployment) |
| stored-but-fabricated measurements (A12, G0 trust T-1) | prototype on `claude/lib-implementation-agent-47evs0-g0-boundary5` (`003f`): refused for enrolled instruments; still counted for instruments with no enrolled key (default mode); no real runner; SQL readers cannot verify signatures; host compromise, key theft and lying sensors remain |
| cost matching by mean realized cost | v1.3's COST_MATCHED labels averaged costs over worlds and did not follow Appendix J §3.3; v1.4 matches per world but approximates the trace replay by runs at smaller caps (±1 unit) and drops unmatched worlds, so matched results describe a selected subset (S35-ISSUE-22) |
| rival scope and closure | v1.4 closes rivals only by a failed prediction and adds grammar rivals of any complexity, beyond S35-SEL-002's declared rivals of no greater complexity; large abstention cost (S35-ISSUE-23) |
| evidential-level scoring has no independent world author | 58 sealed hidden worlds exist from a separately briefed AI author, not yet run (encrypted archive on GitHub only; the decryption key was displayed in the lead implementation session on 2026-11-24 at the Owner's request and is now Owner-held off the container: an evaluation limitation, not a confirmed exposure of hidden answers, since nobody decrypted); Discovery v1.3 moves the ledger and every support input to the evaluator and the arm to a separate process, but the worlds, grammar, gates and the evaluator rule share one author, and the v1.3 held-out numbers were seen before two re-freezes |
| evaluator rule conventions (Discovery v1.3) | smallest declared effect for "no effect", one-outlier tolerance, open rivals limited to catalog hypotheses, at most 4 runs per test: author choices, not validated; a real effect below the catalog domains is invisible to the null test |
| three unintegrated lines plus this candidate | integration order is OD-09 |
