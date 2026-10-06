# Design complexity levels

The upstream three-stage workflow targets beginners completing a first simple board, but circuit risks differ substantially. Classification defines automation boundaries; it does not establish that the electrical design is correct. In this merged skill, KiCad supplies the execution stage.

## Levels

| Level | Suitable scope | Default action |
|---|---|---|
| `beginner_simple` | Low-speed MCU, one supply, two layers or conventional four layers; LEDs, buttons, UART, I2C, SPI, low-speed ADC, basic USB/UART conversion; no mains, RF, or insulation-safety requirements | The complete schematic → PCB constraints → KiCad execution workflow is suitable, with ERC, DRC, engineering inspection, and prototype verification |
| `intermediate` | Multiple supplies, CAN/RS-485, high-speed USB, faster SPI, tighter analog accuracy, more complex cooling or connector protection | Produce candidate designs and local constraints; experienced review must confirm critical power, return-path, timing, protection, and manufacturing conditions |
| `advanced_manual_review` | High-speed memory, strict impedance/timing, RF/antennas, complex switching supplies, high current, thermal design, isolation, long-cable EMC | Produce evidence lists, risks, and constraints requiring confirmation; do not represent automated execution alone as a completed engineering verification |
| `unsupported_without_specialist_input` | Mains/high voltage, functional safety, safety-critical medical/automotive work, unknown insulation distances, powerful motor stages, conflicting information, or unavailable exact package data | Hold the affected conclusion or operation pending specialist input, device data, and a validation plan; continue unrelated lower-risk portions |

## Classification rules

Use the design request, exact device data, schematic semantics, and manufacturing conditions, not net names. At least `intermediate` applies to multiple-supply sequencing, CAN/RS-485 transceivers, high-speed USB, edge requirements beyond slow GPIO, tight analog accuracy, significant heat sources, or external long cables.

At least `advanced_manual_review` applies to DDR/LPDDR, SerDes, RF or antennas, controlled impedance, complex switching supplies, high-current stages, isolation, or an EMC certification target.

Use `unsupported_without_specialist_input` for mains/high voltage, safety distances, functional safety, or unresolved source conflicts when clear specialist input is absent. Classify the board by its highest-risk subsystem; a majority of slow nets cannot cancel one high-risk subsystem.

## Required result

Record the level, triggers, and traceable evidence in the design intent, PCB constraint package, and KiCad execution plan. When limiting automation, still deliver confirmed simple portions, with affected interfaces, nets, regions, and unresolved issues identified. Passing ERC/DRC, successful API calls, or generated rule files cannot lower the complexity level.
