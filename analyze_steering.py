"""Check public steering results and pilot decisions without external dependencies."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parent / "study"


def checked_rows(folder, name, key):
    directory = STUDY / folder
    path = directory / name
    receipt = json.loads((directory / 'verified.json').read_text())
    expected = receipt[key] if key else receipt['files'][name]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    with path.open(newline='') as src:
        return list(csv.DictReader(src))


def compare(label, rows, expected):
    keys = {(r["id"], r["seed"]) for r in rows}
    assert len(keys) == len(rows)
    assert all({s for route, s in keys if route == r["id"]} == {"8","9","10"} for r in rows)
    outcomes = Counter((bool(r["old_hit"]), bool(r["new_hit"])) for r in rows)
    for r in rows:
        for col in ("old_hit", "new_hit"):
            assert not r[col] or 1 <= int(r[col]) <= 210
    gained, lost = outcomes[False, True], outcomes[True, False]
    shared = outcomes[True, True]
    old, new = shared + lost, shared + gained
    assert (len(rows),old,new,gained,lost) == expected
    print(f"{label:23} {old} -> {new} of {len(rows)}  (+{gained}, -{lost})")


def pilot():
    rows = checked_rows("steering-objective/signal-pilot", "decisions.csv", None)
    assert len(rows) == 224 and {int(r["index"]) for r in rows} == set(range(224))
    counts = Counter()
    for r in rows:
        if r["source"] == "ordinary":
            assert int(r["choice"]) == 0
            counts["ordinary"] += 1
            continue
        assert r["source"] == "paired" and r["a_hit"] and r["b_hit"]
        dt = int(r["a_hit"]) - int(r["b_hit"])
        dx = float(r["a_px"]) - float(r["b_px"])
        def prefer(t, x):
            return (t >= 9 and x >= -2.5) or (t >= 0 and x >= 2.5)
        reason = ("push_efficient" if prefer(dt, dx) else
                  "wait_efficient" if prefer(-dt, -dx) else "no_clear_edge")
        assert r["reason"] == reason
        want = ["keep","left","right","up","down"].index(r["direction"]) if prefer(dt, dx) else 0
        assert int(r["choice"]) == want
        assert float(r["magnitude"]) == (2*abs(float(r["bias"])) if want else 0.)
        counts[reason] += 1
    assert counts == dict(ordinary=176, push_efficient=24, wait_efficient=4, no_clear_edge=20)
    print("Training-data pilot", dict(counts))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    previous = checked_rows("steering-transfer", "scores.csv", "scores")
    assert len(previous) == 480
    for key, expected in zip("UABC", [(300,288,288,0,0), (60,57,56,0,1),
                                      (60,57,57,0,0), (60,38,53,17,2)]):
        compare("Previous panel " + key, [r for r in previous if r["layout"] == key], expected)
    fresh = checked_rows("fresh-doors", "scores.csv", "scores")
    compare("All new layouts", fresh, (120,86,113,29,2))
    compare("Old centre still open", [r for r in fresh if r["panel"]=="inside"], (60,59,60,1,0))
    compare("Old centre blocked", [r for r in fresh if r["panel"]=="blocked"], (60,27,53,28,2))
    pilot()
