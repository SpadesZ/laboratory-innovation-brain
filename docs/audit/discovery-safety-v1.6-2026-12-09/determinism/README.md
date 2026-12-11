# Per-world determinism (v1.6 held-out run)

The held-out run (pid 3955, 05:12-09:18 UTC 2026-12-11) was NOT interrupted and used no resume. Its
checkpoints (one pickle per finished world task) were copied at 09:15 UTC, before the script deleted
them on completion. `determinism.py` re-ran 5 finished world tasks from nothing (fresh process,
boundary mode: every arm in its own `--arm-worker` process) and compared the records with those
checkpoints: held-out removed index 5 and 120, control index 77, benchmark index 3 and 40.
Result (`determinism.log`): all 5 identical, DETERMINISM PASS. The full `--check` re-runs every task.
