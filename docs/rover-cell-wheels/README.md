# The rover's wheels in the checked outline (task 436)

The checker checked the line's rover as one body box 5.20 x 1.40 x 0.70 m. The envelope's wheel
(`interfaces/rover_envelope.json`: 180/90-16, 0.728 m across, 0.180 m wide, wheelbase 4.60 m,
track 1.10 m) stands 64 mm beyond each end of that box and 28 mm above its top. Since task 436 a
line's rover (`layout/layout_rover.h`, `Rover::wheels`) has four wheel boxes at the corners, read
from the envelope at load time, never written in a layout: 5.328 m over the wheels. The body box
is unchanged. The cells before the lines (v46 and older) keep the body alone (below).

## The chosen line, P (v58), before and after

Every C16 row whose figure changed (`check_layout`, limit 0.050 m; all pass):

| row | 9 modules | 8 modules | nearest pair after |
|---|---|---|---|
| ways rover back | 0.1936 -> 0.1690 | 0.1936 -> 0.1690 | wheel to rivet_arm_1a link 2 |
| ways stage 2 to 3, 3 to 4, 4 to 5, 5 to 6 | 0.1839 -> 0.1690 | 0.1839 -> 0.1690 | wheel to rivet_arm_0b / 1a link 2 |
| ways stage 3 and 5: rover at rest | 0.1948 -> 0.1690 | 0.1948 -> 0.1690 | wheel to rivet arm link 2 |
| ways stage 1: rover at rest, tube in | 0.4350 -> 0.4188 | (unchanged 0.2205) | wheel to platform a's side rail |
| ways stage 6: rover at rest | - | 0.9762 -> 0.9303 | wheel to platform a's side rail |
| rover second rover | 6.5740 (unchanged) | 7.7180 (unchanged) | the bays bind, not the bodies |

Rows: 951 (9) and 918 (8), 0 fail, before and after. The rover-error variants' least figures
are unchanged (heading -1.00 deg: 0.0500 m at a strap-bolt approach, not a wheel); under heading
1.00 deg with 100 mm across, the variant's largest drop is now ways stage 4: rover at rest,
0.1948 -> 0.0752 m (8 modules; before, rover back to 0.0523, still that variant's least).

- Scorecards (`score_layout --write`): byte-identical; least clearance 0.0530, work clearance
  0.0187, torque 0.9112 of 0.93; 16.034 s a module over the mix; platforms 5,554.6 / 4,737.2 kg.
- Planner: the 3-bay plans of both types replanned with the wheels equal the committed plans in
  every pose and second (only collision-query counts differ); the mixed runs 999888 / 888999 give
  the same output as `docs/rover-cell-line-mixed/` but for planning time.
- Faults (`count_faults rover_cell_line_p --slots 7.1x13.5`): 0 in 153 modules, the record equal
  to `rover_cell/faults/rover_cell_line_p.json` in every field but its command; no clearance fault.

Nothing moved: no new version.

## The cells before the lines

With the wheels, v46 (`rover_cell_v17_legs`, the tests' reference layout) fails C16: its committed
plan comes to 0.0464 m (pin_arm_b link 3 to a wheel) and its mixed plan to -0.0076 m (a touch);
`rover_cell_first` (body 1.20 m wide, narrower than the 1.28 m over the tyres) fails its rover
variants. They were registered on run 140's 0.58 m wheel, inside the body box, and are kept that
way: every line (F onward) has the wheels and passes as before.
