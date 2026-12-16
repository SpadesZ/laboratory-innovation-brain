"""App role privileges on the verifier tables with db-roles from 2a536e9^ vs afd5bab (port 57311 only).

Usage: LAB_BRAIN_DATABASE_URL=postgresql://...:57311/... python -I pre2a536e9_app_probe.py <tree of 2a536e9^> <tree of afd5bab>
The first tree is `git archive 2a536e9^ src deployment` unpacked into an empty directory."""
import importlib.util, os, secrets, sys
from pathlib import Path
import psycopg
url = os.environ["LAB_BRAIN_DATABASE_URL"]; assert ":57311/" in url
def load(root):
    for m in [k for k in sys.modules if k.startswith("lab_brain")]: del sys.modules[m]
    sys.path.insert(0, str(Path(root) / "src"))
    from lab_brain.interfaces.deployment import grant_database_roles
    sys.path.pop(0); return grant_database_roles
spec = importlib.util.spec_from_file_location("sr", Path(sys.argv[2]) / "deployment/docker/service_roles.py")
sr = importlib.util.module_from_spec(spec); spec.loader.exec_module(sr)
T = ("signature_verdicts", "signature_verifiers", "signature_verifier_retirements")
sfx = secrets.token_hex(3); app, reader = f"l0b_app_{sfx}", f"l0b_reader_{sfx}"
with psycopg.connect(url, autocommit=True) as c:
    list(sr.ensure_roles(c, secrets.token_hex(24), app_role=app, reader_role=reader))
    try:
        for label, root in (("2a536e9^ (" + sys.argv[1] + ")", sys.argv[1]), ("afd5bab (" + sys.argv[2] + ")", sys.argv[2])):
            g = load(root); list(g(c, app_role=app, reader_role=reader))
            row = {t: "".join(p[0] for p in ("SELECT","INSERT","UPDATE","DELETE","TRUNCATE") if c.execute("SELECT has_table_privilege(%s,%s,%s)", (app, t, p)).fetchone()[0]) for t in T}
            print(f"db-roles from {label}: app on verifier tables {row}")
    finally:
        for r in (reader, app): c.execute(f'DROP OWNED BY "{r}"'); c.execute(f'DROP ROLE IF EXISTS "{r}"')
        print("cleanup: done")
