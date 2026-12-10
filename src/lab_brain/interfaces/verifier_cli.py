"""`lab-brain verifier`: the automated signature verifier's process (G0 round 7, `003h`).

    serve     judge every signed record as soon as it is committed (LISTEN), audit after every
              revocation and every poll interval; runs until stopped
    once      judge everything pending, then exit
    audit     re-check every recorded verdict outside the database's trust (the verifier's own
              signature, the judgement re-derived now); with `--record` (run as the verifier),
              append a refusal for every verdict that does not stand, so no reader counts it

RUN AS THE VERIFIER. `LAB_BRAIN_DATABASE_URL` is the verifier's own database role -- the one the
Owner enrolled with `lab-brain admin enrol-verifier` -- never the services' or the Owner's: the
database refuses a verdict from any other role. `--key` is the verifier's private Ed25519 key
(made with `lab-brain review keygen`; `LAB_BRAIN_REVIEW_KEY_PASSPHRASE` if encrypted), and
`LAB_BRAIN_REVIEW_AUTHORITIES` the pinned review authorities it judges authorizations and answers
under. `audit` without `--record` only reads, and may run as anyone who can read (the auditors'
role); `--pinned` gives the verifier public keys it checks verdicts under, held outside the
database, instead of the enrolled ones.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from typing import Any, TextIO

from lab_brain.security.reviewer_identity import ReviewerTrust, SigningKey, passphrase_from


def add_verifier_parser(sub: Any) -> None:
    verifier = sub.add_parser(
        "verifier",
        help="003h: the automated signature verifier (run as its own enrolled database role)",
    )
    actions = verifier.add_subparsers(dest="verifier_command", required=True)
    serve = actions.add_parser("serve", help="judge signed records as they arrive, until stopped")
    serve.add_argument("--key", required=True, help="the verifier's private key file")
    serve.add_argument("--poll-seconds", type=float, default=30.0)
    once = actions.add_parser("once", help="judge everything pending, then exit")
    once.add_argument("--key", required=True, help="the verifier's private key file")
    audit = actions.add_parser("audit", help="re-check every recorded verdict")
    audit.add_argument("--key", help="the verifier's private key (with --record)")
    audit.add_argument(
        "--record", action="store_true", help="append a refusal for each verdict that fails"
    )
    audit.add_argument(
        "--pinned",
        action="append",
        help="a verifier public key held outside the database (repeatable)",
    )


def run_verifier(
    args: argparse.Namespace,
    connection: Any,
    *,
    out: TextIO,
    trust: ReviewerTrust,
    env: Mapping[str, str],
) -> int:
    from lab_brain.security import signature_verifier as sv

    connection.autocommit = True

    def key() -> SigningKey:
        return SigningKey.load(args.key, passphrase_from(env))

    if args.verifier_command == "once":
        for kind, subject, verdict in sv.run_once(connection, key(), trust=trust):
            print(f"judged   {kind} {subject}  {verdict}", file=out)
        return 0
    if args.verifier_command == "serve":
        sv.serve(
            connection,
            key(),
            trust=trust,
            poll_seconds=args.poll_seconds,
            report=lambda line: print(line, file=out, flush=True),
        )
        return 0
    if args.record and not args.key:
        print("lab-brain: --record needs the verifier's --key", file=out)
        return 2
    findings = sv.audit(
        connection,
        trust=trust,
        pinned=args.pinned,
        key=key() if args.record else None,
    )
    for f in findings:
        print(
            f"finding  verdict {f.verdict_id} on {f.kind} {f.subject_id} ({f.recorded}): "
            f"{f.problem}",
            file=out,
        )
    print(f"audited: {len(findings)} finding(s)", file=out)
    return 1 if findings else 0


__all__ = ["add_verifier_parser", "run_verifier"]
