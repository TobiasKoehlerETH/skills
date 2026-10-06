# Scope of calculation tools

## DC-001: DC-drop lower bound for a uniform conductor

For a uniform rectangular conductor of length L, width w, finished thickness t, and resistivity ρ:

`R = ρ L / (w t)`; `ΔV = I R`; `P = I²R`.

For an allowed drop ΔV_max, `w_min = ρ L I / (t ΔV_max)`.

This follows directly from a resistance model. It is **not an ampacity formula fitted to IPC-2152 curves**. The resistivity definition is supported by `HANDBOOK-NBS100`, [NBS Handbook 100](https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf), printed p.40 (PDF p.46). The upstream research reviewed the text and page image. Supply resistivity explicitly; do not silently assume copper temperature or quality. Resistivity must correspond to the conductor material and design temperature. Heating changes resistance, but this tool does not solve thermal coupling. The entered length covers only that conductor; budget the supply and return paths separately rather than omitting half the loop.

Printed p.3 (PDF p.9, visually checked upstream) gives standard annealed copper volume resistivity at 20°C as 1.7241 μΩ·cm, or 1.7241×10⁻⁸ Ω·m. The 1.724×10⁻⁸ value below is a demonstration approximation, not a measured property of arbitrary PCB foil. A 20°C ambient does not establish a 20°C energized conductor. Record material, finished copper thickness, conductor temperature, resistivity, and its source. Without them, report a conditional result.

```sh
python scripts/pcb_knowledge.py dc-budget --current-a 2 --length-mm 100 --copper-um 35 --drop-mv 100 --rho-ohm-m 1.724e-8 --width-mm 1
```

This synthetic example uses demonstration material data. It produces a width lower bound of approximately 0.9851 mm. At 1 mm width, drop is about 98.51 mV and loss about 0.1970 W. **These results do not mean that a 1 mm trace can continuously carry 2 A within an allowed temperature rise.**

### Conditions and checks

- Use explicit SI-derived units and finished copper thickness in μm, rather than an ambiguous “1 oz”.
- State supply/load measurement endpoints, one-way versus complete-loop scope, and steady-state versus transient drop budgets. This tool calculates resistance-related DC drop, not dynamic L·di/dt, regulator-loop behavior, or capacitor response.
- The model applies to uniform segments. Model neckdowns, pads, vias, and contacts separately and add series drops.
- Parallel copper does not necessarily share current uniformly; do not allocate current simply by area. Skin/proximity effects and switching waveforms need separate analysis.
- Short pad-exit neckdowns spread heat differently from long uniform traces. Neither ignore them nor assign the same thermal conclusion mechanically.
- A numerical result is not a recommended final trace width. Thermal analysis, fabrication limits/tolerances, reliability, and mechanical requirements still apply.
- The knowledge toolkit has no field solver, IPC-2152 thermal solver, creepage table, or EMC compliance checker.

