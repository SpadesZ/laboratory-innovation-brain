# SAI 3.5 — Appendix E: Security, human authorization, autonomy levels, permissions and cost

Version: `3.5.0-master-candidate.11`. Status: **CANDIDATE — NOT ACTIVE.** `READY_FOR_REAL_RESEARCH = false`.
Authority: normative. Refines S35-SEC-001–006, S35-COST-001–002, S35-REG-002–003 and S35-CWG-002 of
[SAI 3.5](../SAI_3.5.md). Inherited security rules (SAI 3.3 §14, SEC-001–004, COST-001; SAI 3.4
ASM-014) apply unchanged; the SAI 3.4 security decisions A3, A9 and A12 stay OPEN.

## 1. Identities

| Identity | Kind | Grants an account role? | Notes |
|---|---|---|---|
| Owner | the human decision owner of the specification and the deployment | no (not a third account role) | signs envelopes and Owner gates through an enrolled key; decisions OD-NN |
| Owner signing key | the one ACTIVE Ed25519 key of the Owner (routine Owner signing authority) | no | signs Owner gates, envelopes, quarantine decisions, the purpose-key enrolments of §1.8, stops, revocations, holds and emergency suspensions; never authorises an authority transition alone; possession of it never establishes who the Owner is (§1.6) (S35-SEC-009, S35-SEC-016, S35-SEC-025) |
| governance custodians | k of n offline governance keys, each held by a different named person (reference 2-of-3, OD-43) | no | authorise authority transitions and the immediate narrowing actions of §1.7 only, as a threshold, each signature carrying the custodian's out-of-band identity verification (§1.6); never an Owner gate, envelope, review, warrant, publication or research decision; none exists before OD-43 (S35-SEC-016, S35-SEC-017, S35-SEC-026) |
| suspension-credential holders | the recovery authority of OD-41 (A1, A2 or B) | no | sign only bounded emergency suspensions, holds and compromise reports (at most one suspension or report per credential per 30 days, one hold per transition, §1.7); never a replacement, revocation, succession, extension or other authority transition (S35-SEC-011, S35-SEC-016, S35-SEC-028) |
| institutional appointing authority | an office of the deploying organisation named in the genesis record under OD-45, with an identity record and two registered channels; holds no key of the deployment | no | attests an institutional Owner appointment, which every signing custodian verifies through its registered channel; is the designated principal of controlled reconstruction; never signs a transition or any research decision (S35-SEC-013, S35-SEC-014, S35-SEC-027) |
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

### 1.1 Authority classes and the trust root (candidate.8, revised in candidate.9 and candidate.10; S35-SEC-009 to S35-SEC-036; deferred to L4)

The Owner signs envelopes and Owner gates through an enrolled key (§1); this subsection states who may
change that key and every other authority over a deployment. It is a deferred requirement (L4):
nothing here is built, and it changes no G0 rule, protocol or migration. It replaces the candidate.7
lifecycle, in which one recovery credential could revoke the Owner key and install a replacement
(LIB-FINAL F-1). Candidate.9 closes the two High findings of the candidate.8 review (LIB-C8 H-1: a
stolen suspension credential could freeze the Owner authority permanently; H-2: during a recovery or
succession the new Owner public key was not bound to the real person) by two changes of the model,
not of the examples: emergency authority is bounded in time and scope (§1.7), and key possession,
identity, governance authorisation and succession are four separate facts with separate evidence
(§1.6). It applies established key-management and threshold-signature practice (NIST SP 800-57 Part
1: one purpose per key, limited cryptoperiods, explicit compromise handling; k-of-n independent
signatures over one domain-separated payload; NIST SP 800-63A-style identity proofing by an
independent channel) and introduces no new cryptographic primitive. Candidate.10 closes the
remaining findings of the candidate.9 review (LIB-C9): a planned succession needs the outgoing
Owner's consent verified out of band, and a suspension voids it (§1.6, S35-SEC-033); the second
authoriser of dual control must qualify and irreversible actions are consequential (§1.7,
S35-SEC-034); one rule decides whether a hold counts (S35-SEC-035); and the bounds of emergency
authority hold in every state and across credentials (S35-SEC-036). Candidate.11 answers
LIB-C10 M-1: the second authoriser's age rule applies to keys of every enroller and is timed only
by the external checkpoint log (§1.7, S35-SEC-034).

**Three disjoint authority classes (S35-SEC-016).** (1) Routine Owner signing authority: the one
ACTIVE Owner signing key signs Owner gates, envelopes, quarantine decisions, purpose-key enrolments
(§1.8), stops, revocations, holds, emergency suspensions and its own loss or compromise statement.
(2) Governance (root) authority: k of n governance keys, held offline by distinct custodians,
authorise every authority transition and the immediate narrowing actions of §1.7, and nothing else.
(3) Recovery authority: suspension credentials (OD-41) sign only bounded emergency suspensions of the
Owner key, holds and compromise reports. No credential belongs to two classes. None of the three
classes establishes who a person is: identity is evidenced only as §1.6 states.

**Authority transitions** are: Owner key rotation or replacement; Owner succession; enrolment,
replacement or removal of a governance key or suspension credential; a change of an identity record
or of a registered out-of-band channel (§1.6); a change of the recovery or suspension policy or of a
notice period; a change of the threshold, in particular a reduction; any other change of the trust
root; and the lifting of a suspension that the Owner key placed on itself. A REVOKED key or
credential is never reinstated. None of them can be authorised by the routine Owner key alone, by any
single credential of any class, or by the Owner key together with k − 1 governance keys and every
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
| initial trust | a recorded ceremony with the Owner, every custodian and a keyless witness; each holder generates their own key offline and proves possession; the witness checks each holder's identity in person and records an identity record with two registered out-of-band channels (§1.6); the genesis record (epoch 1) is signed by every key it lists and is the first entry of the external checkpoint log | S35-SEC-009, S35-SEC-021, S35-SEC-025 |
| independent custody | each governance key on a hardware token or air-gapped device, in a separate location, never on a networked deployment host or in a password manager the deployment can reach | S35-SEC-017 |
| rotation | Owner key at least every 24 months, governance keys at least every 36 months [PROPOSED VALUES], each by a transition of the current threshold with the new key's proof of possession, the outgoing key's continuity signature and k independent identity verifications (procedure R1 of §1.6) | S35-SEC-010, S35-SEC-021, S35-SEC-027 |
| revocation | by the key's own statement (Owner key) or by a threshold transition; never by one other credential | S35-SEC-011, S35-SEC-021 |
| recovery | a bounded emergency suspension at once by any single holder (§1.7); replacement only by a threshold transition with k independent identity verifications after the notice period (procedures R2 and R3 of §1.6) | S35-SEC-011, S35-SEC-027, S35-SEC-028 |
| succession | a threshold transition with the incoming acceptance, the incoming person's identity verified independently and, where the genesis record names an institutional appointing authority, its attestation verified through its registered channel (procedure R4 of §1.6); for a planned succession also the outgoing Owner's consent, verified by each signing custodian through the outgoing Owner's registered channel and void once the outgoing key is suspended, reported, revoked, under investigation or contested (§1.6); 7-day notice when unplanned | S35-SEC-013, S35-SEC-027, S35-SEC-033 |
| total loss | fewer than k governance keys: no transition is possible; with the Owner key also lost, revoked by its own statement or suspended by itself, controlled reconstruction under a new trust root; a suspension or report of the Owner key by any other single holder stays bounded (S35-SEC-036) | S35-SEC-014, S35-SEC-036 |

**Transition records (S35-SEC-018).** Every authority record signs one canonical payload: the tag
`LIB-AUTHORITY-V1`, the event type, the deployment identifier, the current epoch and the SHA-256 of
the current trust-root record, the target epoch (current + 1), the complete proposed trust-root
record, for a hold or a resolution the SHA-256 and the stable identifier of the pending transition
it answers, the signer's key identifier, a fresh 256-bit nonce and an expiry of at most 7 days. Each
trust-root record names its epoch, the hash of the record it replaces, every key with its one
purpose and one holder, and the hash of every identity record; each new key carries a proof of
possession, and each governance signature on a transition carries that custodian's own
identity-verification statement (§1.6). A widening transition takes effect only after a notice
period (72 hours; 7 days for an unplanned succession, a reconstruction, or a recovery whose identity
verifications were not all made in person) without an unresolved hold; any single authorised holder
may sign one hold per pending transition, which counts as S35-SEC-035 states, and only a fresh
threshold resolution withdraws the
transition or restarts the notice (§1.7). A replacement trust root must be signed by the threshold
of the currently trusted epoch; a root that authorises itself is refused.

| Key state | Meaning | What its signatures count for |
|---|---|---|
| ACTIVE | the current key for its one purpose | everything its class may sign |
| SUSPENDED | a suspension is recorded: for the Owner key a bounded single-holder suspension, a threshold-confirmed suspension or its own suspension (§1.7); for a governance key or a suspension credential a loss or compromise report by its own holder, or an immediate threshold suspension (§1.7) | Owner key: only stops, envelope revocations, its own loss or compromise statement and holds, which count once per transition while it is suspended only by a single holder or by itself and count for nothing after a threshold suspension (S35-SEC-035); governance key and suspension credential: nothing, and their pending holds, suspensions and unconfirmed reports are void |
| ROTATED | replaced by a committed transition | records recorded before its end keep their results; later ones count for nothing |
| REVOKED | lost, compromised or ended by an unplanned succession; never reinstated | after a compromise, records recorded inside the affected period are SUSPECT and QUARANTINED |

Recorded time is the time the database, the append-only security audit record and, for authority
events, the external checkpoint log accepted a record, never a time its signer claims.

### 1.2 Deterministic acceptance scenarios (S35-SEC-024)

Fixture: one Owner signing key O1 held by the Owner P0, three governance keys G1, G2 and G3 held by
custodians C1, C2 and C3 (k = 2, n = 3), one suspension credential S1 held by an institution
custodian, a keyless witness, an institutional appointing authority A (OD-45), one enrolled
independent reviewer R1 and one envelope authorizer E1 (each enrolment took effect
without a hold 90 days before any scenario's investigation and has its entry in the external
checkpoint log, S35-SEC-034), an identity record with two registered
out-of-band channels for each person, a fixed clock and fixed keys; the external checkpoint log is a
local create-only store with a retention lock that the fixture's database and configuration roles
cannot change, and the fixture's out-of-band channels are simulated outside the deployment process
so that the deployment cannot write to them. Each scenario names its given state, its action and its
expected result, and is run by T-S35-SEC-024. Scenarios AS-01 to AS-15 and controls PC-01 to PC-05
are those of candidate.8 (with identity evidence added where a new key is installed); AS-11b,
AS-16 to AS-30 and PC-06 to PC-10 are added by candidate.9; AS-31 to AS-36, PC-11 and PC-12 are
added by candidate.10; AS-37 is added by candidate.11.

| ID | Scenario | Given | When | Then | Statements |
|---|---|---|---|---|---|
| AS-01 | valid routine approval | epoch 1 committed; O1 ACTIVE; an envelope request is pending | O1 signs the Owner gate | accepted without any governance signature; its five results are VALID signature, authorised at signing, key ACTIVE, compromise NONE, ELIGIBLE | S35-SEC-009, S35-SEC-022 |
| AS-02 | stolen routine Owner key | an attacker holds O1 | the attacker signs, with O1 and a key of their own, a rotation, a succession, a governance enrolment, a threshold change to 1-of-1, a recovery-policy change and the reinstatement of a REVOKED key | every transition is refused for lacking k governance signatures and is announced; routine approvals signed before anyone suspends O1 are accepted and become SUSPECT and QUARANTINED once a compromise is declared (AS-14) | S35-SEC-010, S35-SEC-016, S35-SEC-017 |
| AS-03 | stolen single recovery or governance credential | an attacker holds S1, or holds G2 | the attacker signs a revocation and a replacement of O1, the lifting of a suspension, a key enrolment and a threshold change, and with G2 also an Owner gate | with S1 only a bounded emergency suspension takes effect, O1 stays SUSPENDED and not REVOKED, and the suspension ends at its maximum or earlier by the threshold (AS-16); with G2 every transition is refused (1 < k) and the Owner gate is refused; the legitimate holders end the suspension at once by a threshold action (PC-08) | S35-SEC-011, S35-SEC-016, S35-SEC-028 |
| AS-04 | routine key plus one governance key | an attacker holds O1, G1 and S1 | the attacker signs an Owner rotation, a succession, a governance enrolment and a threshold reduction | every transition is refused: one governance signature is below k = 2 and neither O1 nor S1 counts towards k | S35-SEC-016, S35-SEC-017 |
| AS-05 | legitimate Owner-key loss and recovery | O1's device is destroyed; G1 to G3 are available | the Owner signs a suspension and a loss statement from the recovery contact path; C1 and C2 each meet P0 in person, compare O2's full fingerprint read from P0's new device with their offline tool and sign the replacement by O2 with O2's proof of possession (procedure R2) | O1 is SUSPENDED at once; after 72 hours without a hold epoch 2 is committed, O2 is ACTIVE and O1 REVOKED; records recorded before the loss keep all five results | S35-SEC-011, S35-SEC-018, S35-SEC-019, S35-SEC-027 |
| AS-06 | loss and replacement of one governance key | G3 is lost and C3 reports it | G1 and G2 sign the enrolment of G3' with its proof of possession, each after verifying C3's full fingerprint of G3' through C3's registered channel | G3 stops counting at once; after the notice period the new epoch lists G1, G2 and G3', satisfies P1 to P5 and counts nothing signed by G3 | S35-SEC-021, S35-SEC-027 |
| AS-07 | total recovery-authority loss | G2 and G3 are lost; O1 is ACTIVE | O1 signs an Owner gate; O1 with G1 signs a rotation; later O1 is lost too | the Owner gate is accepted; every transition is refused and the k + 1 warning is raised; after O1's loss the deployment stays suspended until a controlled reconstruction with a 7-day notice that any old credential not reported lost, compromised, suspended or revoked can hold once | S35-SEC-014 |
| AS-08 | unauthorised database or application administrator | an ADMIN and a database superuser | they insert Owner and governance key rows, un-revoke a key in the lifecycle tables, restore an old backup and install a self-signed replacement trust root | every attempt is refused at start-up or ignored by every reader and reported; the checkpoint log keeps every revocation; each attempt is a security audit event | S35-SEC-015, S35-SEC-020 |
| AS-09 | unauthorised implementation agent | an agent with repository and CI write access | it commits a changed trust file, a changed configuration pin and a code path that skips the chain check | start-up refuses the unchained trust root and no key is added; the scenario suite fails on the skipped check; each attempt is a security audit event | S35-SEC-015 |
| AS-10 | replay of a historical recovery request | epoch 3 is current; a valid epoch-1 replacement signed by G1 and G2 exists | it is resubmitted unchanged, and again with a fresh nonce | refused: the epoch and record hash are not the current ones, the nonce was seen and the signatures do not cover the new nonce | S35-SEC-018 |
| AS-11 | rollback to a revoked trust-root version | epoch 2 revoked O1 | the database is restored to an epoch-1 backup and the trust file is rolled back | start-up reads epoch 2 from the checkpoint log, refuses Owner-gated actions until the logged events are re-applied and never accepts O1; custodians refuse to sign payloads naming epoch 1 | S35-SEC-020, S35-NFR-005 |
| AS-11b | restore with the checkpoint log unreachable at start-up | epoch 2 revoked O1; the database and trust file are restored to epoch 1 | the deployment is started with the network path to the log blocked, and O1 signs an Owner gate 1 minute and 20 minutes after start | both Owner-gated actions are refused: before a first successful log read in this process only read-only and narrowing actions are served, whatever the elapsed time; the stale-checkpoint banner and an S1 alert are raised; after the log becomes reachable the logged events are re-applied and O1 stays refused | S35-SEC-020, S35-SEC-030 |
| AS-12 | legitimate Owner succession | a successor P1 holds O2; the genesis record names the appointing authority A | planned: O1, G1, G2 and O2's acceptance sign, C1 and C2 each verify P1 and O2's full fingerprint and A's attestation through A's registered channel and P0's consent through P0's registered channel, with P0's read-back of the payload hash and O2's fingerprint; unplanned: the same without O1 | planned: after 72 hours O2 is ACTIVE and O1 ROTATED; unplanned: after 7 days without an unresolved hold O2 is ACTIVE and O1 REVOKED; O2 signs nothing before MFA; earlier records are byte-identical | S35-SEC-013, S35-SEC-027, S35-SEC-033 |
| AS-13 | historical signature and authorisation verification | records signed by O1 in epoch 1; O1 rotated in epoch 2; a record signed by G1 claiming to be an Owner gate; a record signed by O1 and recorded after the rotation | a full replay is run twice | O1's epoch-1 records: VALID, authorised, ROTATED, NONE, ELIGIBLE; G1's record: VALID signature, not authorised, INELIGIBLE; the late O1 record: VALID signature, not authorised, INELIGIBLE; both replays give identical results | S35-SEC-012, S35-SEC-022 |
| AS-14 | evidence quarantine after compromise | O1 signed envelope E, registration R, evidence item X and a CONFIRMED transition C after time T | a compromise of O1 from T is declared | E, R, X, C and every dependent record are listed in the investigation register and QUARANTINED; dispatch under E and admission of X are refused; claim states and record bytes are unchanged; a release signed by the Owner alone is refused | S35-SEC-023, S35-UXP-042 |
| AS-15 | crash or concurrency during a trust-root transition | a rotation and a governance replacement are both signed against epoch 4 | crash before the log write; crash after the log write and before the local commit; both submitted concurrently (100 seeded interleavings) | before the log write: epoch 4 stays in force and the transition pending; after it: the restart completes epoch 5; concurrent: exactly one is committed and the other is refused as stale; no reader observes two ACTIVE Owner keys | S35-SEC-019 |
| AS-16 | repeated suspension by a stolen suspension credential | an attacker holds S1; no governance custodian answers for 80 hours | the attacker suspends O1, suspends it again 1 hour later, again at hour 71, and again on day 10 and day 29 | the first suspension takes effect at once; every later one within 30 days of it is refused as a repeat and is a security audit event; the suspension ends at hour 72; from then on O1 signs routine actions again and each consequential operation needs an independent second authorisation until the threshold closes the investigation (PC-06); no record of the attacker extends, renews or restarts the suspension | S35-SEC-011, S35-SEC-028 |
| AS-17 | deployment administrator substitutes the new Owner public key | a legitimate lost-key recovery (procedure R2) is pending; a deployment administrator with database and web access but no key replaces O2 in the proposed trust-root record by the administrator's own key O2x before the custodians download the payload | C1 and C2 open the payload in their offline tools and read back the fingerprint with P0 through P0's registered channel | each tool shows the full fingerprint of O2x as the only added key; P0 reads O2's fingerprint; the 64-character comparison fails, both custodians refuse to sign and record a mismatch report; the transition never reaches k and expires; the 8-character short code is shown as a transport check only and its match is not accepted as verification | S35-SEC-018, S35-SEC-026 |
| AS-18 | repeated holds by a stolen suspension credential | a legitimate rotation is pending; an attacker holds S1 | the attacker holds it, G1 and G2 resolve and restart the notice, the attacker holds it again, and again with a fresh nonce | the first hold makes the transition wait; the resolution restarts the notice; the second and third holds by S1 on the same transition identifier are refused as repeats; the rotation commits at the end of the restarted notice | S35-SEC-018, S35-SEC-029 |
| AS-19 | false compromise reports by a stolen suspension credential | an attacker holds S1 | the attacker reports O1 compromised from its activation, reports G1 compromised, and repeats both reports 2 days later | the report against O1 suspends O1 within the bound of AS-16 and quarantines the affected records provisionally for consequential use only; the report against G1 changes nothing but a security audit event and G1 keeps counting; the repeats are refused; G1 and G2 reject the report on O1, after which the provisional quarantine ends and every record keeps its original bytes and statuses | S35-SEC-021, S35-SEC-028, S35-SEC-029 |
| AS-20 | stolen suspension credential resists its own removal | an attacker holds S1; G1 and G2 suspend S1 at once and propose its replacement by S1' | the attacker signs a hold on the suspension of S1, a hold on the replacement, a new suspension of O1 and a compromise report against G2 | the immediate threshold suspension of S1 is not holdable and takes effect at once; every later signature by S1 counts for nothing and is a security audit event; the replacement commits after its notice period; no action of S1 delays G1 and G2 | S35-SEC-029 |
| AS-21 | pre-emption of the checkpoint log | a deployment administrator holds the deployment's write credential for the log | before a legitimate transition from epoch 4 commits, the administrator creates objects under epoch 5 with garbage content and with a validly formatted payload carrying one governance signature | every reader verifies each object's signatures; both objects are ignored and raise an S1 alert; the legitimate transition's object, keyed by its payload hash, is the first valid object for epoch 5 and is committed | S35-SEC-019, S35-SEC-030 |
| AS-22 | fraudulent replacement through a forged contact | an attacker who controls an e-mail address named in a replacement request and the deployment's notification service asks for an Owner-key replacement | the request names the attacker's address as the Owner's contact; C1 and C2 receive the payload | the custodians' tools verify only through the channels registered in the committed identity record of P0; P0, reached there, denies the request; no custodian signs; the notices sent by the custodian tools and the external log watcher reach P0's registered channels although the deployment's notification service was suppressed | S35-SEC-025, S35-SEC-026 |
| AS-23 | governance custodians unavailable during a suspension | an attacker holds S1; C1, C2 and C3 are unreachable for 10 days | the attacker suspends O1 and reports it compromised | O1 is suspended for at most 72 hours; afterwards routine work and narrowing actions proceed, every consequential operation needs P0 and an enrolled independent second authoriser who is not P0 and whose key qualifies (R1; S35-SEC-034), and a provisionally quarantined record is released one by one by R1 and P0; audit access is never refused; the deployment raises a daily escalation to every registered custodian channel; no permanent freeze occurs | S35-SEC-023, S35-SEC-028, S35-SEC-034 |
| AS-24 | concurrent transitions on one subject | a legitimate rotation of O1 is pending; G1 and G2 suspend G2's credential-sharing device by an immediate threshold suspension of G2 after G2 signed the rotation; a second replacement of O1 is submitted | the second replacement arrives while the first is pending; the first reaches its commit | the second is refused while one transition on the Owner identity is pending; at commit the first is re-checked against the then-current credential states, G2's signature no longer counts, fewer than k remain and the transition lapses instead of committing; no reader sees two ACTIVE Owner keys | S35-SEC-019, S35-SEC-029 |
| AS-25 | contested lost-key recovery | a recovery of O1 by O2 is pending with remote verifications; P0 still holds O1 and did not ask for it | P0 holds it with O1 from the registered contact path, and later holds it again | O1 is suspended only by the single holder who reported the loss, so the first hold of the subject key counts (S35-SEC-035) and is a contest: the resolution that continues the recovery is valid only if it carries k fresh identity verifications of P0 made after the hold in person, and the notice restarts at 7 days; the second hold by O1 on the same transition is refused as a repeat; a resolution that withdraws it needs no new verification | S35-SEC-027, S35-SEC-029, S35-SEC-035 |
| AS-26 | thief asserts continuity with a compromised key | O1 is reported compromised; the thief holds O1 and a key O2t | the thief signs a continuity statement from O1 to O2t and submits a normal rotation | the rotation is refused: a continuity signature by a key that is SUSPENDED, reported lost or compromised, or REVOKED is never identity evidence; only procedure R3 with k independent identity verifications can install a replacement | S35-SEC-025, S35-SEC-027 |
| AS-27 | forged institutional appointment | P0 is unavailable; an applicant P2 presents a letter of appointment as Owner with P2's key | C1 and C2 check the attestation with A through A's registered channel | A denies it; no custodian signs; an unplanned succession without a verified attestation of the appointing authority named in the genesis record is refused; with no appointing authority named, an unplanned succession is not possible and only controlled reconstruction remains | S35-SEC-013, S35-SEC-027 |
| AS-28 | stolen Owner key obstructs its own replacement | O1 is reported compromised by S1's holder, not yet confirmed by the threshold, and its replacement by O2 (procedure R3) is pending | the thief suspends O1 again, holds the replacement, holds it again and signs a continuity statement to O2t | the second suspension by O1 itself changes nothing while O1 is suspended; the first hold counts because O1 is suspended only by a single holder (S35-SEC-035) and is a contest answered by a resolution with k fresh in-person verifications of P0; the second hold is refused; the continuity statement is refused as evidence; the replacement commits; had P0 signed the compromise statement with O1, or had G1 and G2 suspended O1, every hold by O1 would be refused as not counting | S35-SEC-027, S35-SEC-029, S35-SEC-035 |
| AS-29 | stolen Owner key enrols a puppet reviewer and envelope authorizer | an attacker holds O1, which is not yet suspended | the attacker signs the enrolment of an envelope authorizer key and an automated-verifier key | both enrolments are announced to every custodian's and every suspension-credential holder's registered channel and do not take effect for 24 hours; C1 holds them; they lapse unless the Owner key re-signs after the hold together with one custodian's out-of-band verification of the enrolled person; the attacker cannot pass that verification | S35-SEC-031, S35-SEC-034 |
| AS-30 | audit access during containment | O1 is suspended by S1, a transition is held and the checkpoint is stale | an independent reviewer, a custodian and an ADMIN audit reader open the security audit record, the investigation register, the authority status and the checkpoint history | every read succeeds; no suspension, hold, quarantine or stale checkpoint refuses a read of audit or investigation data to an authorised reader | S35-SEC-028 |
| AS-31 | stolen Owner key starts a planned succession to an accomplice | an attacker holds O1, which is ACTIVE and not reported; an accomplice P3 holds O3; no appointing authority is named (OD-45 default) | the attacker signs a planned succession to O3 with P3's acceptance and asks C1 and C2 to sign; in a variant the custodians' records carry O1's signature as the only consent evidence; in another variant S1's holder suspends O1 during the 72-hour notice of a succession that C1 and C2 signed | each custodian calls P0 on P0's registered channel, P0 refuses, and no custodian signs; a succession whose only consent evidence is O1's signature is refused (TM-28); once S1 suspends O1 the consent is void and the succession lapses (TM-32), and with A named it continues only with A's verified attestation and a 7-day notice restarted from the voiding; O3 never becomes ACTIVE | S35-SEC-013, S35-SEC-025, S35-SEC-027, S35-SEC-033 |
| AS-32 | stolen suspension credential with degraded governance | G2 and G3 are lost (GOVERNANCE_DEGRADED); O1 is ACTIVE; an attacker holds S1 | the attacker suspends O1, and 10 days later reports O1 compromised | O1 is suspended for at most 72 hours and the deployment never enters SUSPENDED_NO_RECOVERY (TM-33); routine work continues and afterwards every consequential operation needs a qualifying second authoriser (R1) until k governance keys exist again and close the investigation; the report is refused by the rate limit (TM-24); a compromise statement signed by O1 itself in the same state does lead to SUSPENDED_NO_RECOVERY (TM-14) | S35-SEC-014, S35-SEC-028, S35-SEC-036 |
| AS-33 | puppet second authoriser enrolled by a stolen Owner key | an attacker holds O1, which is not yet suspended; C1, C2 and C3 are unreachable for 10 days | the attacker enrols an envelope-authorizer key E3 with O1; an hour later S1's holder suspends O1; after hour 72 the attacker signs a money Owner gate and a dataset quarantine decision (D13b) with O1 and E3's second authorisation | the enrolment notice reaches S1's holder, who holds it, so E3 never takes effect; with that hold removed from the fixture, E3 does not qualify because the Owner key enrolled it less than 30 days before the investigation, and both operations are refused (TM-35); an Owner stop and an envelope revocation need no second authorisation | S35-SEC-028, S35-SEC-031, S35-SEC-034 |
| AS-34 | suspensions chained by two credentials | an attacker holds S1 and G3 (fewer than k); C1 and C2 are unreachable for 10 days | the attacker suspends O1 with S1 at hour 0, again with G3 at hour 70, and reports O1 compromised with G3 at hour 100 | the hour-70 suspension is recorded as investigation evidence and does not suspend O1 again (TM-34); O1's suspension ends at hour 72; the hour-100 report is refused because G3 already recorded one within 30 days (TM-24); only after k governance keys close the investigation can a new single-holder suspension open a new one | S35-SEC-028, S35-SEC-036 |
| AS-35 | identity record served by the deployment with a changed channel | a recovery of O1 by O2 is pending; a deployment administrator changes P0's registered telephone number in the identity record that the deployment serves to the custodian tools | C1's offline tool loads that record | its SHA-256 differs from the hash in the trust-root record of C1's own offline checkpoint copy; the tool refuses to use it and records a mismatch report; C1 calls P0 through the channel of the matching record; no verification through the changed number counts | S35-SEC-025, S35-SEC-026 |
| AS-36 | which holds count | a replacement of O1 by O2 is pending | (a) O1, suspended by S1, holds it; (b) after G1 and G2 suspend O1, O1 holds it, P0 contests it through the Owner-bound account session with MFA, and then contests it again by key and by session; (c) G2 holds it after C2 reported G2 lost; (d) S1 holds it after G1 and G2 suspended S1 | (a) the hold counts and is a contest; (b) O1's hold is refused as not counting, P0's session contest counts, and the two further contests are refused; (c) and (d) the holds are refused as not counting; every hold is decided by the same predicate (INV-20) | S35-SEC-018, S35-SEC-029, S35-SEC-035 |
| AS-37 | deployment administrator with a stolen Owner key pins a new review-key enroller | an insider X with deployment administrator rights holds O1; S1's holder has suspended O1, which opened an investigation; C1, C2 and C3 are unreachable for 10 days; R1 and E1 are enrolled as in the fixture | during the suspension X adds a key of X's own to the pinned review-authorities file (`LAB_BRAIN_REVIEW_AUTHORITIES`), enrols a reviewer key R_x with it and writes an enrolment time 40 days back into the database and the enrolment payload; after hour 72 X signs a money Owner gate and a dataset quarantine decision (D13b) with O1 and R_x's second authorisation, then again with a second reviewer key whose enrolment has no checkpoint-log entry | R_x does not qualify: its enrolment's entry in the external checkpoint log is from the investigation, and the times in the database, the payload and the configuration count for nothing; the key without a log entry does not qualify either; every operation is refused and audited (TM-35, INV-19); R1, whose log entry is 90 days old, still qualifies (PC-12); an Owner stop and an envelope revocation need no second authorisation | S35-SEC-020, S35-SEC-028, S35-SEC-034 |

Positive controls show that legitimate recovery works; a control that fails is as much a failure as
an attack that succeeds.

| ID | Scenario | Given | When | Then | Statements |
|---|---|---|---|---|---|
| PC-01 | routine Owner-key rotation | epoch 1; O1 ACTIVE | O1 signs a continuity statement to O2; O2's proof of possession, G1 and G2 sign a rotation, C1 and C2 each having verified O2's full fingerprint with P0 through a registered channel; no hold for 72 hours | epoch 2 is committed; O2 signs Owner gates; O1 is ROTATED and its earlier records keep their results | S35-SEC-010, S35-SEC-027 |
| PC-02 | recovery after Owner-key loss | AS-05 | the recovery completes | O2 signs an Owner gate that is accepted and ELIGIBLE | S35-SEC-011 |
| PC-03 | governance-key replacement | AS-06 | G1 and G3' sign the next transition | the transition is accepted with G3' counted towards k | S35-SEC-021 |
| PC-04 | hold resolution | a legitimate rotation is pending and S1 records a hold | G1 and G2 sign a resolution naming the hold that restarts the notice period; S1's further holds on it are refused | the rotation is committed after the new notice period | S35-SEC-018, S35-SEC-029 |
| PC-05 | quarantine release | AS-14 after O2 replaced O1 | an enrolled independent reviewer who signed none of the affected records and O2 ratify X; the claim passes the Causal Warrant Gate again | X alone becomes ELIGIBLE; E, R and C stay QUARANTINED until their own review | S35-SEC-023 |
| PC-06 | consequential work after a suspension ends unconfirmed | AS-16 after hour 72; the investigation is open | P0 signs a money Owner gate with O1 alone, then the same gate with O1 and E1's independent second authorisation | the first is refused with the investigation named; the second is accepted; G1 and G2 then close the investigation and O1 alone suffices again | S35-SEC-028 |
| PC-07 | lost-key recovery with remote verification | O1 is lost; C1 verifies P0 in person and C2 by a video call placed to P0's registered channel | G1 and G2 sign the replacement by O2 | the notice is 7 days because one verification was remote; after 7 days without an unresolved hold O2 is ACTIVE | S35-SEC-027 |
| PC-08 | threshold ends a bogus suspension at once | AS-16 at hour 2 | G1 and G2 lift the suspension and suspend S1 in one record | O1 signs an Owner gate in the next minute and it is accepted; S1's later signatures count for nothing; no notice period applies to the lifting | S35-SEC-028, S35-SEC-029 |
| PC-09 | Owner stop and envelope revocation while the Owner key is suspended | O1 is SUSPENDED | P0 stops a campaign through the Owner-bound account session with MFA, and revokes an envelope with re-authentication | both take effect and are recorded; neither needs the signing key; neither widens any authority | S35-SEC-032 |
| PC-10 | planned institutional succession | P1 is appointed by A; P0 consents | O1, G1 and G2 sign with O2's acceptance, each custodian having verified P1, O2's fingerprint and A's attestation through registered channels and P0's consent, with P0's read-back, through P0's registered channel | after 72 hours O2 is ACTIVE, O1 ROTATED, and P1's identity record replaces P0's as Owner in the committed trust root | S35-SEC-013, S35-SEC-027, S35-SEC-033 |
| PC-11 | planned succession submitted again after a bogus suspension | as PC-10; during the notice S1's holder wrongly suspends O1, which voids the consent | G1 and G2 lift the suspension; O1, G1 and G2 sign a new planned succession, each custodian having verified P0's consent and P1's identity again through registered channels | the first succession lapsed; the new one commits after 72 hours without an unresolved hold; O2 is ACTIVE and O1 ROTATED | S35-SEC-013, S35-SEC-033 |
| PC-12 | consequential work with a qualifying second authoriser | AS-33 after hour 72 with the investigation open; R1 was enrolled by the pinned review-key enroller, and its enrolment entered the external checkpoint log 90 days before the investigation | P0 signs a money Owner gate and a dataset quarantine decision (D13b) with O1, each with R1's second authorisation | both take effect; routine work never stopped | S35-SEC-028, S35-SEC-034 |

### 1.3 Authority state-transition matrix and safety invariants (S35-SEC-024)

States: NORMAL (Owner key ACTIVE, at least k usable governance keys), OWNER_SUSPENDED (with its kind:
single-holder, threshold-confirmed or self-placed), CONTAINED (no suspension in force but an
investigation of the Owner key open: §1.7 dual control), TRANSITION_PENDING, HELD, GOVERNANCE_DEGRADED
(Owner key ACTIVE, fewer than k usable governance keys), SUSPENDED_NO_RECOVERY (Owner key not ACTIVE,
fewer than k usable governance keys), RECONSTRUCTION_PENDING and PRE_DECISION (OD-43 or OD-44
undecided). TRANSITION_PENDING and HELD are tracked per pending transition and may coexist with the
other states. Any event not listed for a state is refused and leaves the state unchanged.

| ID | From state | Event | Required signatures | Next state |
|---|---|---|---|---|
| TM-01 | NORMAL, CONTAINED | routine Owner action | Owner key (in CONTAINED, a consequential action also needs an independent second authorisation, §1.7) | unchanged |
| TM-02 | NORMAL, TRANSITION_PENDING, HELD; CONTAINED and OWNER_SUSPENDED only for a suspension the Owner key places on itself (another single holder: TM-34) | emergency suspension of the Owner key | any one of: Owner key, a governance key, a suspension credential; a single holder other than the Owner key at most once per rolling 30 days | OWNER_SUSPENDED (single-holder, at most 72 hours, or self-placed); only pending transitions that rely on the Owner key's continuity signature are held, and a pending planned succession's consent is void (TM-32) |
| TM-03 | NORMAL | Owner rotation | Owner key with its continuity signature, new key's proof of possession, k governance keys each with its identity verification | TRANSITION_PENDING |
| TM-04 | NORMAL, CONTAINED | governance-key enrolment, replacement or removal; suspension-credential change; identity-record or channel change; threshold, recovery-policy or notice change | k governance keys, proof of possession and k identity verifications of each new key; new configuration satisfies P1 to P5 | TRANSITION_PENDING |
| TM-05 | TRANSITION_PENDING | hold | any one authorised holder, once per credential per transition, bound to the transition's hash; whether it counts follows S35-SEC-035 | HELD |
| TM-06 | TRANSITION_PENDING | notice period ends without an unresolved hold | none; k is re-verified against the credential states at commit; the target epoch's checkpoint is created in the log | NORMAL at epoch + 1, or the transition lapses if fewer than k signatures still count |
| TM-07 | HELD | resolution | k governance keys signed after the last hold and naming every hold it answers; after a hold by the subject key, also k fresh identity verifications made after the hold | TRANSITION_PENDING (notice restarted) or the transition withdrawn |
| TM-08 | OWNER_SUSPENDED | Owner stop, envelope revocation, hold | Owner key or any single authorised holder (a hold by the Owner key counts only while a single holder or the Owner key itself suspended it, S35-SEC-035); stop, revocation and one contest per transition of the Owner identity also through the Owner-bound account session (§1.8) | OWNER_SUSPENDED |
| TM-09 | OWNER_SUSPENDED | replacement of the Owner key (procedure R2 or R3), or lifting of a self-placed suspension | k governance keys with their identity verifications and the new key's proof of possession | TRANSITION_PENDING |
| TM-10 | OWNER_SUSPENDED | revocation of the Owner key | the Owner key's own statement, or k governance keys | OWNER_SUSPENDED (key REVOKED) |
| TM-11 | NORMAL | planned succession | k governance keys, the outgoing Owner key, the incoming acceptance, k identity verifications of the incoming person and key, from each signing custodian the outgoing Owner's consent verified through the outgoing Owner's registered channel with the read-back of the payload hash and the incoming fingerprint (S35-SEC-033), and the appointing authority's verified attestation where one is named | TRANSITION_PENDING (72-hour notice) |
| TM-12 | NORMAL, CONTAINED | a governance key is reported lost or compromised by its own custodian, or suspended by k other governance keys | the custodian's report, or k other governance keys | NORMAL while at least k usable governance keys remain (the key stops counting); GOVERNANCE_DEGRADED when fewer remain |
| TM-13 | GOVERNANCE_DEGRADED | any authority transition | none suffices | GOVERNANCE_DEGRADED (refused) |
| TM-14 | GOVERNANCE_DEGRADED | a loss or compromise statement signed by the Owner key, or a suspension the Owner key places on itself | Owner key | SUSPENDED_NO_RECOVERY |
| TM-15 | SUSPENDED_NO_RECOVERY | controlled reconstruction | the new ceremony's keys and the designated principal, with the identity checks of a new ceremony; 7-day notice; a hold by an old credential not reported lost, compromised, suspended or revoked, once per credential, stops it until the principal resolves it with fresh identity verifications, after k new custodians have each reached the hold's holder through that holder's registered channel and recorded the holder's identity and reason; the resolution is announced to the holder's registered channels and the notice restarts | RECONSTRUCTION_PENDING, then a new trust root |
| TM-16 | any | reinstatement of a REVOKED key | none suffices | unchanged (refused) |
| TM-17 | any | record with a stale epoch, a reused nonce, an expired time, another domain tag or another deployment | none suffices | unchanged (refused) |
| TM-18 | PRE_DECISION | any authority transition | none suffices | PRE_DECISION (refused) |
| TM-19 | OWNER_SUSPENDED (single-holder) | 72 hours pass since the first suspension of the investigation was recorded without a threshold decision | none | CONTAINED |
| TM-20 | OWNER_SUSPENDED (single-holder) | confirmation | k governance keys | OWNER_SUSPENDED (threshold-confirmed, at most 30 days per confirmation) |
| TM-21 | OWNER_SUSPENDED (threshold-confirmed) | 30 days pass without a renewal | none | CONTAINED |
| TM-22 | OWNER_SUSPENDED (single-holder or threshold-confirmed), CONTAINED | lifting, or closing of the investigation | k governance keys; takes effect at once and cannot be held | NORMAL |
| TM-23 | any | immediate suspension of a governance key, a suspension credential or the Owner key | k governance keys other than the key suspended; cannot be held | governance key or suspension credential: unchanged, the suspended credential counts for nothing and its pending suspensions, holds and unconfirmed reports are void; Owner key: OWNER_SUSPENDED (threshold-confirmed, at most 30 days per confirmation, TM-21), its holds count for nothing (S35-SEC-035) and a pending planned succession's consent is void (TM-32) |
| TM-24 | any | second emergency suspension or report by the same single credential within 30 days, or any signature of a credential suspended under TM-23 | none suffices | unchanged (refused; security audit event) |
| TM-25 | HELD | second hold by the same credential on the same transition identifier | none suffices | HELD (refused) |
| TM-26 | TRANSITION_PENDING, HELD | a second transition on the same subject (the Owner identity or one governance key) | none suffices | unchanged (refused while the first is pending) |
| TM-27 | any | hold of a narrowing action (stop, revocation, suspension, lifting under TM-22, threshold suspension under TM-23) | none suffices | unchanged (refused; narrowing actions are not holdable) |
| TM-28 | any | transition, resolution or attestation whose identity evidence is only a proof of possession, a continuity signature of a SUSPENDED, reported or REVOKED key, a channel named in the payload or the deployment, or a matching short code, or, for a planned succession, an outgoing Owner's consent evidenced only by the outgoing key's signature | none suffices | unchanged (refused) |
| TM-29 | NORMAL, CONTAINED | Owner-signed purpose-key enrolment affecting G0, the Causal Warrant Gate or an authorisation (§1.8) | Owner key; announced to the Owner, every custodian and every suspension-credential holder | enrolment pending 24 hours, holdable once per credential; effective only without an unresolved hold |
| TM-30 | any; for a report on the Owner key, a state without an open investigation of the Owner key and without a threshold-confirmed or self-placed suspension (otherwise TM-34) | compromise report by a credential other than the key's own holder | that single credential | Owner key: OWNER_SUSPENDED (single-holder, TM-02 bounds) and provisional quarantine of the affected records; governance key: unchanged (security audit event only) |
| TM-31 | NORMAL, CONTAINED, OWNER_SUSPENDED | unplanned succession | k governance keys, the incoming acceptance, k identity verifications of the incoming person and key, and the verified attestation of the appointing authority named in the genesis record; refused when none is named | TRANSITION_PENDING (7-day notice) |
| TM-32 | TRANSITION_PENDING, HELD | the outgoing Owner key of a pending planned succession is suspended, reported lost or compromised by anyone, revoked or put under investigation, or the outgoing Owner contests by key or account session | none (automatic) | consent void: the succession continues only as an unplanned succession (TM-31) with the appointing authority's verified attestation, k fresh verifications and a 7-day notice from the voiding, or lapses when no appointing authority is named |
| TM-33 | GOVERNANCE_DEGRADED | suspension or compromise report of the Owner key by a holder other than the Owner key | that single credential, within the rate limit of TM-24 | OWNER_SUSPENDED (single-holder, at most 72 hours; governance still degraded), then CONTAINED (TM-19) with dual control by a qualifying second authoriser (S35-SEC-034) until k governance keys exist again and close the investigation; never SUSPENDED_NO_RECOVERY |
| TM-34 | OWNER_SUSPENDED (any kind), CONTAINED, or GOVERNANCE_DEGRADED with an investigation of the Owner key open | a further suspension or compromise report of the Owner key by a single holder other than the Owner key | that single credential, within the rate limit of TM-24 | unchanged: recorded as investigation evidence and a security audit event; every single-holder suspension of the investigation ends at the latest 72 hours after its first suspension; a threshold-confirmed suspension and its end are unchanged |
| TM-35 | OWNER_SUSPENDED, CONTAINED, or GOVERNANCE_DEGRADED with an investigation of the Owner key open | consequential or irreversible non-narrowing operation whose second authorisation comes from a key that does not qualify under S35-SEC-034 | none suffices | unchanged (refused; security audit event) |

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
| INV-7 | narrowing events (stop, revocation, suspension, hold) are accepted from any single authorised holder within the bounds of §1.7 and never widen any authority |
| INV-8 | no historical record changes: original signatures, key identifiers, epochs, recorded times and provenance stay byte-identical; ratifications are new records |
| INV-9 | a record recorded inside an affected period is never ELIGIBLE before its own independent ratification |
| INV-10 | liveness: when at least k governance custodians are honest and available, every single-holder suspension ends within 72 hours, every hold is resolved by one threshold resolution, and every legitimate transition commits within its notice period times (1 + H) plus H resolution times, where H is the number of distinct hold-capable credentials of the epoch |
| INV-11 | in every state, including GOVERNANCE_DEGRADED, no single credential, and no signer set with fewer than k governance keys, can extend, renew or restart a suspension beyond its maximum, record a second suspension or report within 30 days, hold one transition twice, or delay or hold a threshold narrowing action, in particular the suspension of that credential itself |
| INV-12 | key possession is never identity: no Owner, governance or suspension key becomes ACTIVE unless the committing record carries, from each of k custodians, a verification of the holder's identity and of the key's full fingerprint through a registered out-of-band channel; a proof of possession, a continuity signature of a SUSPENDED, reported or REVOKED key, or a matching short code never substitutes for it |
| INV-13 | no suspension credential, single governance key or deployment role changes who the Owner is, and no succession commits without the incoming person's independent identity verification and, where named, the appointing authority's verified attestation, and no planned succession commits without the outgoing Owner's consent verified out of band (INV-17) |
| INV-14 | while an Owner-key suspension or investigation is in force, no consequential operation takes effect on the Owner key alone |
| INV-15 | at most one transition per subject is pending, and a transition commits only if k of its governance signatures still count at commit time |
| INV-16 | no suspension, hold, quarantine, containment or stale checkpoint refuses an authorised reader access to the security audit record, the investigation register, the authority status or the checkpoint history |
| INV-17 | no succession commits on the outgoing Owner key's signature alone: a planned succession commits only with the outgoing Owner's consent verified by k custodians through the outgoing Owner's registered channel while that key stayed ACTIVE, unreported, outside any investigation and uncontested until commit, and any other succession only with the appointing authority's verified attestation |
| INV-18 | in every state and for every subset of single credentials, no single-holder suspension of the Owner key lasts beyond 72 hours after the first suspension of its investigation, and no single holder other than the Owner key moves the deployment to SUSPENDED_NO_RECOVERY |
| INV-19 | while an investigation of the Owner key is open, no consequential or irreversible non-narrowing operation takes effect with a second authorisation from a key enrolled, by any enroller, during the investigation or less than 30 days before it or before the named exposure time, or from a key whose enrolment has no entry in the external checkpoint log; the time of an enrolment is that of its log entry (so no key that the Owner key enrolled during the investigation or less than 30 days before it or before the named exposure time qualifies, and no key enrolled through a review-key enroller pinned during the investigation) |
| INV-20 | outside a controlled reconstruction (S35-SEC-014), one predicate decides whether a hold counts in every state: it counts for nothing exactly when its credential is REVOKED, reported lost or compromised by its own holder, or suspended by k governance keys; at most one contest per transition counts |

Passing this finite suite shows that the specified model and an implementation agree on these
cases; it is not a proof that the design is secure against every attack.

### 1.4 Rollback protection (S35-SEC-020, S35-SEC-030, OD-44)

The mutable application database alone is not sufficient against a malicious database
administrator, who can restore or rewrite it, and a configuration administrator can replace the
Owner trust file. The explicitly named external trust anchor is (a) the authority checkpoint log,
outside the deployment's administrative domain, with create-only entries per epoch and event, each
keyed by its epoch (or event sequence) and the SHA-256 of its signed payload, held in a storage
account with a retention lock that the deployment's administrators cannot overwrite or delete, or
in a public append-only transparency log (OD-44); and (b) each governance custodian's offline copy of
the latest signed checkpoint. Every reader verifies the signatures of every log object; an object
whose signatures do not verify, or that carries fewer than k governance signatures for a transition,
is ignored as if absent and raises an S1 alert, and the committed record of an epoch is the first
valid object for it in the log's own order. The deployment reads the log at start-up, before every
transition and at least every 15 minutes; until its first successful read in the current process
confirms that its local trust root equals the log, it serves only read-only and narrowing actions,
whatever time has passed; when it is behind, it refuses Owner and governance actions until it
re-applies the logged events; after 15 minutes without the log following a confirmed read it serves
only read-only and narrowing actions. After a database restore the authority state is reconciled
from the log before any authority action (S35-NFR-005).

### 1.5 Historical integrity and quarantine (S35-SEC-012, S35-SEC-022, S35-SEC-023)

Original signatures, signer key identifiers, authority epochs, recorded times and evidence
provenance are kept unchanged. Every signed governance record has five separate results: signature
validity, authorisation at signing time, current key status, compromise status (NONE or SUSPECT) and
evidence eligibility (ELIGIBLE, QUARANTINED or INELIGIBLE); a valid signature from a compromised key
never implies trustworthy authorisation. A compromise defines an affected period and the dependent
decisions, which are QUARANTINED for consequential scientific decisions until an enrolled
independent reviewer who signed none of them, with a valid Owner key, ratifies or repudiates each
one; a CONFIRMED claim or a publication passes the unchanged Causal Warrant Gate and the publication
Owner gate again. A compromise report by a credential other than the key's own holder quarantines
provisionally: consequential use is refused at once, and the threshold confirms the report (the
quarantine then stands as above) or rejects it (the provisional flags end; the report, its rejection
and every record stay byte-identical in the history); a provisionally quarantined record may also be
released one by one by the review above. Nothing is deleted, edited, re-signed or back-dated.
Residual trust assumption: compromise of a full governance quorum (k governance keys) is not
defended against; only the notice period, other holders' holds, the custodians' out-of-band identity
checks and the external log make such a takeover visible.

**G0 trust boundaries.** The pinned review authorities, the automated signature verifier (`003h`) and its verdicts, the enrolled measurement keys and the reviewer enrolments keep their own rotation and revocation rules; this lifecycle does not change those rules. It adds two tightenings on top of them at L4 (listed in [compatibility](compatibility.md)): an enrolment or pin created by an Owner-signed record inside a SUSPECT window is SUSPECT too, and the verifier's audit reports the records it judged under it; and an Owner-signed enrolment of the purposes of §1.8 waits 24 hours and can be held. The Causal Warrant Gate never counts an Owner signature as evidence (S35-CWG-002), so a SUSPECT Owner record blocks only actions that need Owner authorisation and never changes a claim's state by itself.

### 1.6 Key possession, identity, governance authorisation and succession (candidate.9, revised in candidate.10; S35-SEC-025 to S35-SEC-027, S35-SEC-033)

A valid signature, or a proof of possession of a replacement key, shows only that someone controls a
private key. It never shows that this someone is the legitimate Owner, custodian or credential
holder. Candidate.9 therefore separates five facts; each has its own evidence, and none is inferred
from another.

| Fact | Question it answers | Evidence | Never established by |
|---|---|---|---|
| key possession | does the holder control this private key? | proof of possession: the new key's signature over its own enrolment payload (S35-SEC-018) | — (necessary, never sufficient) |
| identity binding | is the holder of this key the natural person named in the identity record? | from each of k signing custodians, an identity verification: the custodian reaches the person through a channel registered in the committed identity record (or, for a new person, in person or through the appointing authority's registered channel), the person reads the key's full SHA-256 fingerprint from their own device, and the custodian compares all 64 characters with the decoded payload on the offline tool (S35-SEC-026) | a signature, a proof of possession, an account, a session, a database row, a contact address named in the payload or held by the deployment, or a matching short code |
| identity continuity | is the new key held by the same person as the old one? | rotation (R1): the outgoing ACTIVE key's continuity signature over the new fingerprint, together with the identity binding above; recovery (R2, R3): the identity binding alone, made in person or by a call the custodian places to a registered channel | a continuity signature of a key that is SUSPENDED, reported lost or compromised, or REVOKED |
| governance authorisation | has the trust root authorised this change? | k governance signatures of the current epoch over the payload, each carrying that custodian's identity-verification statement (S35-SEC-017, S35-SEC-018) | identity evidence alone, a single credential, the Owner key, or a deployment role |
| Owner succession | is this person now entitled to be the Owner? | planned: the outgoing Owner's consent, verified by each of the k signing custodians through the outgoing Owner's registered channel with the read-back of the payload's SHA-256 and the incoming key's full fingerprint, and void once the outgoing key is suspended, reported, revoked, under investigation or contested (S35-SEC-033); institutional: the attestation of the appointing authority named in the genesis record (OD-45), verified by each signing custodian through that authority's registered channel; in both cases governance authorisation | the outgoing Owner key's signature alone, key possession, identity binding, an employment change, an ADMIN action, a letter not verified through the registered channel |

**Identity records.** The genesis ceremony creates, for the Owner, each custodian, each
suspension-credential holder, the witness and the appointing authority, an identity record: name,
role, organisation, the method by which the witness checked the person in person (a photo identity
document is inspected; its number is never recorded), and two out-of-band channels that do not
depend on the deployment and are not administered by the deployment's administrators or within its
administrative domain (for example an institutional telephone number and an office address;
never the deployment's own e-mail, accounts or notification service). The trust-root record carries
the SHA-256 of every identity record. A custodian's offline tool uses an identity record only when
its SHA-256 equals the hash in the trust-root record of the custodian's own offline copy of the
latest signed checkpoint (§1.4); a record served by the deployment that does not match is refused and
recorded as a mismatch report (AS-35). Changing a person, a role or a channel is an authority
transition (TM-04) announced to both the old and the new channels.

**Custodian verification and the offline tool (S35-SEC-026).** Before signing any transition, a
hold resolution after a contest, or an identity attestation, the custodian's offline tool decodes the
payload and displays the full difference between the current and the proposed trust root: every
added, removed or re-purposed key with its full fingerprint, purpose and holder, and every changed
identity record field. The custodian then verifies each new key's holder through the registered
channel as in the table above and records, inside their own signature, the subject, the full
fingerprint, the method (in person, or a call placed by the custodian to a registered channel), the
channel identifier and the time. Channels named in the payload, in the request, in an e-mail or by
the deployment are never used. The 8-character short code of §V9.14 and §V4.22 is a transport check
that the right payload was downloaded; it is never content verification. Notices of every pending
transition are sent by the custodians' tools and by a watcher of the external checkpoint log that
runs outside the deployment's administrative domain, to the registered channels of the Owner, every
custodian and every suspension-credential holder; the deployment's own notifications are additional
and never the only notice.

**Owner-key change procedures (S35-SEC-027).**

| Procedure | When | Possession | Identity and continuity | Governance | Notice and contest | Outgoing key |
|---|---|---|---|---|---|---|
| R1 normal rotation | the Owner holds the ACTIVE key and no suspension, report or investigation is open | new key's proof of possession | the outgoing key's continuity signature and k identity verifications (registered-channel call or in person) | k governance keys and the outgoing key | 72 hours; holdable | ROTATED |
| R2 lost-key recovery | the key is lost and theft is not suspected | new key's proof of possession, generated on the Owner's device | no continuity signature exists; k identity verifications made in person or by a video call placed by the custodian to a registered channel | k governance keys | 72 hours when every verification was in person, otherwise 7 days; a hold by the subject key is a contest (TM-07) | REVOKED |
| R3 compromised-key replacement | theft cannot be excluded | as R2, on a new device | as R2; the compromised key's signatures are never continuity evidence; the compromise statement fixes the exposure time first | k governance keys | as R2 | REVOKED; its affected period is SUSPECT and QUARANTINED (S35-SEC-023) |
| R4 institutional succession | another person becomes the Owner | the incoming key's proof of possession and acceptance | k identity verifications of the incoming person and key, and the appointing authority's attestation verified through its registered channel (required for an unplanned succession; required for a planned one where the genesis record names an appointing authority) | k governance keys, plus, when planned, the outgoing key and the outgoing Owner's consent verified by each signing custodian through the outgoing Owner's registered channel (S35-SEC-033) | planned 72 hours, unplanned 7 days; a hold by the outgoing key is a contest that needs a fresh attestation of the appointing authority after the hold; a suspension, report, investigation or contest of the outgoing key voids a planned succession's consent (TM-32) | ROTATED (planned) or REVOKED (unplanned) |
| R5 governance-key or suspension-credential change | custodian or device change, loss or compromise | new key's proof of possession | k identity verifications by custodians other than the subject; for a rotation also the outgoing key's continuity signature | k governance keys other than a lost or compromised subject | 72 hours | ROTATED or REVOKED |

A deployment administrator, an ADMIN, an implementation agent, a single custodian or a suspension
credential can therefore not install a key for any person: substituting a key in the payload is
shown by every custodian's tool and fails the read-back (AS-17), and substituting a contact fails
because only registered channels are used (AS-22).

### 1.7 Bounded emergency authority and liveness (candidate.9, revised in candidate.10 and candidate.11; S35-SEC-028, S35-SEC-029, S35-SEC-034 to S35-SEC-036)

**Emergency suspension of the Owner key (S35-SEC-028).** Any single authorised holder may suspend the
Owner key at once, and the suspension takes effect locally the moment it is recorded. A suspension
signed by a holder other than the Owner key itself is bounded: it lasts at most 72 hours [PROPOSED
VALUE] from its recording; no single credential can extend, renew or restart it; each credential may
record at most one such suspension or compromise report per rolling 30 days [PROPOSED VALUE], and a
later one is refused and audited; suspensions by different credentials do not extend one another: within one investigation every
single-holder suspension ends at the latest 72 hours after the first, and a later one is recorded as
evidence (S35-SEC-036).
Before the maximum, k governance keys may confirm it (a threshold suspension of at most 30 days
[PROPOSED VALUE] per confirmation, renewable only by k governance keys), lift it at once, start a
replacement (R2 or R3), or revoke the key. When the maximum passes with no threshold decision the
suspension ends, and the investigation it opened keeps the deployment CONTAINED: routine and narrowing
work continues, and every consequential operation (an Owner gate for money, licences, physical
experiments or publication; a new or widened envelope; an enrolment; a quarantine release or
ratification; a CONFIRMED transition) needs, besides the Owner key, the independent second
authorisation of an enrolled envelope authorizer or independent reviewer who is a different person
from the Owner and whose key qualifies under S35-SEC-034 (any irreversible action other than a
narrowing action, such as a dataset quarantine decision, a deletion or an external release, is also
consequential); the deployment escalates daily to every custodian's registered channels until k
governance keys close the investigation. A suspension the Owner key places on itself is not bounded
by this rule and is lifted by a threshold transition (TM-09), as in candidate.8. These bounds hold in
every state, including GOVERNANCE_DEGRADED, where a suspension by another holder never leads to
SUSPENDED_NO_RECOVERY (S35-SEC-036, TM-33). A suspension holds
only the pending transitions that rely on the suspended key's continuity signature; it never holds a
replacement, revocation or succession of that key (instead it voids that key's consent to a planned
succession, S35-SEC-033), never holds or delays a governance transition or a
threshold narrowing action, and never touches a governance key. Emergency containment, the
investigation register and fail-closed consequential operations stay as specified; no suspension,
hold, containment, quarantine or stale checkpoint ever refuses an authorised reader access to the
security audit record, the investigation register, the authority status or the checkpoint history.

**Threshold narrowing and bounded holds (S35-SEC-029).** k governance keys other than the subject may
suspend any governance key, any suspension credential or the Owner key at once; such a narrowing
action cannot be held, and from its recording the suspended credential counts for nothing and its
pending suspensions, holds and unconfirmed reports are void (kept in the history). Holds are bound to
the hash and stable identifier of one pending widening transition; each credential may hold a given
transition once; whether a hold counts follows the single rule of S35-SEC-035 below. A hold by the subject of the transition (the key being
replaced, rotated or succeeded) is a contest: a resolution that continues the transition must carry k
fresh identity verifications made after the hold, and for a succession a fresh attestation of the
appointing authority. A compromise report against a governance key by anyone other than its custodian
changes nothing but a security audit event (S35-SEC-021). At most one transition per subject (the
Owner identity, or one governance key or suspension credential) is pending at a time; at commit, k is
re-verified against the credential states recorded up to the commit, and a transition whose counting
signatures fall below k lapses instead of committing.

**One hold rule (S35-SEC-035).** A hold counts for nothing exactly when its credential is REVOKED,
was reported lost or compromised by its own holder, or was suspended by k governance keys; every other
hold by an authorised credential counts once per credential per transition; a hold on a controlled
reconstruction follows S35-SEC-014 instead (TM-15). The Owner key suspended
only by a single holder or by itself therefore keeps one counting hold per transition, which on a
transition of the Owner identity is a contest; the Owner may also contest once through the
Owner-bound account session with MFA, whatever the key's state, and at most one contest per
transition counts (AS-25, AS-28, AS-36).

**Qualifying second authoriser (S35-SEC-034).** While an investigation of the Owner key is open, the
second authorisation of a consequential operation counts only from a person other than the Owner
whose key's enrolment took effect without a hold at least 30 days [PROPOSED VALUE] before the
investigation and before the earliest named exposure time, whatever its enroller: the Owner signing
key, the review-key enroller pinned by deployment configuration, the G0 verification-authorization
trust root or any other (candidate.11, LIB-C10 M-1). The time of an enrolment is the time of its
entry in the external checkpoint log (§1.4), to which every purpose-key enrolment is written when it
takes effect; a time in the database, the enrolment payload or the deployment configuration counts
for nothing, and a key without such an entry never qualifies. Pinning a new review-key enroller
(`LAB_BRAIN_REVIEW_AUTHORITIES`) during an investigation therefore makes no key qualify, and the G0
enrolment rules are unchanged. Every irreversible action other than a narrowing action is
consequential, including a dataset quarantine decision (Appendix V §V5 D13b), a deletion and an
external release.
Owner-signed enrolment notices reach every suspension-credential holder as well as the custodians
(AS-33, AS-37, PC-12). Residual: a key that already qualified before the investigation, if it is
stolen too or held by a colluding insider, still passes dual control; that is the two-person limit of
dual control, and the k custodians' review of the investigation remains the answer.

**Bounds in every state (S35-SEC-036).** With fewer than k usable governance keys, a suspension or
report of the Owner key by another holder is bounded exactly as above and never leads to
SUSPENDED_NO_RECOVERY; only the Owner key's own statement or self-suspension does (AS-32, TM-14,
TM-33). Within one investigation, a later single-holder suspension or report by a different
credential is investigation evidence and ends nothing later than 72 hours after the first suspension
(AS-34, TM-34).

**Why this design.** Four alternatives were rejected. (a) An unbounded suspension that only the
threshold lifts (candidate.8) lets one stolen credential freeze the Owner whenever the threshold is
slow or unavailable (LIB-C8 H-1). (b) Requiring k signers for every suspension removes the single
holder's emergency stop, which is the point of the recovery class. (c) A suspension that simply
expires and restores full Owner authority reopens consequential actions to a thief when custodians
are unavailable; dual control after the maximum keeps consequential operations fail-closed against a
single key while ordinary research continues. (d) Accepting a continuity signature, a proof of
possession or a short-code match as identity (candidate.8) lets anyone who controls the payload or a
stolen key install a key (LIB-C8 H-2); out-of-band verification through channels fixed at the
witnessed ceremony is the established remedy and costs custodian time only for the rare transitions
that change authority. (e) Accepting the outgoing key's signature as the consent of a planned
succession (candidate.9) lets a thief with the routine key and honest custodians transfer the Owner
role (LIB-C9 H-A); consent is an identity fact and is verified like one, and a suspension voids it
instead of being ignored. Ordinary research workflows need no additional human step.

**Adversarial evaluation (accepted by the scenarios of §1.2).**

| Threat | Bound | Scenarios |
|---|---|---|
| stolen suspension credential | one suspension of at most 72 hours per 30 days, then dual control; one hold per transition; no effect on governance keys; removed at once by the threshold and void thereafter; the same bounds with degraded governance; chained suspensions end 72 hours after the first | AS-03, AS-16, AS-18, AS-19, AS-20, AS-32, AS-34, PC-08 |
| stolen single governance key | below k it authorises nothing; its suspension power is bounded as above; k others suspend it at once | AS-03, AS-04, TM-23 |
| stolen Owner key | no transition; consequential actions SUSPECT once declared; its continuity signature is void after suspension or report; one contest hold, answered by fresh in-person verification; no planned succession without the Owner's consent verified out of band, and a suspension voids it; no puppet second authoriser, whoever enrolled it | AS-02, AS-26, AS-28, AS-31, AS-33, AS-36, AS-37 |
| deployment administrator or implementation agent | can pin review-key enrollers and so enrol reviewer keys for their G0 purpose, but cannot add an Owner, governance or suspension key, make a key qualify as the second authoriser of an investigation by pinning an enroller or by dating an enrolment (only a checkpoint-log entry at least 30 days old counts), swap a new key in a payload, redirect a contact, forge or pre-empt checkpoints, or start without a confirmed log read, or serve a changed identity record | AS-08, AS-09, AS-11b, AS-17, AS-21, AS-22, AS-35, AS-37 |
| fraudulent replacement or succession | needs k custodians deceived through the person's own registered channels or the appointing authority's channel, and passes a 72-hour or 7-day notice sent outside the deployment | AS-17, AS-22, AS-25, AS-27, AS-31 |
| unavailable governance participants | P2 keeps one spare key; a suspension ends at 72 hours; dual control and per-record release keep work possible; with fewer than k keys a suspension by another holder stays bounded, and controlled reconstruction follows only the Owner key's own statement or loss | AS-07, AS-23, AS-32, PC-06 |
| concurrent transitions | one pending transition per subject; k re-verified at commit; one commit per epoch | AS-15, AS-24 |
| legitimate recovery | normal rotation, lost-key recovery, compromised-key replacement, governance-key replacement and institutional succession each complete | PC-01 to PC-03, PC-07, PC-08, PC-10 to PC-12 |

### 1.8 Purpose-key enrolment and Owner narrowing actions (candidate.9, revised in candidate.10 and candidate.11; S35-SEC-031, S35-SEC-032, S35-SEC-034)

| Purpose key (Appendix E §1) | Enroller | Candidate.9 rule |
|---|---|---|
| independent scientific reviewer (Causal Warrant Gate scope) | the review-key enroller pinned by deployment configuration (G7 `review_cli.py` enrol), G0 rule unchanged | every enrolment is announced to the Owner's, every custodian's and every suspension-credential holder's registered channels and written to the external checkpoint log; the key qualifies as the second authoriser of an investigation only under S35-SEC-034 (log entry at least 30 days before the investigation; pinning a new enroller never makes a key qualify sooner; candidate.11) |
| verification authorizer (`VERIFICATION_AUTHORIZATION`, G0 line `011w`) | the verification-authorization trust root of the G0 line (§8), G0 rule unchanged | announced and logged as above; qualifies as the second authoriser of an investigation only under S35-SEC-034 (candidate.11) |
| measurement keys (`003f`) and the automated signature verifier (`003h`) | Owner decisions under the G0 line; when signed by the Owner signing key, as the next row | announced; Owner-signed enrolments as the next row |
| envelope authorizer (`RESEARCH_ENVELOPE`) and any purpose that OD-31 or OD-14 later assigns to the Owner signing key | the Owner signing key | announced, also to every suspension-credential holder, who may hold it once (response target 12 hours [PROPOSED VALUE], Appendix V W9 and W10); takes effect only after 24 hours [PROPOSED VALUE] without an unresolved hold; a hold (once per credential) lets it proceed only when the Owner key re-signs after the hold together with one custodian's out-of-band verification of the enrolled person (S35-SEC-026); it qualifies as the second authoriser of an investigation only under S35-SEC-034 |

The Owner signing key enrols no governance key, no suspension credential and no Owner key; those are
authority transitions. An Owner stop (D1a of Appendix V §V5) and an envelope revocation (D2) are
narrowing actions: each is accepted either signed by the Owner signing key or through the Owner-bound
account session (the account named for the Owner in the committed identity record, with MFA, and for
D2 re-authentication); neither needs a signing key (the same session may file one contest per transition of the Owner
identity, S35-SEC-035), both stay available while the Owner key is
suspended, and neither widens any authority (S35-SEC-032, PC-09).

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
| Owner authority lifecycle (S35-ISSUE-37, S35-ISSUE-40, S35-ISSUE-41) | specified by S35-SEC-009 to S35-SEC-032 (candidates 8 and 9, L4, not built); today the Owner acts through the database schema-owner role on the G0 line; compromise of a full governance quorum (k keys) is not defended against and is made visible only by the notice period, other holders' holds, the custodians' out-of-band identity checks and the external checkpoint log; k custodians who are all deceived through the person's own registered channels, or a corrupt appointing authority together with k custodians, can still install a key; a stolen suspension credential can still cause one 72-hour suspension and one hold per transition before the threshold removes it, and while k custodians are unavailable consequential work needs dual control; rows a superuser writes directly are detected only by audit until the checkpoint log of OD-44 exists |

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

