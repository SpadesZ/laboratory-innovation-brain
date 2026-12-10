# Independent benchmark: custody and independence protocol

**Status: protocol proposal for Owner approval, prepared by the implementation side (round 7). No
independent author or evaluator has been named; no case has been written under it.**
`READY_FOR_REAL_RESEARCH` stays false; G0 and G-D stay NOT PASSED. Nothing here changes the frozen
round-6 kit, the kit-v2 work in progress, `ACTIVE_SPEC.yaml` or `docs/spec/`.

Companion documents: the author's brief
[`independent-benchmark-authoring-brief.md`](independent-benchmark-authoring-brief.md); the
evaluation protocol [`discovery-independent-evaluation-protocol.md`](discovery-independent-evaluation-protocol.md)
(§1-§2 roles and timeline, §12-§14 the kit, the runbook and the round-5 key disclosure).
Author-side tooling: [`benchmarks/discovery_independent/authoring/`](../../benchmarks/discovery_independent/authoring/).

---

## 1. Why this document exists

The only sealed set so far (round 5, 58 cases) was written by an AI model of the same family as the
system's developers, in a session briefed by the implementation side, and its decryption key was
later displayed in the lead implementation session. Neither is genuine independence. This document
says how to obtain a benchmark whose truth **the implementation side never sees, never holds a key
to, and cannot influence after seeing anything**, and how anyone can later check that this held.

**Same-model-family AI authorship is not independence.** A case set written by an AI model of the
developers' family, or by any AI session the implementation team runs or briefs, shares the
developers' priors and can share their blind spots; it is at best *procedurally* separated. Such a
set may be used for engineering and exploration, never as the independent benchmark of this
protocol.

## 2. Roles

| Role | Who | Holds | Must not |
|---|---|---|---|
| **Owner (O)** | the project owner | the decision; the contracts; the published commitments; the attestations; never the cases | pass any case content, key or per-case output to the implementation team before the results are published; route the key through any implementation channel or session |
| **Independent author (W)** | a domain expert or institution outside the implementation team and its organisation, chosen and paid by O; at least two for a formal claim | the cases, salts and rationale (private folder); the key file in key-file mode, until handed to V | receive LIB code, arms, grammar, development worlds, the public example, round-5 cases or results (brief §7); talk to the implementation team about the cases; change a case after the commitments are published |
| **Independent evaluator (V)** | a person or institution outside the implementation team, different from every W, chosen and paid by O | the private RSA key (public-key mode) or the key file; the decrypted cases on V's own machine; the run outputs until publication | let the implementation team or arm operators reach the decrypted material; re-run selectively; publish per-case outputs before the run is closed (protocol §2, §13) |
| **Implementation team (I)** | everyone who wrote or edited LIB, its arms, catalog, kit or this tooling, **and every AI session they run** (including the lead's and this one) | the frozen kit and arms; the public commitments, root and ciphertext hash; nothing else | author cases; hold, see, ask for or relay any key; read the plaintext; see any per-case output before publication; change any arm, plan or scorer after the commitments are published |
| **Reviewer (R)** | optional, independent of I | the attestations and logs | -- |

One person may not hold two of W, V and I. O must not be W or V. If O is also a member of I (for
example by writing code), O must not see the key either: in that case use the public-key mode
(§3.2), in which nobody needs to carry a key.

## 3. Hand-over sequence

| Step | Who | What | Published / pinned |
|---|---|---|---|
| H0 | O | Approves this protocol, the brief's coverage values (brief §6) and the sample size (§6 below); chooses and contracts W (at least two for a formal claim) and V; records each party's conflict-of-interest declaration | protocol and brief SHA-256; names and declarations of W and V |
| H1 | I | Freezes the authoring bundle at a commit: `author_tool.py`, `interface-pack.json`, `MANIFEST.json`, the brief | the commit and the two file SHA-256s of `MANIFEST.json` |
| H2 | O → W | Sends W the bundle **by a channel I does not operate** (O downloads from the repository and sends it; or W downloads it from the public repository at the commit), and the `MANIFEST.json` digests **by a second channel** (phone, letter, signed mail). W runs `check-pack` and confirms the fingerprint | -- |
| H3 | V → W (via O) | Public-key mode (preferred): V generates an RSA key pair of at least 3072 bits on V's machine (`openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out v.key; openssl pkey -in v.key -pubout -out v.pem`) and sends `v.pem`; W and V confirm its SHA-256 by voice | SHA-256 of `v.pem` |
| H4 | W | Writes the cases on W's machine, outside any repository; validates (brief §8); seals (brief §9). The tool writes `outbox/` and `private/` | -- |
| H5 | W → O | Sends `outbox/` and the signed declaration (brief §11). Tells O the commitments root by a second channel. Key-file mode only: hands the key file **to V directly**, never to O through an implementation channel and never to I | -- |
| H6 | O | Runs `verify-outbox` (any machine; no key needed); compares the root with W's second-channel value; **publishes** `commitments.json`, `receipt.json`, the ciphertext and (public-key mode) the wrapped key, e.g. by committing them to a dedicated branch, with a timestamp outside O's control (a signed tag pushed to the public remote, and the root sent to R or V by e-mail) | commitments root, number of cases, ciphertext SHA-256, receipt SHA-256, timestamp |
| H7 | I | **Only after H6:** freezes every arm that will be evaluated on this set (new kit freeze, or kit v2's freeze) with the sealed-set pins = the published root, case count, ciphertext SHA-256 and commitments file; the arms' commits must predate H6 or be justified in the freeze record as unchanged in behaviour | kit freeze id with the new sealed-set pins |
| H8 | V | Runbook (protocol §13): verify the freeze, reproduce the public dry run, decrypt on V's machine only (public-key mode: `openssl pkeyutl -decrypt -inkey v.key -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256 -pkeyopt rsa_mgf1_md:sha256 -in archive-key.for-evaluator.rsa-oaep-sha256.bin -out KEYFILE`, then the runbook's `openssl enc -d ...` command unchanged), isolate the arms, run once, publish the run-summary digest, reveal, score, sign | run-summary SHA-256, then results and signature |
| H9 | V, W | After the results are published: V publishes the sealed file; W may publish the rationale; R audits | sealed file, rationale |

**Why the order H6 before H7 matters.** The commitments fix the cases; the arm freeze fixes the
systems. If the arms were frozen after the commitments were published *and* the implementation
team could see anything of the cases, they could tune. They cannot see the cases (only opaque
hashes and the number of cases), so the order guarantees only that the cases cannot be adapted to
the frozen arms after the fact -- which is the other half of the barrier. The kit's `verify` refuses
any archive whose hash differs from the pinned one, so the set V runs is the set W committed.

**What the implementation side may see**, and nothing more: the number of cases; the commitments
(opaque case ids and salted SHA-256 digests); the root; the ciphertext and its hash; the receipt
(tool and pack hashes, OpenSSL version, key-delivery mode, the evaluator public key's hash). The
author tool refuses to write an outbox that holds a truth-bearing key, a case id of the author's, an
effect id, a cause's name or family, a telling category, or a salt, and deletes it if it finds one.
Per-category counts, the removal reasons and the engine package stay inside the ciphertext until V
runs.

## 4. Showing that nobody on the implementation side reached the truth

No single control proves a negative; the evidence is the conjunction below. V and R report each
item; a missing item is a disclosed limitation (§7).

1. **Key never in an implementation channel.** Public-key mode: the archive key exists in plaintext
   only in W's tool process (it is passed to OpenSSL through standard input and never written to
   disk) and on V's machine after unwrapping. Key-file mode: W's and V's declarations name the
   physical hand-over. Either way O declares that no key passed through any implementation session,
   repository, chat, ticket, CI system or shared drive.
2. **Signed declarations.** W (brief §11), V (protocol §13, "V attests") and every member of I
   (§5) sign before results are published.
3. **Access logs.** V keeps the decrypted material on one machine, in one directory of mode 0700,
   and reports the operating-system audit or access log for it (for example `auditd` watch rules
   on the directory and on the key file) from decryption to publication. The implementation
   repository host's audit log (who fetched the ciphertext branch) is attached by O; fetching the
   ciphertext is harmless without the key, but the list shows who had it.
4. **Session transcripts.** O exports, for the period H4-H9, the list of implementation AI
   sessions and searches their transcripts and the repository for the key (`grep -F` for the key
   string on V's side only: V runs the search on exports O hands over, so the key itself never
   reaches I) and for the commitments' salts (published by V after H9). A hit is a breach (§7).
5. **Behavioural tripwire.** The kit's scorer searches arm outputs for truth strings (world ids,
   effect ids, salts); a hit voids the arm (protocol §12.3). After H9, R may also check that no
   arm commit after H6 touches the catalog, the arms or the plan without a freeze record.
6. **Timing.** The published H6 timestamp precedes the H7 freeze; the H7 freeze precedes V's
   decryption; V's run-summary digest is published before scoring.

## 5. Implementation-side attestation (every member of I, including the lead, per AI session)

> For the benchmark with commitments root `sha256:________`: I did not author, edit, review or
> receive any of its cases; I did not see, request, relay or store its decryption key or the
> evaluator's private key; I did not read its plaintext, its engine package or any per-case output
> before the results were published; I did not change any arm, catalog, plan or scorer after the
> commitments were published, except as recorded in freeze ______. AI sessions I ran in this
> period: ______ (exported to O). Name, date, signature.

AI sessions cannot sign; the human who operated them attests for them and hands O their transcripts.

## 6. Sample size

Statistics are governed by the pre-registered plan of the kit that runs the set. The round-6 kit
(frozen, plan v0.2) and the kit-v2 plan in progress on
`claude/lib-implementation-agent-47evs0-independent-eval2` (exact Clopper-Pearson bounds, one
utility table for every arm, every case in the safety endpoint, case classes assigned by the
evaluator after the reveal) both point the same way: **58 cases are too few for a formal claim.**
The round-6 power analysis found that 58 cases detect only paired differences of about 0.15-0.38
(depending on the number of primary cases and discordance), and the zero-event upper bound at 58
is 5.0 %.

Planning numbers (one-sided 95 %, exact; `k` = number of observed events):

| claim | cases needed (in the stratum the claim is about) |
|---|---|
| a rate is below 10 % (zero events) | 29 |
| a rate is below 5 % (zero events; rule of three: about 3/n) | 59 |
| a rate is below 3 % (zero events) | 99 |
| **a rate is below 2 %** (kit v2's safety endpoint S1, `p_max` = 0.02), zero events | **149** |
| the same with 1 / 2 / 3 events | 236 / 313 / 386 |
| non-inferiority at 0.02 on new errors (kit v2's secondary), zero new errors | 149 |
| a paired difference of 0.20 at 80 % power, discordance 0.2 / 0.3 / 0.4 | 32 / 51 / 71 |
| a paired difference of 0.15 at 80 % power, discordance 0.2 / 0.3 / 0.4 | 62 / 97 / 132 |
| a paired difference of 0.10 at 80 % power, discordance 0.2 / 0.3 / 0.4 | 149 / 228 / 306 |

(Differences: `n = k^2 D / delta^2 - k^2`, `k` = 2.80, the round-6 kit's formula.) The safety
bound is not guaranteed to pass even when the system is safe: with 150 cases and a true
false-endorsement rate of 0.5 % the 2 % bound passes with probability about 0.47; with 300 cases,
about 0.56; with 400 cases, about 0.86.

**Recommendation (*proposal*):** at least **two** independent authors, **about 150 cases each,
300 in total**, of which at least 90 out of catalog. That supports a 2 % safety bound on the
whole set with up to two false endorsements, a 5 % bound on the out-of-catalog stratum alone with
zero, a paired utility or identification difference of roughly 0.10-0.15, and a check that the
direction holds for each author separately (about 150 cases each detects 0.15-0.2). A single author
with 120-150 cases supports the 2 % bound only at zero events and no per-author replication: report
it as one author's distribution. The final numbers are the Owner's decision together with the
kit-v2 plan's own planning functions; if the two disagree, the frozen plan wins and this table is
updated.

## 7. If independence is broken

A **breach** is any of: a key, plaintext, engine package or per-case output reached a member of I
or an implementation session before publication; W saw LIB code, arms, grammar, development worlds
or results; a case changed after H6; an arm, plan or scorer changed after H6 without a freeze
record; a declaration in §4-§5 is missing or false.

| Breach | Decision |
|---|---|
| Discovered **before** V decrypts (H8) | The set is **burned for formal use**: O records the breach, the set is kept as exploratory only, W (or another author) writes a fresh set under a fresh key. Cost: one authoring round |
| Discovered **after** the run, and the breach could have informed an arm, plan or scorer (anything reached I before the H7 freeze or before the run) | The results are reported as **exploratory**, never as a decision; the set is burned; a fresh set is required for a formal claim |
| Discovered after the run, and the breach could not have informed anything run (for example, the key was displayed after the run summary was published) | The results stand, with the breach disclosed beside every statement of them |
| A missing control of §4 without evidence of access | Disclosed limitation; R decides whether the claim is formal or exploratory, and records why |

The decision is recorded by O before the results are read wherever possible. No result is ever
upgraded from exploratory to formal after the fact.

## 8. Status of the 58 round-5 cases

**Preserved, exploratory only.** The archive (`round5-hidden-worlds.tar.gz.enc`, SHA-256
`b23db527e50cf58f5e0a7d5a550b612fd8b0f4a274eaf6dbb5fa89693ca2fe83`, commitments root
`sha256:839ac0110308102f990c1d2e9e5e246600c310f7adb71b59eeaf9c28db2dcf8b`, on the hidden-cases
branch) is kept unchanged and may be run by an evaluator with the frozen round-6 kit. Its results
may be reported only as exploratory engineering evidence (kit v2's plan labels any round-5 result
EXPLORATORY by rule), because:

- **Authorship is not independent**: one AI author of the developers' model family, briefed by the
  implementation side; procedural, not institutional, separation; one author.
- **The key was exposed**: on 2026-11-24 it was displayed in the lead implementation session's
  transcript (protocol §14). Nobody is known to have decrypted, but the barrier this protocol
  requires (§4 item 1) does not hold.
- **The size is insufficient** for a formal claim (§6): 58 cases at most, fewer primary ones.

This round's work did not read, decrypt or seek the key of that archive, and did not modify it.

## 9. What the implementation side has prepared, and what it has not

Prepared (this round): the authoring brief; the author tool, interface pack and manifest
(`benchmarks/discovery_independent/authoring/`), with tests showing that the tool agrees exactly
with the evaluator's format code on validation, aliasing, commitments and simulation, that its
outbox carries no truth, and that its archive decrypts with the runbook's own command and reveals
through `hidden_worlds.reveal`; this protocol.

Not prepared, and not ours to do: choosing, contracting and paying W and V (O); the cases (W); the
key (W or V); the decision (O). The kit freeze H7 waits for H6.
