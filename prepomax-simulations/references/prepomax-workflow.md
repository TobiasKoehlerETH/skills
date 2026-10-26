# PrePoMax and CalculiX workflow

## File ownership and native review

Treat PMX as the native editable project, INP as solver input, and FRD as field results. DAT contains requested printed quantities; STA/CVG/logs provide progress evidence. FRD alone does not establish the original geometry, contacts or modeling rationale.

1. Observe the active project and full path. A title alone can be ambiguous.
2. Back up an existing native file outside the intended output filename. Never use an unrelated open project as a scratch destination.
3. Import an externally generated INP into a new task-owned project using the installed version's controls; open its matching FRD for results. If unsupported keywords are reported, preserve the authoritative deck and do not claim the GUI reproduces those features.
4. Use Save As with an explicit absolute PMX destination when a native project is needed. Verify the actual saved file and retained document path. A cancelled Save As may leave the old file active.
5. Before solving a re-exported imported model, compare its materials, ties, contact, equations, loads, steps and sets with the authoritative deck. A plausible mesh view is insufficient.

If app automation is stopped, stop app input. Continue non-UI work only within remaining authorization; do not use another automation route to defeat the stop. State when a project/result could not be opened and supply exact paths.

## Building a native model from CAD

Use the installed version's tree and dialogs rather than assuming pixel positions or old menu names. Import STEP parts at their intended assembly coordinates, then inspect part count, dimensions and mounting faces. Create named sets/surfaces for physical attachments, contact interfaces, loading and support before boundary conditions depend on them.

Create/refine the mesh and inspect thin sections, bends and attachment faces. Choose suitable solid, shell or beam elements and verify resolution in thin sections for the quantities of interest. Assign material and solid section to every meshed part. Verify the actual assignments, not just the existence of a material card.

Define ties only on intended bonded faces and contact on faces that may separate/touch. Add the physical support, minimal rigid-mode anchors and load distribution. Choose an analysis step appropriate to the loading and physics; enable geometric nonlinearity when finite rotations/deformations matter and document the elastic/plastic material choice. Request displacement, reaction force and stress output (U, RF, S in the solver deck). Establish preload before added load and verify the exported CLOAD/boundary definitions. Save the task-owned project, run its case, inspect messages/status, then select the correct completed result step. Changing display units or deformation scale is a review action, not a new simulation.

## Units and result views

CalculiX does not automatically convert physical units. Geometry in mm and force in N imply stress/modulus in N/mm² = MPa. Convert reported lengths consistently: 1 mm equals 1000 µm. An undefined GUI unit system can label existing numbers incorrectly; do not rescale the data to repair a label.

Select the frame using actual load metadata. Step 1 may already contain preload; a filename describing a load does not prove the displayed frame represents that load.

- Inspect undeformed geometry, then deformation factor 1. Record any exaggerated factor used to reveal bending.
- Show displacement and von Mises stress separately; isolate the relevant spring/part set.
- State extrapolation and averaging choices. Smoothed nodal maxima differ from integration-point stresses.
- Include units and legible legends; identify independent panel color scales.
- Apparent intersections with exaggerated deformation are not evidence of physical penetration. Check original CAD, true-scale displaced coordinates and contact output.

## Running and diagnosing a job

Discover the installed solver/version locally rather than assuming a download path. Invoke a job stem in a case-specific directory, capturing stdout/stderr and exit code. Concurrent cases need separate outputs.

Set thread limits in the child environment. Benchmark thread count against actual hardware, memory and workload. Multiple large jobs can reduce throughput; avoid oversubscription and duplicate launches against the same files.

After exit, verify final step/time and complete result blocks in addition to “Job finished”. Use fresh outputs or run provenance to exclude stale results. `check_ccx_job.py` reports completion evidence and returns nonzero if specified expectations fail. It does not validate a mesh or physical model.

Intermediate Newton iterations often print “no convergence” before succeeding. Diagnose repeated cutbacks, stalled increments, singular systems, unmatched ties, rigid modes and invalid elements separately. Preserve failed cases before changing their models.

Validate contact formulation and keyword compatibility against the installed solver version. Do not treat a formulation that helped one model as universally preferable. Diagnose surface definitions, mesh mismatch, initial penetration, constraints and penalty settings before changing formulations; unsupported combinations need correction, not more iterations.
