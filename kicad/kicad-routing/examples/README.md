# Runnable synthetic examples

These examples are fixtures, not measurements or verified board designs. Run commands from the skill root. All profile values are synthetic facts declared in the corresponding JSON file; their locators reference this explanation and the target/field name.

## Synthetic requirements

`synthetic-demo-r1` is paired with `synthetic-schematic-r1` and `synthetic-constraints-r1`. It assumes a beginner-level MCU design solely to demonstrate the contract.

- DEMO-REQ-01 requires VCC segments of at least 0.5 mm for this fixture only.
- DEMO-REQ-02 requires review of the complete CLK reference-conductor continuity.

## Synthetic observations

`segment-17` is defined to be 0.3 mm wide, so `vcc-width` fails. No reference copper is supplied, so `return-path` is unknown. The audit returns `needs_changes` and exit code `1`; that is the expected result.

```sh
python scripts/pcb_knowledge.py audit --constraints examples/constraints.json --review examples/review.incomplete.json
```

For a real board, replace the inputs with immutable project revisions, applicable sourced criteria, and inspected current evidence. Do not just change statuses to pass or rename old evidence revisions.

## Applicability profiles

- `applicability/rf-2g4.json`: synthetic CC2652R, RGZ-VQFN48, BLE, 2402–2480 MHz, with declared reference/stackup/antenna facts. The CC2652R entry is a candidate and the CC1310 upper-sub-1-GHz entry is excluded. Synthetic reference IDs do not prove those designs were read.
- `applicability/adc-same-board.json`: an ADC target on the same synthetic board. It cannot inherit another device's RF facts or rules.
- `applicability/rf-unknown.json`: only RF role, board revision, and a 2.4 GHz range. Missing model/package/protocol facts produce `needs_input` rather than guessed applicability.

```sh
python scripts/select_rules.py --profile examples/applicability/rf-2g4.json
python scripts/select_rules.py --profile examples/applicability/adc-same-board.json
python scripts/select_rules.py --profile examples/applicability/rf-unknown.json
```

A machine candidate still needs engineering source/applicability review and actual geometry evidence.
