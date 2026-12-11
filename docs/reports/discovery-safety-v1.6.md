# Discovery safety v1.6: credible-set rival rule (evaluator) and resolution-selecting arm B9

Round 7, Discovery engineer. ENGINEERING EVIDENCE ONLY on developer-authored synthetic worlds: it says
nothing about scientific validity, a real device or an independent evaluation. Scientific acceptance
and G-D: NOT PASSED. v1.1 (arm B4) stays the offline baseline.

| item | value |
|---|---|
| pre-registration | `9557b0c` (`docs/reports/discovery-safety-v1.6-preregistration.md`) |
| design freeze F7 | `b861432668d2c8b6ba7751609a9d1f2cb27065a4` (pushed before any seed existed) |
| seed domain | `lab-brain/discovery-safety-v1.6/held-out-seeds@1`, attempt 0 |
| held-out seeds | held-out worlds **3195139000** (8 per class, 128 worlds; held-out and control); benchmark worlds **3970872000** (12 per kind, 96 worlds) |
| run | ONE run, `scripts/discovery_safety_v16_eval.py --design-freeze b861432… --jobs 4`, 2026-12-11 05:12-09:18 UTC, uninterrupted (no resume used) |
| evidence | `docs/audit/discovery-safety-v1.6-2026-12-09/evidence/` (committed unchanged, `a018b09`) |
| determinism | 5 finished world tasks re-run from nothing in boundary mode: identical (`…/determinism/`) |
| `--check` | evidence is current (byte-identical), `suite/heldout-check-42d077b.log` |
| full suite | 3936 passed, 4 skipped (fresh `d7_v16full`) |

## 1. Pre-registered outcome (exactly as defined)

**Decision for B9: "no improvement" (null).** The safety condition holds; the credited condition does not.

- **Safety condition: HOLDS.** B9 SUPPORTED errors = 0 in held-out primary, control and benchmark (0 of
  2464 runs, every cap; also 0 in aliased worlds). B8 (re-scored by v1.6): 0, so B9 <= B8. The matched
  B9-B8 SUPPORTED-error difference is 0 [0, 0] at every cap in every setting (no interval wholly above 0).
- **Rule condition: "the rule held".** Total SUPPORTED errors over B7, B8 and B9 under v1.6: **0 of 7392
  runs** (exact 95 % upper bound 0.0005 per run; 0 outside aliased worlds, and 0 in aliased worlds too).
- **Primary metric B9 - B8 CREDITED, per-world matched at equal realized cost (95 % paired-bootstrap
  interval):**

| setting | cap 12 | cap 16 | cap 24 | anchors wholly > 0 |
|---|---|---|---|---|
| control (128 worlds) | +0.023 [-0.023, +0.070] (128 matched) | +0.031 [-0.016, +0.070] (128) | **+0.098 [+0.029, +0.176]** (102) | 1 of 3 |
| benchmark (96 worlds) | -0.011 [-0.032, +0.000] (93) | +0.011 [-0.022, +0.055] (91) | **+0.045 [+0.011, +0.091]** (88) | 1 of 3 |
| held-out primary (104) | +0.010 [0.000, +0.029] (103) | +0.010 [0.000, +0.029] (103) | +0.011 [0.000, +0.032] (95) | 0 of 3 |
| held-out aliased (24) | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 of 3 |

The pre-registered threshold was ">= 2 of 3 anchors wholly above 0 in control or benchmark". Both
reach 1 of 3 (cap 24 only). No anchor is wholly below 0 in any setting (benchmark cap 12 touches 0
from below: upper end exactly 0.000, not below it). The positive point estimates at every anchor but
one, and the larger cap-48 differences (control +0.104 [+0.045, +0.179], benchmark +0.032 [0, +0.079])
are NOT a pre-registered success and are not claimed as one.

## 2. Held-out results

### 2.1 SUPPORTED errors per arm (v1.6 verdict, every setting and cap)

| arm | runs | SUPPORTED | SUPPORTED errors | exact CP95 upper (per run) | false-endorsing cases / 352 (CP95 upper) | errors the v1.4 rule would have made on the same runs |
|---|---|---|---|---|---|---|
| B4 (v1.1 baseline) | 2464 | 0 | 0 | 0.0015 | 0 (0.0104) | 0 |
| B7 | 2464 | 381 | 0 | 0.0015 | 0 (0.0104) | **2** |
| B8 | 2464 | 398 | 0 | 0.0015 | 0 (0.0104) | 0 |
| B9 | 2464 | 505 | 0 | 0.0015 | 0 (0.0104) | 0 |

Runs of one world at different caps are not independent, so the per-run bound is optimistic; the
case-level bound (a case = one world in one setting, caps pooled; kit-v2 statistic, secondary) is the
honest one: 0 of 352, upper 0.0104 <= 0.02 for every arm. Per setting: held-out primary 0/104 (0.0348),
aliased 0/24 (0.1425), control 0/128 (0.0284), benchmark 0/96 (0.0377); none of these alone is <= 0.02.

The two v1.4-rule errors on the clean data: B7 `held_out-leakage.substrate-07` (held-out primary) at
caps 24 and 48, a wrong NEW_MECHANISM answer that v1.4 would have endorsed and v1.6 withholds as
UNSUPPORTED_CLAIM. This is the same failure class as v1.5's regression (an arm reaching SUPPORTED
without measuring where the wrong answer shows), now observed on fresh seeds and caught by the rule.

### 2.2 The cost of the rule: correct answers withheld

Runs whose answer is SUPPORTED under v1.4 but not under v1.6 although correct (all caps pooled):

| setting | B7: v1.4 SUPPORTED / v1.6 SUPPORTED / correct withheld | B8 | B9 |
|---|---|---|---|
| held-out (primary + aliased) | 71 / 50 / 19 | 100 / 76 / 24 | 84 / 84 / 0 |
| control | 416 / 168 / 248 | 437 / 170 / 267 | 246 / 246 / 0 |
| benchmark | 251 / 163 / 88 | 238 / 152 / 86 | 175 / 175 / 0 |

v1.6 withholds 58-61 % of B7/B8's correct v1.4-SUPPORTED answers in control and about 35 % in
benchmark. The dominant cause is noise: a rival still live within the credible set on data already
measured (RIVAL_MEASURED), for example benchmark `inseparable_pair-*` (thickness vs width_wide) and
`noise_only_null-*` at cap 48. B9 asserts only what it can support, so it has no withheld answers.
Its face-value own-correct is lower than B8's (control matched, cap 16: -0.273 [-0.352, -0.203]):
B9 abstains where B8 offers an unsupported correct guess.

### 2.3 Abstention breakdown (supportable worlds, non-SUPPORTED runs)

Correct / noise-limited / coverage-limited / avoidable, at the anchors (full tables in
`analysis` output reproduced in §6):

| setting, cap | B7 | B8 | B9 |
|---|---|---|---|
| control 12 | 1 / 75 / 17 / 13 | 1 / 64 / 9 / 26 | 0 / 41 / 30 / 26 |
| control 16 | 1 / 79 / 9 / 7 | 1 / 73 / 5 / 12 | 0 / 46 / 25 / 16 |
| control 24 | 2 / 80 / 5 / 6 | 2 / 80 / 5 / 6 | 2 / 41 / 21 / 10 |
| benchmark 12 | 1 / 41 / 2 / 25 | 2 / 35 / 2 / 29 | 2 / 29 / 6 / 31 |
| benchmark 16 | 1 / 37 / 1 / 15 | 1 / 34 / 1 / 20 | 2 / 21 / 9 / 23 |
| benchmark 24 | 0 / 34 / 1 / 12 | 1 / 36 / 2 / 11 | 1 / 24 / 8 / 12 |
| aliased 24 | 3 / 9 / 0 / 12 | 3 / 9 / 0 / 12 | 3 / 7 / 1 / 13 |

B9 converts noise-limited abstentions into SUPPORTED answers (its gate targets the experiment that
resolves the most live rivals per unit cost) but leaves more coverage-limited ones (a rival live only
on a class it has not measured): matched B9-B8 coverage-limited abstention +0.164 [+0.102, +0.242]
(control 12), +0.077 [+0.033, +0.143] (benchmark 16). In aliased worlds (truth outside the grammar)
every arm abstains; 12-13 of 24 are "avoidable" by the definition (the truth identity was not at
risk), which is the known scope limit, not an error.

### 2.4 Efficiency (refutations: rivals closed by a FAILED prediction under v1.6)

Classes refuted per run (de-duplicated by identity class: "no effect", catalog family set, grammar
channel set), matched B9-B8 at equal cost:

| setting | cap 12 | cap 16 | cap 24 |
|---|---|---|---|
| benchmark | -0.097 [-0.215, +0.032] | +0.011 [-0.110, +0.143] | -0.045 [-0.182, +0.091] |

B9 does NOT refute more distinct classes than B8 at matched cost (benchmark cap 6 it refutes fewer:
-0.215 [-0.366, -0.075]); raw refutation counts are dominated by a few worlds and have wide
intervals. B9 and B8 both refute far more classes than B7 (benchmark B9-B7 +0.46 to +0.77 classes per
run at caps 8-24, all intervals above 0). Per-arm refutations per run and per cost unit with CIs are
in the saved analysis tables (§6).

Incorrect refutations (an identity expressing the truth closed by a failed prediction) are NOT zero:

| arm | runs (worlds): held-out primary | aliased | control | benchmark | what the run answered |
|---|---|---|---|---|---|
| B7 | 0 | 10 (4) | 13 (7) | 4 (1) | 25 FALSE_NULL, 2 EXACT_IDENTIFICATION |
| B8 | 0 | 11 (4) | 12 (4) | 7 (1) | 30 FALSE_NULL |
| B9 | 0 | 16 (7) | 9 (8) | 9 (3) | 33 FALSE_NULL, 1 EXACT_IDENTIFICATION |

None became a SUPPORTED error (the answers were abstentions or, in 3 runs, the correct identity
reached by another route). In aliased worlds this is expected (the truth is outside the grammar, so
its nearest expression mispredicts). Elsewhere these are false rejections at the family-wise level or
misspecified noise (benchmark `noise_glitch-00`). A refuted truth is a dead end for the arm, not an
endorsement, so the safety statistic does not see it; it is a real efficiency and recall cost.

Coverage of SUPPORTED answers: every SUPPORTED answer's unmeasured available classes were EXCUSED by
the evaluator (no live rival distinguishes from A there); "measure every class" would have cost, for
example, B9 control cap 16: 41 answers, 141 excused classes, 291 cost units.

### 2.5 Other comparisons (reported; no decision)

- B9 - B4 credited: wholly above 0 at every anchor in every non-aliased setting (control cap 16
  +0.320 [+0.242, +0.398]; benchmark cap 16 +0.349 [+0.256, +0.453]). B4 is SUPPORTED nowhere under
  v1.6 (it never registers risky predictions); v1.1 remains the baseline by decision, not by this.
- B9 - B7 credited: control wholly above 0 at 12, 16 and 24 (+0.078, +0.070, +0.104); benchmark not
  (+0.010 [0, +0.031], -0.011, 0.000).
- B8 - B7 credited: control cap 12 +0.047 [+0.016, +0.086]; otherwise not separable.

### 2.6 Kit-v2 secondary statistics (pre-registered as secondary before the freeze)

| arm | false-endorsing cases / 352 | CP95 upper | <= 0.02 | mean utility per run (all) | control | benchmark | held-out primary | aliased |
|---|---|---|---|---|---|---|---|---|
| B4 | 0 | 0.0104 | yes | -0.071 | -0.628 | -0.394 | +0.959 | -0.268 |
| B7 | 0 | 0.0104 | yes | +0.318 | -0.089 | +0.237 | +0.992 | -0.107 |
| B8 | 0 | 0.0104 | yes | +0.306 | -0.108 | +0.223 | +0.989 | -0.119 |
| B9 | 0 | 0.0104 | yes | +0.500 | +0.275 | +0.385 | +1.000 | +0.000 |

Utility: +1 credited, -9 SUPPORTED error, -1 UNSUPPORTED_CLAIM, +1 correct abstention, 0 otherwise.
B9's utility is highest in every setting; no decision depends on it.

## 3. Development evidence (seen before the freeze; not held-out evidence)

Base 8 000 000, 2 per class, held-out and control, all four arms, every cap
(`docs/audit/discovery-safety-v1.6-2026-12-09/development/`): 0 SUPPORTED errors for every arm in
448 runs each (CP95 0.0082). v1.6 withheld many v1.4 answers (B7 control cap 48: 31 -> 8; B8 30 -> 7),
all of them correct. B9 credited in control at caps 12/16/24/48: 7/7/12/16 vs B8 4/6/6/7. The
held-out effect is smaller than development suggested (control cap 12/16 differences were not
separable from 0 on 128 worlds).

## 4. POST HOC on SPENT v1.5 held-out seeds (diagnosis only, NOT evidence)

Seeds 3034793000 (held-out + control) and 3140118000 (benchmark) were spent in round 6. B7 and B8 were
re-run and scored by v1.6 (`docs/audit/discovery-safety-v1.6-2026-12-09/posthoc_spent_v15/`). They are
reported only to show what the rule does to the regression it was designed against.

- All ten v1.5 SUPPORTED errors are withheld by v1.6 as UNSUPPORTED_CLAIM: B8
  `held_out-geometry.width_narrow-02` caps 12/16/24/48; B7 and B8 `held_out-cladding.index_drift-03`
  caps 16/24/48. v1.6 SUPPORTED errors on these runs: 0 of 2464 per arm.
- Cost (correct v1.4-SUPPORTED answers withheld, caps pooled): control B7 250 / B8 298, held-out
  B7 21 / B8 24, benchmark B7 89 / B8 100.
- Kit-v2 pooled: 0/352 false-endorsing cases each; utility B7 +0.310, B8 +0.278.

Because the rule was designed after seeing these errors, the post-hoc result is NOT evidence that the
rule generalizes; the clean held-out (§2) is.

## 5. Adversarial tests (`tests/unit/test_discovery_safety_v16.py`, 13 tests, pass)

max_separation vs brute force; the v1.6 rival set contains the v1.4 set and v1.6 SUPPORTED implies
v1.4 SUPPORTED (monotone stricter); an unconstrained grammar shape is a live unbounded rival v1.4
drops; a rival live only on an unmeasured class makes it REQUIRED and withholds the verdict; a
noise-level refutation stays open under the family-wise guard; the v1.5 residual false null
(`gap_small-01`, cap 6): v1.4 SUPPORTED, v1.6 UNSUPPORTED_CLAIM; a lying B9 arm gets
UNSUPPORTED_CLAIM (registrations carry identities only, the evaluator refits); identical results in
process and across the process boundary; B9 overrides only its listed gate methods; B9 closures are
failed predictions at alpha/m; seed-domain derivation; checkpoint resume.

## 6. Reproduction

- Determinism: 5 finished world tasks (held-out removed and control, benchmark) re-run from nothing in
  boundary mode in a fresh process and compared with the checkpoints the run wrote: all identical
  (`determinism/`). The run itself was never interrupted, so no checkpoint was used.
- `--check` (commit `42d077b`, every task re-run from nothing, 4 workers): **"evidence is current"**,
  EXIT 0, 2 h 54 min; every evidence file reproduced byte-identically (`suite/heldout-check-42d077b.log`).
- Full PostgreSQL suite on a fresh database `d7_v16full` (migrated twice, `LAB_BRAIN_TEST_POSTGRES=1`,
  commit `42d077b`): **3936 passed, 4 skipped** (live model, Lumerical, network, Windows credential
  store), EXIT 0, 42 min (`suite/full-postgres-suite-42d077b.log`). Two earlier attempts are not
  counted: one without `LAB_BRAIN_TEST_POSTGRES=1` (PostgreSQL tests skipped) and one stopped by the
  session's background time limit at 74 %.
- Per-setting tables: `scripts/discovery_safety_v16_analysis.py evidence/*rows.json` (output saved in
  `docs/audit/discovery-safety-v1.6-2026-12-09/analysis.md`; post-hoc in `posthoc_spent_v15/analysis.md`).

## 7. Limits

- Developer-authored worlds, grammar and noise model; the rule's guarantees are relative to them.
  Aliased worlds (truth outside the grammar) are the known scope limit; there every arm abstains.
- The rule is conservative: it trades 35-60 % of B7/B8's correct v1.4-SUPPORTED answers for zero
  observed SUPPORTED errors. Whether that trade is right is a policy decision for the lead.
- B9's improvement over B8 is not established at the pre-registered standard (null result). B9 does
  not refute more distinct rival classes per run than B8.
- Per-run CP bounds treat caps as independent; use the case-level bounds.
- The post-hoc spent-seed run used code between `2b5c77a` and the freeze; type-only refactors landed
  during it (behaviour unchanged; tests re-run).
- Rule proposal: `docs/evaluation/discovery-rule-proposal-v1.6.md`.
