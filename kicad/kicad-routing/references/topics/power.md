# Power, switching loops, sensing, and heat

Use actual current waveforms, finished copper, topology, geometry, and thermal conditions. DRC and connectivity do not establish power integrity. Source locators below refer to PDF pages unless stated otherwise; see the [source map](../source-map.md).

## PWR-001: Identify switching-state loops before placement

Build on/off current paths; their difference identifies the commutation loop. For the integrated buck examples, place the high-frequency input capacitor and VIN/PGND loop first. For the boost example, prioritize the pulsed output-capacitor loop. Route the complete forward and return loop, including pads, vias, and neckdowns. If placement is the problem, change placement rather than routing longer detours. Do not transfer a buck's placement order to every topology or invent a universal loop-area limit.

Basis: `VENDOR-TI-SLYT614` pp.1–3, Steps 1–5; `VENDOR-TI-SLVA773` pp.1–7, Steps 1–5.

## PWR-002: Balance switch-node copper against thermal and coupling needs

Identify SW/BST copper, branches, transitions, and overlap with feedback, sensing, clocks, or interfaces. Reduce unnecessary high-dv/dt area while meeting current, thermal, package, and fabrication needs; maintain a compact power loop and nearby return. Determine snubber need/values from the device, model, or measurement, then minimize its loop. Neither “SW must never use vias” nor “smaller copper is always better” is universal.

Basis: `VENDOR-TI-SLYT614` pp.2–4; `VENDOR-TI-SLVA773` pp.2–3; `VENDOR-TI-SNVA803` pp.1–2. The latter's dimensions and waveform improvements apply to its specific LM5146-Q1 experiment, not system EMC approval.

## PWR-003: Preserve the specified feedback and quiet-return endpoints

Route FB/VOS/COMP from the device-specified sensing location; keep high-impedance nodes compact and away from SW, inductors, and gate drive. Implement the actual AGND/PGND requirement without putting avoidable power-current drop in the sense return. Inspect copper/pad endpoints and shared branches; a VOUT or GND name does not prove Kelvin sensing. Do not choose the furthest load or split the entire ground plane unless the controller/system requires it.

Basis: `VENDOR-TI-SLYT614` pp.2–3, VOS/Steps 4–5; `VENDOR-TI-SLVA773` pp.5–7; `VENDOR-TI-SNVA021` p.2 §§2–4.

## PWR-004: Route gate drive with its source return

Identify driver, gate resistor, MOSFET package, source/Kelvin-source pin, bootstrap/charge-pump components, peak gate current, and switching speed. Minimize the driver–gate–source–driver loop and unwanted shared source inductance; keep high-side gate and its source/SW reference coordinated. Inspect complete paths and switching waveforms or extracted parasitics where needed. Connectivity alone cannot establish immunity to false turn-on.

Basis: `VENDOR-TI-SLVA959` p.16 §4, pp.19–24 §§5–6; `VENDOR-TI-SNVA803` p.2 Fig.3. No fixed gate width is inherited.

## PWR-005: Sense shunt voltage at the actual Kelvin points

Identify the shunt's power and sense terminals, amplifier input range, filtering, and error budget. Run separate sense paths from the prescribed shunt locations, with similar surroundings and noise exposure. Place filtering according to the amplifier guide. Check shared extra resistance and common-mode transients; arbitrary connections to the same-named power net are not equivalent. A paired sense route is not automatically a 100 Ω transmission line and does not necessarily need serpentine matching.

Basis: `VENDOR-TI-SLVA959` pp.30–34 §§7.1–7.9, including net ties, input filtering, and Kelvin geometry.

## PWR-006: Size every current-path bottleneck using project conditions

Require DC/RMS/peak current and duration, finished copper, inner/outer layer, length and allowed drop, ambient/cooling/temperature rise, finished via drill and plating, pads, connector contacts, and thermal-model applicability. Evaluate the complete supply and return path, not only the widest visible pour. Parallel planes or vias need plausible current sharing and actual connections. Preserve units, assumptions, margin, and model/measurement evidence.

The [DC calculator](../calculation-notes.md) estimates voltage drop only. Conflicting historical per-ampere trace/via heuristics are not a thermal model, even when one appears conservative. Basis: `VENDOR-TI-SNVA021` p.2 §5, `VENDOR-TI-SLVA773` p.2, `VENDOR-TI-SLYT614` p.3, and the load/cooling/stackup conditions in `VENDOR-TI-SNVU591` pp.6–7,19,23.

## PWR-007: Review the complete thermal path

Model losses and junction → package → solder/pad → copper/vias → board/environment paths with actual copper, material limits, enclosure, airflow, and neighboring heat sources. Check board temperature independently from semiconductor junction temperature. More copper can have diminishing benefit and may conflict with RF or switch-node needs. Datasheet thermal resistance multiplied by power does not validate an arbitrary board.

Basis: `VENDOR-NEXPERIA-AN90003` pp.2–4,10–14,21–23; `VENDOR-TI-SNVU591` pp.7,19,23. Preserve the original simulation/test conditions; example via count or area is not a general requirement.

## Input protection and repeated power channels

Inspect connector/contact loss, cable transients, reverse polarity, inrush, fusing, and protection return within the user's design scope. Choose parts from actual voltage/current/transient/fault requirements; do not force a specific XT60, TVS, eFuse, or blanket PPTC prohibition. A clamp must be assessed at relevant surge current and coordinated with upstream protection. Reuse repeated power layouts only after checking per-section loading and cumulative supply/return drop.
