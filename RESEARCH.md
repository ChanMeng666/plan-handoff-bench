# Research notes · second pass

## Proposed niche

A recipient gets a file after a small design change. Can the recipient independently recover the requested facts, verify the change and detect unintended losses? Start with a narrow cross-tool contract. Expand only where a second reader can distinguish correct work, missing information and an erroneous conversion.

The scope is a cross-format handoff convention and a decision on the facts read back. For work inside IFC, the task division of IfcGym is reused with attribution. This project does not build an IFC task collection or an IFC-specific checker.

These notes summarize the maintainer's [coverage check](https://github.com/ChanMeng666/archlang/blob/1cc17bdc5772e004269a492646c1ec301fbf3307/docs/plans/product-roadmap/design/open-benchmark.md) of public descriptions, viewed on 2026-12-23. That page records licenses, dependencies and everything left unverified. No models, product benchmarks or third-party datasets were run or downloaded. A paper, project page or vendor article alone does not establish reuse rights or reproducibility.

## Related efforts

The last column says what this project takes or does differently. It is not an assessment of the other work, which answers other questions.

| Source | What it covers | Consequence here |
| --- | --- | --- |
| [FloorplanQA](https://proceedings.mlr.press/v306/rodionov26a.html) | Spatial questions over structured indoor scenes | Keep answer-only tasks separate from verifiable edits |
| [IFC-Bench v2](https://arxiv.org/abs/2605.01698) | Questions over IFC models | Same |
| [DStruct2Design](https://arxiv.org/abs/2407.15723) | Generation under numeric constraints | Judge feasible placements by constraints, not one reference |
| [FloorPlanBench](https://floorplanbench.vercel.app/benchmark) | Multiobjective layout optimization with repeated seeds | Use a distinct name and keep repeated attempts |
| [IfcGym](https://arxiv.org/abs/2611.22307) | Edits to IFC models, checked for validity, intent, linked changes and preservation, with objects matched by GlobalId | Closest overlap. Reuse its task division. Identify objects by level, class and number, so other formats and rewritten files can be read. |
| [BIM-Edit](https://arxiv.org/abs/2606.20146) | Edits to IFC models, compared with a reference model. Extra changes affect the score. | Accept several valid answers where the task permits them |
| [BIBIMBAP](https://arxiv.org/abs/2611.09933) | Edits to and questions over IFC models, with programmed tests, including that elements outside the target stay as they were | State which facts were not checked |
| [HouseMind](https://arxiv.org/abs/2603.11640) | Edits to pixel layouts | Compare object identity and millimetres |
| [AEC-Bench](https://arxiv.org/abs/2603.29199), [AECbench by Snaptrude](https://github.com/SnaptrudeDraft/AECbench), [AECBench](https://arxiv.org/abs/2509.18776) | Drawing review, design in one host application, and domain knowledge. The names are similar. The coverage check found nothing that states a relation between the last two. | Keep each handoff stage explicit and allow any host |
| [CivilCADBench](https://arxiv.org/abs/2611.28853) | Civil drawings, including DXF revisions compared with a source file | Report the requested change apart from unchanged content |
| [GeoBIM 2019](https://arxiv.org/abs/2007.10951) | IFC import and re-export in many applications | Ask what changed per object as well as per type |
| [buildingSMART Validate](https://github.com/buildingSMART/validate) and [IDS](https://github.com/buildingSMART/IDS) | IFC conformance and information requirements | Possible check before readback |
| [IfcDiff](https://github.com/IfcOpenShell/IfcOpenShell/tree/v0.8.0/src/ifcdiff) | Differences between two IFC files | Possible supporting evidence for IFC |

Reuse a suitable open protocol or contribute upstream if the same receiving-side evidence becomes supported. If IfcGym comes to accept objects matched by meaning, reconsider contributing there. No source material from these efforts is included in the bundle.

## Two possible exchange paths

**IFC with IfcOpenShell.** The library documents [opening models](https://docs.ifcopenshell.org/autoapi/ifcopenshell/index.html), [writing files](https://docs.ifcopenshell.org/autoapi/ifcopenshell/file/index.html) and [project unit conversion](https://docs.ifcopenshell.org/autoapi/ifcopenshell/util/unit/index.html). Check the project length scale before materializing the common millimetre projection. Test level membership, occurrence identity, opening width, wall relationship and the frame for offsets individually. Missing or contradictory geometry and properties need an explicit conflict record. Whether each pilot fact survives a real edit in design software remains untested.

**DXF with ezdxf.** Its [document reader](https://ezdxf.readthedocs.io/en/stable/drawing/management.html) and [writer](https://ezdxf.readthedocs.io/en/stable/drawing/drawing.html) provide an exchange path. [Block references can carry attributes](https://ezdxf.readthedocs.io/en/stable/blocks/insert.html). The [unit rules](https://ezdxf.readthedocs.io/en/stable/concepts/units.html) require explicit scaling when blocks and layouts use different units. Freeze the meaning of tags, level mapping and instance transforms before the trial. Geometry alone cannot justify inventing a phase, level, label or stable ID.

**Script-written trial.** The coverage check wrote a two-level window edit as IFC4 and DXF R2018 and read each with an unrelated library. Level, number, wall, offset, width and unit could be carried in both, once conventions for them were fixed. A DXF reader returned no block attributes and no error for a file whose attributes another reader found, which is why readers must be qualified. No design software produced those files, so this is evidence about the convention only. Window height, sill height and wall phase were not tried.

| Task | Shared readback required | Counterexample for an adapter |
| --- | --- | --- |
| Door | Level-scoped identity, wall, start offset, width, label | A repeated door block changed on both levels instead of one occurrence |
| Window | Class as well as level and number, drawn and declared width with their units | A widened drawing whose declared width is stale |
| Sink | Level and dimensions in one agreed frame, frozen obstacles and clearance | A drawing using metres and a millimetre block inserted without correct scaling |
| Walls | Unique occurrences, level and declared phase | A visually identical line with no recoverable phase |

A diagram or format with no evidence for a required field should receive an explicit limitation. A sidecar map may only declare conventions and stable keys agreed before evaluation. It cannot supply missing verdicts or reconstruct a lost property from expected output. A reader that consults the expected answer is ineligible as an independent verifier.

## Next decisions

1. Confirm that at least two authoring workflows can supply the same evidence under comparable instructions. The libraries above are candidate exchange paths. Product trials remain outstanding.
2. Obtain an unaffiliated second implementation. A first one was written within this project by an AI coding agent, from the specification, task bundle and unlabelled examples (see the [pilot record](PILOT.md#second-judge)).
3. Draft 20–30 independently justified tasks in the format of the [protocol](SPEC.md#2-how-a-task-is-written), covering creation, editing, checking, exchange and handoff. Track provenance and exclude dimension-only duplicates. Include multiple solutions, unsupported cases and tasks where refusing an unsafe change is appropriate.
4. Run a no-cost offline trial on two independent toolchains and inspect original artifacts before any comparative interpretation. Use those files to decide whether fractional millimetres need a tolerance. Check the rights for each external artifact, arrange independent review and decide separately whether to publish results.
