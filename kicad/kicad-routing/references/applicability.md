# Select rules by device, pin, net, and segment

Do not infer final routing from a board name such as “2.4G”, a device category such as “wireless chip”, or a whole-board classification. Establish the current target's facts before screening sources. 2.4 GHz is a frequency; 4G/LTE is a communication technology. Different protocols can occupy nearby bands, while the same band can involve different chips, packages, modulation, power levels, and antennas.

## RF-001: Check frequency band, protocol, model, and package separately

- **Inputs:** Exact device model/package, pin function, actual RF path/net, operating-frequency range in Hz, protocol/PHY and configuration, reference-design/stackup revision, and matching/filter/PA/LNA/antenna implementation. Use the BOM and netlist to locate devices and pins. Prove band and PHY from device documentation and design configuration rather than project names.
- **Action:** Compare silicon capabilities, system operating band, actual protocol, and board structure independently. Bind every rule to a specific target. Do not reuse one set of constraints for the same chip's RF, ADC, supply, and crystal pins. Do not transfer matching values or geometry limits across bands/protocols/packages. Shared return-path physics can provide a general analysis starting point.
- **Reviewed evidence:** `DATASHEET-TI-CC2652R`, SWRS207J pp.1–2 (protocol, package, applications), p.11 §8.9 (2360–2500 MHz RF frequency); `DATASHEET-TI-CC1310`, SWRS181D pp.1–2 and p.16 §5.5 (multiple bands, including 861–1054 MHz). Both belong to one vendor's wireless platform, but support different RF paths and protocols.
- **Criterion:** Target facts match the reviewed source's applicability conditions without conflicting device capabilities. Missing model/frequency/protocol/package evidence remains unknown. Silicon band support does not prove regional transmission permission or product radio certification.
- **Boundary:** This rule supports source selection only. The complete datasheets were not reviewed, and this rule does not establish matching values, antenna dimensions, RF width, or transmit-power settings. The CC1310 catalog entry represents only one reviewed band; excluding that entry does not prove the device lacks other bands.

## Two screening stages, followed by board coordination

1. **Machine candidate screening.** `select_rules.py` compares explicit conditions in the [catalog](applicability-catalog.json). Results are `candidate` (declared conditions match), `excluded` (a supported known conflict), or `needs_input` (missing fact/provenance). It does not access the network, guess models, or fill missing parameters.
2. **Engineering applicability review.** Read the actual source sections and check exact model/suffix/revision, pin, package, reference design, stackup, operating conditions, and exceptions. A candidate match is neither final applicability nor DRC success and does not authorize copying values. Research uncataloged rules using the same standard, explicitly noting that no machine-screening entry exists.
3. **Joint board review.** Follow the [board contract](board-review-contract.md) to combine constraints in a shared power, reference-structure, thermal, isolation, RF, and fabrication conflict graph. One target's candidate result cannot become another target's fact. Resolve conflicts through design changes or additional evidence, not majority voting among rules.

## Fact and target granularity

A `target_id` should identify the component instance, pin/net, and route segment, such as `U1:RF_P-to-matching`, `U1:VDDS-to-decoupling`, or `U2:FB-to-divider`. A complete net must satisfy source, receiver, load, and intervening-device requirements. Fanouts, trunks, stubs, connectors, and layer transitions can have different constraints. Board-level safety, manufacturing, and mechanical requirements remain applicable and cannot be overridden by local recommendations.

Every fact needs `value` and `provenance.artifact/locator`.

| Scope | Example facts |
|---|---|
| Revision | board_revision; BOM, netlist, device-document, and package-drawing revisions |
| Target | component_ref, device_model, package, net_id, net_role, pin/segment, source/load |
| Operation | technology, frequency_hz, fastest edge, current waveform, thermal/drop/noise/timing budgets |
| Geometry | stackup_revision, neighboring reference nets, actual copper, return and isolation domains |
| Specialized | reference_design_revision, antenna_implementation, topology, termination, fabrication/assembly process |

The selector checks values and provenance fields. It does not open source files or prove facts true. The caller must extract/verify facts and bind the target to an immutable project snapshot. A stackup ID alone does not establish a correct stackup; engineering review still needs its parameters.

## CLI and condition language

```sh
python scripts/select_rules.py --profile examples/applicability/rf-2g4.json
python scripts/select_rules.py --profile examples/applicability/adc-same-board.json
python scripts/select_rules.py --profile examples/applicability/rf-unknown.json
```

Use exact normalized values: `eq` means equality, `in` means scalar membership in a list, `contains_any` means list intersection, and `range_within` requires the entire actual frequency range to fall inside the declared range. Frequency units must be Hz; GHz is not silently treated as Hz. Values without provenance are not known facts. Missing values and mismatches are reported separately. A known mismatch takes exclusion precedence even when other fields are unknown.

All three profiles are **synthetic demonstrations**, not verified real boards. The first selects the CC2652R RF candidate and excludes the CC1310 upper-band candidate. The second cannot inherit U1's RF requirements merely because it belongs to the same synthetic board. The third contains only band information and must request device/protocol facts. See the [example notes](../examples/README.md).

The initial catalog does not cover every engineering rule, vendor, RF chip, 4G/5G module, or interface. With no LTE entry, it cannot claim automatic LTE applicability validation. Obtain the actual module/RF design documents and add a verified entry, updating catalog, sources, tests, and rules together. Do not invent unknown protocol values.
