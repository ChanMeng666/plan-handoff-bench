# Participation draft

Use [GitHub Issues](https://github.com/ChanMeng666/plan-handoff-bench/issues) to report a reproducible discrepancy or discuss a task. Only share information you have permission to make public. The review rules below are proposed. Formal entry submissions and independent reviewers are pending.

## Licensing contributions

By submitting work for inclusion, you agree to license your contributions under the [license for each type of material](README.md#licensing). Software contributions use Apache-2.0. Documentation, tasks and example submissions use CC BY 4.0. You retain your copyright.

For material you did not create, identify the source, author, license, required notices and any changes. Include it only if you have the rights needed for distribution under the applicable project terms. If the rights are unclear, link to the source for discussion and leave the material out of the submission.

## Propose a task

Supply an original or clearly licensed input, creation history, a plain-language request, applicable tracks, unambiguous units, acceptable precision and a recipient-side verification procedure. State the target, editable facts, intent, linked objects and checked facts as in the [protocol](SPEC.md#2-how-a-task-is-written). Include at least one valid outcome and one minimally different failure. Include an alternative valid answer where the task permits it. Explain the new capability tested. Never submit private plans or assume a hosted example can be redistributed.

## Propose an adapter

Document the exact tool, version, file formats, rights, environment, commands, cost, known losses and human interventions. Provide a local, no-account reproduction path for this phase. Keep adapters separate from the judge. Preserve originals, digests and a record of every conversion. Supply the frozen format map and the [reader qualification](SPEC.md#7-reading-a-real-file--not-checked-by-the-judge) results. No adapter may change the suite, infer facts from reference answers or silently omit failed attempts.

## Review a disputed decision

1. Supply suite and judge versions, artifact and submission digests, the disputed rule, observed outcome, proposed outcome and a small reproducible example.
2. A reviewer unaffiliated with affected tools reproduces the issue with both a positive control and a near miss. The author of the challenged rule may explain it. Anyone with an affected entry or commercial interest abstains from deciding.
3. Record the cause, evidence and dissent. Leave a dispute open and exclude it from comparisons if independent review is unavailable. Preserve the original report and identify the affected attempts.
4. A change in outcomes requires a versioned correction and replay for every affected entrant. Never patch one result in isolation. For rights or privacy issues, withdraw access to the affected materials and retain a non-sensitive change record.

## Governance rehearsal

A maintainer's own adapter widens every occurrence of a repeated door. An external contributor observes that an older checker compared only building-wide totals. Reproduce the complaint with a correct one-occurrence edit and a wrong-storey edit. Require an independent decision even if the correction lowers the maintainer's result. Replay the corrected rule for all entries and publish the correction history only after release approval.

The pilot includes the wrong-storey and shared-definition tests. A real external review, appeal and historical replay remain outstanding.
