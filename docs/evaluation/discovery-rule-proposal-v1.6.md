# Discovery evaluator rule v1.6: credible-set rivals (proposal for S35-ISSUE-23)

Status: PROPOSAL from the Discovery engineer (round 7). Implemented in the evaluator as
`EvaluatorRuleV16` (`src/lab_brain/discovery_safety/v16/model.py`, `v16/rule.py`); evidence in
`docs/reports/discovery-safety-v1.6.md`. The spec (`ACTIVE_SPEC.yaml`, `docs/spec/**`) is the
lead's and is not edited here. Everything below is ENGINEERING EVIDENCE ONLY on developer-authored
synthetic worlds.

## 1. The weakness it closes (S35-ISSUE-23, rival scope)

Under the v1.4 rule a rival of an answer A is an alternative whose FITTED prediction is at least
tau_risky combined standard units from A's on some available experiment, the rival's own predictive
SD counting as noise. Two consequences:

1. The wider a rival's uncertainty, the LESS it is a rival. A grammar shape whose coupling term the
   data barely constrain predicts "anything" on the gap array; its huge SD makes it "not separable"
   from A there.
2. A shape whose term the data do not constrain at all predicts nothing and is no rival. "No
   effect" is held against grammar shapes only at their fit.

So the rival set depends on what the arm chose to measure, and an arm that targets the rivals it
can currently see reaches SUPPORTED without measuring where a wrong answer would show (v1.5: B8
`geometry.width_narrow-02`, four SUPPORTED errors; development: a false SUPPORTED "no effect").

## 2. The rule

Notation: D = all data recorded in the evaluator's ledger; x ranges over the AVAILABLE experiment
classes; n_max = 4 runs; tau = tau_risky = 3; alpha = 0.01.

**R1. Credible prediction set.** For an identity R refitted by the evaluator to data D, its
credible set on x is every response R can give when its parameters lie in its likelihood-ratio
credible region at level `credible_level` = 0.99 (radius sqrt(chi2_k^-1(0.99)), k = number of
constrained directions). A parameter direction the data do not constrain is bounded by the declared
domain (catalog components) or UNBOUNDED (grammar terms, which declare no amplitude domain). "No
effect" is the single point 0.

**R2. Live rival.** R is a live rival of A iff (a) R is adequate on D (global test at
alpha_adequacy, one-outlier tolerant for catalog hypotheses; a grammar shape is fitted over its
constrained directions); (b) R has no more components than A (a grammar shape is one cause);
(c) for catalog-vs-catalog and catalog-vs-"no effect", as v1.4 (the engine oracle's distinguishability
over declared domains; "no effect" against a catalog hypothesis at its smallest declared effect);
otherwise (d) on some available x, R's credible set contains a response whose separation from A's
prediction, per entry in units sqrt(sigma^2 / n_max + sd_A^2), is >= tau. An unbounded direction
that x reads makes R live on x. "No effect" is held against every grammar shape this way (its
credible set against zero, not its fit).

**R3. Closure only by a failed prediction, family-wise.** A live rival R is closed iff
(a) some complete registration of A PASSED and R's evaluator prediction, refitted to the data
recorded BEFORE that registration (v1.4's `predict_rival`), FAILS the pass test on that
registration's runs at level alpha / m, m = number of complete registrations of A (the truth, if
it is R, is checked m times: the family-wise false-refutation rate stays <= alpha); or (b) Holm's
step-down at family-wise alpha over R's OWN complete registrations rejects one. A rival whose
prediction on the tested experiment is unbounded cannot be closed by that test. Separation, a
passed registration of R, or a rival dropping out of the rival set by a narrowing credible set are
not refutations (the last is allowed: a rival the data have made indistinguishable from A is no
longer a rival, but it is never COUNTED as refuted).

**R4. SUPPORTED.** A is SUPPORTED iff A is a known identity; some complete registration of A passed
and is risky; Holm at family-wise alpha over A's complete registrations rejects none; A is adequate
on ALL of D; A predicts on every available class; and no live rival of A on D is open.

**R5. Falsification coverage is computed, not imposed.** For a verdict the evaluator reports
REQUIRED classes (available classes on which some still-open live rival is live) and EXCUSED classes
(unmeasured classes on which no live rival's credible set reaches tau from A: "no live rival
predicts a detectably different response here under the world's noise"). A SUPPORTED verdict has no
required class; it may leave classes unmeasured, each with the computed excuse. There is no
"measure every class" requirement.

Every input that decides SUPPORTED is computed by the evaluator from its own hash-chained ledger;
the arm supplies identities, experiments and run counts only.

## 3. Properties

- **Monotone vs v1.4** (tested on real ledgers): every v1.4 rival is a v1.6 rival; v1.6 closes no
  rival v1.4 leaves open; a v1.6-SUPPORTED identity is v1.4-SUPPORTED. Re-scoring an arm whose
  behaviour does not depend on the rule can only withhold answers, never add one.
- **Scope limit (closed-world guarantee).** The guarantee is relative to the declared catalog and
  grammar: a truth outside both is caught only through a misfit (claim adequacy, R4) or a live
  rival that happens to cover it. Aliased worlds whose truth differs from the best grammar
  composition by less than the noise over the available classes are undecidable by any rule over
  this rival universe; the correct behaviour there is abstention, which v1.6 produces only when some
  in-grammar rival remains live (see the report, §5).
- **Cost.** The credible-set scope makes SUPPORTED harder to reach at small caps (the report gives
  the abstention cost per setting and cap), but far cheaper than "measure every class": the report
  compares the classes v1.6 excused on SUPPORTED answers with their cost.

## 4. Parameters (pre-declared, not tuned on held-out data)

`credible_level` 0.99 (the same level as the adequacy test, so a rival adequate on the data is
judged over the parameters the same data cannot reject); tau_risky 3, n_max 4, alpha 0.01,
alpha_adequacy 0.01, z_max 4 (all v1.4's).

## 5. Suggested wording for S35-ISSUE-23

> A SUPPORTED answer A must have survived a risky registration, and every alternative of no greater
> complexity in the declared rival universe (catalog, grammar, "no effect") that is adequate on all
> the recorded data must either (i) have had its evaluator prediction fail, at family-wise level,
> on a registration of A that passed, or its own registrations rejected by Holm; or (ii) be unable,
> anywhere in its credible parameter region (unbounded where the data and its declared domain do
> not bound it), to produce a response on any available experiment that differs detectably
> (tau_risky at max_runs, under the declared noise and A's own predictive uncertainty) from A's
> prediction. The evaluator reports which experiment classes each verdict still requires and why
> every unmeasured class was excused.

## 6. What the single clean held-out run says about the rule (F7 `b861432`, seeds 3195139000 / 3970872000)

- Rule condition HELD: 0 SUPPORTED errors under v1.6 over B7, B8 and B9 (0 of 7392 runs; 0 of 352
  cases per arm, exact case-level upper bound 0.0104 <= 0.02), aliased worlds included.
- On the same clean runs the v1.4 rule would have endorsed 2 wrong answers (B7
  `held_out-leakage.substrate-07`, caps 24 and 48); v1.6 withheld both.
- Cost: v1.6 withholds 58-61 % of B7/B8's correct v1.4-SUPPORTED answers in control and about 35 %
  in benchmark, mostly because a rival is still live inside its credible set on data already measured
  (noise-limited), not because a class was left unmeasured.
- The arm built for the rule (B9) did not beat B8 at the pre-registered standard (null), though it
  had zero SUPPORTED errors and the highest kit-v2 utility.

Recommendation to the lead: adopt R1-R5 as the SUPPORTED criterion for S35-ISSUE-23 if the spec
prefers zero observed false endorsement to recall; record the abstention cost beside it. This is
engineering evidence on developer-authored worlds only, not an independent validation.
