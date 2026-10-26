# Simulation performance playbook

## Choose the shortest useful path

Define the decision and required outputs before building a model. Ranking stiffness, predicting local peak stress, evaluating contact onset and drawing a calibration curve need different fidelity. Avoid preparing a full detailed assembly when a smaller model can answer the current screening question.

Use a staged sequence, adapting it to the task:

- **Existing evidence:** inspect current cases, solver progress and trustworthy prior results. Check input identity before reuse.
- **Cheap screen:** analytical estimate, linearized/reduced model or coarse FE model where physically justified; a small number of representative loads.
- **Coupled shortlist:** include interactions that can change ranking, such as lateral/end-moment coupling, compliant supports and contact.
- **Targeted refinement:** refine critical geometry, load regions or uncertain parameters; verify the particular metric that will drive a decision.

A simplified model should expose its omissions. Do not use scalar springs to claim detailed local stress, a rigid distributor to prove real contact load sharing, or linear scaling through contact changes or large rotations. Keep a more complete reference case when establishing whether a shortcut is reliable.

## Optimize the measured bottleneck

| Dominant cost | First useful actions | Evidence to retain |
|---|---|---|
| CAD import/preparation | Reuse validated exports; remove irrelevant cosmetic detail; preserve stiffness, contact and attachment geometry | Geometry identity, dimensions, valid solids and interfaces |
| Meshing | Reuse unchanged component meshes; transform identical meshed parts; use local size controls instead of global refinement | Mesh identity, element counts, quality and interface coverage |
| Input/contact initialization | Reuse case templates; limit contact candidates to physically relevant surfaces; eliminate duplicate or unintended interfaces | Contact definitions, initial gaps/penetration and constraints |
| Linear equation solution | Reduce unnecessary DOFs; consider justified shell/beam/submodel representations; benchmark solver/thread settings supported by the installed version | Timing, memory, displacement/reaction comparison |
| Nonlinear convergence | Inspect residual locations, cutbacks, contact switching, rigid modes and invalid elements; choose appropriate load/displacement control | Iteration history and the reason for each model change |
| Output writing | Request required fields and states; avoid full-volume fields at every internal increment when only final or selected states are needed | Output schedule and retained quantities |
| Postprocessing | Parse results once; cache arrays and summary tables; reuse interpolation/mesh topology where valid | Input/result identity and cache validation |
| Rendering/reporting | Render from cached fields; regenerate only changed figures; assemble reports from existing numerical summaries | Matching figure load state, units and source case |

Measure wall time as well as CPU time. Separate one-time preparation from repeated solve/postprocessing cost. Compare equivalent outputs and accuracy when claiming an improvement.

## Mesh and model reuse

Use a dependency manifest or equivalent checks:

- Geometry/meshing changes invalidate affected meshes, interface sets and solved results.
- Rigid transforms of repeated parts may reuse element connectivity, but positions, local axes, interfaces and clearance checks must be updated.
- Material, section, load or constraint changes may permit mesh reuse but invalidate solved fields.
- Solver/version/options changes invalidate assumptions about numerical reproducibility.
- Output-request changes may require another run only if the needed quantity cannot be recovered from retained results.
- Plot labels, colors and layout invalidate figures, not numerical solutions.

Keep expensive geometry and mesh preparation outside parameter loops when those inputs are unchanged. Reuse solver restart/factorization facilities only where supported and appropriate for that analysis; do not assume nonlinear contact states remain valid after arbitrary changes.

## Efficient sweeps and load states

Screen a few physically meaningful states first. Expand around nonlinear transitions, contact onset or a target threshold; use sparse sampling where response is smooth. More output points do not make a mesh more accurate. State when values are interpolated rather than solved.

For several preload-plus-added-load curves, construct the union of required total-load states and solve it once when history permits. Re-reference the common results to each preload afterward. Keep separate paths for history-dependent material/contact behavior.

Use displacement control when travel is the target and force is the output. For a stress threshold, bracket it with valid solved states and refine locally as needed instead of blindly sweeping the whole range at tiny increments.

Batch independent parameter cases with bounded concurrency. Benchmark a representative case with a few sensible thread/concurrency settings. Monitor RAM and disk contention; more simultaneous jobs can increase total turnaround. Avoid competing heavy render/postprocessing tasks when they materially slow an urgent solve.

## Diagnose before retrying

Read the current status and residual history before stopping a slow job. Intermediate nonconvergence can be normal. Preserve a valid run that is progressing; do not restart it just to change reporting preferences.

If an increment repeatedly cuts back or stalls, inspect the cause. Repair unsupported keywords, missing ties, conflicting constraints, rigid-body motion, bad elements or unrealistic initial contact before adding iterations. Smaller increments can improve difficult nonlinear transitions, but uniformly small steps can waste time elsewhere. Do not loosen tolerances solely to obtain a success message.

Bound trial runs and preserve diagnostic logs. Compare one purposeful change at a time when diagnosing solver behavior. Do not launch duplicate cases while a previous copy is still working.

## Postprocess once, redraw cheaply

During result extraction, save the requested scalar summaries and reusable final/selected fields in a compact array format. Cache coordinates, connectivity, surface triangles and interpolation support if repeated views need them. Tie each cache to model identity and the exact result file using hashes or suitable provenance checks. A stale cache is worse than a slow parser.

Check equilibrium, expected result states, gaps/contact and key field completeness during that pass. Build curves and reports from the saved summaries. For a terminology or styling change, redraw only the affected figures and rebuild the report; keep the solver untouched.

Before increasing fidelity, ask what remaining uncertainty could change the engineering decision. Refine that uncertainty rather than repeating every completed check or enlarging every model indiscriminately.
