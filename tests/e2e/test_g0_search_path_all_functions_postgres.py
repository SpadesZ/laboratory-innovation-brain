"""G0 safety: every function names its search_path, and TEMP is not db-roles' alone (review of 003i).

The SEC-007 review of `003i` (2026-12-18) found, as the services' role, at `7f1a365`:

N-1  191 functions in `public` (137 triggers) named no search_path, so they ran under the caller's,
     and a caller's path that does not name `pg_temp` searches the caller's temporary tables FIRST.
     Their only defence was `db-roles` revoking TEMP. With TEMP handed back, a temporary `accounts`
     naming a non-administrator ADMIN/ACTIVE let `admin_access_is_by_an_admin` record that person's
     oversight access. The same holds for `llm_requires_administrator` and a temporary
     `llm_administrators`: a non-administrator registers a language-model connection.
N-2  `db-roles` counted TEMP, ownership and the role attributes only through INHERIT memberships,
     so a NOINHERIT membership with SET ROLE -- and `pg_write_all_data`, `pg_execute_server_program`
     and the like -- passed.
N-3  The TEMP revoke lived in `db-roles` only, and `db-roles` refuses while a service session holds
     a temporary table; `bootstrap.sh` (`set -eu`) then stopped `init` with TEMP still granted.

The fix, each part tested ON ITS OWN, as the deployment's real least-privilege role:

  search_path (`003j`)   every function names `pg_catalog, public, pg_temp`; with TEMP handed back on
                         purpose, the temporary tables are never read in place of the real ones;
  TEMP (`003j`)          the migrations alone take TEMP from PUBLIC, with no `db-roles` run;
  `db-roles`             revokes TEMP before any refusal, counts every membership (`pg_has_role(...,
                         'MEMBER')`, SET ROLE included) and refuses the dangerous predefined roles.

Reverse control: the same file at `296fa28` (before `003j` and this `db-roles`) fails --
docs/implementation/L1/evidence/search-path-all-functions-before-296fa28.txt.

Engineering evidence only; a privilege change under S35-SEC-007, not authorised by this file.
"""

from __future__ import annotations

import re
import secrets
import subprocess
import sys
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from lab_brain.interfaces.deployment import OperatorRefused, grant_database_roles
from tests.integration import test_g0_spend_admin_postgres as _roles
from tests.postgres_fixtures import database_url

pytestmark = pytest.mark.postgres

ROOT = Path(__file__).resolve().parents[2]
MIGRATION = ROOT / "migrations" / "003j_every_function_names_its_search_path.sql"
SAFE = "search_path=pg_catalog, public, pg_temp"

su = _roles.su
roles = _roles.roles

#: How a trigger refuses (RAISE) or the database refuses a privilege.
Refused = (psycopg.errors.RaiseException, psycopg.errors.InsufficientPrivilege)


def _database(su: Any) -> sql.Identifier:
    return sql.Identifier(su.execute("SELECT current_database()").fetchone()[0])


def _grant_temp(su: Any, role: str) -> None:
    su.execute(
        sql.SQL("GRANT TEMPORARY ON DATABASE {} TO {}").format(_database(su), sql.Identifier(role))
    )


@pytest.fixture
def app(db: Any, su: Any, roles: Any) -> Iterator[Any]:
    """The services' role, with the database's TEMP privilege handed back to it on purpose, so the
    search_path defence is tested without the TEMP one. Dropped with the role."""
    _grant_temp(su, roles.app)
    with roles.connect(roles.app) as connection:
        yield connection


def _actor(su: Any) -> str:
    actor = f"act:lbt-{uuid.uuid4().hex[:12]}"
    su.execute(
        "INSERT INTO actors (actor_id, actor_type, display_name) VALUES (%s, 'HUMAN', 'probe')",
        (actor,),
    )
    return actor


def _fake_admin_accounts(connection: Any, actor: str) -> None:
    """A temporary `accounts` in which `actor` is an active administrator."""
    connection.execute("CREATE TEMP TABLE accounts (actor_id TEXT, system_role TEXT, status TEXT)")
    connection.execute("INSERT INTO pg_temp.accounts VALUES (%s, 'ADMIN', 'ACTIVE')", (actor,))


def _oversight(connection: Any, actor: str) -> None:
    connection.execute(
        "INSERT INTO admin_access_log (access_id, admin_actor_id, subject)"
        " VALUES (%s, %s, 'forged oversight entry')",
        (f"aal:{uuid.uuid4().hex[:12]}", actor),
    )


def _logged(su: Any, actor: str) -> int:
    row = su.execute(
        "SELECT count(*) FROM public.admin_access_log WHERE admin_actor_id = %s", (actor,)
    ).fetchone()
    return int(row[0])


# -- N-1: functions with no search_path read the real tables --------------------------------------


@pytest.mark.parametrize(
    "caller_path", [None, "pg_temp, public, pg_catalog"], ids=["callers-default", "pg_temp-first"]
)
def test_n1_a_temporary_accounts_does_not_make_a_non_administrator_an_administrator(
    su, app, caller_path
):
    """The function's own search_path wins over the caller's, even one that names pg_temp first."""
    actor = _actor(su)
    _fake_admin_accounts(app, actor)
    if caller_path is not None:
        app.execute(f"SET search_path = {caller_path}")
    with pytest.raises(Refused, match="not an active administrator"):
        _oversight(app, actor)
    assert _logged(su, actor) == 0, "a non-administrator's oversight access was recorded"


def test_n1_a_temporary_llm_administrators_does_not_grant_the_language_model_routes(su, app):
    actor = _actor(su)
    app.execute("CREATE TEMP TABLE llm_administrators AS SELECT * FROM public.llm_administrators")
    app.execute(
        "INSERT INTO pg_temp.llm_administrators (actor_id, granted_at, granted_through)"
        " VALUES (%s, now(), 'OPERATOR_CLI')",
        (actor,),
    )
    connection_id = f"llc:lbt-{uuid.uuid4().hex[:10]}"
    with pytest.raises(Refused, match="not an LLM administrator"):
        app.execute(
            "INSERT INTO llm_connections (connection_id, name, provider_kind, base_url, reach,"
            " created_by, created_at, updated_at) VALUES (%s, %s, 'OPENAI_COMPATIBLE',"
            " 'https://llm.example.org/v1', 'EXTERNAL', %s, now(), now())",
            (connection_id, connection_id[4:], actor),
        )
    (stored,) = su.execute(
        "SELECT count(*) FROM public.llm_connections WHERE connection_id = %s", (connection_id,)
    ).fetchone()
    assert stored == 0, "a non-administrator registered a language-model connection"


def test_n1_a_role_reached_with_set_role_cannot_plant_a_table_either(su, roles):
    """N-2's route to TEMP (a NOINHERIT membership with SET ROLE, which `db-roles` now refuses) is
    tested against the search_path defence too: the planted table is still never read."""
    if int(su.execute("SHOW server_version_num").fetchone()[0]) < 160000:
        pytest.skip("GRANT ... WITH SET needs PostgreSQL 16")
    holder = f"lbt_tempholder_{secrets.token_hex(4)}"
    su.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(holder)))
    try:
        _grant_temp(su, holder)
        su.execute(
            sql.SQL("GRANT {} TO {} WITH INHERIT FALSE, SET TRUE").format(
                sql.Identifier(holder), sql.Identifier(roles.app)
            )
        )
        actor = _actor(su)
        with roles.connect(roles.app) as connection:
            connection.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(holder)))
            _fake_admin_accounts(connection, actor)
            connection.execute(
                sql.SQL("GRANT SELECT ON pg_temp.accounts TO {}").format(sql.Identifier(roles.app))
            )
            connection.execute("RESET ROLE")
            with pytest.raises(Refused, match="not an active administrator"):
                _oversight(connection, actor)
        assert _logged(su, actor) == 0
    finally:
        su.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(holder)))
        su.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(holder)))


def test_n1_every_function_in_the_database_names_the_safe_search_path(su):
    rows = su.execute(
        "SELECT p.oid::regprocedure::text, p.proconfig"
        " FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace"
        " WHERE n.nspname = 'public' AND p.prokind IN ('f', 'p')"
        "   AND NOT EXISTS (SELECT 1 FROM pg_catalog.pg_depend d"
        "                    WHERE d.classid = 'pg_catalog.pg_proc'::regclass"
        "                      AND d.objid = p.oid AND d.deptype = 'e')"
    ).fetchall()
    assert len(rows) > 200, rows
    bad = [(name, config) for name, config in rows if SAFE not in (config or ())]
    assert not bad, bad


@pytest.mark.parametrize(
    "setting", ["SET search_path = public, pg_catalog", ""], ids=["no-pg_temp", "no-search_path"]
)
def test_n1_db_roles_refuses_an_ordinary_function_without_the_safe_search_path(su, roles, setting):
    """Not only SECURITY DEFINER functions (`003i`): a plain trigger function in `public` that
    searches the caller's temporary tables first is refused before anything is granted."""
    name = f"lbt_unsafe_invoker_{secrets.token_hex(4)}"
    su.execute(
        f"CREATE FUNCTION public.{name}() RETURNS trigger LANGUAGE plpgsql {setting}"
        " AS 'BEGIN RETURN NEW; END'"
    )
    try:
        with pytest.raises(OperatorRefused, match=name):
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
    finally:
        su.execute(f"DROP FUNCTION public.{name}()")
    su.execute("ALTER FUNCTION public.admin_access_is_by_an_admin() RESET search_path")
    try:
        with pytest.raises(OperatorRefused, match="admin_access_is_by_an_admin"):
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
    finally:
        su.execute(
            "ALTER FUNCTION public.admin_access_is_by_an_admin()"
            " SET search_path = pg_catalog, public, pg_temp"
        )


def _self_check() -> str:
    """The last DO block of `003j`: the migration's own check of what it leaves."""
    text = MIGRATION.read_text(encoding="utf-8")
    blocks = re.findall(r"^DO \$\$.*?^\$\$;", text, re.S | re.M)
    assert len(blocks) == 2, blocks
    return blocks[-1]


@pytest.mark.parametrize(
    "breach",
    [
        "CREATE FUNCTION public.lbt_no_path() RETURNS integer LANGUAGE sql AS 'SELECT 1'",
        "CREATE FUNCTION public.lbt_no_path() RETURNS integer LANGUAGE sql"
        " SET search_path = public, pg_catalog AS 'SELECT 1'",
        "GRANT TEMPORARY ON DATABASE {db} TO PUBLIC",
    ],
    ids=["no-search_path", "pg_temp-not-named", "public-temp"],
)
def test_the_migrations_own_check_refuses_what_it_should(su, breach):
    """The migration's final block fails on a function without the safe path, or PUBLIC's TEMP.
    Run in a transaction that is rolled back."""
    (database,) = su.execute("SELECT quote_ident(current_database())").fetchone()
    with psycopg.connect(database_url(), autocommit=False) as connection:
        connection.execute(_self_check())  # passes as the migrations leave the database
        connection.execute(breach.format(db=database))
        with pytest.raises(psycopg.errors.RaiseException, match="003j"):
            connection.execute(_self_check())
        connection.rollback()


# -- N-3: the migrations take TEMP from PUBLIC; a refused db-roles leaves it revoked -------------


def _url(database: str, **params: str) -> str:
    return make_conninfo(**{**conninfo_to_dict(database_url()), "dbname": database, **params})


def test_n3_the_migrations_alone_take_temp_from_public(su):
    """A fresh database, migrated and nothing else -- no `service_roles.py`, no `db-roles`: a
    plain login role cannot create a temporary table in it."""
    name = f"lbt_sp_fresh_{secrets.token_hex(4)}"
    login = f"lbt_sp_plain_{secrets.token_hex(4)}"
    password = secrets.token_hex(16)
    su.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    su.execute(
        sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
            sql.Identifier(login), sql.Literal(password)
        )
    )
    try:
        done = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "migrate.py"), "--database-url", _url(name)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stdout + done.stderr
        with psycopg.connect(_url(name), autocommit=True) as fresh:
            (public_temp,) = fresh.execute(
                "SELECT has_database_privilege('public', current_database(), 'TEMPORARY')"
            ).fetchone()
            assert public_temp is False, "PUBLIC may still create temporary tables"
        with (
            psycopg.connect(_url(name, user=login, password=password), autocommit=True) as plain,
            pytest.raises(psycopg.errors.InsufficientPrivilege),
        ):
            plain.execute("CREATE TEMP TABLE accounts (actor_id TEXT)")
    finally:
        su.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name)))
        su.execute(sql.SQL("DROP ROLE IF EXISTS {}").format(sql.Identifier(login)))


def test_n3_a_live_temporary_table_refuses_db_roles_and_leaves_temp_revoked(su, db, roles):
    """A service session that kept a temporary table (TEMP was granted when it was made): `db-roles`
    refuses, says why, grants nothing -- and TEMP is already gone from PUBLIC and both roles, and
    the table it kept is never read in place of the real one."""
    _grant_temp(su, roles.app)
    actor = _actor(su)
    with roles.connect(roles.app) as session:
        _fake_admin_accounts(session, actor)
        with pytest.raises(
            OperatorRefused, match="temporary tables in sessions that are still open"
        ):
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
        for role in ("public", roles.app, roles.reader):
            (temp,) = su.execute(
                "SELECT has_database_privilege(%s, current_database(), 'TEMPORARY')", (role,)
            ).fetchone()
            assert temp is False, f"{role} may still create temporary tables after the refusal"
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            session.execute("CREATE TEMP TABLE another (x INT)")
        with pytest.raises(Refused, match="not an active administrator"):
            _oversight(session, actor)
        assert _logged(su, actor) == 0
    grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)  # session ended


# -- N-2: db-roles counts every membership, and refuses the dangerous predefined roles ------------


def _version(su: Any) -> int:
    return int(su.execute("SHOW server_version_num").fetchone()[0])


@pytest.fixture
def helper(su: Any) -> Iterator[str]:
    name = f"lbt_sp_helper_{secrets.token_hex(4)}"
    su.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(name)))
    try:
        yield name
    finally:
        su.execute("DROP TABLE IF EXISTS public.lbt_sp_owned")
        su.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(name)))
        su.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(name)))


def _member(su: Any, granted: str, to: str, how: str) -> None:
    su.execute(sql.SQL("GRANT {} TO {}" + how).format(sql.Identifier(granted), sql.Identifier(to)))


@pytest.mark.parametrize(
    ("setup", "refusal"),
    [
        ("temp", "temporary tables"),
        ("owner", "acts as a role that owns"),
        ("createrole", "can create roles"),
    ],
)
def test_n2_db_roles_refuses_a_set_role_membership(su, roles, helper, setup, refusal):
    """`GRANT ... WITH INHERIT FALSE, SET TRUE`: nothing is inherited, everything is one SET ROLE
    away. `has_database_privilege` and `pg_has_role(..., 'USAGE')` missed it."""
    if _version(su) < 160000:
        pytest.skip("GRANT ... WITH SET needs PostgreSQL 16")
    if setup == "temp":
        _grant_temp(su, helper)
    elif setup == "owner":
        su.execute("CREATE TABLE public.lbt_sp_owned (x INT)")
        su.execute(
            sql.SQL("ALTER TABLE public.lbt_sp_owned OWNER TO {}").format(sql.Identifier(helper))
        )
    else:
        su.execute(sql.SQL("ALTER ROLE {} CREATEROLE").format(sql.Identifier(helper)))
    _member(su, helper, roles.app, " WITH INHERIT FALSE, SET TRUE")
    with pytest.raises(OperatorRefused, match=refusal) as refused:
        grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
    assert helper in str(refused.value) or setup == "owner", refused.value


@pytest.mark.parametrize(
    ("predefined", "which"),
    [
        ("pg_write_all_data", "app"),
        ("pg_execute_server_program", "app"),
        ("pg_read_server_files", "app"),
        ("pg_read_all_data", "reader"),
        ("pg_signal_backend", "reader"),
    ],
)
def test_n2_db_roles_refuses_a_dangerous_predefined_role(su, roles, predefined, which):
    role = roles.app if which == "app" else roles.reader
    _member(su, predefined, role, "")
    try:
        with pytest.raises(OperatorRefused, match="predefined role") as refused:
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
        assert predefined in str(refused.value)
    finally:
        su.execute(
            sql.SQL("REVOKE {} FROM {}").format(sql.Identifier(predefined), sql.Identifier(role))
        )


def test_n2_a_predefined_role_reached_only_through_another_role_is_refused(su, roles, helper):
    _member(su, "pg_write_all_data", helper, "")
    how = " WITH INHERIT FALSE, SET TRUE" if _version(su) >= 160000 else ""
    _member(su, helper, roles.app, how)
    with pytest.raises(OperatorRefused, match="pg_write_all_data"):
        grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)


def test_n2_a_refused_run_grants_nothing_but_still_takes_temp(su, roles):
    """The refusal comes before any grant, and after the TEMP revoke."""
    _grant_temp(su, roles.reader)
    _member(su, "pg_write_all_data", roles.app, "")
    try:
        su.execute(sql.SQL("REVOKE ALL ON actors FROM {}").format(sql.Identifier(roles.app)))
        with pytest.raises(OperatorRefused, match="predefined role"):
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
        # pg_write_all_data gives no SELECT; the grant that was refused would have.
        (granted,) = su.execute(
            "SELECT has_table_privilege(%s, 'public.actors', 'SELECT')", (roles.app,)
        ).fetchone()
        assert granted is False, "a refused run granted the services' role a table"
        (temp,) = su.execute(
            "SELECT has_database_privilege(%s, current_database(), 'TEMPORARY')", (roles.reader,)
        ).fetchone()
        assert temp is False
    finally:
        su.execute(sql.SQL("REVOKE pg_write_all_data FROM {}").format(sql.Identifier(roles.app)))
