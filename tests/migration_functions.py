"""What the migrations leave each function as, read from the SQL files alone (no database).

Used by the static search_path guard (`tests/security/test_search_path_pg_temp_static.py`) and
checked against a migrated database by `tests/e2e/test_g0_search_path_pg_temp_postgres.py`, so
the reader cannot silently drift from what PostgreSQL actually builds.

The migrations are read in `scripts/migrate.py`'s APPLY_ORDER. Per function -- keyed by its name
and its number of arguments, since a name may be overloaded while a migration replaces it -- the
model follows:

    CREATE [OR REPLACE] FUNCTION name(...) ... $tag$ body $tag$ ...   definition
    ALTER FUNCTION name(...) RENAME TO other                          rename
    ALTER FUNCTION name(...) [SECURITY DEFINER|INVOKER] [SET search_path ...] [RESET ...]
    DROP FUNCTION [IF EXISTS] name(...)[, ...]                        removal

A function created any other way (inside a DO block, by dynamic SQL) is refused, rather than
guessed at: a statement this reader cannot follow is a statement it cannot check.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from dataclasses import dataclass, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

#: The only search_path a SECURITY DEFINER function may name (`003i`).
SAFE_SEARCH_PATH = ("pg_catalog", "public", "pg_temp")


class UnreadableMigration(AssertionError):
    """A statement that creates or changes a function in a way this reader does not follow."""


@dataclass(frozen=True)
class Function:
    name: str
    definer: bool
    search_path: tuple[str, ...] | None
    body: str
    defined_in: str


def apply_order() -> tuple[str, ...]:
    name = "lab_brain_migrate_for_function_model"
    module = sys.modules.get(name)
    if module is None:
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "migrate.py")
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return tuple(module.APPLY_ORDER)


def statements(sql: str) -> list[str]:
    """Split on top-level semicolons; comments, quoted strings and dollar quotes are kept whole."""
    out: list[str] = []
    start = i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j == -1 else j + 1
        elif sql.startswith("/*", i):
            j = sql.find("*/", i + 2)
            i = n if j == -1 else j + 2
        elif ch == "'":
            i += 1
            while i < n:
                if sql[i] == "'" and sql.startswith("''", i):
                    i += 2
                elif sql[i] == "'":
                    i += 1
                    break
                else:
                    i += 1
        elif ch == '"':
            j = sql.find('"', i + 1)
            i = n if j == -1 else j + 1
        elif ch == "$" and (m := re.match(r"\$([A-Za-z_][A-Za-z0-9_]*)?\$", sql[i:])):
            tag = m.group(0)
            j = sql.find(tag, i + len(tag))
            if j == -1:
                raise UnreadableMigration(f"unterminated dollar quote {tag}")
            i = j + len(tag)
        elif ch == ";":
            out.append(sql[start:i])
            i += 1
            start = i
        else:
            i += 1
    if sql[start:].strip():
        out.append(sql[start:])
    return out


def _strip_comments(statement: str) -> str:
    """The statement without its comments (string and dollar-quoted text is left as it is)."""
    out: list[str] = []
    i = 0
    n = len(statement)
    while i < n:
        if statement.startswith("--", i):
            j = statement.find("\n", i)
            i = n if j == -1 else j
        elif statement.startswith("/*", i):
            j = statement.find("*/", i + 2)
            i = n if j == -1 else j + 2
        elif statement[i] == "$" and (
            m := re.match(r"\$([A-Za-z_][A-Za-z0-9_]*)?\$", statement[i:])
        ):
            tag = m.group(0)
            j = statement.find(tag, i + len(tag))
            out.append(statement[i : j + len(tag)])
            i = j + len(tag)
        elif statement[i] == "'":
            j = i + 1
            while j < n:
                if statement.startswith("''", j):
                    j += 2
                elif statement[j] == "'":
                    j += 1
                    break
                else:
                    j += 1
            out.append(statement[i:j])
            i = j
        else:
            out.append(statement[i])
            i += 1
    return "".join(out).strip()


_NAME = r"(?:public\.)?\"?([a-z_][a-z0-9_]*)\"?"
_CREATE = re.compile(r"^CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+" + _NAME + r"\s*\(", re.I)
_ALTER = re.compile(r"^ALTER\s+FUNCTION\s+" + _NAME + r"\s*\(", re.I)
_DROP = re.compile(r"^DROP\s+FUNCTION\s+(?:IF\s+EXISTS\s+)?", re.I)
_SET_PATH = re.compile(
    r"\bSET\s+search_path\s*(?:=|TO)\s*([^;]*?)(?=\s+(?:AS|LANGUAGE|SECURITY|"
    r"STABLE|IMMUTABLE|VOLATILE|STRICT|CALLED|RETURNS|SET|PARALLEL|COST|"
    r"LEAKPROOF|NOT|ROWS|SUPPORT|EXTERNAL)\b|\s*$)",
    re.I | re.S,
)
_DOLLAR_BODY = re.compile(r"(\$[A-Za-z_]*\$)(.*?)\1", re.S)


def _arguments(statement: str, open_paren: int) -> tuple[int, int]:
    """The number of input arguments in the parentheses opening at `open_paren`, and where they
    close."""
    depth = 0
    parts = [""]
    i = open_paren
    while i < len(statement):
        ch = statement[i]
        if ch == "'":
            j = statement.find("'", i + 1)
            parts[-1] += statement[i : j + 1]
            i = j + 1
            continue
        if ch == "(":
            depth += 1
            if depth > 1:
                parts[-1] += ch
        elif ch == ")":
            depth -= 1
            if depth == 0:
                # OUT parameters are not part of the signature PostgreSQL identifies it by.
                return len(
                    [x for x in parts if x.strip() and not re.match(r"\s*OUT\s", x, re.I)]
                ), i
            parts[-1] += ch
        elif ch == "," and depth == 1:
            parts.append("")
        else:
            parts[-1] += ch
        i += 1
    raise UnreadableMigration(f"unbalanced parentheses: {statement[:120]!r}")


def _path(text: str) -> tuple[str, ...]:
    return tuple(p.strip().strip("'\"").lower() for p in text.split(","))


def _outside_body(statement: str) -> tuple[str, str | None]:
    """The statement with its dollar-quoted body removed, and the body."""
    m = _DOLLAR_BODY.search(statement)
    if m is None:
        return statement, None
    return statement[: m.start()] + " " + statement[m.end() :], m.group(2)


def functions() -> dict[tuple[str, int], Function]:
    """Every function the migrations leave, as they leave it, by (name, number of arguments)."""
    model: dict[tuple[str, int], Function] = {}
    for filename in apply_order():
        sql = (ROOT / "migrations" / filename).read_text(encoding="utf-8")
        for raw in statements(sql):
            statement = _strip_comments(raw)
            if not statement:
                continue
            if m := _CREATE.match(statement):
                name = m.group(1).lower()
                key = (name, _arguments(statement, m.end() - 1)[0])
                head, body = _outside_body(statement)
                if body is None:
                    raise UnreadableMigration(f"{filename}: {name} has no dollar-quoted body")
                path = _SET_PATH.search(head)
                model[key] = Function(
                    name=name,
                    definer=re.search(r"\bSECURITY\s+DEFINER\b", head, re.I) is not None,
                    search_path=_path(path.group(1)) if path else None,
                    body=body,
                    defined_in=filename,
                )
            elif m := _ALTER.match(statement):
                name = m.group(1).lower()
                count, close = _arguments(statement, m.end() - 1)
                key = (name, count)
                if key not in model:
                    raise UnreadableMigration(f"{filename}: ALTER of unknown function {key}")
                rest = statement[close + 1 :]
                if rename := re.match(r"\s*RENAME\s+TO\s+" + _NAME + r"\s*$", rest, re.I):
                    renamed = rename.group(1).lower()
                    model[(renamed, count)] = replace(model.pop(key), name=renamed)
                    continue
                current = model[key]
                if re.search(r"\bSECURITY\s+DEFINER\b", rest, re.I):
                    current = replace(current, definer=True)
                if re.search(r"\bSECURITY\s+INVOKER\b", rest, re.I):
                    current = replace(current, definer=False)
                if re.search(r"\bRESET\s+(?:ALL|search_path)\b", rest, re.I):
                    current = replace(current, search_path=None)
                if path := _SET_PATH.search(rest):
                    current = replace(current, search_path=_path(path.group(1)))
                elif not re.search(
                    r"\b(SECURITY|RESET|OWNER\s+TO|STABLE|IMMUTABLE|VOLATILE)\b", rest, re.I
                ):
                    raise UnreadableMigration(f"{filename}: ALTER FUNCTION {name}{rest!r}")
                model[key] = current
            elif m := _DROP.match(statement):
                at = m.end()
                while d := re.compile(r"\s*,?\s*" + _NAME + r"\s*\(", re.I).match(statement, at):
                    count, close = _arguments(statement, d.end() - 1)
                    model.pop((d.group(1).lower(), count), None)
                    at = close + 1
                if statement[at:].strip() and not re.fullmatch(
                    r"\s*(CASCADE|RESTRICT)?\s*", statement[at:], re.I
                ):
                    raise UnreadableMigration(f"{filename}: {statement[:120]!r}")
            elif re.search(r"\bCREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\b", statement, re.I):
                raise UnreadableMigration(
                    f"{filename}: a function is created inside another statement: "
                    f"{statement[:120]!r}"
                )
    return model


#: A relation of the system catalog named without `pg_catalog.`: an identifier `pg_...` not
#: preceded by a dot or a quote and not followed by `(` (a call -- PostgreSQL never looks up a
#: function in the temporary schema). `pg_temp` and `pg_catalog` are schema names, not relations.
UNQUALIFIED_CATALOG = re.compile(
    r"(?<![\w.\"'])(pg_(?!temp\b|catalog\b|toast\b)[a-z0-9_]+)\b(?!\s*\()", re.I
)


def unqualified_catalogs(body: str) -> list[str]:
    return sorted({m.group(1).lower() for m in UNQUALIFIED_CATALOG.finditer(body)})


def searches_pg_temp_last(path: tuple[str, ...] | None) -> bool:
    return bool(path) and path[-1] == "pg_temp" and "pg_temp" not in path[:-1]  # type: ignore[index]
