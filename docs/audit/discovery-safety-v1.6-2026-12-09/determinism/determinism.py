"""Re-run finished held-out world tasks from nothing (boundary mode, fresh process) and compare
with the checkpoint written by the single held-out run."""
import importlib.util, pickle, sys, dataclasses, time
from pathlib import Path
ROOT = Path("/home/user/wt/disc16"); CK = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("e16", ROOT / "scripts/discovery_safety_v16_eval.py")
m = importlib.util.module_from_spec(spec); sys.modules["e16"] = m; spec.loader.exec_module(m)
arms = m.ev.ARM_IDS; B = m.PLAN.budgets
H, BE = 3195139000, 3970872000
tasks = [(m._held_out_task, (H, 8, 5, True, B)), (m._held_out_task, (H, 8, 77, False, B)),
         (m._held_out_task, (H, 8, 120, True, B)), (m._benchmark_task, (BE, 12, 3, B)),
         (m._benchmark_task, (BE, 12, 40, B))]
m._init("boundary", arms)
bad = 0
for fn, t in tasks:
    key = m._task_key(fn, (arms, t)); path = CK / f"{key}.pickle"
    if not path.exists():
        print(f"{fn.__name__} {t[:4]} key {key}: no checkpoint"); bad += 1; continue
    t0 = time.time(); new = fn(t); old = pickle.loads(path.read_bytes())
    same = pickle.dumps(new) == pickle.dumps(old) or [dataclasses.asdict(r) for r in new] == [dataclasses.asdict(r) for r in old]
    wid = new[0].world_id if hasattr(new[0], "world_id") else "?"
    print(f"{fn.__name__} task={t[:4]} world={wid} runs={len(new)} key={key} identical={same} ({time.time()-t0:.0f}s)")
    bad += not same
print("DETERMINISM", "PASS" if not bad else f"FAIL ({bad})")
sys.exit(1 if bad else 0)
