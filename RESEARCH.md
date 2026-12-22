# Research notes · first pass

## Proposed niche

A recipient gets a file after a small design change. Can the recipient independently recover the requested facts, verify the change and detect unintended losses? Start with a narrow cross-tool contract. Expand only where a second reader can distinguish correct work, missing information and an erroneous conversion.

These notes compare stated methods and public documentation. No models, product benchmarks, third-party datasets or task repositories were run. A paper, project page or vendor article alone does not establish reuse rights or reproducibility.

## Five related efforts

| Source | Evidence and overlap | Decision to test |
| --- | --- | --- |
| [FloorplanQA, PMLR](https://proceedings.mlr.press/v306/rodionov26a.html) | Spatial questions over structured indoor scenes, including navigation and object placement. | Keep answer-only tasks separate from verifiable edits. Use explicit scene inputs to eliminate image interpretation differences in the first controls. |
| [DStruct2Design, paper](https://arxiv.org/abs/2407.15723) | Generation under complete or partial numeric constraints. | Judge all feasible placements by constraints. Include two distinct valid submissions and one near miss. |
| [BIM-Edit, paper](https://arxiv.org/abs/2606.20146) | Natural language changes to existing IFC models. This is the closest overlap for the editing track. | Examine whether its edit preservation checks could be extended to cross-format delivery. Avoid building another IFC-only collection before testing reuse. |
| [FloorPlanBench, project](https://floorplanbench.vercel.app/benchmark) | Multiobjective layout optimization with repeated seeded trials. | Use a distinct working title. Preserve matched per-task observations and repeated attempts for stochastic workflows. |
| [AECBench, vendor account](https://www.snaptrude.com/blog/aecbench-measuring-ai-on-real-architectural-work) | Describes work across architectural stages in a BIM workflow. The vendor is an interested party. | Keep stage-specific deliverables, allow multiple hosts and require evidence at the receiving end. |

For each candidate, a follow-up review should record the exact artifact version, access terms, code and data licenses separately, author affiliations, reusable checker scope, offline dependencies, verification effort and disqualifying gaps. Treat these as unknown until verified. Reuse a suitable open protocol or contribute upstream if the same receiving-side evidence is already supported. No source material from those efforts is included in the pilot bundle.

## Two possible exchange paths

**IFC with IfcOpenShell.** The library documents [opening models](https://docs.ifcopenshell.org/autoapi/ifcopenshell/index.html), [writing files](https://docs.ifcopenshell.org/autoapi/ifcopenshell/file/index.html) and [project unit conversion](https://docs.ifcopenshell.org/autoapi/ifcopenshell/util/unit/index.html). Check the project length scale before materializing the common millimetre projection. Test level membership, occurrence identity, opening width, wall relationship and the frame for offsets individually. Missing or contradictory geometry and properties need an explicit conflict record. Whether each pilot fact survives a real edit remains untested.

**DXF with ezdxf.** Its [document reader](https://ezdxf.readthedocs.io/en/stable/drawing/management.html) and [writer](https://ezdxf.readthedocs.io/en/stable/drawing/drawing.html) provide an exchange path. [Block references can carry attributes](https://ezdxf.readthedocs.io/en/stable/blocks/insert.html). The [unit rules](https://ezdxf.readthedocs.io/en/stable/concepts/units.html) require explicit scaling when blocks and layouts use different units. Freeze the meaning of tags, level mapping and instance transforms before the trial. Geometry alone cannot justify inventing a phase, level, label or stable ID.

| Task | Shared readback required | Counterexample for an adapter |
| --- | --- | --- |
| Door | Level-scoped identity, wall, start offset, width, label | A repeated door block changed on both levels instead of one occurrence |
| Sink | Level and dimensions in one agreed frame, frozen obstacles and clearance | A drawing using metres and a millimetre block inserted without correct scaling |
| Walls | Unique occurrences, level and declared phase | A visually identical line with no recoverable phase |

A diagram or format with no evidence for a required field should receive an explicit limitation. A sidecar map may only declare conventions and stable keys agreed before evaluation. It cannot supply missing verdicts or reconstruct a lost property from expected output. A reader that consults the expected answer is ineligible as an independent verifier.

## Next decisions

1. Confirm that at least two authoring workflows can supply the same evidence under comparable instructions. The libraries above are candidate exchange paths. Product trials remain outstanding.
2. Obtain a second implementation of the reference checks and adjudicate disagreements with minimal paired fixtures.
3. Draft 20–30 independently justified tasks covering creation, editing, checking, exchange and handoff. Track provenance and exclude dimension-only duplicates. Include multiple solutions, unsupported cases and tasks where refusing an unsafe change is appropriate.
4. Run a no-cost offline trial on two independent toolchains and inspect original artifacts before any comparative interpretation. Check the rights for each external artifact, arrange independent review and decide separately whether to publish results.
