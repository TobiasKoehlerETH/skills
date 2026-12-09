# Project layout

Keep the agent's inputs in the same git repository as the board. A chat
transcript is not a source.

```text
project/
  AGENTS.md or CLAUDE.md    context file: where the decisions, datasheets, and rules live
  decisions/
    DECISIONS.md            append-only log
  datasheets/
    <document>.pdf          one file per part or vendor note the design relies on
  checks/
    layout-rules.json       thresholds and current list for check_layout_rules.py
  <design>.kicad_pro
  <design>.kicad_sch
  <design>.kicad_pcb
```

Use either `AGENTS.md` or `CLAUDE.md`. Point that file at this layout. Do not
keep a second copy of the decisions or the rules.

## Decisions log

A committed entry stays as it was committed. The agent does not edit it so a
layout it already drew will match. New information is a new entry.

```text
## D-004 — 2026-12-09 — Decoupling distance for the MCU 3V3 pin

Status: active
Supersedes: none
Source: datasheets/<mcu-datasheet>.pdf, page 42, figure 12

The capacitor on that pin stays within 2.0 mm, center to center, of the pin.
The via sits on the capacitor side of the pin, not between them.
The 2.0 mm figure is the project threshold, copied from that figure, not a
default from the skill.
```

Rules for an entry:

- The id is `D-` plus a number. The checker looks for `D-` when an empty
  section is explicitly waived.
- `Source` is a file in the repo and a page, or another decision id. A web
  page that is not saved in the repo is not a source yet.
- Prices, when known, include currency, quantity, distributor, and the date
  they were read. Unknown price is the words `price unknown`.
- A superseded entry stays in the file. The new entry names it. Status on the
  old entry can be updated to `superseded by D-00N` only by appending that
  fact, not by rewriting the original requirement.

## Rules file

`checks/layout-rules.json` is input to the checker, not a place to hide a
failed measurement. Thresholds are project choices and must already appear in
the decisions log before they are loosened. The field list is in
[checker.md](checker.md).

`examples/layout-rules.json` and `examples/synthetic-board.kicad_pcb` in this
skill are a synthetic pair used to show the fields and to test the script.
The distances and the 1 A / 35 µm current entry are not recommended values
and not a real part.
