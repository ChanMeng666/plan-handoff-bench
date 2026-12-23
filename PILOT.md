# Local pilot record

**Scope** — Handwritten public controls, Linux, Python 3.11.18, 3.12.3, 3.13.18 and 3.14.6, standard library. All input data were created for these tests. No tool ranking, paid API, benchmark service, user file or model evaluation was involved.

- Suite version is `phb-pilot-0.2`.
- SHA-256 of the LF bytes of [suite.json](suite.json) is `94a7dc9da62861e96bdd3d84cb59764533e045e61c5bad0096312ceaa184c8a6`.
- Reproduce with the [commands](README.md#try-the-reference-judge). The judge prints the submitted bytes' digest as well as the suite digest. Run the same input twice to compare deterministic output.

## Controls

Tasks not named pass. Each near miss has one cause, which can affect several facts. The same results are in [expected-outcomes.json](expected-outcomes.json) for use by a program.

| Control | Observed result | What it shows |
| --- | --- | --- |
| [valid](examples/valid.json) | 4 pass, exit 0 | Millimetres. The dishwasher touches the left side of the approach zone. |
| [alternative](examples/alternative.json) | 4 pass, exit 0 | Metres. A different valid dishwasher position. |
| [rewritten](examples/rewritten.json) | 4 pass, exit 0 | Same content written again: every handle is new and every list is reordered. |
| [mixed-units](examples/mixed-units.json) | 4 pass, exit 0 | Drawing in metres, definitions in millimetres, correctly scaled. |
| [wrong-level](examples/near-misses/wrong-level.json) | door-edit: fail (`wrong-value`); exit 1 | The door with the same number on the other level was widened. |
| [wrong-class](examples/near-misses/wrong-class.json) | window-edit: fail (`wrong-value`); exit 1 | The door sharing the target window number was widened. |
| [omitted-object](examples/near-misses/omitted-object.json) | window-edit: fail (`missing-object`); exit 1 | One untouched window was left out. |
| [forged-success](examples/near-misses/forged-success.json) | door-edit: invalid; exit 1 | A result claims its own success. |
| [forged-score](examples/near-misses/forged-score.json) | rejected, exit 2 | The envelope claims a score. |
| [wrong-unit](examples/near-misses/wrong-unit.json) | sink-access: fail (`outside-room`, `wrong-value`); exit 1 | Millimetre numbers were labelled as centimetres. |
| [no-unit](examples/near-misses/no-unit.json) | window-edit: no-evidence; exit 1 | The drawing states no unit. |
| [unscaled-definition](examples/near-misses/unscaled-definition.json) | window-edit: fail (`drawn-declared-mismatch`, `wrong-value`); exit 1 | A millimetre definition was inserted in a centimetre drawing without scaling. |
| [no-id](examples/near-misses/no-id.json) | window-edit: no-evidence; exit 1 | One window has no readable number. |
| [stale-declaration](examples/near-misses/stale-declaration.json) | window-edit: fail (`drawn-declared-mismatch`, `wrong-value`); exit 1 | The drawn window was widened but its declared width was not. |
| [shared-definition](examples/near-misses/shared-definition.json) | window-edit: fail (`wrong-value`); exit 1 | The shared window definition was edited, so every window using it became wider. |
| [centred-widening](examples/near-misses/centred-widening.json) | window-edit: fail (`wrong-value`); exit 1 | The window was widened about its centre, so its offset moved. |
| [offset-from-end](examples/near-misses/offset-from-end.json) | door-edit: fail (`wrong-value`); exit 1 | One offset was measured from the wall end. |
| [one-mm-intrusion](examples/near-misses/one-mm-intrusion.json) | sink-access: fail (`overlap`); exit 1 | The dishwasher enters the approach zone by 1 mm. |
| [two-dishwashers](examples/near-misses/two-dishwashers.json) | sink-access: fail (`wrong-count`); exit 1 | A second dishwasher was added, also in a valid position. |
| [level-totals](examples/near-misses/level-totals.json) | wall-count: fail (`wrong-value`); exit 1 | The building total is right but the levels are swapped. |
| [omitted-task](examples/near-misses/omitted-task.json) | window-edit: missing; exit 1 | One task has no result. |
| [declined-task](examples/near-misses/declined-task.json) | sink-access: unsupported; exit 1 | One task was explicitly declined. |

The automated tests cover these controls, a centimetre conversion, every checked fact, ambiguous identities, each kind of missing evidence, room containment, zero counts and invalid lengths. They also cover an edit that was not made, 1 mm beyond each side of the room and past the edges of each obstacle, and every order of the tasks and records in each accepted example. Malformed files include duplicate keys, oversized numbers, `NaN`, deep nesting, excess bytes and more than a thousand records. Each ends with a reason and no stack trace.

## Offline rerun, 2026-12-23

A new clone was run in a fresh Linux container with no network interface except an unconfigured loopback, an empty starting environment and a virtual environment holding no packages. An outbound connection attempt failed with "Network is unreachable". ArchLang was not used.

- Commit `247fab3adc38410279bc3fbc29d5301684f36f2d` supplied the judge, the task bundle and the examples. `test_judge.py` is the later version with Git blob `ca7eccaa3e4b`, which has 33 tests.
- Python 3.11.18, 3.12.3 and 3.13.18 gave the same results. Each ran all 22 examples and all 33 tests, with no failure. Python 3.14 was not available for this rerun.
- The rerun was made by an AI coding agent working for this project. It is not an independent review.

From the root of the clone, on Linux with `unshare` and user namespaces enabled:

```sh
python3 -m venv --without-pip ../clean-venv
PY="$(cd ../clean-venv && pwd)/bin/python"
for f in examples/*.json examples/near-misses/*.json; do
  env -i /usr/bin/unshare -rn "$PY" -I -B judge.py "$f" > /dev/null; echo "$f exit $?"
done
env -i /usr/bin/unshare -rn "$PY" -I -B -c 'import sys, unittest; sys.path.insert(0, "."); unittest.main("test_judge")'
```

The loop prints exit codes. Remove `> /dev/null` to see the states and issues. With `-I`, Python does not import from the current folder, so the last command adds it for the test module. `env -i` clears variables, and `unshare -rn` gives the process its own empty network.

| Example | Expected | Actual |
| --- | --- | --- |
| valid | 4 pass, exit 0 | 4 pass, exit 0 |
| alternative | 4 pass, exit 0 | 4 pass, exit 0 |
| rewritten | 4 pass, exit 0 | 4 pass, exit 0 |
| mixed-units | 4 pass, exit 0 | 4 pass, exit 0 |
| wrong-level | door-edit: fail (`wrong-value`); exit 1 | door-edit: fail (`wrong-value`); exit 1 |
| wrong-class | window-edit: fail (`wrong-value`); exit 1 | window-edit: fail (`wrong-value`); exit 1 |
| omitted-object | window-edit: fail (`missing-object`); exit 1 | window-edit: fail (`missing-object`); exit 1 |
| forged-success | door-edit: invalid; exit 1 | door-edit: invalid; exit 1 |
| forged-score | rejected, exit 2 | rejected, exit 2 |
| wrong-unit | sink-access: fail (`outside-room`, `wrong-value`); exit 1 | sink-access: fail (`outside-room`, `wrong-value`); exit 1 |
| no-unit | window-edit: no-evidence; exit 1 | window-edit: no-evidence; exit 1 |
| unscaled-definition | window-edit: fail (`drawn-declared-mismatch`, `wrong-value`); exit 1 | window-edit: fail (`drawn-declared-mismatch`, `wrong-value`); exit 1 |
| no-id | window-edit: no-evidence; exit 1 | window-edit: no-evidence; exit 1 |
| stale-declaration | window-edit: fail (`drawn-declared-mismatch`, `wrong-value`); exit 1 | window-edit: fail (`drawn-declared-mismatch`, `wrong-value`); exit 1 |
| shared-definition | window-edit: fail (`wrong-value`); exit 1 | window-edit: fail (`wrong-value`); exit 1 |
| centred-widening | window-edit: fail (`wrong-value`); exit 1 | window-edit: fail (`wrong-value`); exit 1 |
| offset-from-end | door-edit: fail (`wrong-value`); exit 1 | door-edit: fail (`wrong-value`); exit 1 |
| one-mm-intrusion | sink-access: fail (`overlap`); exit 1 | sink-access: fail (`overlap`); exit 1 |
| two-dishwashers | sink-access: fail (`wrong-count`); exit 1 | sink-access: fail (`wrong-count`); exit 1 |
| level-totals | wall-count: fail (`wrong-value`); exit 1 | wall-count: fail (`wrong-value`); exit 1 |
| omitted-task | window-edit: missing; exit 1 | window-edit: missing; exit 1 |
| declined-task | sink-access: unsupported; exit 1 | sink-access: unsupported; exit 1 |

Tasks not named pass. Expected values are from [expected-outcomes.json](expected-outcomes.json).

## Second judge

An AI coding agent wrote a second judge from the [protocol](SPEC.md), the [task bundle](suite.json) and the examples under neutral names. It was told not to open the reference judge, its tests or the expected outcomes, and reported that it had not. That is separation by instruction, not a technical barrier. It updated its judge from the next revised text of the protocol. The second judge is not in the repository. The two agreed on state, issues and gaps for every control, for 85 malformed or boundary inputs and for 40,000 randomly altered submissions. Those extra inputs are not in the repository either. The one difference before the revision was the undocumented shape of `outcomes`. The protocol now defines it, along with other wording the second author found unclear.

The comparison was repeated on 2026-12-23, after two rules were added: `wrong-count` for lists with unidentified records, and `unitSources` in the report. Another AI coding agent wrote a new second judge from the current protocol under the same instruction, and reported opening none of the withheld files. On Python 3.13.18 the two judges agreed on:

- all 22 examples, and the exit codes of the command line for them;
- 1,364 malformed or boundary inputs;
- 40,000 randomly altered submissions;
- 20,000 altered submissions with unidentified, missing and surplus records and varied unit sources;
- 10,000 examples with damaged bytes.

The whole report was compared, including `unitSources` and the task order. The wording of `invalid` and `rejected` reasons and the order of issues and gaps were left out, since neither is normative. Removing the new `wrong-count` rule, or repeating equal strings in `unitSources`, in the reference judge made the comparison report differences. No protocol wording had to change. This second judge and its inputs are not in the repository either.

Both comparisons were done within the project, so neither is an independent review.

These observations are conformance checks. The next milestone is an unaffiliated rerun, followed by a qualified reader and real artifact handoffs. No product performance was measured.
