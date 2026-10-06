# Board-level coordination and conflict review

Local passes cannot be added together to prove a whole-board pass. Instantiate constraints per component, pin role, net segment, and loop, then review shared resources and simultaneous operating modes. This is an engineering coordination method, not an automatic optimizer or certification process.

For each constraint record the owner, rule/source IDs and locators, applicability conditions, inputs/units, assumptions, strength (`must`, `recommendation`, `heuristic`), dependencies, affected resources, and required evidence. Priority controls work order; it cannot lower a hard requirement. Use `unknown` for unresolved applicability and `not_applicable` only with evidence.

## Review at three levels

1. **Device and loop.** Match model/package, operating mode, and actual pin role. A buck's VIN/PGND loop, SW node, FB sense, and exposed pad require different treatment. Divide each logical path into fanout, transmission, transition, protection, and test segments while retaining the end-to-end budget. Do not give every segment the entire voltage-drop or timing allowance.
2. **Shared resources.** Build a table or graph of `shares`, `couples`, `depends_on`, `conflicts_with`, and `must_remain_separate` relationships. Potential coupling needs a source, mechanism/path, victim, operating mode, and evidence; proximity alone does not prove interference.
3. **Whole-board verification.** After execution, export the full current snapshot and recheck affected relationships under relevant simultaneous operation. Validate each hard condition with current evidence, resolve applicable conflicts, and distinguish design, simulation, prototype, and production stages.

| Shared resource | Typical conflict | Recheck |
|---|---|---|
| PDN and return | Buck pulses share impedance with ADC reference or RF decoupling | Complete supply/return paths, transients, sense and decoupling |
| Stackup/reference planes | DDR/RF routing displaces power copper or crosses a split | Impedance, reference continuity, transitions, power bottlenecks |
| Thermal copper and vias | MOSFET/PowerPAD heat spreading intrudes into crystal or antenna space | Junction/board temperature, RF/clock coupling, assembly |
| Mechanical and RF space | Connectors, shielding, batteries, or heatsinks enter antenna clearance | Exact antenna/reference design and enclosure/cable configuration |
| Isolation corridor | Protection returns, test fixtures, or mounting hardware bridge domains | All-layer copper, creepage/clearance, common-mode paths |
| Assembly | QFN and other packages need different paste volumes on one stencil | Common process window, local apertures, reflow and inspection |
| Test access | Probes create high-speed stubs or cannot reach required nodes | Coverage, fixture access, loading, return and isolation |

For each conflict record participating IDs, shared resource, hard conditions, candidate changes, needed inputs, affected checks, selection rationale, and rollback conditions. Compare candidates only after confirming hard-constraint feasibility. A shortest-route score or weighted objective cannot cancel a safety, connectivity, thermal, or other hard failure. If no feasible layout exists, revisit placement, stackup, board shape, parts, or requirements within the user's scope.

Propagate changes through dependencies: changing a reference plane can invalidate impedance, PDN, return-path, and RF analyses; changing stencil or thermal copper can invalidate assembly and thermal evidence. Reuse unaffected results only with a documented reason. Missing models, stackup, geometry, cable/enclosure conditions, or fabrication data remain unknown.

An example mixed board with a buck, ADC, 2.4 GHz radio, DDR, and isolated CAN needs joint review even when each block resembles a known reference. Unknown DDR generation or RF package prevents copying a familiar numerical rule. Plan supported portions while collecting the missing inputs.
