# Plan Handoff Bench

Can a recipient verify a requested change and detect unintended edits in a floor plan produced by a different tool? Plan Handoff Bench is a public research project initiated by the [ArchLang](https://github.com/ChanMeng666/archlang) maintainer to study that question.

**Status** — An offline conformance prototype with three original synthetic tasks, two positive controls and one set of near misses. All examples are public. No competitor runs, model calls, spending, product results, certification or leaderboard.

## Try the reference judge

Use Python 3.11 or newer with its standard library. Run from the project root. No installation, account, network, ArchLang package or tool-specific source format is needed.

```sh
python -I -B judge.py examples/valid.json
python -I -B judge.py examples/alternative.json
python -I -B judge.py examples/counterexamples.json
python -B -m unittest
```

The first two commands should exit 0. The third should exit 1 with three factual discrepancies. The last command exercises the boundary cases. To inspect how the same work can have different valid answers, compare the two dishwasher positions in [millimetres](examples/valid.json) and [metres](examples/alternative.json).

| File | Purpose |
| --- | --- |
| [Research](RESEARCH.md) | Prior work, toolchain feasibility and the remaining evidence gaps |
| [Protocol](SPEC.md) | Normative pilot rules, submission format, limitations and proposed study design |
| [Task bundle](suite.json) | Frozen inputs, literal instructions and constraints |
| [Judge](judge.py) and [tests](test_judge.py) | Reproducible decisions and negative controls |
| [Pilot record](PILOT.md) | Expected outputs, observed results and limits |
| [Participation draft](CONTRIBUTING.md) | How to propose a task, adapter, correction or review |

## Scope and independence

Each submission currently contains a compact projection of an artifact. This can test a checker. It cannot prove a tool produced that artifact or preserved facts outside the projection. Future adapters must retain originals and support independent readback. An ArchLang adapter would be subject to the same access, reporting and review rules as any other entry.

The aim is an openly maintained standard, fixtures and runner. Code, text and data licenses and independent reviewers are still pending. This repository grants no additional redistribution rights. No external task files, evaluation logs or customer drawings are included. See the [participation draft](CONTRIBUTING.md) to propose a correction.
