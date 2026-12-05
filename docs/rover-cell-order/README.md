# The order of module sets on the rover cell (run 142)

Base: `rover_cell_v6` (v31, run 173, one rover, cycle_s 569.64 s seed 1, 570.03 s seed 2).
Result: `rover_cell_v7` (v33, chosen), the same cell with `order.modules`
`0,1,2,3,4,5,7,8,6` -> `0,2,1,3,5,4,7,6,8`: cycle_s 516.92 s (seed 1), 516.85 s (seed 2).

## R1: where v6's pin arms waited

`python3 -B tools/time/account.py rover_cell/plans/rover_cell_v6.json --bay N` (N = 0, 1, 2):
[r1_account_v6.txt](r1_account_v6.txt); per stage, `tools/time/stages.py`:
[r1_stages_v6.txt](r1_stages_v6.txt). The pin arms waited 485-492 s a bay on `module_arm_a`.
In every stage the path ran rails -> the first module's two bolts -> all three of the stage's
module sets in a row (58.8-63.6 s) -> the pin arm whose module was set last (B at stages 1 and
2, 82 s; A at stage 3, 74 s) working it alone.

## R2: candidates, one bay each (v6 bay 0: 572.38 s)

| candidate | order.modules | rail_order | one bay s | why |
|---|---|---|---:|---|
| c1 | 0,2,1, 3,5,4, 7,6,8 | all_rails_then_all_bolts | 519.65 | the pin arm with two modules starts on the first set, the other arm on the second, the first arm's second module last (needed only after its first) |
| c2 | 2,0,1, 5,3,4, 6,7,8 | all_rails_then_all_bolts | 629.01 | run 130's proposal: the single module first |
| c3 | 0,2,1, 3,5,4, 7,6,8 | each_rail_then_its_bolt | 519.65 | c1 with the other rail order: no change (the bolt arm already follows each rail) |
| c4 | 0,2,1, 3,5,4, 6,7,8 | all_rails_then_all_bolts | 534.96 | c1 with module 6 first at stage 3 (takeable after rail 7's bolt) |

Accounts: [screen/](screen/). c1 became `rover_cell_v7`.

## R3, R4

- Three bays, sample_s 0.01: v7 516.92 / 516.85 s against v6 569.64 / 570.03 s (seeds 1 / 2).
  Accounts of bay 0: [account_v7.txt](account_v7.txt) (bays 0-2, seed 1),
  [account_rover_cell_v7_s2_bay0.txt](account_rover_cell_v7_s2_bay0.txt),
  [account_rover_cell_v6_s2_bay0.txt](account_rover_cell_v6_s2_bay0.txt); per stage:
  [stages_v7.txt](stages_v7.txt).
- Margins (`plan_layout <name> --margins`): [margins_v7.csv](margins_v7.csv),
  [margins_v6.csv](margins_v6.csv).

Run 208 searched the order again under `take_ahead` (v35), at 9 and 8 modules: no order beats
142's; [take_ahead.md](take_ahead.md), candidates by [make_orders.py](make_orders.py).
