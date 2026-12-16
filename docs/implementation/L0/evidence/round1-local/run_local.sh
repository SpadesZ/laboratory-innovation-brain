#!/bin/bash
# Local CI-equivalent run for the L0 evidence. Usage: run_local.sh <worktree> <outdir>
set -u
WT=$1; OUT=$2; mkdir -p "$OUT"; cd "$WT"
PY=/tmp/venv-l0/bin/python
step(){ name=$1; shift; s=$(date -u +%FT%TZ); "$@" > "$OUT/$name.log" 2>&1; rc=$?; e=$(date -u +%FT%TZ); echo "$name|rc=$rc|$s|$e|$*" >> "$OUT/steps.tsv"; }
echo "HEAD $(git rev-parse HEAD)" > "$OUT/steps.tsv"
step env_report $PY scripts/verify_environment.py
step spec_tests $PY -m pytest tests/spec -q -p no:cacheprovider
step obligation_inventory $PY scripts/rebuild_obligation_inventory.py --check
step status_req_only $PY scripts/update_status.py --check --requirements-only
step ruff $PY -m ruff check src tests scripts
step ruff_format $PY -m ruff format --check src tests scripts
step mypy $PY -m mypy
step pytest_default env -u LAB_BRAIN_TEST_POSTGRES -u LAB_BRAIN_DATABASE_URL $PY -m pytest -q -p no:cacheprovider
step status_check_default $PY scripts/update_status.py --check
step commit_hygiene $PY scripts/check_commit_messages.py --tip HEAD
