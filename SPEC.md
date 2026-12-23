# Protocol draft · phb-pilot-0.2

Sections 1–6 define every decision the pilot judge makes. They are meant to be enough to write a second judge without reading the first. Section 7 sets rules for reading real files, section 8 for running and reporting a study. Nothing in sections 7 and 8 is checked by the judge. The judge has no product-specific path.

## 1. Bundle identity and consent

The authority for these four tasks is the reviewed [UTF-8 task bundle](suite.json), in its repository LF byte representation. Read the brief and all supplied records. The exact version and lowercase SHA-256 of those bytes bind the submission to the tasks. The digest identifies the bytes, without certifying authorship. The test data are synthetic and visible to all participants.

The pilot accepts only local, no-cost, offline trials. This eligibility rule places no additional limits on reuse under the [project licenses](README.md#licensing). Submit JSON data alone. There is no code execution, file fetching or upload step in the protocol. These examples carry no building-code, construction or safety approval.

## 2. How a task is written

Each task in the bundle states the following. The division into target, editable set, intent and linked objects follows the task writing of [IfcGym](https://arxiv.org/abs/2611.22307), restated here without IFC identifiers.

| Key | Meaning |
| --- | --- |
| `brief` | The literal instruction |
| `target` | The object to change, by the identity rule below |
| `mayChange` | The only facts of a model the producer may set or alter. Empty for a reading task. Their required values still follow from `intent` and `target`. |
| `intent` | The required result |
| `linked` | Changes outside the compared facts that the edit or the format may need, such as wall lines cut at an opening or a separate definition for the target. They are permitted, and nothing beyond them. The judge does not see them, so it neither confirms nor faults them. |
| `checked`, `notChecked` | The compared facts, and examples of what is not compared. Both are repeated in each report. |

All remaining keys are known input. Everything outside `mayChange` and `linked` must be preserved. **Preservation is only ever claimed for the `checked` facts.**

**Identity.** An opening is identified by the triple (`level`, `class`, `id`). A door and a window may share a number, and levels may repeat both. Native identifiers such as an IFC GlobalId or a DXF handle never establish identity, because an equivalent file can be written again with new ones.

**Bundle units.** Every length and coordinate in the bundle is a whole number of millimetres.

## 3. Submission

One UTF-8 JSON object, at most 65,536 bytes. The following cause the whole submission to be rejected:

- more bytes than the limit, invalid UTF-8, a byte order mark or invalid JSON;
- a duplicate key within one object, compared after JSON unescaping;
- `NaN`, `Infinity` or `-Infinity`;
- objects and arrays nested more than 16 deep, counting the outermost as 1;
- anywhere in the file, a number literal longer than 64 characters, counting sign, point and exponent; or one with more than 6 digits in its written exponent, counting leading zeros but not the sign;
- any fault in the envelope described here.

The envelope has exactly these keys:

| Key | Meaning |
| --- | --- |
| `version` | `phb-pilot-0.2` |
| `suiteSha256` | Digest of [suite.json](suite.json) as above, given in the [pilot record](PILOT.md) |
| `producer` | Exact keys `name`, `version` and `track`. The first two are strings. Tracks are `fixture`, `program`, `human` or `agent`. Self-declared, and never used to decide a task. |
| `results` | Array of at most 256 objects. Each needs a `task` holding a known task ID, used once. A longer array, an entry that is not an object, or an absent, non-string, unknown or repeated `task` rejects the submission. An omitted task is recorded as missing. |

A result has `task`, `status` equal to `submitted`, and exactly the fields in section 4. Alternatively, send exactly `task`, `status` equal to `unsupported`, and a string `reason`. Once the task is known, any fault in its result that does not already reject the file makes only that task `invalid`: another `status`, an extra or absent key, or a value that breaks a rule below. There is no field for a score or a claim of success.

**Strings.** 1 to 128 Unicode code points, case sensitive, compared literally. Every code point must be an ASCII space or lie outside the Unicode general categories C* and Z*. At least one must not be a space. Spaces are significant and nothing is normalized. Unassigned code points depend on the Unicode version of the judge's Python, so avoid them. These rules cover every string in a submission, including `source`, `handle` and `reason`.

**Lengths.** JSON numbers, not booleans or strings. Read the literal as decimal: the coefficient has at most 16 digits, without leading zeros but including written trailing zeros, and the resulting base-ten exponent is from −9 through 9. For example, `0.350` has coefficient 350 and exponent −3. An integer literal has exponent 0. A zero follows the same exponent rule, so `0e10` is invalid. Then multiply by the unit's factor: `mm` 1, `cm` 10, `m` 1000. The result must be a whole millimetre from −1,000,000 to 1,000,000 mm inclusive. Do not round. Zero and negative lengths are well formed. If the unit is `null`, the digit and exponent limits still apply, but the whole-millimetre and range limits do not. See section 9 for fractional millimetres.

**Units.** `null`, or an object with exactly `name` (`mm`, `cm` or `m`) and `source`, a string saying where the artifact states the unit. The judge does not verify `source`. It repeats the sources in the report, so that a reader can see a claim such as "assumed from size", which section 7 forbids. Conversions use only the unit attached to that length.

**Lists.** At most 256 records. Order never matters. A longer list in a result makes that task invalid.

**Missing evidence.** `null` is allowed only where section 4 says so. In a unit, it means that the artifact states none, not that the unit is one this protocol lacks (see section 9). In general it means that the reader looked and found nothing. It is a statement about the artifact. `unsupported` is a statement by the producer. A key may not be left out instead, and `results`, `openings`, `dishwashers` and `counts` may not be `null`.

## 4. Task contracts

### door-edit and window-edit

| | |
| --- | --- |
| Known | `walls` with start and end points; `openings` with all facts and the shared `definition` name |
| Required | Add `intent.widenBy` to each `mayChange` fact of the target |
| May change | `drawnWidth` and `declaredWidth` of the target |
| Preserve | The set of openings and every other checked fact, including the target's offset |
| Submit | `unit`, the drawing unit or `null`; and `openings`, with a record for every opening, changed or not |

Each submitted opening has exactly these keys. Every value may be `null`. A `null` `declaredUnit` is not a gap by itself; it leaves `declaredWidth` unknown.

| Key | Meaning |
| --- | --- |
| `level`, `id`, `wall`, `label` | Strings |
| `class` | `door` or `window`. Any other string is invalid. |
| `handle` | String. The native identifier, for tracing only. Never compared, and `null` is not a gap. |
| `offset` | Length in the drawing unit |
| `drawnWidth` | Length in the drawing unit, read from geometry |
| `declaredWidth` | Length in `declaredUnit`, read from an attribute, property or definition parameter |
| `declaredUnit` | Unit of `declaredWidth`, which can differ from the drawing unit |

**Offset.** Find the wall with the opening's `wall` and `level`. Measure along the wall from its `start` toward its `end`, to the edge of the opening nearest `start`. Width runs on from there in the same direction. The opening is the gap in the wall, excluding frame and trim. `start` can be at the right of the plan, as in window-edit.

**Shared definitions.** Several openings can use one block or type. Changing that definition changes them all, which breaks preservation. Giving only the target a different definition or an override is allowed, as `linked` says.

**Decision.** First validate every record, including those with a `null` unit. Two records with the same complete identity make the task invalid. Records with the same incomplete identity do not. Then:

1. A record with any `null` identity part is *unidentified*. Report a gap for each such part. None of its other facts is compared, except in step 6.
2. An expected opening with no identified record is a `missing-object` issue. If some unidentified record agrees with it on every non-`null` identity part, report a gap for the expected opening, with property `record`, instead. One unidentified record can stand for several expected openings. An unidentified record is never itself called unexpected.
3. For each matched opening, compare `wall`, `label`, `offset`, `drawnWidth` and `declaredWidth` with the expected value. A difference is a `wrong-value` issue. A value that is `null`, or a length whose unit is `null`, is a gap for that property. Each fact is compared independently, so `offset` is compared even if `wall` is wrong or `null`.
4. An identified record matching no expected opening is an `unexpected-object` issue. Its other facts are not compared, except in step 6.
5. If any record is unidentified and the number of records differs from the number of expected openings, report `wrong-count`: each record stands for one object, so whatever the unknown parts are, something is missing or surplus. This is in addition to any other issue.
6. For every record, whether matched, unexpected or unidentified, a known `drawnWidth` that differs from a known `declaredWidth` after conversion is a `drawn-declared-mismatch` issue. This is reported in addition to any wrong value.

### sink-access

| | |
| --- | --- |
| Known | `room`, `fixed` objects and the `keepClear` approach zone, all on `target.level`; `dishwashers`, which is empty |
| Required | Exactly `intent.count` dishwasher, which is one, of exactly `intent.size`, [width along x, height along y] |
| May change | Only the new object. There is no single right position. |
| Preserve | Fixed objects and room. The submission has no field for them, so this is not checked. |
| Submit | `unit`, or `null`; and `dishwashers`, with a record for every dishwasher in the result, on any level and inside the room or not |

Each record has exactly `level`, a string, and `rect`, an array of exactly four lengths. Either may be `null`. A `null` coordinate is invalid. Records have no identity, so listing one appliance twice counts as two. An empty array says that the reader can recognize dishwashers in this format and found none. If it cannot recognize them, send `unsupported` with that reason.

Coordinates use a local Cartesian plane, x right and y up. Every rectangle is [minX, minY, maxX, maxY]. The submitted numbers must increase strictly along each axis, even if the unit is `null`. Otherwise the task is invalid. No rotation or resizing.

**Decision.** First validate every record. If the number of records is not `intent.count`, report one `wrong-count` issue and nothing else for this task, not even gaps, because the requested record cannot be told from the others. A record with `null` values still counts. Otherwise, a `null` level is a gap for `level`; a different level is a `wrong-value`. If `rect` or `unit` is `null`, report one gap for `rect` and make none of the checks below. Otherwise apply each of these independently, even if the level is wrong or `null`:

1. If [maxX − minX, maxY − minY] differs from the size, report `wrong-value` for property `size`, giving both pairs.
2. If any part lies outside `room`, report `outside-room`. Its boundary counts as inside.
3. For each fixed rectangle and for `keepClear`, take on each axis the smaller maximum minus the larger minimum. If both are positive, report `overlap` with the two extents in millimetres. Edge or corner contact is allowed.

The approach zone is task-specific and implies no general clearance rule.

### wall-count

| | |
| --- | --- |
| Known | `walls`, each with a level and a phase |
| Required | The number of `retained` and `new` records on each level |
| May change | Nothing. This is a reading task. |
| Preserve | Not applicable |
| Submit | `counts`, one record per input level, with exactly `level`, `retained` and `new`. Each of these three may be `null`. |

Derive the levels from all input records, including demolished walls. Exclude demolished walls from the counts and show zero explicitly. Counts are JSON integers from 0 to 1,000,000, written without a fraction or exponent, and have no unit. A matching building total cannot offset an error within a level.

**Decision.** Apply steps 1–5 above with `level` as the whole identity and the two counts as the compared facts. A repeated level is invalid. A record with a `null` level therefore turns every absent level into a gap. If the number of records also differs from the number of levels, the task fails.

## 5. States and reasons

| State | Condition |
| --- | --- |
| `invalid` | The task result is malformed, repeats a complete identity or contains undeclared fields. |
| `fail` | At least one issue. Any gaps are listed too, except with `wrong-count` in sink-access. |
| `no-evidence` | No issue, but at least one gap. |
| `pass` | No issue and no gap. |
| `unsupported` | The producer declined the task with a reason. |
| `missing` | No result was sent for that task. |

`invalid` is decided first. A violation proven by the decision steps outranks a gap, and a gap never becomes a pass. The steps test each expected object and the number of records separately. They do not search for a consistent assignment of several unidentified records, so a conflict that only such a search would reveal stays `no-evidence`. Never fill a gap from the expected answer, the task bundle or another record.

`pass`, `fail` and `no-evidence` outcomes list `issues`, `gaps` and `unitSources`. The last is an array of the distinct `source` strings of every unit in the task result, in code point order, and is empty if there are none. `invalid` and `unsupported` give a `reason`. The wording of an `invalid` or `rejected` reason is not normative. Neither is order within the lists. Two unidentified records with the same known parts give two entries for each `null` part.

| Issue `code` | Other keys |
| --- | --- |
| `wrong-value` | `object`, `property`, `expected`, `actual` |
| `wrong-count` | `object`, `expected`, `actual` |
| `missing-object`, `unexpected-object`, `outside-room` | `object` |
| `drawn-declared-mismatch` | `object`, `drawn`, `declared` |
| `overlap` | `object`, `extentMm` |

A gap has `object` and `property`. `object` is an array: [level, class, id] for an opening, with `null` for unknown parts; [level] for a count; ["dishwasher"] for the appliance or, in `wrong-count`, all of them; ["openings"] or ["counts"] for a `wrong-count` in those lists; [id] of the obstacle, or ["keepClear"], for an overlap. Reported lengths are millimetres.

## 6. Report and reproducibility

The judge returns one JSON document. For an accepted envelope it is an object with these keys:

| Key | Value |
| --- | --- |
| `version`, `suiteSha256` | Suite version and digest |
| `submissionSha256` | SHA-256 of the original submission bytes |
| `producer` | As submitted |
| `total` | Number of tasks in the suite |
| `counts` | Object with the number of tasks in each of the six states, including zeros |
| `outcomes` | Object keyed by task ID, in suite order. Each value has `state`, `checked`, `notChecked`, and then `issues`, `gaps` and `unitSources`, or `reason`, as section 5 says. |

Otherwise it is an object with `state` equal to `rejected` and a `reason`. Reordering records preserves the decisions while usually changing the submission digest.

The denominator is always the full four-task suite for accepted envelopes. The states partition it. There is no combined score. Exit 0 means all tasks passed. Exit 1 means at least one did not pass. Exit 2 means `rejected`: wrong command use, an unreadable file or any fault that section 3 says rejects the submission. A rejected attempt must remain in the study log. An unreadable or inconsistent trusted task bundle is a maintainer error that stops judging, with no defined output.

[expected-outcomes.json](expected-outcomes.json) lists, for each example, the exit code and every task that does not pass, with its state followed by the distinct issue codes in alphabetical order. The examples are handcrafted controls. All four tasks can be answered without a design tool. Never report those answers as evidence of product capability, production readiness, observed performance or generalization to unseen tasks.

## 7. Reading a real file · not checked by the judge

The judge sees only a projection of facts. These rules decide whether that projection may be trusted. None has been exercised on a file exported by design software.

1. **Freeze the map first.** Before a run, record how the format expresses level, class, number, wall, label, the wall's start and direction, and both widths. DXF has no storey, wall or window of its own, so layers and block attributes must be agreed. The map may state conventions. It may not contain answers.
2. **Take units only from the artifact.** Use the IFC project unit or the DXF `$INSUNITS` header for the drawing, and the block's or property's own unit for a declared width. Report `drawnWidth` as it appears in the drawing after the recorded insertion scale. Do not apply a scale the file does not contain. A DXF with `$INSUNITS` 0 has no unit: submit `null`. Plausible size is not evidence.
3. **Report both widths as read.** Do not copy one into the other or repair a conflict.
4. **Submit `null` for what is absent.** This includes level, number and unit, even where the answer seems obvious.
5. **Qualify the reader first.** On artifacts with known contents, it must recover every checked fact and reveal at least a wrong level, a wrong class, a missing unit, an unscaled definition, a changed shared definition, a stale declared width and an equivalent rewrite. Some readers drop attributes without an error. Record the reader's name, version, the control digests and the result. A changed version must qualify again.
6. **Keep reader and writer independent.** They must not be the same tool or share the library that parses or writes the format. The reader must not consult the expected answer.
7. **Keep the evidence.** Preserve the original artifact, its digest, every conversion, the map, missing fields and any repair as separate items.

A result without items 5–7 may be used to test the judge. It may not be reported as a tool's result. Attribute a loss to the authoring tool, adapter, exchange format or judge only with direct evidence. Unresolved cases remain disputed.

## 8. Running and reporting a study · not checked by the judge

No study has been run. No paid evaluation is authorized.

**Tracks.** Report each separately and never merge them.

| Track | Who decides how to make the edit |
| --- | --- |
| `human` | A person, with ordinary software |
| `program` | A deterministic program, giving the same decisions for the same input |
| `agent` | A model or other nondeterministic system |
| `fixture` | Nobody. A handwritten control, excluded from every study. |

If a person changes the artifact or steers the work after an agent or program has started, that is a human takeover. The attempt stays in its original track, is marked and is reported apart from unassisted attempts.

**Before the first attempt**, publish the task IDs, applicable tracks, instructions, checker and suite versions, the number of planned first attempts per task, time and resource budget, retry allowance and timeout policy. Give every entry the same tasks and information.

**For each attempt**, whether or not it produced a file, record:

| Item | Content |
| --- | --- |
| Identity | Attempt number, track, task IDs, submission and artifact digests, suite digest and judge commit |
| Versions | Producer, adapter and reader, with any model identifier and settings |
| Environment | OS, hardware, isolation and network access |
| Budget | Declared limit and observed use of time, memory and money. Mark unobserved values unavailable. |
| Retries | Which attempt it repeats and why. Report all attempts, never only the best. |
| Takeover | Who intervened, when, what was changed and how long it took |
| Evidence | The items in section 7 |

These records are self-reported. They never change a state.

**Report each task on its own row, per track:**

> planned first attempts = pass + fail + no-evidence + invalid + unsupported + missing + rejected + untested

A retry is not a planned first attempt and never replaces its outcome. Report permitted retries on a second row, as `retries made`, with the same seven outcomes and no `untested`.

`untested` means planned but never attempted. A rejected submission counts once for every task it was meant to cover. Show every number beside its denominator, including zeros. State the checked and unchecked facts. Mark disputed attempts within their row. Do not drop a row because nobody could express the task.

Report preservation, exchange losses, missing evidence, manual rework, time and resource use separately. Do not combine them into a total or a ranking. Do not infer latency or price from correctness checks.

**Changes and disputes.** A change to a rule, fixture or decision requires a new protocol version, an entry in section 10 and a replay of every affected attempt. Preserve old reports. Freeze suite, judge and adapter snapshots, disclose affiliations and request independent reruns. The steps for a challenge are in the [review procedure](CONTRIBUTING.md#review-a-disputed-decision).

## 9. Open items

- **Fractional millimetres.** A value that is not a whole millimetre after conversion is currently invalid. Real exports may need a readback tolerance. No tolerance is set until real exports have been examined. Until then, do not round a reading to make it acceptable.
- **Other units.** Only `mm`, `cm` and `m` can be stated. For an artifact in inches or another unit, send `unsupported` with that reason. Do not send `null`, which would say that the artifact states no unit, and do not relabel or convert the numbers. Adding inches depends on the first item, since most inch values are not whole millimetres.
- **Facts outside the projection.** Wall geometry, opening height and sill height are not compared.

## 10. Changes

**0.2, from 0.1**

- Added window-edit, and put target, editable set, intent and linked objects in every task.
- Identity gained the object class. Openings now have separate drawn and declared widths.
- Added `no-evidence`, distinct from `unsupported`.
- Units moved from the envelope to each result and declared width, with a source. An unknown unit now invalidates the task instead of rejecting the submission.
- Defined the offset's origin and direction, the issue codes and the checked facts.
- sink-access lists every dishwasher and checks that there is exactly one.
- A `wrong-count` issue also covers lists with unidentified records. Reports repeat the unit sources.
- Set limits on nesting, number literals and list length.
- Added reader qualification, attempt records and per-task reporting.

Submissions for 0.1 are rejected by the 0.2 judge. No study results existed to replay.
