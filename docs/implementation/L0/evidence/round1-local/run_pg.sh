#!/bin/bash
# PostgreSQL profile, CI-equivalent (pgvector/pgvector:pg17 on 5433). Usage: run_pg.sh <worktree> <outdir>
set -u
WT=$1; OUT=$2; mkdir -p "$OUT"; cd "$WT"
PY=/tmp/venv-l0/bin/python
docker rm -f l0-pg >/dev/null 2>&1
docker run -d --name l0-pg -e POSTGRES_USER=lab_brain -e POSTGRES_PASSWORD=lab_brain -e POSTGRES_DB=lab_brain -p 5433:5432 pgvector/pgvector:pg17 > "$OUT/container.id"
for i in $(seq 60); do docker exec l0-pg pg_isready -U lab_brain -d lab_brain >/dev/null 2>&1 && break; sleep 2; done
sleep 3
export LAB_BRAIN_DATABASE_URL=postgresql://lab_brain:lab_brain@localhost:5433/lab_brain LAB_BRAIN_TEST_POSTGRES=1
step(){ name=$1; shift; s=$(date -u +%FT%TZ); "$@" > "$OUT/$name.log" 2>&1; rc=$?; e=$(date -u +%FT%TZ); echo "$name|rc=$rc|$s|$e|$*" >> "$OUT/steps.tsv"; }
echo "HEAD $(git rev-parse HEAD) pg=$(docker exec l0-pg postgres --version)" > "$OUT/steps.tsv"
step migrate $PY scripts/migrate.py
step migrate_status $PY scripts/migrate.py --status
step pytest_pg $PY -m pytest -q -p no:cacheprovider
step coverage_gate $PY scripts/check_requirement_coverage.py
step status_check_pg $PY scripts/update_status.py --check
