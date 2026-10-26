# CAD integration

## Optional: coupled mechanical and PCB changes

Inspect current native sources and user edits; old generators can reconstruct obsolete revisions. Stage changes from protected copies or isolated variants and hash-guard publication.

Move springs, mating contacts, windows, keepouts, affected tracks/vias and CAD placements together. Preserve nets and schematic identity. A mating contact's value may name its corresponding reference, not an MPN; changing it to a spring MPN can break parity.

Update active variants sharing the stack. Do not alter unrelated variants merely because their shapes look similar. Retain physical spring/electronic footprint dimensions when resizing a board. Change locations, contours and copper deliberately instead of scaling everything.

Compare DRC errors/warnings, unconnected items and schematic parity before/after. Mechanical changes do not make an unfinished main board fabrication-ready. Regenerate BOM identification fields from the schematic; historical prices remain dated assumptions, not new quotes for a changed part.

## Observed KiCad behavior

- Isolated `KICAD_CONFIG_HOME` directories avoided DRC stalls in the observed KiCad 10 installation.
- Use the appropriate via-width overload (for example `GetWidth(F_Cu)`); the wrong overload can raise a blocking assertion dialog.
- Cast NumPy coordinates to builtin floats for bindings such as `FromMM` when needed.
- Verify board polygon/hole count and refill zones before measuring actual copper.
- Non-cardinal rotations can expose canonical footprint/library mismatch. Check the real local library and board footprint.
- STEP exports used a shared `$tempfile$.step` in the output directory: export sequentially or use separate directories.
- `--subst-models` requires matching STEP assets for custom VRML. Preserve units when converting an envelope and do not call it manufacturer CAD. Inspect logs for omitted models even after a successful export.

Derive actual mounting planes from exported solids. Nominal board thickness and copper/mounting planes differed by micrometres among stackups. Seat spring faces against intended boards and check all instances, not just one.

## SolidWorks and true-scale solids

Determine whether a dimension is driving, reference/driven, suppressed or linked through an active equation. A changed reference value or disabled equation may alter displayed numbers without changing the solid. Use actual driving parameters or native editable features. Verify sections, bounds, volumes and interfaces after edits.

Conditional Windows COM observations:

- Dynamic `Dispatch('SldWorks.Application')` worked when generated/makepy dispatch failed.
- Some zero-argument members behaved as properties. Inspect before blindly calling them.
- Null SaveAs ExportData required a `VT_DISPATCH` null variant, not Python `None`.
- STEP import used `GetImportFileData`/`LoadFile4`. Restore the prior 3D Interconnect setting if changing it for an import; leave unrelated settings alone.
- Successful rebuild/save and zero mate errors are separate checks. A reopen warning requesting regeneration was not itself proof of broken mates; rebuild/save and retain exact codes.

Check true-scale boolean intersections among springs, PCBs and surrounding parts. Identify intentional elastic seal interference separately. Do not hide/delete components to make fit pass. Clearance between selected components does not establish whole-assembly clearance. List excluded parts and existing collisions.

Distinguish native editable CAD, STEP exchange models and FEA idealizations. An idealized support reference is not a validated compliant enclosure. Check component links/mates after replacement and hashes of parts intended to remain unchanged.

## Reporting implementation

Use explicit current-case metadata. Do not overwrite historical geometry inputs or trust stale nested setup text to choose the current result. Maintain an explicit mapping from internal part IDs to physical components and report labels; names alone do not establish position or function.

Rename parts in plots, captions, tables and embedded JavaScript viewers. Use explicit UTF-8 on Windows: a cp1252 read followed by UTF-8 writing can create mojibake while code still runs. Verify Greek symbols and units visually. Regenerate scientific plots from data/code when labels change.

Validate embedded images, anchors, data links and current-case values in the completed HTML. Clearly label historical geometry. Cached final fields allow redraws without another solve.
