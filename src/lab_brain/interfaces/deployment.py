"""The deployment operator's commands (`lab-brain admin ...`): who exists, which projects exist,
who belongs to which with what clearance and approval scopes, and who administers the language-
model routes.

THE OPERATOR IS WHOEVER HOLDS THE DATABASE CREDENTIALS. That is already the trust root of every
command-line process (`LAB_BRAIN_DATABASE_URL`) and of the workspace, which acts as the actor it was
started as. These commands make the operator's decisions explicit and recorded instead of leaving
them to hand-written SQL -- the only way a deployment could be set up before them.

EXPLICIT, AND NEVER IMPLIED. A membership grants exactly the clearance and approval scopes named:
nothing defaults to broad access, `approval_scopes` stays a set of NAMED scopes (`LLM_EGRESS`,
`BUDGET_OVERRUN`, `VIEW_TECHNICAL_DIAGNOSTICS`), and a name the system does not know is refused
rather than stored to grant nothing silently. LLM administration is its own grant (`012f`), to an
active HUMAN actor, revoked rather than deleted. A project is created in PRIVATE mode unless another
mode is named.

Every command is idempotent: run twice with the same arguments, the second run changes nothing and
says so.

THE REVIEW QUEUE IS DECLARED HERE TOO (Causal Warrant Gate V1.1). A project's review-queue policy
-- capacity, SLA, expiry, and the person whose standing decision authorises automatic expiry -- is
what lets a DIAGNOSTIC_WARRANT question be asked at all (`012o` refuses one with no deadline). A
new declaration is a new version; the one it replaces is deactivated, never edited, so every item
already queued keeps the deadline it was given. `flag-analysis` records that a stored conclusion
is wrong or unwarranted without touching it (`012p`).

LEAST-PRIVILEGE DATABASE ACCESS (V1.1). `db-roles` grants the services' role row privileges only
and an auditor's role reads, so the database's own rules bind every service: see
`grant_database_roles`. Connecting the services as that role is the deployment's decision.
"""

from __future__ import annotations

import datetime as dt
import re
import uuid
from collections.abc import Collection, Sequence
from typing import Any

from lab_brain.core.budget import BUDGET_OVERRUN_SCOPE
from lab_brain.core.models.enums import SensitivityLabel
from lab_brain.security.egress import LLM_EGRESS_SCOPE
from lab_brain.surface.disclosure import VIEW_TECHNICAL_SCOPE

PRIVACY_MODES = ("PRIVATE", "RESEARCH", "NOVELTY_AUDIT")

#: The approval scopes the system reads. Anything else would be stored and grant nothing.
KNOWN_SCOPES = (BUDGET_OVERRUN_SCOPE, LLM_EGRESS_SCOPE, VIEW_TECHNICAL_SCOPE)


class OperatorRefused(ValueError):
    """The operator's request is refused as asked. Nothing was written."""


#: The tables `exists` may be asked about, and the columns it may match on.
_EXISTS = {
    "actors": ("actor_id",),
    "project_memberships": ("actor_id", "project_id"),
    "llm_administrators": ("actor_id",),
}


def exists(c: Any, table: str, **match: str) -> bool:
    """Whether any row of `table` matches -- for `--if-absent`, which writes only on a first
    start and leaves what the workspace has managed since exactly as it is."""
    columns = _EXISTS[table]
    if not match or set(match) - set(columns):
        raise ValueError(f"{table} is matched on {columns}")
    where = " AND ".join(f"{k} = %s" for k in match)
    return bool(
        c.execute(f"SELECT 1 FROM {table} WHERE {where} LIMIT 1", tuple(match.values())).fetchone()
    )


def ensure_actor(c: Any, actor_id: str, display_name: str) -> str:
    """A HUMAN actor, active. Created, renamed, or unchanged."""
    if not actor_id.startswith("act:") or len(actor_id) > 200:
        raise OperatorRefused(f"an actor id looks like act:<name>, not {actor_id!r}")
    row = c.execute(
        "SELECT actor_type, display_name, active FROM actors WHERE actor_id = %s", (actor_id,)
    ).fetchone()
    if row is None:
        c.execute(
            "INSERT INTO actors (actor_id, actor_type, display_name, active)"
            " VALUES (%s, 'HUMAN', %s, TRUE)",
            (actor_id, display_name),
        )
        return f"created actor {actor_id} (HUMAN)"
    if row[0] != "HUMAN":
        raise OperatorRefused(f"{actor_id} is a {row[0]} actor, not a person")
    if not row[2]:
        raise OperatorRefused(
            f"{actor_id} is deactivated; reactivating an account is not done by this command"
        )
    if row[1] == display_name:
        return f"actor {actor_id} unchanged"
    c.execute("UPDATE actors SET display_name = %s WHERE actor_id = %s", (display_name, actor_id))
    return f"actor {actor_id} renamed"


def ensure_project(c: Any, project_id: str, name: str, privacy_mode: str | None = None) -> str:
    """A project. Created PRIVATE unless a mode is named; an existing one is renamed and, when a
    mode is named, set to it."""
    if not project_id.startswith("prj:") or len(project_id) > 200:
        raise OperatorRefused(f"a project id looks like prj:<name>, not {project_id!r}")
    if privacy_mode is not None and privacy_mode not in PRIVACY_MODES:
        raise OperatorRefused(f"a privacy mode is one of {', '.join(PRIVACY_MODES)}")
    row = c.execute(
        "SELECT name, privacy_mode, archived_at FROM projects WHERE project_id = %s", (project_id,)
    ).fetchone()
    if row is None:
        c.execute(
            "INSERT INTO projects (project_id, name, privacy_mode) VALUES (%s, %s, %s)",
            (project_id, name, privacy_mode or "PRIVATE"),
        )
        return f"created project {project_id} ({privacy_mode or 'PRIVATE'} mode)"
    if row[2] is not None:
        raise OperatorRefused(f"project {project_id} is archived")
    wanted = (name, privacy_mode or row[1])
    if (row[0], row[1]) == wanted:
        return f"project {project_id} unchanged"
    c.execute(
        "UPDATE projects SET name = %s, privacy_mode = %s WHERE project_id = %s",
        (*wanted, project_id),
    )
    return f"project {project_id} set to {wanted[1]} mode, named {name!r}"


def set_membership(
    c: Any,
    project_id: str,
    actor_id: str,
    *,
    role: str,
    clearance: Sequence[str],
    scopes: Sequence[str],
) -> str:
    """The actor's membership of the project: exactly this clearance and these scopes, active."""
    labels = sorted(set(clearance))
    unknown = [x for x in labels if x not in {s.value for s in SensitivityLabel}]
    if unknown:
        raise OperatorRefused(f"unknown sensitivity label(s): {', '.join(unknown)}")
    granted = sorted(set(scopes))
    unknown = [x for x in granted if x not in KNOWN_SCOPES]
    if unknown:
        raise OperatorRefused(
            f"unknown approval scope(s): {', '.join(unknown)}; known: {', '.join(KNOWN_SCOPES)}"
        )
    for table, key, value in (
        ("actors", "actor_id", actor_id),
        ("projects", "project_id", project_id),
    ):
        if c.execute(f"SELECT 1 FROM {table} WHERE {key} = %s", (value,)).fetchone() is None:
            raise OperatorRefused(f"no {table[:-1]} {value}")
    row = c.execute(
        "SELECT role, sensitivity_clearance, approval_scopes, active FROM project_memberships"
        " WHERE actor_id = %s AND project_id = %s",
        (actor_id, project_id),
    ).fetchone()
    wanted = (role, labels, granted, True)
    if row is not None and (row[0], sorted(row[1] or ()), sorted(row[2] or ()), row[3]) == wanted:
        return f"membership {actor_id} in {project_id} unchanged"
    c.execute(
        "INSERT INTO project_memberships"
        " (actor_id, project_id, role, sensitivity_clearance, approval_scopes, active)"
        " VALUES (%s, %s, %s, %s, %s, TRUE)"
        " ON CONFLICT (actor_id, project_id) DO UPDATE SET role = EXCLUDED.role,"
        " sensitivity_clearance = EXCLUDED.sensitivity_clearance,"
        " approval_scopes = EXCLUDED.approval_scopes, active = TRUE",
        (actor_id, project_id, role, labels, granted),
    )
    return (
        f"membership {actor_id} in {project_id}: role {role}, clearance "
        f"{', '.join(labels) or 'none'}, scopes {', '.join(granted) or 'none'}"
    )


def grant_llm_admin(c: Any, actor_id: str, at: dt.datetime) -> str:
    current = c.execute(
        "SELECT 1 FROM llm_administrators WHERE actor_id = %s AND revoked_at IS NULL", (actor_id,)
    ).fetchone()
    if current is not None:
        return f"{actor_id} already administers the LLM routes"
    _write(
        c,
        "INSERT INTO llm_administrators (actor_id, granted_at, granted_through)"
        " VALUES (%s, %s, 'OPERATOR_CLI')",
        (actor_id, at),
    )
    return f"{actor_id} now administers this deployment's LLM routes"


def revoke_llm_admin(c: Any, actor_id: str, at: dt.datetime) -> str:
    current = c.execute(
        "SELECT granted_at FROM llm_administrators WHERE actor_id = %s AND revoked_at IS NULL",
        (actor_id,),
    ).fetchone()
    if current is None:
        return f"{actor_id} does not administer the LLM routes"
    _write(
        c,
        "UPDATE llm_administrators SET revoked_at = %s WHERE actor_id = %s AND granted_at = %s",
        (max(at, current[0]), actor_id, current[0]),
    )
    return f"{actor_id} no longer administers the LLM routes"


#: The defaults a declaration uses for what it does not name: a warrant question is a short
#: judgment (15 minutes each, `VerificationLoop._ask`), due within three days and closed by expiry
#: after fourteen, when the next run asks it again.
REVIEW_QUEUE_DEFAULTS = {
    "capacity": 50,
    "sla_minutes": 3 * 24 * 60,
    "expiry_minutes": 14 * 24 * 60,
    "reviewer_minutes_per_day": 60,
}


def declare_review_queue(
    c: Any,
    project_id: str,
    *,
    declared_by: str,
    at: dt.datetime,
    capacity: int = REVIEW_QUEUE_DEFAULTS["capacity"],
    sla_minutes: int = REVIEW_QUEUE_DEFAULTS["sla_minutes"],
    expiry_minutes: int = REVIEW_QUEUE_DEFAULTS["expiry_minutes"],
    reviewer_minutes_per_day: int = REVIEW_QUEUE_DEFAULTS["reviewer_minutes_per_day"],
    if_absent: bool = False,
) -> str:
    """The project's active review-queue policy: these numbers, declared by `declared_by`.

    `declared_by` must be an active person in the project: expiry under this policy is that
    person's standing decision (`v3.3-a15`), not the operator's or a service account's.
    """
    if (
        c.execute(
            "SELECT 1 FROM actors a JOIN project_memberships m ON m.actor_id = a.actor_id"
            " WHERE a.actor_id = %s AND a.actor_type = 'HUMAN' AND a.active"
            " AND m.project_id = %s AND m.active",
            (declared_by, project_id),
        ).fetchone()
        is None
    ):
        raise OperatorRefused(
            f"{declared_by} is not an active person in {project_id}; a review queue's expiry is a "
            "member's standing decision"
        )
    if expiry_minutes < sla_minutes or min(sla_minutes, expiry_minutes) <= 0 or capacity < 0:
        raise OperatorRefused(
            "a review queue needs a positive SLA, an expiry no earlier than it, and a capacity of "
            "zero or more"
        )
    current = c.execute(
        "SELECT policy_id, version, capacity, default_sla_minutes, default_expiry_minutes,"
        " reviewer_minutes_per_day, declared_by_actor_id FROM review_queue_policies"
        " WHERE project_id = %s AND active",
        (project_id,),
    ).fetchone()
    wanted = (capacity, sla_minutes, expiry_minutes, reviewer_minutes_per_day, declared_by)
    if current is not None and (if_absent or tuple(current[2:]) == wanted):
        return f"review queue of {project_id} unchanged ({current[0]}@{current[1]})"
    policy_id = f"rqp:{project_id.removeprefix('prj:')}"
    versions = [
        int(v)
        for (v,) in c.execute(
            "SELECT version FROM review_queue_policies WHERE policy_id = %s", (policy_id,)
        ).fetchall()
        if str(v).isdigit()
    ]
    version = str(max(versions, default=0) + 1)
    try:
        with c.transaction():
            c.execute(
                "UPDATE review_queue_policies SET active = FALSE WHERE project_id = %s AND active",
                (project_id,),
            )
            c.execute(
                "INSERT INTO review_queue_policies (policy_id, version, project_id, capacity,"
                " default_sla_minutes, default_expiry_minutes, reviewer_minutes_per_day,"
                " declared_by_actor_id, effective_from, active)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE)",
                (
                    policy_id,
                    version,
                    project_id,
                    capacity,
                    sla_minutes,
                    expiry_minutes,
                    reviewer_minutes_per_day,
                    declared_by,
                    at,
                ),
            )
    except Exception as exc:
        diag = getattr(exc, "diag", None)
        if getattr(exc, "sqlstate", None) is None and diag is None:
            raise
        raise OperatorRefused(
            getattr(diag, "message_primary", None) or str(exc).splitlines()[0]
        ) from exc
    replaced = "" if current is None else f", replacing {current[0]}@{current[1]}"
    return (
        f"review queue of {project_id}: {policy_id}@{version} -- capacity {capacity}, due after "
        f"{sla_minutes} min, expires after {expiry_minutes} min, declared by {declared_by}"
        f"{replaced}"
    )


FLAG_KINDS = ("FALSE_CONFIRMATION", "UNWARRANTED_CONFIRMATION")


def flag_analysis(
    c: Any,
    failure_analysis_id: str,
    *,
    kind: str,
    statement: str,
    evidence: Sequence[str],
    recorded_by: str,
) -> str:
    """Flag a stored conclusion, bound to its exact content; the conclusion is not touched."""
    if kind not in FLAG_KINDS:
        raise OperatorRefused(f"a flag is one of {', '.join(FLAG_KINDS)}")
    if not statement.strip() or not [e for e in evidence if e.strip()]:
        raise OperatorRefused("a flag says what is wrong and cites at least one piece of evidence")
    row = c.execute(
        "SELECT project_id, failure_analysis_digest(f) FROM failure_analyses f"
        " WHERE f.failure_analysis_id = %s",
        (failure_analysis_id,),
    ).fetchone()
    if row is None:
        raise OperatorRefused(f"no failure analysis {failure_analysis_id}")
    flag_id = f"flg:{uuid.uuid4()}"
    _write(
        c,
        "INSERT INTO failure_analysis_flags (flag_id, project_id, failure_analysis_id, kind,"
        " statement, evidence_refs, analysis_digest, recorded_by)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (
            flag_id,
            row[0],
            failure_analysis_id,
            kind,
            statement.strip(),
            [e.strip() for e in evidence if e.strip()],
            row[1],
            recorded_by,
        ),
    )
    return f"flagged {failure_analysis_id} {kind} ({flag_id})"


def describe(c: Any) -> list[str]:
    """The deployment's actors, projects, memberships and LLM administrators, as text."""
    lines = ["actors:"]
    for r in c.execute(
        "SELECT actor_id, actor_type, display_name, active,"
        " llm_is_administrator(actor_id) FROM actors ORDER BY actor_id"
    ).fetchall():
        admin = ", LLM administrator" if r[4] else ""
        lines.append(f"  {r[0]}  {r[1]}{'' if r[3] else ' (inactive)'}{admin}  {r[2] or ''}")
    lines.append("projects:")
    for r in c.execute(
        "SELECT project_id, privacy_mode, name, archived_at FROM projects ORDER BY project_id"
    ).fetchall():
        lines.append(f"  {r[0]}  {r[1]}{' (archived)' if r[3] else ''}  {r[2]}")
    lines.append("memberships:")
    for r in c.execute(
        "SELECT project_id, actor_id, role, sensitivity_clearance, approval_scopes, active"
        " FROM project_memberships ORDER BY project_id, actor_id"
    ).fetchall():
        lines.append(
            f"  {r[0]}  {r[1]}  {r[2]}{'' if r[5] else ' (inactive)'}  clearance "
            f"{','.join(r[3] or ()) or '-'}  scopes {','.join(r[4] or ()) or '-'}"
        )
    return lines


#: A role name this command writes into SQL. GRANT takes no bind parameters, so the name is checked
#: to be a plain lower-case identifier instead.
_ROLE_NAME = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")

#: The migrations ledger: written by the migrator, read by anyone, never written by a service.
_LEDGER = "schema_migrations"

#: The transition policies (`005b`): registered by the schema owner, read by everyone (`011x`).
_POLICIES = "transition_policies"

#: The diagnostic declaration sets the SQL confirmation rule reads (`012p`): registered by the
#: schema owner, read by everyone (`011y`).
_DECLARATIONS = "diagnostic_declaration_sets"

#: The migrator's gates a belief decision and its event are written through (`011z`, G0 T-2).
_BELIEF_GATES = (
    "belief_transition_record(text, text, text, text, text, text, text, text, text, text, text,"
    " text, text, text, text, text, timestamptz, text, text, text[], text[], text, text, text,"
    " timestamptz, text)",
    "belief_admission_record(text, text, text, text, text, text[], text[], text, text, text, text,"
    " text, timestamptz, text)",
)

#: A project's review-queue policy (`011e`): declared by the schema owner (`010d`, G0 R-4).
_QUEUES = "review_queue_policies"

#: Measurement signing keys and their revocations (`003f`, G0 T-1): the schema owner's.
_MEASUREMENT_KEYS = "measurement_signing_keys, measurement_signing_key_revocations"
#: Database-issued nonces and relayed runner signatures (`003f`): the services insert, never edit.
_MEASUREMENT_RECORDS = "measurement_nonces, measurement_signatures"

#: The belief tables the services write only through the gate (`011z`, G0 T-2).
_BELIEF_TABLES = (
    "belief_transition_decisions",
    "belief_revision_events",
    "belief_revision_event_attestations",
    "belief_revision_event_relations",
)

#: The Owner's spend administration (`011t`): its members alone create budgets, declare prices and
#: free endpoints, change ceilings and close circuits. Neither the services nor an auditor is one.
SPEND_ADMIN_ROLE = "lab_brain_spend_admin"

#: The spend tables (`011r`, `011t`): the services read them and write them only through the
#: migrator's functions below, never row by row.
_SPEND_TABLES = (
    "llm_spend_budgets",
    "llm_spend_prices",
    "llm_spend_ledger",
    "llm_spend_free_endpoints",
    "llm_spend_paid_proxy_evidence",
)

#: What the services may do with the money: reserve a request's worst case, settle or retain it.
_SPEND_OPERATIONS = (
    "llm_spend_reserve(text, text, text, text, bigint, integer, bigint)",
    "llm_spend_settle(text, bigint, bigint, bigint)",
    "llm_spend_retain(text, text)",
    # 011v: withdraw a free declaration whose endpoint answered like a paid proxy. It can only
    # make the guard stricter, so the services may call it.
    "llm_spend_report_paid_proxy(text, text, text[])",
)

#: What an auditor may read of an account: everything but its password hash and lockout.
_ACCOUNT_COLUMNS = (
    "account_id, actor_id, email, display_name, system_role, status, email_verified_at,"
    " email_verified_by, approved_at, approved_by_actor_id, created_at"
)


#: The one search_path a SECURITY DEFINER function may run under (`003i`, SEC-007 review 13 F-1):
#: the temporary schema last, so a session's temporary table can never stand in for a catalog or a
#: `public` table while the function runs with its owner's rights.
SAFE_SEARCH_PATH = ("pg_catalog", "public", "pg_temp")


def _search_path_ends_with_pg_temp(config: Sequence[str] | None) -> bool:
    """True when a function's settings name a search_path whose last entry, and only that entry,
    is `pg_temp`. No search_path at all is False: the caller's path would apply."""
    for entry in config or ():
        if entry.startswith("search_path="):
            parts = [x.strip().strip('"').lower() for x in entry[len("search_path=") :].split(",")]
            return bool(parts) and parts[-1] == "pg_temp" and "pg_temp" not in parts[:-1]
    return False


def search_path_problems(c: Any) -> list[str]:
    """The functions whose search_path lets the temporary schema hide a catalog, a table or a type.

    Every function in `public` that does not belong to an extension (`003j`), and every SECURITY
    DEFINER function outside the system schemas (`003i`), must name a search_path that ends in
    `pg_temp`. When `pg_temp` is not named -- or no search_path is, and the caller's applies --
    PostgreSQL searches the session's temporary schema FIRST, and any role that may create a
    temporary table can put its own in front of the real one (review 13 F-1, F-2; review of `003i`
    N-1: a trigger with no search_path took a temporary `accounts` for the real one).
    """
    rows = c.execute(
        "SELECT p.oid::pg_catalog.regprocedure::text, p.prosecdef, p.proconfig"
        " FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace"
        " WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')"
        "   AND n.nspname !~ '^pg_(toast|temp_)'"
        "   AND p.prokind IN ('f', 'p')"
        "   AND (p.prosecdef OR (n.nspname = 'public' AND NOT EXISTS ("
        "        SELECT 1 FROM pg_catalog.pg_depend d"
        "         WHERE d.classid = 'pg_catalog.pg_proc'::pg_catalog.regclass"
        "           AND d.objid = p.oid AND d.deptype = 'e')))"
        " ORDER BY 1"
    ).fetchall()
    return [
        f"{name} ({'SECURITY DEFINER, ' if definer else ''}"
        f"{next((x for x in (config or ()) if x.startswith('search_path=')), 'no search_path')})"
        for name, definer, config in rows
        if not _search_path_ends_with_pg_temp(config)
    ]


#: Predefined roles that reach past what `db-roles` grants (review of `003i` N-2, review 13 F-4):
#: reading or writing every table whatever is revoked, the server's files and programs, other
#: sessions, subscriptions, maintenance locks, and the database's ownership. Refused whether held
#: directly, inherited, or reachable with SET ROLE. Those this server does not have are skipped.
#:
#: The monitoring roles too (review of `003j` N7-2): `pg_read_all_stats` -- and `pg_monitor`,
#: which includes it -- shows every session's SQL text, the migrator's included (`ensure_roles`'
#: `ALTER ROLE ... PASSWORD '<SCRAM verifier>'` was read that way); `pg_read_all_settings` every
#: setting; `pg_stat_scan_tables` takes locks on any table; `pg_checkpoint` forces checkpoints;
#: `pg_use_reserved_connections` takes the connections kept for maintenance. Monitoring connects
#: as a role of its own, never as the services' or the auditors' role
#: (docs/implementation/L1/06-migrate-selfcheck-monitor-roles.zh-TW.md).
DANGEROUS_PREDEFINED_ROLES = (
    "pg_database_owner",
    "pg_read_all_data",
    "pg_write_all_data",
    "pg_execute_server_program",
    "pg_read_server_files",
    "pg_write_server_files",
    "pg_signal_backend",
    "pg_create_subscription",
    "pg_maintain",
    "pg_monitor",
    "pg_read_all_stats",
    "pg_read_all_settings",
    "pg_stat_scan_tables",
    "pg_checkpoint",
    "pg_use_reserved_connections",
)


def _reachable_roles(c: Any, role: str) -> list[tuple[Any, ...]]:
    """Every role `role` is a member of -- itself included -- however the membership is granted.

    `pg_has_role(..., 'MEMBER')` counts a membership whether or not it is INHERIT, and whether or
    not it allows SET ROLE: a NOINHERIT membership with SET gives nothing until `SET ROLE`, and then
    everything (review of `003i` N-2). How each is reached is reported (`set` on PostgreSQL 16+).
    """
    (version,) = c.execute(
        "SELECT pg_catalog.current_setting('server_version_num')::int"
    ).fetchone()
    can_set = "pg_catalog.pg_has_role(%s, r.oid, 'SET')" if int(version) >= 160000 else "NULL"
    return list(
        c.execute(
            "SELECT r.oid, r.rolname,"
            " r.rolsuper OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication OR r.rolbypassrls,"
            " pg_catalog.has_parameter_privilege(r.oid, 'session_replication_role', 'SET'),"
            " pg_catalog.has_database_privilege(r.oid, pg_catalog.current_database(), 'TEMPORARY'),"
            " r.rolsuper,"
            " pg_catalog.pg_has_role(%s, r.oid, 'USAGE'),"
            f" {can_set}"
            " FROM pg_catalog.pg_roles r WHERE pg_catalog.pg_has_role(%s, r.oid, 'MEMBER')"
            " ORDER BY r.rolname",
            (role, *((role,) if int(version) >= 160000 else ()), role),
        ).fetchall()
    )


def _how(role: str, row: tuple[Any, ...]) -> str:
    name, inherits, can_set = row[1], row[6], row[7]
    if name == role:
        return str(name)
    return f"{name} ({'inherited' if inherits else 'through SET ROLE' if can_set else 'member'})"


def _temporary_objects(c: Any, role: str) -> list[str]:
    """Temporary tables a role -- or a role it is a member of -- holds in sessions still open."""
    return [
        str(r[0])
        for r in c.execute(
            "SELECT n.nspname || '.' || c.relname FROM pg_catalog.pg_class c"
            " JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace"
            " WHERE n.nspname ~ '^pg_temp_' AND c.relkind NOT IN ('i', 'I', 't')"
            "   AND pg_catalog.pg_has_role(%s, c.relowner, 'MEMBER')"
            " ORDER BY 1",
            (role,),
        ).fetchall()
    ]


def grant_database_roles(c: Any, *, app_role: str, reader_role: str) -> list[str]:
    """Least-privilege database access: the services' role and an auditor's role (V1.1).

    WHY. Every rule the Causal Warrant Gate puts in the database is a trigger or a constraint, and a
    superuser -- or a table's owner -- can step past both: `session_replication_role`, `ALTER
    TABLE ... DISABLE TRIGGER`, and `TRUNCATE`, which fires no row trigger. So the services connect
    as `app_role`: not a superuser, owning nothing, holding row privileges only, and the triggers
    bind it. `reader_role` reads. The migrator, which owns the schema, runs the migrations and this
    command and nothing else.

    The operator creates both roles, and gives `app_role` its login and password, outside version
    control (`CREATE ROLE lab_brain_app LOGIN PASSWORD ...`). Refused, before anything is granted:
    a role that could undo what is granted here -- a superuser; one that can create roles or
    databases, replicate, bypass row security or set `session_replication_role`; one that owns an
    object in this database; or a member of a role that is or does any of those.

    THE RULES (`011x`, G0 F2). `transition_policies` is read-only to `app_role`: a policy is the
    rule a belief transition is re-derived under, so the services must not register one. The
    schema owner registers the product's declared policies (`lab-brain admin register-policies`).
    `diagnostic_declaration_sets` likewise (`011y`, G0 R-2): the SQL confirmation rule reads them,
    so the services must not register a declaration of their own; the same command registers the
    product's sets.

    THE MONEY (`011t`). `app_role` reads the spend tables and changes them only by executing
    `llm_spend_reserve`, `llm_spend_settle` and `llm_spend_retain` -- the migrator's SECURITY
    DEFINER functions; its row writes on them are revoked. Budgets, prices, ceilings, circuits and
    free endpoints are the Owner's spend administration (`lab_brain_spend_admin`), so a role that
    is a member of it is refused here as well: the services must not be able to raise their own
    ceiling.

    TEMPORARY TABLES (`003i`, `003j`, SEC-007 review 13 F-1/F-3, review of `003i` N-1/N-3). The
    database's TEMP privilege is revoked from PUBLIC and from both roles FIRST, on its own, before
    any refusal (it only takes a privilege away), so a refused run never leaves it granted; `003j`
    revokes PUBLIC's in the migrations too. Both roles are checked not to hold it through any other
    role. Refused, before anything is granted: any function in `public` (and any SECURITY DEFINER
    function) whose search_path does not end in `pg_temp` -- a migration that left one so has not
    been applied in full (`search_path_problems`); and a role that still holds temporary tables in
    a session that is open (the run says which; end those sessions and run it again).

    MEMBERSHIP (review of `003i` N-2, review 13 F-4). Every refusal above counts every role the
    services' or auditors' role is a member of, whether the membership is inherited or only allows
    SET ROLE (`pg_has_role(..., 'MEMBER')`), and refuses a member of a predefined role that reaches
    past these grants (`DANGEROUS_PREDEFINED_ROLES`: e.g. `pg_write_all_data`,
    `pg_execute_server_program`, and -- review of `003j` N7-2 -- `pg_monitor` and
    `pg_read_all_stats`, which show the migrator's SQL text; monitoring needs a role of its own).

    Idempotent: privileges are revoked first and granted again, so running it twice, or after a
    migration added tables, leaves exactly this set.
    """
    roles = (app_role, reader_role)
    for role in roles:
        if not _ROLE_NAME.match(role):
            raise OperatorRefused(f"a database role here is a plain lower-case name, not {role!r}")
    if app_role == reader_role:
        raise OperatorRefused("the services' role and the auditors' role are different roles")
    for role in roles:
        if (
            c.execute("SELECT 1 FROM pg_catalog.pg_roles WHERE rolname = %s", (role,)).fetchone()
            is None
        ):
            raise OperatorRefused(
                f"database role {role} does not exist; the operator creates it (and its login) "
                "outside version control"
            )
    app, reader = (f'"{r}"' for r in roles)
    (database,) = c.execute(
        "SELECT pg_catalog.quote_ident(pg_catalog.current_database())"
    ).fetchone()
    # Review of `003i` N-3: revoked FIRST, on its own, and before any refusal below -- it only takes
    # a privilege away -- so a refused run never leaves TEMP with PUBLIC or the services. (`003j`
    # revokes PUBLIC's already; this also covers a direct grant to either role.) The CLI runs in
    # autocommit, so this is committed even when the run is then refused.
    with c.transaction():
        c.execute(f"REVOKE TEMPORARY ON DATABASE {database} FROM PUBLIC, {app}, {reader}")
    unsafe = search_path_problems(c)
    if unsafe:
        raise OperatorRefused(
            "these functions do not search pg_temp last, so a temporary table could stand in for "
            "a catalog or a table they read (every function in public, and every SECURITY DEFINER "
            "function, names search_path = pg_catalog, public, pg_temp; run the migrations, 003i "
            "and 003j): " + "; ".join(unsafe)
        )
    present = {
        name
        for (name,) in c.execute(
            "SELECT rolname FROM pg_catalog.pg_roles WHERE rolname = ANY(%s)",
            (list(DANGEROUS_PREDEFINED_ROLES),),
        ).fetchall()
    }
    for role in roles:
        reachable = _reachable_roles(c, role)
        powerful = [_how(role, r) for r in reachable if r[2] or r[3]]
        if powerful:
            raise OperatorRefused(
                f"{role} can create roles or databases, replicate, bypass row security or turn "
                "triggers off -- itself or through a role it is a member of (inherited or with SET "
                "ROLE): " + ", ".join(powerful) + "; the services' and auditors' roles hold row "
                "privileges only"
            )
        administers = [_how(role, r) for r in reachable if r[1] == SPEND_ADMIN_ROLE]
        if administers:
            raise OperatorRefused(
                f"{role} is a member of {SPEND_ADMIN_ROLE}, the Owner's spend administration: the "
                "services' and auditors' roles must not be able to change budgets, prices or "
                "ceilings"
            )
        predefined = [_how(role, r) for r in reachable if r[1] in present]
        if predefined:
            raise OperatorRefused(
                f"{role} is a member of a predefined role that reaches past these grants (every "
                "table's rows, the server's files or programs, other sessions or their SQL text, "
                "every setting, or the database's ownership): "
                + ", ".join(predefined)
                + "; revoke that membership first (monitoring connects as a role of its own)"
            )
        owned = c.execute(
            "SELECT (SELECT count(*) FROM pg_catalog.pg_class c"
            "         JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace"
            "        WHERE n.nspname !~ '^pg_(toast_)?temp_'"
            "          AND pg_catalog.pg_has_role(%s, c.relowner, 'MEMBER'))"
            " + (SELECT count(*) FROM pg_catalog.pg_proc"
            "     WHERE pg_catalog.pg_has_role(%s, proowner, 'MEMBER'))"
            " + (SELECT count(*) FROM pg_catalog.pg_namespace"
            "     WHERE pg_catalog.pg_has_role(%s, nspowner, 'MEMBER'))"
            " + (SELECT count(*) FROM pg_catalog.pg_roles r WHERE r.rolsuper"
            "    AND pg_catalog.pg_has_role(%s, r.oid, 'MEMBER'))",
            (role, role, role, role),
        ).fetchone()
        if owned is not None and int(owned[0]) > 0:
            raise OperatorRefused(
                f"{role} owns, or acts as a role that owns (inherited or with SET ROLE), "
                "objects in this database (or is a member of a superuser): an owner can turn its "
                "own tables' triggers off"
            )
        temporary = _temporary_objects(c, role)
        if temporary:
            raise OperatorRefused(
                f"{role} holds temporary tables in sessions that are still open ("
                + ", ".join(temporary[:10])
                + (f", and {len(temporary) - 10} more" if len(temporary) > 10 else "")
                + "). Nothing was granted. TEMPORARY is already revoked from PUBLIC and from the "
                "services' and auditors' roles, so no new temporary table can be created, and "
                "every function searches pg_temp last; end those sessions (restart the services) "
                "and run db-roles again"
            )
        temp = [_how(role, r) for r in reachable if r[4]]
        if temp:
            raise OperatorRefused(
                f"{role} may still create temporary tables in this database, through a role it "
                "belongs to (inherited or with SET ROLE): " + ", ".join(temp) + "; revoke "
                "TEMPORARY from that role first"
            )
    statements: tuple[str, ...] = (
        "REVOKE CREATE ON SCHEMA public FROM PUBLIC",
        # 003i, review 13 F-3: no temporary table can stand in for a catalog or a table.
        f"REVOKE TEMPORARY ON DATABASE {database} FROM PUBLIC, {app}, {reader}",
        f"GRANT USAGE ON SCHEMA public TO {app}, {reader}",
        f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {app}, {reader}",
        f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM {app}, {reader}",
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {app}",
        f"REVOKE INSERT, UPDATE, DELETE ON {_LEDGER} FROM {app}",
        f"GRANT SELECT ON ALL TABLES IN SCHEMA public TO {reader}",
        f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {app}",
        f"GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO {reader}",
        # Tables later migrations create, when the same migrator creates them.
        "ALTER DEFAULT PRIVILEGES IN SCHEMA public"
        f" GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {app}",
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO {reader}",
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO {app}",
    )
    # Accounts (`012u`): an auditor reads who has which account and role, never a password hash,
    # a session or a reset token. Revoked again on every run, since a later migration's tables
    # reach the auditor through the default privileges above.
    if c.execute("SELECT to_regclass('public.accounts')").fetchone()[0] is not None:
        statements += (
            f"REVOKE SELECT ON accounts, account_sessions, account_tokens FROM {reader}",
            f"GRANT SELECT ({_ACCOUNT_COLUMNS}) ON accounts TO {reader}",
        )
    # Transition policies (`005b`, `011x`, G0 F2): registered by the schema owner only, so the
    # services cannot choose the rule their own belief transitions are re-derived under. Revoked on
    # every run, since the grant on ALL TABLES above reaches this table too; `011x`'s trigger
    # refuses a non-owner's INSERT even if the privilege is ever granted by mistake.
    if c.execute("SELECT to_regclass('public.transition_policies')").fetchone()[0] is not None:
        statements += (f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON {_POLICIES} FROM {app}",)
    # Diagnostic declaration sets (`012p`, `011y`, G0 R-2): the same rule for the declarations the
    # database's confirmation rule reads; `011y`'s trigger refuses a non-owner's INSERT as well.
    if (
        c.execute("SELECT to_regclass('public.diagnostic_declaration_sets')").fetchone()[0]
        is not None
    ):
        statements += (f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON {_DECLARATIONS} FROM {app}",)
    # Belief decisions and events (`005a`-`005d`, G0 T-2) -- REQUIRES THE OWNER'S APPROVAL: the
    # services record them only through the migrator's gate (`011z`, granted above), which checks
    # a snapshot against the database; a plain INSERT would skip it. Revoked on every run, since
    # the grant on ALL TABLES above reaches these tables too. (The gate's own record and the
    # owner's quarantines, `011z`/`012t`, are refused to the services by their owner-only triggers.)
    belief = [
        t
        for t in _BELIEF_TABLES
        if c.execute("SELECT to_regclass(%s)", (f"public.{t}",)).fetchone()[0] is not None
    ]
    if belief:
        statements += (
            f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON {', '.join(belief)} FROM {app}",
        )
    # Review-queue policies (`011e`, `010d`, G0 R-4) -- REQUIRES THE OWNER'S APPROVAL: declared by
    # the operator as the schema owner (`lab-brain admin review-queue`); every automatic expiry is
    # recorded as the declaring person's standing decision, so the services must not declare one.
    # `010d`'s trigger refuses a non-owner's write even if the privilege is granted by mistake.
    if c.execute("SELECT to_regclass('public.review_queue_policies')").fetchone()[0] is not None:
        statements += (f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON {_QUEUES} FROM {app}",)
    # Measurement provenance (`003f`, G0 T-1) -- REQUIRES THE OWNER'S APPROVAL: a signing key is
    # enrolled or revoked by the schema owner only, and a nonce or a relayed signature is never
    # edited. `003f`'s triggers refuse the same writes even if the privileges are ever granted.
    if c.execute("SELECT to_regclass('public.measurement_signing_keys')").fetchone()[0] is not None:
        statements += (
            f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON {_MEASUREMENT_KEYS} FROM {app}",
            f"REVOKE UPDATE, DELETE, TRUNCATE ON {_MEASUREMENT_RECORDS} FROM {app}",
        )
    # The account change audit (`011u`) is written only by its migrator-owned triggers; the services
    # get no row privilege on it either, so a forged audit row is refused twice.
    if c.execute("SELECT to_regclass('public.account_change_audit')").fetchone()[0] is not None:
        statements += (
            "REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON account_change_audit,"
            f" account_change_audit_head FROM {app}",
        )
    spend = [
        t
        for t in _SPEND_TABLES
        if c.execute("SELECT to_regclass(%s)", (f"public.{t}",)).fetchone()[0] is not None
    ]
    if spend:
        statements += (
            f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON {', '.join(spend)} FROM {app}",
            *(
                f"REVOKE ALL ON SEQUENCE {seq} FROM {app}"
                for (seq,) in c.execute(
                    "SELECT pg_get_serial_sequence(t, k) FROM (VALUES"
                    " ('public.llm_spend_prices', 'price_id'),"
                    " ('public.llm_spend_ledger', 'entry_id'),"
                    " ('public.llm_spend_free_endpoints', 'declaration_id'),"
                    " ('public.llm_spend_paid_proxy_evidence', 'evidence_id')) AS v(t, k)"
                    " WHERE to_regclass(t) IS NOT NULL"
                ).fetchall()
                if seq is not None
            ),
        )
    # Belief decisions and events (`011z`, G0 T-2): the services record them through the
    # migrator's gate, which checks a snapshot against the database; EXECUTE is never PUBLIC.
    statements += tuple(
        f"GRANT EXECUTE ON FUNCTION {f} TO {app}"
        for f in _BELIEF_GATES
        if c.execute("SELECT to_regprocedure(%s)", (f,)).fetchone()[0] is not None
    )
    administered = (
        c.execute(
            "SELECT to_regprocedure('llm_spend_declare_budget(text, text, numeric, text,"
            " numeric, integer, integer)')"
        ).fetchone()[0]
        is not None
    )
    if administered:  # 011t: the operations are granted, never PUBLIC (each once it exists)
        statements += tuple(
            f"GRANT EXECUTE ON FUNCTION {f} TO {app}"
            for f in _SPEND_OPERATIONS
            if c.execute("SELECT to_regprocedure(%s)", (f,)).fetchone()[0] is not None
        )
    try:
        with c.transaction():
            for statement in statements:
                c.execute(statement)
            for role in roles:
                temp = [_how(role, r) for r in _reachable_roles(c, role) if r[4]]
                if temp:
                    raise OperatorRefused(
                        f"{role} may still create temporary tables in this database, through a "
                        "role it belongs to (inherited or with SET ROLE): "
                        + ", ".join(temp)
                        + "; revoke TEMPORARY from that role first"
                    )
    except OperatorRefused:
        raise
    except Exception as exc:  # the database's own refusal, as it said it
        diag = getattr(exc, "diag", None)
        if getattr(exc, "sqlstate", None) is None and diag is None:
            raise
        raise OperatorRefused(
            getattr(diag, "message_primary", None) or str(exc).splitlines()[0]
        ) from exc
    row = c.execute("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'").fetchone()
    tables = 0 if row is None else int(row[0])
    lines = [
        f"database role {app_role}: reads and writes rows of {tables} tables -- no TRUNCATE, no "
        f"ownership, {_LEDGER}, {_POLICIES} and {_DECLARATIONS} read-only; the triggers bind it",
        *(
            [
                f"database role {app_role}: the belief decisions and events are read-only to it; "
                "it records them through the migrator's gate (belief_transition_record, "
                "belief_admission_record)"
            ]
            if belief
            else []
        ),
        f"database role {reader_role}: reads them",
        f"database roles {app_role}, {reader_role} and PUBLIC: no temporary tables in this "
        "database; every SECURITY DEFINER function searches pg_temp last",
    ]
    if spend:
        lines.append(
            f"database role {app_role}: the spend tables are read-only to it; it reserves, settles "
            f"and retains through the migrator's functions, and only members of {SPEND_ADMIN_ROLE} "
            "change budgets, prices, ceilings and free endpoints"
        )
    return lines


#: `lab-brain admin quarantine KIND`: what each kind names in `owner_quarantines` (`012t`).
QUARANTINE_KINDS = {
    "policy": "TRANSITION_POLICY",
    "declaration-set": "DECLARATION_SET",
    "event": "BELIEF_EVENT",
}


def quarantine(
    c: Any,
    kind: str,
    ref: str,
    *,
    reason: str,
    actor_id: str,
    declared: Collection[str] = (),
) -> str:
    """Record the schema owner's quarantine of a transition policy (`id@version`), a diagnostic
    declaration set (`id@version`) or a belief event (its id) -- `012t`, G0 T-3/T-2.

    The row stays exactly as it was written; readers stop letting it decide: the projection skips
    the event (or every event under the policy) as OWNER_QUARANTINED, and the declarations the SQL
    rule and the composition root read leave the set out. Append-only: there is no un-quarantine.
    `declared` is what the installed code declares (`policy@version`, `set@version`): those are
    the product's own rules and are refused here -- quarantining one would switch the product's
    governance off, not remove a row nobody reviewed.
    """
    subject_kind = QUARANTINE_KINDS.get(kind)
    if subject_kind is None:
        raise OperatorRefused(f"quarantine what? one of {', '.join(QUARANTINE_KINDS)}, not {kind}")
    if subject_kind == "BELIEF_EVENT":
        subject_id, version = ref, ""
    else:
        subject_id, at, version = ref.rpartition("@")
        if not at or not subject_id or not version:
            raise OperatorRefused(f"a {kind} is named as id@version, not {ref!r}")
        if ref in declared:
            raise OperatorRefused(
                f"{kind} {ref} is one the installed code declares; quarantine is for rows nobody "
                "reviewed as code, not for the product's own rules"
            )
    if len(reason.strip()) < 10:
        raise OperatorRefused("a quarantine records why, in at least ten characters")
    _write(
        c,
        "INSERT INTO owner_quarantines (subject_kind, subject_id, subject_version, reason,"
        " actor_id, quarantined_at, recorded_by) VALUES (%s, %s, %s, %s, %s, now(), '')",
        (subject_kind, subject_id, version, reason.strip(), actor_id),
    )
    if subject_kind == "DECLARATION_SET":
        return f"quarantined  declaration set {ref}: the SQL rule and every run no longer read it"
    (events, subjects) = c.execute(
        "SELECT count(*), count(DISTINCT (project_id, target_id)) FROM belief_revision_events"
        " WHERE (%s = 'BELIEF_EVENT' AND event_id = %s)"
        " OR (%s = 'TRANSITION_POLICY' AND policy_id = %s AND policy_version = %s)",
        (subject_kind, subject_id, subject_kind, subject_id, version),
    ).fetchone()
    return (
        f"quarantined  {kind} {ref}: {events} event(s) of {subjects} subject(s) now skipped by the "
        "projection (kept as written)"
    )


def enrol_verifier(
    c: Any, *, public_key: str, db_role: str, reason: str, actor_id: str
) -> list[str]:
    """The Owner's one step (`003h`): enrol the automated signature verifier's key and role."""
    from lab_brain.security.signature_verifier import enrol

    if len(reason.strip()) < 10:
        raise OperatorRefused("an enrolment records why, in at least ten characters")
    identity = _owner_call(
        c,
        lambda: enrol(
            c, public_key=public_key, db_role=db_role, reason=reason.strip(), actor_id=actor_id
        ),
    )
    return [
        f"enrolled   verifier {identity} as database role {db_role}: every reader counts a "
        "signed record only on its VERIFIED verdict"
    ]


def retire_verifier(
    c: Any, verifier: str, *, effective_at: str | None, reason: str, actor_id: str
) -> list[str]:
    """The Owner's recovery (`003h`): a retired verifier's verdicts from `effective_at` on count
    for nothing. It refuses; it never makes anything count."""
    import datetime as dt

    from lab_brain.security.signature_verifier import retire

    if len(reason.strip()) < 10:
        raise OperatorRefused("a retirement records why, in at least ten characters")
    at = None
    if effective_at:
        try:
            at = dt.datetime.fromisoformat(effective_at)
        except ValueError as exc:
            raise OperatorRefused(f"--effective-at: {exc}") from exc
        if at.tzinfo is None:
            raise OperatorRefused("--effective-at needs a time zone")
    _owner_call(
        c,
        lambda: retire(
            c, verifier=verifier, reason=reason.strip(), actor_id=actor_id, effective_at=at
        ),
    )
    return [f"retired    verifier {verifier}: its verdicts from then on count for nothing"]


def measurement_mode(c: Any, mode: str, *, reason: str, actor_id: str) -> list[str]:
    """The owner's measurement-provenance mode (`003g`), read by every SQL and Python reader."""
    from lab_brain.security.measurement_provenance import set_mode

    if len(reason.strip()) < 10:
        raise OperatorRefused("a mode change records why, in at least ten characters")
    _owner_call(c, lambda: set_mode(c, mode, reason=reason.strip(), actor_id=actor_id))
    return [f"measurement provenance mode is now {mode} for every reader"]


def _owner_call(c: Any, call: Any) -> Any:
    """`call()` in one transaction; the database's refusal reported as it said it."""
    try:
        with c.transaction():
            return call()
    except Exception as exc:  # the database's own rule, as it said it
        diag = getattr(exc, "diag", None)
        if getattr(exc, "sqlstate", None) is None and diag is None:
            raise
        raise OperatorRefused(
            getattr(diag, "message_primary", None) or str(exc).splitlines()[0]
        ) from exc


def _write(c: Any, sql: str, params: Sequence[object]) -> None:
    try:
        with c.transaction():
            c.execute(sql, params)
    except Exception as exc:  # the database's own rule, as it said it
        diag = getattr(exc, "diag", None)
        if getattr(exc, "sqlstate", None) is None and diag is None:
            raise
        raise OperatorRefused(
            getattr(diag, "message_primary", None) or str(exc).splitlines()[0]
        ) from exc


__all__ = [
    "FLAG_KINDS",
    "KNOWN_SCOPES",
    "PRIVACY_MODES",
    "QUARANTINE_KINDS",
    "REVIEW_QUEUE_DEFAULTS",
    "SAFE_SEARCH_PATH",
    "SPEND_ADMIN_ROLE",
    "OperatorRefused",
    "declare_review_queue",
    "describe",
    "ensure_actor",
    "ensure_project",
    "flag_analysis",
    "grant_database_roles",
    "grant_llm_admin",
    "quarantine",
    "revoke_llm_admin",
    "search_path_problems",
    "set_membership",
]
