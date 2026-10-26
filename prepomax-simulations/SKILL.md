---
name: prepomax-simulations
description: Accelerate PrePoMax and CalculiX structural simulation workflows through coarse screening, mesh and result reuse, efficient load sweeps, bottleneck diagnosis, targeted refinement, and cached postprocessing. Use to reduce simulation turnaround while retaining the checks needed for reliable results.
---

# Faster PrePoMax simulations

Prioritize the fastest defensible route to the user's engineering decision. Measure where time goes, avoid repeated work, and increase fidelity only where it can change that decision. Keep this workflow independent of a particular project, geometry, material, load range or machine.

## Default approach

1. **Recover existing work.** Inspect completed and running cases before launching anything. Reuse verified results when their inputs match. Do not restart a valid long-running job merely because a conversation resumed.
2. **Find the bottleneck.** Separate CAD preparation, meshing, input/contact setup, equation solution, output writing, parsing and rendering. Record elapsed time, model size, iteration/cutback counts and output volume. Optimize the costly stage rather than guessing.
3. **Screen cheaply.** Start with the smallest physically useful model, a coarse mesh and only the load states needed to rank candidates. Preserve load paths, constraints and relevant coupling. Give preliminary results promptly and label their limits.
4. **Reuse unchanged work.** Reuse valid component/board meshes and repeated-part templates. Use shared total-load states for compatible preload curves. Keep solver outputs and derived caches tied to their exact inputs.
5. **Refine the shortlist.** Spend mesh density, additional load states and detailed contact/material modeling on promising or uncertain cases. Stop broad screening once the requested decision is supported; refine only metrics requiring stronger evidence.
6. **Postprocess once.** Extract requested quantities once, cache reusable fields and summaries, then generate figures/reports from those caches. A label, color or layout change never requires another structural solve.

Read [Performance playbook](references/performance-playbook.md) when planning or diagnosing a run. For native import/save/result review, use [PrePoMax workflow](references/prepomax-workflow.md). Read [Modeling and validation](references/modeling-and-validation.md) for physical assumptions or derived quantities, and [CAD integration](references/cad-pcb-integration.md) only when transferring CAD or PCB geometry.

## Rules for efficient reuse

Track geometry, mesh settings, units, materials, sections, constraints, contacts, loads, solver version/options and output requests. Mesh reuse does not imply result reuse: material or load changes may preserve a mesh but invalidate solved fields. A matching filename is not a cache key.

Keep distinct cases in separate directories and preserve source projects. Before saving in PrePoMax, verify the active document and full path; use a task-owned Save As destination for new work. Never overwrite an unrelated project to save setup time.

Avoid duplicate jobs and uncontrolled parallelism. Benchmark thread count and concurrent jobs against actual CPU, RAM and I/O capacity. Do not assume more threads or more simultaneous cases are faster.

## Cheap checks before expensive refinement

Check solver completion, expected steps/frames, equilibrium, attachment coverage, rigid modes and contact/gap plausibility. Do not relax convergence tolerances simply to make a failing model finish. Numerical completion, mesh convergence and physical validation are different claims.

The read-only helper checks completion evidence:

```text
python scripts/check_ccx_job.py PATH/TO/CASE/job --require-fields DISP STRESS FORC
```

Set `--expected-steps`, `--expected-frames` and `--expected-final-time` from the actual case when known. Request only fields the job was configured to write. The helper does not prove physical validity or exclude stale outputs without run provenance.

Report preliminary versus refined results, assumptions that affect the decision, timing improvements actually measured, and unresolved limitations. Do not claim a speedup without a comparable timing measurement or trade accuracy away without making the modeling change explicit.
