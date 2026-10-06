# Provenance and curation decisions

Created on 2026-10-03 as one English-language skill named `kicad-routing` at the user's request. The intended installation is `C:\Code\skills\kicad\kicad-routing`. This is a curated synthesis of useful workflows and engineering knowledge, not an unchanged repository merge.

## Inputs and licenses

| Upstream | Pinned revision | Contribution |
|---|---|---|
| [IxTechCrypto/kicad-skills](https://github.com/IxTechCrypto/kicad-skills) | `b6b2e242341c2017228f5081d2cfea15c62e2edf` | KiCad domain classification, placement/routing order, visual feedback, native checking, and mechanical/manufacturing inspection concepts |
| [dh118713-oss/pcb-routing-knowledge](https://github.com/dh118713-oss/pcb-routing-knowledge) | `13a9cee427fd5f247e0ebfde1cbc3524ac9e634c` | Source/applicability model, conditional routing rules, shared-resource review, evidence contracts, calculation boundaries, source records, schemas, selector/audit scripts, and their tests |

Both upstream projects use MIT licenses. Retained notices: [Ix Tech](../licenses/IxTechCrypto-MIT.txt) and [Li Jizhou and contributors](../licenses/pcb-routing-knowledge-MIT.txt). Li Jizhou's name is transliterated into English from the original copyright notice. Those notices apply to the respective adapted material. Cited publications, standards, libraries, and hardware designs retain their own rights; no complete third-party publication is included.

Ix Tech also credits PCB Runner, Phil Salmony/Altium Academy, KiCad and its MCP ecosystem, Andrew Klofas's `kicad-happy`, and KiStack for prior routing and automation ideas. Those are upstream acknowledgments, not a claim that their complete content or measurements were independently reviewed for this skill. Its [original attribution](https://github.com/IxTechCrypto/kicad-skills/blob/b6b2e242341c2017228f5081d2cfea15c62e2edf/ATTRIBUTION.md) preserves the detailed credits.

## What was selected and changed

- Replaced multiple entry points with one skill and focused references; translated and rewrote retained Chinese guidance and source summaries into English.
- Combined practical KiCad execution with source-specific engineering constraints. Preserved the distinction between a candidate rule, actual applicability, geometry, simulation, measurement, and production evidence.
- Retained 29 relevant source records, 11 applicability entries, JSON contracts, three runnable applicability examples, a deliberately incomplete review example, the offline source/selector/DC-drop/audit helpers, and their behavioral tests.
- Retained the strongest guidance for return paths/stackup, switching loops, current sensing, power/thermal paths, analog/EMC, crystals, controlled impedance, high-speed/RF, DDR/buses/isolation, footprint/assembly, and production-test planning.
- Rewrote the KiCad check runner to use fresh report paths, inspect all ERC sheets, recognize KiCad 10's `schematic_parity` field, preserve warnings and exclusions, reject missing/malformed reports and failed processes, and keep report sets separately. It refills zones in memory without saving the input board.

## What was deliberately omitted

- Duplicate skill manifests, installers targeting unrelated AI clients, repository issue templates/changelogs, mandatory design-interview loops, animations, shopping/catalog tools, and benchmark marketing.
- Board-specific routing synthesizers, hard-coded project paths, a prototype A* router, and a bounding-box placer represented as a universal router. The new skill uses the actual available KiCad execution interface.
- Fixed part mandates, generic via-current/trace-width tables, universal spacing/skew/antenna/connector dimensions, and footprint/paste recipes presented as requirements for all boards.
- The calculator labeled IPC-2152 despite implementing a legacy empirical trace-area formula and extending it to vias. The retained DC calculator explicitly reports only the voltage-drop lower bound.
- Broad bibliographies and research case collections that are not needed for the curated workflow. Historical source checking dates were not refreshed, and source review statuses were not promoted.

## Validation and limits

Run from the skill folder:

```sh
python -m pip install -r requirements.txt
python scripts/validate_repository.py
python -m unittest discover -s tests -v
```

The repository validator checks metadata, references, source/rule links, schemas, English-language coverage, and Python syntax. Tests exercise applicability isolation, missing/mismatched facts, DC calculation scope, schema/evidence handling, stale revisions, later-sheet ERC errors, native DRC parity/connectivity, warning policy, and failed/missing/stale report behavior.

Creation-time results: 44 behavioral tests passed (the original 35 retained tests and 9 native-checker regression tests); repository and skill-creator metadata validation passed with no errors. The package contains 29 source records, 43 source-linked rules, 2 architecture checklists, and 11 applicability entries. No Chinese text remains in the delivered text files.

The installed KiCad 10.0.5 CLI help was inspected during creation. Native ERC and DRC passed on a disposable empty schematic and a board with a valid outline. A separate fixture with no corresponding schematic correctly produced a tool error when KiCad skipped parity despite returning zero. These are tool-integration smoke tests, not tests of actual routing or user hardware. Passing these checks validates the skill's packaging and tested tool behavior, not arbitrary automatic routing, simulation, or fabricated hardware.
