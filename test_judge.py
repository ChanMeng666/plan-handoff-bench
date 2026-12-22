# Copyright 2026 Chan Meng and the Plan Handoff Bench contributors
# SPDX-License-Identifier: Apache-2.0

"""Public positive examples, minimal counterexamples and rejection boundaries."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

import judge


ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"


def run(doc):
    return judge.evaluate(json.dumps(doc).encode())


def outcomes(doc):
    return run(doc)["outcomes"]


class Pilot(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((EXAMPLES / "valid.json").read_bytes())
        self.edit, self.place, self.count = self.doc["results"]

    def state(self, key):
        return outcomes(self.doc)[key]["state"]

    def test_cli_in_isolation(self):
        for name, expected in [("valid", 0), ("alternative", 0), ("counterexamples", 1), ("absent", 2)]:
            with self.subTest(name=name):
                command = [sys.executable, "-I", "-B", str(ROOT / "judge.py"),
                           str(EXAMPLES / (name + ".json"))]
                proc = subprocess.run(command, cwd=EXAMPLES, capture_output=True)
                self.assertEqual(proc.returncode, expected, proc.stderr)
                report = json.loads(proc.stdout)
                if expected == 2:
                    self.assertEqual(report["state"], "rejected")
                else:
                    self.assertEqual(report["counts"]["pass" if not expected else "fail"], 3)

    def test_reordered_entities_and_tasks(self):
        baseline = outcomes(self.doc)
        self.doc["results"].reverse()
        self.edit["doors"].reverse()
        self.count["counts"].reverse()
        self.assertEqual(outcomes(self.doc), baseline)

    def test_same_coordinates_in_cm(self):
        self.doc["unit"] = "cm"
        self.place["rect"] = [40, 60, 100, 120]
        for door in self.edit["doors"]:
            for key in ("width", "offset"):
                door[key] //= 10
        self.assertEqual(run(self.doc)["counts"]["pass"], 3)

    def test_unit_mislabel(self):
        self.doc["unit"] = "cm"
        self.assertEqual(run(self.doc)["counts"]["fail"], 2)
        self.assertEqual(self.state("wall-count"), "pass")

    def test_unchanged_target_and_wrong_level(self):
        self.edit["doors"][0]["width"] = 800
        self.edit["doors"][2]["width"] = 900
        changes = outcomes(self.doc)["door-edit"]["issues"]
        self.assertEqual([i["object"] for i in changes], [["L1", "D1"], ["L2", "D1"]])

    def test_other_fields_protected(self):
        door = self.edit["doors"][1]
        for key, value in [("label", "New"), ("offset", 2751), ("wall", "W2"), ("width", 801)]:
            with self.subTest(key=key):
                old = door[key]
                door[key] = value
                self.assertEqual(self.state("door-edit"), "fail")
                door[key] = old

    def test_removed_and_duplicate_objects(self):
        self.edit["doors"].pop()
        self.assertEqual(self.state("door-edit"), "fail")
        self.edit["doors"].append(self.edit["doors"][0])
        self.assertEqual(self.state("door-edit"), "invalid")

    def test_contact_and_one_mm_intrusion(self):
        self.assertEqual(self.state("sink-access"), "pass")
        self.place["rect"] = [401, 600, 1001, 1200]
        issue, = outcomes(self.doc)["sink-access"]["issues"]
        self.assertEqual(issue["object"], "keepClear")
        self.assertEqual(issue["extentMm"], [1, 600])

    def test_fixed_objects_size_and_room(self):
        for rect in ([0, 0, 600, 600], [1200, 1500, 1800, 2100],
                     [2500, 0, 3100, 600], [400, 600, 999, 1200]):
            with self.subTest(rect=rect):
                self.place["rect"] = rect
                self.assertEqual(self.state("sink-access"), "fail")
        self.place.update(level="L2", rect=[400, 600, 1000, 1200])
        self.assertEqual(self.state("sink-access"), "fail")

    def test_bad_geometry(self):
        for rect in ([], [1, 2, 0, 4], [0, 0, 0, 600], [0, 0, 600.01, 600],
                     [True, 0, 601, 600], [0, 0, 600, 1_000_001]):
            with self.subTest(rect=rect):
                self.place["rect"] = rect
                self.assertEqual(self.state("sink-access"), "invalid")

    def test_right_total_wrong_levels(self):
        a, b = self.count["counts"]
        a["retained"], b["retained"] = b["retained"], a["retained"]
        self.assertEqual(self.state("wall-count"), "fail")

    def test_omitted_zero_false_and_duplicate(self):
        a, b = self.count["counts"]
        del a["new"]
        self.assertEqual(self.state("wall-count"), "invalid")
        a["new"] = False
        self.assertEqual(self.state("wall-count"), "invalid")
        a["new"] = 0
        b["level"] = "L1"
        self.assertEqual(self.state("wall-count"), "invalid")

    def test_no_cherry_picking_or_self_grading(self):
        self.edit["passed"] = True
        self.doc["results"][1] = {"task": "sink-access", "status": "unsupported",
                                  "reason": "No geometry output"}
        self.doc["results"].pop()
        report = run(self.doc)
        self.assertEqual(report["total"], 3)
        self.assertEqual(report["counts"], {"pass": 0, "fail": 0, "invalid": 1,
                                             "missing": 1, "unsupported": 1})

    def test_empty_submission(self):
        self.doc["results"] = []
        self.assertEqual(run(self.doc)["counts"]["missing"], 3)

    def test_wrong_binding_or_envelope(self):
        for key, value in [("version", "other"), ("suiteSha256", "0" * 64), ("unit", "inch"),
                           ("results", [self.edit, self.edit]), ("results", [{"task": "other"}]),
                           ("reportedScore", 100)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                run({**self.doc, key: value})

    def test_reject_duplicate_json_keys_constants_and_large_files(self):
        for data in (b'{"a":1,"a":2}', b'[NaN]', b'Infinity', b'1e99999999999999999999',
                     b' ' * 65537, b'{'):
            with self.assertRaises(ValueError):
                judge.parse(data)


if __name__ == "__main__":
    unittest.main()
