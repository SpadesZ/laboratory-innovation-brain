# Design freeze F7 (Discovery safety v1.6)

This commit freezes the v1.6 design for the single clean held-out evaluation: the evaluator rule
`EVALUATOR_RULE_V16`, arm B9 (`SAFETY_V16`), the plan (`PLAN`), the v1.6 package
(`src/lab_brain/discovery_safety/v16/`), `scripts/discovery_safety_v16_eval.py` and
`scripts/discovery_safety_v16_analysis.py`. Pre-registration: `9557b0c`
(`docs/reports/discovery-safety-v1.6-preregistration.md`). The held-out base seeds are derived
from THIS commit's full id after it is pushed (`PLAN.held_out_seeds`, domain
`lab-brain/discovery-safety-v1.6/held-out-seeds@1`, attempt 0). No seed existed before this commit.
