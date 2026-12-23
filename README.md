# Plan Handoff Bench

Can a recipient verify a requested change and detect unintended edits in a floor plan produced by a different tool? Plan Handoff Bench is a public research project initiated by the [ArchLang](https://github.com/ChanMeng666/archlang) maintainer to study that question.

**Status** — An offline conformance prototype with four original synthetic tasks, four positive controls and a set of near misses that each differ in one way. All examples are public. The judge makes no model calls. No competitor runs, model evaluations, spending, product results, certification or leaderboard. An AI coding agent wrote the second judge described in the [pilot record](PILOT.md#second-judge).

## Try the reference judge

Use Python 3.11 or newer with its standard library. Run from the project root. No installation, account, network, ArchLang package or tool-specific source format is needed.

```sh
python -I -B judge.py examples/valid.json
python -I -B judge.py examples/alternative.json
python -I -B judge.py examples/near-misses/one-mm-intrusion.json
python -B -m unittest
```

The first two commands should exit 0. The third should exit 1 with one overlap. The last command checks every example against [expected-outcomes.json](expected-outcomes.json) and exercises the boundary cases. To inspect how the same work can have different valid answers, compare the two dishwasher positions in [millimetres](examples/valid.json) and [metres](examples/alternative.json).

| File | Purpose |
| --- | --- |
| [Research](RESEARCH.md) | Related work, toolchain feasibility and the remaining evidence gaps |
| [Protocol](SPEC.md) | Normative pilot rules, submission format, file-reading rules and proposed study design |
| [Task bundle](suite.json) | Frozen inputs, literal instructions, editable facts and constraints |
| [Examples](examples/) and [expected outcomes](expected-outcomes.json) | Positive controls, near misses and the state each should receive |
| [Judge](judge.py) and [tests](test_judge.py) | Reproducible decisions and negative controls |
| [Pilot record](PILOT.md) | Expected outputs, observed results and limits |
| [Participation draft](CONTRIBUTING.md) | How to propose a task, adapter, correction or review |

## Scope and independence

Each submission currently contains a compact projection of an artifact. This can test a checker. It cannot prove a tool produced that artifact or preserved facts outside the projection. Future adapters must retain originals and support independent readback. An ArchLang adapter would be subject to the same access, reporting and review rules as any other entry.

Independent review is still pending. No external task files, evaluation logs or customer drawings are included. See the [participation draft](CONTRIBUTING.md) to propose a correction.

## Licensing

Copyright 2026 Chan Meng and the Plan Handoff Bench contributors.

| Material | License |
| --- | --- |
| Software, including the Python judge, tests, CI workflows and repository configuration | [Apache License 2.0](LICENSE) (`Apache-2.0`) |
| Protocol and other Markdown documents, the original [task bundle](suite.json), [example submissions](examples/) and [expected outcomes](expected-outcomes.json) | [Creative Commons Attribution 4.0 International](LICENSES/CC-BY-4.0.txt) (`CC-BY-4.0`) |

Both licenses allow commercial reuse. Each applies to the material listed in its row. If you distribute the judge with the task bundle, include the applicable notices for both.

### Example attribution for an adapted task

> Adapted from the [Plan Handoff Bench task bundle](https://github.com/ChanMeng666/plan-handoff-bench/blob/main/suite.json), © 2026 Chan Meng and the Plan Handoff Bench contributors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We changed the room dimensions.

The licenses cover original project material. Linked publications, external tools and other third-party works retain their own terms. Reuse does not imply endorsement by the project.
