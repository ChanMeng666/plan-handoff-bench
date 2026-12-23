# Copyright 2026 Chan Meng and the Plan Handoff Bench contributors
# SPDX-License-Identifier: Apache-2.0

"""Public positive examples, minimal counterexamples and rejection boundaries."""

from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import judge


ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
EXPECTED = json.loads((ROOT / "expected-outcomes.json").read_bytes())


def run(doc):
    return judge.evaluate(json.dumps(doc).encode())


def outcomes(doc):
    return run(doc)["outcomes"]


def load(name):
    return json.loads((EXAMPLES / name).read_bytes())


def decisions(doc):
    """States and findings without the order of findings or the wording of reasons."""
    return {task: (o["state"], *(sorted(json.dumps(item, sort_keys=True) for item in o.get(name, []))
                                 for name in ("issues", "gaps", "unitSources")))
            for task, o in outcomes(doc).items()}


def cli(path):
    return subprocess.run([sys.executable, "-I", "-B", str(ROOT / "judge.py"), str(path)],
                          cwd=EXAMPLES, capture_output=True, timeout=60)


class Examples(unittest.TestCase):
    def test_every_example_has_an_expected_outcome(self):
        found = {p.relative_to(EXAMPLES).as_posix() for p in EXAMPLES.rglob("*.json")}
        self.assertEqual(found, set(EXPECTED))

    def test_cli_in_isolation(self):
        for name, expected in EXPECTED.items():
            with self.subTest(name=name):
                proc = cli(EXAMPLES / name)
                self.assertEqual(proc.returncode, expected["exit"], proc.stderr)
                self.assertEqual(proc.stderr, b"")
                report = json.loads(proc.stdout)
                if expected["exit"] == 2:
                    self.assertEqual(report["state"], "rejected")
                    continue
                got = {task: [o["state"], *sorted({i["code"] for i in o.get("issues", [])})]
                       for task, o in report["outcomes"].items() if o["state"] != "pass"}
                self.assertEqual(got, expected["notPass"])

    def test_near_misses_have_one_cause(self):
        for name, expected in EXPECTED.items():
            if name.startswith("near-misses/"):
                with self.subTest(name=name):
                    self.assertEqual(len(expected["notPass"]), 0 if expected["exit"] == 2 else 1)

    def test_absent_file(self):
        proc = cli(EXAMPLES / "absent.json")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["state"], "rejected")


class Tasks(unittest.TestCase):
    def setUp(self):
        self.doc = load("valid.json")
        self.door, self.window, self.place, self.count = self.doc["results"]
        self.appliance, = self.place["dishwashers"]

    def state(self, key):
        return outcomes(self.doc)[key]["state"]

    def codes(self, key):
        return [i["code"] for i in outcomes(self.doc)[key]["issues"]]

    def test_rewriting_changes_no_outcome(self):
        self.assertEqual(outcomes(load("rewritten.json")), outcomes(self.doc))
        for opening in self.window["openings"]:
            opening["handle"] = None
        self.assertEqual(self.state("window-edit"), "pass")

    def test_same_coordinates_in_cm(self):
        self.place["unit"]["name"] = "cm"
        self.appliance["rect"] = [40, 60, 100, 120]
        self.assertEqual(self.state("sink-access"), "pass")

    def test_both_width_facts_and_every_other_fact_protected(self):
        opening = self.window["openings"][1]
        for key, value in [("label", "New"), ("offset", 2501), ("wall", "W2"),
                           ("drawnWidth", 901), ("declaredWidth", 901)]:
            with self.subTest(key=key):
                old = opening[key]
                opening[key] = value
                self.assertEqual(self.state("window-edit"), "fail")
                opening[key] = old

    def test_edit_not_made(self):
        for result, before in ((self.door, 800), (self.window, 900)):
            with self.subTest(task=result["task"]):
                result["openings"][0].update(drawnWidth=before, declaredWidth=before)
                target = ["L1", "door" if result is self.door else "window", "01"]
                issues = outcomes(self.doc)[result["task"]]["issues"]
                self.assertEqual([(i["code"], i["object"], i["property"]) for i in issues],
                                 [("wrong-value", target, "drawnWidth"),
                                  ("wrong-value", target, "declaredWidth")])

    def test_level_and_class_are_part_of_identity(self):
        issues = outcomes(load("near-misses/wrong-class.json"))["window-edit"]["issues"]
        self.assertEqual({tuple(i["object"]) for i in issues},
                         {("L1", "window", "01"), ("L1", "door", "01")})
        self.window["openings"][2]["class"] = "window"
        self.assertEqual(self.state("window-edit"), "invalid")

    def test_mismatch_reported_apart_from_wrong_value(self):
        self.window["openings"][0]["declaredWidth"] = 900
        self.assertEqual(self.codes("window-edit"), ["wrong-value", "drawn-declared-mismatch"])
        self.window["openings"][0]["drawnWidth"] = 900
        self.assertEqual(self.codes("window-edit"), ["wrong-value", "wrong-value"])

    def test_removed_extra_and_duplicate_objects(self):
        extra = {**self.door["openings"][0], "id": "09"}
        self.door["openings"].append(extra)
        self.assertEqual(self.codes("door-edit"), ["unexpected-object"])
        extra["id"] = "01"
        self.assertEqual(self.state("door-edit"), "invalid")

    def test_each_missing_fact_is_a_gap(self):
        for key in ("level", "class", "id", "wall", "label", "offset", "drawnWidth",
                    "declaredWidth", "declaredUnit"):
            with self.subTest(key=key):
                self.doc = load("valid.json")
                self.doc["results"][1]["openings"][1][key] = None
                result = outcomes(self.doc)["window-edit"]
                self.assertEqual(result["state"], "no-evidence")
                self.assertEqual(result["issues"], [])

    def test_a_gap_hides_neither_a_violation_nor_an_omission(self):
        self.window["openings"][1]["id"] = None
        self.window["openings"][0]["offset"] = 501
        self.assertEqual(self.state("window-edit"), "fail")
        self.window["openings"][0]["offset"] = 500
        self.window["openings"].pop()
        # The nameless record is on L1, so it cannot be the absent L2 window.
        self.assertEqual(self.codes("window-edit"), ["wrong-count", "missing-object"])

    def test_sink_and_count_gaps(self):
        for owner, key in ((self.appliance, "level"), (self.appliance, "rect"), (self.place, "unit")):
            with self.subTest(key=key):
                old, owner[key] = owner[key], None
                self.assertEqual(self.state("sink-access"), "no-evidence")
                owner[key] = old
        row = self.count["counts"][0]
        for key in ("level", "retained", "new"):
            with self.subTest(key=key):
                old, row[key] = row[key], None
                self.assertEqual(self.state("wall-count"), "no-evidence")
                row[key] = old

    def test_missing_unit_keeps_other_checks(self):
        self.window["unit"] = None
        self.window["openings"][1]["label"] = "New"
        self.assertEqual(self.state("window-edit"), "fail")
        self.window["openings"][1]["offset"] = "2500"
        self.assertEqual(self.state("window-edit"), "invalid")

    def test_surplus_and_unidentified_records(self):
        nameless = {**self.window["openings"][1], "level": None, "id": "99"}
        self.window["openings"].append(nameless)
        issue, = outcomes(self.doc)["window-edit"]["issues"]
        self.assertEqual(issue, {"code": "wrong-count", "object": ["openings"],
                                 "expected": 4, "actual": 5})
        del self.window["openings"][1]
        self.assertEqual(self.state("window-edit"), "fail")
        nameless["level"] = "L1"
        nameless["id"] = None
        self.assertEqual(self.state("window-edit"), "no-evidence")
        nameless["drawnWidth"] = 901
        self.assertEqual(self.codes("window-edit"), ["drawn-declared-mismatch"])

    def test_one_nameless_record_cannot_stand_for_two(self):
        self.window["openings"][1]["id"] = None
        del self.window["openings"][0]
        self.assertEqual(self.codes("window-edit"), ["wrong-count"])
        self.count["counts"][0]["level"] = None
        self.assertEqual(self.state("wall-count"), "no-evidence")
        del self.count["counts"][1]
        self.assertEqual(self.codes("wall-count"), ["wrong-count"])

    def test_unit_sources_are_repeated(self):
        result = outcomes(self.doc)
        self.assertEqual(result["window-edit"]["unitSources"],
                         ["definition unit field", "header unit field"])
        self.assertEqual(result["wall-count"]["unitSources"], [])
        self.place["unit"]["source"] = "not stated; assumed from size"
        self.assertEqual(outcomes(self.doc)["sink-access"]["unitSources"],
                         ["not stated; assumed from size"])

    def test_unit_needs_a_known_name_and_a_source(self):
        for unit in ("mm", {"name": "inch", "source": "header"}, {"name": "mm"},
                     {"name": "mm", "source": None}, {"name": None, "source": "header"}):
            with self.subTest(unit=unit):
                self.place["unit"] = unit
                self.assertEqual(self.state("sink-access"), "invalid")

    def test_contact_and_one_mm_intrusion(self):
        self.assertEqual(self.state("sink-access"), "pass")
        self.appliance["rect"] = [401, 600, 1001, 1200]
        issue, = outcomes(self.doc)["sink-access"]["issues"]
        self.assertEqual(issue["object"], ["keepClear"])
        self.assertEqual(issue["extentMm"], [1, 600])

    def test_one_mm_on_every_side(self):
        for x, y, found in ((300, 299, None), (299, 299, (["column"], [1, 1])),
                            (400, 900, None), (401, 900, (["keepClear"], [1, 600])),
                            (2000, 900, None), (1999, 900, (["keepClear"], [1, 600])),
                            (1200, 0, None), (1200, 1, (["keepClear"], [600, 1])),
                            (400, 1500, None), (401, 1500, (["sink"], [1, 600])),
                            (2000, 1500, None), (1999, 1500, (["sink"], [1, 600])),
                            (0, 300, None), (-1, 300, "outside"), (2400, 0, None),
                            (2401, 0, "outside"), (2400, -1, "outside"), (2400, 1501, "outside")):
            with self.subTest(x=x, y=y):
                self.appliance["rect"] = [x, y, x + 600, y + 600]
                issues = outcomes(self.doc)["sink-access"]["issues"]
                if found is None:
                    self.assertEqual(issues, [])
                elif found == "outside":
                    self.assertEqual([i["code"] for i in issues], ["outside-room"])
                else:
                    self.assertEqual([(i["code"], i["object"], i["extentMm"]) for i in issues],
                                     [("overlap", *found)])

    def test_fixed_objects_size_and_room(self):
        for rect in ([0, 0, 600, 600], [1200, 1500, 1800, 2100],
                     [2500, 0, 3100, 600], [400, 600, 999, 1200]):
            with self.subTest(rect=rect):
                self.appliance["rect"] = rect
                self.assertEqual(self.state("sink-access"), "fail")
        self.appliance.update(level="L2", rect=[400, 600, 1000, 1200])
        self.assertEqual(self.state("sink-access"), "fail")

    def test_exactly_one_dishwasher(self):
        second = {"level": "L1", "rect": [2000, 600, 2600, 1200]}
        for records in ([], [self.appliance, second], [self.appliance, self.appliance],
                        [self.appliance, {"level": None, "rect": None}],
                        [self.appliance, {**second, "level": "L2"}]):
            with self.subTest(records=records):
                self.place["dishwashers"] = records
                issue, = outcomes(self.doc)["sink-access"]["issues"]
                self.assertEqual((issue["code"], issue["expected"], issue["actual"]),
                                 ("wrong-count", 1, len(records)))
        for records in (None, [None], [self.appliance, {**second, "rect": [1, 2, 0, 4]}]):
            with self.subTest(records=records):
                self.place["dishwashers"] = records
                self.assertEqual(self.state("sink-access"), "invalid")

    def test_bad_geometry(self):
        for rect in ([], [1, 2, 0, 4], [0, 0, 0, 600], [0, 0, 600.01, 600], [0, 0, None, 600],
                     [True, 0, 601, 600], [0, 0, 600, 1_000_001]):
            with self.subTest(rect=rect):
                self.appliance["rect"] = rect
                self.assertEqual(self.state("sink-access"), "invalid")

    def test_omitted_zero_false_and_duplicate(self):
        a, b = self.count["counts"]
        del a["new"]
        self.assertEqual(self.state("wall-count"), "invalid")
        a["new"] = False
        self.assertEqual(self.state("wall-count"), "invalid")
        a["new"] = 0
        b["level"] = "L1"
        self.assertEqual(self.state("wall-count"), "invalid")


class Order(unittest.TestCase):
    """No order of tasks or records changes a decision, whatever its state."""

    def check(self, doc):
        expected = decisions(doc)
        lists = [doc["results"]] + [r[key] for r in doc["results"]
                                    for key in ("openings", "dishwashers", "counts") if key in r]
        for items in lists:
            original = items[:]
            for order in permutations(original):
                items[:] = order
                self.assertEqual(decisions(doc), expected)
            items[:] = original

    def test_every_accepted_example(self):
        for name, expected in EXPECTED.items():
            if expected["exit"] != 2:
                with self.subTest(name=name):
                    self.check(load(name))

    def test_several_gaps_and_issues_in_one_task(self):
        doc = load("valid.json")
        door, window, _, count = doc["results"]
        for opening in door["openings"][:2]:
            opening["declaredWidth"] = 700
        for index in (0, 3):
            window["openings"][index]["id"] = None
        count["counts"][0]["level"] = None
        self.assertEqual([o["state"] for o in outcomes(doc).values()],
                         ["fail", "no-evidence", "pass", "no-evidence"])
        self.check(doc)
        window["openings"][1]["declaredUnit"] = {"name": "inch", "source": "header"}
        self.assertEqual(outcomes(doc)["window-edit"]["state"], "invalid")
        self.check(doc)


class Reports(unittest.TestCase):
    def setUp(self):
        self.doc = load("valid.json")

    def test_states_partition_the_full_suite(self):
        door, window, place, _ = self.doc["results"]
        door["passed"] = True
        window["unit"] = None
        self.doc["results"] = [door, window, {"task": "sink-access", "status": "unsupported",
                                              "reason": "No geometry output"}]
        report = run(self.doc)
        self.assertEqual(report["total"], 4)
        self.assertEqual(report["counts"], {"pass": 0, "fail": 0, "no-evidence": 1, "invalid": 1,
                                            "missing": 1, "unsupported": 1})

    def test_report_states_what_was_not_checked(self):
        self.doc["results"] = []
        for outcome in outcomes(self.doc).values():
            self.assertEqual(outcome["state"], "missing")
            self.assertTrue(outcome["checked"] and outcome["notChecked"])

    def test_wrong_binding_or_envelope(self):
        first = self.doc["results"][0]
        for key, value in [("version", "phb-pilot-0.1"), ("suiteSha256", "0" * 64), ("unit", "mm"),
                           ("results", [first, first]), ("results", [{"task": "other"}]),
                           ("results", None), ("producer", {}), ("reportedScore", 100)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                run({**self.doc, key: value})


class HostileInput(unittest.TestCase):
    """Each input ends with a stated reason, never a stack trace."""

    def test_rejected_bytes(self):
        for data in (b"", b"{", b"\xff", b"\xef\xbb\xbf{}", b"[]", b"null", b'{"a":1,"a":2}',
                     b'{"a":1,"\\u0061":2}', b"[NaN]", b"Infinity", b"-Infinity",
                     b"1e9999999", b"1e99999999999999999999", b"9" * 65, b"9" * 60_000,
                     b"[" * 17 + b"]" * 17, b"[" * 60_000, b'{"a":' * 10_000, b" " * 65_537):
            with self.subTest(data=data[:24]), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "input.json"
                path.write_bytes(data)
                proc = cli(path)
                self.assertEqual((proc.returncode, proc.stderr), (2, b""))
                report = json.loads(proc.stdout)
                self.assertEqual(report["state"], "rejected")
                self.assertTrue(report["reason"])

    def test_brackets_inside_strings_are_not_nesting(self):
        self.assertEqual(judge.parse(b'"' + b'[' * 99 + b'\\"["'), "[" * 99 + '"[')

    def test_oversized_numbers_and_lists_are_invalid(self):
        doc = load("valid.json")
        place, count = doc["results"][2:]
        text = json.dumps(doc)
        for number in ("1e999999", "1e-999999", "9" * 64, "0." + "1" * 17, "0e10"):
            with self.subTest(number=number):
                data = text.replace("[400, ", f"[{number}, ").encode()
                self.assertEqual(judge.evaluate(data)["outcomes"]["sink-access"]["state"], "invalid")
        count["counts"] = [{"level": str(n), "retained": 0, "new": 0} for n in range(1200)]
        result = outcomes(doc)["wall-count"]
        self.assertEqual((result["state"], result["reason"]), ("invalid", "too many records"))


if __name__ == "__main__":
    unittest.main()
