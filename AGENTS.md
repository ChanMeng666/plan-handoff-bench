# AGENTS.md

A public, offline benchmark draft: `judge.py` (standard library only), `suite.json`, `examples/`,
`expected-outcomes.json`.
README.md explains how to run the judge; CONTRIBUTING.md and SPEC.md hold the rules.

## Cloud sessions

- Attach this repository alone; no install, sibling checkout, secrets or network is needed.
- Setup: none beyond Python 3.11 or newer. Check: `python -B -m unittest -v test_judge` (CI runs it
  on Ubuntu and Windows with Python 3.11 and 3.14) and the three `python -I -B judge.py`
  commands in README.md.
- No competitor runs, model calls or paid evaluations without the owner's approval.
- Use pull requests; merge after CI is green.
