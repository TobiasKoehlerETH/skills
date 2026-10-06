# Analog, decoupling, clocks, and EMC

Check source → coupling path → victim against the actual noise budget. Geometry review identifies risks but cannot replace system measurements. See the [source map](../source-map.md) for source scope and historical review status.

## ANA-001: Determine grounding from current paths and device requirements

Inspect ADC/DAC/analog ground instructions, digital transient currents, accuracy budget, multicard connections, and chassis relationships. Partition placement and return currents before deciding whether any ground split or single-point connection is needed. AGND/DGND names alone do not mandate two planes. Define the return path for every crossing and check shared impedance, necks, islands, and connection points.

Basis: `VENDOR-ADI-MT031` pp.4–8,10–14; `VENDOR-ADI-MT095` pp.3–4. These discuss different architectures, not one universally optimal grounding scheme.

## ANA-002: Check the full decoupling loop

Use device requirements, dynamic load/noise budget, capacitance under DC bias, ESR/ESL, package, vias, and reference geometry. Minimize mounting and shared return inductance for the relevant pin–capacitor–return loop, and provide bulk energy for lower frequencies as required. Inspect actual connections rather than component-center distance. Parallel capacitor values can create resonances; total capacitance alone does not establish broadband performance.

Basis: `VENDOR-ADI-MT101` pp.1–7; `VENDOR-TI-SWRA640` p.19 §§4.5–4.7 for its wireless devices. Do not force a universal 100 nF-per-chip recipe, multidecade capacitor bank, or fixed 2 mm distance.

## ANA-003: Check ferrites and LC filters at operating bias

Consider frequency-dependent impedance, DC bias, current rating, voltage drop, source/load impedance, capacitor mounting models, regulator stability, and load transients. Evaluate resonance and damping rather than automatically inserting ferrites into every analog/RF supply. A single impedance number at 100 MHz is insufficient evidence.

Basis: `VENDOR-ADI-MT101` pp.2,7 and `VENDOR-ADI-MT095` pp.6–7. Their example values are explanatory, not part-selection defaults.

## ANA-004: Identify coupling mechanisms before choosing spacing

Record source dv/dt/di/dt and spectrum, victim impedance/bandwidth/noise limit, parallel length, overlap, reference paths, cables, and shielding. Address shared impedance, electric coupling, magnetic coupling, or radiation specifically. Estimates `i = C_mutual × dv/dt` and `v = M × di/dt` require justified mutual parameters. Narrowing every ADC trace or spacing everything a fixed number of millimeters is not a substitute for a noise budget.

Basis: `VENDOR-ADI-MT095` pp.2–7; `VENDOR-ADI-MT031` pp.10–11 for clock jitter. Filtering and shielding may affect useful bandwidth, noise, bias, or linearity.

## ANA-005: Apply crystal rules to the exact MCU and crystal

Use the MCU/package guide, crystal CL/ESR/drive rating, load-capacitance/parasitic budget, environment, and start-up requirements. Keep the oscillator and return loop compact; review test-point loading, nearby switching, guards, local reference copper, and cleanliness. Follow the exact device's local ground/guard guidance without generalizing it into a whole-board split. Plan start-up margin and frequency checks with a probe that does not materially load the oscillator.

Basis: `VENDOR-ST-AN2867` pp.45–51 §§7.1–7.4; `VENDOR-TI-SWRA640` p.19 §4.6. A “likely to pass” drawing is not measured EMC evidence.

## ANA-006: Include enclosure and cable returns in interface filtering

Define signal ground, chassis, protective earth, isolation domains, cable-shield termination, connector shell, and filter/protection return. Check the actual high-frequency connection to the enclosure and its mechanical contact. Neither one-end nor both-end shield termination is universal; consider frequency, ground potential, safety, and the product architecture together.

Basis: `VENDOR-WE-ANP139` pp.3–7,9–10. Its experimental setup and caption inconsistencies preclude copying attenuation values or universal shield rules.

## ANA-007: Keep reset and programming functions compatible

Check exact device pin multiplexing, pull-ups, RC/protection, reset switch discharge, and programmer/debugger requirements. A filter or clamp appropriate for reset may obstruct a shared programming or clock function. Preserve programming access, power sequencing, and probe/fixture effects.

Basis: `VENDOR-MICROCHIP-AN2519` pp.1–8,12,17; limited to the listed AVR/programmer context, not all MCUs.
