"""G0 safety: `migrate.py` takes PUBLIC's TEMP before anything can refuse the run, says "revoked"
only for what it removed, and prints no password (SEC-007 review of `ab3881f`, 2026-12-19).

R-1  The self-check that revokes PUBLIC's TEMP ran at the END of a run. A drift, a failing
     migration or a refused rename carry ended the run first, so a copied or restored database kept
     PUBLIC's TEMP -- and `bootstrap.sh` (`set -eu`) stops at a refused `migrate.py`, so
     `db-roles` never ran either. Now, once the ledger records `003j`, the run revokes it before
     those steps.
R-5  PUBLIC's TEMP granted by another role: the run printed "revoked ..." and then refused, though
     nothing had been revoked. Now "revoked" names only the grants the REVOKE removed.
DSN  The "database :" line printed everything after the last '@', so a keyword DSN
     (``password=...``) or a URI with ``?password=`` printed the password (since `2cecc897`). Now
     it prints ``host:port/dbname`` read from the open connection, for every form.

Reverse control: the same file at `2bd7d15` fails (docs/implementation/L1/
08-migrate-temp-first-dsn-redaction.zh-TW.md). Every database and role here is a throwaway one this
file creates and drops.

Engineering evidence only; a privilege change under S35-SEC-007, not authorised by this file.
"""

from __future__ import annotations

import os
import secrets
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from urllib.parse import quote

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

from tests.e2e import test_g0_migrate_selfcheck_postgres as _sc
from tests.e2e.test_g0_migrate_selfcheck_postgres import (
    MIGRATE,
    _assert_plain_login_cannot_create_a_temporary_table,
    _client,
    _in,
    _ledger,
    _migrate,
    _public_temp,
    _runner,
    _url,
)
from tests.postgres_fixtures import database_url

pytestmark = pytest.mark.postgres

# The review's databases: a migrated one, its template copies, the maintenance connection.
admin = _sc.admin
migrated = _sc.migrated
copied = _sc.copied

FIRST = "001_actors_projects.sql"


def _drop_database(admin: Any, name: str) -> None:
    admin.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name)))


def _drift(database: str) -> None:
    """Make the ledger disagree with an applied file: the drift check refuses the run."""
    _in(
        database,
        f"UPDATE schema_migrations SET checksum = repeat('0', 64) WHERE filename = '{FIRST}'",
    )


def _revoked_line(database: str) -> str:
    return f"revoked  TEMPORARY ON DATABASE {database} FROM PUBLIC"


@contextmanager
def _restored(admin: Any, migrated: str, tmp_path: Path) -> Iterator[str]:
    """`pg_dump -Fc` of the migrated database, `pg_restore`d into a new one."""
    (major,) = admin.execute("SELECT current_setting('server_version_num')::int / 10000").fetchone()
    dump, restore = _client("pg_dump", int(major)), _client("pg_restore", int(major))
    if dump is None or restore is None:
        pytest.skip(f"no pg_dump/pg_restore at least as new as the server (PostgreSQL {major})")
    target = f"lbt_tf_restored_{secrets.token_hex(4)}"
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
        yield target
    finally:
        _drop_database(admin, target)


# -- R-1: TEMP is taken before drift, a failing migration or a refused rename --------------------


def test_r1_drift_on_a_pg_restored_database_still_revokes_publics_temp(admin, migrated, tmp_path):
    """The review's F1, on the restore it measured: drift refuses the run, TEMP is gone anyway."""
    with _restored(admin, migrated, tmp_path) as target:
        _drift(target)
        done = _migrate(target)
        assert done.returncode == 1, done.stdout + done.stderr
        assert "FAIL  applied migrations have been modified on disk" in done.stdout, done.stdout
        assert FIRST in done.stdout, done.stdout
        assert _revoked_line(target) in done.stdout, done.stdout
        assert _public_temp(target) is False
        _assert_plain_login_cannot_create_a_temporary_table(admin, target)


def test_r1_drift_on_a_template_copy_still_revokes_publics_temp(admin, copied):
    _drift(copied)
    done = _migrate(copied)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "FAIL  applied migrations have been modified on disk" in done.stdout, done.stdout
    assert _revoked_line(copied) in done.stdout, done.stdout
    assert _public_temp(copied) is False
    _assert_plain_login_cannot_create_a_temporary_table(admin, copied)
    # The refusal stands on every later run; there is nothing left to revoke.
    again = _migrate(copied)
    assert again.returncode == 1, again.stdout + again.stderr
    assert "revoked" not in again.stdout, again.stdout


def test_r1_a_failing_later_migration_on_a_copy_still_revokes_publics_temp(
    copied, tmp_path, capsys, monkeypatch
):
    """The review's F2: a migration after `003j` fails; it is not recorded, and TEMP is gone."""
    later = "900c_lbt_fails.sql"
    module = _runner(tmp_path, {later: "SELECT 1 / 0;\n"})
    monkeypatch.setattr(sys, "argv", [str(MIGRATE), "--database-url", _url(copied)])
    assert module.main() == 1
    out = capsys.readouterr().out
    assert f"FAIL  {later}:" in out, out
    assert "division by zero" in out, out
    assert _revoked_line(copied) in out, out
    assert not _ledger(copied, later), "the failed migration was recorded as applied"
    assert _public_temp(copied) is False


def test_r1_a_refused_rename_carry_on_a_copy_still_revokes_publics_temp(copied):
    """Both names of a renamed migration in the ledger: the carry refuses (cleanly, exit 1)."""
    _in(
        copied,
        "INSERT INTO schema_migrations (filename, checksum, apply_index)"
        " VALUES ('005_artifact_occurrences.sql', repeat('0', 64), 0)",
    )
    done = _migrate(copied)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "FAIL  ledger holds both '005_artifact_occurrences.sql'" in done.stdout, done.stdout
    assert "Traceback" not in done.stderr, done.stderr
    assert _revoked_line(copied) in done.stdout, done.stdout
    assert _public_temp(copied) is False


def test_r1_status_with_drift_changes_nothing(copied):
    _drift(copied)
    done = _migrate(copied, "--status")
    assert done.returncode == 1, done.stdout + done.stderr
    assert "revoked" not in done.stdout, done.stdout
    assert _public_temp(copied) is True, "--status revoked PUBLIC's TEMP"


def test_r1_a_ledger_without_003j_is_left_to_003j(admin):
    """Before `003j` is recorded the early revoke does not run: `003j` itself revokes TEMP."""
    name = f"lbt_tf_pre003j_{secrets.token_hex(4)}"
    admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    try:
        _in(
            name,
            "CREATE TABLE schema_migrations (filename TEXT PRIMARY KEY, checksum TEXT NOT NULL,"
            " applied_at TIMESTAMPTZ NOT NULL DEFAULT now(), apply_index INTEGER NOT NULL)",
            f"INSERT INTO schema_migrations VALUES ('{FIRST}', repeat('0', 64), now(), 0)",
        )
        done = _migrate(name)
        assert done.returncode == 1, done.stdout + done.stderr
        assert "FAIL  applied migrations have been modified on disk" in done.stdout, done.stdout
        assert "revoked" not in done.stdout, done.stdout
        assert _public_temp(name) is True
    finally:
        _drop_database(admin, name)


# -- R-5: "revoked" names only what the REVOKE removed -------------------------------------------


@contextmanager
def _grantor_gives_public_temp(admin: Any, database: str, *, keep_owners: bool) -> Iterator[str]:
    """Another role (with a grant option) grants PUBLIC TEMP; the owner's own grant is kept or not.

    Drops ``database`` before the role, which holds privileges on it."""
    grantor = f"lbt_tf_grantor_{secrets.token_hex(4)}"
    admin.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(grantor)))
    try:
        statements = [f"GRANT TEMPORARY ON DATABASE {database} TO {grantor} WITH GRANT OPTION"]
        if not keep_owners:
            statements.insert(0, f"REVOKE TEMPORARY ON DATABASE {database} FROM PUBLIC")
        _in(database, *statements)
        with psycopg.connect(_url(database), autocommit=True) as c:
            c.execute(f"SET ROLE {grantor}")  # type: ignore[arg-type]
            c.execute(f"GRANT TEMPORARY ON DATABASE {database} TO PUBLIC")  # type: ignore[arg-type]
        yield grantor
    finally:
        _drop_database(admin, database)
        admin.execute(sql.SQL("DROP ROLE IF EXISTS {}").format(sql.Identifier(grantor)))


def test_r5_a_grant_by_another_role_is_not_reported_as_revoked(admin, copied):
    with _grantor_gives_public_temp(admin, copied, keep_owners=False) as grantor:
        done = _migrate(copied)
        assert done.returncode == 1, done.stdout + done.stderr
        assert "revoked" not in done.stdout, "said revoked, though nothing was revoked"
        assert "FAIL  self-check: PUBLIC may still create temporary tables" in done.stdout
        assert "did not remove that grant" in done.stdout, done.stdout
        assert grantor in done.stdout, done.stdout
        assert done.stdout.count("PUBLIC may still create temporary tables") == 1, done.stdout
        assert _public_temp(copied) is True


def test_r5_the_owners_grant_is_revoked_and_named_and_the_other_one_refuses(admin, copied):
    (owner,) = admin.execute(
        "SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = %s", (copied,)
    ).fetchone()
    with _grantor_gives_public_temp(admin, copied, keep_owners=True) as grantor:
        done = _migrate(copied)
        assert done.returncode == 1, done.stdout + done.stderr
        revoked = [line for line in done.stdout.splitlines() if "revoked  TEMPORARY" in line]
        assert len(revoked) == 1, done.stdout
        assert f"(granted by {owner};" in revoked[0], revoked[0]
        assert grantor not in revoked[0], revoked[0]
        assert "FAIL  self-check: PUBLIC may still create temporary tables" in done.stdout
        assert grantor in done.stdout, done.stdout


def test_r5_a_grant_by_another_role_with_drift_reports_both(admin, copied):
    with _grantor_gives_public_temp(admin, copied, keep_owners=False) as grantor:
        _drift(copied)
        done = _migrate(copied)
        assert done.returncode == 1, done.stdout + done.stderr
        assert "FAIL  applied migrations have been modified on disk" in done.stdout, done.stdout
        assert "FAIL  self-check: PUBLIC may still create temporary tables" in done.stdout
        assert grantor in done.stdout, done.stdout
        assert "revoked" not in done.stdout, done.stdout


# -- The "database :" line names no password, whatever form carried it ---------------------------


@pytest.fixture
def login(admin: Any) -> Iterator[tuple[str, str]]:
    """A throwaway login with a password of its own, a member of the test's own role (so it reads
    what the migrations created)."""
    owner = str(conninfo_to_dict(database_url()).get("user", ""))
    name = f"lbt_tf_dsn_{secrets.token_hex(4)}"
    password = f"pw{secrets.token_hex(16)}"
    admin.execute(
        sql.SQL("CREATE ROLE {} LOGIN PASSWORD {} IN ROLE {}").format(
            sql.Identifier(name), sql.Literal(password), sql.Identifier(owner)
        )
    )
    try:
        yield name, password
    finally:
        admin.execute(sql.SQL("DROP ROLE IF EXISTS {}").format(sql.Identifier(name)))


def _dsn_forms(
    database: str, user: str, password: str
) -> dict[str, tuple[str | None, dict[str, str]]]:
    p = conninfo_to_dict(database_url())
    host, port = str(p.get("host", "localhost")), str(p.get("port", "5432"))
    u, pw, db = quote(user, safe=""), quote(password, safe=""), quote(database, safe="")
    keywords = f"host={host} port={port} dbname={database} user={user}"
    return {
        "uri-userinfo": (f"postgresql://{u}:{pw}@{host}:{port}/{db}", {}),
        "uri-query-password": (f"postgresql://{u}@{host}:{port}/{db}?password={pw}", {}),
        "uri-query-password-and-sslmode": (
            f"postgresql://{host}:{port}/{db}?user={u}&password={pw}&sslmode=disable",
            {},
        ),
        "keyword-dsn": (f"{keywords} password={password}", {}),
        "keyword-dsn-quoted": (f"{keywords} password='{password}'", {}),
        "keyword-dsn-PGPASSWORD": (keywords, {"PGPASSWORD": password}),
        "uri-PGPASSWORD": (f"postgresql://{u}@{host}:{port}/{db}", {"PGPASSWORD": password}),
        "env-LAB_BRAIN_DATABASE_URL-keyword-dsn": (
            None,
            {"LAB_BRAIN_DATABASE_URL": f"{keywords} password={password}"},
        ),
    }


FORMS = list(_dsn_forms("db", "user", "password"))


@pytest.mark.parametrize("form", FORMS)
def test_dsn_the_database_line_prints_no_password(copied, login, form):
    user, password = login
    dsn, extra_env = _dsn_forms(copied, user, password)[form]
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"PGPASSWORD", "PGPASSFILE", "LAB_BRAIN_DATABASE_URL"}
    }
    env.update(extra_env)
    argv = [sys.executable, str(MIGRATE), "--status"]
    if dsn is not None:
        argv += ["--database-url", dsn]
    done = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=600, check=False)
    output = done.stdout + done.stderr
    assert done.returncode == 0, output
    assert password not in output, "the password was printed"
    lines = [line for line in done.stdout.splitlines() if line.startswith("database :")]
    assert len(lines) == 1, done.stdout
    p = conninfo_to_dict(database_url())
    host, port = str(p.get("host", "localhost")), str(p.get("port", "5432"))
    assert lines[0] == f"database : {host}:{port}/{copied}", lines[0]
    assert user not in lines[0], lines[0]
