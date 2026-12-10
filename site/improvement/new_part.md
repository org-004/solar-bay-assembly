# What a new module or tracker would cost to bring to a passing design

**Estimate from analogous changes, inference dollars only, not measured.** No new module or tracker has been brought in. Each figure is the inference spend, from org's ledger, of runs that re-derived the design after a change of what the cell must handle; which runs count, and how a new part maps to those changes, is ours (`site/improvement/analogues.csv`, sha256 `7cd1c943dbeb`). Written by `python3 site/improvement/new_part.py` from the tree at commit [`a60c4b5+uncommitted`](https://github.com/org-004/solar-bay-assembly/commit/a60c4b5+uncommitted) (the newest change to the registry, the scorecards or the ledger) and the ledger export of commit [`ac2ec8d`](https://github.com/org-004/solar-bay-assembly/commit/ac2ec8d) (runs ended to 2026-12-09 09:59 UTC). No number is typed by hand; `python3 site/improvement/new_part.py --check` fails when this page differs from what the tree gives.

A **passing design** is a chosen version of the cell whose scorecard passes every gate. An **analogue** is a change of what the cell must handle after which the design was derived again, from the first run that responded to the commit where a passing chosen version existed again.

## The estimate

| New part | Analogues it maps to | Inference $ low / central / high | Engineer-hours low / central / high | Wall hours low / central / high |
|---|---|---|---|---|
| A new module of the same kind (framed, crystalline) | bay, rail | $33 / $59 / $358 | 8.3 / 10.5 / 99.6 | 29.5 / 34.9 / 42.1 |
| A new tracker (single-axis, torque tube on piles) | rover, bay, rail | $47 / $105 / $398 | 9.7 / 20.2 / 109.5 | 28.1 / 63.0 / 71.4 |

- **Low**: the costliest single analogue the part maps to, counting its needed runs (the part's changes done in one pass cost at least that).
- **Central**: the analogues the part maps to, one after the other, each counting its needed runs and their share of the manager's turns.
- **High**: every run of the machine programs (rover-cell, field-placement, layout-gen) started in those analogues' windows, each run once, with all their manager turns over the windows; wall hours run until the last of those runs ended.

A new module of the same kind (framed, crystalline): low is bay; central bay + rail; high bay | rail, 44 runs.
A new tracker (single-axis, torque tube on piles): low is rover; central rover + bay + rail; high rover | bay | rail, 51 runs.

## Not counted

- **The makers' approval**: the project's rail and blind rivets lie outside every tracker's UL 3703 listing and every module maker's mounting list; no source prices that approval, and a new module or tracker would need it again.
- **A bench test**: none is within reach for months; every figure here is designed and simulated.
- Hardware, tooling and the people who decide; the field placement's own re-derivation is only in the high (its runs started in a window are counted there).
- Today's cell is a line of fixed stations (from v47); the rover and bay analogues re-derived the earlier rover cell. The rail analogue is the one on today's architecture.

## How a new part maps to the analogues

| New part | Analogue | Basis | Why |
|---|---|---|---|
| module | bay | ours | Dimensions: a module of another width changes the pitch along the tube and how many fit a bay, so the cell is planned again at a new count and pitch, as for the 8-module bay. |
| module | rail | ours | Mass and how its frame is joined: other mounting holes and a heavier module need a rail or joint designed for them and the line fitted to it, as for the 850 mm rail (which also re-checked the small arms' payload). |
| tracker | rover | ours | Tube and how the bay leaves: another tube section or height changes how the cell holds the tube and how the rover takes the bay out, as for the rover beneath the modules. |
| tracker | bay | record | Piles: a tracker's pile spacing sets the bay's length and module count; the record ties the 8-module bay to published pile spans (runs 172, 174). |
| tracker | rail | ours | Rail: another tracker's module rail and its joint to the tube, as for the 850 mm rail. |

Basis: **record** where the link is in a commit or run of the record, **ours** where it is our judgement. The figures of each analogue are from the record (ledger and git); which runs count is ours.

## The analogues

| Analogue | Change | First run, dispatched (UTC) | Passing again | Runs counted | $ counted runs + manager share | Hours engineer / wall | $ window: runs + manager | Window hours engineer / wall |
|---|---|---|---|---|---|---|---|---|
| rover | [`6758538`](https://github.com/org-004/solar-bay-assembly/commit/6758538) | 140-a-rover-beneath-the-modules-r1, 2026-12-03 19:52 | v31 [`e5be8c3`](https://github.com/org-004/solar-bay-assembly/commit/e5be8c3), 2026-12-05 00:00, every gate passing | 140, 140 (r2), 145, 163, 166, 173 | $40.01 + $6.66 = $46.67 | 9.7 / 28.1 | $226.70 (33 runs) + $40.11 = $266.81 | 68.9 / 29.3 |
| bay | [`71ade54`](https://github.com/org-004/solar-bay-assembly/commit/71ade54) | 141-the-module-count-a-bay-r1, 2026-12-03 23:37 | v34 [`9968ce4`](https://github.com/org-004/solar-bay-assembly/commit/9968ce4), 2026-12-05 05:05, every gate passing | 141, 172, 174, 176, 196, 197 | $28.41 + $4.43 = $32.84 | 8.3 / 29.5 | $245.56 (35 runs) + $39.82 = $285.38 | 80.4 / 34.5 |
| rail | [`e813306`](https://github.com/org-004/solar-bay-assembly/commit/e813306) | 283-find-a-fastening-set-from-r1, 2026-12-07 22:20 | v48 [`ac30ddc`](https://github.com/org-004/solar-bay-assembly/commit/ac30ddc), 2026-12-08 03:46, every gate passing | 283, 287, 289, 290 | $23.67 + $2.04 = $25.71 | 2.2 / 5.4 | $66.12 (9 runs) + $6.65 = $72.77 | 19.2 / 7.7 |

### rover

**What changed** (record): The rover that carries the bay out of the cell changed from the straddle portal of run 105 to the rover beneath the modules of run 140 (interfaces/README.md, "run 145"): the cell had to be planned again for how the tube is held, where the rover stands and how the bay leaves.

**Passing again**: v31 (rover_cell_v6), the first chosen version on the rover beneath the modules, every gate of its card passing; v30 before it was on the portal.

| Run counted | Program | Outcome | $ | Hours | Dispatched (UTC) | Why (ours) |
|---|---|---|---|---|---|---|
| 140-a-rover-beneath-the-modules-r1 | field-placement | fail | $1.69 | 0.17 | 2026-12-03 19:52 | Sizing the new rover: a new part must first be described. Failed first try; every run of a number is counted. |
| 140-a-rover-beneath-the-modules-r2 | field-placement | done | $5.67 | 0.33 | 2026-12-03 20:03 | Sizing the new rover (docs/rover-beneath). |
| 145-the-rover-beneath-the-r1 | field-placement | partial | $4.95 | 3.65 | 2026-12-03 20:42 | Set the new rover in interfaces/ (6758538); the cell reads its envelope from there. |
| 163-the-rover-cell-re-based-on-r1 | rover-cell | done | $5.63 | 0.60 | 2026-12-04 10:01 | The cell re-based on the new rover: where each arm and the rover go. |
| 166-the-rover-s-place-and-r1 | rover-cell | done | $6.10 | 1.53 | 2026-12-04 10:41 | The rover's place and heading in the lane; v31 carries its heading code (e5be8c3). |
| 173-the-rover-cell-beneath-the-r1 | rover-cell | done | $15.97 | 3.42 | 2026-12-04 20:41 | Planned, verified and registered v31 on main (e5be8c3). |

Left out of the count, in the window:

- 149-clearance-by-c16-50-mm-15-r3: The owner's clearance rule C16, set for every layout whatever the rover; a new part would find it in place.
- 154-the-rover-cell-s-tests-r1: Tests and v30 on the portal: work on the old rover.
- 146-placement-on-the-rover-r5: Field placement's own placing on the new rover; the cell reads none of it (in the high, like 144, 158, 160-162, 178, 179).
- 156-three-arms-kr-210-pin-arms-r1: Layout generator on the rover form (like 150, 157, 164, 165, 167, 175); v31 was planned by hand from r1h, not generated.

Every run of the window not counted (in the high only): 138, 141, 144, 146 (r5), 149 (r3), 150, 151, 154, 156, 157, 158, 160, 161, 162, 164, 165, 167, 169, 171, 172, 174, 175, 176, 178, 179, 181, 182.

### bay

**What changed** (record): A bay of 8 modules beside the bay of 9: the published pile spans (runs 172, 174) leave rows a 9-module bay cannot fill, so the cell must build both, with the tube's length, rails, holes, holds and the bay's mass following the count.

**Passing again**: v34 re-scored: the first chosen card that scores both bay types (seconds a module over the mix), every gate passing; 27bbd50 (run 196) passed at 8 alone.

| Run counted | Program | Outcome | $ | Hours | Dispatched (UTC) | Why (ours) |
|---|---|---|---|---|---|---|
| 141-the-module-count-a-bay-r1 | rover-cell | partial | $10.31 | 5.77 | 2026-12-03 23:37 | The module count a field in reader, checker, planner and model (71ade54). |
| 172-a-10-616-m-span-against-the-r1 | field-placement | done | $2.60 | 0.16 | 2026-12-04 14:00 | The span of a 9-module bay against the published 9.2 m: why an 8-module bay is needed (a tracker's pile spacing). |
| 174-which-bay-a-row-can-be-r1 | field-placement | done | $2.99 | 0.22 | 2026-12-04 15:17 | Which bay a row can be built from: 8 modules with a pile moved. |
| 176-an-8-module-bay-gripped-at-r1 | field-placement | done | $3.94 | 0.45 | 2026-12-04 18:39 | Where the rover grips the 8-module bay (hold_2/hold_6); the cell's 8-module twin grips there (27bbd50). |
| 196-the-chosen-cell-at-8-r1 | rover-cell | done | $3.88 | 1.19 | 2026-12-05 03:23 | The chosen cell at 8 modules, every gate passing (27bbd50). |
| 197-seconds-per-module-over-the-r1 | rover-cell | done | $4.69 | 0.49 | 2026-12-05 04:44 | The card over the mix of 8 and 9 (9968ce4). |

Left out of the count, in the window:

- 181-the-8-module-bay-gripped-at-r1: Field placement's placing of the 8-module bay; the cell reads only the holds of run 176 (in the high).
- 171-where-real-tracker-rows-put-r1: Where the tube joint falls against a pier: the field's joint, not the bay's count (in the high).

Every run of the window not counted (in the high only): 142 (r6), 146 (r5), 149 (r3), 154, 156, 157, 158, 160, 161, 162, 163, 164, 165, 166, 167, 169, 171, 173, 175, 178, 179, 181, 182, 187, 188, 192, 193, 195, 198.

### rail

**What changed** (record): The module rail for the clipped rivet joint at the higher wind rating (+2,800/-2,400 Pa): holes at the module frame's 790 mm span, the hat lengthened to 850 mm and 2.5 mm thick, 5.12 kg with its strap against 2.35 kg (run 287).

**Passing again**: v48 (line G): line F's stations with the 850 mm rail, every gate passing at both bay types.

| Run counted | Program | Outcome | $ | Hours | Dispatched (UTC) | Why (ours) |
|---|---|---|---|---|---|---|
| 283-find-a-fastening-set-from-r1 | rover-cell | done | $3.67 | 0.24 | 2026-12-07 22:20 | What fastening holds a module from below at the higher rating: the rail's requirement. |
| 287-design-the-module-rail-for-r1 | rover-cell | done | $3.74 | 0.26 | 2026-12-08 01:20 | The rail designed and checked (e813306). |
| 289-the-790-rail-s-two-open-r1 | rover-cell | done | $3.53 | 0.16 | 2026-12-08 02:01 | The heavier rail's load on the KR 20's wrist and its gripper (used by v48). |
| 290-shorten-each-stop-of-the-r1 | rover-cell | done | $12.73 | 1.59 | 2026-12-08 02:12 | Line G planned with the rail and registered (ac30ddc). The same run also shortened the stop: its whole cost is counted, an overstatement. |

Left out of the count, in the window:

- 284-plan-the-assembly-line-of-r1: Line F (v47), the old rail's line: the change of architecture the rail was fitted to, not caused by it (in the high).
- 292-keep-13-mm-rail-slots-under-r1: A follow-on question on rail slots; v48 passed without it (in the high).

Every run of the window not counted (in the high only): 279, 284, 285, 291, 292.

## Candidates dropped

| Candidate | Evidence | Why it is dropped (ours) |
|---|---|---|
| two-module-stop | f3352c9 | Line L's two-module gripper (v53, run 331) is a choice of the cell's own design to cut mass in transit; the module, rail, tube and rover it handles did not change. |
| tyre-and-strut | 7e7f871 | The tyre and strut changes (runs 374, 379) touched no field the cell reads (interfaces/README.md: no layout, plan or score moves), so no cell run responded and the passing design stood. |
| module-size | 1213319 | No commit since the bay's parts of 2026-11-24 (before programs) changed the module's size or mass (kModuleLength 2.382, kModuleWidth 1.134, kModuleMass 32.4 in bay/bay_hardware.h). |
| tube-and-piles | 172-a-10-616-m-span-against-the-r1 | No change of the torque tube's section or of pile spacing on its own: the pile spans' effect is the 8-module bay, counted there; the tube's length follows the count. |

## How it is read

- `site/improvement/analogues.csv`: one row a fact. `change`: the commit that set it; `first`: the first run that responded; `passing`: the version and commit where a chosen card passed every gate again (checked here against the card as git holds it); `run`: a run counted, which must have been dispatched in the window; `excluded`: a run of the window left out; `dropped`: a candidate not used; `maps`: what a new part would require.
- Runs and their dollars, hours and outcomes are `site/ledger/runs.csv`; every run of a number counts (a failed first try included). Manager turns are `turns.csv`, summed by program and UTC day; a day is split by hours over a window. The counted share of a program's turns is its counted runs' dollars over all its runs started in the window.
- Wall hours: from the first run's dispatch to the passing commit (window: to the end of the last run started in it). Engineer-hours: the runs' hours in the ledger.

