"""The automated signature verifier for the database tests (G0 round 7, `003h`).

Since `003h` every reader counts a signed record -- a relayed measurement signature, a verification
authorization, a reviewer's answer -- only on the VERIFIED verdict of the verifier the Owner
enrolled once. In a deployment that verifier is its own process (`lab-brain verifier serve`),
notified by the database; a test that writes a signed record and then reads what counts calls the
verifier at that point instead, exactly as that process would (its own database role, its own
key, the same `run_once`):

    verify_all(db, trust)                    # the shared test verifier judges what is pending
    with enrolled_verifier(db) as v: ...     # a throwaway verifier role, key and enrolment

The role is made as the deployment's verifier role would be: not a superuser, not the schema
owner's, reading every table and writing nothing but `signature_verdicts`.
"""

from __future__ import annotations

import atexit
import secrets
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from lab_brain.security.reviewer_identity import ReviewerTrust, SigningKey
from lab_brain.security.signature_verifier import KINDS, enrol, run_once, verifier_id
from tests.postgres_fixtures import database_url

OWNER_ACTOR = "act:verifier-enrolling-owner"


@dataclass
class Verifier:
    role: str
    password: str
    key: SigningKey
    connection: Any

    @property
    def verifier_id(self) -> str:
        return verifier_id(self.key.public_key)


def _dsn(role: str, password: str) -> str:
    return make_conninfo(**{**conninfo_to_dict(database_url()), "user": role, "password": password})


def make_role(su: Any, role: str, password: str) -> None:
    """A verifier role: login, no attribute that steps past a trigger, read-only but for verdicts."""
    if su.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,)).fetchone() is None:
        su.execute(
            sql.SQL(
                "CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION"
                " NOBYPASSRLS PASSWORD {}"
            ).format(sql.Identifier(role), sql.Literal(password))
        )
    ident = sql.Identifier(role)
    su.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(ident))
    su.execute(sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA public TO {}").format(ident))
    su.execute(sql.SQL("GRANT INSERT ON signature_verdicts TO {}").format(ident))


def enrol_as_owner(su: Any, key: SigningKey, role: str) -> None:
    su.execute(
        "INSERT INTO actors (actor_id, actor_type, display_name) VALUES (%s, 'HUMAN', %s)"
        " ON CONFLICT (actor_id) DO NOTHING",
        (OWNER_ACTOR, "the Owner, enrolling the verifier (test)"),
    )
    if (
        su.execute(
            "SELECT 1 FROM signature_verifiers WHERE verifier_id = %s",
            (verifier_id(key.public_key),),
        ).fetchone()
        is None
    ):
        enrol(
            su,
            public_key=key.public_key,
            db_role=role,
            reason="the automated verifier for this test database",
            actor_id=OWNER_ACTOR,
        )


def drop_role(su: Any, role: str) -> None:
    if su.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,)).fetchone():
        su.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(role)))
        su.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(role)))


@contextmanager
def enrolled_verifier(su: Any) -> Iterator[Verifier]:
    """A throwaway verifier: role, key, the Owner's enrolment, and the verifier's connection."""
    role, password = f"lbt_ver_{secrets.token_hex(4)}", secrets.token_hex(24)
    key = SigningKey.generate()
    make_role(su, role, password)
    try:
        enrol_as_owner(su, key, role)
        with psycopg.connect(_dsn(role, password), autocommit=True, connect_timeout=5) as c:
            yield Verifier(role, password, key, c)
    finally:
        drop_role(su, role)


_SHARED: dict[str, Verifier] = {}


def shared_verifier(su: Any) -> Verifier:
    """The one verifier this test process enrols in each database (its role made once)."""
    url = database_url()
    found = _SHARED.get(url)
    if found is None or found.connection.closed:
        role = f"lbt_ver_shared_{secrets.token_hex(4)}"
        password = secrets.token_hex(24)
        make_role(su, role, password)
        connection = psycopg.connect(_dsn(role, password), autocommit=True, connect_timeout=5)
        found = Verifier(role, password, SigningKey.generate(), connection)
        _SHARED[url] = found

        def _cleanup(v: Verifier = found) -> None:
            try:
                v.connection.close()
                with psycopg.connect(url, autocommit=True, connect_timeout=5) as c:
                    drop_role(c, v.role)
            except psycopg.Error:  # pragma: no cover - best effort at exit
                pass

        atexit.register(_cleanup)
    else:
        # A later migration's tables, or a table truncated with its enrolment.
        make_role(su, found.role, found.password)
    enrol_as_owner(su, found.key, found.role)
    return found


def verify_all(
    su: Any, trust: ReviewerTrust, kinds: Iterable[str] = KINDS
) -> list[tuple[str, str, str]]:
    """What the deployment's verifier process does on a notification: judge everything pending.
    `su` is the test's owner connection (it enrols the shared verifier if the table was cleared);
    the verdicts are written over the verifier's own connection."""
    verifier = shared_verifier(su)
    return run_once(verifier.connection, verifier.key, trust=trust, kinds=kinds)
