# Footprints, assembly, and test access

Derive footprint and process choices from the exact device's current drawing and actual fabricator/assembler capabilities. Retain separate copper, mask, and paste geometry. The sources below cover selected TI QFN/SON and PowerPAD processes; their examples are not universal IPC acceptance limits. See the [source map](../source-map.md) and [production checklist](../production-readiness.md).

## MFG-001: Verify lands, mask, and finish with tolerances

Confirm ordering code/package, pin numbering/orientation, body/pad tolerance, exposed-pad size and net, pin-1 underside metal, copper etch, mask registration/bridge, surface finish, placement, and stencil capability. Recheck substitutes even when they share a nominal package name and body size. Inspect all-layer keepouts against the actual package drawing. A parametric footprint generator is a starting point, not proof of compliance.

Basis: `VENDOR-TI-SLUA271` pp.5–9 §§3.1–3.7; `VENDOR-TI-SLMA002` pp.4–7 §§2.2–2.3. NSMD perimeter lands and a solder-mask-defined center pad can coexist; example pad dimensions do not generalize.

## MFG-002: Coordinate exposed-pad electrical, thermal, and solder needs

Verify the exposed-pad net rather than assuming ground. Trace its solder/copper/via/plane thermal path using actual losses, layer stack, finished hole/plating, and process. Coordinate filling, plugging, capping, and tenting with assembly to manage solder loss, trapped gas, and voiding. These processes are not interchangeable. Direct thermal connections may be required on a specific path; that does not forbid thermal relief everywhere.

Basis: `VENDOR-TI-SLUA271` pp.7–8 §3.4; `VENDOR-TI-SLMA002` pp.2,4–5,8–10,12. Their via dimensions, pitches, counts, and treatments are conditional. Verify actual thermal and solder results, not just via quantity.

## MFG-003: Design paste volume and release for the whole assembly

Consider land geometry, stencil thickness/apertures, area/aspect ratios, paste composition and release, device standoff, and other packages on the board. Use windowing when appropriate to the exact process; assess center/perimeter solder balance to avoid floating, opens, bridging, or inadequate thermal contact. Distinguish printed coverage, final wetted area, and void fraction with explicit denominators.

Basis: `VENDOR-TI-SLUA271` pp.10–12 §§4.1–4.4 and `VENDOR-TI-SLMA002` pp.11–12 §§2.5,3.1. A QFN 50–70% printed-coverage example and a PowerPAD 1:1 aperture example refer to different processes. Neither averaging them nor forcing a universal 60% grid is justified.

## MFG-004: Validate the actual thermal and mechanical process

Record device moisture sensitivity, allowed temperature and reflow cycles, paste profile, board mass/copper, double-sided sequence, cleaning/residue, rework, depaneling, fixtures, and board flex. Measure actual critical solder-joint temperatures across the board; oven settings are not joint measurements. Qualify cleaning and drying for sensitive nodes and low-standoff parts.

Basis: `VENDOR-TI-SLUA271` p.4,p.9,pp.10,13–14; `VENDOR-TI-SLMA002` pp.13–15. Classification temperatures, example ramp rates, and reflow-count statements cannot be applied to arbitrary parts. “No-clean” is not universal evidence that residues are harmless.

## MFG-005: Use appropriate evidence for hidden solder joints

Choose inspection to detect relevant bridges, missing solder, voids, and actual connections. Record sample/revision, images, equipment settings, criteria, and measured areas; use X-ray, electrical/thermal checks, or failure analysis as needed. Good side appearance does not prove a bottom joint; absence of a visible fillet is not automatically failure for every package. Total void fraction alone does not establish heat transfer or lifetime.

Basis: `VENDOR-TI-SLUA271` p.11,pp.14–15 §5.4 and `VENDOR-TI-SLMA002` p.12 §3.1. Their historical acceptance examples and device terminology do not replace current product requirements or wettable-flank guidance.

## MFG-006: Reserve test access and freeze revisions from pilot evidence

Map power, return, programming, calibration, and required observations to reachable pads/connectors/fixtures. Include contact clearances, sequencing, loading, high-speed stub limits, and isolation. Do not add a test point to every net regardless of channel impact. Verify the actual board/process combination in pilot assembly; record faults, fixes, retest, and test coverage.

Bind PCB/fabrication files, BOM, footprint library, stencil/paste/reflow process, test program, and sample evidence to explicit revisions. The process-validation basis is `VENDOR-TI-SLUA271` pp.3–4,13–15 and `VENDOR-TI-SLMA002` p.12 §3.1; test-access mapping and revision control are engineering synthesis, not a claimed complete ICT/FCT standard. Unknown production evidence permits a design-stage result, not a mass-production approval.
