# Memory, external buses, and isolation

Apply these checks to the exact interface generation, controller/transceiver, package, topology, medium, and operating conditions. The inherited sources cover TI KeyStone DDR3, classic CAN, RS-485, and selected digital isolators; they do not define all modern interface standards. Source IDs resolve in the [source map](../source-map.md).

## INT-001: Define the complete interface first

Record protocol/version, models/errata, fastest edges, I/O levels, ranks/nodes, topology, stackup, terminations/protection, package/connector/cable, and timing/noise budget. Distinguish logical protocol, electrical layer, and physical medium. Map the whole transmit-to-receive path; unknown sections remain unknown. RS-485 is an electrical layer, and a digital isolator does not itself guarantee protocol timing.

Basis: `VENDOR-TI-SPRABI1` p.6 §4,pp.9–10 §4.7; `VENDOR-TI-SLLA272` pp.1–3; `VENDOR-TI-SLLA270` pp.5–11; `VENDOR-TI-SLLA284` p.8 §3.1.

## INT-002: Match DDR topology to devices and training

Confirm generation, rank/width, discrete/module organization, controller and memory models, ODT, leveling, and group assignments. Place devices and route address/command/control/clock/data according to the applicable topology and load order. Check actual branches and ranks, not only lengths. Do not impose fly-by on all DDR, assume arbitrary pin swaps, or transfer KeyStone DDR3 values to DDR4/5/LPDDR.

Basis: `VENDOR-TI-SPRABI1` pp.3–4 §3.1,pp.14–20 §§6.2–6.3.1.

## INT-003: Review DDR delay by group and segment

Map DQ/DM to their DQS lane, DQS and CK pairs, and address/control relationships to clock. Check per-load/per-segment paths, package delay, propagation, references, via structures, and stubs. Equal endpoint length or via count alone cannot establish timing. Report geometry-only results when electrical delay inputs are absent.

Basis: `VENDOR-TI-SPRABI1` pp.15–20 §6.3.1, Tables 6-2 through 6-6. Its impedances, mil skew, stub lengths, and via counts are platform-specific; incomplete wording is not a license to invent missing numbers.

## INT-004: Verify terminations, ODT, VTT, and VREF jointly

Check read/write direction, ranks, drive strength/ODT modes, termination location, stub geometry, actual parasitics, and VTT/VREF supply behavior. For an applicable fly-by design, external termination belongs at the prescribed line end. Any omission needs device-guide permission and complete model evidence. Do not substitute ground or an arbitrary unbuffered divider for a loaded termination supply.

Basis: `VENDOR-TI-SPRABI1` pp.14–15 §6.2 and pp.9–10 §4.7. No universal resistor value, VTT circuit, or maximum termination distance is implied.

## INT-005: Budget RS-485 stubs and terminations from the actual medium

Identify duplex mode, fastest edge, node/unit loading, trunk, PCB and cable stubs, impedance/propagation, connectors, failsafe bias, protection, and common-mode limits. Put terminations at the intended physical ends, not at every node. Include PCB length in each stub budget and examine removable-node states. Verify reflections and settling before sampling, total bias/termination loading, and common-mode margin.

Basis: `VENDOR-TI-SLLA272` pp.1–5 §§3–9. Its 120 Ω and one-tenth-edge examples are conditional design guidance, not a universal board cross-section or millimeter limit.

## INT-006: Review CAN topology, node capacitance, and round-trip delay

Include controller timing/clock tolerance, transceiver/isolator delay, cable propagation, trunk/stubs, node spacing/capacitance, terminations, chokes, connectors, and protection. Check worst-node timing, sample/resynchronization budget, disconnected-node termination loss, and asymmetry introduced by protection. Split termination requires the actual resistor/capacitor/return model.

Basis: `VENDOR-TI-SLLA270` pp.5–11 §§4.1–4.11, a 2008 classic high-speed CAN guide. Its 120 Ω, 0.3 m, and 4.7 nF examples do not establish CAN FD/XL requirements; obtain current device/interface evidence for those cases.

## INT-007: Decide external-bus reference, shielding, and isolation together

Trace remote supplies, signal reference, chassis/protective earth, cable shield, surge/ESD returns, and isolation power. Check expected ground offset/common-mode transients and every possible bridge: copper, mounting hardware, shields, debug cables, and fixtures. Do not automatically short grounds, add a cross-isolation capacitor, or select one-ended/two-ended shielding without the system requirements.

Basis: `VENDOR-TI-SLLA272` pp.6–7 §11; `VENDOR-TI-SLLA270` pp.6,10; `VENDOR-TI-SLLA284` pp.7–8. Older pigtail or single-point examples are not universal high-frequency shielding rules.

## INT-008: Enforce isolation across layers and mechanical conductors

Establish working/transient/surge voltage, insulation category, applicable product requirements, pollution, material/CTI, altitude, package/lands, slots/coating, and fabrication tolerances. Measure creepage along surfaces and clearance through air separately; inspect all copper layers, pads/vias, mask openings, screws, heatsinks, shields, and contamination paths. Missing geometry or applicable clauses means `unknown`.

Basis: `VENDOR-TI-SLLA284` p.8 §3.1,pp.10–11 §§4.2–4.3. The application note is not a full safety standard; a slot example does not supply universal distances or necessarily improve air clearance.

## INT-009: Maintain local return, decoupling, and timing on each isolation side

Within each domain, keep local power/return loops compact and references continuous, with same-domain return transitions where needed. Check channel delay/skew, CMTI, supply transients, edges, and load in the complete interface timing budget. Never connect the two grounds to satisfy a return-path heuristic. CMTI, withstand voltage, working voltage, and propagation delay are different specifications.

Basis: `VENDOR-TI-SLLA284` p.8,pp.10–18 §§4.2,4.4–4.8. Its layer count, spacing, via count, and impedances remain conditional examples.

## INT-010: Report what each interface check actually establishes

Separate input completeness, connectivity/geometry, channel models, board measurements, and system tests. Select applicable SI/PI, timing/eye/error, worst-node communication, ESD/EMC, transient, or insulation tests with operating conditions and limits. Ordinary communication success or DRC cannot substitute for the missing evidence.

This evidence-reporting rule is an engineering synthesis supported by the verification context of `VENDOR-TI-SPRABI1` p.6 §4.1,pp.14–15 §6.2; `VENDOR-TI-SLLA272` pp.3–7; `VENDOR-TI-SLLA270` pp.9–11; `VENDOR-TI-SLLA284` pp.8,10–18. Those documents are not complete test standards for every interface.
