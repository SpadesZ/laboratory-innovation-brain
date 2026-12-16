"""L0 privilege probe for commit 2a536e9 (db-roles --verifier-role). THROWAWAY DATABASE ONLY.

Usage: LAB_BRAIN_DATABASE_URL=postgresql://...throwaway... python privilege_probe_2a536e9.py <repo>
The database must already carry the G0 migrations (scripts/migrate.py). The probe creates three
roles with a random suffix, runs grant_database_roles() as the schema owner, prints what each role
can do, then drops what it created. It never touches a deployment and never approves anything.
"""

import importlib.util
import os
import secrets
import sys
from pathlib import Path

import psycopg

repo = Path(sys.argv[1]).resolve()
url = os.environ["LAB_BRAIN_DATABASE_URL"]
assert any(p in url for p in (":5434/", "localhost:5434")), "refusing: not the throwaway probe database"
sys.path.insert(0, str(repo / "src"))
from lab_brain.interfaces.deployment import grant_database_roles  # noqa: E402

spec = importlib.util.spec_from_file_location("service_roles", repo / "deployment/docker/service_roles.py")
service_roles = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service_roles)

sfx = secrets.token_hex(3)
app, reader, ver = f"l0p_app_{sfx}", f"l0p_reader_{sfx}", f"l0p_ver_{sfx}"
VT = ("signature_verdicts", "signature_verifiers", "signature_verifier_retirements")
ACC = ("accounts", "account_sessions", "account_tokens")


def priv(c, role, table, p):
    return c.execute("SELECT has_table_privilege(%s, %s, %s)", (role, table, p)).fetchone()[0]


def anycol(c, role, table):
    return c.execute("SELECT has_any_column_privilege(%s, %s, 'SELECT')", (role, table)).fetchone()[0]


def report(c, label):
    print(f"--- {label}")
    for t in VT:
        print(f"  {app} writes {t}: {priv(c, app, t, 'INSERT, UPDATE, DELETE, TRUNCATE')}")
    exists = c.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (ver,)).fetchone()
    if exists:
        tables = [r[0] for r in c.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1").fetchall()]
        sel = [t for t in tables if priv(c, ver, t, "SELECT")]
        wr = [t for t in tables if priv(c, ver, t, "INSERT, UPDATE, DELETE, TRUNCATE")]
        print(f"  {ver}: SELECT on {len(sel)}/{len(tables)} public tables; any write on {wr}")
        for t in ACC:
            print(f"  {ver} SELECT {t}: table={priv(c, ver, t, 'SELECT')} any_column={anycol(c, ver, t)}")
        for t in ACC:
            print(f"  {reader} SELECT {t}: table={priv(c, reader, t, 'SELECT')} any_column={anycol(c, reader, t)}")
    acl = c.execute("SELECT pg_get_userbyid(defaclrole), defaclobjtype, defaclacl::text FROM pg_default_acl "
                    "WHERE defaclacl::text LIKE %s", (f"%{sfx}%",)).fetchall()
    print(f"  pg_default_acl entries naming the probe roles: {acl}")


with psycopg.connect(url, autocommit=True) as c:
    pw = secrets.token_hex(24)
    for line in service_roles.ensure_roles(c, pw, app_role=app, reader_role=reader):
        print(line)
    print(service_roles.ensure_verifier_role(c, secrets.token_hex(24), role=ver))
    try:
        c.execute(f'GRANT INSERT, UPDATE, DELETE, TRUNCATE ON {", ".join(VT)} TO "{app}"')
        report(c, "0. before db-roles, app role given writes on the verifier tables")
        for line in grant_database_roles(c, app_role=app, reader_role=reader):
            print("  db-roles:", line)
        report(c, "1. after db-roles WITHOUT --verifier-role (automatic REVOKE, no flag)")
        for line in grant_database_roles(c, app_role=app, reader_role=reader, verifier_role=ver):
            print("  db-roles:", line)
        report(c, "2. after db-roles --verifier-role")
        c.execute("CREATE TABLE l0_probe_future_secret (id int primary key, secret text)")
        print("--- 3. owner creates a NEW table after db-roles (simulates a future migration)")
        for r in (ver, reader, app):
            print(f"  {r} SELECT l0_probe_future_secret: {priv(c, r, 'l0_probe_future_secret', 'SELECT')}")
        for line in grant_database_roles(c, app_role=app, reader_role=reader):
            pass
        report(c, "4. db-roles re-run WITHOUT --verifier-role (e.g. verifier no longer wanted)")
        print(f"  {ver} SELECT l0_probe_future_secret: {priv(c, ver, 'l0_probe_future_secret', 'SELECT')}")
        print(f"  {ver} INSERT signature_verdicts: {priv(c, ver, 'signature_verdicts', 'INSERT')}")
        from psycopg.conninfo import conninfo_to_dict, make_conninfo
        print("--- 5. log in as the verifier role and read accounts")
        vpw = secrets.token_hex(24)
        c.execute(f"ALTER ROLE \"{ver}\" PASSWORD '{vpw}'")
        dsn = make_conninfo(**{**conninfo_to_dict(url), "user": ver, "password": vpw})
        with psycopg.connect(dsn, autocommit=True) as v:
            for t in ("accounts", "l0_probe_future_secret", "signature_verdicts"):
                try:
                    v.execute(f"SELECT count(*) FROM {t}").fetchone()
                    print(f"  SELECT {t}: allowed")
                except psycopg.Error as e:
                    print(f"  SELECT {t}: refused ({type(e).__name__})")
    finally:
        c.execute("DROP TABLE IF EXISTS l0_probe_future_secret")
        for r in (ver, reader, app):
            c.execute(f'DROP OWNED BY "{r}"')
            c.execute(f'DROP ROLE IF EXISTS "{r}"')
        print("--- cleanup: probe roles and table dropped")
