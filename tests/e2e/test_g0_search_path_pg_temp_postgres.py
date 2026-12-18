"""G0 safety: no temporary table stands in for a catalog or a table (SEC-007 review 13, F-1/F-2/F-3).

The privilege review of 2026-12-18 reproduced, as the services' role, at the L1 tip `afa3966`:

F-1  The migrator's SECURITY DEFINER functions (`011u` account audit, `011z` belief gates) named
     `search_path = pg_catalog, public` without `pg_temp`, so PostgreSQL searched the caller's
     temporary schema FIRST. A temporary `account_change_audit` swallowed the audit of an account
     change; a temporary `transition_policies` let a decision under a superseded policy through the
     gate; a trigger on a temporary table ran as the migrator -- a superuser in the deployment.
F-2  The owner-only triggers read `FROM pg_class` unqualified: a temporary `pg_class` made the
     services the owner (a forged gate record, an owner quarantine, an enrolled verifier).
F-3  `db-roles` left the database's TEMP privilege with PUBLIC, the precondition of both.

Two defences, each tested ON ITS OWN, as the deployment's real least-privilege role (created by
`service_roles.ensure_roles`, granted by `grant_database_roles`, i.e. `lab-brain admin db-roles`):

  search_path (`003i`)  with TEMP handed back to the services' role on purpose -- a deployment where
                        `db-roles` never ran, or a role that kept TEMP -- every attack is refused
                        or lands in the real table, and no temporary trigger ever runs;
  TEMP (`db-roles`)     the services' and auditors' roles, and PUBLIC, cannot create a temporary
                        table, and `db-roles` refuses to grant while a SECURITY DEFINER function
                        searches pg_temp first or a role keeps TEMP through another role.

Reverse control: the same file at `afa3966` (before `003i` and the `db-roles` change) fails --
docs/implementation/L1/evidence/search-path-pg-temp-before-afa3966.txt.

Engineering evidence only; a privilege change under S35-SEC-007, not authorised by this file.
"""

from __future__ import annotations

import re
import secrets
import uuid
from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
from psycopg import sql

from lab_brain.interfaces.deployment import OperatorRefused, grant_database_roles
from tests.integration import test_g0_spend_admin_postgres as _roles
from tests.migration_functions import functions

pytestmark = pytest.mark.postgres

su = _roles.su
roles = _roles.roles

Refused = (psycopg.errors.InsufficientPrivilege, psycopg.errors.RaiseException)
#: How the gate refuses a decision (`011z`).
GateRefused = psycopg.errors.CheckViolation


def _database(su: Any) -> sql.Identifier:
    return sql.Identifier(su.execute("SELECT current_database()").fetchone()[0])


@pytest.fixture
def app(db: Any, su: Any, roles: Any) -> Iterator[Any]:
    """The services' role, with the database's TEMP privilege handed back to it on purpose, so the
    search_path defence is tested without the `db-roles` one. Dropped with the role."""
    su.execute(
        sql.SQL("GRANT TEMPORARY ON DATABASE {} TO {}").format(
            _database(su), sql.Identifier(roles.app)
        )
    )
    with roles.connect(roles.app) as connection:
        yield connection


def _probe(app: Any, table: str) -> None:
    """A temporary table named like `table`, with a temporary trigger that records who runs it."""
    app.execute(
        sql.SQL("CREATE TEMP TABLE {} AS SELECT * FROM {} LIMIT 0").format(
            sql.Identifier(table), sql.Identifier("public", table)
        )
    )
    app.execute("CREATE TEMP TABLE lbt_probe_log (who TEXT, superuser BOOLEAN)")
    app.execute(
        "CREATE FUNCTION pg_temp.lbt_probe() RETURNS trigger LANGUAGE plpgsql AS $f$"
        " BEGIN"
        "   INSERT INTO pg_temp.lbt_probe_log SELECT current_user::text, r.rolsuper"
        "     FROM pg_catalog.pg_roles r WHERE r.rolname = current_user;"
        "   RETURN NULL;"
        " END $f$"
    )
    app.execute(
        sql.SQL(
            "CREATE TRIGGER lbt_probe AFTER INSERT ON {} FOR EACH ROW"
            " EXECUTE FUNCTION pg_temp.lbt_probe()"
        ).format(sql.Identifier("pg_temp", table))
    )
    assert app.execute("SELECT to_regclass(%s)", (f"pg_temp.{table}",)).fetchone()[0] is not None


def _probe_log(app: Any) -> list[tuple[str, bool]]:
    return [(str(r[0]), bool(r[1])) for r in app.execute("SELECT * FROM pg_temp.lbt_probe_log")]


def _account(su: Any) -> str:
    actor = f"act:lbt-{uuid.uuid4().hex[:12]}"
    account = f"acc:{uuid.uuid4()}"
    su.execute("INSERT INTO actors (actor_id, actor_type) VALUES (%s, 'HUMAN')", (actor,))
    su.execute(
        "INSERT INTO accounts (account_id, actor_id, email, display_name)"
        " VALUES (%s, %s, %s, 'Search path probe')",
        (account, actor, f"{actor[4:]}@lab.example"),
    )
    return account


def _audited(su: Any, account: str, role: str) -> int:
    row = su.execute(
        "SELECT count(*) FROM public.account_change_audit WHERE account_id = %s"
        " AND operation = 'UPDATE' AND new_values ->> 'system_role' = %s",
        (account, role),
    ).fetchone()
    return int(row[0])


def _policies(su: Any) -> str:
    """Two owner-registered versions of one policy, 2.0.0 superseding 1.0.0 (and the project the
    gate's decisions are recorded in)."""
    su.execute(
        "INSERT INTO projects (project_id, name) VALUES ('prj:lbt-probe', 'search path probe')"
        " ON CONFLICT DO NOTHING"
    )
    policy = f"policy:lbt-sp-{uuid.uuid4().hex[:10]}"
    su.execute(
        "INSERT INTO transition_policies (policy_id, version, from_state, candidate_to_state,"
        " supersedes) VALUES (%s, '1.0.0', 'ACTIVE', 'SUPPORTED', NULL),"
        " (%s, '2.0.0', 'ACTIVE', 'SUPPORTED', %s)",
        (policy, policy, f"{policy}@1.0.0"),
    )
    return policy


_GATE = (
    "SELECT belief_transition_record(%s, 'prj:lbt-probe', 'hyp:lbt-probe', 'BELIEF_TRANSITION',"
    " 'DENY', %s, %s, 'ACTIVE', 'SUPPORTED', NULL, NULL, '{}',"
    " 'sha256:' || encode(sha256(convert_to('{}', 'UTF8')), 'hex'), 'x', NULL, NULL,"
    " clock_timestamp(), NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)"
)


def _decisions(su: Any, decision: str) -> int:
    row = su.execute(
        "SELECT count(*) FROM public.belief_transition_decisions WHERE decision_id = %s",
        (decision,),
    ).fetchone()
    return int(row[0])


# -- F-1: the migrator's functions read and write the real tables ---------------------------------


def test_f1_an_account_change_is_audited_despite_a_temporary_audit_table(su, roles, app):
    account = _account(su)
    _probe(app, "account_change_audit")
    app.execute("UPDATE accounts SET system_role = 'ADMIN' WHERE account_id = %s", (account,))
    assert _audited(su, account, "ADMIN") == 1, "the account change went unaudited"
    captured = app.execute("SELECT count(*) FROM pg_temp.account_change_audit").fetchone()[0]
    assert captured == 0, "the audit row was written into the services' temporary table"


def test_f1_a_temporary_trigger_never_runs_as_the_migrator_through_the_audit(su, roles, app):
    account = _account(su)
    _probe(app, "account_change_audit")
    app.execute("UPDATE accounts SET system_role = 'ADMIN' WHERE account_id = %s", (account,))
    assert _probe_log(app) == [], "a trigger the services wrote ran inside the audit function"


def test_f1_the_gate_reads_the_registered_policies_not_a_temporary_copy(su, roles, app):
    policy = _policies(su)
    control = f"dec:lbt-control-{uuid.uuid4().hex[:8]}"
    with pytest.raises(GateRefused, match="superseded"):
        app.execute(_GATE, (control, policy, "1.0.0"))
    app.execute(
        "CREATE TEMP TABLE transition_policies AS"
        " SELECT * FROM public.transition_policies WHERE supersedes IS NULL"
    )
    attack = f"dec:lbt-attack-{uuid.uuid4().hex[:8]}"
    with pytest.raises(GateRefused, match="superseded"):
        app.execute(_GATE, (attack, policy, "1.0.0"))
    assert _decisions(su, attack) == 0, "a decision under a superseded policy passed the gate"


def test_f1_a_temporary_trigger_never_runs_as_the_migrator_through_the_gate(su, roles, app):
    policy = _policies(su)
    _probe(app, "belief_write_records")
    decision = f"dec:lbt-esc-{uuid.uuid4().hex[:8]}"
    app.execute(_GATE, (decision, policy, "2.0.0"))
    assert _probe_log(app) == [], "a trigger the services wrote ran inside the gate"
    assert _decisions(su, decision) == 1
    (recorded,) = su.execute(
        "SELECT count(*) FROM public.belief_write_records WHERE decision_id = %s", (decision,)
    ).fetchone()
    assert recorded == 1, "the gate's record went into the services' temporary table"


# -- F-2: a temporary pg_class does not make the services the owner -------------------------------


def _shadow_pg_class(app: Any) -> None:
    app.execute(
        "CREATE TEMP TABLE pg_class AS SELECT c.oid,"
        " (SELECT r.oid FROM pg_catalog.pg_roles r WHERE r.rolname = current_user) AS relowner,"
        " c.relname, c.relnamespace FROM pg_catalog.pg_class c"
        " WHERE c.relnamespace = 'public'::regnamespace"
    )
    assert app.execute("SELECT to_regclass('pg_temp.pg_class')").fetchone()[0] is not None


def _grant_insert(su: Any, table: str, role: str) -> None:
    """The privilege handed to the services on purpose: the owner-only trigger is the only guard
    left, as each trigger's own comment says it must be ("even if the privilege is granted by
    mistake")."""
    su.execute(
        sql.SQL("GRANT INSERT ON {} TO {}").format(
            sql.Identifier("public", table), sql.Identifier(role)
        )
    )


def test_f2_the_services_cannot_forge_a_gate_record(su, roles, app):
    """A decision the schema owner stored directly has no gate record yet (as a pre-`011z` row
    would); a record forged for it would make it read as written through the gate."""
    policy = _policies(su)
    decision = f"dec:lbt-rec-{uuid.uuid4().hex[:8]}"
    su.execute(
        "INSERT INTO belief_transition_decisions (decision_id, project_id, subject_id,"
        " decision_type, result, policy_id, policy_version, from_state, to_state,"
        " decision_input_snapshot, input_hash, evaluated_decision, created_at)"
        " VALUES (%s, 'prj:lbt-probe', 'hyp:lbt-probe', 'BELIEF_TRANSITION', 'DENY', %s, '2.0.0',"
        " 'ACTIVE', 'SUPPORTED', '{}', 'sha256:' || encode(sha256(convert_to('{}', 'UTF8')), 'hex'),"
        " 'x', now())",
        (decision, policy),
    )
    _grant_insert(su, "belief_write_records", roles.app)
    _shadow_pg_class(app)
    with pytest.raises(Refused):
        app.execute(
            "INSERT INTO belief_write_records (decision_id, recorded_at, recorded_by)"
            " VALUES (%s, now(), 'x')",
            (decision,),
        )
    (recorded,) = su.execute(
        "SELECT count(*) FROM public.belief_write_records WHERE decision_id = %s", (decision,)
    ).fetchone()
    assert recorded == 0, "a gate record the services forged was stored"


def test_f2_the_services_cannot_quarantine_as_the_owner(su, roles, app):
    policy = _policies(su)
    su.execute("INSERT INTO actors (actor_id, actor_type) VALUES ('act:lbt-probe', 'HUMAN')")
    _grant_insert(su, "owner_quarantines", roles.app)
    _shadow_pg_class(app)
    with pytest.raises(Refused):
        app.execute(
            "INSERT INTO owner_quarantines (subject_kind, subject_id, subject_version, reason,"
            " actor_id, quarantined_at, recorded_by)"
            " VALUES ('TRANSITION_POLICY', %s, '2.0.0', 'probe quarantine by the services',"
            " 'act:lbt-probe', now(), 'x')",
            (policy,),
        )
    (stored,) = su.execute(
        "SELECT count(*) FROM public.owner_quarantines WHERE subject_id = %s", (policy,)
    ).fetchone()
    assert stored == 0, "an owner quarantine the services wrote was stored"


def test_f2_the_services_cannot_enrol_a_signature_verifier(su, roles, app):
    """The review's finding at `afa3966`, where the `2a536e9` revert left the services INSERT on
    `signature_verifiers`: with a temporary pg_class they enrolled a verifier. The REVOKE is not
    restored here (Owner decision 2); the owner-only trigger alone must refuse."""
    su.execute("INSERT INTO actors (actor_id, actor_type) VALUES ('act:lbt-probe', 'HUMAN')")
    _grant_insert(su, "signature_verifiers", roles.app)
    _shadow_pg_class(app)
    with pytest.raises(Refused):
        app.execute(
            "INSERT INTO signature_verifiers (verifier_id, db_role, public_key, reason, actor_id,"
            " enrolled_at, recorded_by)"
            " VALUES ('sv:66687aadf862bd776c8fc18b8e9f8e20', %s,"
            " 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=', 'probe enrolment by the services',"
            " 'act:lbt-probe', now(), 'x')",
            (roles.reader,),
        )
    (stored,) = su.execute("SELECT count(*) FROM public.signature_verifiers").fetchone()
    assert stored == 0, "a signature verifier the services enrolled was stored"


def test_f2_the_services_cannot_register_a_transition_policy(su, roles, app):
    policy = f"policy:lbt-forged-{uuid.uuid4().hex[:8]}"
    _grant_insert(su, "transition_policies", roles.app)
    _shadow_pg_class(app)
    with pytest.raises(Refused):
        app.execute(
            "INSERT INTO transition_policies (policy_id, version, from_state, candidate_to_state)"
            " VALUES (%s, '1.0.0', 'ACTIVE', 'SUPPORTED')",
            (policy,),
        )
    (stored,) = su.execute(
        "SELECT count(*) FROM public.transition_policies WHERE policy_id = %s", (policy,)
    ).fetchone()
    assert stored == 0, "a transition policy the services wrote was stored"


# -- F-3: db-roles takes TEMP away and refuses an unsafe function -----------------------------------


def test_f3_db_roles_leaves_no_role_a_temporary_table(su, roles):
    for role in ("public", roles.app, roles.reader):
        (temp,) = su.execute(
            "SELECT has_database_privilege(%s, current_database(), 'TEMPORARY')", (role,)
        ).fetchone()
        assert temp is False, f"{role} may still create temporary tables"
    with roles.connect(roles.app) as connection, pytest.raises(Refused):
        connection.execute("CREATE TEMP TABLE pg_class (oid oid, relowner oid)")


@pytest.mark.parametrize(
    "setting", ["SET search_path = pg_catalog, public", ""], ids=["no-pg_temp", "no-search_path"]
)
def test_f3_db_roles_refuses_a_definer_function_that_searches_pg_temp_first(su, roles, setting):
    name = f"lbt_unsafe_definer_{secrets.token_hex(4)}"
    su.execute(
        f"CREATE FUNCTION public.{name}() RETURNS integer LANGUAGE sql SECURITY DEFINER"
        f" {setting} AS 'SELECT 1'"
    )
    try:
        with pytest.raises(OperatorRefused, match=name):
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
    finally:
        su.execute(f"DROP FUNCTION public.{name}()")


def test_f3_db_roles_refuses_a_role_that_keeps_temp_through_another_role(su, roles):
    holder = f"lbt_temp_holder_{secrets.token_hex(4)}"
    su.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(holder)))
    try:
        su.execute(
            sql.SQL("GRANT TEMPORARY ON DATABASE {} TO {}").format(
                _database(su), sql.Identifier(holder)
            )
        )
        su.execute(
            sql.SQL("GRANT {} TO {}").format(sql.Identifier(holder), sql.Identifier(roles.app))
        )
        with pytest.raises(OperatorRefused, match="temporary tables"):
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
    finally:
        su.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(holder)))
        su.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(holder)))


# -- the database as built -----------------------------------------------------------------------


def test_every_definer_function_in_the_database_searches_pg_temp_last(su):
    rows = su.execute(
        "SELECT p.oid::regprocedure::text, p.prosecdef, p.proconfig, p.prosrc"
        " FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace"
        " WHERE n.nspname = 'public'"
    ).fetchall()
    catalogs = [
        r[0]
        for r in su.execute(
            "SELECT relname FROM pg_catalog.pg_class"
            " WHERE relnamespace = 'pg_catalog'::regnamespace AND relkind IN ('r', 'v', 'm')"
        )
    ]
    catalog = re.compile(r"(?<![\w.\"])(" + "|".join(map(re.escape, catalogs)) + r")\b")
    definers = [r for r in rows if r[1]]
    assert len(definers) >= 14, definers
    bad_path = [
        (name, config)
        for name, definer, config, _ in rows
        if (definer or any(c.startswith("search_path=") for c in config or ()))
        and "search_path=pg_catalog, public, pg_temp" not in (config or ())
    ]
    assert not bad_path, bad_path
    unqualified = [name for name, _, _, src in rows if catalog.search(src)]
    assert not unqualified, unqualified


def test_the_static_reader_sees_what_postgresql_built(su):
    """`tests/migration_functions.py` reads the SQL files alone; the static guard is only as good
    as that reading. Every function, its SECURITY DEFINER flag, its search_path and its body."""
    model = functions()
    rows = su.execute(
        "SELECT p.proname, p.pronargs, p.prosecdef, p.proconfig, p.prosrc"
        " FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace"
        " WHERE n.nspname = 'public'"
    ).fetchall()
    built = {(str(r[0]), int(r[1])): r for r in rows}
    assert set(model) == set(built), set(model) ^ set(built)
    for key, (_, _, definer, config, source) in built.items():
        path = next((c for c in config or () if c.startswith("search_path=")), None)
        function = model[key]
        read = (
            None
            if function.search_path is None
            else "search_path=" + ", ".join(function.search_path)
        )
        assert (function.definer, read, function.body) == (definer, path, source), key
