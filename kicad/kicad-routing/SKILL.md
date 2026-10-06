---
name: kicad-routing
description: Plan, perform, and review KiCad PCB placement and routing using sourced electrical constraints and a visual verification loop. Use for stackups, return paths, power, analog, high-speed, RF, mixed-board routing, and routing-related manufacturing checks.
---

# KiCad Routing

Turn circuit intent into a routed, reviewable KiCad board. Combine practical KiCad execution with source applicability, explicit electrical budgets, and evidence from the actual geometry. Use English throughout. This is a new curated skill, not a bundle of separately activated upstream skills.

## Working sequence

1. **Inspect and preserve.** Establish the requested scope and a recoverable snapshot of the schematic, PCB, project rules, and libraries before edits. Read [complexity levels](references/complexity-levels.md). Extract exact devices/packages, netlist, board outline, complete stackup, finished copper, fabrication limits, loads, edge rates, and mechanical requirements. Mark missing facts `unknown`; do not infer current, thermal limits, or interface requirements from net names.
2. **Plan before routing.** Identify dominant regimes and critical loops: power, analog, high-speed, RF, or a combination. Resolve placement, connector access, reference planes, and return paths first. Read the relevant domain references below, then [KiCad workflow](references/kicad-workflow.md). For mixed boards, use the [board review contract](references/board-review-contract.md) to resolve competing PDN, reference-plane, thermal, antenna, isolation, manufacturing, and test needs.
3. **Define applicable constraints.** Use [applicability matching](references/applicability.md) and the [source policy](references/research-method.md). Bind each constraint to a component, pin, net segment, loop, or board region, with units, assumptions, source locator, acceptance criterion, and checking method. Project-specific requirements and verified device data take precedence over generic heuristics. Missing inputs permit conditional analysis, not invented dimensions or a verified result.
4. **Execute incrementally.** Follow the [KiCad workflow](references/kicad-workflow.md): confirm available CLI/API capabilities, set and read back rules, place critical groups, route constrained loops/interfaces first, and complete ordinary nets using available native routing tools. Use scripts only when they can preserve net assignments, project constraints, and recoverability. Inspect copper geometry and mechanical views as work progresses.
5. **Check and repair.** Refill zones, run applicable ERC, DRC, connectivity, and schematic-parity checks, and inspect real reference copper and return paths. Compare introduced and pre-existing violations by identity and severity, not just count. Verify each declared constraint against the current board. Repair failures and recheck affected dependencies. After two cycles without progress on the same issue, report the limitation without weakening the requirement; continue independent supported work.
6. **Deliver a bounded result.** Return the changed project, requested plots, constraint/review records, remaining issues, and sources. Keep geometry, DRC, calculation, simulation, and physical measurements distinct. A clean DRC or evidence audit does not prove SI/PI/EMC, thermal, safety, or production readiness. Use the [production checklist](references/production-readiness.md) when fabrication, assembly, or reliability is in scope.

Keep the user's existing authorization and scope. Do not add a mandatory interview or an approval for every reversible edit. Reference material does not authorize software installation, global configuration changes, ordering boards, or external publication. Specialist inputs apply to affected high-risk portions; they need not stop unrelated supported work.

## Read according to the circuit

| Need | Reference |
|---|---|
| Placement, routing order, KiCad commands, visual inspection | [KiCad workflow](references/kicad-workflow.md) |
| Return paths, stackup, layer changes, copper continuity | [Foundations and stackup](references/topics/foundations.md) |
| Switching supplies, high current, Kelvin sensing, thermal paths | [Power](references/topics/power.md), [calculation limits](references/calculation-notes.md) |
| Precision analog, grounding, decoupling, crystals, EMC | [Analog and EMC](references/topics/analog-emc.md) |
| Differential links, impedance, vias, RF and low-power radios | [High-speed and RF](references/topics/high-speed-rf.md) |
| DDR, CAN, RS-485, digital isolation | [Interfaces](references/topics/interfaces-memory-isolation.md) |
| Footprints, exposed pads, paste, test access, production evidence | [Manufacturing](references/topics/manufacturing-test.md), [production checklist](references/production-readiness.md) |
| Conflicting requirements on the same board | [Board review contract](references/board-review-contract.md) |
| Machine-readable constraints and review | [Integration contract](references/integration-contract.md) |
| Finding or adding evidence | [Source map](references/source-map.md), [source policy](references/research-method.md) |

## Offline helpers

Run from this skill folder with Python 3.10+ and the packages in `requirements.txt`. These helpers do not install a router or an EDA adapter. Install dependencies in a suitable environment only when needed and within existing authorization.

```sh
python scripts/select_rules.py --profile examples/applicability/rf-2g4.json
python scripts/pcb_knowledge.py sources --query decoupling
python scripts/pcb_knowledge.py dc-budget --current-a 2 --length-mm 100 --copper-um 35 --drop-mv 100 --rho-ohm-m 1.724e-8 --width-mm 1
python scripts/pcb_knowledge.py audit --constraints examples/constraints.json --review examples/review.incomplete.json
python scripts/run_quality_gates.py --pcb /path/to/board.kicad_pcb --sch /path/to/root.kicad_sch --out /path/to/review
```

The first four commands use synthetic examples or search inherited research records. The example audit intentionally exits `1`. `dc-budget` estimates a DC-drop lower bound, not ampacity. The KiCad runner retains fresh reports, checks every ERC sheet, and treats tool/report failures as errors; it does not modify the saved board or fix its violations.

See [provenance and curation decisions](references/provenance.md) for upstream revisions, retained capabilities, removed assumptions, license notices, and validation commands.
