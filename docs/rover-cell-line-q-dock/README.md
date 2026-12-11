# Line Q docked: the opened pallet held on a leaned-back dock (task 490)

Line Q with SAXM cups (task 484, v61, chosen) with task 487's hold of the opened pallet as **layout
data**: each module pallet stands on a dock whose top is hinged at its back edge on the pallet's two
stands, lifted at the front to **15 deg** (LONGi's "support at 75 deg"), with a **1.134 m plate**
behind the stack. The takes are planned at the tilt; the fault count holds each stack as its layout
docks it. Study and model: `docs/rover-cell-pallet-wind/README.md` (task 487).

    python3 -I docs/rover-cell-line-q-dock/make_line_q_dock.py   # rover_cell/layouts/rover_cell_line_q_dock.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_q_dock

## On main with this task

- Task 487's pallet stack (`physics/pallet_stack.{h,cc}`, `physics/fault_pallet.cc`, `pallet_probe`,
  rows `pallet_fallen` and `pallet_moved`, eight capture rows) is in the count **by default**;
  `count_faults --no-pallet` gives the count as before 487. `--pallet-hold HOLD` overrides the hold;
  the default `layout` holds each pallet as its layout's `dock` says (`backstop:<lean>,plate:<m>`), a
  pallet without one not at all. `--pallet-only --pallet-sweep 'layout@0,2,..'` sweeps gusts on it.
- A pallet's optional `dock` (`layout/pallet_dock.h`; `lean_deg`, `plate_m`, `mass_kg`, `rack`,
  `stowed` boxes, `how`, `basis`, `source`): the checker's take points (`UprightTake`), the model's
  pallet (the top and plate as geoms of the pallet, its modules in a body turned by `DeckTurn`), the
  scene (the top and plate are obstacles, in the take's working zone, and what the held module stands
  and leans on), physics' carried module, the transport rows (the stowed boxes on their platform,
  their mass) all read it. Without a dock every take is bit for bit as before
  (`//layout:pallet_dock_test`).
- The pallet stack measures the force on its plate (`pallet_plate` margin, 0.05 s means).

## The dock (ours unless said)

| Item | Value | Basis |
|---|---|---|
| Lean | 15 deg, top hinged at its back edge, front lifted by a jack | task 487: 0 pallet faults at 12.5 and 15 deg; LONGi support at 75 deg |
| Stands' deck | 0.50 m (Q: 0.752; Uline H-2508 10-35 in) | at 0.752 the front takes stand 0.31 m higher and the KR 210's elbow comes 14-19 mm from the canopy roof on their retreats; at 0.44 the last take loses joint 2's margin with the platforms 25 mm closer; 0.48-0.51 pass |
| Take | onto the glass at the tilt; retreat 0.4 m at 60 deg to the glass in the tool's frame (Q: 45), i.e. Q's 45 deg up and toward the cell in the world | the same world leg as Q's |
| Plate | 1.134 m high, 40 mm, 5 mm behind the last module | the last take's glass is 35 mm from the plate (module 30 mm + 5 mm), in the take's working zone (C16 15 mm) |
| Mass a platform | top 49 kg + jack 15 + plate 60 = 124 kg | `rover_cell/mass/rows.csv`, ours (487's sizing) |
| Stowed | top and plate folded, 0.12 x 2.50 x 1.22 m on its long edge along the platform's outer edge (a: x -3.03, b: x 3.03), inside the canopy's mast nests, clear of the ports' zones | transport rows pass (envelope, on the deck); the Uline stands travel as before |
| Plate load | 2.96 kN by statics (36 x 32.4 kg x g x sin 15); physics: at most 2.97 kN over the count | against LONGi's >= 6.5 kN support |

## Figures (seed 1 unless said)

| | Q with SAXM cups (v61) | Q docked |
|---|---|---|
| fault count, 153 modules (pallets and 431's looks in) | **337** (2,202.6 / 1,000: 240 `pallet_fallen`, 82 `pallet_moved`, 15 `look_retried`; causes wind_gust 170, the take 152, look misses 15) | **15** (98.0 / 1,000: 15 `look_retried`, recovered; **0 pallet faults**) |
| pallet room (turn, of 3 deg) | faults | 0.81 deg turned, 2.19 deg room |
| plate load (of 6.5 kN) | - | 2.97 kN, 3.53 kN room |
| fixed gusts 0, 2, 4, 6, 8, 10, 12 m/s (pallets only) | 487: 0, 0, 529, 1,608, 2,281, 4,059, 8,065 / 1,000 | 0 at every gust; next module's turn after a retreat 0.79 deg |
| cycle_s, bay of 9 / 8 | 143.13 / 135.93 | 145.27 / 134.93 |
| s a module over the mix (< 18.0) | 16.415 | 16.482 (+0.067) |
| seed 2: bay of 9 / 8, mix | 141.88 / 134.38, 16.251 | 146.02 / 134.52, 16.502 |
| mixed runs 999888 / 888999, s a bay | 135.77 / 135.69 | 136.38 / 139.54 |
| platforms a / b (<= 10,700 kg) | 7,105.5 / 6,288.1 | 7,229.5 / 6,412.1 |
| least clearance / work clearance | 53.0 / 18.7 mm | 53.0 / 18.7 mm |
| motor torque ratio (worst, limit) | 0.9112 / 0.93 | 0.9112 / 0.93 |
| physics on bay 0, 9 / 8 | 0 clips | 0 clips (131 / 117 steps), share 0.887 / 0.864 |
| module arms' motors in the count (of 1.0) | a 0.9662, b 0.9591 | a 0.9578, b 0.9622 |

The count: `count_faults rover_cell_line_q_dock --slots 7.1x13.5 --threads 3 --write`, 18 bays, 153
modules, 3,545 s beside the other at 3 threads; Q with SAXM cups the same on this tree (3,530 s;
`rover_cell/faults/rover_cell_line_q_saxm.json` re-recorded with the pallets in). Before task 431's looks
merged in: 0 against 322 (the pallets alone). At 0 % look misses the dock counts 0; at 1 % (the table's) the
retries add 0.098 s a module (16.580 as counted, an upper bound). The seconds:
+2.14 s on the bay of 9 and -1.00 s on the bay of 8 at seed 1, +4.14 / +0.14 at seed 2: within the
planner's draw on changed take poses (`planner-quirks.md`: ~0.2 s a module is seed noise).

## Ours, said so

The dock's kilograms, jack, hinge line and stowed place; the 0.50 m stands; the plate's 6.5 kN
rating (LONGi's support figure taken as the plate's design load). Not re-run on the new plans:
`skid.py` with `base_wrench` (the module arms' takes move; the skid rows are v61's). The bench test
of task 487 (an opened pallet on a 15 deg dock in a 12 m/s wind) is the owner's.
