# Protocol draft · phb-pilot-0.1

Sections 1–5 describe the executable pilot. Section 6 defines requirements to test before any product study. The judge has no product-specific path.

## 1. Bundle identity and consent

The authority for these three tasks is the reviewed [UTF-8 task bundle](suite.json), in its repository LF byte representation. Read the brief and all supplied records. The exact version and lowercase SHA-256 of those bytes bind the submission to the tasks. The digest identifies the bytes, without certifying authorship. The test data are synthetic and visible to all participants.

The pilot accepts only local, no-cost, offline trials. This eligibility rule places no additional limits on reuse under the [project licenses](README.md#licensing). Submit JSON data alone. There is no code execution, file fetching or upload step in the protocol. These examples carry no building-code, construction or safety approval.

## 2. Submission

One UTF-8 JSON object, at most 65,536 bytes. Use only the specified keys. No duplicate keys, non-finite numbers or byte order mark. Strings must be printable and nonblank, up to 128 characters, case sensitive. IDs are opaque. Arrays representing collections may be reordered.

| Required key | Meaning |
| --- | --- |
| `version` | `phb-pilot-0.1` |
| `suiteSha256` | Digest of [suite.json](suite.json) as above, given in the [pilot record](PILOT.md) |
| `producer` | Exact keys `name`, `version` and `track`. All strings. Tracks are `fixture`, `program`, `human` or `agent`. Metadata is self-declared. |
| `unit` | One of `mm`, `cm`, `m` for all submitted lengths and coordinates. Counts have no units. |
| `results` | Array with at most one entry per known task. An omitted task is recorded as missing. |

A result has `task` equal to its task ID and `status` equal to `submitted`, plus the exact fields below. Alternatively, send just `task`, `status` equal to `unsupported`, and a string `reason`. There is no score field.

Lengths are JSON numbers. Up to 16 digits in the decimal coefficient and a base-ten exponent from −9 through 9 after decimal parsing. For example, `0.35` has coefficient 35 and exponent −2. Multiply by 1, 10 or 1000 to convert to millimetres. The result must be a whole millimetre within ±1,000,000 mm. Reject fractional millimetres and booleans. Do not round. Counts are JSON integers from 0 to 1,000,000 inclusive.

## 3. Task contracts

### door-edit

Submit `doors` with every record, including unchanged objects. Each has string `level`, `id`, `wall`, `label`, and length `offset` and `width`. Key by the pair (level, id). The offset runs from the wall start to the start of the opening. Hold that offset fixed. Starting from the input, add the specified widening to only the target width. Everything else, including the object set, must be preserved. Reject ambiguous duplicate identities. Compare strings literally and measurements exactly after conversion.

A wrong storey can leave the same multiset of widths. Report both the missed target and the unexpected edit individually. Wall geometry and physical clearances are outside this task.

### sink-access

Submit `level` and `rect`. The output adds just one dishwasher to the frozen room. There is no field to move the other objects. Coordinates use a local Cartesian plane, x right and y up. Every rectangle contains [minX, minY, maxX, maxY], strictly increasing along each axis. Width and height must equal the two values of `size`. No rotation or resizing.

The entire rectangle must lie inside or on the room boundary on the specified level. Test every fixed rectangle and the approach rectangle independently. For each axis compute the smaller maximum minus the larger minimum. A conflict requires both differences to be positive. Report the two positive extents in mm. A gap of zero along either axis is allowed. The approach zone is task-specific and implies no general clearance rule.

### wall-count

Submit `counts` with one record per input level. Each has string `level` and integer `retained` and `new`. Derive the levels from all input records. Count each wall record once per level and phase. Exclude demolished walls and show zero explicitly. A matching building total cannot offset an error within a level. A repeated level is invalid.

## 4. Decisions and reproducibility

The judge returns one JSON document. A valid envelope yields the suite ID and digest, the SHA-256 of the original submission bytes, producer, total, counts and per-task outcomes in suite order. Reordering records preserves the outcomes while usually changing the submission digest.

| State | Condition |
| --- | --- |
| `pass` | All required facts satisfy the task. |
| `fail` | A well-formed result violates one or more facts. Each issue identifies the discrepancy. |
| `invalid` | The task result is malformed, ambiguous, or contains undeclared fields. |
| `unsupported` | The producer explicitly declined the task with a reason. |
| `missing` | No result was sent for that task. |

The denominator is always the full three-task suite for accepted envelopes. The states partition it. A pass count describes control outcomes only. Exit 0 means all tasks passed. Exit 1 means at least one did not pass. Exit 2 returns `rejected` and a reason for an unreadable file, broken JSON, wrong suite, unknown or duplicate task, or malformed envelope. A rejected attempt gets no score and must remain in the study log. An unreadable or inconsistent trusted task bundle is a maintainer error that stops judging.

## 5. Scope limits

The runner only checks submitted facts. The controls are handcrafted. All three tasks can be answered without a design tool. Never report those answers as evidence of product capability, production readiness, observed performance, or generalization to unseen tasks. The correctness of projections, behavior of source artifacts and tool identity still need separate checks.

## 6. Proposed study protocol, outside this executable pilot

1. **Freeze the comparison.** Publish task IDs, rights, difficulty, applicable tracks, resource limits, instructions, seeds, retry allowance, timeout policy and checker versions before receiving entries. Enumerate attempted, unsupported, missing and rejected items. Use the same tasks and information for each entry. Split deterministic programs, human-only work and agent-assisted work. Record each manual intervention and preserve failed attempts.
2. **Read actual deliverables.** Preserve the original artifact, its digest, conversion steps, tool and adapter versions, unit and identity map, missing fields and any repairs as separate artifacts. A different reader must recover the claimed facts. Attribute losses to the authoring tool, adapter, exchange format or judge only with direct evidence. Unresolved cases remain disputed.
3. **Measure capabilities separately.** Record object completeness, task constraints, preservation of untouched objects, editability, exchange fidelity, handling of missing evidence, independently accepted delivery, manual rework, elapsed time and resource use. Define each denominator in advance. Do not combine them into a weighted score.
4. **Measure performance under equivalent conditions.** Record hardware, OS, versions, isolation, cold and warm starts, conversion, execution, readback and peak memory. Keep raw paired observations per task and attempt. Record method and uncertainty. Mark unobserved fields unavailable. Do not infer latency or price from correctness checks. No paid evaluation is authorized.
5. **Reproduce and challenge.** Freeze the suite, judge and adapter snapshots, disclose affiliations and request independent reruns. A rule, fixture or verdict change requires a new version, a change record and replay across all affected entries. Preserve old reports. See [review procedures](CONTRIBUTING.md).
