# ADR-0019: Activate SAI 3.5 (`3.5.0-master-candidate.10`) as the architectural basis

Status: Accepted
Date: 2026-12-16
Affected Requirements: S35 statements become named obligations of the active architecture (239 statements; complete 3, partial 45, proposed 184, blocked 5, untested 2); no SAI 3.3 requirement and no SAI 3.4 obligation changes
Human Approval Required: Yes — given by the Owner on 2026-12-16 (version and full SHA in the Owner's own words)
Spec revision: `3.5.0-master-candidate.10` at `61708bc685c0eb070e7618264d687b6dabe31001`

Records the decision that [ADR-0017](ADR-0017-sai35-master-specification-scope.md) left as Proposed
(activation-proposal.md §3 step 3 allows a successor ADR). ADR-0016 and ADR-0017 are bound files of
the approval and stay byte-identical (S35-GOV-015); this ADR supersedes ADR-0016 and accepts the
scope of ADR-0017 without editing either.

## Decision

- SAI 3.5 is the primary architectural specification, in the **architectural-basis** form
  (OD-16 recommended default). The executable profile stays SAI 3.3; SAI 3.4 stays a frozen
  inherited profile and still wins where SAI 3.5 is silent.
- The approved content is the commit `61708bc685c0eb070e7618264d687b6dabe31001` and the files bound
  by `activation_binding.normative_references`, recorded with their SHA-256 in
  `docs/spec/sai35/activation.yaml`. Bound files are not edited; their candidate-stage wording is
  the state at proposal.
- The Owner acknowledged the four relaxations S35-SEC-011 and S35-SEC-014 (`bounded_by_directive`)
  and S35-SEC-018 and S35-SEC-029 (`reconciled`), and confirmed two OD-45 values: a second
  authoriser key must be at least 30 days old, and the response target for an Owner-key enrolment
  notice is 12 hours.
- LIB-C10-REVIEW M-1 (second-authoriser age rule covers only keys enrolled by the Owner key) must be
  fixed before L4 authority-lifecycle implementation starts. The fix needs a new specification
  version, because the bound content cannot change in place.
- Every other Owner decision and specification issue that was OPEN at approval stays OPEN with its
  recorded default (S35-GOV-016).

## Consequences

- `docs/spec/ACTIVE_SPEC.yaml` points to SAI 3.5 and to the activation registry, and keeps the SAI
  3.3 executable fields, `full_runtime_activation: DEFERRED` and `ready_for_real_research: false`.
- `docs/spec/sai35/check_activation.py` replaces, in CI, the two checks that assert the candidate
  is not active: it runs the unmodified candidate checker and the unmodified OD-10 A' wrapper with
  the SAI 3.4 checker inside a worktree of the approved commit, and checks that HEAD changes only
  the activation paths.
- Activation is not implementation acceptance. It does not integrate the G0 or discovery line
  (OD-09), pass any gate, evaluate any G-D level, merge into main, deploy, or authorise money,
  licenses, physical experiments or publication. A3, A9, A12 and D-01–D-08 stay open.

## Rollback

Restore `docs/spec/ACTIVE_SPEC.yaml` to its SAI 3.4 values in a new commit and set the activation
registry status to WITHDRAWN. Keep every record; no history rewrite or force-push.
