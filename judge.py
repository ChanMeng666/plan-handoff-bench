# Copyright 2026 Chan Meng and the Plan Handoff Bench contributors
# SPDX-License-Identifier: Apache-2.0

"""Offline reference reader for the public pilot, using only Python's standard library."""

from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sys


LIMIT = 65_536
MAX_DEPTH = 16
MAX_LITERAL = 64
MAX_EXPONENT_DIGITS = 6
MAX_RECORDS = 256
SCALE = {"mm": 1, "cm": 10, "m": 1000}
TRACKS = ("fixture", "program", "agent", "human")
STATES = ("pass", "fail", "no-evidence", "invalid", "unsupported", "missing")
IDENTITY = ("level", "class", "id")
CLASSES = ("door", "window")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def reject_constant(_):
    raise ValueError("non-finite number")


def number(kind):
    def convert(literal):
        require(len(literal) <= MAX_LITERAL, "number literal too long")
        exponent = literal.lower().partition("e")[2].lstrip("+-")
        require(len(exponent) <= MAX_EXPONENT_DIGITS, "number exponent too long")
        return kind(literal)
    return convert


def check_depth(text):
    """Bound nesting before the recursive parser sees the text."""
    depth, quoted, escaped = 0, False, False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            require(depth <= MAX_DEPTH, "nesting limit exceeded")
        elif char in "]}":
            depth -= 1


def parse(data):
    require(len(data) <= LIMIT, "size limit exceeded")
    text = data.decode("utf-8")
    check_depth(text)
    return json.loads(text, object_pairs_hook=unique_object, parse_int=number(int),
                      parse_float=number(Decimal), parse_constant=reject_constant)


def fields(obj, *keys):
    require(isinstance(obj, dict) and set(obj) == set(keys),
            "expected exactly " + ", ".join(keys))


def string(value):
    require(isinstance(value, str) and 0 < len(value) <= 128 and value.isprintable()
            and value.strip(), "expected nonblank printable string (1..128)")
    return value


def optional(check, value):
    """None records that the reader found no evidence."""
    return None if value is None else check(value)


def scale_of(unit):
    """Millimetres per unit, or None if the artifact states no unit."""
    if unit is None:
        return None
    fields(unit, "name", "source")
    string(unit["source"])
    require(string(unit["name"]) in SCALE, "unknown unit")
    return SCALE[unit["name"]]


def unit_sources(result):
    """Repeat where the units were said to be read. The claim itself is not checked."""
    units = [result.get("unit")] + [o["declaredUnit"] for o in result.get("openings", [])]
    return sorted({unit["source"] for unit in units if unit is not None})


def numeral(value):
    require(type(value) in (int, Decimal), "expected numeric length")
    # Bound the decimal before multiplying. Unit conversion is exact.
    parts = Decimal(value).as_tuple()
    require(len(parts.digits) <= 16 and -9 <= parts.exponent <= 9, "precision limit")
    return value


def millimetres(value, scale):
    """Validate the number even when a missing unit prevents conversion."""
    if value is None:
        return None
    numeral(value)
    if scale is None:
        return None
    mm = value * scale
    require(abs(mm) <= 1_000_000 and mm == int(mm), "expected bounded whole mm")
    return int(mm)


def rows(value):
    require(isinstance(value, list), "expected list")
    require(len(value) <= MAX_RECORDS, "too many records")
    return value


def compare(name, expected, records, identity):
    """Match records by identity. Return proven issues and evidence gaps."""
    issues, gaps, actual, unidentified = [], [], {}, []
    for record in records:
        key = tuple(record[part] for part in identity)
        if None in key:
            unidentified.append(key)
            gaps += [{"object": list(key), "property": part}
                     for part in identity if record[part] is None]
        else:
            require(key not in actual, "duplicate identity")
            actual[key] = record
    if unidentified and len(records) != len(expected):
        # Whatever the unknown parts are, an object is missing or surplus.
        issues.append({"code": "wrong-count", "object": [name], "expected": len(expected),
                       "actual": len(records)})
    for key, facts in expected.items():
        if key not in actual:
            # A partly identified record might be this object.
            if any(all(a in (None, b) for a, b in zip(other, key)) for other in unidentified):
                gaps.append({"object": list(key), "property": "record"})
            else:
                issues.append({"code": "missing-object", "object": list(key)})
            continue
        for prop, target in facts.items():
            got = actual[key][prop]
            if got is None:
                gaps.append({"object": list(key), "property": prop})
            elif got != target:
                issues.append({"code": "wrong-value", "object": list(key), "property": prop,
                               "expected": target, "actual": got})
    issues += [{"code": "unexpected-object", "object": list(key)}
               for key in sorted(actual.keys() - expected.keys())]
    return issues, gaps


def openings(task, result):
    fields(result, "task", "status", "unit", "openings")
    drawing = scale_of(result["unit"])
    facts = [name for name in task["checked"] if name not in IDENTITY]
    expected = {tuple(o[part] for part in IDENTITY): {name: o[name] for name in facts}
                for o in task["openings"]}
    for name in task["mayChange"]:
        expected[tuple(task["target"][part] for part in IDENTITY)][name] += task["intent"]["widenBy"]
    records, conflicts = [], []
    for o in rows(result["openings"]):
        fields(o, "level", "class", "id", "handle", "wall", "label", "offset", "drawnWidth",
               "declaredWidth", "declaredUnit")
        record = {name: optional(string, o[name]) for name in ("level", "class", "id", "wall", "label")}
        require(record["class"] in (None, *CLASSES), "unknown class")
        optional(string, o["handle"])
        record["offset"] = millimetres(o["offset"], drawing)
        drawn = record["drawnWidth"] = millimetres(o["drawnWidth"], drawing)
        declared = record["declaredWidth"] = millimetres(o["declaredWidth"],
                                                         scale_of(o["declaredUnit"]))
        if None not in (drawn, declared) and drawn != declared:
            conflicts.append({"code": "drawn-declared-mismatch",
                              "object": [record[part] for part in IDENTITY],
                              "drawn": drawn, "declared": declared})
        records.append(record)
    issues, gaps = compare("openings", expected, records, IDENTITY)
    return issues + conflicts, gaps


def rectangle(value, scale):
    """Validate the coordinates even when a missing unit prevents conversion."""
    if value is None:
        return None
    require(len(rows(value)) == 4, "expected four coordinates")
    raw = [numeral(n) for n in value]
    require(raw[0] < raw[2] and raw[1] < raw[3], "expected ordered, positive rectangle")
    return None if scale is None else [millimetres(n, scale) for n in raw]


def placement(task, result):
    fields(result, "task", "status", "unit", "dishwashers")
    scale = scale_of(result["unit"])
    records = []
    for record in rows(result["dishwashers"]):
        fields(record, "level", "rect")
        records.append((optional(string, record["level"]), rectangle(record["rect"], scale)))
    issues, gaps = [], []
    name = [task["target"]["class"]]
    if len(records) != task["intent"]["count"]:
        # Which record is the requested one is unknown, so check no position.
        return [{"code": "wrong-count", "object": name, "expected": task["intent"]["count"],
                 "actual": len(records)}], gaps
    (level, rect), = records
    if level is None:
        gaps.append({"object": name, "property": "level"})
    elif level != task["target"]["level"]:
        issues.append({"code": "wrong-value", "object": name, "property": "level",
                       "expected": task["target"]["level"], "actual": level})
    if rect is None:
        gaps.append({"object": name, "property": "rect"})
        return issues, gaps
    x0, y0, x1, y1 = rect
    size = [x1 - x0, y1 - y0]
    if size != task["intent"]["size"]:
        issues.append({"code": "wrong-value", "object": name, "property": "size",
                       "expected": task["intent"]["size"], "actual": size})
    left, bottom, right, top = task["room"]
    if not (left <= x0 and y0 >= bottom and x1 <= right and y1 <= top):
        issues.append({"code": "outside-room", "object": name})
    for item in task["fixed"] + [{"id": "keepClear", "rect": task["keepClear"]}]:
        a, b, c, d = item["rect"]
        dx = min(x1, c) - max(x0, a)
        dy = min(y1, d) - max(y0, b)
        if dx > 0 and dy > 0:
            issues.append({"code": "overlap", "object": [item["id"]], "extentMm": [dx, dy]})
    return issues, gaps


def count(value):
    require(type(value) is int and 0 <= value <= 1_000_000, "invalid count")
    return value


def inventory(task, result):
    fields(result, "task", "status", "counts")
    phases = task["intent"]["count"]
    totals = Counter((w["level"], w["phase"]) for w in task["walls"])
    expected = {(level,): {p: totals[level, p] for p in phases}
                for level in sorted({w["level"] for w in task["walls"]})}
    records = []
    for row in rows(result["counts"]):
        fields(row, "level", *phases)
        records.append({"level": optional(string, row["level"]),
                        **{p: optional(count, row[p]) for p in phases}})
    return compare("counts", expected, records, ("level",))


CHECKS = {"door-edit": openings, "window-edit": openings, "sink-access": placement,
          "wall-count": inventory}
SUITE_BYTES = Path(__file__).with_name("suite.json").read_bytes()
SUITE = parse(SUITE_BYTES)
DIGEST = sha256(SUITE_BYTES).hexdigest()
require([t["id"] for t in SUITE["tasks"]] == list(CHECKS) and SUITE["unit"] == "mm",
        "unexpected suite layout")


def assess(task, result):
    if result is None:
        return {"state": "missing"}
    try:
        status = result.get("status")
        if status == "unsupported":
            fields(result, "task", "status", "reason")
            return {"state": "unsupported", "reason": string(result["reason"])}
        require(status == "submitted", "unknown status")
        issues, gaps = CHECKS[task["id"]](task, result)
        # A proven violation outranks a gap. A gap can never become a pass.
        state = "fail" if issues else "no-evidence" if gaps else "pass"
        return {"state": state, "issues": issues, "gaps": gaps,
                "unitSources": unit_sources(result)}
    except ValueError as error:
        return {"state": "invalid", "reason": str(error)}


def evaluate(data):
    submission = parse(data)
    fields(submission, "version", "suiteSha256", "producer", "results")
    require(submission["version"] == SUITE["version"], "wrong suite version")
    require(submission["suiteSha256"] == DIGEST, "wrong suite digest")
    producer = submission["producer"]
    fields(producer, "name", "version", "track")
    string(producer["name"])
    string(producer["version"])
    require(producer["track"] in TRACKS, "unknown track")
    by_id = {}
    for entry in rows(submission["results"]):
        require(isinstance(entry, dict), "expected task result")
        key = string(entry.get("task"))
        require(key in CHECKS and key not in by_id, "unknown or duplicate task")
        by_id[key] = entry
    outcomes = {t["id"]: {**assess(t, by_id.get(t["id"])), "checked": t["checked"],
                          "notChecked": t["notChecked"]} for t in SUITE["tasks"]}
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
