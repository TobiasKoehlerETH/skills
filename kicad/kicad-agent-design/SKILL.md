---
name: kicad-agent-design
description: Lay out a KiCad board from immutable decisions, datasheets kept in the repo, and automatic checks aimed at zero violations. Use when an agent places or routes a PCB, sizes current paths, checks decoupling and return vias, or reviews an agent-produced layout.
---

# KiCad agent design workflow

Use this skill when an agent places or routes a KiCad board, or reviews a
layout an agent produced. It is the operating procedure: which inputs are
allowed to move, where every number comes from, and which checks must read
zero.

Circuit constraints for a specific interface still come from `kicad-routing`.
Ratings, derating, and footprint match come from `kicad-bom`. DRC, renders,
and fabrication files come from `kicad-pcb-review`, `kicad-export`, and
`kicad-production`.

The procedure adapts a conference slide, "Design guidelines for your Agent -
General tricks" (Switzerland Innovation / Event Hangar, 09.12.2026, slide
91). The speaker's name is not legible on the slide. This file is a workflow
for those rules, not a transcript.

## When to use it

Use it for a new layout or for a change that moves parts, copper, or
decoupling. A clean checker run is not electrical, thermal, or fabrication
sign-off. Stop and record a gap when a datasheet page, a current, a copper
thickness, or a threshold is missing. Do not fill the gap with a plausible
value.

## Project setup

Keep the board in git with the context the agent is allowed to read. The
folder layout and the decisions-log format are in
[project layout](references/project-layout.md).

- The project context file is `AGENTS.md` or `CLAUDE.md`. Either name is
  fine. It points at the decisions log, the datasheet directory, and these
  rules. Do not keep a second copy that can drift.
- `decisions/` is append-only. A committed decision is not edited to suit a
  layout that is already drawn. New information is a new entry that cites
  the entry it replaces.
- `datasheets/` holds a file for every part or vendor note the design uses.
  A manufacturer part number, pin name, pin number, voltage, or current that
  is not on one of those pages is not a fact.
- `checks/layout-rules.json` holds the thresholds and the current list. The
  distances are project choices recorded in the decisions log. This skill
  does not set a universal decoupling distance or via pitch.

## Workflow

1. Read the frozen decisions and the datasheet pages that cover this change.
   List the requirements this change is not allowed to relax. If the layout
   cannot meet one, append a decision or change the layout.
2. Copy each manufacturer part number, pin name, and pin number from a cited
   page in the repo. Check the distributor price of the chosen part against
   at least one alternative that meets the same written requirements and
   whose datasheet is also in the repo. Record currency, quantity,
   distributor, and date. Write `price unknown` when a price cannot be
   retrieved. Use `kicad-bom` before accepting a footprint or a rating. An
   expensive part is changed only by a new decision, not by a silent swap.
3. Turn each datasheet layout section into one block: the IC, the parts that
   section shows, and the copper it shows. Lock those footprints. Leave the
   capacitor where that section put it.
4. Route decoupling as IC pin, then capacitor pad, then via. The via is on
   the capacitor or farther from the pin than the capacitor. Do the same on
   the capacitor's ground pad: a ground via next to that pad.
5. Size every current path with the IPC-2221 chart fit in
   [ipc-2221.md](references/ipc-2221.md). Record current, allowed temperature
   rise, finished copper thickness, and external or internal. Then measure
   the narrowest copper of that path on the board, including pour necks.
   Use `kicad-routing`'s DC-drop helper when voltage drop matters. IPC-2221
   is not IPC-2152.
6. Put one solid ground plane on the layer under the dense component side.
   Keep that plane continuous. Place a ground via next to every signal via.
   Power vias belong to the current-path step, not to the signal-via rule.
7. Draw power copper by hand and lock the tracks and vias. Auto-route only
   the nets that `pending` lists, after that command reports `power_ready`.
   If this KiCad install has no autorouter, confirm that with
   `kicad-cli --help` and route the remaining nets by hand. Do not assume
   `pcb export dsn` exists. The same checks run either way.
8. Run DRC and the layout checker. Both exit 0, or the remaining item is
   already a decisions-log entry. DRC does not see decoupling order, return
   vias, pour necks, or an IPC-2221 width. Confirm DRC flags against
   [the pcb drc notes](../kicad-export/references/kicad_cli_command_pcb_drc.md)
   or the installed `--help` before relying on a remembered command.

```sh
kicad-cli pcb drc --format json --schematic-parity --refill-zones --output drc.json board.kicad_pcb
python scripts/check_layout_rules.py check --board board.kicad_pcb --rules checks/layout-rules.json
python scripts/check_layout_rules.py pending --board board.kicad_pcb --rules checks/layout-rules.json
python scripts/check_layout_rules.py tiles --board board.kicad_pcb --rows 2 --cols 2
```

Run the Python commands from this skill directory, with the board and rules
paths pointing at the project. Field definitions and limits are in
[checker.md](references/checker.md).

9. Review in rounds. `tiles` splits footprint origins into a grid. One pass
   covers one tile and checks every rule against that tile's parts, the
   cited datasheet pages, and the decisions log. A later pass covers the
   whole board: the ground plane, each current path, and any net that
   crosses a tile. A rule is not done because a different tile passed it.
   Repeat until `check` reports zero violations and the round notes agree.
   When `exceptions` in the JSON is not empty, confirm each cited `D-` entry
   before treating the run as clean.

## Verification

| Rule | Done when |
|---|---|
| Decisions stay put | The diff adds a decision or leaves the log untouched. |
| Context is in the repo | The context file, decisions log, and datasheets are in the project being edited. |
| Price | The log has a quote with currency, quantity, distributor, and date, or the words `price unknown`. |
| Part numbers and pinouts | Every MPN, pin name, and pin number cites a datasheet page in the repo. |
| Layout blocks | Footprints from each datasheet block are on the board and locked. |
| Decoupling order | `decoupling_distance`, `decoupling_order`, and `decoupling_ground_via` pass. |
| Current | The IPC-2221 inputs are inside the chart bounds, every track on that net is wide enough, and a zone has `narrowest_copper_mm` from a measurement. |
| Ground plane | `ground_plane` passes, and a copper render of that layer shows no slot cut to finish a route. |
| Ground via per signal via | `ground_via` passes. |
| Power copper is hand-made | `pending` reports `power_ready`, and `power_locked` passes. |
| Target zero | `kicad-cli pcb drc` and `check` both exit 0. |
| Review rounds | Every tile and one whole-board pass are recorded. |

The checker measures pad and via centers, track and arc widths, the `locked`
flag, and whether pad centers fall inside ground fill polygons. It does not
measure pour necks, clearance, impedance, or prices. Distances are center to
center. Footprint rotation follows KiCad's Y-down transform.
