"""L0 F-05: what 2a536e9's verifier role gets, compared with G0's existing reader and app roles.

Usage: LAB_BRAIN_DATABASE_URL=postgresql://...:57311/... python baseline_probe_2a536e9.py <repo at afd5bab>

Only a throwaway database on port 57311 is accepted. The script creates three roles with a random
suffix (app, reader, verifier) through the repository's own `service_roles.py` and
`grant_database_roles`, prints their privileges, and drops them (and a probe table) at the end.
It never touches lab_brain_app / lab_brain_reader / lab_brain_verifier.
"""

from __future__ import annotations

import importlib.util
import os
import secrets
import sys
from pathlib import Path

import psycopg

repo = Path(sys.argv[1]).resolve()
url = os.environ["LAB_BRAIN_DATABASE_URL"]
assert ":57311/" in url, "throwaway database on port 57311 only"
sys.path.insert(0, str(repo / "src"))
from lab_brain.interfaces.deployment import grant_database_roles  # noqa: E402

spec = importlib.util.spec_from_file_location("service_roles", repo / "deployment/docker/service_roles.py")
assert spec and spec.loader
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)

sfx = secrets.token_hex(3)
app, reader, ver = f"l0b_app_{sfx}", f"l0b_reader_{sfx}", f"l0b_ver_{sfx}"
future = f"l0b_future_{sfx}"
PRIVS = ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE")


def tpriv(c: psycopg.Connection, role: str, table: str) -> frozenset[str]:
    return frozenset(
        p for p in PRIVS if c.execute("SELECT has_table_privilege(%s,%s,%s)", (role, f"public.{table}", p)).fetchone()[0]
    )


def matrix(c: psycopg.Connection, role: str, tables: list[str]) -> dict[str, frozenset[str]]:
    return {t: tpriv(c, role, t) for t in tables}


def funcs(c: psycopg.Connection, role: str, secdef_only: bool) -> set[str]:
    q = """SELECT p.oid::regprocedure::text FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
           WHERE n.nspname='public' AND has_function_privilege(%s, p.oid, 'EXECUTE')"""
    if secdef_only:
        q += " AND p.prosecdef"
    return {r[0] for r in c.execute(q, (role,))}


def seqs(c: psycopg.Connection, role: str) -> set[str]:
    rows = c.execute("SELECT sequencename FROM pg_sequences WHERE schemaname='public'").fetchall()
    return {r[0] for r in rows if c.execute("SELECT has_sequence_privilege(%s,%s,'USAGE')", (role, f"public.{r[0]}")).fetchone()[0]}


def cols(c: psycopg.Connection, role: str, table: str) -> list[str]:
    rows = c.execute(
        "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position",
        (table,),
    ).fetchall()
    return [r[0] for r in rows if c.execute("SELECT has_column_privilege(%s,%s,%s,'SELECT')", (role, f"public.{table}", r[0])).fetchone()[0]]


def fmt(s: frozenset[str]) -> str:
    return "".join(p[0] for p in PRIVS if p in s) or "-"


with psycopg.connect(url, autocommit=True) as c:
    print("server:", c.execute("SHOW server_version").fetchone()[0])
    list(sr.ensure_roles(c, secrets.token_hex(24), app_role=app, reader_role=reader))
    sr.ensure_verifier_role(c, secrets.token_hex(24), role=ver)
    try:
        login = dict(c.execute("SELECT rolname, rolcanlogin FROM pg_roles WHERE rolname = ANY(%s)", ([app, reader, ver],)).fetchall())
        print(f"login: app={login[app]} reader={login[reader]} verifier={login[ver]}")
        tables = [r[0] for r in c.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1")]
        print(f"tables in public: {len(tables)}")

        # 1. Baseline: db-roles as bootstrap.sh runs it (no --verifier-role).
        list(grant_database_roles(c, app_role=app, reader_role=reader))
        base_r = matrix(c, reader, tables)
        base_a = matrix(c, app, tables)
        ver_before = matrix(c, ver, tables)
        print("\n== 1. baseline: db-roles without --verifier-role")
        print(f"reader SELECT {sum('SELECT' in v for v in base_r.values())}/{len(tables)}; writes on any table: {sorted(t for t, v in base_r.items() if v - {'SELECT'})}")
        print(f"reader cannot SELECT: {sorted(t for t, v in base_r.items() if 'SELECT' not in v)}")
        print(f"reader column SELECT on accounts: {cols(c, reader, 'accounts')}")
        print(f"app SELECT {sum('SELECT' in v for v in base_a.values())}/{len(tables)}; app INSERT {sum('INSERT' in v for v in base_a.values())}/{len(tables)}")
        print(f"verifier role before --verifier-role: SELECT {sum('SELECT' in v for v in ver_before.values())}/{len(tables)}")
        dacl = c.execute(
            "SELECT defaclobjtype, defaclacl::text FROM pg_default_acl d JOIN pg_namespace n ON n.oid=d.defaclnamespace WHERE n.nspname='public'"
        ).fetchall()
        print("default ACL entries in public naming these roles:")
        for objtype, acl in dacl:
            mine = [e for e in acl.strip("{}").split(",") if sfx in e]
            if mine:
                print(f"  {objtype}: {mine}")

        # 2. With --verifier-role.
        list(grant_database_roles(c, app_role=app, reader_role=reader, verifier_role=ver))
        v = matrix(c, ver, tables)
        r2 = matrix(c, reader, tables)
        a2 = matrix(c, app, tables)
        print("\n== 2. db-roles with --verifier-role")
        print(f"verifier SELECT {sum('SELECT' in x for x in v.values())}/{len(tables)}; not readable: {sorted(t for t, x in v.items() if 'SELECT' not in x)}")
        print(f"verifier writes: {sorted((t, fmt(x)) for t, x in v.items() if x - {'SELECT'})}")
        print(f"verifier reads, reader does not: {sorted(t for t in tables if 'SELECT' in v[t] and 'SELECT' not in base_r[t])}")
        print(f"reader reads, verifier does not: {sorted(t for t in tables if 'SELECT' in base_r[t] and 'SELECT' not in v[t])}")
        print(f"verifier column SELECT on accounts: {cols(c, ver, 'accounts')} (reader: {cols(c, reader, 'accounts')})")
        print(f"reader changed by --verifier-role: {sorted(t for t in tables if r2[t] != base_r[t])}")
        changed_app = sorted((t, fmt(base_a[t]), fmt(a2[t])) for t in tables if a2[t] != base_a[t])
        print(f"app changed by --verifier-role (table, before, after): {changed_app}")
        sv, sr_, sa = seqs(c, ver), seqs(c, reader), seqs(c, app)
        print(f"sequence USAGE: verifier {len(sv)}, reader {len(sr_)}, app {len(sa)}")
        fv, fr, fa = funcs(c, ver, False), funcs(c, reader, False), funcs(c, app, False)
        print(f"functions EXECUTE (all, incl. PUBLIC): verifier {len(fv)}, reader {len(fr)}, app {len(fa)}; verifier-only vs reader: {sorted(fv - fr)}")
        dv, dr = funcs(c, ver, True), funcs(c, reader, True)
        print(f"SECURITY DEFINER EXECUTE: verifier {sorted(dv)}; reader {sorted(dr)}")

        # 3. Future table.
        c.execute(f'CREATE TABLE public."{future}" (x int)')
        print("\n== 3. a table the schema owner creates afterwards")
        print(f"future table SELECT: reader {'SELECT' in tpriv(c, reader, future)}, verifier {'SELECT' in tpriv(c, ver, future)}; app {fmt(tpriv(c, app, future))}")

        # 4. Re-run without --verifier-role (bootstrap.sh does this on every init).
        list(grant_database_roles(c, app_role=app, reader_role=reader))
        v4 = matrix(c, ver, tables)
        print("\n== 4. db-roles again without --verifier-role")
        print(f"verifier SELECT {sum('SELECT' in x for x in v4.values())}/{len(tables)}; INSERT on signature_verdicts: {'INSERT' in v4.get('signature_verdicts', frozenset())}")
    finally:
        c.execute(f'DROP TABLE IF EXISTS public."{future}"')
        for role in (ver, reader, app):
            c.execute(f'DROP OWNED BY "{role}"')
            c.execute(f'DROP ROLE IF EXISTS "{role}"')
        left = c.execute("SELECT count(*) FROM pg_roles WHERE rolname LIKE %s", (f"%{sfx}%",)).fetchone()[0]
        print(f"\ncleanup: roles with suffix left = {left}")
