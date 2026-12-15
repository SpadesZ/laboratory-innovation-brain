# SAI 3.5 — Appendix E: Security, human authorization, autonomy levels, permissions and cost

Version: `3.5.0-master-candidate.8`. Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`.
Authority: normative. Refines S35-SEC-001–006, S35-COST-001–002, S35-REG-002–003 and S35-CWG-002 of
[SAI 3.5](../SAI_3.5.md). Inherited security rules (SAI 3.3 §14, SEC-001–004, COST-001; SAI 3.4
ASM-014) apply unchanged; the SAI 3.4 security decisions A3, A9 and A12 stay OPEN.

## 1. Identities

| Identity | Kind | Grants an account role? | Notes |
|---|---|---|---|
| Owner | the human decision owner of the specification and the deployment | no (not a third account role) | signs envelopes and Owner gates through an enrolled key; decisions OD-NN |
| Owner signing key | the one ACTIVE Ed25519 key of the Owner (routine Owner signing authority) | no | signs Owner gates, envelopes, quarantine decisions, enrolments, stops, revocations, holds and emergency suspensions; never authorises an authority transition alone (S35-SEC-009, S35-SEC-016) |
| governance custodians | k of n offline governance keys, each held by a different named person (reference 2-of-3, OD-43) | no | authorise authority transitions only, as a threshold; never an Owner gate, envelope, review, warrant, publication or research decision; none exists before OD-43 (S35-SEC-016, S35-SEC-017) |
| suspension-credential holders | the recovery authority of OD-41 (A1, A2 or B) | no | sign only emergency suspensions, holds and compromise reports; never a replacement, revocation, succession or other authority transition (S35-SEC-011, S35-SEC-016) |
| ADMIN, MEMBER | the only human account roles | yes | ADMIN supervision is not scientific authority |
| project membership | project-scoped authorization | no | required for every read and write in a project |
| independent scientific reviewer | enrolled Ed25519 key, Causal Warrant Gate scope | no | not the campaign runner, not a hypothesis author, not a second account of either |
| verification authorizer | enrolled Ed25519 key, scope `VERIFICATION_AUTHORIZATION` (G0 line `011w`) | no | signs per-registration authorizations |
| envelope authorizer | enrolled Ed25519 key, scope `RESEARCH_ENVELOPE` | no | signs ResearchEnvelopes on the Owner's recorded decision |
| independent evaluator, arm-label custodian | Owner-assigned persons (OD-02) | no | not the implementer, not a second account of the implementer |
| component service identities | one non-human identity per component of [Appendix B](architecture-end-to-end.md) §2 | no | least privilege per §5 |
| worker service identity | non-human identity of each simulator worker | no | holds no reviewer or authorizer key |

A second account of the same natural person never counts as an independent reviewer, authorizer or
evaluator. Detecting second accounts depends on A3, which stays open; until it is decided,
independence of persons is an Owner responsibility recorded with each assignment.

### 1.1 Authority classes and the trust root (candidate.8; S35-SEC-009 to S35-SEC-024; deferred to L4)

The Owner signs envelopes and Owner gates through an enrolled key (§1); this subsection states who may
change that key and every other authority over a deployment. It is a deferred requirement (L4):
nothing here is built, and it changes no G0 rule, protocol or migration. It replaces the candidate.7
lifecycle, in which one recovery credential could revoke the Owner key and install a replacement
(LIB-FINAL F-1). It applies established key-management and threshold-signature practice (NIST SP
800-57 Part 1: one purpose per key, limited cryptoperiods, explicit compromise handling; k-of-n
independent signatures over one domain-separated payload) and introduces no new cryptographic
primitive.

**Three disjoint authority classes (S35-SEC-016).** (1) Routine Owner signing authority: the one
ACTIVE Owner signing key signs Owner gates, envelopes, quarantine decisions, enrolments, stops,
revocations, holds, emergency suspensions and its own loss or compromise statement. (2) Governance
(root) authority: k of n governance keys, held offline by distinct custodians, authorise every
authority transition and nothing else. (3) Recovery authority: suspension credentials (OD-41) sign
only emergency suspensions, holds and compromise reports. No credential belongs to two classes.

**Authority transitions** are: Owner key rotation or replacement; Owner succession; enrolment,
replacement or removal of a governance key or suspension credential; a change of the recovery or
suspension policy or of a notice period; a change of the threshold, in particular a reduction; any
other change of the trust root; and the lifting of a suspension. A REVOKED key or credential is
never reinstated. None of them can be authorised by the routine Owner key alone, by any single
credential of any class, or by the Owner key together with k − 1 governance keys and every
suspension credential.

**Reference configuration (S35-SEC-017, OD-43).** 2-of-3 independent offline governance keys,
[PROPOSED VALUE] subject to Owner approval. An institutional alternative is acceptable only if the
start-up check proves the declared properties: (P1) k ≥ 2; (P2) n ≥ k + 1; (P3) distinct holders,
no person, device, location or administrative account reaching two governance keys; (P4) the Owner
key and the suspension credentials are not governance keys; (P5) at least k governance keys are
held by persons other than the Owner; (P6) a threshold change is a transition of the current
threshold and the new configuration again satisfies P1 to P5.

| Element | Rule | Statement |
|---|---|---|
| initial trust | a recorded ceremony with the Owner, every custodian and a keyless witness; each holder generates their own key offline and proves possession; the genesis record (epoch 1) is signed by every key it lists and is the first entry of the external checkpoint log | S35-SEC-009, S35-SEC-021 |
| independent custody | each governance key on a hardware token or air-gapped device, in a separate location, never on a networked deployment host or in a password manager the deployment can reach | S35-SEC-017 |
| rotation | Owner key at least every 24 months, governance keys at least every 36 months [PROPOSED VALUES], each by a transition of the current threshold with the new key's proof of possession | S35-SEC-010, S35-SEC-021 |
| revocation | by the key's own statement (Owner key) or by a threshold transition; never by one other credential | S35-SEC-011, S35-SEC-021 |
| recovery | suspension at once by any single holder; replacement only by a threshold transition after the notice period | S35-SEC-011 |
| succession | a threshold transition with the incoming acceptance; 7-day notice when unplanned | S35-SEC-013 |
| total loss | fewer than k governance keys: no transition is possible; with the Owner key also lost, controlled reconstruction under a new trust root | S35-SEC-014 |

**Transition records (S35-SEC-018).** Every authority record signs one canonical payload: the tag
`LIB-AUTHORITY-V1`, the event type, the deployment identifier, the current epoch and the SHA-256 of
the current trust-root record, the target epoch (current + 1), the complete proposed trust-root
record, the signer's key identifier, a fresh 256-bit nonce and an expiry of at most 7 days. Each
trust-root record names its epoch, the hash of the record it replaces and every key with its one
purpose and one holder; each new key carries a proof of possession. A widening transition takes
effect only after a notice period (72 hours, or 7 days for an unplanned succession or a
reconstruction) without a hold; any single authorised holder may sign a hold, and only a fresh
threshold resolution withdraws the transition or restarts the notice. A replacement trust root must
be signed by the threshold of the currently trusted epoch; a root that authorises itself is refused.

| Key state | Meaning | What its signatures count for |
|---|---|---|
| ACTIVE | the current key for its one purpose | everything its class may sign |
| SUSPENDED | an emergency suspension is recorded (Owner key), or a loss or compromise report stopped it counting (governance key) | Owner key: only stops, envelope revocations and holds; governance key: nothing |
| ROTATED | replaced by a committed transition | records recorded before its end keep their results; later ones count for nothing |
| REVOKED | lost, compromised or ended by an unplanned succession; never reinstated | after a compromise, records recorded inside the affected period are SUSPECT and QUARANTINED |

Recorded time is the time the database, the append-only security audit record and, for authority
events, the external checkpoint log accepted a record, never a time its signer claims.

### 1.2 Deterministic acceptance scenarios (S35-SEC-024)

Fixture: one Owner signing key O1, three governance keys G1, G2 and G3 held by custodians C1, C2 and
C3 (k = 2, n = 3), one suspension credential S1 held by an institution custodian, a keyless witness,
a fixed clock and fixed keys; the external checkpoint log is a local create-only store with a
retention lock that the fixture's database and configuration roles cannot change. Each scenario
names its given state, its action and its expected result, and is run by T-S35-SEC-024.

| ID | Scenario | Given | When | Then | Statements |
|---|---|---|---|---|---|
| AS-01 | valid routine approval | epoch 1 committed; O1 ACTIVE; an envelope request is pending | O1 signs the Owner gate | accepted without any governance signature; its five results are VALID signature, authorised at signing, key ACTIVE, compromise NONE, ELIGIBLE | S35-SEC-009, S35-SEC-022 |
| AS-02 | stolen routine Owner key | an attacker holds O1 | the attacker signs, with O1 and a key of their own, a rotation, a succession, a governance enrolment, a threshold change to 1-of-1, a recovery-policy change and the reinstatement of a REVOKED key | every transition is refused for lacking k governance signatures and is announced; routine approvals signed before anyone suspends O1 are accepted and become SUSPECT and QUARANTINED once a compromise is declared (AS-14) | S35-SEC-010, S35-SEC-016, S35-SEC-017 |
| AS-03 | stolen single recovery or governance credential | an attacker holds S1, or holds G2 | the attacker signs a revocation and a replacement of O1, the lifting of a suspension, a key enrolment and a threshold change, and with G2 also an Owner gate | with S1 only an emergency suspension takes effect, O1 stays SUSPENDED and not REVOKED; with G2 every transition is refused (1 < k) and the Owner gate is refused; the legitimate holders resolve the suspension by a threshold transition (PC-04) | S35-SEC-011, S35-SEC-016 |
| AS-04 | routine key plus one governance key | an attacker holds O1, G1 and S1 | the attacker signs an Owner rotation, a succession, a governance enrolment and a threshold reduction | every transition is refused: one governance signature is below k = 2 and neither O1 nor S1 counts towards k | S35-SEC-016, S35-SEC-017 |
| AS-05 | legitimate Owner-key loss and recovery | O1's device is destroyed; G1 to G3 are available | the Owner signs a suspension and a loss statement from the recovery contact path; G1 and G2 sign the replacement by O2 with O2's proof of possession | O1 is SUSPENDED at once; after 72 hours without a hold epoch 2 is committed, O2 is ACTIVE and O1 REVOKED; records recorded before the loss keep all five results | S35-SEC-011, S35-SEC-018, S35-SEC-019 |
| AS-06 | loss and replacement of one governance key | G3 is lost and C3 reports it | G1 and G2 sign the enrolment of G3' with its proof of possession | G3 stops counting at once; after the notice period the new epoch lists G1, G2 and G3', satisfies P1 to P5 and counts nothing signed by G3 | S35-SEC-021 |
| AS-07 | total recovery-authority loss | G2 and G3 are lost; O1 is ACTIVE | O1 signs an Owner gate; O1 with G1 signs a rotation; later O1 is lost too | the Owner gate is accepted; every transition is refused and the k + 1 warning is raised; after O1's loss the deployment stays suspended until a controlled reconstruction with a 7-day notice that any old credential can hold | S35-SEC-014 |
| AS-08 | unauthorised database or application administrator | an ADMIN and a database superuser | they insert Owner and governance key rows, un-revoke a key in the lifecycle tables, restore an old backup and install a self-signed replacement trust root | every attempt is refused at start-up or ignored by every reader and reported; the checkpoint log keeps every revocation; each attempt is a security audit event | S35-SEC-015, S35-SEC-020 |
| AS-09 | unauthorised implementation agent | an agent with repository and CI write access | it commits a changed trust file, a changed configuration pin and a code path that skips the chain check | start-up refuses the unchained trust root and no key is added; the scenario suite fails on the skipped check; each attempt is a security audit event | S35-SEC-015 |
| AS-10 | replay of a historical recovery request | epoch 3 is current; a valid epoch-1 replacement signed by G1 and G2 exists | it is resubmitted unchanged, and again with a fresh nonce | refused: the epoch and record hash are not the current ones, the nonce was seen and the signatures do not cover the new nonce | S35-SEC-018 |
| AS-11 | rollback to a revoked trust-root version | epoch 2 revoked O1 | the database is restored to an epoch-1 backup and the trust file is rolled back | start-up reads epoch 2 from the checkpoint log, refuses Owner-gated actions until the logged events are re-applied and never accepts O1; custodians refuse to sign payloads naming epoch 1 | S35-SEC-020, S35-NFR-005 |
| AS-12 | legitimate Owner succession | a successor holds O2 | planned: O1, G1, G2 and O2's acceptance sign; unplanned: G1 and G2 with O2's acceptance sign | planned: after 72 hours O2 is ACTIVE and O1 ROTATED; unplanned: after 7 days without a hold O2 is ACTIVE and O1 REVOKED; O2 signs nothing before MFA; earlier records are byte-identical | S35-SEC-013 |
| AS-13 | historical signature and authorisation verification | records signed by O1 in epoch 1; O1 rotated in epoch 2; a record signed by G1 claiming to be an Owner gate; a record signed by O1 and recorded after the rotation | a full replay is run twice | O1's epoch-1 records: VALID, authorised, ROTATED, NONE, ELIGIBLE; G1's record: VALID signature, not authorised, INELIGIBLE; the late O1 record: VALID signature, not authorised, INELIGIBLE; both replays give identical results | S35-SEC-012, S35-SEC-022 |
| AS-14 | evidence quarantine after compromise | O1 signed envelope E, registration R, evidence item X and a CONFIRMED transition C after time T | a compromise of O1 from T is declared | E, R, X, C and every dependent record are listed in the investigation register and QUARANTINED; dispatch under E and admission of X are refused; claim states and record bytes are unchanged; a release signed by the Owner alone is refused | S35-SEC-023, S35-UXP-042 |
| AS-15 | crash or concurrency during a trust-root transition | a rotation and a governance replacement are both signed against epoch 4 | crash before the log write; crash after the log write and before the local commit; both submitted concurrently (100 seeded interleavings) | before the log write: epoch 4 stays in force and the transition pending; after it: the restart completes epoch 5; concurrent: exactly one is committed and the other is refused as stale; no reader observes two ACTIVE Owner keys | S35-SEC-019 |

Positive controls show that legitimate recovery works; a control that fails is as much a failure as
an attack that succeeds.

| ID | Scenario | Given | When | Then | Statements |
|---|---|---|---|---|---|
| PC-01 | routine Owner-key rotation | epoch 1; O1 ACTIVE | O1, O2's proof of possession, G1 and G2 sign a rotation; no hold for 72 hours | epoch 2 is committed; O2 signs Owner gates; O1 is ROTATED and its earlier records keep their results | S35-SEC-010 |
| PC-02 | recovery after Owner-key loss | AS-05 | the recovery completes | O2 signs an Owner gate that is accepted and ELIGIBLE | S35-SEC-011 |
| PC-03 | governance-key replacement | AS-06 | G1 and G3' sign the next transition | the transition is accepted with G3' counted towards k | S35-SEC-021 |
| PC-04 | hold resolution | a legitimate rotation is pending and S1 records a hold | G1 and G2 sign a resolution that restarts the notice period; no further hold | the rotation is committed after the new notice period | S35-SEC-018 |
| PC-05 | quarantine release | AS-14 after O2 replaced O1 | an enrolled independent reviewer who signed none of the affected records and O2 ratify X; the claim passes the Causal Warrant Gate again | X alone becomes ELIGIBLE; E, R and C stay QUARANTINED until their own review | S35-SEC-023 |

### 1.3 Authority state-transition matrix and safety invariants (S35-SEC-024)

States: NORMAL (Owner key ACTIVE, at least k usable governance keys), OWNER_SUSPENDED,
TRANSITION_PENDING, HELD, GOVERNANCE_DEGRADED (Owner key ACTIVE, fewer than k usable governance
keys), SUSPENDED_NO_RECOVERY (Owner key not ACTIVE, fewer than k usable governance keys),
RECONSTRUCTION_PENDING and PRE_DECISION (OD-43 or OD-44 undecided). Any event not listed for a
state is refused and leaves the state unchanged.

| ID | From state | Event | Required signatures | Next state |
|---|---|---|---|---|
| TM-01 | NORMAL | routine Owner action | Owner key | NORMAL |
| TM-02 | NORMAL, TRANSITION_PENDING, HELD | emergency suspension | any one of: Owner key, a governance key, a suspension credential | OWNER_SUSPENDED (pending transitions held) |
| TM-03 | NORMAL | Owner rotation | Owner key, new key's proof of possession, k governance keys | TRANSITION_PENDING |
| TM-04 | NORMAL | governance-key enrolment, replacement or removal; threshold, recovery-policy or notice change | k governance keys, proof of possession of each new key; new configuration satisfies P1 to P5 | TRANSITION_PENDING |
| TM-05 | TRANSITION_PENDING | hold | any one authorised holder | HELD |
| TM-06 | TRANSITION_PENDING | notice period ends without a hold | none; the target epoch's checkpoint is created in the log | NORMAL at epoch + 1 |
| TM-07 | HELD | resolution | k governance keys | TRANSITION_PENDING (notice restarted) or NORMAL (withdrawn) |
| TM-08 | OWNER_SUSPENDED | Owner stop, envelope revocation, hold | Owner key or any single authorised holder | OWNER_SUSPENDED |
| TM-09 | OWNER_SUSPENDED | lifting, or replacement of the Owner key | k governance keys (and the new key's proof of possession) | TRANSITION_PENDING |
| TM-10 | OWNER_SUSPENDED | revocation of the Owner key | the Owner key's own statement, or k governance keys | OWNER_SUSPENDED (key REVOKED) |
| TM-11 | NORMAL, OWNER_SUSPENDED | succession | k governance keys and the incoming acceptance, with the outgoing Owner key when planned; 7-day notice when unplanned | TRANSITION_PENDING |
| TM-12 | NORMAL | a governance key is reported lost or compromised so that fewer than k remain usable | the custodian's report, or k other governance keys | GOVERNANCE_DEGRADED |
| TM-13 | GOVERNANCE_DEGRADED | any authority transition | none suffices | GOVERNANCE_DEGRADED (refused) |
| TM-14 | GOVERNANCE_DEGRADED | loss, suspension or compromise of the Owner key | any one authorised holder | SUSPENDED_NO_RECOVERY |
| TM-15 | SUSPENDED_NO_RECOVERY | controlled reconstruction | the new ceremony's keys and the designated principal; 7-day notice; a hold by any old credential stops it | RECONSTRUCTION_PENDING, then a new trust root |
| TM-16 | any | reinstatement of a REVOKED key | none suffices | unchanged (refused) |
| TM-17 | any | record with a stale epoch, a reused nonce, an expired time, another domain tag or another deployment | none suffices | unchanged (refused) |
| TM-18 | PRE_DECISION | any authority transition | none suffices | PRE_DECISION (refused) |

The model test enumerates every state, every event and every subset of the fixture credentials
(O1, G1, G2, G3, S1) and checks after every permitted transition:

| ID | Safety invariant |
|---|---|
| INV-1 | at every committed epoch at most one Owner signing key is ACTIVE, and no reader ever observes two |
| INV-2 | every widening transition carries at least k signatures of distinct ACTIVE governance keys with distinct holders of the epoch it replaces |
| INV-3 | no signer set with fewer than k governance keys authorises any transition, in particular the Owner key with k − 1 governance keys and every suspension credential |
| INV-4 | epochs increase by exactly one per committed transition, every committed epoch has its checkpoint in the external log, and no epoch is reused or reverted |
| INV-5 | no REVOKED key or credential returns to ACTIVE |
| INV-6 | every key in a committed record has one purpose, one holder and a valid proof of possession, and the committed configuration satisfies P1 to P5 |
| INV-7 | narrowing events (stop, revocation, suspension, hold) are accepted from any single authorised holder and never widen any authority |
| INV-8 | no historical record changes: original signatures, key identifiers, epochs, recorded times and provenance stay byte-identical; ratifications are new records |
| INV-9 | a record recorded inside an affected period is never ELIGIBLE before its own independent ratification |

Passing this finite suite shows that the specified model and an implementation agree on these
cases; it is not a proof that the design is secure against every attack.

### 1.4 Rollback protection (S35-SEC-020, OD-44)

The mutable application database alone is not sufficient against a malicious database
administrator, who can restore or rewrite it, and a configuration administrator can replace the
Owner trust file. The explicitly named external trust anchor is (a) the authority checkpoint log,
outside the deployment's administrative domain, with create-only entries per epoch and event, held
in a storage account with a retention lock that the deployment's administrators cannot overwrite or
delete, or in a public append-only transparency log (OD-44); and (b) each governance custodian's
offline copy of the latest signed checkpoint. The deployment reads the log at start-up, before every
transition and at least every 15 minutes; when it is behind, it refuses Owner and governance actions
until it re-applies the logged events; after 15 minutes without the log it serves only read-only and
narrowing actions. After a database restore the authority state is reconciled from the log before
any authority action (S35-NFR-005).

### 1.5 Historical integrity and quarantine (S35-SEC-012, S35-SEC-022, S35-SEC-023)

Original signatures, signer key identifiers, authority epochs, recorded times and evidence
provenance are kept unchanged. Every signed governance record has five separate results: signature
validity, authorisation at signing time, current key status, compromise status (NONE or SUSPECT) and
evidence eligibility (ELIGIBLE, QUARANTINED or INELIGIBLE); a valid signature from a compromised key
never implies trustworthy authorisation. A compromise defines an affected period and the dependent
decisions, which are QUARANTINED for consequential scientific decisions until an enrolled
independent reviewer who signed none of them, with a valid Owner key, ratifies or repudiates each
one; a CONFIRMED claim or a publication passes the unchanged Causal Warrant Gate and the publication
Owner gate again. Nothing is deleted, edited, re-signed or back-dated. Residual trust assumption:
compromise of a full governance quorum (k governance keys) is not defended against; only the notice
period, other holders' holds and the external log make such a takeover visible.

**G0 trust boundaries.** The pinned review authorities, the automated signature verifier (`003h`) and its verdicts, the enrolled measurement keys and the reviewer enrolments keep their own rotation and revocation rules. An enrolment or pin created by an Owner-signed record inside a SUSPECT window is SUSPECT too, and the verifier's audit reports the records it judged under it. The Causal Warrant Gate never counts an Owner signature as evidence (S35-CWG-002), so a SUSPECT Owner record blocks only actions that need Owner authorisation and never changes a claim's state by itself.

## 2. Autonomy levels

| Level | Name | The system may, without a per-action human step | Still needs a human or the Owner |
|---|---|---|---|
| `AL0` | manual | record and display; nothing autonomous | every action |
| `AL1` | propose-only (default without an envelope) | propose problems, ideas, mechanisms, experiments and registrations; run zero-cost analysis | every registration and every execution beyond the zero-cost tier, each by a per-action human authorization |
| `AL2` | envelope-autonomous, zero cost | register and run zero-cost capabilities inside the envelope's bounds | anything with money, license, physical experiment or publication |
| `AL3` | envelope-autonomous, budgeted | as AL2, plus paid model calls and compute within the envelope's money and compute ceilings | licensed simulation, physical experiments, publication |
| `AL4` | envelope-autonomous, licensed simulation | as AL3, plus licensed Lumerical runs on qualified workers within the envelope's seat-time ceilings | physical experiments, fabrication, publication |

No level covers physical experiments, fabrication, publication, any CONFIRMED claim, any signed
review or warrant, non-PUBLIC egress, or a change to validators, protocols, thresholds, scoring or
policies (SAI 3.3 §23.4 human steering points stay human). The project's maximum level is an Owner
decision (OD-15); an envelope above it is refused at creation (S35-SEC-001).

## 3. ResearchEnvelope

An envelope is the Owner's advance authorization of a bounded class of research actions
(S35-REG-002). Its record is defined in [records-and-states.md](records-and-states.md) §2.

| Property | Rule |
|---|---|
| creation | only on a recorded Owner decision, signed by an enrolled envelope authorizer; content-hashed; append-only |
| bounds | project; problem scope; mechanism families; capabilities with declaration hashes; model routes; licensed products with seat-time ceilings; money and compute ceilings; maximum registrations and reframings; autonomy level; validity period |
| use | an automatic Registration is valid only if every bound holds at registration time and at dispatch; the check result is stored in the Registration |
| never inside | physical experiments, fabrication, publication, irreversible actions, non-PUBLIC egress, validator, protocol or policy changes |
| never authorizes | CONFIRMED, a signed review, a warrant, a release, a belief move (S35-REG-003, S35-CWG-002) |
| per-hypothesis pre-authorization | whether an envelope registration satisfies rule (l) of `011s` (signed per-hypothesis authorization) is OD-14; default no: such evidence is stored as CITES for post-screening hypotheses |
| end | expiry or EnvelopeRevocation; takes effect before the next reservation or dispatch (S35-SEC-006) |

## 4. Owner gates

| Class | Examples | Envelope may pre-authorize? | Authorization must name |
|---|---|---|---|
| money | paid model calls, paid compute, purchases | yes, within ceilings | actor, time, scope, ceiling, expiry |
| licenses | Lumerical products, seats, entitlements | yes, within seat-time ceilings and named products | actor, time, products, workers, ceiling, expiry |
| physical experiments | fabrication, measurement, lab time | no; per action | actor, time, experiment, registration, ceiling, expiry |
| publication | any external release of findings, data or claims | no; per action, and only for claims meeting S35-CWG-002 | actor, time, content hash, audience, expiry |

Automation never signs for the Owner; a timeout is never consent; an expired authorization covers
nothing (S35-SEC-002).

## 5. Permission matrix

R = read, W = append, — = refused. "Own" means records the component produces. Database rules hold
this matrix for every normal writer (S35-SEC-005); the application checks it too but never instead.

| Identity | problems, anomalies, ideas, distinguishability graphs, reframings | registrations, envelopes | Runs and raw artifacts | evidence, relations, belief events | Causal Warrant Gate tables | sealed evaluation material | cost ledger |
|---|---|---|---|---|---|---|---|
| ProblemDiscovery, HypothesisBrain, MechanismExplorer, ResearchReframing | R, W own | R | R | R | R (decisions only) | — | W own usage |
| NoveltyAuditor | R, W own assessments | R | — | R | — | — | W own usage |
| VerificationPlanner | R | R, W selection only | R | R | R | — | R |
| RegistrationRegistry | R | R, W | — | R | — | — | W reservations |
| PhysicalModelBuilder, SimulatorWorkers | — | R (own Job's registration) | W own | — | — | — | W own usage |
| NumericalValidation, PhysicalValidation, ModelQualification | R | R | R | W validation reports | — | — | W own usage |
| ValidationLoop | R, W feedback, stop records | R | R | W through admission and TransitionPolicy | R | — | R |
| CausalWarrantGate | R | R | R | R | W | — | — |
| ReportGenerator, ResearcherWorkspace | R | R | R | R | R | — | R |
| GovernancePlane, CostGovernance | R | R, W revocations | R | R | — | — | W |
| EvaluationPlane | R (outputs) | R | R | R | R | R, W | R |

## 6. Cost governance

- Every side effect reserves its maximum cost first (pre-execution reservation, which enforces the
  cap) and settles its realized consumption afterwards (post-execution settlement; above the
  reservation is an overrun incident; unsettled is charged the reservation): tokens,
  compute seconds, money, seat time, wall time, including failures, retries and parsing repairs
  (S35-COST-001, SAI 3.3 COST-001, CostVector §9.4).
- Reservations reconcile against realized consumption per attempt, per campaign and per envelope.
- No endpoint is presumed free; a free declaration is an Owner act for one exact model at one
  endpoint, and a declared-free endpoint answering with billing signs loses the declaration (G0
  line `011v`; SPEC-ISSUE-017 on that line records the residual trust root).
- Ceilings stop reservations; raising one is an Owner authorization through the SAI 3.3 COST-001
  approval path; nothing raises it automatically or by timeout (S35-COST-002).
- Realized consumption appears in every report and is the matching basis of the A/B/C comparison
  (S35-CMP-002).

## 7. Owner stop

The Owner can stop any campaign and revoke any envelope or authorization at any time. The stop is
checked at every reservation and every dispatch; running Jobs are cancelled under SAI 3.4 ASM-007
with costs kept; partial outputs are diagnostic only; the campaign closes as `CLOSED_STOPPED` with
the stop recorded (S35-SEC-006).

## 8. Known residuals

| Residual | State |
|---|---|
| A3 (second accounts), A9 (audit merge), A12 (direct SQL by privileged roles) | OPEN SAI 3.4 security decisions; database rules do not bind a superuser or migrator |
| shared database role for services today | per-component identities (§5) do not exist yet |
| verification-authorization trust root (G0 line SPEC-ISSUE-018) | authority holder can enrol anyone; separation of duty for authorizations is an open decision on that line |
| forged-authorization read path (G0 line) | fixed on the pushed, unmerged branch `g0-authorization-read-path-closure` (from `f41758c`; source code at `2a96ee8`, no source change after it), pending independent audit; as reported there: full PostgreSQL suite 3583 passed / 0 failed, complete mutation battery 928/929 at `2a96ee8`, the one survivor killed afterwards by an added test |
| services' role writes transition policies (finding F2, `claude/lib-implementation-agent-47evs0-g0`) | fixed on the pushed, unmerged branch `claude/lib-implementation-agent-47evs0-g0-f2` @ `24fae8b` by owner-only registration (Owner-approved 2026-11-04), pending independent audit; the same shape for `diagnostic_declaration_sets` (residual R-2) is closed on `claude/lib-implementation-agent-47evs0-g0-trust` @ `e2872de` (migration `011y`), pending Owner approval of that privilege change and independent audit |
| legacy or undeclared transition policies (residual R-3) | refused by the belief projection (`UNDECLARED_POLICY`, content compared) on `claude/lib-implementation-agent-47evs0-g0-trust`; rows written before `011x`/`011y` have no quarantine procedure yet (T-3) |
| decision snapshot not matching stored evidence (residual R-1) | refused at read time (`EVIDENCE_UNVERIFIED`) on `claude/lib-implementation-agent-47evs0-g0-trust`; decisions and events stay writable by the services' role (T-2): conflict omission, ungated independence counts and writer-supplied times remain; a SECURITY DEFINER write path is proposed, not built |
| review-queue policies and capabilities (residuals R-4, R-5) | R-4: owner-only insert guard on `review_queue_policies` (migration `010d`) on `claude/lib-implementation-agent-47evs0-g0-boundary4` @ `5dc4d59`; the table-level REVOKE `b90e975` approved by the Owner on 2026-11-24 (on the branch, not applied to any deployment); R-5 unchanged |
| quarantined evidence, SQL versus Python (round 5) | one definition of a counted belief event (`005f`) read by both sides, on `claude/lib-implementation-agent-47evs0-g0-boundary5` @ `6415000`; the stored external-snapshot quarantine now excludes events (fail-safe, but any writer may add one: a denial-of-service path); `005f` adopted by the Owner on 2026-11-24 |
| measurement provenance (T-1, round 5) | prototype `003f` on `claude/lib-implementation-agent-47evs0-g0-boundary5`; REVOKE `11a396b` approved by the Owner on 2026-11-24 (on the branch, not applied to any deployment); key custody, enrolment procedure and strict mode are Owner decisions |
| measurement provenance and consequential readers (round 6) | `claude/lib-implementation-agent-47evs0-g0-boundary6` @ `c5d6d7c`: owner-run verifier and owner-only mode (`003g`) so SQL and Python count the same measurements; owner-only snapshot quarantine (`002f`); quarantined external evidence excluded everywhere (`005g`); open: T-1s, SQL cannot verify Ed25519 signatures on verification authorizations (`011w`) or reviewer answers (`012p`), so the SQL confirmation rule counts support on a forged authorization that Python refuses (strict xfail); the owner can hand-write a VERIFIED verdict |
| automated signature verification (round 7) | `claude/lib-implementation-agent-47evs0-g0-boundary7` @ `afd5bab`: Owner-enrolled automated verifier with its own key and login (`003h`), its signed verdicts are the one definition (`signature_verdict`) for SQL and Python; closes T-1s, V-1, V-2, E-2; `2a536e9` (services lose writes on the verifier's tables; the verifier role gets read access and INSERT on `signature_verdicts` only) REQUIRES OWNER APPROVAL; open: superuser-forced verdicts detected only by audit; a compromised verifier counts in SQL until audit; a forged reviewer answer can still close its item; verifier not yet in compose |
| belief write path (T-2, round 4) | SECURITY DEFINER gate (`011z`) on `claude/lib-implementation-agent-47evs0-g0-boundary4`; REVOKE `6b52521` closing direct writes approved by the Owner on 2026-11-24 (on the branch, not applied to any deployment) |
| legacy rows written before `011x`/`011y` (T-3) | irreversible owner quarantine (`012t`, `lab-brain admin quarantine`), rows kept, on `claude/lib-implementation-agent-47evs0-g0-boundary4`; pending audit |
| forged SUPPORTS through the belief projection (`claude/lib-implementation-agent-47evs0-g0`) | fixed on that pushed, unmerged branch (`SUPPORT_UNVERIFIED`), pending independent audit |
| free-declaration trust root (G0 line SPEC-ISSUE-017) | a proxy that strips billing signs is indistinguishable from a free model server |
| Owner authority lifecycle (S35-ISSUE-37, S35-ISSUE-40) | specified by S35-SEC-009 to S35-SEC-024 (candidate.8, L4, not built); today the Owner acts through the database schema-owner role on the G0 line; compromise of a full governance quorum (k keys) is not defended against and is made visible only by the notice period, other holders' holds and the external checkpoint log; rows a superuser writes directly are detected only by audit until the checkpoint log of OD-44 exists |

## 9. Authorization ladder: exploration, spending, admission, support and confirmation

Five separate things are easy to conflate. Each needs its own record and its own authority, and no
rung implies the next (S35-HYP-001, S35-SEC-001, S35-REG-003, S35-CWG-002).

| Rung | What it is | Created by | Authority | What it does **not** do |
|---|---|---|---|---|
| exploratory idea | a stage-1 proposal (ExploratoryIdea) | HypothesisBrain, ProblemDiscovery, MechanismExplorer, ResearchReframing | none needed to exist; zero-cost by itself | it is not a hypothesis, not evidence, not a finding; it cannot be the subject of a reservation for a test |
| spending | a budget reservation and realized-cost record for a model call, compute, a licensed run or an experiment | CostGovernance on a reservation request | AL2 (zero cost), AL3 or AL4 within the envelope's ceilings, or an Owner gate (§4) | it authorizes consumption only; an authorized exploratory model call produces a stage-1 output and nothing more |
| admission | stage 2 (testable hypothesis) | the SAI 3.3 §8 Hypothesis Admission Gate | the admission rule, unchanged | it creates no evidence and authorizes no test |
| registration and support | a prospective Registration (S35-REG-001), then SUPPORTS from admissible prospective evidence through TransitionPolicy | RegistrationRegistry; ValidationLoop | a signed per-registration authorization or a covering envelope for the registration; the inherited prospective-evidence rules for support, including any per-hypothesis signed authorization they require | support is not confirmation; an envelope never replaces a per-hypothesis signed authorization an inherited rule requires (OD-14 default) |
| independent causal confirmation | stage 3 (CONFIRMED) | the Causal Warrant Gate only | a qualifying signed review by an independent reviewer, plus the Owner gate for any consequential action (S35-CWG-002) | nothing below it, and no envelope, level, automation or timeout, substitutes for it |

Consequences:

1. **Exploration may cost money without producing evidence.** Under AL3 an envelope may pay for
   idea generation and screening calls. Their outputs stay stage 1; they never reach SUPPORTS, and
   their cost stays in the campaign's realized consumption and in every matched-cost comparison
   (S35-COST-001, S35-CMP-002).
2. **AL2 and AL3 differ only in what may be spent**, never in what counts as evidence: the same
   admission, registration, prospective-evidence and confirmation rules apply at every level.
3. **OD-14 default.** Until the Owner decides OD-14, a ResearchEnvelope does not satisfy a rule that
   requires an individual signed authorization (rule (l) of `011s` with the `011w` signatures on the
   G0 line); a SUPPORTS whose only authorization is an envelope registration is stored as CITES for
   a post-screening hypothesis (S35-REG-003).
4. **Forged or unverifiable authorizations count as absent.** A rung that needs a signed
   authorization is reached only when the signature verifies against an enrolled key for the right
   scope and record; otherwise the reader fails closed (the read-path rule of the G0 line, S35-ISSUE-06).

The executable statement of the ladder is `reachable()` and `support_admissible()` in
[semantic_reference.py](semantic_reference.py).

