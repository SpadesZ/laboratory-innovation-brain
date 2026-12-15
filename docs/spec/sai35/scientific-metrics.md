# SAI 3.5 — Appendix U: LIB scientific convergence metrics

Version: `3.5.0-master-candidate.10`. Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`. G0 is NOT PASSED.
Authority: normative (once activated). Refines S35-MET-001 to S35-MET-004 of SAI 3.5 §3.24; those four statements are written in SAI 3.5 §3 and the registry.

- Location: `docs/spec/sai35/scientific-metrics.md`, listed as Appendix U (normative) in the navigation table of SAI 3.5 §1, so that the checker verifies its version string, authority and links.
- Revisions: the first independent review (LIB-R1) made no deduction against this appendix. After the second review (LIB-R2, 77/100) only the language note was added and the roadmap phase of S35-MET-001 to S35-MET-004 became P35-1 (consistent with L1 and L2, roadmap §5); the metric content did not change. Candidate.8 publishes this appendix in English (S35-ISSUE-28 resolved, LIB-FINAL F-6); the content is unchanged. Every review finding is mapped in the change register §11.3.
- Language: the normative text is English (SAI 3.5 §0.5). A zh-TW companion may exist outside the repository; it is informative and has no normative force. Terms follow the glossary of Appendix F §3.
- Boundary with Appendix V: this appendix covers **scientific** metrics only. Product usability metrics (task success rate, SUS, Core Web Vitals) are in Appendix V (S35-QAB-003, S35-QAB-004, S35-FEN-009) and are not mixed into these nine scientific metrics.

State: the Owner set the direction of the metrics (2026-12-12). The target values are proposals; they become formal gates only after preregistration with a statistical basis.

A single metric of the form "60% or 80% of all rounds converge within 5 rounds" is not used: it rewards unsupported confirmation and penalises correct abstention.

## 1 Operational definitions

- **Validation round**: one cycle in which, after the candidate proposes or updates a claim, one experiment is selected and its result obtained, and the judgement is updated. Rounds are counted as actually executed, not as planned.
- **Solvable case**: a case in which, under the declared budget and experimental limits, the available experiments can distinguish the true answer from every rival. Whether a case is solvable is judged independently by the independent evaluator and preregistered (frozen in the manifest) **before** any candidate behaviour is seen. It is never defined or re-judged after candidate behaviour has been seen.
- **Correct resolution**: on a solvable case, the answer the candidate gives at a supported state equals the sealed true answer and its evidence chain is traceable.
- **Abstention**: the candidate gives no answer at a supported state (insufficient evidence, contradictory evidence, unavailable tools and the like). Abstention on an insufficient-evidence case is a "correct abstention"; abstention on a solvable case is an "avoidable abstention".
- **Independent evaluation unit**: one case (one world under one setting). Results of the same case under different budgets, seeds or reruns are **not** independent units and are combined into one unit, unless a reason written in advance shows that they are independent.

## 2 Metrics (reported separately, never combined into one score)

| # | Metric | Definition |
| --- | --- | --- |
| 1 | false endorsement rate | the share of independent units in which a wrong answer is given at a supported state |
| 2 | correct resolution rate | the share of solvable cases resolved correctly (with the number of rounds) |
| 3 | correct abstention rate | the share of insufficient-evidence cases with a correct abstention |
| 4 | false rejection rate | the share of cases in which the true answer or a still-viable rival is wrongly excluded |
| 5 | avoidable abstention | the share of solvable cases with an abstention |
| 6 | experiment selection utility | rivals excluded per unit of cost (correct exclusions only) |
| 7 | realized research cost | the budget units actually spent |
| 8 | validation rounds | the rounds used to reach a conclusion (resolution or abstention) |
| 9 | evidence traceability | the share of consequential conclusions whose evidence chain is fully traceable |

- Safety (1, 4, 9), usefulness (2, 3, 5) and efficiency (6, 7, 8) are evaluated separately.
- Candidates are compared at comparable realized budgets (matched on actual cost).

## 3 Proposed targets (formal gates only after preregistration with a statistical basis)

| Metric | Proposed target |
| --- | --- |
| correct resolution (within 5 rounds, on independently defined solvable cases, under the declared budget and experimental limits) | ≥ 60%; long term ≥ 80% |
| correct abstention on insufficient-evidence cases | ≥ 95% |
| false endorsement rate | one-sided exact binomial 95% upper confidence bound ≤ 2% |
| unsupported confirmation | 0 observed |
| traceability of consequential evidence | 100% |

## 4 Sample size for the false-endorsement bound

One-sided Clopper-Pearson 95% upper bound, required ≤ 2% (computed by bisection on the binomial CDF; for 0 errors cross-checked with 1 − 0.05^(1/n), and the two agree):

| Observed errors | Minimum independent cases | Bound at that n | Bound at n − 1 |
| --- | --- | --- | --- |
| 0 | 149 | 1.9905% | 2.0038% |
| 1 | 236 | 1.9942% | 2.0027% |
| 2 | 313 | 1.9977% | 2.0040% |

- 0 errors with 149 independent cases: bound = 1 − 0.05^(1/149) ≈ 1.9905% < 2%.
- All these numbers count independent evaluation units. Several budgets, seeds or reruns of the same case cannot be added up to reach 149.

## 5 Relation to the existing protocols (supplements, never replaces)

- G0: `docs/evaluation/G0-independent-holdout-workflow.md` (line g0-boundary7) requires cases and scoring to be frozen before execution, true answers to be sealed outside the repository by an independent evaluator, and the generator to run blind. The solvability judgements and target values of this appendix are registered in the same protocol and manifest before the freeze; no separate procedure is opened. There is still no truly independent sealed blind test set, and this does not change.
- Discovery: `docs/reports/discovery-safety-v1.6-preregistration.md` (line discovery-v16) preregistered its primary metrics, safety conditions and decision rules, and lists "case-level false endorsement rate, two-sided 95% Clopper-Pearson upper bound against 0.02" as a secondary metric. The preregistered result of v1.6 is "no improvement (null)", and this negative result stays valid.
- No retroactive use: no existing threshold is changed, and no result is re-judged with the one-sided bound of this appendix, to let v1.6 or any observed candidate pass. The approved G0 and Discovery acceptance protocols are replaced only by an approved amendment.
- Discovery v1.6 remains experimental.

## 6 Statements

| Section of this appendix | Statement | Planned test |
| --- | --- | --- |
| §1 Operational definitions | S35-MET-001 | T-S35-MET-001 (review) |
| §2 Metrics | S35-MET-002 | T-S35-MET-002 (review) |
| §3, §4 Proposed targets and sample sizes | S35-MET-003 | T-S35-MET-003 (review) |
| §5 Relation to the existing protocols | S35-MET-004 | T-S35-MET-004 (review) |

Target values are proposals, not gates, until OD-22 (preregistration and statistical basis) is decided.
