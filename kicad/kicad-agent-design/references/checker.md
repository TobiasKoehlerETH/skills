# Layout checker

`scripts/check_layout_rules.py` reads a `.kicad_pcb` file and a rules JSON
file. It prints JSON and does not modify the board. It does not import
`pcbnew`. KiCad's CLI has no flag for these geometric rules; DRC stays a
separate command. The s-expression forms it accepts are the ones in KiCad's
board file format: `(net N)`, `(net N "NAME")`, and the later `(net "NAME")`,
plus a bare `locked` token or `(locked yes)`.

Run it from this skill directory:

```sh
python scripts/check_layout_rules.py ipc2221 --current-a 3 --temp-rise-c 10 --copper-um 35 --external
python scripts/check_layout_rules.py check --board board.kicad_pcb --rules checks/layout-rules.json
python scripts/check_layout_rules.py pending --board board.kicad_pcb --rules checks/layout-rules.json
python scripts/check_layout_rules.py tiles --board board.kicad_pcb --rows 2 --cols 2
```

Exit codes for `check`: `0` when every result is a pass, `1` when any result
is a fail, `2` when the board or the rules file cannot be read. `ipc2221`
exits `2` only for a non-positive or non-numeric input. `pending` exits `1`
when hand-made power copper is missing or unlocked. `tiles` only groups
footprint origins; it does not judge the layout.

## Rules fields

Required:

| Field | Meaning |
|---|---|
| `ground_nets` | Exact net names treated as ground. `GND` does not match `gnd`. |
| `ground_layer` | Canonical layer of the plane under the dense side, such as `B.Cu` or `In1.Cu`. |
| `dense_side` | Footprint layer of the dense side, `F.Cu` or `B.Cu`. |
| `decoupling_max_mm` | Maximum center distance from the IC pad to the capacitor pad on that net. |
| `via_after_cap_max_mm` | Maximum center distance from the capacitor pad to its via. |
| `ground_via_max_mm` | Maximum center distance from a signal via to a ground via. |
| `decoupling` | List of `{ic, pin, capacitor}`. `pin` is the pad number as drawn. |
| `currents` | List of `{net, current_a, temp_rise_c, copper_um, external}`. `external` is a JSON boolean. |

Optional:

| Field | Meaning |
|---|---|
| `narrowest_copper_mm` | On a current entry. Required when a zone carries that net. The value is a measurement you made; the script does not compute a pour neck. |
| `blocks` | Extra reference designators that must be locked, in addition to every IC and capacitor named in `decoupling`. |
| `decoupling_exception` | Used only when `decoupling` is empty and the board has no `U`, `IC`, or `C` designator followed by digits. Must contain a `D-` decision id. |
| `currents_exception` | Used only when `currents` is empty. Must contain a `D-` decision id. A non-empty `exceptions` array in the report still has to be confirmed against the decisions log. |
| `ground_cover_exclude_refs` | Footprints left out of the ground-fill pad test. A typo excludes nothing. |

Unknown keys are ignored so a `notes` string can ride along. A missing
required key is an input error, not a layout pass.

The synthetic pair under `examples/` is one valid file. Copy the keys, then
replace every threshold from the decisions log.

## What each result is

- `decoupling_distance` — capacitor pad on the IC pin's net, center to center.
- `decoupling_order` — nearest via on that net is within `via_after_cap_max_mm` of the capacitor pad, and it is not closer to the IC pin than the capacitor is (0.01 mm tolerance). An in-pad via passes. A via between the pin and the capacitor fails.
- `decoupling_ground_via` — the capacitor's other net is a declared ground net, and a ground via is within `via_after_cap_max_mm` of that pad.
- `block_locked` — each block footprint has KiCad's `locked` flag.
- `current_chart_range` — the IPC-2221 inputs sit inside the chart bounds in [ipc-2221.md](ipc-2221.md).
- `current_layer` — `external: true` is a failure when that net has a track, arc, or zone on any layer other than `F.Cu` or `B.Cu`. `external: false` is the more conservative constant and is allowed on outer copper.
- `current_width` — every track and arc on the net is at least the calculated width. A recorded `narrowest_copper_mm` below the calculation also fails.
- `current_unmeasured` — a zone on the net has no `narrowest_copper_mm`.
- `power_locked` — tracks, arcs, and vias on each current net are locked. Zone lock is not read.
- `ground_via` — every via that is not on a ground net and not on a declared current net has a ground via within `ground_via_max_mm`.
- `ground_plane` — every netted pad center on `dense_side` lies inside some `filled_polygon` of a ground zone on `ground_layer`. An unfilled zone fails. Pad centers can all pass while a slot remains between them.
- `section_decoupling` / `section_currents` — an empty list is a failure, with the exception rules above.

`pending` is the gate before an autorouter. It refuses to call the power nets
ready while a current net has unlocked tracks or vias, or no copper at all.
`autorouter_nets` is the set of pad nets that are not ground, not a declared
current, and have neither a track, an arc, nor a zone. A net with one stray
segment is omitted. That list is not connectivity. Use `kicad-cli pcb drc`
for unconnected items, and confirm the installed flags against
[the pcb drc notes](../../kicad-export/references/kicad_cli_command_pcb_drc.md)
or `kicad-cli pcb drc --help`.

`tiles` splits footprint origins into equal row and column bins. A footprint
on the maximum edge goes in the last bin. Give each tile to one review pass,
then do one pass over the whole board for planes and current paths.

## Tests

From this skill directory:

```sh
python -m unittest discover -s tests -v
```

The tests use the synthetic board. They do not need KiCad.
