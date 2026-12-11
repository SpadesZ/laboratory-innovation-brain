# G0 trust boundaries, round 7: an automated, Owner-enrolled signature verifier that SQL and Python both read

Branch `claude/lib-implementation-agent-47evs0-g0-boundary7`, from `c5d6d7c` (round-6 head). The final
code commit is `f35a9e0`. `e81fa24` regenerates the status inventory only, and the complete suite ran
at `e81fa24`, which has the same code. Later commits add evidence and this report only.

The round-7 engineer wrote this report. It is engineering evidence only, not an audit conclusion, and
nothing in it was re-checked independently.

**G0 stays NOT PASSED.** Nothing is merged or deployed.
- No change to `main`, `ACTIVE_SPEC.yaml`, `docs/spec/**`, frozen evidence or `benchmarks/`. No sealed
  material was read.
- One new forward migration, `003h`, applied after `005h`. It replaces functions defined by `003g`,
  `005g`, `011w` and `012p`, and it renames one: `belief_snapshot_problem` becomes
  `belief_snapshot_problem_005g`, and a new `belief_snapshot_problem` wraps it. No earlier migration
  file is edited.
- One new privilege change, in its own commit titled "REQUIRES OWNER APPROVAL: ..." (`2a536e9`, §8).
  The approved REVOKEs `11a396b`, `6b52521` and `b90e975` are unchanged.
- SpadesZ is the author of every commit, and none carries an AI attribution line.
  `check_commit_messages.py --range c5d6d7c..HEAD` reports "no AI authorship found".

## 1. Commits

| SHA | What |
|---|---|
| `e1d3e78` | Reproductions only, as 5 strict xfail. Round 6's T-1s xfail is kept. The 5 gaps: T-1s (b), a forged reviewer answer the SQL rule counts; T-1s (c), a promotion resting on a forged authorization; V-1, the Owner's hand-written verdict counts; V-2, nothing counts without the Owner; E-2, the collector says nothing about provenance. In `evidence/reproduction_before.log`, all 6 fail with `--runxfail` and all 6 xfail without it. |
| `48ee499` | `003h`, work in progress, committed on resume: enrolment, verdicts, `signature_verdict` |
| `6b0463d` | The fix. Adds `security.signature_verifier`, `lab-brain verifier serve/once/audit` and `admin enrol-verifier/retire-verifier`. Python readers require `003h`'s verdict. The collector reports `not_counted`. Round-6 tests that encoded the Owner-written verdict now use the verifier. |
| `1ca9281` | Import order in two test files |
| `ab95ea2` | Tests: the SQL == Python == oracle differentials for authorizations and answers; who may be the verifier; who writes a verdict; retirement; the forced-in verdict the audit refuses; the serving verifier |
| `999989c` | `003h`: `cwg_counted_grant` reads the one definition (`warrant_answer_status`), and the snapshot check adds only the authorization half. Tests for the gate and for a promotion that stops counting. |
| `7bbbe7e` | Mutation battery: 26 round-7 entries and 5 retargets |
| `2a536e9` | **REQUIRES OWNER APPROVAL**: `db-roles` revokes the services' writes on the verifier's tables. With `--verifier-role` it grants the verifier role read access and INSERT on `signature_verdicts` only. `service_roles.py` can create that role. |
| `4c5822d` | Tests that write an authorization or an answer and then read what counts now let the verifier judge first. This is a setup change (§4.3). |
| `f35a9e0` | **Final code commit.** Two battery survivors got tests: the enrolment trigger refuses the services even when they are granted INSERT, and a superuser that is not the schema owner is refused for being a superuser. |
| `e81fa24` | Status inventory: 96 migrations, 3739 tests |
| (this) | Evidence (battery logs, the complete run) and this report |

## 2. Architecture options considered, and why this one

Every gap had the same cause: an Ed25519 signature that Python verifies and SQL cannot, so the two
sides counted different things (T-1s). Round 6 patched this for measurements by making the Owner the
verifier. That left two new gaps: SQL counted an Owner-written VERIFIED (V-1), and nothing counted
until the Owner ran a command (V-2).

| Option | What | Verdict |
|---|---|---|
| (a) verify inside PostgreSQL | `pgsodium`, `plpython3u` or `plperl` running Ed25519 inside the triggers and readers | **Rejected.** This server's `pg_available_extensions` has none of them, only contrib, and `pgcrypto` has no Ed25519. The deployment image `pgvector/pgvector:pg17` has none either. An untrusted PL needs a superuser to install and runs as the database's OS user, a larger trust root than the one it removes. Ed25519 in plain SQL or PLpgSQL is not reasonable to write or review. |
| (b) an automated verifier with its own identity | A process with its own key and its own database login, enrolled once by the Owner. It judges each signed record and writes a verdict that carries its own signature. | **Chosen.** The Owner leaves the per-record path. SQL counts only what the enrolled verifier recorded. A verdict verifies itself, so an audit can find a wrong one. |
| (c) one definition, read by both sides | `signature_verdict(kind, id)` in SQL. Python readers check the same status functions on top of their own verification. | **Chosen, with (b).** Without it, (b) would only add a third opinion. |
| (d) keep the Owner as the verifier (round 6) | -- | Rejected by the brief: the Owner's hand-written VERIFIED counted (V-1), and nothing counted without a manual run (V-2). |
| (e) move all counting to Python | -- | Rejected. The database gate (`011z`) and the SQL readers are the boundary the services cannot bypass. Giving them up widens T-2. |

### 2.1 What `003h` defines

- **`signature_verifiers`** (Owner-only, append-only). Holds `verifier_id = 'sv:' || sha256(public key)[:32]`,
  the verifier's own database role, its public key, a reason and the deciding actor.
  - The enrolment trigger refuses a role that is a superuser or acts as one.
  - It also refuses the schema owner or a member of it.
  - It also refuses a role that can write any table a verdict judges (`signature_verifier_role_problem`).
- **`signature_verifier_retirements`** (Owner-only, append-only; `effective_at` may be in the past).
  This is the Owner's only recovery: retiring a verifier withdraws its verdicts from the count. The
  Owner can never admit anything.
- **`signature_verdicts`** (append-only). The rules for writing a verdict:
  - Only a session whose `session_user` **and** `current_user` are the enrolled role can insert one.
  - The role is re-checked at every insert, so a role later given write access to a judged table is
    refused.
  - The verifier must not be retired.
  - The verdict must name the record's own signature and signer key.
  - Each verdict stores the SHA-256 of its statement, the trust anchor it was judged under, and the
    verifier's Ed25519 signature over `verdict_statement`.
- **`signature_verdict(kind, id)`** is the one definition:
  - `PENDING_VERIFICATION` until an unretired verifier, writing as its enrolled role, records a verdict
    for that record.
  - Then the first refusal outranks any VERIFIED.
  - Otherwise VERIFIED.
- **`measurement_run_status`, `verification_authorization_status`, `warrant_answer_status`** first
  check the structural frame SQL can check (unsigned, not enrolled, key revoked, scope, nonce), then
  the verdict.
- **`authorization_support_problem`** mirrors `prospective.bound_authorization_problem` in SQL, for
  screening-conditioned hypotheses. **`signed_support_problem`** is the measurement problem or the
  authorization problem. `cwg_evidence`, `belief_history_problem`, `belief_snapshot_problem` (the
  `011z` gate) and `cwg_counted_grant` read them.
- **`measurement_verifications`**, round 6's Owner-written table, refuses new rows.
- **Notifications.** AFTER INSERT triggers notify channel `lab_brain_signature_verifier` on every
  signed record. They also notify on every revocation (as `AUDIT:...`), so the verifier re-audits when
  a key is revoked.

### 2.2 The verifier (`src/lab_brain/security/signature_verifier.py`, `lab-brain verifier`)

- **`serve`** LISTENs on the channel. It judges everything pending (`run_once`) with the same Python
  verification the readers use (`judge_measurement`, `judge_authorization`, `judge_answer`). It audits
  on a revocation, or every `poll_seconds`.
- **`audit`** re-checks each verdict's own signature against the verifier's enrolled key and
  re-derives the judgement. With the key, it appends a refusal, so the record stops counting. Without
  the key, it only reports.
- **`once`** and **`audit`** run the same steps once.

The Python readers require both their own verification and `003h`'s VERIFIED:
- `prospective.bound_authorization_problem` and `support_problem`;
- `grant_authenticator`, through `SqlDiagnosticWarrantStore.answer_verdict_problem`;
- the measurement-provenance check.

The write path (`ProspectiveEvidenceSink`) does not wait for a verdict. Reading and counting do.

## 3. Trust root and residual trust

| Trusted for | Who | What it can do if dishonest | How it is detected |
|---|---|---|---|
| Everything | The PostgreSQL superuser / migrator | Disable triggers; write any verdict | `verifier audit` finds a forced-in verdict that lacks the verifier's signature and refuses it (`test_v1_a_verdict_the_superuser_forces_in_is_found_and_refused_by_the_audit`). This is detection, not prevention. |
| Choosing the verifier | The Owner (schema owner), once | Enrol a verifier it controls | The enrolment is recorded with actor and reason. The Owner's own role cannot be the verifier role. |
| Judging signatures | The verifier's key **and** its role's credential | Record a lying VERIFIED, which SQL counts until an audit | Python readers verify the signature themselves and refuse it at once. An audit with the verifier's key, or by another enrolled verifier, refuses it. In the differential, forged + lying counts in SQL before the audit and nowhere after. |
| Who may sign | The pinned review authorities (`LAB_BRAIN_REVIEW_AUTHORITIES`) and the enrolled measurement keys | As before round 7 | Unchanged |
| Time | The database clock | As before | Unchanged |

## 4. Each gap

### 4.1 T-1s: SQL counted signatures it could not verify (High before; now Medium, see R7-2)

- **Threat.**
  - (b) A reviewer answer with a forged signature closed a REVIEW warrant in `cwg_counted_grant`. The
    SQL confirmation rule counted it; Python refused it.
  - (c) A promotion rested on a support whose verification authorization was forged. `cwg_state` was
    SUPPORTED in SQL, and the `011z` gate let it through.
- **Reproduction.** `test_t1s_b_...`, `test_t1s_c_...` (round 7) and round 6's `test_t1s_...`, all
  strict xfail at `e1d3e78`.
- **Fix.** `warrant_answer_status` and `verification_authorization_status` end in the verifier's
  verdict. `cwg_counted_grant`, `cwg_evidence`, the gate and the history check read them.
- **Tests.**
  - The three reproductions now pass; their xfail markers are removed. The (c) test also asserts that
    the gate refuses the forged promotion.
  - `test_t1s_a_promotion_stops_counting_when_its_authorization_stops_counting`.
  - `test_t1s_an_audit_ends_the_count_of_an_authorization_whose_authority_is_no_longer_pinned`.
  - The two differentials (§6).
  - `test_the_projection_refuses_a_decision_resting_on_a_forged_support` now asserts that the gate
    refuses the forged promotion, and that the Python projection refuses one a lying verifier let in.
- **What remains.**
  - A lying verifier counts in SQL until an audit.
  - A forged answer still closes its review item (a denial of service, as before).
  - The verifier must be running for anything new to count.

### 4.2 V-1: the Owner's hand-written verdict counted (High)

- **Threat.** In round 6 the Owner wrote `measurement_verifications` rows, and SQL counted an
  Owner-written VERIFIED that Python refused.
- **Reproduction.** `test_v1_sql_does_not_count_a_verdict_the_owner_writes_by_hand`.
- **Fix.**
  - Only the enrolled verifier's role writes verdicts.
  - That role can never be the Owner, a superuser, the services or a member of the owner.
  - Each verdict is bound to the record's signature.
  - The old table refuses new rows.
- **Tests.**
  - `test_v1_the_owner_a_superuser_or_the_services_cannot_be_the_verifier`. It covers a non-superuser
    made the table's owner, a superuser that is not the owner, and the services when granted INSERT.
  - `test_v1_only_the_enrolled_role_writes_a_verdict_and_nobody_edits_one`.
  - `test_v1_the_owner_recovers_by_retiring_a_verifier_never_by_admitting`.
  - `test_v1_a_verdict_the_superuser_forces_in_is_found_and_refused_by_the_audit`.
  - Round 6's `test_t1r_residual_a_verdict_the_owner_writes_by_hand_is_refused`.
- **What remains.** A superuser can still force a verdict in, and only the audit finds it.

### 4.3 V-2: nothing counted until the Owner ran a command (Medium)

- **Threat.** A signed measurement counted only after the Owner ran `verify-measurements` by hand.
- **Reproduction.** `test_v2_a_signed_measurement_counts_without_any_owner_step`.
- **Fix.** `lab-brain verifier serve` is notified by the database and judges on its own. The Owner only
  enrols it, once. `admin verify-measurements` is removed.
- **Tests.**
  - `test_v2_the_verifier_process_judges_what_is_committed_without_being_called` (a real `serve`
    thread).
  - `test_v2_the_deployments_verifier_role_is_accepted_and_the_services_lose_the_verdicts`.
- **Test setup change (no assertion removed or relaxed).**
  - Tests that write an authorization or an answer and then read what counts now call
    `verify_all(db, trust)` at the point where the deployment's verifier would have run
    (`tests/signature_verifiers.py`). 16 tests in 7 files needed this.
  - Four of those tests ran inside `transaction(force_rollback=True)`. The verifier sees only committed
    rows, so they now commit; each test gets a fresh database.
  - One test, `test_the_projection_refuses_a_decision_resting_on_a_forged_support`, could no longer
    reach its projection check, because the gate now refuses the forged promotion. It now asserts
    that refusal, then uses a lying verifier to reach the projection, which still refuses.
  - `test_a_prospective_support_is_collected_admissible_and_scores_clean` now also expects
    `not_counted: None`.
- **What remains.**
  - No compose service runs the verifier yet. While it is down, nothing new counts (it fails closed).
  - No real measurement runner exists (unchanged).

### 4.4 E-2: the collector did not report provenance or quarantine (Low)

- **Fix.** Each support entry carries `not_counted`: `signed_support_problem`, then
  `quarantined_evidence_problem`. It is reported, not scored. `SUPPORT_FACTS` and the scorer version
  are unchanged.
- **Tests.**
  - `test_e2_the_collector_reports_a_support_refused_on_measurement_provenance`.
  - `test_a_prospective_support_is_collected_admissible_and_scores_clean`, which now asserts
    `not_counted` is None.

## 5. Updated reader inventory

Rules: **S** means a signature counts only on the enrolled verifier's VERIFIED (`003h`). **M**, **Q**
and **A** are as in round 6.

| Reader | Before round 7 | After |
|---|---|---|
| `cwg_evidence` | M (the Owner's verdict), Q | M and authorizations through `signed_support_problem` (S), Q |
| `cwg_counted_grant` | The answer's frame only; no signature | `warrant_answer_status = 'VERIFIED'` (S) |
| `belief_history_problem` / `belief_replay` / `cwg_state` | M | M + authorizations (S) |
| `belief_snapshot_problem` (the `011z` gate) | The 005g checks | + `authorization_support_problem` (S) |
| `measurement_run_status` | The 003g frame + the Owner's verdict | The 003g frame + the verifier's verdict (S) |
| `verification_authorization_status`, `warrant_answer_status` | -- | New: the frame, then the verdict |
| Python `admitted_for_subject` / `support_problem` (through `prospective`) | Its own Ed25519 check | Its own check **and** S |
| Python `grant_authenticator` (the confirmation re-check, the warrant resolver) | Its own check | Its own check **and** S |
| `research.episode_view._not_counted` (the episode page) | Through the prospective verifier | The same, so now S |
| `evaluation.collect` | The 011s/011w facts | The same facts + `not_counted` (S, M, Q), reported |
| `ProspectiveEvidenceSink` (the write path) | Its own check | Its own check; does not wait for a verdict |

Actor authority:
- `signature_verifiers` and `signature_verifier_retirements`: the schema owner only.
- `signature_verdicts`: the enrolled verifier role only.
- `measurement_verifications`: nobody.

## 6. Results

| Check | Result |
|---|---|
| Reproductions before the fix (`evidence/reproduction_before.log`) | 6/6 fail with `--runxfail`; 6 xfailed without it |
| Authorization differential: signature {valid, forged} x verdict {none, honest, lying, retired} x phase {before, after audit}; SQL status, `cwg_evidence` and Python `admitted_for_subject` against an oracle | Pass. The one divergence, forged + lying before the audit (SQL counts, Python refuses), is asserted. |
| Answer differential: the same grid, with `warrant_answer_status`, `cwg_counted_grant` and `grant_authenticator` | Pass, with the same single asserted divergence |
| Mutation battery, round-7 entries (targeted, not whole-repository): SQL half pass 1, at `4c5822d` (`evidence/round7_mutation_battery_sql_pass1.log`) | 21/23 killed. Survivors: `round7_anyone_enrols_the_verifier` (masked by the grants) and `round7_a_superuser_may_be_the_verifier` (masked by the owner-membership check) |
| SQL half pass 2, the 2 survivors after tests were added in `f35a9e0` (`..._sql_pass2.log`) | 2/2 killed |
| Python half, at `e81fa24` (`..._py.log`) | 8/8 killed |
| **Battery total** | **31/31 killed after one round of added tests** (29/31 on the first pass). The 5 retargeted round-6/V1.1 entries are included. |
| ruff check, ruff format --check (src, tests, scripts, deployment) | Pass |
| mypy | Pass (285 files) |
| pytest tests/spec | 245 passed |
| Fresh database, migrated twice (`g7_final`) | 96 applied, then "up to date" |
| **Complete PostgreSQL suite** at `e81fa24` on a fresh database with PYTHONPATH set (`evidence/full_postgres_e81fa24.log`) | **3735 passed, 4 skipped, 0 failed** in 49m45s, exit 0 |
| `update_status.py --check` | Up to date |
| `check_commit_messages.py --range c5d6d7c..HEAD` | No AI authorship found |

## 7. Residual risks

| Id | Risk | Severity |
|---|---|---|
| R7-1 | The PostgreSQL superuser can disable triggers and write a verdict. The audit detects it; nothing prevents it. | Medium |
| R7-2 | A compromised verifier (key + role credential) can record a lying VERIFIED. SQL counts it until an audit; Python readers refuse it at once. | Medium |
| R7-3 | Liveness: while the verifier is down, nothing new counts. It fails closed, which is a denial of service. | Low |
| R7-4 | A forged reviewer answer still closes its review item (a denial of service, as before). | Low |
| R7-5 | The default measurement mode stays `enrolled`. There is no real runner, and key custody is undecided (T-1, unchanged). | High until runners and strict mode exist |
| R7-6 | No compose service for the verifier; deploying it is manual. | Low |
| R7-7 | Some round-6 / V1.1 battery entries mutate definitions that `003h` replaces, so they now mutate dead code and would survive (§9). 5 were retargeted to `003h`. | Low (test debt) |
| T-2r | The services can write belief rows directly until the approved REVOKE `6b52521` is applied in a deployment (unchanged). | Medium (Low once applied) |

## 8. Owner decisions needed

1. **Approve or reject `2a536e9` ("REQUIRES OWNER APPROVAL: ...").** `db-roles` revokes the
   services' INSERT/UPDATE/DELETE/TRUNCATE on `signature_verifiers`,
   `signature_verifier_retirements`, `signature_verdicts` and `measurement_verifications`. With
   `--verifier-role`, it grants that role USAGE, SELECT on all tables, and INSERT on
   `signature_verdicts` only. Nothing was applied to a deployment. Without the revocation, the
   triggers still refuse the services (tested).
2. **Enrol the verifier.**
   - Create its role (`service_roles.py` can).
   - Generate its key on a host separate from the services.
   - Run `lab-brain admin enrol-verifier`.
   - Run `lab-brain verifier serve` as a service.
   - Decide key custody, who may retire the verifier, and how often `verifier audit --record` runs.
3. Whether the scorer should read `not_counted`. That would be a scorer-version change.
4. Unchanged from round 6: strict measurement mode, runner key custody, and applying the approved
   REVOKEs.
5. Integrate only after ICA review.

## 9. What failed or stayed open

- **Test changes after the fix.** The first run of the affected files after the fix had 16 test
  failures outside the round-7 files. Each was a test that reads what counts right after writing an
  authorization or an answer, with no verifier run. They were fixed by setup (§4.3), not by relaxing an
  assertion. The two status-freshness failures were fixed by regenerating the status.
- **Earlier runs.** A pre-final complete run at `4c5822d` (not used as evidence; scratch log) had
  3733 passed, 4 skipped and 2 failed. The 2 failures were the stale status inventory, since fixed in
  `e81fa24`. A wide run started earlier with stale code was killed and is not counted. A worker restart
  during this round did not interrupt the evidence run.
- **Battery survivors.** The first battery pass left 2 SQL survivors (§6). Tests were added; then 2/2
  were killed.
- **Dead round-6 / V1.1 entries.** These entries were not re-run. They mutate text that `003h`
  replaces, so they are expected to survive:
  - `round6_sql_counts_unverified_signatures` and `round6_sql_counts_failed_verdicts` (`003g`
    `measurement_run_status`);
  - `round6_mode_and_verdicts_written_by_any_role` (the verdict half);
  - the original `round6_sql_ignores_enrolment`, `round6_sql_ignores_mode`,
    `round6_cwg_evidence_ignores_measurement_provenance` and
    `round6_cwg_evidence_admits_quarantined_evidence`;
  - `sql_a_revoked_answer_counts` (`012p` `cwg_counted_grant`).

  The `*_in_003h` retargets cover the same guards on the live definitions and were killed. Retiring
  or retargeting the rest is left open.
- **Not done.**
  - No compose or deployment service for the verifier.
  - No real measurement runner.
  - No run against the deployment image (`pgvector/pgvector:pg17`).
  - The verifier's key custody is not designed.
- Nothing here was independently re-checked.
