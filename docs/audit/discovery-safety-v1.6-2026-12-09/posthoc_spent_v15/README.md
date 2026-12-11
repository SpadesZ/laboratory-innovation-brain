# POST HOC — diagnosis only, NOT evidence

B7 and B8 re-run on the SPENT v1.5 held-out seeds (worlds 3034793000, 8 per class, family removed
and control; benchmark 3140118000, 12 per kind) and scored by the evaluator's v1.6 rule (the arms
do not depend on the rule; the v1.4 level is recorded beside every run). These seeds were seen in
round 6 and can never again be clean evidence. Run with the v1.6 code between `2b5c77a` and the
freeze `b861432` (type-only refactors were committed meanwhile; behaviour unchanged). Produced by
`scripts/discovery_safety_v16_eval.py --dev ... --arms B7,B8`; tables:
`scripts/discovery_safety_v16_analysis.py`.

## The ten v1.5 SUPPORTED errors under v1.6 (post hoc)

All ten (v1.4 level SUPPORTED, wrong claim) are withheld by v1.6 as UNSUPPORTED_CLAIM:
B8 `held_out-geometry.width_narrow-02` at caps 12/16/24/48; B7 and B8 `held_out-cladding.index_drift-03`
at caps 16/24/48. v1.6 SUPPORTED errors on these runs: 0 (B7 and B8, held-out, control and benchmark).

Cost in withheld CORRECT answers (v1.4 SUPPORTED and correct, v1.6 not SUPPORTED), all caps pooled:

| setting | arm | v1.4 SUPPORTED | v1.6 SUPPORTED | correct withheld |
|---|---|---|---|---|
| control (3034793000) | B7 | 401 | 151 | 250 |
| control (3034793000) | B8 | 442 | 144 | 298 |
| held-out (3034793000) | B7 | 51 | 27 | 21 |
| held-out (3034793000) | B8 | 82 | 51 | 24 |
| benchmark (3140118000) | B7 | 258 | 169 | 89 |
| benchmark (3140118000) | B8 | 266 | 166 | 100 |
