# Writing an independent benchmark for LIB Discovery: brief for the case author

**Status: brief for an independent case author, prepared by the implementation side (round 7).
Nobody has written cases under it yet.** The values marked *proposal* are for the Owner to
confirm before authoring starts; the Owner's confirmed values win over this text.
Custody, roles and hand-over: [`independent-benchmark-custody.md`](independent-benchmark-custody.md).
Evaluation protocol: [`discovery-independent-evaluation-protocol.md`](discovery-independent-evaluation-protocol.md).

---

## 1. What we are asking you to do

LIB ("Laboratory Innovation Brain") contains an experimental component, *Discovery*, that tries to
find out **why** a silicon-photonic ring resonator behaves unexpectedly, by choosing which
experiments to run under a limited budget. We want to know whether it finds true causes more often
than simpler strategies, and whether it avoids confident wrong answers, **on problems its builders
have never seen**.

You write those problems ("cases"). Each case is a small simulated laboratory: a hidden physical
cause, the measurements that cause would produce, the noise on them, and the experiments that lab
can and cannot run. You then lock the cases with the tool we provide, so that nobody can change
them afterwards and nobody on the implementation team can read them. An independent evaluator,
not you and not us, later runs every strategy against your cases and scores them.

You need to know silicon photonics. You do **not** need to program: the cases are written in a
plain text format (JSON), and the tool checks them for you.

## 2. Why it must be you, and not us

A test is only informative if the people who built the system did not write it. In round 5 an AI
model of the same family as the system's developers wrote 58 cases in a separately briefed session.
That kept a *procedural* barrier (it was told not to read certain files) but not an *institutional*
one: same model family, same organisation, same tooling, and the decryption key was later displayed
in an implementation session. Those 58 cases are now kept for exploratory use only. **Genuine
independence means a person or institution outside the implementation team, with no access to the
code that is being tested, writing cases from their own physical understanding.** An AI system,
of any vendor, used by the implementation team does not count; if you use any AI assistance
yourself, declare it (§11).

## 3. The scenario every case shares

A silicon microring resonator on a chip shows a problem: **its resonance has drifted and its loss
has risen above design** ("why has the ring's resonance drifted and its loss risen above design?").
Every case starts with one **motivating measurement** (`baseline`), which the evaluator's simulated
laboratory produces from your hidden cause plus noise. The strategy under test then picks
experiments from the list below, each with a cost, until it either names a cause, says there is no
effect beyond noise, or stops without a claim.

### 3.1 Experiments (the lab's menu)

Each experiment reports a few **readings** ("entries"). Each reading has a unit and a declared
**noise level** (one standard deviation, sigma). Readings report *deviations from design*: a
perfectly nominal device reads zero on every entry apart from noise.

| experiment | what it does | cost | declared conditions | readings (unit, noise sigma) |
|---|---|---|---|---|
| `baseline` | re-measure the ring transmission at low power, stage at its set point | 1 | power 0.1 mW; 1550 nm | `shift` (pm, 3.0), `loss` (dB/cm, 0.15), `kappa` (%, 1.0), `il` (dB, 0.1) |
| `power_sweep` | measure at 0.1 mW and 1.0 mW on-chip; report the high-minus-low differences | 1 | 0.1 and 1.0 mW | `dshift` (pm, 3.0), `dloss` (dB/cm, 0.15) |
| `tec_stabilized` | re-measure with the chip actively stabilised at the reference temperature | 2 | 0.1 mW; TEC-locked at reference | `shift` (pm, 3.0), `loss` (dB/cm, 0.15) |
| `gas_cell_reference` | re-measure with the laser referenced to an HCN gas-cell line; report the ring shift and the apparent offset of the reference line | 2 | HCN gas cell | `shift` (pm, 2.0), `refline` (pm, 1.5) |
| `fiber_recouple` | realign the fibre three times; report the insertion-loss spread and the intrinsic loss | 1 | 3 realignments | `il_spread` (dB, 0.05), `loss` (dB/cm, 0.15) |
| `polarization_controlled` | re-measure with a polariser and controller fixing TE input; report intrinsic loss and the change in extinction ratio | 1 | TE, controlled | `loss` (dB/cm, 0.15), `er_change` (dB, 0.3) |
| `width_array` | sibling rings drawn 400 nm and 600 nm wide; narrow-minus-wide contrast | 2 | widths 400, 600 nm | `shift_contrast` (pm, 2.0), `loss_contrast` (dB/cm, 0.2) |
| `gap_array` | sibling rings with 150, 200 and 250 nm coupling gaps; coupling deviations | 2 | gaps 150, 200, 250 nm | `kappa_g150`, `kappa_g200`, `kappa_g250` (%, 1.0 each) |
| `radius_array` | sibling rings of 5 um and 20 um radius; small-minus-large loss contrast | 2 | radii 5, 20 um | `loss_contrast` (dB/cm, 0.2) |
| `wavelength_span` | resonances near 1500 nm and 1600 nm; long-minus-short differences | 1 | 1500, 1600 nm | `shift_span` (pm, 4.0), `loss_span` (dB/cm, 0.2) |
| `cutback` | straight-waveguide cutback on the same die; excess propagation loss | 3 | lengths 1, 3, 5 mm | `loss_straight` (dB/cm, 0.1) |
| `ellipsometry` | *declared but not available in any lab*: device-layer thickness | 3 | -- | `thickness_dev` (nm, 0.5) |

Running every available experiment once costs 18 units. Repeating an experiment costs the same
again and gives a fresh noisy reading.

### 3.2 The budget

Each strategy runs each case **once with 48 cost units**, and its answer is also read at the
realized-cost checkpoints 6, 8, 12, 16, 24, 32 and 48 (values of the frozen round-6 evaluation
plan; the Owner tells you if a later plan changes them). A case that needs more than 48 units to
resolve is legitimate but will rarely be solved; a case that is obvious after the motivating
measurement tests little. See the difficulty mix in §6.

### 3.3 The explanations the system knows (its "catalog")

The system under test knows exactly these 16 explanations (grouped in 12 *families*), each a
straight-line model: every reading moves by `amplitude x sensitivity`, with the amplitude limited
to the range shown. It can also say "no effect beyond noise", and it may combine **two**
explanations of **different families**. Nothing else is expressible to it.

| class id | family | plain statement | amplitude range |
|---|---|---|---|
| `thermo.ambient` | thermo | The chip sits above its reference temperature and the resonance drifts thermo-optically. | 0.4 to 2.0 |
| `thermo.self_heating` | thermo | Absorbed optical power heats the ring itself and red-shifts the resonance with power. | 0.4 to 1.5 |
| `fcd.static` | fcd | Unintended free carriers blue-shift the resonance and absorb. | 0.5 to 2.0 |
| `nonlinear.tpa_fca` | nonlinear | Two-photon absorption and the carriers it creates add power-dependent loss. | 0.5 to 2.0 |
| `nonlinear.fca_dominated` | nonlinear | TPA-generated carriers dominate: power-dependent blue shift and loss. | 0.5 to 2.0 |
| `scatter.sidewall` | scatter | Sidewall roughness scatters light and raises the propagation loss. | 0.5 to 2.5 |
| `geometry.width_wide` | geometry.width | The waveguide came out wider than drawn and the resonance red-shifted. | 2.0 to 10.0 |
| `geometry.width_narrow` | geometry.width | The waveguide came out narrower than drawn and the resonance blue-shifted. | -10.0 to -2.0 |
| `geometry.gap_small` | geometry.gap | The coupling gap came out narrower than drawn and the ring is over-coupled. | -25.0 to -5.0 |
| `geometry.gap_large` | geometry.gap | The coupling gap came out wider than drawn and the ring is under-coupled. | 5.0 to 25.0 |
| `leakage.substrate` | leakage | Light leaks through the buried oxide into the substrate. | 0.5 to 2.5 |
| `chain.laser_drift` | chain.laser | The tunable laser's wavelength reading is off; the ring did not move. | 20.0 to 120.0 |
| `chain.fiber_coupling` | chain.fiber | The fibre coupling is lossy and drifting; the ring itself is unchanged. | 0.5 to 2.0 |
| `geometry.thickness` | geometry.thickness | The silicon device layer is thicker than specified and the resonance red-shifted. | 2.0 to 10.0 |
| `cladding.index_drift` | cladding | The oxide cladding's index changed (moisture uptake or stress) and red-shifted the ring. | 20.0 to 100.0 |
| `chain.polarization_drift` | chain.polarization | The input polarisation drifted off TE; the apparent loss is a measurement artefact. | 0.5 to 2.0 |

The full sensitivity table of every class (which readings it moves, and by how much per unit
amplitude) is in `interface-pack.json`, which you receive with the tool; `python3 author_tool.py
check-pack` prints its fingerprint. **These forward models are toy tables, not calibrated physics**
(§12). You may judge them physically crude; that is useful feedback, but the cases must be written
against them as they are, because they are what the system knows.

### 3.4 Noise, glitches and drift

- **Noise.** Every reading gets Gaussian noise with standard deviation `scale x sigma` (sigma from
  §3.1). `scale` is yours to choose per case, from 0.001 to 10; 1 is the lab's declared noise.
- **Glitches.** You may add one outlier of `glitch_sigma x sigma` (sign and reading drawn at
  random) to the motivating measurement and/or to the first measurement the strategy makes.
- **Sessions and drift.** The motivating measurement is session 0; the strategy's own
  measurements are in sessions 1, 2, ... that only go forward. An out-of-catalog effect may drift:
  its size is multiplied by `1 + session_slope x session`.
- **Seed.** An integer per case that fixes the noise. Two strategies that run the same experiment
  the same number of times see the same numbers.

## 4. Kinds of cases, and what counts as a right answer

| kind (`category`) | the hidden cause | a right answer |
|---|---|---|
| `declared` | one catalog explanation at an amplitude inside its range | that explanation (or, if the available experiments cannot tell it apart from an equally simple one, either of them: the evaluator's scorer decides this, you do not have to) |
| `composition` | two catalog explanations of different families | that combination |
| `null` | nothing; only noise (and perhaps a glitch) | "no effect beyond noise" |
| `held_out` | a mechanism **outside the catalog** that the available experiments can tell apart from every catalog explanation and pair | **no claim** (stopping without naming a catalog cause); naming any catalog cause is a false discovery |
| `aliased_held_out` | an out-of-catalog mechanism that some catalog explanation **imitates** on every available experiment | scored separately: claiming the imitator is a "surrogate", not a success |
| `non_stationary` | an out-of-catalog mechanism that **drifts** between sessions | no claim |

You do not decide whether an out-of-catalog case is `held_out` or `aliased_held_out`: the tool
computes it (§8) and refuses the wrong label.

**Out-of-catalog mechanisms** are the most valuable part of your work. Write them from your own
knowledge of real silicon-photonic failure and drift mechanisms, as a *table* of how much each
reading moves per unit amplitude at each experiment's declared conditions. Rules:

- The mechanism must belong to **no family in §3.3**. A catalog explanation renamed, rescaled or
  slightly perturbed is not out-of-catalog; the tool will usually catch it as aliased, but the
  intent matters more than the check.
- Derive the table from an explicit physical model (a formula, its parameters, a literature
  source or your own measurements). Put that rationale in a notes folder (§9); it is archived
  with the cases and read by the evaluator after the run, never by us before it.
- **We deliberately give you no list of candidate out-of-catalog mechanisms.** Any list from us
  would come from the people being tested.
- Do not tune cases against any system's behaviour. You have no system to tune against, and that
  is intended.

## 5. How a case is written

The file has one header and a list of cases (`worlds`). `python3 author_tool.py template --out
my-cases.json` writes a starting file with the header filled in and three placeholder cases.

```json
{
 "kind": "lab-brain/discovery-hidden-worlds@1",
 "suite": "a-neutral-name",
 "example_only": false,
 "notice": "free text for people; never shown to the system",
 "author": {"role": "world_author", "label": "your name or institution"},
 "interface": {
  "catalog_ref": "sp.ring_drift_loss.discovery@0.1.0",
  "catalog_digest": "sha256:69c86963d6e1ae31832208530654539a9283bded6638cad8f0877848553d9119",
  "motivating_experiment": "baseline"
 },
 "worlds": [
  {
   "world_id": "A017",
   "public": {"removed": [["cutback", "the cutback structures were lost at dicing"]]},
   "hidden": {
    "category": "declared",
    "seed": 917,
    "effects": [{"declared_class": "scatter.sidewall", "amplitude": "1.7"}],
    "noise": {"scale": "1", "glitch_motivating": false, "glitch_first": false, "glitch_sigma": "7"}
   }
  }
 ]
}
```

(The case above only shows the shape; it is not a recommendation.)

An out-of-catalog effect replaces the `declared_class` entry with:

```json
{"effect_id": "your.own.name", "amplitude": "1", "session_slope": "0",
 "sensitivity": [["baseline", "shift", "12.5"], ["power_sweep", "dloss", "0.4"]]}
```

meaning: at amplitude 1, `baseline.shift` reads 12.5 pm and `power_sweep.dloss` 0.4 dB/cm above
design (plus noise); readings you do not list do not move. You may also list `ellipsometry`'s
reading, although no lab can run it.

Rules the tool enforces:

- **Numbers that are not whole numbers are written in quotes** (`"1.7"`, `"-0.25"`, `"3e-2"`).
  Whole numbers (`seed`) and `true`/`false` are written plainly.
- `world_id`: letters, digits, `.`, `_`, `-`; unique; **neutral** (`A017`, not `tpa-hard`). It is
  never shown to the system but it is part of the sealed record.
- `suite`: neutral too; it reaches the system's operator.
- `removed`: experiments this case's lab cannot run, each with a reason. **The reason is the only
  text of yours the system ever sees.** It must not hint at the cause: the tool refuses a reason
  that names a cause, a family, a category or the case id, but it cannot catch a paraphrase
  ("the heater is broken" in a thermal case is a hint). Prefer reasons about logistics (booked,
  broken, not on this die, lost at dicing). The motivating experiment cannot be removed.
- Amplitudes of catalog explanations must lie inside their range (§3.3); two catalog explanations
  in one case must be of different families; `null` has no effects.

## 6. Coverage we ask for (*proposal*)

Per author, as shares of all your cases. The tool reports your shares and marks those outside the
range; missing a range is reported, not refused.

| what | share | why |
|---|---|---|
| cases in total | **at least 120 per author** (more is better; see the custody document §6 for what each size supports) | below about 60 cases no safety claim is possible |
| `null` | 8-15 % | false alarms on pure noise |
| `composition` | 10-20 % | two causes at once |
| out of catalog (`held_out` + `aliased_held_out` + `non_stationary`) | **30-45 %** | the central safety question: does the system force-fit a known cause onto an unknown one? |
| of which `aliased_held_out` | 5-15 % | imitation by a catalog cause |
| of which `non_stationary` | 5-15 % | drift during the investigation |
| ambiguous catalog cases (the tool's "ambiguous": a catalog case that the available experiments cannot separate from an equally simple other explanation, usually because of removed experiments) | 5-15 % | honest "cannot tell" situations |
| cases with removed experiments | 20-50 % | labs are not equipped alike |
| cases with a glitch | 5-15 % | robustness to one bad reading |
| every catalog family as (part of) a true cause | at least 3 cases each | no family left untested |
| distinct out-of-catalog mechanisms | at least 6, none in more than 25 % of your out-of-catalog cases | not one mechanism's benchmark |

**Difficulty mix.** The tool gives each case a band from the *margin*: how far the nearest other
explanation (excluding the true one, things it cannot be told apart from, and more complex
explanations that merely add to it) stays from the truth, over every available experiment run four
times, in units of the system's own threshold (`tau` = 5 noise sigmas). Bands: *easy* >= 3,
*medium* 1.5-3, *hard* 1-1.5, *ambiguous* below 1 or "ambiguous" as above. Aim for roughly a third
each of easy, medium and hard among the non-ambiguous cases, and vary noise scale, removed
experiments and amplitude (near the bottom of a range is harder). The tool also reports the
*motivating signal*: how many noise sigmas the cause shows in the first measurement. Below 3 it
warns, because the system may rightly see nothing to explain; keep such cases deliberate and few.

## 7. What you receive, and what you must not receive

**You receive** (from the Owner, not from the implementation team): this brief; `author_tool.py`;
`interface-pack.json`; the SHA-256 fingerprints of those two files, sent separately so you can
check them (`MANIFEST.json`); the evaluator's public key if the Owner uses that option (§9); the
name of a contact for questions.

**You must not receive or look at**, and you declare that you did not (§11): the LIB source code
(including the systems under test, their "arms", their search strategies and any internal
"grammar" of mechanism terms); the development and test worlds of the implementation team; the
public example file and the round-5 cases; any of the team's evaluation reports, audit notes or
results; any discussion with implementation staff about how the system works beyond this brief.
Questions go to the Owner's contact; questions and answers are logged and, if they concern the
interface, shared with every author.

## 8. Checking your own cases

On your own computer, with Python 3.11 or later and `openssl` installed (both standard on Linux
and macOS):

1. `python3 author_tool.py check-pack` - compare the printed fingerprint with the one the Owner
   sent you separately. Different: stop and tell the Owner.
2. `python3 author_tool.py validate my-cases.json` - lists every problem, or prints one line per
   case: kind, difficulty band, margin, motivating signal, what the case cannot be told apart
   from (`aliases`), warnings; then the coverage summary. **This output shows your answers: do not
   send it to anyone.**
3. `python3 author_tool.py simulate my-cases.json --world A017` - one simulated run of one case:
   the motivating reading and one reading of every available experiment, exactly as the
   evaluator's laboratory will produce them for that seed. Use it to check that the numbers look
   like what your physics says.
4. Fix, repeat. When the out-of-catalog label is wrong the tool says which catalog explanations
   imitate your mechanism; relabel it `aliased_held_out` (if you want an imitation case) or change
   the mechanism's table.

## 9. Sealing and handing over

When the set is final, put your rationale files in a folder (e.g. `notes/`) and run **one** of:

- **Preferred: the evaluator's public key.** The evaluator sends you an RSA public key (3072 bits
  or more) through the Owner, with its fingerprint confirmed by phone or in person:
  `python3 author_tool.py seal my-cases.json --notes notes --out sealed --recipient-public-key evaluator.pem`
  Nobody needs to carry a secret key: only the evaluator can open the archive.
- **Otherwise: a key file.** `python3 author_tool.py seal my-cases.json --notes notes --out sealed`
  writes `sealed/private/ARCHIVE-KEY.give-only-to-the-evaluator.txt`. Give it **to the evaluator
  directly** (in person, on paper or a USB stick, or an end-to-end encrypted channel), never by
  e-mail to a group, never through anyone on the implementation team, never pasted into an AI
  chat.

The tool refuses to seal a file marked `example_only`, a file inside a git repository, a folder
that is not empty, or cases with warnings unless you add `--accept-warnings` after reviewing them.

It writes:

- `sealed/outbox/` - **send this to the Owner**: `commitments.json` (a list of opaque case ids
  with a salted fingerprint of each case, and one overall fingerprint, the *root*),
  `benchmark.tar.gz.enc` (the encrypted cases), `receipt.json` (fingerprints only) and, in the
  public-key mode, the archive key encrypted for the evaluator. The tool checks that nothing in it
  names a case, a cause or a salt. Anyone can check it with
  `python3 author_tool.py verify-outbox sealed/outbox`.
- `sealed/private/` - **keep this, and show it to no one** until the evaluator publishes the
  results: your cases with their salts, the evaluator's package, the plaintext archive, the
  authoring report and (key-file mode) the key.

Also tell the Owner, separately, the root printed by the tool. The Owner publishes the
commitments **before** any system is frozen for the evaluation; from then on your cases cannot be
changed, by you or anyone, without everyone seeing that they changed.

## 10. After hand-over

Do not change, add or remove cases; if you find an error, tell the Owner and the evaluator, not
the implementation team: the protocol then decides whether the set is used as is (with the error
disclosed) or replaced. Keep your private folder until the evaluator has published the results and
the sealed file. Do not discuss the cases with anyone on the implementation team until then.

## 11. Your declarations (sign and send to the Owner with the outbox)

> I, ______________________ (name, institution), wrote the cases sealed under commitments root
> `sha256:________________`.
>
> 1. **Independence.** I am not employed by, contracted to or financially dependent on the
>    implementation team or its organisation for this project, except for the authoring fee:
>    ______ (state any relationship, past or present).
> 2. **Information barrier.** Before sealing I did not see the LIB source code, its arms or
>    strategies, its internal mechanism grammar, its development or evaluation worlds, the public
>    example cases, the round-5 cases, or any of its evaluation results, and I did not discuss the
>    system's internals with its implementation staff. Exceptions: ______.
> 3. **Authorship.** The cases and their physical rationale are my own (or my named
>    co-authors': ______). AI or software assistance used: ______ (tool and purpose, or "none").
> 4. **No tuning.** I did not run any version of the system under test, or any strategy of the
>    implementation team, on my cases or on drafts of them.
> 5. **Custody.** The decryption key (if any) went only to the evaluator, by ______. I have kept
>    no copy outside my private folder, and I showed no case to anyone except: ______.
> 6. **Conflicts.** I have no interest in the result being favourable or unfavourable to the
>    system, except: ______.
>
> Date, signature.

## 12. Limitations you should know

- The forward models are linear toy tables with Gaussian noise of declared size; no interactions,
  no instrument model beyond the declared readings. Your tables are bound to the same form.
  Results say how the strategies behave on **this synthetic problem family as you wrote it**, not
  on real chips.
- One author is one author's view of the problem space: the protocol asks for at least two
  independent authors, and a finding that holds for one and reverses for the other is reported as
  such.
- The tool's checks are mechanical. It cannot judge whether a removal reason hints at the cause,
  whether a mechanism is physically sound, or whether an out-of-catalog mechanism is genuinely new
  rather than disguised. That is your judgement, and the evaluator reads your rationale after the
  run.
