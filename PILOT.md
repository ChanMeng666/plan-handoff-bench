# Local pilot record

**Scope** — Handwritten public controls, Linux, Python 3.11.18, 3.13.18 and 3.14.6, standard library. All input data were created for these tests. No tool ranking, paid API, benchmark service, user file or model evaluation was involved.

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

The automated tests cover these controls, a centimetre conversion, every checked fact, ambiguous identities, each kind of missing evidence, room containment, zero counts and invalid lengths. Malformed files include duplicate keys, oversized numbers, `NaN`, deep nesting, excess bytes and more than a thousand records. Each ends with a reason and no stack trace.

## Second judge

An AI coding agent wrote a second judge from the [protocol](SPEC.md), the [task bundle](suite.json) and the examples under neutral names. It was told not to open the reference judge, its tests or the expected outcomes, and reported that it had not. That is separation by instruction, not a technical barrier. It updated its judge from the next revised text of the protocol. The second judge is not in the repository. The two agreed on state, issues and gaps for every control, for 85 malformed or boundary inputs and for 40,000 randomly altered submissions. Those extra inputs are not in the repository either. The one difference before the revision was the undocumented shape of `outcomes`. The protocol now defines it, along with other wording the second author found unclear. The comparison has not been repeated since two rules were added: `wrong-count` for lists with unidentified records, and `unitSources` in the report.

This was done within the project, so it is not an independent review.

These observations are conformance checks. The next milestone is an unaffiliated rerun, followed by a qualified reader and real artifact handoffs. No product performance was measured.
