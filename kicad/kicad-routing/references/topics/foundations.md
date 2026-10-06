# Return paths, placement, and stackup

These rules combine the upstream routing workflow with conditional engineering guidance. Source IDs resolve through the [source map](../source-map.md); inherited review status is not a claim of new measurements. Numerical limits need the actual board, device, and fabrication conditions.

## BAS-001: Design signal and return paths together

Trace source → signal conductor → load → return structure → source. Identify actual copper, stackup, reference nets, edge/frequency content, and source/load return connections. Inspect slots, voids, islands, antipads, narrow necks, connector return pins, and isolation boundaries. Prefer routes with an explainable continuous return. Treat circuit reference, chassis, and protective earth as distinct unless the design establishes their connection.

Inspect real copper and connectivity; a screenshot labeled GND is insufficient. Missing copper/stackup data means `unknown`. Differential structures need differential- and common-mode analysis. Do not assume all DC or low-frequency return current stays directly under the signal, use a universal frequency cutoff, or split grounds merely because a board is mixed-signal.

Basis: `BOOK-003`, publisher's online chapter §7.1 (page 1/21) and §7.13 (page 13/21). Printed page numbers and image formulas were not verified upstream.

## BAS-002: Check reference transitions at every relevant layer change

Record signal layers, before/after reference copper, exact reference net IDs, actual connections, and the return structure. A signal via does not automatically provide a return transition. If reference regions belong to the same permitted net, evaluate nearby return vias and verify they connect the intended copper. Set distance/count from the structure and bandwidth, not a fixed rule.

Never join different nets, power and ground, or isolation domains with a via to “improve return”. Prefer a route/stackup that retains an appropriate reference. If a transition between reference potentials is necessary, design its coupling under the circuit and isolation constraints and verify impedance including mounting inductance. A fixed 100 nF capacitor is not a universal solution.

Basis: `BOOK-003`, online §7.14 (page 14/21), qualitative text only.

## MLA-001: Select a complete manufacturable stackup

Record copper/dielectric order, signal/reference allocation, finished copper, thickness tolerances, material/Dk/Df, solder mask, permitted vias, and the fabricator's capabilities. Determine the reference for each critical segment on both outer layers and all internal routing layers. A four-layer signal–ground–power–signal example is a candidate, not a universal template: bottom routes may reference a divided power region rather than ground.

Balance impedance, PDN cross-section, return continuity, thermal paths, escape density, cost, and mechanical thickness. Confirm realizable trace/space and via geometry with the chosen process before detailed routing. Use appropriate field solving or fabricator calculations for controlled impedance. This is a synthesis checklist, not a source of standard stackup numbers.

## MLA-002: Recheck geometry after copper fill

Zone fill changes can create or remove bottlenecks, islands, return paths, and actual connections. Inspect the filled board, including thermal spokes, neckdowns, pads, antipads, and copper around keepouts. Confirm each intended plane connection and identify isolated copper. Export/review the saved revision that will be delivered; do not use an earlier screenshot as current evidence.
