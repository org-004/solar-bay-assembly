# layout_gen/rover/probes_157/

Run 157: is a layout shown, refuted or open at each untried extreme of `constraint-set/1`, and
do shown extremes compose. Every check is `check_layout` of the pinned commit `b9927f6`, every
row (1,001 on `rover_cell_v2`'s form). Nothing here changes the generator, the harness, the sets
or the checker.

```
python3 layout_gen/rover/probes_157/check.py r157_lane_4_3      # any name in layouts/
python3 layout_gen/rover/probes_157/map.py [--held-out-seed 157157]
python3 layout_gen/rover/probes_157/run.py <probe.py args> --patch "import variants; variants.NAME(lay)"
```

- `check.py` builds `//:check_layout` of `b9927f6` once (git archive into
  `~/.cache/layout_gen_bench/checker-<sha>`; main's `harness.py` asks that tree for
  `//layout:check_layout`, which `b9927f6` does not have) and checks `layouts/NAME.json`.
- `run.py` is `probe.py` with lane moves registered above 4.2 m and a tube-height move for
  ranges below 1.505 m or above 1.85 m; `variants.py` holds each extreme's changes.
- `map.py` classifies sets: shown, refuted, open with the moves they lack and whose they are.

## Extremes (R1), each on `rv_000` changed in those figures

| Extreme | Answer | Binding row and figure | Layout / check wall |
|---|---|---|---|
| lane 4.5 m (4.45-4.55) | **refuted on a platform**; open with a module arm inside the portal (untried) | module arm reach at every rail_set/module_set: 20 mm short with platform b at 4.55 m, 44 mm short with the rover 100 mm away (76-80 rows); at the rover's place 12 mm short before the levers | full 157 s: 994/1,001 |
| lane 4.3 m (4.25-4.35) | **shown** | rack b envelope across 1.0 mm (module arm base over the deck edge) | `r157_lane_4_3`, 477.2 s bay, 154 s |
| joint margin 15 deg | **shown** | rover across -100 / along +100: 15.2 mm (limit 15) | `r157_joint_margin_15`, 476.0 s, 168 s |
| joint margin 12 deg | **shown** (15 deg design) | 15.2 mm, as above | `r157_joint_margin_12`, 478.3 s, 305 s |
| clearance 29.5 mm | **refuted** | pin nose to the next module's flange: 29.0 mm with a 1 mm nose; only a 0.1 mm nose passes | screens 9 s |
| clearance 27 mm | **refuted** | same row: 25.8 mm with a 6.35 mm nose (25.4 mm with 7 mm); passes only with a 1 mm nose | screens 9 s |
| tube 1.40-1.45 m | **shown** | rover across -100 / along +100: 15.19 mm | `r157_tube_1_40_1_45`, 478.3 s, 177 s |
| tube 2.05-2.10 m | **shown** | rover across -100 / along +100: 15.19 mm; module arm stow top 87.5 mm under 2.896 m | `r157_tube_2_05_2_10`, 478.1 s, 160 s |

**Lane 4.5 m.** Levers tried, each a separate variant: the tube 1.40 to 1.80 m (best 1.40: 12
-> 0 mm short at the rover's place), the module arm 18 mm nearer the axis (its base box then 1 mm
inside platform b's lane edge in transit: the transport envelope row), the arm -0.1 to +0.3 m
higher (with the level stow pose; 44 to 51 mm short, no gain), the rail_set stops dropped (track
searched). The same reach rows bind in each. Argument: the rail_set and module_set points lie on
the tube's axis, which the rover may stop 100 mm toward platform a; the module arm's axis 1 cannot
stand nearer platform b's lane edge than its base box allows in transit (0.431 m), so at 4.5 m it
stands at x 2.682 m, 2.78 m across from the farthest point (rover 100 mm away; 2.73 m with
platform b at the band's 4.55 m); the KR 210 R2700-2 with its vertical gripper reaches between
2.682 m (passes: 4.3 m with the rover 100 mm away) and 2.732 m (fails) across. No other KR 210 placement off the lane floor exists; the
strip between the portal's legs (x 1.75 m + 0.10 m error) and platform b's edge (2.225 m at
4.45 m) is 0.36 m, under the KR 210 base's 0.86 m. Inside the portal (|x| < 1.37 m, where the pin
and bolt arms stand) a KR 210 is not refuted: not built.

**Clearance.** The nose works 5 mm below the rail's site, on the hole's axis (`WorkPoints`); at
the tightest hole the next module's flange stands about 29.5 mm from that axis (0.1 mm nose: passes
29.5 mm; 1 mm: 29.0 mm). A nose that carries the 6.35 mm pin is at least 6.35 mm across: 25.8 mm
measured (square, the spin the IK takes), 26.4 mm at best (round). So above about 26 mm no tool
holding today's pin passes, and at 29.5 mm none at all (101's 26.5 / 29.6 mm on two racks).
A 6.35 mm nose fails 27 mm on 252 rows (locate, pin, swage, their legs).

## Composition (R3)

Rows at `b9927f6` (`src/layout_check.h`, `src/layout_rover_rows.h`):

- **Sum over a platform:** the transport mass rows only (rack a 706 kg, rack b 2,841 kg of
  13,608 kg here). The bay time sums the steps but has no checker limit; a set's
  `bay_time_cap_s` (480 / 450 s) is a sum over the cell held by the harness.
- **The rover's own rows:** lane (rover body to the platforms at `width_lo_m` and +/-100 mm:
  25.00 mm at 3.775 m, so a 3.8 m set takes at most 25 mm clearance from this row alone),
  payload, tube axis height, deck below the tube: each a function of one figure.
- **Per mechanism:** reach (and the joint margin in every IK solve), load, allowed, hold, time.
- **Least distance over pairs:** clearance, approach, ways, port; the gap rows (platform b at the
  lane band's ends and +/-misalign) and the rover rows (+/-100 mm across and along) rerun them.

So extremes compose without a check only when their moves change disjoint mechanisms and no
pair between them is near its limit. Here the lane and the joint margin both bind one row of
one mechanism (the module arm's reach at its joint 2), and the lane, the tube height and the
joint margin all move the module arm, the pallet or a wait pose: none of those pairs is
guaranteed. Restating end frames (no geometry) composes with anything; misalign moves only what
stands beyond platform b's ends and composes except with the pallet's other moves (the joint
margin's): the pallet offsets then add.

| Composition | Result |
|---|---|
| lane 4.3 m + clearance 25 mm + misalign 50 mm + tube 1.40-1.45 m + end frames dropped, 5 deg | **shown**, `r157_comp_lane_4_3_c25_m50_tube_low`, 1,001/1,001, 478.5 s, 251 s |
| joint margin 15 deg + clearance 25 mm + misalign 50 mm + tube 2.05-2.10 m + end frames dropped, lane 3.8 m | **shown**, `r157_comp_jm15_c25_m50_tube_high`, 1,001/1,001, 478.2 s, 282 s |
| the first + joint margin 15 deg | fails: 7 rows, module arm rail_set not reached at platform b 4.35 m and rover -100 mm (76 sub-rows each) |
| the first + joint margin 10 deg | fails: 3 rows, rover across -100 mm, the same 76 sub-rows |
| lane 4.2 m + tube 1.75-2.05 m (`rv_028`'s pair) | **shown** with the module arm 0.10 m higher and the level stow pose, `r157_lane_4_2_tube_1_75`, 478.3 s; without the 0.10 m: 38 sub-rows (approach legs) at rover -100 mm |

The lane above 4.2 m and the joint margin above 5 deg do not compose with today's module arm; the
lane above 4.2 m needs the tube low (1.40 m at 4.3 m); every other shown extreme composes in
the two checked layouts.

## Checker gaps held by hand

- Stowed things on one platform are not checked against each other. Only the tube-top move
  changes a stow pose (the module arm's, upper arm level along -Y at x 2.35 m): the other thing
  stowed on platform b, the bolt arm, stands at x 3.9 m (its links within 0.2 m of it), 0.75 m
  or more away across.
- No port frame is turned; the pallet moves with its dock along Y only, its zone unchanged.
