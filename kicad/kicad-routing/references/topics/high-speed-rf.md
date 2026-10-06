# High-speed channels, RF, and low-power radios

Assess edge rate and electrical length, not clock frequency alone. Use complete channel and stackup information. See the [source map](../source-map.md); interface specification and exact device guide control numerical values.

## HS-001: Derive impedance from the real cross-section

Establish protocol/version, device/package, single-ended/differential target and tolerance, finished copper, dielectric/material/Dk/Df, mask, adjacent copper, and bandwidth. Use an appropriate solver and fabricator stackup to derive width/gap, then check fanout, pads, and connectors. Not every differential pair is 100 Ω, and not every short RF matching connection should be forced into a uniform 50 Ω trace.

Basis: `VENDOR-TI-SLLA414` pp.3–5 §§2,3.1; `VENDOR-TI-SWRA640` p.20 §§4.10–4.11. The high-speed guide's protocol summaries are not the protocol standards.

## HS-002: Maintain the actual reference through transitions

Project every critical segment onto relevant reference copper. Check slots, edges, antipads, plane gaps, and each layer transition; coordinate signal and same-domain return vias. Different reference nets or isolation domains need an explicit circuit decision, not an automatic bridge or capacitor. Missing plane geometry means `unknown`.

Basis: `VENDOR-TI-SLLA414` pp.6–11 §§3.4–3.5 and `VENDOR-TI-SWRA640` p.19 §4.7; also [BAS-002](foundations.md#bas-002-check-reference-transitions-at-every-relevant-layer-change). No universal stitching distance is inherited.

## HS-003: Match electrical skew and surroundings

Identify pairs and timing groups, intra-pair/inter-group budgets, package/connector delay, layers, transitions, and fanout. Reduce asymmetric reference environments and unnecessary uncoupling. Tune only required paths, accounting for propagation and serpentine self-coupling. Equal millimeters do not guarantee equal delay; unrelated TX and RX channels do not automatically need equal total length.

Basis: `VENDOR-TI-SLLA414` p.5 §3.3, pp.12–13 §§4.1–4.3, p.18 §4.9. No blanket 5 mil skew or 3W/5W spacing rule applies.

## HS-004: Include vias, stubs, pads, and test branches in the channel

Track used/unused via barrel, antipads, pads, AC coupling, ESD devices, connectors, and test structures. Evaluate reflection, loss, and mode conversion with bandwidth-appropriate models. Back-drilling/blind vias require a demonstrated need and achievable process tolerances. Do not remove essential test access blindly or void reference copper beneath pads without checking the return path.

Basis: `VENDOR-TI-SLLA414` pp.15–20 §§4.5–4.10. Its stub/antipad dimensions are examples, not universal thresholds.

## HS-005: Put protection on the actual entry path

Inspect connector → protection → protected device, the discharge return, and coupling between unprotected/protected copper. Prefer the intended flow-through pad arrangement and a compact allowed return. Include signal loading and the proper ordering of chokes, protection, and coupling capacitors. Do not discharge through a precision reference or bridge an isolation boundary.

Basis: `VENDOR-TI-SLLA414` pp.21–22 §§4.13–4.14; `VENDOR-ADI-MT095` pp.2–4. Device compliance is not whole-product ESD/EMC evidence.

## HS-006: Preserve the RF reference design's electrical structure

Match chip/package, band/protocol, power, reference-design revision, matching-part packages, layer spacing, return copper, antenna, enclosure, battery, and cables. Record geometry differences and evaluate parasitics/EM response; retune when changes matter. An intentionally lengthened path may already be part of the matching solution, so “shorter is always better” is false. Antenna keepouts and ground treatment come from the exact antenna/module design, not a blanket all-layer clearance radius.

Basis: `VENDOR-TI-SWRA640` pp.15–20 §§4.1–4.11, especially §§4.3,4.11. Verify with suitable S-parameters, VNA/RF measurements, and stated conditions rather than copying schematic values alone. A zero-via preference is not a prohibition on all validated RF transitions.

## HS-007: Evaluate common-mode filters as full channel elements

Use the exact part/port assignment and mixed-mode S-parameters. Inspect `Sdd21`, `Scc21`, mode conversion, loss, and eye/error performance with actual channel, equalization, fixtures, and de-embedding. Keep positive attenuation values distinct from signed S-parameter dB. More common-mode attenuation does not automatically improve the differential channel.

Basis: `VENDOR-WE-ANP093` p.6,pp.8–11. Different parts respond differently to ground/via layouts; fixture imbalance and inconsistent rankings prevent a universal geometry rule.

## OSS-001: Select the exact rendered device guide

For Espressif or other conditional documentation, resolve device target, package/module variant, and guide revision. Shared source includes may contain mutually exclusive chip rules. Read the rendered target guide before applying crystal, supply, or RF constraints. Basis: `OSS-ESPRESSIF`, pinned `docs/en/pcb-layout-design.rst` sections listed in the source record.

For low-power radios, also budget regulator quiescent current, pull-ups, dividers, LEDs, protection leakage, powered-off pin paths, and environmental leakage using actual modes and temperature. Routing cannot repair an incorrect sleep-current budget. Do not inherit a universal battery/solar architecture or standby target from an example product.
