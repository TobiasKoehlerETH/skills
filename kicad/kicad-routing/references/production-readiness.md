# Production readiness within routing work

Include manufacturing and test needs during placement rather than after routing. Complete all supported design work even when hardware has not yet been built, but report the evidence stage accurately.

| Stage | Evidence and output |
|---|---|
| Design review | Current schematic/PCB, constraints, full stackup, material and process tolerances, ERC/DRC, placement/return-path checks, DFM/DFA/DFT review, calculations/models and unresolved assumptions |
| Prototype | As-built revision/BOM, bring-up and load/transient tests, relevant thermal/SI/PI/RF/EMC measurements, actual setup and acceptance limits, defects and corrective changes |
| Pilot build | Confirmed fabrication/assembly process, stencil/paste/reflow results, inspection coverage, fixture/programming/calibration and functional-test results, tracked failures and retest |
| Production release | Matched design/fabrication/BOM/process/test revisions, resolved required gates, required reliability/regulatory evidence, traceability and an authorized release decision |

Do not represent completion at one stage as completion of later stages. Design checks cannot prove environmental reliability or product certification, and a typical evaluation-board curve does not certify a changed board.

For the requested product, define a test matrix linking each risk to operating modes, acceptance limits, method/instrument, fixtures, sample plan, owner, and evidence artifact. Select relevant tests rather than applying every imaginable test to every interface. Unknown acceptance thresholds remain open inputs.

During layout, check:

- Fabricator stackup, impedance tolerance/coupon requirements, finished copper, drill/plating/aspect ratios, solder-mask registration, annular rings, edge clearances, slots, panelization, and assembly fiducials.
- Package-specific lands, exposed-pad network, paste/stencil process, via treatment, component height, reflow windows, double-sided assembly, rework access, and thermal constraints.
- Test/programming power and return, safe sequencing, calibration/observation access, probe clearances, fixture loading, and high-speed/isolation restrictions on test branches.
- Connector/card travel, simultaneous cables, mounting hardware, enclosure tolerances, heatsinks, and antenna environment in the intended assembly.

Read [manufacturing rules](topics/manufacturing-test.md) for package and process details. Bind final exports to the inspected snapshot; after any change, update affected checks and outputs. Use the user's existing manufacturing/export workflow when applicable. This routing skill does not silently replace it, order hardware, or publish a release.
