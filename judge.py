# Copyright 2026 Chan Meng and the Plan Handoff Bench contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline reference reader for the public pilot, using only Python's standard library."""

from collections import Counter
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import sys


LIMIT = 65_536
SCALE = {"mm": 1, "cm": 10, "m": 1000}
TRACKS = ("fixture", "program", "agent", "human")
STATES = ("pass", "fail", "invalid", "unsupported", "missing")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def reject_constant(_):
    raise ValueError("non-finite number")


def parse(data):
    require(len(data) <= LIMIT, "size limit exceeded")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                          parse_float=Decimal, parse_constant=reject_constant)
    except InvalidOperation as error:
        raise ValueError("invalid decimal") from error


def fields(obj, *keys):
    require(isinstance(obj, dict) and set(obj) == set(keys),
            "expected exactly " + ", ".join(keys))


def string(value):
    require(isinstance(value, str) and 0 < len(value) <= 128 and value.isprintable()
            and value.strip(), "expected nonblank printable string (1..128)")
    return value


def length(value, scale):
    require(type(value) in (int, Decimal), "expected numeric length")
    # Bound the decimal before multiplying. Unit conversion is exact.
    parts = Decimal(value).as_tuple()
    require(len(parts.digits) <= 16 and -9 <= parts.exponent <= 9, "precision limit")
    mm = value * scale
    require(abs(mm) <= 1_000_000 and mm == int(mm), "expected bounded whole mm")
    return int(mm)


def rows(value):
    require(isinstance(value, list), "expected list")
    return value


def compare(expected, actual):
    def identity(key):
        return list(key) if isinstance(key, tuple) else key

    issues = []
    for key, original in expected.items():
        if key not in actual:
            issues.append({"object": identity(key), "error": "missing"})
            continue
        for prop, target in original.items():
            got = actual[key][prop]
            if target != got:
                issues.append({"object": identity(key), "property": prop,
                               "expected": target, "actual": got})
    for key in sorted(actual.keys() - expected.keys()):
        issues.append({"object": identity(key), "error": "unexpected"})
    return issues


def doors(task, result, scale):
    fields(result, "task", "status", "doors")
    target = task["target"]
    expected = {(d["level"], d["id"]): d.copy() for d in task["doors"]}
    expected[target["level"], target["id"]]["width"] += target["widen"]
    actual = {}
    for d in rows(result["doors"]):
        fields(d, "level", "id", "label", "wall", "width", "offset")
        key = (string(d["level"]), string(d["id"]))
        require(key not in actual, "duplicate level and door ID")
        string(d["wall"])
        string(d["label"])
        actual[key] = dict(d, width=length(d["width"], scale), offset=length(d["offset"], scale))
    return compare(expected, actual)


def placement(task, result, scale):
    fields(result, "task", "status", "level", "rect")
    require(len(rows(result["rect"])) == 4, "expected four coordinates")
    x0, y0, x1, y1 = [length(n, scale) for n in result["rect"]]
    require(x0 < x1 and y0 < y1, "expected ordered, positive rectangle")
    issues = []
    if string(result["level"]) != task["level"]:
        issues.append({"error": "wrong level"})
    if [x1 - x0, y1 - y0] != task["size"]:
        issues.append({"error": "wrong size"})
    left, bottom, right, top = task["room"]
    if not (left <= x0 and y0 >= bottom and x1 <= right and y1 <= top):
        issues.append({"error": "outside room"})
    for item in task["fixed"] + [{"id": "keepClear", "rect": task["keepClear"]}]:
        a, b, c, d = item["rect"]
        dx = min(x1, c) - max(x0, a)
        dy = min(y1, d) - max(y0, b)
        if dx > 0 and dy > 0:
            issues.append({"object": item["id"], "error": "overlap", "extentMm": [dx, dy]})
    return issues


def inventory(task, result, scale):
    fields(result, "task", "status", "counts")
    totals = Counter((w["level"], w["phase"]) for w in task["walls"])
    expected = {level: {p: totals[level, p] for p in ("retained", "new")}
                for level in sorted({w["level"] for w in task["walls"]})}
    actual = {}
    for row in rows(result["counts"]):
        fields(row, "level", "retained", "new")
        level = string(row["level"])
        require(level not in actual, "duplicate level")
        require(all(type(row[p]) is int and 0 <= row[p] <= 1_000_000
                    for p in ("retained", "new")), "invalid count")
        actual[level] = row
    return compare(expected, actual)


CHECKS = {"door-edit": doors, "sink-access": placement, "wall-count": inventory}
SUITE_BYTES = Path(__file__).with_name("suite.json").read_bytes()
SUITE = parse(SUITE_BYTES)
DIGEST = sha256(SUITE_BYTES).hexdigest()
require([t["id"] for t in SUITE["tasks"]] == list(CHECKS) and SUITE["unit"] == "mm",
        "unexpected suite layout")


def assess(task, result, scale):
    if result is None:
        return {"state": "missing"}
    try:
        status = result.get("status")
        if status == "unsupported":
            fields(result, "task", "status", "reason")
            return {"state": "unsupported", "reason": string(result["reason"])}
        require(status == "submitted", "unknown status")
        issues = CHECKS[task["id"]](task, result, scale)
        return {"state": "fail" if issues else "pass", "issues": issues}
    except ValueError as error:
        return {"state": "invalid", "reason": str(error)}


def evaluate(data):
    submission = parse(data)
    fields(submission, "version", "suiteSha256", "producer", "unit", "results")
    require(submission["version"] == SUITE["version"], "wrong suite version")
    require(submission["suiteSha256"] == DIGEST, "wrong suite digest")
    producer = submission["producer"]
    fields(producer, "name", "version", "track")
    string(producer["name"])
    string(producer["version"])
    require(producer["track"] in TRACKS, "unknown track")
    unit = string(submission["unit"])
    require(unit in SCALE, "unknown unit")
    by_id = {}
    for entry in rows(submission["results"]):
        require(isinstance(entry, dict), "expected task result")
        key = string(entry.get("task"))
        require(key in CHECKS and key not in by_id, "unknown or duplicate task")
        by_id[key] = entry
    outcomes = {t["id"]: assess(t, by_id.get(t["id"]), SCALE[unit]) for t in SUITE["tasks"]}
    counts = Counter(item["state"] for item in outcomes.values())
    return {"version": SUITE["version"], "suiteSha256": DIGEST,
            "submissionSha256": sha256(data).hexdigest(), "producer": producer,
            "total": len(outcomes), "counts": {s: counts[s] for s in STATES},
            "outcomes": outcomes}


def main(args):
    try:
        require(len(args) == 1, "usage: python -I -B judge.py SUBMISSION.json")
        with Path(args[0]).open("rb") as handle:
            report = evaluate(handle.read(LIMIT + 1))
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps({"state": "rejected", "reason": str(error)}))
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["counts"]["pass"] == report["total"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
