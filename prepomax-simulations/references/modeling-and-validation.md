# Modeling and validation decisions

## Geometry, materials and constraints

Use the intended CAD revision. Verify dimensions, thin sections, solid count, attachment faces and coordinate transforms. A different physical part is not necessarily equivalent to changing one dimension. Label reconstructions and estimated details.

Laminates and composites may require anisotropic properties. Effective isotropic properties can support a preliminary screen when justified and recorded. Elastic modulus alone does not establish yield strength, fatigue strength or a plasticity curve.

Tie physical finite attachment faces when bonds must transfer lateral force and moments. Do not replace these with pin supports or accidentally bond an entire interface. Check every attachment face lies on the intended component and each connection has the required attachments. Zero bond thickness does not model adhesive compliance.

Distinguish a rigid load distributor, a prescribed support, unilateral contact and a compliant support. A rigid level distributor can suppress tilt. A prescribed zero-displacement support can transmit tensile reactions; unilateral unbonded contact cannot. Check reaction signs and identify omitted lift-off. Loads and supports belong on their correct physical faces. Use only necessary in-plane anchors unless the real structure is clamped.

## Fast iterative strategy

For a controlled parameter comparison, retain all other geometry, meshes, materials, loads, supports and bond assumptions. If several features change together, state them rather than attributing the outcome to one feature.

Reuse component meshes only when their geometry is unchanged. Reuse a meshed part template for rigid transforms of identical instances. Regenerate interface sets and clearances when locations change. Matching filenames are not evidence of matching geometry.

Screen at preload and full load first. Add solved states for calibration or suspected nonlinearity. Several preload curves can share the union of their required total-load states, avoiding separate overlapping sweeps. Convert F[N] = mass[g] × 9.80665 / 1000, distinguishing added and total quantities. Do not splice histories blindly with friction, plasticity, hysteresis, buckling or path-dependent contact.

Use displacement control for high prescribed travel rather than guessing forces. A single repeated component under idealized end constraints is a conditional benchmark. Multiplying its reaction by the number of components assumes equal loading and does not establish the assembled response after contact or redistribution.

Cache final displacement/stress arrays during postprocessing to avoid repeatedly parsing large FRDs for figure changes. Validate the cache against model identity and result size/time or hashes. Keep FRD authoritative. Labels and report layout never require another structural solve.

## Different metrics answer different questions

- Compression: relative movement of the component's actual two reference or attachment faces; state the averaging method.
- Platen travel: load-reference/load-face displacement, including structural compliance; it need not equal component compression.
- Local bending: fit w(x,y)=a+bx+cy on a suitable nominally planar surface and report residual peak-to-peak/location. Keep sampling/weighting consistent between cases.
- Twist: fit in-plane translation plus small rotation; do not mistake local displacement for rigid rotation.
- Load sharing: report individual reactions, group means and a defined spread/CV. max/min−1 differs from range/mean.
- Equilibrium: compare all relevant support/constraint reactions against total load.
- Gap: use relative displacement of both opposing surfaces in one coordinate system.

Geometric symmetry alone does not ensure equal loading. Attachment lever arms, structural spans, support position and lateral coupling matter. Compare plausible arrangements rather than prescribing a preferred orientation. Off-centre loads usually require unequal reactions to carry a moment unless another physical guide/path carries it.

## Stress and contact limits

Retain the peak location and stress provenance. A coarse extrapolated nodal maximum at a bend/bond/contact edge is not a mesh-converged allowable. Refine critical regions and compare force–travel, load sharing and stress sensitivity. Numerical convergence is not mesh convergence.

A requested stress threshold is not a certified yield/fatigue limit. Identify interpolation between solved states and avoid false precision. High elastic stress extrapolations need explicit plasticity/material-limit qualifications.

Never extrapolate non-contact capacitance through zero/negative gap. A nominal gap does not establish equal usable component travel: local bending, tilt and tolerances may cause earlier contact.

## Optional: capacitance from deformation

Intersect actual filled opposing copper polygons after all windows/keepouts/moves. Include holes. Do not use the PCB outline or an obsolete ideal annulus. Record whether standalone pads are excluded.

For positive air gap, C=ε₀∫dA/g(x,y). A flat check is C[pF]=8.8541878128×area[mm²]/(1000×gap[mm]). Interpolate both facing surface displacements to common overlap samples, verify coverage/minimum gap and assess spatial sampling when local curvature or near-contact dominates.

Distinguish zero-load geometric capacitance, compressed preload baseline and ΔC relative to that preload. Dielectric coatings, fringing, wiring/IC parasitics and environmental effects are separate. Predictions are not measured calibration.

## Thermal and transient structural screens

Identify where temperature is prescribed: fluid, external contact, PCB face, enclosure or ambient. A cooling fluid is an initial condition with finite heat capacity, not a permanently prescribed solid-face temperature. Put thermal contact resistance and insulating layers between the appropriate bodies. Distinguish an ambient-temperature support from a solid face actively held at that temperature.

Reuse structural geometry for the heat model when suitable, but verify energy balance, temperature bounds and interface temperature/heat-flux continuity. A condensed thermal component must conserve its interface behavior; applying its mean end temperature to a non-isothermal mating face can create artificial thermal strain. Preserve superseded models and label their limitations instead of silently replacing their evidence.

Cache thermal histories independently of structural snapshots. Select mechanical states around early response, maximum temperature differences, heating/cooling transitions and the time of interest. Reuse an initial structural state only when geometry, properties, constraints, temperature and load all match. Label interpolated curves and frozen-temperature load sweeps; they are not additional transient solves. Quasistatic mechanical snapshots cannot establish vibration settling time.

Separate changes in true load, such as evaporation, from sensor drift. Account for mass and energy consistently when material leaves the model. Compare against a reference calibration only inside its supported range; outside it, report capacitance changes or clearly labelled local-sensitivity equivalents instead of an extrapolated weight claim. Record assumed convection, contact conductance, laminate, copper construction and temperature-dependent material properties.


## Efficient cyclic-fatigue screening

For repeated elastic loading without a damage law, solve or reuse representative cycle states rather than replaying every nominal cycle. Record cycle minimum/maximum, preload, temperature history, dwell and frequency. A static stress history is not a physical endurance test or a prediction of progressive drift.

Cache stress tensors at the same material locations with input/result hashes. Do not subtract scalar von Mises maxima from different nodes to obtain alternating stress. Account for material-frame rotation when geometry changes, and check intermediate states before treating endpoint tensors as a proportional cycle. Compare stress invariants with the source output after any tensor transformation.

Use a fatigue criterion and S-N or strain-life data appropriate to the actual material condition, product thickness, surface, manufacturing process, temperature and stress ratio. Mean-stress corrections are assumptions, not material data. If a defensible fatigue curve is unavailable, report stress amplitude and conditional required fatigue strength; leave predicted life and pass/fail unset. A generic high-cycle value or static stress threshold is not a qualified thin-part allowable.

Refine the critical region only after the coarse screen identifies a meaningful decision. Bond ties do not qualify solder/adhesive fatigue. Distinguish mechanical cycling at a fixed thermal profile from repeated heating and cooling; the latter requires the relevant history and a validated damage/acceleration model. Keep prototype endurance checks separate from numerical convergence and material-life claims.
