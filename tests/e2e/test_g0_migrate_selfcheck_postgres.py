"""G0 safety: `migrate.py` checks what the migrations leave on every run; `db-roles` refuses the
monitoring roles (SEC-007 review of `003j`, 2026-12-19).

N7-1  `003j` revokes PUBLIC's TEMPORARY privilege once. A database's own privileges do not travel
      with a template copy or a `pg_dump`/`pg_restore` (only `pg_dump -C` or `pg_dumpall` carry
      them), so the copy comes back with PUBLIC's TEMP while its ledger says `003j` is applied, and
      `migrate.py` answered "up to date". Now every run revokes it again (the migrator owns the
      database) and says so; a grant it cannot remove refuses the run.
N7-4  `003j`'s final check ran once. A later migration that creates a function without the safe
      search_path -- or replaces one with `CREATE OR REPLACE`, which drops its SET -- passed
      `migrate.py`. Now every run refuses such a function, and a migration declared after `003j`
      that leaves one is rolled back before it is recorded.
N7-2  `db-roles` accepted `pg_monitor`, `pg_read_all_stats`, `pg_read_all_settings`,
      `pg_stat_scan_tables`, `pg_checkpoint` and `pg_use_reserved_connections`; with `pg_monitor`
      the services' role read the migrator's SQL text. Now they are refused like the others.

Reverse control: the same file at `a43e911` fails (docs/implementation/L1/evidence/
migrate-selfcheck-before-a43e911.txt). Every database here is a throwaway one this file creates
and drops.

Engineering evidence only; a privilege change under S35-SEC-007, not authorised by this file.
"""

from __future__ import annotations

import importlib.util
import os
import re
import secrets
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any
from urllib.parse import quote

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

from lab_brain.interfaces.deployment import (
    DANGEROUS_PREDEFINED_ROLES,
    OperatorRefused,
    grant_database_roles,
)
from tests.integration import test_g0_spend_admin_postgres as _roles
from tests.postgres_fixtures import database_url

pytestmark = pytest.mark.postgres

ROOT = Path(__file__).resolve().parents[2]
MIGRATE = ROOT / "scripts" / "migrate.py"

su = _roles.su
roles = _roles.roles


def _url(database: str, **params: str) -> str:
    """A URI, so that `migrate.py`'s "database :" line (the part after the '@') shows no password."""
    p = {**conninfo_to_dict(database_url()), "dbname": database, **params}
    user, password = (
        quote(str(p.get("user", "")), safe=""),
        quote(str(p.get("password", "")), safe=""),
    )
    host, port = p.get("host", "localhost"), p.get("port", "5432")
    return f"postgresql://{user}:{password}@{host}:{port}/{quote(database, safe='')}"


def _migrate(database: str, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(MIGRATE), "--database-url", _url(database), *extra],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )


def _public_temp(database: str) -> bool:
    with psycopg.connect(_url(database), autocommit=True) as connection:
        (temp,) = connection.execute(
            "SELECT has_database_privilege('public', current_database(), 'TEMPORARY')"
        ).fetchone()
    return bool(temp)


@pytest.fixture(scope="module")
def admin() -> Iterator[Any]:
    """An autocommit connection to the maintenance database, for CREATE and DROP DATABASE."""
    with psycopg.connect(_url("postgres"), autocommit=True) as connection:
        yield connection


@pytest.fixture(scope="module")
def migrated(admin: Any) -> Iterator[str]:
    """A fresh database the migrations alone built -- the source of every copy below."""
    name = f"lbt_mc_src_{secrets.token_hex(4)}"
    admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    try:
        done = _migrate(name)
        assert done.returncode == 0, done.stdout + done.stderr
        assert _public_temp(name) is False
        yield name
    finally:
        admin.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name))
        )


@pytest.fixture
def copied(admin: Any, migrated: str) -> Iterator[str]:
    """A template copy of the migrated database: its ledger says `003j` is applied, and its own
    ACL is the default one, in which PUBLIC has TEMP."""
    name = f"lbt_mc_copy_{secrets.token_hex(4)}"
    admin.execute(
        sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(
            sql.Identifier(name), sql.Identifier(migrated)
        )
    )
    try:
        yield name
    finally:
        admin.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name))
        )


def _in(database: str, *statements: str) -> None:
    with psycopg.connect(_url(database), autocommit=True) as connection:
        for statement in statements:
            connection.execute(statement)  # type: ignore[arg-type]


def _assert_plain_login_cannot_create_a_temporary_table(admin: Any, database: str) -> None:
    login = f"lbt_mc_plain_{secrets.token_hex(4)}"
    password = secrets.token_hex(16)
    admin.execute(
        sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
            sql.Identifier(login), sql.Literal(password)
        )
    )
    try:
        with (
            psycopg.connect(_url(database, user=login, password=password), autocommit=True) as c,
            pytest.raises(psycopg.errors.InsufficientPrivilege),
        ):
            c.execute("CREATE TEMP TABLE accounts (actor_id TEXT)")
    finally:
        admin.execute(sql.SQL("DROP ROLE IF EXISTS {}").format(sql.Identifier(login)))


# -- N7-1: TEMP comes back with a copy or a restore; every run takes it away again ---------------


def test_n7_1_a_template_copy_gets_publics_temp_back_and_the_next_run_revokes_it(admin, copied):
    assert _public_temp(copied) is True, "a template copy no longer resets the database's ACL"
    done = _migrate(copied)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "pending  : 0" in done.stdout, done.stdout
    assert f"revoked  TEMPORARY ON DATABASE {copied} FROM PUBLIC" in done.stdout, done.stdout
    assert "up to date" in done.stdout
    assert _public_temp(copied) is False
    _assert_plain_login_cannot_create_a_temporary_table(admin, copied)
    again = _migrate(copied)
    assert again.returncode == 0, again.stdout + again.stderr
    assert "revoked" not in again.stdout, "a run with nothing to revoke said it revoked"


def _client(tool: str, server_major: int) -> str | None:
    """A `pg_dump`/`pg_restore` at least as new as the server (an older one refuses to dump)."""
    found = [
        shutil.which(tool),
        *sorted((str(p) for p in Path("/usr/lib/postgresql").glob(f"*/bin/{tool}")), reverse=True),
    ]
    for candidate in filter(None, found):
        out = subprocess.run([candidate, "--version"], capture_output=True, text=True, check=False)
        match = re.search(r"(\d+)(?:\.\d+)?", out.stdout)
        if match and int(match.group(1)) >= server_major:
            return candidate
    return None


def test_n7_1_a_pg_dump_pg_restore_gets_publics_temp_back_and_the_next_run_revokes_it(
    admin, migrated, tmp_path
):
    """The restore the review measured: `pg_dump -Fc` of a migrated database, `pg_restore` into a
    new one. Functions keep their search_path; the database's own ACL does not travel."""
    (major,) = admin.execute("SELECT current_setting('server_version_num')::int / 10000").fetchone()
    dump, restore = _client("pg_dump", int(major)), _client("pg_restore", int(major))
    if dump is None or restore is None:
        pytest.skip(f"no pg_dump/pg_restore at least as new as the server (PostgreSQL {major})")
    target = f"lbt_mc_restored_{secrets.token_hex(4)}"
    archive = tmp_path / "migrated.dump"
    params = conninfo_to_dict(database_url())
    env = {**os.environ, "PGPASSWORD": str(params.get("password", ""))}
    common = [
        "-h", str(params.get("host", "localhost")),
        "-p", str(params.get("port", "5432")),
        "-U", str(params.get("user", "")),
    ]  # fmt: skip
    admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target)))
    try:
        for argv in (
            [dump, *common, "-Fc", "-f", str(archive), migrated],
            [restore, *common, "-d", target, "--exit-on-error", str(archive)],
        ):
            ran = subprocess.run(argv, env=env, capture_output=True, text=True, check=False)
            assert ran.returncode == 0, ran.stdout + ran.stderr
        assert _public_temp(target) is True, "the restore carried the database's ACL after all"
        with psycopg.connect(_url(target), autocommit=True) as restored:
            (unsafe,) = restored.execute(
                "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
                " WHERE n.nspname = 'public' AND NOT 'search_path=pg_catalog, public, pg_temp'"
                "   = ANY(coalesce(p.proconfig, '{}'))"
            ).fetchone()
            assert unsafe == 0, "the restore dropped a function's search_path"
        done = _migrate(target)
        assert done.returncode == 0, done.stdout + done.stderr
        assert "pending  : 0" in done.stdout, done.stdout
        assert f"revoked  TEMPORARY ON DATABASE {target} FROM PUBLIC" in done.stdout, done.stdout
        assert _public_temp(target) is False
        _assert_plain_login_cannot_create_a_temporary_table(admin, target)
    finally:
        admin.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(target))
        )


def test_n7_1_status_reports_publics_temp_and_changes_nothing(copied):
    done = _migrate(copied, "--status")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "a run without --status revokes it" in done.stdout, done.stdout
    assert _public_temp(copied) is True, "--status changed the database"


def test_n7_1_a_grant_the_migrator_cannot_revoke_refuses_the_run(admin, copied):
    """PUBLIC's TEMP granted by another role (with a grant option): the owner's REVOKE leaves it
    -- PostgreSQL only warns -- so the run is refused, naming the grantor, not reported clean."""
    grantor = f"lbt_mc_grantor_{secrets.token_hex(4)}"
    admin.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(grantor)))
    try:
        _in(
            copied,
            f"REVOKE TEMPORARY ON DATABASE {copied} FROM PUBLIC",
            f"GRANT TEMPORARY ON DATABASE {copied} TO {grantor} WITH GRANT OPTION",
        )
        with psycopg.connect(_url(copied), autocommit=True) as c:
            c.execute(f"SET ROLE {grantor}")  # type: ignore[arg-type]
            c.execute(f"GRANT TEMPORARY ON DATABASE {copied} TO PUBLIC")  # type: ignore[arg-type]
        done = _migrate(copied)
        assert done.returncode == 1, done.stdout + done.stderr
        assert "FAIL  self-check: PUBLIC may still create temporary tables" in done.stdout
        assert grantor in done.stdout, done.stdout
        assert _public_temp(copied) is True
    finally:
        admin.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(copied))
        )
        admin.execute(sql.SQL("DROP ROLE IF EXISTS {}").format(sql.Identifier(grantor)))


# -- N7-4: a function without the safe search_path refuses every run -----------------------------


@pytest.mark.parametrize(
    "definition",
    [
        "CREATE FUNCTION public.lbt_mc_later() RETURNS trigger LANGUAGE plpgsql"
        " AS 'BEGIN RETURN NEW; END'",
        "CREATE FUNCTION public.lbt_mc_later() RETURNS trigger LANGUAGE plpgsql"
        " SET search_path = public, pg_catalog AS 'BEGIN RETURN NEW; END'",
        "CREATE FUNCTION public.lbt_mc_later() RETURNS trigger LANGUAGE plpgsql"
        " SET search_path = pg_temp, public, pg_catalog AS 'BEGIN RETURN NEW; END'",
    ],
    ids=["no-search_path", "pg_temp-not-named", "pg_temp-first"],
)
def test_n7_4_a_later_function_without_the_safe_search_path_refuses_the_run(copied, definition):
    _in(copied, definition)
    done = _migrate(copied)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "FAIL  self-check:" in done.stdout, done.stdout
    assert "lbt_mc_later()" in done.stdout, done.stdout
    assert "up to date" not in done.stdout
    # TEMP is taken first, on its own: a refused run does not leave it with PUBLIC.
    assert _public_temp(copied) is False
    status = _migrate(copied, "--status")
    assert status.returncode == 1, status.stdout + status.stderr
    assert "lbt_mc_later()" in status.stdout, status.stdout


def test_n7_4_create_or_replace_drops_the_set_and_the_next_run_refuses(copied):
    """`CREATE OR REPLACE FUNCTION` without SET clears the function's search_path."""
    safe = (
        "CREATE OR REPLACE FUNCTION public.lbt_mc_replaced() RETURNS integer LANGUAGE sql"
        " SET search_path = pg_catalog, public, pg_temp AS 'SELECT 1'"
    )
    _in(copied, safe)
    assert _migrate(copied).returncode == 0
    _in(
        copied,
        "CREATE OR REPLACE FUNCTION public.lbt_mc_replaced() RETURNS integer LANGUAGE sql"
        " AS 'SELECT 2'",
    )
    done = _migrate(copied)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "lbt_mc_replaced()" in done.stdout, done.stdout


def test_n7_4_a_function_reading_a_catalog_unqualified_refuses_the_run(copied):
    _in(
        copied,
        "CREATE FUNCTION public.lbt_mc_catalog() RETURNS bigint LANGUAGE sql"
        " SET search_path = pg_catalog, public, pg_temp AS 'SELECT count(*) FROM pg_class'",
    )
    done = _migrate(copied)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "read a system catalog without pg_catalog." in done.stdout, done.stdout
    assert "lbt_mc_catalog()" in done.stdout, done.stdout


def _runner(tmp_path: Path, later: dict[str, str]) -> ModuleType:
    """`scripts/migrate.py`, loaded on its own, with migrations declared after `003j`: a copy of
    every migration file plus ``later``, in a directory of this test's own."""
    name = f"lbt_migrate_selfcheck_{secrets.token_hex(4)}"
    spec = importlib.util.spec_from_file_location(name, MIGRATE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    directory = tmp_path / "migrations"
    directory.mkdir()
    for path in (ROOT / "migrations").glob("*.sql"):
        shutil.copyfile(path, directory / path.name)
    for filename, text in later.items():
        (directory / filename).write_text(text, encoding="utf-8")
    module.APPLY_ORDER = (*module.APPLY_ORDER, *later)  # type: ignore[attr-defined]
    module.migrations_dir = lambda: directory  # type: ignore[attr-defined]
    return module


def _ledger(database: str, filename: str) -> bool:
    with psycopg.connect(_url(database), autocommit=True) as c:
        row = c.execute("SELECT 1 FROM schema_migrations WHERE filename = %s", (filename,))
        return row.fetchone() is not None


def _function_exists(database: str, name: str) -> bool:
    with psycopg.connect(_url(database), autocommit=True) as c:
        row = c.execute(
            "SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
            " WHERE n.nspname = 'public' AND p.proname = %s",
            (name,),
        )
        return row.fetchone() is not None


def test_n7_4_a_later_migration_that_leaves_an_unsafe_function_is_rolled_back(
    copied, tmp_path, capsys, monkeypatch
):
    later = "900a_lbt_later_function.sql"
    module = _runner(
        tmp_path,
        {
            later: "CREATE FUNCTION public.lbt_mc_migration() RETURNS trigger LANGUAGE plpgsql"
            " AS 'BEGIN RETURN NEW; END';\n"
        },
    )
    monkeypatch.setattr(sys, "argv", [str(MIGRATE), "--database-url", _url(copied)])
    assert module.main() == 1
    out = capsys.readouterr().out
    assert f"FAIL  {later}: refused, nothing recorded" in out, out
    assert "lbt_mc_migration()" in out, out
    assert not _ledger(copied, later), "the refused migration was recorded as applied"
    assert not _function_exists(copied, "lbt_mc_migration"), "the refused migration was kept"


def test_n7_4_a_later_migration_that_names_the_safe_search_path_is_applied(
    copied, tmp_path, capsys, monkeypatch
):
    later = "900b_lbt_later_function.sql"
    module = _runner(
        tmp_path,
        {
            later: "CREATE FUNCTION public.lbt_mc_migration_ok() RETURNS trigger LANGUAGE plpgsql"
            " SET search_path = pg_catalog, public, pg_temp AS 'BEGIN RETURN NEW; END';\n"
        },
    )
    monkeypatch.setattr(sys, "argv", [str(MIGRATE), "--database-url", _url(copied)])
    assert module.main() == 0
    out = capsys.readouterr().out
    assert f"applied  {later}" in out, out
    assert "self-check: every function in public" in out, out
    assert _ledger(copied, later)


# -- N7-2: db-roles refuses the monitoring roles --------------------------------------------------


def _member(su: Any, granted: str, to: str) -> None:
    su.execute(sql.SQL("GRANT {} TO {}").format(sql.Identifier(granted), sql.Identifier(to)))


def _revoke(su: Any, granted: str, to: str) -> None:
    su.execute(sql.SQL("REVOKE {} FROM {}").format(sql.Identifier(granted), sql.Identifier(to)))


@pytest.mark.parametrize(
    ("predefined", "which"),
    [
        ("pg_monitor", "app"),
        ("pg_read_all_stats", "app"),
        ("pg_read_all_settings", "app"),
        ("pg_stat_scan_tables", "app"),
        ("pg_checkpoint", "app"),
        ("pg_use_reserved_connections", "app"),
        ("pg_create_subscription", "app"),
        ("pg_monitor", "reader"),
        ("pg_read_all_stats", "reader"),
    ],
)
def test_n7_2_db_roles_refuses_a_monitoring_role(su, roles, predefined, which):
    role = roles.app if which == "app" else roles.reader
    _member(su, predefined, role)
    try:
        with pytest.raises(OperatorRefused, match="predefined role") as refused:
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
        assert predefined in str(refused.value), refused.value
        assert "monitoring connects as a role of its own" in str(refused.value)
    finally:
        _revoke(su, predefined, role)


def test_n7_2_pg_read_all_stats_reached_through_pg_monitor_is_named(su, roles):
    _member(su, "pg_monitor", roles.app)
    try:
        with pytest.raises(OperatorRefused, match="pg_read_all_stats") as refused:
            grant_database_roles(su, app_role=roles.app, reader_role=roles.reader)
        assert "pg_monitor" in str(refused.value)
    finally:
        _revoke(su, "pg_monitor", roles.app)


def test_n7_2_every_predefined_role_on_this_server_is_refused(su):
    """A server version that adds a predefined role fails here until it is judged and listed."""
    present = {
        str(name)
        for (name,) in su.execute(
            "SELECT rolname FROM pg_roles WHERE oid < 16384 AND rolname ~ '^pg_'"
        ).fetchall()
    }
    assert present, "no predefined roles found; this guard is comparing nothing"
    assert present - set(DANGEROUS_PREDEFINED_ROLES) == set()
