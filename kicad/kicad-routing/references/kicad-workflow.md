# KiCad placement, routing, and verification

This workflow adapts Ix Tech's domain classification, routing order, and visual feedback to the evidence model from PCB Routing Knowledge. It does not require a particular MCP server or external autorouter.

## Inspect the project and toolchain

Locate the actual `.kicad_pro`, root schematic and child sheets, PCB, local footprint/symbol libraries, and existing design rules. Preserve net IDs, reference designators, footprint associations, and approved connectivity. Check schematic-to-PCB correspondence before routing. Do not regenerate file headers, upgrade project formats, or choose new parts just to match an example.

Find `kicad-cli` on PATH or use its installed absolute path. On this installation, KiCad 10.0.5 was found at `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`; treat that as a discovery result, not a required path elsewhere. Check `version` and the relevant subcommand's `--help`. Discover Python `pcbnew` in KiCad's own runtime or use a confirmed IPC/MCP integration; importing a module into another Python installation is not proof of API compatibility.

KiCad tool names, file-format dates, IPC capabilities, CLI flags, and external router support vary by version. Do not assume `pcb export dsn` or `pcb import ses` exists: inspect local help and use an explicitly supported GUI/API export/import path if needed. Avoid overwriting the working board through an unverified bridge.

## Placement and stackup first

- Anchor board outline, holes, enclosure interfaces, connectors, and prohibited regions. Use actual screw heads, standoffs, cable overmolds, card insertion/ejection travel, and assembly tolerances. A generic M3 radius or cable pitch cannot replace the mechanical drawing.
- Check underside parts against through-hole pin protrusion, connector bodies, solder, fixtures, and daughterboards. Confirm bottom-side mirroring/orientation visually from pad numbers and connector openings; do not assume a universal rotation angle.
- Group by electrical function and complete current loops. Arrange switching stages, gate drivers, decoupling, crystals, references, RF matching, and terminations before ordinary peripherals. Prefer alignment where it improves readability, but do not force orthogonal placement at the expense of the electrical path.
- Establish a continuous appropriate reference for each critical route. Select the stackup with the fabricator, including finished copper, dielectric thickness/material, loss, mask, and tolerances. Four layers alone do not define impedance or return paths.
- For repeated channels, replicate a verified local pattern only when orientation, loading, current, reference structure, and neighboring geometry remain applicable.

## Map constraints to actual KiCad rules

Keep a mapping from constraint ID to net class/custom rule/keepout/manual check. Apply project-approved clearance, width, via, differential-pair, and length/skew limits using the installed KiCad rule interface. Verify rule priority and effective resolution on representative nets, then inspect the actual geometry. Mark requirements that KiCad cannot express for separate calculation or engineering review.

Do not turn general 3W/3H/5W spacing, fixed mil skew, mm/A tables, or per-via current anecdotes into global rules. Use exact device/interface data and stackup-specific analysis. Numerical DC-drop checks do not establish thermal ampacity.

## Routing order and method

1. Complete critical power commutation and gate-drive loops with their returns, then sensitive feedback/Kelvin sense, decoupling, crystals, RF matching, and interface termination structures.
2. Route constrained high-speed and differential groups with continuous references, sensible layer transitions, and the required electrical topology. Plan fanout and transitions before tuning length. Match only the groups and paths that the interface requires.
3. Route ordinary digital/peripheral nets with the native interactive push-and-shove router or a verified automation interface. A supported external router can complete suitable remaining nets after rules, protected geometry, and import behavior have been checked on a copy.
4. Finish PDN copper and intended reference connections, refill zones, and reassess bottlenecks and return paths. Use copper shapes where appropriate to the current path, without automatically maximizing switch-node area or violating antenna/isolation keepouts.
5. After each meaningful batch, save a recoverable revision, check connectivity and introduced violations, and inspect relevant copper layers. If automated routing cannot improve a constrained region, revisit placement/stackup instead of repeatedly drawing speculative segments.

Maintain track-to-pad connectivity, net assignments, clearance, and actual via layer pairs. A line that touches a pad in an image is not connectivity evidence. An A* demonstration or bounding-box placement solver is not a validated general KiCad router.

## Check with native reports and visual evidence

Example commands supported by the locally inspected KiCad 10.0.5 CLI:

```sh
kicad-cli sch erc --format json --output erc.json root.kicad_sch
kicad-cli pcb drc --format json --schematic-parity --refill-zones --output drc.json board.kicad_pcb
kicad-cli pcb export svg --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts --output plots/ board.kicad_pcb
kicad-cli pcb render --side top --quality high --width 2048 --height 1536 --output top.png board.kicad_pcb
kicad-cli pcb render --side bottom --quality high --width 2048 --height 1536 --output bottom.png board.kicad_pcb
```

Use full paths as necessary; in PowerShell invoke a quoted executable path with `&`. The DRC command refills zones for its analysis but does not persist them without `--save-board`. If the deliverable needs updated saved fills, refill/save deliberately in the editor or use a supported save operation, then verify that saved snapshot.

The included runner uses fresh temporary report paths and saves a uniquely named report set under `--out`. It fails on nonzero tool exit, malformed/missing reports, unknown report structure/severity, errors, unconnected items, or schematic-parity findings. Warnings are retained and counted; `--warnings-as-errors` makes them fail the gate. Review existing exclusions separately; a suppressed check is not evidence of compliance.

Inspect top/bottom component views for connector access, polarity, orientation, and collisions, and inspect actual copper/plane layers for return paths, narrow necks, isolated copper, via connections, thermal spokes, and keepouts. A 3D render cannot establish copper connectivity, impedance, or clearance through all layers.

Compare the changed board with its baseline and record remaining failures by location. Do not accept a route merely because one old violation disappeared while a different new violation appeared. An unavailable checker must never be treated as a clean report.

## OSS-003: Know what a DRC rule actually checks

The inherited reading of KiCad's track-width and differential-pair DRC providers shows that checks depend on the applicable configured constraints. A missing width constraint can mean no width check; geometric coupling checks do not calculate a complete physical channel. See `OSS-KICAD` in [sources](source-map.md). Inspect the installed implementation/help when behavior is uncertain rather than extrapolating from that pinned historical source.
