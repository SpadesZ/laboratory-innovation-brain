"""Discovery safety v1.6: the evaluator's credible-set rival rule (`EvaluatorRuleV16`), arm B9
(experiment choice by expected resolution of the credible rival set under that rule), and the
evaluator-side coverage, abstention and refutation reports.

Rule: `lab_brain.discovery_safety.v16.rule` (`RescorerV16`, `verdict_v16`). B9's entry point:
`lab_brain.discovery_safety.v16.gate.safe_investigate_v16` (same interface as
`safe_investigate_v15`); `v16.evaluation.run_arm("B9", ...)` builds it as the evaluation does.
"""
