"""Recompute the published results from synthetic route data. Python 3.10+, standard library."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text())


def rows(name):
    with (ROOT / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def first_hit(path, goal):
    return next((t for t, p in enumerate(path) if math.dist(p, goal) < 16), None)


def entry(path, condition):
    return next((t for t, (x, y) in enumerate(path) if condition(x, y)), None)


def paired_scores():
    """Compare by route within each seed. Never pool the repeated routes as new cases."""
    groups = defaultdict(dict)
    for row in rows("data/paired-scores.csv"):
        key = (row["seed"], row["panel"], row["id"])
        arm = row["key"]
        assert arm in ("imitation", "roll") and arm not in groups[key]
        groups[key][arm] = int(row["hit"]) if row["hit"] else None
    assert len(groups) == 3 * 1440 and all(len(v) == 2 for v in groups.values())
    summary = load("data/summary.json")
    reference = None
    for seed in ("8", "9", "10"):
        cases = {(p, i) for s, p, i in groups if s == seed}
        if reference is None:
            reference = cases
        assert cases == reference
        for panel, n in (("general", 1200), ("boundary", 240), ("all", 1440)):
            subset = [groups[seed, p, i] for p, i in cases if panel in (p, "all")]
            expected = summary[seed][panel]
            assert len(subset) == n
            il, roll = (sum(bool(r[k]) for r in subset) for k in ("imitation", "roll"))
            assert (il, roll) == (expected["imitation"], expected["roll"])
            assert sum(bool(r["roll"]) and not r["imitation"] for r in subset) == expected["roll_only"]
            assert sum(bool(r["imitation"]) and not r["roll"] for r in subset) == expected["imitation_only"]
            print(f"Seed {seed} {panel:8}   imitation {il}/{n}   Roll {roll}/{n}   {(roll-il)*100/n:+.2f} pp")
    return groups


def verify_paths(groups):
    data = load("data/paths.json")
    assert len(data) == 10
    for case in data.values():
        for path in case["paths"].values():
            assert len(path) == 211 and path[0] == case["start"]
            assert all(len(p) == 2 and all(math.isfinite(a) for a in p) for p in path)
    table = rows("study/scores.csv")
    assert len(table) == 50
    for row in table:
        name, model = row["id"], row["model"]
        case = data[name]
        path = case["paths"][model]
        hit = first_hit(path, case["goal"])
        assert (str(hit) if hit else "") == row["hit"]
        if model.startswith("roll"):
            assert groups[model[4:], case["panel"], name]["roll"] == hit
        if hit:
            travel = sum(math.dist(a, b) for a, b in zip(path[:hit], path[1:hit + 1]))
            assert math.isclose(travel, float(row["travel"]), abs_tol=1e-6)
    case = data["R0309"]
    manual = rows("study/r0309/waypoint/scores.csv")
    upper = rows("study/r0309/upper/scores.csv")
    target = load("study/r0309/upper/diagnostics.json")["matches"][4]["xy"]
    for seed in ("8", "9", "10"):
        original, assisted, hybrid = [case["paths"][arm + seed] for arm in ("roll", "waypoint", "upper")]
        hits = [first_hit(p, case["goal"]) for p in (original, assisted, hybrid)]
        m = next(r for r in manual if r["training_seed"] == seed)
        h = next(r for r in upper if r["training_seed"] == seed)
        assert hits == [None, int(m["assisted_hit"]), None]
        clear = lambda x, y: x > 120.5 and y > 120.5
        assert entry(original, clear) is None and entry(hybrid, clear) is None
        assert entry(assisted, clear) == int(m["handoff"])
        assert entry(assisted, lambda x, y: x < 103.5 and y > 120.5) == int(m["door_2"])
        assert entry(assisted, lambda x, y: x < 103.5 and y < 103.5) == int(m["door_3"])
        gap = min(math.dist(p, target) for p in hybrid)
        assert math.isclose(gap, float(h["min_waypoint_gap_px"]))
        print(f"R0309 seed {seed}   direct / manual / upper hits {hits}   upper target gap {gap:.1f} px")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    verify_paths(paired_scores())
    print("All recorded-score checks passed.")
