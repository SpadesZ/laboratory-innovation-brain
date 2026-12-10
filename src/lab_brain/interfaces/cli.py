"""`lab-brain inbox`, `explain`, `episode open`, `research run`, `web` (UX-001/003/006, §17.22-24).

`research run` is the product vertical: a research goal plus local files in, one report out. It is
a thin entry point over `lab_brain.research.ResearchEpisodeService`, which composes the existing
authorities (ingestion, evidence admission, external literature, the M3 debate, the M4 verification
loop) and decides nothing itself; this module parses arguments, opens the connection, selects the
domain's product vertical BY NAME (the `lab_brain.domain_verticals` entry points -- no pack is
imported here), and prints the rendered report. Without `--episode` it opens a new episode; with
`--episode E` it CONTINUES E -- the actor's own suspended episode in that project, over its own
inputs and hypotheses -- and refuses everything else (`lab_brain.research.continuation`). `web`
serves the same workflow, unchanged, as a browser workspace on this machine
(`lab_brain.interfaces.web`).

M1's scope names *IngestionItem / ErrorRecord / MessageCatalog + CLI inbox*, and M4's VS-SP-001
definition of done adds one sentence: "CLI 可從一個 project/fixture 建立 episode". So there are
three commands. `episode open` starts a ResearchEpisode and ingests the files it is given into it
through the same `IngestionService` production uses -- raw bytes hashed and stored before any
parsing stage (UX-004), each file one IngestionItem in the Knowledge Inbox -- and prints the
episode and the derived inbox rows. It runs no model and no solver: diagnosing is the loop's.

IT IS NOT A DASHBOARD, and the restraint is the design. Every line it prints comes from a
projection or a catalog entry that already exists and is already tested:

    inbox    `derive_state` over the authoritative rows -- the same function UX-001's contract
             tests exercise. The CLI does not compute state; if it did, there would be two
             derivations and the terminal would eventually disagree with everything else.
    explain  `DiagnosticsService`, which owns the ACL scope check, the clearance redaction and
             the cross-project not-found semantics. The CLI passes an actor and prints what comes
             back.

WHY `--actor` IS REQUIRED ON BOTH. §14.4: 沒有「誰」就沒有真 governance. A CLI that defaulted to
an implicit identity would be the one surface where an unidentified request gets an answer, and
`explain` in particular is an authorization decision.

TECHNICAL EXPANSION STAYS SERVER-SIDE. `--technical` does not toggle rendering; it asks the
service to expand, and the service decides. A flag that formatted more of an already-loaded
payload would mean the detail had crossed the boundary before anything decided it could.

NO LLM ANYWHERE. §17.24 forbids model-generated failure text at render time, and this module
imports nothing that could produce any.

IT IS NOW WIRED, AND THE WIRING IS ONE FUNCTION. `main` reads a DSN through
`lab_brain.interfaces.config`, opens a connection, builds the same `IngestionService` the rest of
production uses, and closes the connection on every path. It previously printed a message and
exited 2, which made "the CLI exists" true and "the CLI works" false -- the projections were
proven against items a test constructed and nothing had ever read a row.

WHAT STAYS OUT OF `main`. Every decision. `inbox` renders `service.inbox(...)` through
`derive_state`; `explain` renders `service.diagnostics()`. If a behaviour is worth asserting, it
is asserted against the service, and `main` is tested for the wiring -- which is the part that
was missing and the part a unit test of `run_inbox` cannot reach.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TextIO

from lab_brain.composition import IngestionService
from lab_brain.core.models.base import utc_now
from lab_brain.core.models.enums import SensitivityLabel, TrustClass
from lab_brain.core.models.job import Job
from lab_brain.core.repositories.episodes import EpisodeStoreError
from lab_brain.core.scientific_read import ScientificReadRefused
from lab_brain.interfaces.config import (
    ConfigurationError,
    Settings,
    open_connection,
    read_settings,
)
from lab_brain.interfaces.review_cli import add_review_parser, run_keygen, run_review
from lab_brain.interfaces.verifier_cli import add_verifier_parser, run_verifier
from lab_brain.research.continuation import ContinuationRefused
from lab_brain.research.literature import LiteratureRequest
from lab_brain.research.reasoning import active_runtime_name
from lab_brain.research.render import render_markdown
from lab_brain.research.run_provenance import RunProvenance
from lab_brain.research.service import (
    InputDocument,
    QuestionNotCleared,
    ResearchEpisodeService,
    ResearchRequest,
)
from lab_brain.research.vertical import ENTRY_POINT_GROUP, VerticalNotFound, load_vertical_factory
from lab_brain.security import key_lifecycle
from lab_brain.security.reviewer_identity import IdentityUnverified, ReviewerTrust
from lab_brain.storage.artifacts.local import LocalArtifactStore
from lab_brain.surface.catalog import MessageCatalog, Severity, default_catalog
from lab_brain.surface.disclosure import DiagnosticsService, ErrorNotFound
from lab_brain.surface.ingestion_item import IngestionItem, ItemState, derive_state

#: Column widths for the inbox table. Fixed rather than computed from the data: a table whose
#: columns move when a long filename arrives is one nobody can grep or diff between runs.
_ID_WIDTH = 24
_STATE_WIDTH = 13


@dataclass(frozen=True)
class InboxRow:
    """One rendered line. Separated from printing so a test asserts on data, not on a string."""

    item_id: str
    state: ItemState
    display_name: str
    error_ids: tuple[str, ...] = ()

    def render(self) -> str:
        errors = f"  [{', '.join(self.error_ids)}]" if self.error_ids else ""
        return (
            f"{self.item_id:<{_ID_WIDTH}}"
            f"{self.state.value:<{_STATE_WIDTH}}"
            f"{self.display_name}{errors}"
        )


def build_inbox(
    items: Sequence[IngestionItem],
    *,
    jobs_for: Callable[[str], Sequence[Job]] | None = None,
    open_review_ids: frozenset[str] = frozenset(),
    blocking_conflict_ids: frozenset[str] = frozenset(),
) -> tuple[InboxRow, ...]:
    """Project items into rows. The state is DERIVED, never read off the item.

    `jobs_for` is now a REAL parameter. It was accepted and ignored while no CLI caller had a
    live job list, which meant PROCESSING was unreachable from the terminal: a document still
    being parsed read as READY, which is the one answer a user must not be given about work that
    has not finished. `InboxView` carries the jobs alongside the items so the two are read in one
    pass and cannot disagree about which run is in flight.
    """
    rows = [
        InboxRow(
            item_id=item.item_id,
            state=derive_state(
                item,
                jobs=() if jobs_for is None else jobs_for(item.item_id),
                open_review_ids=open_review_ids,
                blocking_conflict_ids=blocking_conflict_ids,
            ),
            display_name=item.display_name,
            error_ids=item.error_ids,
        )
        for item in items
    ]
    # Sorted by submission, stable on id. A listing whose order depends on the query plan cannot
    # be compared between two runs, which is the first thing anyone does when triaging.
    order = {item.item_id: (item.submitted_at, item.item_id) for item in items}
    return tuple(sorted(rows, key=lambda r: order[r.item_id]))


def summarise(rows: Sequence[InboxRow]) -> dict[ItemState, int]:
    """Counts per state, for the summary line. Every state appears, including the zeroes.

    Zeroes are printed: "BLOCKED 0" is information, and a summary that omitted empty states would
    make "nothing is blocked" and "the column was dropped" look identical.
    """
    counts = dict.fromkeys(ItemState, 0)
    for row in rows:
        counts[row.state] += 1
    return counts


def render_inbox(rows: Sequence[InboxRow], *, out: TextIO) -> None:
    header = f"{'ITEM':<{_ID_WIDTH}}{'STATE':<{_STATE_WIDTH}}NAME"
    print(header, file=out)
    print("-" * len(header), file=out)
    for row in rows:
        print(row.render(), file=out)
    counts = summarise(rows)
    print("", file=out)
    print(
        "  ".join(f"{state.value}={counts[state]}" for state in ItemState),
        file=out,
    )


def render_explanation(
    service: DiagnosticsService,
    error_id: str,
    *,
    actor_id: str,
    project_id: str,
    technical: bool,
    out: TextIO,
) -> int:
    """Print what the user is allowed to see. Returns a process exit code.

    THE SERVICE DECIDES, not this function. `technical` selects which service call is made; it
    does not select how much of an already-loaded payload to show. And `ErrorNotFound` is printed
    identically whether the id never existed or belongs to another project -- §17.24 forbids the
    difference, because an attacker enumerating ids learns which exist from any distinction.
    """
    try:
        payload = (
            service.expand(error_id, actor_id=actor_id, project_id=project_id)
            if technical
            else service.default_payload(error_id, actor_id=actor_id, project_id=project_id)
        )
    except ErrorNotFound:
        print(f"No such error reference in this project: {error_id}", file=out)
        return 1

    message = payload.message
    marker = "!" if message.severity in (Severity.ERROR, Severity.BLOCKED) else "-"
    print(f"{marker} {message.summary}", file=out)
    print(f"  {message.cause}", file=out)
    for step in message.next_steps:
        print(f"  * {step}", file=out)
    print("", file=out)
    print(f"  reference : {message.error_id}", file=out)
    print(f"  trace     : {payload.trace_id}", file=out)
    if payload.job_id:
        print(f"  job       : {payload.job_id}", file=out)
    if payload.span_id:
        print(f"  span      : {payload.span_id}", file=out)
    print(f"  catalog   : {message.catalog_version}", file=out)

    if payload.technical_withheld:
        print("", file=out)
        print(
            f"  technical detail withheld: {payload.withheld_reason_code}",
            file=out,
        )
    elif payload.technical is not None:
        print("", file=out)
        print(f"  component : {payload.technical.component}", file=out)
        print(f"  detail    : {payload.technical.message}", file=out)
        if payload.technical.source_path:
            print(f"  source    : {payload.technical.source_path}", file=out)
    return 0


def _seconds(value: str) -> float:
    """An inference deadline in seconds, 1 to 86400 (the CLI reaches no model; it only passes the
    deployment's choice on)."""
    try:
        seconds = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value!r} is not a number of seconds") from None
    if not 1.0 <= seconds <= 86_400.0:
        raise argparse.ArgumentTypeError("the inference deadline is between 1 and 86400 seconds")
    return seconds


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lab-brain", description="Laboratory Innovation Brain")
    sub = parser.add_subparsers(dest="command", required=True)

    inbox = sub.add_parser("inbox", help="list ingestion items and their derived state")
    inbox.add_argument("--project", required=True)
    # Required, not defaulted. §14.4: 沒有「誰」就沒有真 governance.
    inbox.add_argument("--actor", required=True)

    add_review_parser(sub)
    add_verifier_parser(sub)
    key_lifecycle.add_parser(sub)

    explain = sub.add_parser("explain", help="explain an error reference")
    explain.add_argument("error_id")
    explain.add_argument("--project", required=True)
    explain.add_argument("--actor", required=True)
    explain.add_argument(
        "--technical",
        action="store_true",
        help=(
            "request technical detail. Requires the VIEW_TECHNICAL_DIAGNOSTICS scope, checked "
            "server-side; the flag asks, it does not grant"
        ),
    )
    episode = sub.add_parser("episode", help="research episodes")
    episode_sub = episode.add_subparsers(dest="episode_command", required=True)
    opened = episode_sub.add_parser(
        "open", help="open an episode and ingest a project's fixture files into it"
    )
    opened.add_argument("fixtures", nargs="+", help="files to ingest into the episode")
    opened.add_argument("--project", required=True)
    opened.add_argument("--actor", required=True)
    opened.add_argument("--goal", required=True)
    opened.add_argument("--trace", required=True)
    opened.add_argument("--episode", help="episode id; minted when omitted")
    # Required, not defaulted: where raw bytes are stored is a deployment decision, and a
    # command that picked a temp directory would store evidence nobody can find again.
    opened.add_argument("--artifact-root", required=True)
    # Required, not defaulted: a classification nobody chose is not a classification.
    opened.add_argument(
        "--sensitivity",
        required=True,
        choices=[label.value for label in SensitivityLabel],
        help="the classification of the goal and the files in this project",
    )

    research = sub.add_parser("research", help="research episodes, end to end")
    research_sub = research.add_subparsers(dest="research_command", required=True)
    ran = research_sub.add_parser(
        "run",
        help=(
            "open an episode for a research goal, read the given files, debate competing "
            "hypotheses, run the verification this deployment can run, and report"
        ),
    )
    ran.add_argument("--project", required=True)
    ran.add_argument("--actor", required=True)
    ran.add_argument(
        "--goal",
        help="the research question, in your own words (required unless --episode continues one)",
    )
    ran.add_argument("--artifact-root", required=True, help="where raw bytes are stored")
    ran.add_argument(
        "--domain",
        help=f"the product vertical (an entry point in {ENTRY_POINT_GROUP}); "
        "optional when exactly one is installed",
    )
    # The trust class each file's statements carry is DECLARED by the user, never inferred.
    ran.add_argument(
        "--measurement",
        action="append",
        default=[],
        metavar="FILE",
        help="a record of the lab's measurements (statements retrieved as INTERNAL_MEASUREMENT)",
    )
    ran.add_argument(
        "--run-record",
        action="append",
        default=[],
        metavar="FILE",
        help="a record of earlier simulations or runs (INTERNAL_RUN)",
    )
    ran.add_argument(
        "--note",
        action="append",
        default=[],
        metavar="FILE",
        help="notes or expert heuristics (EXPERT_HEURISTIC)",
    )
    ran.add_argument(
        "--verification-input",
        metavar="FILE",
        help="the domain's verification input (silicon_photonics: a device project JSON)",
    )
    ran.add_argument(
        "--literature-corpus",
        metavar="FILE",
        help="a local literature corpus to search (requires --literature-query)",
    )
    ran.add_argument(
        "--literature-query",
        help="the query to send to the literature provider, which you declare PUBLIC",
    )
    ran.add_argument("--symptom")
    ran.add_argument("--expected")
    ran.add_argument("--observed")
    ran.add_argument(
        "--episode",
        help=(
            "CONTINUE this suspended episode of yours in --project: resumed through its lifecycle, "
            "over its own hypotheses and inputs (no new inputs are taken). Omit to open a new "
            "episode, whose id is minted"
        ),
    )
    ran.add_argument("--trace", help="trace id; minted when omitted")
    ran.add_argument(
        "--sensitivity",
        choices=[label.value for label in SensitivityLabel],
        help=(
            "the classification of the goal and the files in this project: required to open "
            "an episode. A continuation keeps the episode's recorded classification; give it "
            "only for an episode opened before one was recorded"
        ),
    )
    ran.add_argument("--report", metavar="FILE", help="also write the report (Markdown) here")

    web = sub.add_parser(
        "web",
        help=(
            "the research workspace: start and continue research runs in a browser, on this "
            "machine -- as one researcher (--actor), or as each signed-in person (--accounts)"
        ),
    )
    who = web.add_mutually_exclusive_group(required=True)
    who.add_argument("--actor", help="one researcher: every request is made as this actor")
    who.add_argument(
        "--accounts",
        action="store_true",
        help=(
            "a laboratory: each person signs in to their own account (ADMIN or MEMBER); "
            "registration and password reset need mail (LAB_BRAIN_SMTP_*, or --mail-outbox)"
        ),
    )
    web.add_argument(
        "--mail-outbox",
        metavar="DIR",
        help=(
            "with --accounts and no LAB_BRAIN_SMTP_HOST: write account mail (verification "
            "and reset links) to this directory as .eml files for the operator to forward"
        ),
    )
    web.add_argument(
        "--public-url",
        help="with --accounts: the address emailed links point at (default http://HOST:PORT)",
    )
    web.add_argument(
        "--cookie-secure",
        action="store_true",
        help="with --accounts: reached over HTTPS, so cookies are sent only over HTTPS",
    )
    web.add_argument("--artifact-root", required=True, help="where raw bytes are stored")
    web.add_argument(
        "--domain",
        help=f"the product vertical (an entry point in {ENTRY_POINT_GROUP}); "
        "optional when exactly one is installed",
    )
    web.add_argument("--host", default="127.0.0.1", help="loopback only (default 127.0.0.1)")
    web.add_argument("--port", type=int, default=8765)
    web.add_argument(
        "--locale",
        default="en",
        choices=["en", "zh-TW"],
        help="the interface language a browser starts in (each browser may switch)",
    )
    web.add_argument(
        "--in-container",
        action="store_true",
        help=(
            "the container deployment: listen on 0.0.0.0 inside a container whose port is "
            "published on the host's loopback only; refused anywhere but inside a container"
        ),
    )
    web.add_argument(
        "--published-port",
        type=int,
        help="with --in-container: the host loopback port the browser uses (default --port)",
    )
    web.add_argument(
        "--host-gateway",
        action="append",
        default=[],
        metavar="NAME",
        help=(
            "with --in-container: a host name that is the machine running the container "
            "(host.docker.internal), so a model there may be declared LOCAL"
        ),
    )
    web.add_argument(
        "--credential-dir",
        metavar="DIR",
        help=(
            "keep model-provider keys a researcher pastes in this directory (the container "
            "deployment's credentials volume): one file per key, 0600, never in the database. "
            "Filesystem isolation, not encryption. Without it, a pasted key goes to the "
            "operating system's credential store where there is one, and is refused elsewhere"
        ),
    )
    web.add_argument(
        "--inference-deadline",
        type=_seconds,
        metavar="SECONDS",
        help=(
            "the longest one model call may wait for its answer (default 180). ONE deadline for "
            "the deployment: capability probes run in AI model settings are held to it, research "
            "calls of the active configuration time out at it, and a configuration whose model "
            "already needed longer for a required capability is not ready. A slow local model "
            "(CPU-only) needs a larger one"
        ),
    )
    web.add_argument(
        "--ollama-url",
        metavar="URL",
        help=(
            "this machine's Ollama (OpenAI-compatible /v1), offered as the local model in AI "
            "model settings (default http://127.0.0.1:11434/v1, or the container host's)"
        ),
    )

    admin = sub.add_parser(
        "admin",
        help=(
            "the deployment operator: actors, projects, memberships and LLM administrators "
            "(whoever holds the database credentials)"
        ),
    )
    admin_sub = admin.add_subparsers(dest="admin_command", required=True)
    actor = admin_sub.add_parser("actor", help="create or rename a person (a HUMAN actor)")
    actor.add_argument("actor_id")
    actor.add_argument("--name", required=True, help="display name")
    actor.add_argument(
        "--if-absent",
        action="store_true",
        help=(
            "only on the first start: leave an existing record exactly as it is (with "
            "accounts, the workspace manages it from then on)"
        ),
    )
    project = admin_sub.add_parser("project", help="create or update a project")
    project.add_argument("project_id")
    project.add_argument("--name", required=True)
    project.add_argument(
        "--privacy-mode",
        choices=["PRIVATE", "RESEARCH", "NOVELTY_AUDIT"],
        help="§14.2; a new project is PRIVATE (no egress) unless named",
    )
    member = admin_sub.add_parser(
        "member", help="set an actor's membership: exactly the clearance and scopes named"
    )
    member.add_argument("project_id")
    member.add_argument("actor_id")
    member.add_argument("--role", default="researcher")
    member.add_argument(
        "--if-absent",
        action="store_true",
        help=(
            "only on the first start: leave an existing record exactly as it is (with "
            "accounts, the workspace manages it from then on)"
        ),
    )
    member.add_argument(
        "--clearance",
        default="",
        help="comma-separated sensitivity labels the actor may read (default none)",
    )
    member.add_argument(
        "--scope",
        action="append",
        default=[],
        help="an approval scope, e.g. LLM_EGRESS (repeatable; default none)",
    )
    llm_admin = admin_sub.add_parser(
        "llm-admin", help="grant (or --revoke) administration of the deployment's LLM routes"
    )
    llm_admin.add_argument("actor_id")
    llm_admin.add_argument("--revoke", action="store_true")
    llm_admin.add_argument(
        "--if-absent",
        action="store_true",
        help="grant only if this person was never granted it (a later revocation stands)",
    )
    queue = admin_sub.add_parser(
        "review-queue",
        help="declare a project's review-queue policy (capacity, SLA, expiry) as a new version",
    )
    queue.add_argument("project_id")
    queue.add_argument(
        "--declared-by",
        required=True,
        help="the member whose standing decision authorises expiry under this policy",
    )
    queue.add_argument("--capacity", type=int, default=50)
    queue.add_argument("--sla-minutes", type=int, default=3 * 24 * 60)
    queue.add_argument("--expiry-minutes", type=int, default=14 * 24 * 60)
    queue.add_argument("--reviewer-minutes-per-day", type=int, default=60)
    queue.add_argument(
        "--if-absent", action="store_true", help="leave an existing active policy as it is"
    )
    flag = admin_sub.add_parser(
        "flag-analysis",
        help="record that a stored conclusion is wrong or unwarranted (it is never edited)",
    )
    flag.add_argument("failure_analysis_id")
    flag.add_argument(
        "--kind", required=True, choices=["FALSE_CONFIRMATION", "UNWARRANTED_CONFIRMATION"]
    )
    flag.add_argument("--statement", required=True)
    flag.add_argument("--evidence", action="append", required=True, help="repeatable")
    flag.add_argument("--actor", required=True, help="the person recording the flag")
    roles = admin_sub.add_parser(
        "db-roles",
        help=(
            "grant the services' database role row privileges only, and an auditor's role reads "
            "(run as the migrator; the operator creates both roles and their logins)"
        ),
    )
    roles.add_argument("--app-role", default="lab_brain_app")
    roles.add_argument("--reader-role", default="lab_brain_reader")
    roles.add_argument(
        "--verifier-role",
        help="003h: the automated signature verifier's role (reads; records verdicts only)",
    )
    boot = admin_sub.add_parser(
        "bootstrap-admin",
        help=(
            "the first administrator account (only while there is none), and a one-time link "
            "to set its password"
        ),
    )
    boot.add_argument("--email", required=True)
    boot.add_argument("--name", required=True, help="their display name")
    boot.add_argument(
        "--actor",
        help="bind the account to this existing person (their projects and history)",
    )
    boot.add_argument(
        "--public-url",
        default="http://127.0.0.1:8765",
        help="the workspace address the printed link points at",
    )
    audit = admin_sub.add_parser(
        "account-audit",
        help=(
            "A12: account and membership changes no account event explains, and the audit "
            "chain's head to record outside the database (011u; detects, prevents nothing)"
        ),
    )
    audit.add_argument("--since-seq", type=int, help="only audit rows after this one")
    audit.add_argument("--expect-head", help="SEQ:DIGEST recorded earlier; refused if rewritten")
    declare = admin_sub.add_parser(
        "declare-capabilities",
        help=(
            "011s: register the vertical's capability kinds as its domain pack declares them "
            "(schema owner only; without them no check can support a post-screening hypothesis)"
        ),
    )
    declare.add_argument(
        "--domain",
        help=f"the product vertical (an entry point in {ENTRY_POINT_GROUP}); "
        "default: the only one installed",
    )
    policies = admin_sub.add_parser(
        "register-policies",
        help=(
            "011x/011y: register the transition policies the product declares (the admission "
            "policy and the vertical's) and the vertical's diagnostic declaration sets that are "
            "not registered yet (schema owner only); list what the projection would refuse"
        ),
    )
    policies.add_argument(
        "--domain",
        help=f"the product vertical (an entry point in {ENTRY_POINT_GROUP}); "
        "default: the only one installed",
    )
    quarantine = admin_sub.add_parser(
        "quarantine",
        help=(
            "012t: record that a transition policy or declaration set the product does not "
            "declare (rows from before 011x/011y), or one belief event, no longer decides "
            "anything; the row is kept as written (schema owner only; append-only)"
        ),
    )
    quarantine.add_argument("kind", choices=("policy", "declaration-set", "event"))
    quarantine.add_argument("ref", help="policy_id@version, set_id@version, or the event id")
    quarantine.add_argument("--reason", required=True, help="why (kept with the record)")
    quarantine.add_argument("--actor", required=True, help="the person who decided it")
    quarantine.add_argument(
        "--domain",
        help=f"the product vertical (an entry point in {ENTRY_POINT_GROUP}); "
        "default: the only one installed",
    )
    enrol_verifier = admin_sub.add_parser(
        "enrol-verifier",
        help=(
            "003h: enrol, once, the automated signature verifier -- its public key and the "
            "database role it connects as (not the Owner's, a superuser's or the services'); "
            "every reader then counts a signed record only on its verdict (schema owner only)"
        ),
    )
    enrol_verifier.add_argument("--public-key", required=True, help="as `review keygen` printed")
    enrol_verifier.add_argument("--db-role", required=True, help="the verifier's database role")
    enrol_verifier.add_argument("--reason", required=True, help="why (kept with the record)")
    enrol_verifier.add_argument("--actor", required=True, help="the person who decided it")
    retire_verifier = admin_sub.add_parser(
        "retire-verifier",
        help=(
            "003h: retire a verifier; its verdicts recorded at or after --effective-at (default "
            "now; may be earlier) count for nothing (schema owner only; append-only)"
        ),
    )
    retire_verifier.add_argument("verifier_id")
    retire_verifier.add_argument("--effective-at", help="ISO time with a zone (default: now)")
    retire_verifier.add_argument("--reason", required=True, help="why (kept with the record)")
    retire_verifier.add_argument("--actor", required=True, help="the person who decided it")
    measurement_mode = admin_sub.add_parser(
        "measurement-mode",
        help=(
            "003g: record the measurement-provenance mode every reader applies, 'enrolled' "
            "(default) or 'strict' (schema owner only; append-only)"
        ),
    )
    measurement_mode.add_argument("mode", choices=("enrolled", "strict"))
    measurement_mode.add_argument("--reason", required=True, help="why (kept with the record)")
    measurement_mode.add_argument("--actor", required=True, help="the person who decided it")
    admin_sub.add_parser("show", help="list actors, projects, memberships, LLM administrators")
    return parser


_MEDIA_TYPES: Mapping[str, str] = {
    ".md": "text/markdown",
    ".txt": "text/plain",
    ".json": "application/json",
    ".csv": "text/csv",
}


def run_episode_open(
    service: IngestionService,
    *,
    project_id: str,
    actor_id: str,
    goal: str,
    trace_id: str,
    episode_id: str | None,
    fixtures: Sequence[Path],
    sensitivity: SensitivityLabel,
    out: TextIO,
) -> int:
    """Open the episode, ingest each file under its own Job, then print the derived inbox.

    One Job per file, keyed by the episode and the file's content hash, so re-running the same
    command resumes the same Jobs rather than creating duplicates (UX-001's idempotency).
    """
    try:
        episode = service.open_episode(
            project_id=project_id, goal=goal, trace_id=trace_id, episode_id=episode_id
        )
    except EpisodeStoreError as taken:
        # The id names another episode. Nothing of it is printed and nothing is ingested into it.
        print(f"lab-brain: {taken}", file=out)
        return 1
    print(f"episode   {episode.episode_id}", file=out)
    print(f"trace     {episode.trace_id}", file=out)
    print(f"project   {episode.project_id}", file=out)
    failed = 0
    for path in fixtures:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        job = service.submit(
            project_id=project_id,
            actor_id=actor_id,
            idempotency_key=f"episode:{episode.episode_id}:{digest}",
            trace_id=trace_id,
            episode_id=episode.episode_id,
        )
        result = service.ingest(
            data,
            job_id=job.job_id,
            actor_id=actor_id,
            sensitivity_label=sensitivity,
            uri=path.resolve().as_uri(),
            media_type=_MEDIA_TYPES.get(path.suffix.lower(), "application/octet-stream"),
        )
        artifact = result.artifact.artifact_id if result.artifact is not None else "-"
        state = "SUCCEEDED" if result.succeeded else "NOT SUCCEEDED"
        print(f"ingested  {path.name}  job={job.job_id}  artifact={artifact}  {state}", file=out)
        failed += 0 if result.succeeded else 1
    print("", file=out)
    try:
        view = service.inbox(actor_id=actor_id, project_id=project_id)
    except ScientificReadRefused:
        print(f"No inbox for {actor_id} in {project_id}.", file=out)
        return 1
    run_inbox(
        view.items,
        jobs_for=view.jobs_for,
        open_review_ids=view.open_review_ids,
        blocking_conflict_ids=view.blocking_conflict_ids,
        out=out,
    )
    return 0 if failed == 0 else 1


_DOCUMENT_KINDS: Mapping[str, TrustClass] = {
    "measurement": TrustClass.INTERNAL_MEASUREMENT,
    "run_record": TrustClass.INTERNAL_RUN,
    "note": TrustClass.EXPERT_HEURISTIC,
}


def run_research(
    service: ResearchEpisodeService,
    request: ResearchRequest,
    *,
    out: TextIO,
    report_path: Path | None = None,
) -> int:
    """Run one episode and print its report. The service decides everything; this prints it."""
    try:
        report = service.run(request)
    except ScientificReadRefused:
        # One message for every refusal reason -- see `inbox`.
        print(f"No research for {request.actor_id} in {request.project_id}.", file=out)
        return 1
    except (ContinuationRefused, QuestionNotCleared) as refused:
        # `EpisodeNotContinuable` is one message for an unknown id, another project's episode and
        # another actor's; the others are about the actor's own episode.
        print(str(refused), file=out)
        return 1
    text = render_markdown(report)
    if report_path is not None:
        report_path.write_text(text, encoding="utf-8")
    _emit(out, text)
    return 0


def _emit(out: TextIO, text: str) -> None:
    """Write the report even to a console that cannot encode every character in it.

    The report quotes the user's documents, which may be in any language; a terminal whose code
    page lacks a character gets a replacement rather than a traceback. `--report` is always UTF-8.
    """
    try:
        out.write(text + "\n")
    except UnicodeEncodeError:
        encoding = getattr(out, "encoding", None) or "ascii"
        out.write(text.encode(encoding, errors="replace").decode(encoding) + "\n")


#: What a continuation cannot carry: it resumes the episode's own inputs and framing.
_NEW_INPUTS: tuple[tuple[str, str], ...] = (
    ("measurement", "--measurement"),
    ("run_record", "--run-record"),
    ("note", "--note"),
    ("verification_input", "--verification-input"),
    ("literature_corpus", "--literature-corpus"),
    ("literature_query", "--literature-query"),
    ("symptom", "--symptom"),
    ("expected", "--expected"),
    ("observed", "--observed"),
)


def _research_request(args: argparse.Namespace) -> ResearchRequest:
    if args.episode:
        given = [flag for attribute, flag in _NEW_INPUTS if getattr(args, attribute)]
        if given:
            raise ConfigurationError(
                f"--episode continues an episode over its own inputs; {', '.join(given)} "
                "cannot be added to it. New evidence to debate is a new episode: omit --episode."
            )
    elif not args.goal:
        raise ConfigurationError("--goal is required to open an episode")
    elif not args.sensitivity:
        raise ConfigurationError(
            "--sensitivity is required to open an episode: the question is classified "
            "explicitly, never filed under a default"
        )
    documents: list[InputDocument] = []
    for option, trust_class in _DOCUMENT_KINDS.items():
        for name in getattr(args, option):
            path = Path(name)
            documents.append(
                InputDocument(
                    name=path.name,
                    data=path.read_bytes(),
                    media_type=_MEDIA_TYPES.get(path.suffix.lower(), "application/octet-stream"),
                    uri=path.resolve().as_uri(),
                    trust_class=trust_class,
                )
            )
    verification = None
    if args.verification_input:
        path = Path(args.verification_input)
        verification = (path.name, path.read_bytes())
    literature = None
    if args.literature_corpus or args.literature_query:
        if not (args.literature_corpus and args.literature_query):
            raise ConfigurationError(
                "--literature-corpus and --literature-query go together: a provider is only "
                "searched with a query you declare public"
            )
        # A provider package, not a DomainPack: `interfaces -> tool_providers` is permitted.
        from lab_brain.tool_providers.literature import LiteratureCorpusAdapter
        from lab_brain.tool_providers.literature import declaration as literature_declaration

        corpus = Path(args.literature_corpus)
        literature = LiteratureRequest(
            adapter=LiteratureCorpusAdapter.from_file(corpus, now=utc_now),
            declaration=literature_declaration(),
            query=args.literature_query,
            description=f"the local literature corpus file {corpus.name} (no network)",
        )
    return ResearchRequest(
        project_id=args.project,
        actor_id=args.actor,
        goal=args.goal or "",
        documents=tuple(documents),
        verification_input=verification,
        literature=literature,
        episode_id=args.episode,
        trace_id=args.trace,
        sensitivity=SensitivityLabel(args.sensitivity) if args.sensitivity else None,
        symptom=args.symptom,
        expected_behavior=args.expected,
        observed_behavior=args.observed,
        # The operator's command line attests no signed-in session (`011n`).
        provenance=RunProvenance.operator_cli(),
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    out: TextIO | None = None,
    env: Mapping[str, str] | None = None,
    connect: Callable[[Settings], Any] | None = None,
) -> int:
    """Entry point. Returns an exit code rather than calling `sys.exit`, so it is testable.

    THE CONNECTION IS OPENED HERE AND NOWHERE ELSE, and never at import time: `--help` must not
    need a database, and importing this module must not either. `env` and `connect` are
    parameters so an integration test can drive the real `main` against a real database without
    mutating the process environment -- which is the difference between testing the entry point
    and testing a function the entry point happens to call.

    A configuration problem exits 2 with a sentence naming the variable. `explain` exits 1 for a
    reference this actor cannot see, which is the same answer for an id that never existed and an
    id in another project (§17.24).

    THE CONNECTION IS CLOSED ON EVERY PATH. A CLI that leaks one is a CLI that holds a server-side
    transaction open until the shell exits, and `inbox` is exactly the command somebody leaves
    running in a loop.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    stream = out or sys.stdout
    opener = connect or open_connection

    if args.command == "review" and args.review_command == "keygen":
        # A key is made on the person's own machine and recorded nowhere: no database.
        return run_keygen(args, out=stream, env=os.environ if env is None else env)
    if args.command == "interaction-key":
        # The web tier's signing key and its pinned authorities: files only, no database.
        return key_lifecycle.run(args, out=stream, env=os.environ if env is None else env)

    try:
        settings = read_settings(os.environ if env is None else env)
    except ConfigurationError as exc:
        print(f"lab-brain: {exc}", file=stream)
        return 2

    # The review authorities are read once, before anything connects: a deployment that meant to
    # pin an authority and could not would otherwise fail closed without saying why.
    try:
        trust = ReviewerTrust.configured_at(settings.review_authorities)
    except (IdentityUnverified, OSError) as exc:
        print(
            f"lab-brain: the review authorities file {settings.review_authorities!r} cannot be "
            f"used: {exc}",
            file=stream,
        )
        return 2

    try:
        connection = opener(settings)
    except ConfigurationError as exc:
        print(f"lab-brain: {exc}", file=stream)
        return 2

    if args.command == "web":
        # The database answered; the workspace opens its own connection per request.
        connection.close()
        return run_web(
            args,
            settings=settings,
            connect=opener,
            out=stream,
            env=os.environ if env is None else env,
        )

    try:
        if args.command == "admin":
            connection.autocommit = True
            return run_admin(args, connection, out=stream)
        if args.command == "verifier":
            return run_verifier(
                args,
                connection,
                out=stream,
                trust=trust,
                env=os.environ if env is None else env,
            )
        if args.command == "review":
            # The resolve function writes three rows in one statement; autocommit, as the other
            # durable stores require.
            connection.autocommit = True
            return run_review(
                args,
                connection,
                out=stream,
                trust=trust,
                env=os.environ if env is None else env,
            )
        if args.command == "research":
            try:
                factory = load_vertical_factory(args.domain or _only_vertical())
                request = _research_request(args)
            except (VerticalNotFound, ConfigurationError, OSError) as exc:
                print(f"lab-brain: {exc}", file=stream)
                return 2
            # The verification stores require autocommit, as every M4 caller runs them; the
            # ingestion writes keep their own explicit transactions either way.
            connection.autocommit = True
            # The CLI never reaches a language model (T-UX-006): it reasons only with the local
            # catalog reasoner. While an LLM runtime is ACTIVE for this deployment, a CLI run
            # would silently reason with something other than what is active -- so it refuses,
            # exit 2, before anything is written.
            active = active_runtime_name(connection)
            if active is not None:
                print(
                    f"lab-brain: the LLM runtime {active!r} is active in this deployment, and the "
                    "command line never calls a language model. Run this research from the "
                    "workspace (lab-brain web), or deactivate the runtime to use the local "
                    "catalog reasoner.",
                    file=stream,
                )
                return 2
            return run_research(
                ResearchEpisodeService(
                    connection=connection,
                    artifact_store=LocalArtifactStore(Path(args.artifact_root).resolve()),
                    vertical_factory=factory,
                    reviewer_trust=trust,
                ),
                request,
                out=stream,
                report_path=Path(args.report) if args.report else None,
            )
        if args.command == "episode":
            return run_episode_open(
                IngestionService(
                    connection=connection,
                    artifact_store=LocalArtifactStore(Path(args.artifact_root).resolve()),
                ),
                project_id=args.project,
                actor_id=args.actor,
                goal=args.goal,
                trace_id=args.trace,
                episode_id=args.episode,
                fixtures=tuple(Path(f) for f in args.fixtures),
                sensitivity=SensitivityLabel(args.sensitivity),
                out=stream,
            )
        service = IngestionService(connection=connection, artifact_store=_NoArtifactStore())
        if args.command == "inbox":
            try:
                view = service.inbox(actor_id=args.actor, project_id=args.project)
            except ScientificReadRefused:
                # ONE MESSAGE FOR EVERY REFUSAL. An unknown actor, a disabled account, a revoked
                # membership and a member of some other project all get this sentence, and it
                # says nothing about whether the project exists or holds anything. Naming the
                # reason would be a directory of projects and of who belongs to them.
                print(
                    f"No inbox for {args.actor} in {args.project}.",
                    file=stream,
                )
                return 1
            return run_inbox(
                view.items,
                jobs_for=view.jobs_for,
                open_review_ids=view.open_review_ids,
                blocking_conflict_ids=view.blocking_conflict_ids,
                out=stream,
            )
        return run_explain(
            service.diagnostics(),
            args.error_id,
            actor_id=args.actor,
            project_id=args.project,
            technical=args.technical,
            out=stream,
        )
    finally:
        connection.close()


def run_web(
    args: argparse.Namespace,
    *,
    settings: Settings,
    connect: Callable[[Settings], Any],
    out: TextIO,
    serve: Callable[..., None] | None = None,
    env: Mapping[str, str] | None = None,
) -> int:
    """Start the research workspace (`lab_brain.interfaces.web`) and serve until interrupted."""
    from lab_brain.interfaces.web import Workspace, allowed_hosts
    from lab_brain.interfaces.web import serve as serve_workspace

    try:
        factory = load_vertical_factory(args.domain or _only_vertical())
    except (VerticalNotFound, ConfigurationError) as exc:
        print(f"lab-brain: {exc}", file=out)
        return 2
    container = bool(getattr(args, "in_container", False))
    gateways = tuple(getattr(args, "host_gateway", ()) or ())
    if gateways and not container:
        print(
            "lab-brain: --host-gateway names the machine a container runs on, and applies only "
            "with --in-container",
            file=out,
        )
        return 2
    # In a container the browser reaches the workspace through the host's loopback port, so that
    # is the Host it must name; outside one, the port it binds.
    published = getattr(args, "published_port", None) or args.port
    credential_dir = getattr(args, "credential_dir", None)
    accounts = None
    if getattr(args, "accounts", False):
        from lab_brain.accounts.mail import mailer_from
        from lab_brain.interfaces.web.app import AccountsConfig

        outbox = getattr(args, "mail_outbox", None)
        try:
            mailer = mailer_from(
                os.environ if env is None else env, outbox=Path(outbox) if outbox else None
            )
        except (ValueError, OSError) as exc:
            print(f"lab-brain: account mail: {exc}", file=out)
            return 2
        host = "127.0.0.1" if container else args.host
        accounts = AccountsConfig(
            mailer=mailer,
            base_url=getattr(args, "public_url", None) or f"http://{host}:{published}",
            cookie_secure=bool(getattr(args, "cookie_secure", False)),
        )
        if mailer is None:
            print(
                "lab-brain: no account mail configured (LAB_BRAIN_SMTP_* or --mail-outbox): "
                "registration and password reset stay closed",
                file=out,
            )
    workspace = Workspace(
        actor_id=args.actor,
        accounts=accounts,
        settings=settings,
        connect=connect,
        artifact_root=Path(args.artifact_root),
        vertical_factory=factory,
        allowed_hosts=allowed_hosts("127.0.0.1" if container else args.host, published),
        default_locale=args.locale,
        local_hosts=gateways,
        credential_dir=Path(credential_dir) if credential_dir else None,
        ollama_url=getattr(args, "ollama_url", None) or None,
        inference_deadline=getattr(args, "inference_deadline", None),
    )
    print(
        f"Research workspace for {args.actor or 'signed-in accounts'}: http://"
        f"{'127.0.0.1' if container else args.host}:{published}/ (Ctrl+C stops it)",
        file=out,
    )
    try:
        # `container` only when set: the accepted call is exactly the loopback one.
        extra = {"container": True} if container else {}
        (serve or serve_workspace)(workspace, host=args.host, port=args.port, **extra)
    except ConfigurationError as exc:
        print(f"lab-brain: {exc}", file=out)
        return 2
    except KeyboardInterrupt:  # pragma: no cover - interactive
        pass
    return 0


def run_admin(args: argparse.Namespace, connection: Any, *, out: TextIO) -> int:
    """`lab-brain admin ...`: the operator's decisions, explicit and recorded (`deployment`)."""
    from lab_brain.interfaces import deployment

    try:
        if (
            args.admin_command == "actor"
            and args.if_absent
            and deployment.exists(connection, "actors", actor_id=args.actor_id)
        ):
            lines = [f"actor {args.actor_id} exists; left as it is"]
        elif args.admin_command == "actor":
            lines = [deployment.ensure_actor(connection, args.actor_id, args.name)]
        elif args.admin_command == "project":
            lines = [
                deployment.ensure_project(connection, args.project_id, args.name, args.privacy_mode)
            ]
        elif (
            args.admin_command == "member"
            and args.if_absent
            and deployment.exists(
                connection,
                "project_memberships",
                actor_id=args.actor_id,
                project_id=args.project_id,
            )
        ):
            lines = [f"membership {args.actor_id} in {args.project_id} exists; left as it is"]
        elif args.admin_command == "member":
            lines = [
                deployment.set_membership(
                    connection,
                    args.project_id,
                    args.actor_id,
                    role=args.role,
                    clearance=[x.strip() for x in args.clearance.split(",") if x.strip()],
                    scopes=args.scope,
                )
            ]
        elif (
            args.admin_command == "llm-admin"
            and args.if_absent
            and deployment.exists(connection, "llm_administrators", actor_id=args.actor_id)
        ):
            lines = [f"{args.actor_id} was granted LLM administration before; left as it is"]
        elif args.admin_command == "llm-admin":
            change = deployment.revoke_llm_admin if args.revoke else deployment.grant_llm_admin
            lines = [change(connection, args.actor_id, utc_now())]
        elif args.admin_command == "review-queue":
            lines = [
                deployment.declare_review_queue(
                    connection,
                    args.project_id,
                    declared_by=args.declared_by,
                    at=utc_now(),
                    capacity=args.capacity,
                    sla_minutes=args.sla_minutes,
                    expiry_minutes=args.expiry_minutes,
                    reviewer_minutes_per_day=args.reviewer_minutes_per_day,
                    if_absent=args.if_absent,
                )
            ]
        elif args.admin_command == "flag-analysis":
            lines = [
                deployment.flag_analysis(
                    connection,
                    args.failure_analysis_id,
                    kind=args.kind,
                    statement=args.statement,
                    evidence=args.evidence,
                    recorded_by=args.actor,
                )
            ]
        elif args.admin_command == "db-roles":
            lines = deployment.grant_database_roles(
                connection,
                app_role=args.app_role,
                reader_role=args.reader_role,
                verifier_role=args.verifier_role,
            )
        elif args.admin_command == "bootstrap-admin":
            lines = _bootstrap_admin(args, connection)
        elif args.admin_command == "account-audit":
            from lab_brain.accounts import change_audit

            lines, intact = change_audit.report(
                connection, since_seq=args.since_seq, expect_head=args.expect_head
            )
            if not intact:
                raise deployment.OperatorRefused("\n".join(lines))
        elif args.admin_command == "declare-capabilities":
            lines = _declare_capabilities(args, connection)
        elif args.admin_command == "register-policies":
            lines = _register_policies(args, connection)
        elif args.admin_command == "quarantine":
            lines = [_quarantine(args, connection)]
        elif args.admin_command == "enrol-verifier":
            lines = deployment.enrol_verifier(
                connection,
                public_key=args.public_key,
                db_role=args.db_role,
                reason=args.reason,
                actor_id=args.actor,
            )
        elif args.admin_command == "retire-verifier":
            lines = deployment.retire_verifier(
                connection,
                args.verifier_id,
                effective_at=args.effective_at,
                reason=args.reason,
                actor_id=args.actor,
            )
        elif args.admin_command == "measurement-mode":
            lines = deployment.measurement_mode(
                connection, args.mode, reason=args.reason, actor_id=args.actor
            )
        else:
            lines = deployment.describe(connection)
    except deployment.OperatorRefused as refused:
        print(f"lab-brain: {refused}", file=out)
        return 2
    for line in lines:
        print(line, file=out)
    return 0


def _bootstrap_admin(args: argparse.Namespace, connection: Any) -> list[str]:
    """The operator's first administrator: no password is ever typed here or printed --
    a one-time link sets it, and is printed for the operator to open (it is not mailed: the
    operator vouches for the address)."""
    from lab_brain.accounts.service import AccountRefused, AccountService
    from lab_brain.interfaces import deployment

    base = args.public_url.rstrip("/")
    service = AccountService(connection, mailer=None, base_url=base)
    try:
        account, token = service.bootstrap_admin(
            email=args.email, display_name=args.name, actor_id=args.actor
        )
    except AccountRefused as refused:
        raise deployment.OperatorRefused(refused.detail or refused.code) from None
    return [
        f"administrator {account.email} ({account.actor_id}) created, active",
        "set their password, once, within 24 hours, at:",
        f"  {base}/password/reset?token={token}",
    ]


def _declare_capabilities(args: argparse.Namespace, connection: Any) -> list[str]:
    """`admin declare-capabilities`: the operator registers the declared kinds (`011s`)."""
    from lab_brain.interfaces import deployment
    from lab_brain.research.service import declare_vertical_capabilities
    from lab_brain.storage.postgres.capabilities import CapabilityStoreError

    try:
        factory = load_vertical_factory(args.domain or _only_vertical())
    except (VerticalNotFound, ConfigurationError) as exc:
        raise deployment.OperatorRefused(str(exc)) from exc
    vertical = factory(outputs=None, jobs=None, broker=None, now=lambda: dt.datetime.now(dt.UTC))
    try:
        with connection.transaction():
            undeclared = declare_vertical_capabilities(connection, vertical)
    except CapabilityStoreError as refused:
        raise deployment.OperatorRefused(str(refused)) from refused
    declared = sorted(
        c.capability_id
        for c in vertical.planning_capabilities
        if c.capability_id not in set(undeclared)
    )
    lines = [f"declared  {capability}" for capability in declared]
    lines += [f"UNDECLARED  {capability}" for capability in sorted(undeclared)]
    if undeclared:
        raise deployment.OperatorRefused("\n".join(lines))
    return lines


def _register_policies(args: argparse.Namespace, connection: Any) -> list[str]:
    """`admin register-policies`: the operator registers the declared transition policies
    (`011x`, G0 F2). Idempotent: a policy already registered is left exactly as it is."""
    from lab_brain.core.repositories import SqlTransitionPolicyStore
    from lab_brain.core.repositories.warrants import SqlDeclarationSetStore, WarrantStoreError
    from lab_brain.interfaces import deployment
    from lab_brain.research.service import (
        PolicyRegistrationRefused,
        declared_policies,
        register_vertical_policies,
    )

    try:
        factory = load_vertical_factory(args.domain or _only_vertical())
    except (VerticalNotFound, ConfigurationError) as exc:
        raise deployment.OperatorRefused(str(exc)) from exc
    vertical = factory(outputs=None, jobs=None, broker=None, now=lambda: dt.datetime.now(dt.UTC))
    try:
        with connection.transaction():
            registered = set(register_vertical_policies(connection, vertical))
            # The declarations the database's confirmation rule reads (`011y`, G0 R-2). Closed:
            # a registered set this code does not declare refuses here as it refuses every run.
            sets = set(
                SqlDeclarationSetStore(connection).ensure(
                    vertical.declaration_sets, vertical.active_declarations
                )
            )
    except (PolicyRegistrationRefused, WarrantStoreError) as refused:
        raise deployment.OperatorRefused(str(refused)) from refused
    lines = []
    declared = {(p.policy_id, p.version): p for p in declared_policies(vertical)}
    for policy in declared.values():
        name = f"{policy.policy_id}@{policy.version}"
        lines.append(f"{'registered' if name in registered else 'present   '}  {name}")
    for declarations in vertical.declaration_sets:
        name = f"declaration set {declarations.ref}"
        lines.append(f"{'registered' if declarations.ref in sets else 'present   '}  {name}")
    # For the operator's audit: rows this product does not declare -- registered by hand, by a
    # test, or (before `011x`) by whoever held the services' role -- and rows registered under a
    # declared name that are not the code's declaration. Listed, never touched; the product's
    # belief projection refuses every event under them (UNDECLARED_POLICY, G0 R-3), so each line
    # says how many recorded decisions and events that is.
    # A row the owner quarantined (`012t`) is listed as such: the projection skips its events.
    store = SqlTransitionPolicyStore(connection)
    for policy_id, version, decisions, events, quarantined in connection.execute(
        "SELECT p.policy_id, p.version,"
        " (SELECT count(*) FROM belief_transition_decisions d"
        "   WHERE d.policy_id = p.policy_id AND d.policy_version = p.version),"
        " (SELECT count(*) FROM belief_revision_events e"
        "   WHERE e.policy_id = p.policy_id AND e.policy_version = p.version),"
        " (SELECT q.reason FROM owner_quarantines q WHERE q.subject_kind = 'TRANSITION_POLICY'"
        "   AND q.subject_id = p.policy_id AND q.subject_version = p.version)"
        " FROM transition_policies p ORDER BY 1, 2"
    ).fetchall():
        code = declared.get((str(policy_id), str(version)))
        if code is not None and store.get(str(policy_id), str(version)) == code:
            continue
        kind = "undeclared" if code is None else "DIFFERS   "
        if quarantined is not None:
            lines.append(
                f"{kind}  {policy_id}@{version}  (quarantined: {quarantined}; skipped by the "
                f"projection: {decisions} decision(s), {events} event(s))"
            )
            continue
        lines.append(
            f"{kind}  {policy_id}@{version}  (refused by the projection: {decisions} "
            f"decision(s), {events} event(s))"
        )
    return lines


def _quarantine(args: argparse.Namespace, connection: Any) -> str:
    """`admin quarantine`: the schema owner's record that a row no longer decides anything
    (`012t`, G0 T-3/T-2). A policy or declaration set the installed vertical declares is
    refused: quarantine is for rows nobody reviewed as code."""
    from lab_brain.interfaces import deployment
    from lab_brain.research.service import declared_policies

    declared: set[str] = set()
    if args.kind != "event":
        try:
            factory = load_vertical_factory(args.domain or _only_vertical())
        except (VerticalNotFound, ConfigurationError) as exc:
            raise deployment.OperatorRefused(str(exc)) from exc
        vertical = factory(
            outputs=None, jobs=None, broker=None, now=lambda: dt.datetime.now(dt.UTC)
        )
        declared = {f"{p.policy_id}@{p.version}" for p in declared_policies(vertical)} | {
            s.ref for s in vertical.declaration_sets
        }
    return deployment.quarantine(
        connection,
        args.kind,
        args.ref,
        reason=args.reason,
        actor_id=args.actor,
        declared=declared,
    )


def _only_vertical() -> str:
    from importlib.metadata import entry_points

    names = sorted(ep.name for ep in entry_points(group=ENTRY_POINT_GROUP))
    if len(names) != 1:
        raise VerticalNotFound(
            f"--domain is required: installed product verticals are {names or 'none'}"
        )
    return names[0]


class _NoArtifactStore:
    """An artifact store that refuses every operation, for read-only commands.

    `IngestionService` requires one because ingesting is what it mostly does. Neither `inbox` nor
    `explain` touches bytes, so wiring a real store here would mean the CLI needed object-storage
    credentials to print a table -- and a command that holds credentials it never uses is a
    credential nobody notices has leaked.

    REFUSES LOUDLY RATHER THAN RETURNING SOMETHING EMPTY, including `discard`, which the real
    protocol requires to be total and non-raising. That requirement is about a compensating action
    after bytes were staged; nothing here ever stages any, so reaching `discard` would mean a
    read-only command had taken the write path -- which is worth a traceback rather than a silent
    success.
    """

    def stage(self, data: bytes) -> Any:
        return self._refuse()

    def promote(self, staging_id: str, content_hash: str) -> str:
        return str(self._refuse())

    def discard(self, staging_id: str) -> None:
        self._refuse()

    def open(self, content_hash: str) -> Any:
        return self._refuse()

    def exists(self, content_hash: str) -> bool:
        return bool(self._refuse())

    def list_staged(self) -> Any:
        return self._refuse()

    def _refuse(self) -> Any:
        raise NotImplementedError(
            "the read-only CLI has no artifact store; `inbox` and `explain` read durable rows "
            "and never bytes"
        )


def run_inbox(
    items: Sequence[IngestionItem],
    *,
    jobs_for: Callable[[str], Sequence[Job]] | None = None,
    open_review_ids: frozenset[str] = frozenset(),
    blocking_conflict_ids: frozenset[str] = frozenset(),
    out: TextIO,
) -> int:
    rows = build_inbox(
        items,
        jobs_for=jobs_for,
        open_review_ids=open_review_ids,
        blocking_conflict_ids=blocking_conflict_ids,
    )
    render_inbox(rows, out=out)
    return 0


def run_explain(
    service: DiagnosticsService,
    error_id: str,
    *,
    actor_id: str,
    project_id: str,
    technical: bool = False,
    out: TextIO,
) -> int:
    return render_explanation(
        service,
        error_id,
        actor_id=actor_id,
        project_id=project_id,
        technical=technical,
        out=out,
    )


def catalog() -> MessageCatalog:
    return default_catalog()


__all__ = [
    "InboxRow",
    "build_inbox",
    "build_parser",
    "catalog",
    "main",
    "render_explanation",
    "render_inbox",
    "run_episode_open",
    "run_explain",
    "run_inbox",
    "run_research",
    "run_web",
    "summarise",
]
