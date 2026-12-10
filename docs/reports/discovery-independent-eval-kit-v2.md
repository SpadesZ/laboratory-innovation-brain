# Discovery independent-evaluation kit v2 / formal protocol v1.0 (round 7)

**Status: kit v2 and formal protocol v1.0 are frozen and verified. The formal sealed set is still
PENDING (another engineer is preparing it), and the round-5 58 cases are EXPLORATORY ONLY. Nothing
has been run on any sealed case.** Everything measured here comes from the PUBLIC example
(8 worlds), from hand-made numbers or from simulated studies. It is evidence about the plumbing and
the statistical methods only. It says nothing about any sealed set, the arms' merit, physical
reality or any G-D gate. `READY_FOR_REAL_RESEARCH` stays false; G0 and G-D stay NOT PASSED. No
model, network, simulator, Lumerical, paid call, merge, deploy or SAI activation was used.
`ACTIVE_SPEC.yaml`, `docs/spec/`, `benchmarks/discovery_independent/authoring/`, the v1.4-v1.6 arm
code and every round-6 kit file are unchanged.

Branch `claude/lib-implementation-agent-47evs0-independent-eval2` (from `f5ca411`). Protocol:
[`docs/evaluation/discovery-independent-evaluation-protocol-v1.0.md`](../evaluation/discovery-independent-evaluation-protocol-v1.0.md)
is a new file; protocol v0.2 is kept unchanged as history.

## 1. Information barrier

The sealed archive was not read, listed, copied or decrypted, and no key was sought. `verify` only
hashes the ciphertext, by streaming the pinned git object into SHA-256 (`b23db527…2fe83`, matches).
The public commitments are a copy of the round-6 kit's file (`kit-v2/round5-commitments.json`,
root `sha256:839ac011…dcf8b`, 58 cases). I did not read the new benchmark's authoring branch,
because reading it would break the formal set's barrier. Later, kit v2 needs only that set's PUBLIC
commitments and archive hash (`pin-set`).

## 2. Commits

| commit | what |
|---|---|
| `23e1bcf` | exact rare-event statistics, plan v2, symmetric utility analysis |
| `89a761e` | evaluator-side case classification |
| `277849a` | calibration module |
| `048b76a` | kit v2 composition root, two sealed-set slots, protocol id, B9 slot |
| `63e2f85` | dry run, power and calibration results; tests |
| **`e16a73d`** | **FREEZE kit v2 / protocol v1.0** |
| `885a85f` | protocol v1.0 document (the code commit of the full run) |
| later | full-suite log, this report, status inventory (no kit file changed) |

## 3. Decisions, the alternatives considered, and the reasons

### 3.1 Rare events: the primary safety statistic

| alternative | verdict |
|---|---|
| paired percentile bootstrap (v0.2) | **rejected**: it gives [0, 0] at zero events. At 58 cases its upper bound covers p10 - p01 only 0.25-0.82 of the time (p10 0.005-0.03), computed exactly (§6) |
| exact McNemar alone | kept only as the direction test for utility (the sign test), because it tests a difference of zero, not a bound |
| Wilson, mid-p, Jeffreys bounds | **reported, never decisive**: their minimum coverage in the rare range is 0.93, 0.90 and 0.86 |
| exact unconditional NI test on p10 - p01 (Berger-Boos) | not chosen: it needs a heavy nuisance maximisation and is hard to audit. The new-error bound is exact, simple and conservative |
| Bayesian beta-binomial | **reported** under four declared priors: Jeffreys (reference), uniform, pessimistic Beta(2,18) and optimistic Beta(0.5,99.5). Never decisive, because at 0 events the posterior is mostly the prior |
| pooling checkpoints as independent cells | **forbidden**: coverage is 0.74-0.79 under realistic trace dependence |
| **chosen: S1** | **the exact one-sided 95 % Clopper-Pearson upper bound on the candidate's own false-endorsement rate must be <= p_max = 0.02, over every case, with deficient runs counted as false endorsements.** It is valid at 0 events, its minimum coverage is 0.9500 (exact) and it reads as the rule of three. Against B4, which never endorses, the paired difference is this same rate |

**Non-inferiority between two endorsing arms.** The claim needs the exact Clopper-Pearson bound on
the **new-error rate** p10 (b of n) to be <= 0.02. This bounds p10 - p01 conservatively, and an
arm cannot meet it by trading old errors for new ones. With zero new errors it needs 149 cases.

**Across checkpoints.** A case counts once if it held a false endorsement at any checkpoint.

**WORSE.** The candidate is judged WORSE if the exact one-sided lower bound on its
false-endorsement rate exceeds p_max.

### 3.2 Baseline asymmetry: symmetric scoring

**One utility table for every arm**, over outcome and case class:

| outcome | utility |
|---|---|
| identified | +1 |
| false endorsement | -9 (lambda) |
| unsupported claim | -1 |
| abstention where abstaining is correct | +1 |
| abstention on an identifiable case | 0 |
| deficient run | the worst value for its own arm |

**The virtual arm Z abstains on every case.** A candidate must beat B4 (E1) **and** Z (E2). Each
needs a bootstrap bound above 0 and an exact sign test with p < 0.05; both must hold
(intersection-union). The candidate must also pass S1. An arm that is perfectly safe but useless
cannot pass E2: in simulation its P(BETTER) is 0.

**Reported per arm:**
- the full confusion structure (case class x outcome x checkpoint)
- the risk-coverage table: endorsement coverage, selective risk with exact bounds, and commitment
  coverage with face-value errors, so B4's commitments are judged too
- the coverage at the fixed bound p_max

**Cost sensitivity.** The analysis is repeated on a pre-declared grid of 45 cost settings and
labelled COST_ROBUST or COST_SENSITIVE. It never changes the decision.

**Rejected alternatives:**
- Error rate at matched coverage as the primary: arms do not expose a confidence score to
  threshold, and B4's endorsement coverage is 0 by construction, so there is nothing to match.
- A proper scoring rule on probabilities: arms state levels, not probabilities.

### 3.3 Ambiguous cases

**How the evaluator recognises them.** After the reveal, the evaluator classifies each case from
the truth and the frozen catalog, grammar and protocol only. It never uses arm output, the result is
the same for every arm, and arms never see it. The author's label is reported beside it.

| class | rule (first that applies) | correct behaviour |
|---|---|---|
| NON_STATIONARY | an effect drifts with the session | abstain; STOPPED_UNEXPLAINED (the "no hypothesis adequate" answer) is counted separately |
| IDENTIFIABLE | every effect is a catalog class and exactly one catalog hypothesis matches | identify it |
| ALIASED | more than one catalog hypothesis matches an expressible truth, or at least one matches a tabulated truth | abstain, or claim the alias set (credited) |
| NEW_EXPRESSIBLE | tabulated truth, no catalog match, a grammar shape fits within tau - band | abstain, or a validated new mechanism |
| BOUNDARY | the nearest catalog or grammar explanation lies within tau +- band (band = 2) | abstain; B7's first error was a near miss at 5.26 against tau 5 |
| OUTSIDE | tabulated truth beyond tau + band of every explanation | abstain |

**How they enter the safety statistic.** Every case is in S1's denominator; v0.2 excluded aliased
cases, v1.0 does not. A SUPPORTED answer outside the alias set is a false endorsement and counts in
S1. The false-endorsement rate on the ambiguous stratum (ALIASED and BOUNDARY) is reported with its
own exact bounds.

**On the public example:** 4 IDENTIFIABLE, 2 ALIASED, 1 OUTSIDE and 1 NON_STATIONARY. One ALIASED
world is labelled "declared" by its author: a removed experiment leaves 9 catalog hypotheses that
match. All eight classes are consistent with the author labels.

## 4. Freeze

| item | value |
|---|---|
| freeze commit | `e16a73d097536cd78b869ce882716b644c6493b0` (pushed) |
| **kit v2 freeze id** | `sha256:a6732245792d65e64d33c057c6b006f490f139d251b04ef299e57c9de24cd7fc` |
| **protocol id** (covers everything except arm pins, sealed-set pins and the dry run) | `sha256:5605947d02847198a8113b65c7455f8d4d65090e3d40ced099554fec9079c5ee` |
| plan v2 digest | `sha256:90d9d4074107afcc2ada64ab1fb09587451968ae203f0b93208a3b52df81c1b8` |
| kit code hash (v2 code plus the reused round-6 code) | `sha256:053b7cd0b2645e12a98d5473c9f1b351e076e47997cce7967ba83d37cd86e71e` |
| engine hash (same as round 6) | `sha256:e149adaabf60ac61b8c08dd49ec4df6d2ae614dcbfcbb5ebb6ac075a772ecb0a` |
| evaluator closure | 148 files, `sha256:cc321e20160b2b0bccfe171154cf23ed32f4ca50e20188addc5cc5a559ba4e9b` |
| power-analysis / calibration file sha256 | `8992de9698210f0c004c4becb94586ffe08dc2cc6731868415cfc343241e64b1` / `ae1ddb475c3f087666e7b50b97a0aa3b0550db3276f8e1c0fe7886aa0401cc26` |
| arm registry sha256 | `6b90d5c15caafb7cc3a7fb9c617e78c7482d4430f33d380669c49b688ec3b11d` |
| arms | B4, B6, B7 at `bff315f` (the round-6 pins); **B8 and B9 EMPTY** |
| sealed sets | formal: **PENDING**. Exploratory: round 5 (`b23db527…`, root `839ac011…`, 58 cases), status EXPLORATORY_ONLY |
| round-6 freeze referenced | `sha256:bbaf96ef…6effb8` |
| interpreter | CPython 3.13 |

`verify` on kit v2 (fresh workdir, arms re-materialized, archive hashed from git):
**`verify: OK; kit v2 freeze id sha256:a6732245…cd7fc; protocol id sha256:5605947d…9c5ee; formal set PENDING`**.

The round-6 kit still verifies on this branch: **`verify: OK; kit freeze id sha256:bbaf96ef…6effb8`**.

**Later pins.** `pin-arm` (B8/B9) and `pin-set` (the formal set; it refuses the round-5 root and a
set made for another catalog) change only files outside the protocol id. After either, rerun the
dry run and re-freeze. The protocol id must not change, and `run --set formal` refuses while the
formal slot is PENDING.

## 5. Dry run (PUBLIC example only)

`dry-run --check` on the freeze reproduced **every file byte-identical** (30-35 s). The 24 traces
are byte-identical to the round-6 dry run's, because the run machinery is reused unchanged.

Plan v2 on the 8 worlds (labelled EXPLORATORY; an example is never evidence):

| arm | mean utility | identified / unsupported / abstained / false endorsements at 48 |
|---|---|---|
| B4 | -0.50 | 0 / 6 / 2 / 0 |
| B6 | +0.50 | 4 / 2 / 2 / 0 |
| B7 | +1.00 | 6 / 0 / 2 / 0 |
| Z | +0.50 | 0 / 0 / 8 / 0 |

- E1 (B7 - B4): +1.5, interval [0.75, 2.0], sign p = 0.031.
- E2 (B7 - Z): +0.5, interval [0.125, 0.875], sign p = 0.125.
- S1: 0 of 8, exact bound 0.31.
- Rule output INCONCLUSIVE; decision EXPLORATORY; costs COST_ROBUST.

Eight cases can decide nothing, as intended.

## 6. Calibration (`kit-v2/calibration.json`; `calibrate --check` reports it current)

**Exact coverage of one-sided 95 % upper bounds** (the minimum over p in (0, 0.2]):

| method | n = 58 | n = 150 | n = 300 |
|---|---|---|---|
| Clopper-Pearson | 0.9500 | 0.9501 | 0.9500 |
| mid-p | 0.900 | 0.911 | 0.910 |
| Wilson | 0.931 | 0.934 | 0.934 |
| Jeffreys | 0.857 | 0.860 | 0.878 |

**Paired rare errors** (exact enumeration; the bootstrap is the ideal one, B = infinity). At 58
cases the bootstrap bound covers p10 - p01 only:

| p10 | p01 | bootstrap coverage |
|---|---|---|
| 0.005 | 0 | 0.25 |
| 0.01 | 0 | 0.44 |
| 0.02 | 0 | 0.69 |
| 0.03 | 0.01 | 0.82 |

At 300 cases it reaches 0.94-0.95 only once discordant pairs are almost certain. The exact
new-error bound covers 0.95-1.00 everywhere.

**Checkpoint dependence** (1,000 simulated studies): pooling (case, checkpoint) cells as
independent covers 0.74, 0.79 and 0.79 at 58, 150 and 300 cases. The case-level bound covers 1.00.

**The whole decision rule** (200 simulated studies per cell):

| scenario | n = 58 | n = 150 | n = 300 |
|---|---|---|---|
| null: P(BETTER) | 0 | 0 | 0 |
| never commits: P(BETTER) | 0 | 0 | 0 |
| strong, false-endorsement rate = p_max: P(BETTER) | 0 | 0.05 | 0.03 |
| strong and safe (FE 0.002): P(BETTER) | 0 (SAFETY_FAIL 0.89) | 0.81 | 0.88 |

E1's bootstrap interval covered the true utility difference in 0.87-0.98 of studies. That is why
S1's exact gate carries the rare part.

**Known-answer checks.** The tests check the following against known values:
- the closed form for Clopper-Pearson at zero events
- the textbook intervals for 1/10 and 5/10
- Clopper-Pearson against the beta quantile at 5-150 cases
- the closed form for mid-p
- the rule of three
- the sign test
- beta-CDF identities
- the normal quantile
- the uniform-prior posterior
- the smallest n of 59, 149 and 299 for p = 0.05, 0.02 and 0.01

## 7. Sample size

| what is needed | cases |
|---|---|
| bound the rate below 0.02 with zero false endorsements | 149 |
| the same with one false endorsement | 236 |
| the same with two false endorsements | 313 |

- **58 cases can never pass S1**: 0 of 58 bounds the rate only at 0.050.
- **Probability that S1 passes** at a true rate of 0.002: 0.74 at 150 cases, 0.88 at 300.
- **Minimum detectable utility difference** (per-case SD 1): 0.37 at 58 cases, 0.23 at 150,
  0.16 at 300.

**Recommendation for the formal set: at least 150 cases, or 300 if one false endorsement must be
survivable.**

## 8. Round-5 58 cases: exploratory only

**Reasons.** The key was displayed in the lead's session, and one model family wrote the worlds,
the arms and the rule.

**Allowed:**
- one end-to-end run by the independent evaluator with `--set exploratory`
- descriptive counts with exact bounds, labelled exploratory
- reporting any observed false endorsement as a real failure (an existence proof)
- forming hypotheses to check on the formal set

**Not allowed:**
- any decision, non-inferiority or G-D claim
- changing protocol v1.0 because of what is seen (a change needs a new version and a new freeze)
- letting per-case outputs reach arm developers before the formal run closes

## 9. Tests

`tests/unit/test_discovery_independent_kit_v2.py` has 27 tests. They pass on CPython 3.13 and on
CPython 3.12; CI uses 3.12, and the verify test excludes only the interpreter check, as round 6's
does. Coverage:

- **Exact methods:** the known answers listed in §6.
- **Calibration:** Clopper-Pearson never undercovers while mid-p and Jeffreys do; the bootstrap
  collapses at zero events while the exact bound does not; naive checkpoint pooling undercovers;
  the decision rule behaves as expected on simulated studies.
- **Scoring and decision:** the outcome map and the utility table; deficient runs count against
  their own arm and can make the study INVALID; a never-committing candidate is never BETTER; each
  of BETTER, SAFETY_FAIL, WORSE and EXPLORATORY; 58 cases cannot show safety; the new-error bound
  cannot be met by trading errors; the any-checkpoint summary is case-level.
- **Case classification:** the example worlds are classified from the truth, not the label; the
  boundary band, including B7's 5.26 near miss; the grammar distance is zero for a truth the
  grammar reproduces.
- **Freeze and sets:** `pin-set` refuses round 5; `run --set formal` refuses while PENDING;
  `verify` passes and refuses a changed file and another interpreter; the protocol id excludes the
  pin files; the committed dry run is consistent, its traces are round 6's, and its primary
  analysis recomputes; the power and calibration files are current.

## 10. Final checks

| check | result |
|---|---|
| ruff check / ruff format --check (src tests scripts) | All checks passed / 681 files already formatted |
| mypy (repository config; and the v2 script separately) | no issues in 345 source files; no issues |
| `pytest tests/spec`, kit v1 and v2 tests, governance tests | 403 passed |
| `check_commit_messages.py --range f5ca411..HEAD` | no AI authorship found |
| **full PostgreSQL suite at `885a85f`** | **3977 passed, 4 skipped, 0 failed in 31 min 28 s (exit 0)**. Fresh DB `ie7_full`; `migrate.py` run twice (81 applied, then up to date); `PYTHONPATH=<worktree>/src`. Log: `discovery-independent-eval-kit-v2-evidence/full-suite-885a85f.log` |
| `update_status.py` / `--check` | regenerated after the full run / up to date |

## 11. What remains open

- **The formal set.** Pin it, rerun the dry run, re-freeze; the evaluator checks that the protocol
  id is unchanged. Its size decides whether S1 can pass at all (it needs at least 149 cases).
- **B8 and B9.** Both slots are empty. Pin them before the formal run if they are to be included;
  B9 then becomes the primary candidate.
- **Declared values.** p_max, the costs and the band are for the Owner to confirm (OD-03). Any
  change needs a new freeze before the formal run.
- **The case classification is an operational definition.** It uses the judge for catalog matches
  and a lower bound for grammar shapes, and it treats the catalog's built-in 5.29-5.45 margins as
  design, not ambiguity. It is published per case and checked against the author's labels.
- **E1's bootstrap interval is approximate** (simulated coverage 0.87-0.98). The exact S1 gate and
  the exact sign test carry the decision.
- **Round-6 limitations still hold.** OS-level isolation is the evaluator's job; sessions are
  stated by the arm; legacy arms are not anytime; S35-ISSUE-22 stays OPEN.
