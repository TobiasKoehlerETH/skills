# Agent notes

## To-do

- [x] Add `kicad/kicad-agent-design` and list it in `kicad/kicad-skills.md`.
- [x] Keep the checker runnable without KiCad; cover the synthetic board with unit tests.
- [ ] `kicad-routing` is still missing from `kicad/kicad-skills.md`. That predates this skill. Add it only if the index is meant to list every folder.

## Design decisions

- The skill is an operating procedure for an agent doing KiCad layout: append-only decisions, datasheets in the repo, rigid datasheet blocks, decoupling order, IPC-2221 then a measurement, one ground plane, a ground via beside each signal via, hand-made locked power copper, and review tiles. Electrical rules stay in `kicad-routing`.
- The checker parses `.kicad_pcb` s-expressions. `pcbnew` is not installed here, and `kicad-cli` has no command for these geometric rules. DRC stays a separate `kicad-cli pcb drc` step, with flags taken from `kicad-export`.
- Pad rotation uses KiCad `RotatePoint`: Y down, positive angle counterclockwise. Back-side footprints are not mirrored again.
- IPC-2221 uses `I = k * ΔT^0.44 * A^0.725` with `k = 0.048` external and `k = 0.024` internal. Thickness is an input in micrometres. Chart-range misses fail `check` and are only reported by `ipc2221`.
- The synthetic board and rules under `examples/` are fixtures. They are not a real part and not recommended dimensions.
- Source line: conference slide "Design guidelines for your Agent - General tricks", Switzerland Innovation / Event Hangar, 09.12.2026, slide 91. Speaker name on the photo is not legible.

## Handoff

Run tests from `kicad/kicad-agent-design`:

```sh
python3 -m unittest discover -s tests -v
```

`check` exits 0 on `examples/synthetic-board.kicad_pcb` with `examples/layout-rules.json`. Exit 1 is a layout violation. Exit 2 is an unreadable board or rules file. Zone necks are not measured; `narrowest_copper_mm` is a human measurement. A ground-fill pass does not prove the plane has no slots.
