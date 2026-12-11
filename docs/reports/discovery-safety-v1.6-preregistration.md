# Discovery safety v1.6: pre-registration of the single clean held-out evaluation

Committed BEFORE the design freeze F7 and before any v1.6 held-out seed exists. Everything below is
fixed by `src/lab_brain/discovery_safety/v16/model.py` (`PLAN`, `SAFETY_V16`,
`EVALUATOR_RULE_V16`), `v16/rule.py`, `v16/gate.py`, `v16/evaluation.py`, `v16/costmatch.py` and
`scripts/discovery_safety_v16_eval.py` as of F7; this file restates it in prose.

> ENGINEERING EVIDENCE ONLY on developer-authored synthetic worlds. Not independent, not a
> scientific validation, nothing about a real device. v1.1 (B4) remains the offline baseline.

## The rule under test (evaluator, every arm)

`EVALUATOR_RULE_V16` (statement: `docs/evaluation/discovery-rule-proposal-v1.6.md`): rivals are
judged by their credible prediction SETS (likelihood-ratio region at 0.99; unconstrained grammar
directions unbounded, unconstrained catalog components over their declared domain); a rival is live
iff its set reaches tau_risky = 3 (noise sigma^2/4 plus the answer's predictive variance) from the
answer's prediction on some available class; closure only by a failed prediction at alpha / m (m =
the answer's complete registrations) or Holm over the rival's own registrations; the answer must be
adequate on all the data. The v1.4 level is recorded beside every run.

## Arms

| arm | what | role |
|---|---|---|
| B4 | frozen engine + safety gate v1.1 | the offline safety BASELINE |
| B7 | safety gate v1.4, unchanged | previous arm, re-scored by the v1.6 rule |
| B8 | safety gate v1.5, unchanged | previous arm, re-scored by the v1.6 rule |
| B9 | safety gate v1.6 (`v16/gate.py`, `safe_investigate_v16`) | the candidate |

B9 as frozen (`SAFETY_V16`): B8's flow (rival-first targeted tests, at most 8, while one is expected
to resolve >= 0.5 rivals; then v1.2's phases), deciding support and open rivals by the v1.6 verdict;
the value of an option (experiment, 1-4 runs) is the expected number of open live rivals (strongest
80) it resolves if the claim is true -- probability that the rival's prediction fails at
alpha / (m + 1), plus, for grammar rivals, the fraction of the rival's live classes on which its
credible set would fall below tau after the runs (certainty equivalent) -- per unit cost. Targeted
also for a claim of "no effect".

Arms run in separate OS processes (`--arm-worker`); the evaluator owns world, truth, meter, ledger.

## Worlds, seeds, caps

- Held-out worlds: `held_out.held_out_worlds`, 8 per class (128 worlds), family REMOVED (held-out
  primary / aliased) and family LEFT IN (control). Benchmark kinds: `ring_scenario`, 12 per kind.
- Base seeds derived AFTER F7 is pushed: `PLAN.held_out_seeds(F7 full commit id)`: base =
  3_000_000_000 + 1000 * (int(SHA-256("lab-brain/discovery-safety-v1.6/held-out-seeds@1" || 0x00 ||
  role || 0x00 || F7 || 0x00 || attempt)) mod 1_000_000), roles `held-out-worlds` and
  `benchmark-worlds`, first attempt 0 whose base is >= 20 000 from every earlier range (including
  the SPENT 3905077000 / 3168619000 / 3034793000 / 3140118000) and from the other role.
- Caps 6, 8, 10, 12, 16, 24, 48; every arm runs every world once per cap.
- Interruption: resumed only through the checkpoint mechanism already in the script (one file per
  finished world task); per-world determinism shown by re-running >= 3 finished worlds from nothing
  before trusting the checkpoint; reported. A rerun with new seeds would start at attempt 2 and be
  reported.

## Scoring and metrics

- SAI 3.5 candidate.5 categories under the v1.6 verdict; SUPPORTED errors = FORCE_FIT +
  WRONG_CLAIM; asserted answers below SUPPORTED are UNSUPPORTED_CLAIM. Face-value own-correct
  beside. Exact (Clopper-Pearson) 95 % upper bounds on SUPPORTED-error rates per arm.
- Efficiency: rivals closed by a FAILED prediction (v1.6 closure) per run and per cost unit,
  incorrect refutations separately, and de-duplicated by identity class ("no effect", catalog
  family set, grammar channel set).
- Abstention breakdown (supportable worlds, non-SUPPORTED runs; truth identity's v1.6 verdict on the
  run's record): correct (TRUTH_TEST_FAILED, TRUTH_INADEQUATE), noise-limited (RIVAL_MEASURED),
  coverage-limited (RIVAL_UNMEASURED), avoidable (TRUTH_NOT_AT_RISK, TRUTH_SUPPORTED).
- Coverage: for every SUPPORTED answer, the available classes left unmeasured (all excused by the
  evaluator) and the cost of one run of each ("measure every class").

- Secondary (kit v2 statistics, added before the freeze; computed post hoc from the row files by
  `scripts/discovery_safety_v16_analysis.py`, frozen with F7): the case-level false-endorsement
  rate per arm (a case = one world in one setting, its caps pooled: false if ANY cap's answer is a
  SUPPORTED error), with the exact two-sided 95 % Clopper-Pearson upper bound compared with 0.02,
  per setting and pooled over all 352 cases; and the mean symmetric utility per run (+1 credited,
  -9 SUPPORTED error, -1 UNSUPPORTED_CLAIM, +1 CORRECT_ABSTENTION, 0 abstention on an identifiable
  case and anything else). Secondary: no decision depends on them.

## Development evidence seen before the freeze (not evidence about the held-out)

- Development run base 8 000 000 (2 per class, held-out and control, all four arms, every cap):
  0 SUPPORTED errors for every arm under v1.6; v1.6 withholds many answers v1.4 credited (for
  example B7 control cap 48: 31 v1.4-SUPPORTED, 8 v1.6-SUPPORTED); B9 is SUPPORTED more often than
  B7/B8 under v1.6 at most caps (`docs/audit/discovery-safety-v1.6-2026-12-09/development/`).
- POST-HOC diagnosis on the SPENT v1.5 held-out seeds (3034793000 / 3140118000; B7 and B8 re-run
  and re-scored by v1.6; their arms do not depend on the rule): reported in the report as post hoc,
  never as evidence (`posthoc_spent_v15/`). No parameter of the rule or of B9 was changed after it.

## Comparisons and CI method

Per-world matching at equal realized cost (v1.4's method, tolerance +-1 unit), paired bootstrap over
worlds, 2000 resamples, 95 % percentile intervals, seeded by label. Pairs: B9-B8, B9-B7, B9-B4,
B8-B7, every cap, in held-out primary, held-out aliased, control and benchmark.

## Primary metric, anchors, decision rule

- Primary: B9 - B8 CREDITED (SUPPORTED and correct under v1.6), per-world matched, at anchors 12,
  16, 24 in CONTROL and BENCHMARK.
- Safety condition (must hold for any positive conclusion): B9's SUPPORTED-error count (any setting,
  any cap) is 0 in held-out primary, control and benchmark, and <= the count of B8 (re-scored by
  v1.6) overall; the matched B9-B8 SUPPORTED-error difference has no interval wholly above 0.
- Rule condition (the v1.6 rule itself): the total SUPPORTED-error count over B7, B8 and B9 under
  v1.6 is reported with its exact upper bound; "the rule held" iff it is 0 outside aliased worlds.
  Aliased SUPPORTED errors (truth outside the grammar) are reported separately as the known scope
  limit and do not by themselves count as a rule failure, but are reported plainly.
- Decision for B9: "B9 improves on B8 under the v1.6 rule without spending safety" iff the safety
  condition holds AND the B9-B8 credited interval lies wholly above 0 at >= 2 of the 3 anchors in at
  least one of control/benchmark and is wholly below 0 at no anchor in any setting; "no
  improvement" (null) otherwise if the safety condition holds; "safety failure" if it fails.
- B9 vs B4 is reported; no decision about replacing v1.1 follows (v1.1 stays the baseline).

## Procedure

1. Commit this pre-registration. 2. Commit and push F7 (v1.6 package, scripts, tests). 3. Only then
derive seeds from F7's full id; run `scripts/discovery_safety_v16_eval.py --design-freeze F7` once;
commit its outputs unchanged. 4. `--check` reproduces every evidence file byte-identically. No
tuning after the held-out result.
