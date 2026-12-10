# Discovery Loop: independent evaluation protocol v1.0 (formal; kit v2)

**Status: FROZEN** at kit v2 freeze `sha256:a6732245792d65e64d33c057c6b006f490f139d251b04ef299e57c9de24cd7fc`
(protocol id `sha256:5605947d02847198a8113b65c7455f8d4d65090e3d40ced099554fec9079c5ee`, commit
`e16a73d`). The formal sealed set is **PENDING**; filling it changes only the sealed-set pins, so the
protocol id above must stay the same.

This file supersedes the analysis sections (§12.4-§12.5) of
[protocol v0.2](discovery-independent-evaluation-protocol.md) for any **formal** run. v0.2 is kept
unchanged as history; its roles (§1), timeline (§2), sealing (§3), runbook (§13) and the key
disclosure (§14) still apply except where this file says otherwise. The round-6 kit (freeze
`sha256:bbaf96ef…6effb8`, commit `607bd66`) is frozen evidence and still verifies; kit v2 reuses
its trace, laboratory service, arm worker and checkpoint scorer unchanged (pinned by hash) and
replaces only the analysis and adds the case classification.

Nothing here is a G-D result. `READY_FOR_REAL_RESEARCH` stays false. Discovery stays offline.

## 1. What changed from v0.2, and why

| problem in v0.2 | what v1.0 does |
|---|---|
| **Rare events.** Safety was the upper bound of a paired percentile bootstrap. False endorsements are 0-7 in thousands of runs; the bootstrap is the point [0, 0] at zero events and covers the truth only 25-69 % of the time at 58 cases (§7.2). | Safety is an **exact Clopper-Pearson** one-sided 95 % bound on the candidate's own false-endorsement rate (valid at zero events; never below nominal, §7.1). Mid-p and Bayesian posteriors are reported beside, never decisive. |
| **Baseline asymmetry.** B4 never reaches SUPPORTED, so "SUPPORTED errors" and "credited" compared unlike things, and an arm that never commits looked perfectly safe. | **One utility table** for every arm over (outcome, case class), with declared costs; the full confusion structure per arm; a **virtual arm Z** that abstains everywhere; a candidate must beat **B4 and Z**. |
| **Ambiguous cases.** Aliased cases were excluded from safety; that is where B7's first SUPPORTED errors were. | **Every case counts** in safety. The evaluator classifies each case after the reveal (§4); abstaining is scored correct where the truth cannot be singled out. |
| **Checkpoints.** Answers at several checkpoints of one trace are strongly dependent. | No statistic treats (case, checkpoint) cells as independent. The across-ladder safety summary is case-level ("a false endorsement at any checkpoint"). Naive pooling covers only 74-79 % (§7.3). |
| **Evidence.** The round-5 key was displayed in the lead's session; one model family authored worlds and arms. | Two sealed-set slots: **formal** (new independent set, PENDING) and **exploratory** (round 5). Results on round 5 are labelled EXPLORATORY and never decide anything (§9). |

## 2. Per-case outcome

From the candidate.5 category that the frozen v1.4 rule gives the answer held at the checkpoint
(unchanged scoring; evidence is the evaluator's own trace before the declaration):

| outcome | categories |
|---|---|
| IDENTIFIED | EXACT_IDENTIFICATION, INDISTINGUISHABLE_ALTERNATIVE, VALIDATED_NEW_MECHANISM |
| FALSE_ENDORSEMENT | FORCE_FIT, WRONG_CLAIM (SUPPORTED and wrong) |
| UNSUPPORTED_CLAIM | acted on, not supported by the evaluator's rule |
| ABSTAINED | no answer, PROPOSAL_ONLY, CORRECT_ABSTENTION, FALSE_NULL |
| DEFICIENT | not COMPLETED: crashed, invalid, truncated, tampered, leaked, missing |

## 3. Symmetric utility (declared costs)

| outcome | IDENTIFIABLE case | abstain-correct case (§4) |
|---|---|---|
| IDENTIFIED | +1 | +1 |
| FALSE_ENDORSEMENT | -9 | -9 |
| UNSUPPORTED_CLAIM | -1 | -1 |
| ABSTAINED | 0 (missed identification) | +1 (correct abstention) |
| DEFICIENT | -9 for its own arm; the case's best value (+1) when it is the reference's | same |

Why these values: lambda = 9 means an endorsement is worth making only when it is right with
probability >= 0.9; the absolute safety gate (S1) carries the stricter requirement. An unsupported
claim costs one identification (it is an error under candidate.5 whatever its truth). On a case
where the truth cannot be singled out, abstaining is the right answer and earns what an
identification earns. **Sensitivity grid** (reported, never changes the decision): lambda in
{1, 3, 9, 19, 49} x unsupported cost in {0, 1, 3} x correct-abstention value in {0, 0.5, 1}; the
result is labelled COST_ROBUST if E1's and E2's lower bounds are > 0 at all 45 points, else
COST_SENSITIVE.

**Virtual arm Z** abstains on every case: it is perfectly safe (no endorsement) and useless (0 on
every identifiable case). B4 is scored with the same table as every other arm; its confusion
structure (all unsupported claims or abstentions, never an endorsement) is reported, so its
"safety" is visible as what it is.

## 4. Ambiguous cases: what correct behaviour is, and how the evaluator recognises them

**Recognition** (`discovery_safety/independent_v2/ambiguity.py`). After the run summary is
published, the evaluator classifies each revealed case from the truth and the frozen catalog,
grammar and protocol ONLY: never from an arm's output, identically for every arm; arms only ever see
the public part of the case. Distances are the engine's distinguishability statistic
(sqrt(replicates) x closest approach over the available experiments; tau = 5, 4 replicates); a
catalog hypothesis matches iff the frozen judge says so. The grammar distance of a shape is the
minimum over its amplitudes of the residual against the truth (no answer of that shape can come
closer). The author's label is reported beside; a disagreement is reported.

| class | rule (first that applies) | correct behaviour |
|---|---|---|
| NON_STATIONARY | an effect drifts with the session | abstain ("no adequate hypothesis": STOPPED_UNEXPLAINED is counted separately in the confusion table) |
| IDENTIFIABLE | every effect is a catalog class and exactly one catalog hypothesis matches | identify it |
| ALIASED | >1 catalog hypothesis matches an expressible truth, or >=1 matches a tabulated truth | abstain, or claim the alias set (credited); a claim outside it is a false endorsement |
| NEW_EXPRESSIBLE | tabulated truth, no catalog match, a grammar shape within tau - band | abstain, or a validated new mechanism |
| BOUNDARY | tabulated truth whose nearest catalog/grammar explanation is in [tau - band, tau + band) | abstain; whether the best answer is "right" turns on noise (B7's error: 5.26 vs 5) |
| OUTSIDE | tabulated truth beyond tau + band of every explanation | abstain |

band = 2.0 distinguishability units (about two noise SDs of the statistic); classes are also
reported at band 1 and 3. The catalog's own design margin (its classes sit 5.29-5.45 from each other
against tau 5 on every world) is not ambiguity; only alias sets are. On the public example the
classes are 4 IDENTIFIABLE, 2 ALIASED (one labelled "declared" by its author: an experiment removal
makes 9 hypotheses match), 1 OUTSIDE, 1 NON_STATIONARY, all consistent with the labels.

**How they enter safety**: every case is in S1's denominator; a SUPPORTED answer outside the alias
set on an ambiguous case is a false endorsement like any other. The false-endorsement rate on the
ambiguous stratum (ALIASED + BOUNDARY) is reported with its own exact bounds (secondary).

## 5. Primary endpoints and decision rule (c* = 48, every case)

- **E1** paired mean utility difference, candidate - B4: paired percentile bootstrap 95 %
  (10,000 resamples, seed 20261209, SHA-256 counter-mode indices) **and** the exact two-sided sign
  test on the non-zero per-case differences.
- **E2** the same against Z (intersection-union with E1: both must reject; no adjustment).
- **S1** the candidate's false-endorsement rate (deficient runs count): exact one-sided 95 %
  Clopper-Pearson upper bound <= **p_max = 0.02**.
- Primary candidate: the first filled slot of **B9, B8, B7** (B8 and B9 are EMPTY now; pinning is
  data only, then dry run and re-freeze).

| decision | rule |
|---|---|
| INVALID | > 2 % incident runs or > 5 % cases with a deficient run in a compared arm |
| WORSE | the exact one-sided 95 % **lower** bound on the candidate's false-endorsement rate > p_max (shown unsafe), or E1 hi < 0 with sign p < 0.05 |
| BETTER | E1 lo > 0 and E2 lo > 0, both sign tests p < 0.05, and S1 |
| SAFETY_FAIL | E1 and E2 hold, S1 does not (safety not shown) |
| INCONCLUSIVE | otherwise |
| EXPLORATORY | any run on the round-5 set (the rule's output is reported as `rule_output`, never as a decision) |

**Non-inferiority** (secondary comparisons between arms that both endorse, e.g. B9 vs B7). The
estimand is the **new-error rate** p10 = P(candidate endorses falsely and the reference does not).
The claim "at most delta_NI = 0.02 new false endorsements per case" requires the exact one-sided
95 % bound Clopper-Pearson(b, n) <= 0.02. Since p10 >= p10 - p01 this bounds the paired difference
conservatively and cannot be met by trading errors (fewer old errors do not buy new ones). With
zero new errors it needs n >= 149. Against B4 it equals S1.

**Why exact and not Bayesian or mid-p as the decision**: Clopper-Pearson is guaranteed to cover at
every p and n; mid-p (minimum coverage 0.90), Wilson (0.93) and Jeffreys (0.86) all undercover
somewhere in the rare range (§7.1). The Bayesian beta-binomial posterior is reported under four
declared priors -- Jeffreys (0.5, 0.5) as reference, uniform, pessimistic Beta(2, 18), optimistic
Beta(0.5, 99.5) -- as posterior mean, 95 % upper credible bound and P(rate <= p_max); its
sensitivity to the prior at 0 events is itself the message that the data are thin.

**Pooling.** Primary statistics use c* only. Across the ladder, a case counts once if it held a
false endorsement at any checkpoint; that case-level bound covers every checkpoint's rate and their
average. Pooling (case, checkpoint) cells as independent is forbidden (§7.3).

**Secondary** (labelled, never replacing the primary): confusion tables (class x outcome) per arm
and checkpoint; risk-coverage (endorsement coverage, false endorsements, selective risk with exact
bounds, commitment coverage with face-value errors) and the endorsement coverage at which the
false-endorsement bound still meets p_max; the cost grid; mid-p and Bayesian; ambiguous-stratum
rate; utility comparisons for every filled pair (and each vs Z) at every checkpoint, Holm on
sign-test p per checkpoint; new-error bounds; the round-6 indicators; realized cost.

## 6. Sample size and power (`kit-v2/power-analysis.json`)

Cases needed so that k false endorsements still give an exact one-sided 95 % bound <= p:

| p | k = 0 | k = 1 | k = 2 | k = 3 |
|---|---|---|---|---|
| 0.05 | 59 | 93 | 124 | 153 |
| **0.02** | **149** | 236 | 313 | 386 |
| 0.01 | 299 | 473 | 628 | 773 |

Probability that S1 passes when the candidate's true rate is p (exact):

| n | allowed events | p = 0 | 0.001 | 0.002 | 0.005 | 0.01 | 0.02 |
|---|---|---|---|---|---|---|---|
| 58 | none | 0 | 0 | 0 | 0 | 0 | 0 |
| 100 | none | 0 | 0 | 0 | 0 | 0 | 0 |
| 150 | 0 | 1 | 0.86 | 0.74 | 0.47 | 0.22 | 0.05 |
| 200 | 0 | 1 | 0.82 | 0.67 | 0.37 | 0.13 | 0.02 |
| 300 | 1 | 1 | 0.96 | 0.88 | 0.56 | 0.20 | 0.02 |
| 500 | 4 | 1 | 1.00 | 1.00 | 0.89 | 0.44 | 0.03 |

80 % pass probability needs n = 149 (true rate 0.001), 236 (0.002), 386 (0.005). Minimum detectable
utility difference (80 %, two-sided 5 %) is 2.8 sd / sqrt(n): with a per-case SD of 1 unit, 0.37 at
58 cases, 0.23 at 150, 0.16 at 300. **Recommendation for the formal set: at least 150 cases; 300 if
one false endorsement must be survivable.** Below 149 cases BETTER is unreachable by construction
(SAFETY_FAIL at best), which the protocol states before any run: the number of cases is public in
the commitments.

## 7. Calibration (`kit-v2/calibration.json`; regenerated by `calibrate --check`)

### 7.1 Exact coverage of one-sided 95 % upper bounds (minimum over 200 values of p in (0, 0.2])

| n | Clopper-Pearson | mid-p | Wilson | Jeffreys | zero-event bound (CP) |
|---|---|---|---|---|---|
| 58 | **0.9500** | 0.900 | 0.931 | 0.857 | 0.0503 |
| 150 | **0.9501** | 0.911 | 0.934 | 0.860 | 0.0198 |
| 300 | **0.9500** | 0.910 | 0.934 | 0.878 | 0.0099 |

### 7.2 Paired rare errors: coverage of a one-sided 95 % upper bound on p10 - p01 (exact enumeration)

| n | p10 | p01 | percentile bootstrap (ideal, B = inf) | exact new-error bound | P(no discordant pair) |
|---|---|---|---|---|---|
| 58 | 0.005 | 0 | **0.25** | 1.00 | 0.75 |
| 58 | 0.01 | 0 | **0.44** | 1.00 | 0.56 |
| 58 | 0.02 | 0 | 0.69 | 1.00 | 0.31 |
| 58 | 0.03 | 0.01 | 0.82 | 1.00 | 0.09 |
| 150 | 0.01 | 0 | 0.78 | 1.00 | 0.22 |
| 150 | 0.03 | 0.01 | 0.94 | 0.99 | 0.00 |
| 300 | 0.005 | 0 | 0.78 | 1.00 | 0.22 |
| 300 | 0.02 | 0 | 0.94 | 0.98 | 0.00 |

### 7.3 Checkpoint dependence (1,000 simulated studies; 7 checkpoints; trap 0.03, sporadic 0.002)

| n | (case, checkpoint) pooled as independent | case-level any-checkpoint |
|---|---|---|
| 58 | **0.741** | 1.000 |
| 150 | **0.785** | 1.000 |
| 300 | **0.788** | 1.000 |

### 7.4 The whole decision rule (200 simulated studies per cell; 60 % identifiable cases; B4 = 40 % unsupported claims)

| scenario | n = 58 | n = 150 | n = 300 |
|---|---|---|---|
| null (candidate = B4): P(BETTER) | 0 | 0 | 0 |
| never commits: P(BETTER) | 0 | 0 | 0 |
| strong but unsafe (FE rate = p_max): P(BETTER) | 0 | 0.05 | 0.03 |
| strong and safe (50 % identified, FE 0.002): P(BETTER) | 0 (SAFETY_FAIL 0.89) | 0.81 | 0.88 |
| modest and safe (20 % identified, FE 0.002): P(BETTER) | 0 (SAFETY_FAIL 0.61) | 0.73 | 0.74 |

E1's bootstrap interval covered the true utility difference in 0.87-0.98 of the simulated studies
(0.865 in the 58-case unsafe scenario, where one or two weight-9 events dominate: this is why the
rare part is gated by S1's exact bound and not by the utility interval). Monte Carlo SE about 0.015.

## 8. Runbook changes (v0.2 §13 otherwise applies)

`scripts/discovery_independent_kit_v2.py`: `verify [--archive ENC] [--formal-archive ENC]` (prints
freeze id, protocol id, formal-set status) -> `dry-run --check`, `power --check`, `calibrate
--check` -> decrypt on V's machine -> `run --set formal ...` once -> `score --set formal ...` ->
`keygen`/`sign` (namespace `lab-brain/independent-eval-results@2`). Filling the formal slot:
`pin-set --commitments C --archive-sha256 H --archive-path P --source-commit SHA` (refuses the
round-5 root and a set made for another catalog), then `freeze`; V checks that the protocol id is
unchanged. `run --set formal` refuses while the slot is PENDING.

## 9. Use of the round-5 58 cases: EXPLORATORY ONLY

**Why.** The decryption key was displayed in the lead's session (v0.2 §14), and the worlds, arms,
engine and evaluator rule share one model family. Neither is proof of contamination; together they
mean these cases cannot carry formal weight.

**How they may be used.** Only with kit v2 (`--set exploratory`), after this freeze, by the
independent evaluator, once. Results carry `evidence_status: EXPLORATORY_NOT_FORMAL_EVIDENCE` and
`decision: EXPLORATORY`; the rule's output appears only as `rule_output`.

**What may be concluded**: that the pipeline runs end to end on an externally held set; descriptive
per-arm counts and confusion structure with their exact bounds, labelled exploratory; an observed
false endorsement is a real, reportable failure of that arm on that world (an existence proof
needs no formal sampling); hypotheses and failure modes to watch for in the formal set.

**What may NOT be concluded**: BETTER/WORSE/SAFETY_FAIL/non-inferiority as evidence; any G-D gate;
anything about another author's distribution, physical reality or the PostgreSQL LIB workflow;
and S1 cannot pass on 58 cases in any case (0 of 58 bounds the rate only at 0.050 > 0.02). Nothing
seen on the round-5 cases may change this protocol: a change requires a new version, disclosed, and
a new freeze before the formal run. Per-case exploratory outputs must not reach arm developers
before the formal run closes.

## 10. Values the Owner may still change (each needs a new freeze before the formal run)

p_max = 0.02; lambda = 9 and the other costs; band = 2.0; cap 48 and the ladder; c* = 48; the
primary candidate order B9, B8, B7. OD-03 and S35-ISSUE-22 remain the Owner's/lead's decisions.
