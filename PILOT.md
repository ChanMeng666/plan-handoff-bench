# Local pilot record

**Scope** — Handwritten public controls, Windows, Python 3.14.10, standard library. All input data were created for these tests. No tool ranking, paid API, benchmark service, user file or model run was involved.

- Suite version is `phb-pilot-0.1`.
- SHA-256 of the LF bytes of [suite.json](suite.json) is `598f4c3c91aeda505672a74371be57046a3c09b5403536227c2d54fd2db25d35`.
- Reproduce with the [commands](README.md#try-the-reference-judge). The judge prints the submitted bytes' digest as well as the suite digest. Run the same input twice to compare deterministic output.

| Control | Observed result | Interpretation |
| --- | --- | --- |
| [Valid](examples/valid.json) | 3 pass, exit 0 | Millimetres. The dishwasher ends at x = 1000 mm and touches the left side of the approach zone. |
| [Alternative](examples/alternative.json) | 3 pass, exit 0 | Metres. The appliance starts at x = 2 m on the opposite boundary. |
| [Near misses](examples/counterexamples.json) | 3 fail, exit 1 | The expected change was missed on L1 and applied on L2. The appliance overlapped the reserved area by 1 × 600 mm. Retained wall counts were swapped while the building total stayed the same. |
| Absent submission file | Rejected, exit 2 | No attempt was scored. |

The 16 automated tests cover these controls, a centimetre conversion, object and task order, protected properties, ambiguous identities, wrong units, room containment, minimum overlap, zero counts, invalid lengths, omissions, unsupported results, forged success fields and malformed envelopes.

These observations are conformance checks of one implementation in one environment. The next milestone is an independent rerun from the written protocol, followed by an independently implemented reader and real artifact handoffs. No product performance was measured.
