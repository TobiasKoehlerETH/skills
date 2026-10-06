# Source applicability and evidence policy

The [source map](source-map.md) contains a curated subset of upstream research records. `checked_on` and `access_status` describe the upstream authors' historical review, not a new reading or physical test performed while creating this skill. Preserve the original date; confirm the applicable revision and actual source sections when using them on a project.

| Status | Permitted interpretation |
|---|---|
| `unverified` | A lead exists; it is not engineering evidence |
| `metadata_verified` | Publisher/title/revision information was checked; `supports` must be empty |
| `partial_content_reviewed` | Only the listed sections/previews were reviewed; conclusions are limited to those sections |
| `content_reviewed` | The registered technical content was read in context; this still does not imply independent reproduction |

Use original manufacturers, standards bodies, publishers, interface organizations, journals, or lawful author copies. Preserve URLs, revisions, authors, verified DOI/ISBN, precise pages/sections, conditions, and limitations. Multiple reposts of one paper are not independent evidence. A title, abstract, contents page, or unavailable full text cannot supply unseen numerical rules. Do not promote a source's review status merely because it was copied here.

## Resolve conflicts by applicability

First establish project requirements, applicable product requirements, fabrication constraints, and exact device/errata/interface revisions. Compare differing assumptions: package, stackup, material, waveform, edge, load, geometry, bandwidth, termination, environmental and process conditions. A newer general guide does not automatically override an exact device requirement, and a conservative-looking heuristic is not thermal or safety validation.

For remaining options, use applicable physics, models, simulations, and measurements. Record the conflict, chosen approach, rejected option, rationale, and unresolved evidence. Pause only conclusions dependent on missing critical inputs; continue independent supported work. Never change sources merely to conceal a physical contradiction.

## Adding a rule or case

A rule needs an ID, problem, applicability/exclusions, required inputs and units, action, checking method, acceptance criterion, source locator, limits, and revision history. Numerical limits additionally need derivation/table conditions, unit conversions, tolerance, interpolation limits, and margin. Do not turn “place near the pin” into an invented distance.

Keep rule strength separate from evidence maturity. `must` is an applicable hard constraint; `recommendation` is conditional optimization; `heuristic` can rank candidates but cannot create a hard DRC threshold. Evidence may be candidate, reviewed, independently checked, or project-validated. Each promotion needs evidence. A geometric pass does not automatically establish a project measurement.

External experiments remain “the authors report”, with sample, method, material, stackup, environment, frequency, baseline, and uncertainty. For local measurements, record immutable design/model revisions, instrument or solver version, fixture, calibration, probe loading/bandwidth, load/environment, threshold, raw data, and failures. Separate geometry, DRC, simulation, prototype measurements, and product compliance tests.

Retain failures and counterexamples. Revisit rules after errata, standards/interface changes, fabrication changes, or contrary results. Do not automatically refresh `checked_on` or claim that historical standard metadata establishes current compliance. This skill does not redistribute books, paid standards, or complete paper PDFs; summaries are original and sources retain their licenses.
