# Constraints and review contract

This is a data contract, not an installed EDA adapter. KiCad execution exports project facts and geometry; the skill selects constraints and reviews evidence. Schemas define shape, not physical truth: [constraints](constraints.schema.json), [review](review.schema.json), and [applicability](applicability.schema.json).

## Inputs

Supply immutable `board_revision` and `schematic_revision`, exact device/package revisions, netlist/topology, full stackup and reference nets, finished copper and fabrication tolerances, operating current/waveforms, drop/thermal/noise/timing budgets, fastest edges, geometry, mechanical restrictions, applicable requirements, and available execution/checking capabilities. Use `null` for unknown parameters.

Bind schematic intent to net/pin IDs and interface groups, not just names. Track physical segments across protection, series resistors, connectors, or isolation while preserving their logical path. Treat semantic conclusions as `confirmed`, `inferred`, `ambiguous`, or `unknown`. A name such as VCC, GND, or TX is a hint, not a specification.

Without necessary inputs or immutable snapshots, produce a separate draft with `package_status: draft`, missing revisions as `null`, `missing_inputs`, `candidate_constraints`, and `conditional_calculations`. Do not send a draft to `audit`, fabricate a revision, or present a conditional value as verified.

## Formal constraint package

Required fields are `schema_version: 1`, `board_revision`, `schematic_revision`, `constraints_revision`, `design_complexity`, `scope`, and a nonempty `checks` array. Complexity includes a supported `level`, rationale, and traceable evidence. Scope states included and excluded checks with reasons.

Each check contains:

- `id`: a unique check instance, such as `U3-input-loop`;
- `rule_id`: the source-backed engineering rule or a real project requirement;
- `target`: component, pad, net segment, loop, or geometric region;
- `acceptance_criterion`: explicit conditions, units, tolerance, and assumptions;
- `method`: `geometry`, `drc`, `calculation`, `simulation`, `measurement`, or `engineering_review`;
- `basis`: one or more `{kind, id, locator}` records.

For `basis.kind: source`, `id` must identify a locally registered source with reviewed content, a precise reviewed locator, and the selected `rule_id` in `supports`. A bibliography-only record cannot support an acceptance criterion. `project_requirement` denotes a real documented project requirement, not a bypass around unread evidence.

Optional parameters, severity, dependencies, actions, and rule-strength fields are allowed, but the audit does not interpret them. Change `constraints_revision` when any constraint, complexity assessment, or basis changes. Rebuild constraints when schematic semantics change. Review every declared check; do not remove a failure merely to obtain a pass.

## Review results

A result contains `schema_version: 1`, the exact current `board_revision`, and check entries with `id`, `status`, `rationale`, and evidence. Status is `pass`, `fail`, `unknown`, or `not_applicable`. Both `pass` and `not_applicable` need evidence; the latter also needs a reason the applicability conditions do not hold.

```json
{
  "schema_version": 1,
  "board_revision": "immutable-export-id",
  "checks": [{
    "id": "U3-input-loop",
    "status": "unknown",
    "rationale": "The current export omits reference-plane copper.",
    "evidence": []
  }]
}
```

Evidence entries use `{artifact, locator, board_revision}`. Read the artifact before making the claim. Optional hashes, measurements, units, uncertainty, solver/instrument versions, and test conditions improve traceability. The audit checks references and revision consistency; it does not open artifacts, verify their truth, or judge the adequacy of natural-language criteria.

Any board edit produces a new immutable snapshot. Reuse a prior result only when dependency/difference analysis establishes its inputs and conditions remain valid; keep the original report's revision. Relabeling an old screenshot or measurement does not create new evidence.

## Audit behavior

```sh
python scripts/pcb_knowledge.py audit --constraints examples/constraints.json --review examples/review.incomplete.json
```

| Exit | Meaning |
|---|---|
| `0` | `evidence_complete_for_declared_checks`: all declared checks have complete evidence references |
| `1` | A failure, unknown, or missing check needs work |
| `2` | Invalid schema/input, duplicate ID, mismatched revision, unsupported source, or missing evidence for a claimed pass |

The complete check set must be determined by engineering analysis. An audit exit of `0` does not establish that the set covers all risks or that SI/PI/EMC, safety, or manufacturing verification has passed.
