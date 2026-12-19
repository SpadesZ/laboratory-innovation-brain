"""No function the migrations leave searches the temporary schema first (SEC-007 review 13, F-1/F-2).

Static: reads the SQL files in APPLY_ORDER (`tests/migration_functions.py`), no database. When a
function's search_path does not name `pg_temp`, PostgreSQL searches the session's temporary schema
FIRST, so any role that may create a temporary table can put one in front of a catalog or a
`public` table the function reads. A SECURITY DEFINER function then reads or writes it with the
migrator's rights (F-1: an unaudited account change, a decision under a superseded policy, a
trigger run as a superuser); an owner-only trigger reading `pg_class` takes the services for the
owner (F-2). `003i` closes both; this guard keeps a later migration from reopening them. Since
`003j` (review of `003i`, N-1) every function names `pg_catalog, public, pg_temp`, not only those.

Checked against a migrated database by `tests/e2e/test_g0_search_path_pg_temp_postgres.py`
(`test_the_static_reader_sees_what_postgresql_built`).
"""

from __future__ import annotations

import pytest

from tests.migration_functions import (
    SAFE_SEARCH_PATH,
    Function,
    functions,
    searches_pg_temp_last,
    unqualified_catalogs,
)


@pytest.fixture(scope="module")
def model() -> dict[tuple[str, int], Function]:
    found = functions()
    assert len(found) > 200, f"only {len(found)} functions read; the reader is reading nothing"
    return found


def test_the_reader_sees_the_definer_functions(model):
    """A guard that finds no SECURITY DEFINER function is checking nothing."""
    definers = sorted(f.name for f in model.values() if f.definer)
    for expected in (
        "account_change_audit_record_row",
        "account_change_audit_record_truncate",
        "belief_transition_record",
        "belief_admission_record",
        "llm_spend_reserve",
    ):
        assert expected in definers, definers


def test_every_security_definer_function_searches_pg_temp_last(model):
    bad = sorted(
        f"{f.name} ({f.defined_in}): {f.search_path}"
        for f in model.values()
        if f.definer and not searches_pg_temp_last(f.search_path)
    )
    assert not bad, (
        "SECURITY DEFINER functions whose search_path does not end in pg_temp -- a temporary "
        "table could stand in for what they read or write, with the migrator's rights: "
        + "; ".join(bad)
    )


def test_every_function_that_names_a_search_path_searches_pg_temp_last(model):
    """The owner-only triggers are not SECURITY DEFINER, but they run in the writer's session: a
    search_path without `pg_temp` searches the writer's own temporary tables first."""
    bad = sorted(
        f"{f.name} ({f.defined_in}): {f.search_path}"
        for f in model.values()
        if f.search_path is not None and not searches_pg_temp_last(f.search_path)
    )
    assert not bad, "functions whose search_path does not end in pg_temp: " + "; ".join(bad)


def test_every_function_names_a_search_path_that_ends_in_pg_temp(model):
    """Review of `003i`, N-1: a function that names no search_path runs under the caller's, and a
    caller's path that does not name `pg_temp` searches the caller's temporary tables FIRST -- a
    temporary `accounts` fooled `admin_access_is_by_an_admin`. `003j` gives every function one; a
    later migration that creates a function without it (or replaces one, which drops its SET
    clauses) fails here."""
    bad = sorted(
        f"{f.name} ({f.defined_in}): {f.search_path or 'no search_path'}"
        for f in model.values()
        if not searches_pg_temp_last(f.search_path)
    )
    assert not bad, (
        "functions that do not name search_path = pg_catalog, public, pg_temp (a temporary table "
        "or type could stand in for what they read): " + "; ".join(bad)
    )


def test_every_function_names_exactly_the_safe_search_path(model):
    """One path for all: `pg_catalog` first and `public` next, so nothing of the caller's -- and no
    temporary object -- is found before a catalog or a table."""
    bad = sorted(
        f"{f.name} ({f.defined_in}): {f.search_path}"
        for f in model.values()
        if f.search_path != SAFE_SEARCH_PATH
    )
    assert not bad, "functions whose search_path is not pg_catalog, public, pg_temp: " + "; ".join(
        bad
    )


def test_no_function_reads_a_system_catalog_unqualified(model):
    bad = sorted(
        f"{f.name} ({f.defined_in}): {', '.join(unqualified_catalogs(f.body))}"
        for f in model.values()
        if unqualified_catalogs(f.body)
    )
    assert not bad, (
        "functions that name a system catalog without pg_catalog. (a temporary table of that "
        "name could stand in for it): " + "; ".join(bad)
    )


@pytest.mark.parametrize(
    ("body", "found"),
    [
        ("SELECT relowner FROM pg_class WHERE oid = TG_RELID", ["pg_class"]),
        ("v_role pg_roles%ROWTYPE; SELECT 1 FROM pg_auth_members", ["pg_auth_members", "pg_roles"]),
        ("SELECT relowner FROM pg_catalog.pg_class", []),
        ("SELECT pg_has_role(current_user, v_owner, 'MEMBER'), pg_trigger_depth()", []),
        ("PERFORM 1 FROM pg_temp.x; SELECT 'pg_class'", []),
    ],
)
def test_the_catalog_check_finds_what_it_should(body, found):
    """The check's own negative and positive cases, so a regex that matches nothing fails here."""
    assert unqualified_catalogs(body) == found


@pytest.mark.parametrize(
    ("path", "ok"),
    [
        (("pg_catalog", "public", "pg_temp"), True),
        (("public", "pg_temp"), True),
        (("pg_catalog", "public"), False),
        (("pg_temp", "public", "pg_temp"), False),
        (None, False),
    ],
)
def test_the_search_path_check_finds_what_it_should(path, ok):
    assert searches_pg_temp_last(path) is ok
