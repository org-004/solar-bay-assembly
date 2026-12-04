# Run 165: a floor on a three-arm rover cell's bay time (scratch, not for main)

Branch from `b9927f6` (constraint-set/1's pinned checker). The `# bay time` the harness caps is
`check_layout`'s time model (`src/layout_check.cc` TimeRows/PhaseTime), not `plan_layout`.

    bazel build --config=opt --jobs=3 //:check_layout
    probes_165/t.sh v3s_opp8 | grep '^# bay time'            # 421.8 s, ~20 s
    probes_165/t.sh v3s_opp8 | python3 probes_165/critical.py /dev/stdin   # critical chain by stage
    FULL=1 probes_165/t.sh v3s_opp8 | grep -c ',fail,'          # full check, ~4 min
    python3 probes_165/floor.py                                 # duty splits under the model (2 min)

Layouts (all three arms: module_arm KR 210, pin_arm_a and pin_arm_b KR 20 unless `u`: UR10e):

| layout | from | change | bay time (s) |
|---|---|---|---|
| p_rv_025 | generate.build(rv_025), run 156's mirrored cell | none | 518.5 |
| p_rv_013 | generate.build(rv_013), run 156's one pin arm | none | 608.1 |
| v_rail | p_rv_025 | holes 4m+0,1 by a, 4m+2,3 by b; tracks a hi 1.0, b lo -1.2 (beams overlap) | 440.2 |
| v_rail_ba | v_rail | every strap bolt by a | 424.3 |
| v_rail_tc0 | v_rail | tool_change_s 0 | 394.8 |
| v3s_opp8 | v_rail_tc0 | pin_arm_b moved to v2's -X lane-floor place (x -1.11), pin tool only, holes only; a bolts all; pins_1 nest at -X; tool_change_s 8 | 421.8 |
| v3s_opp | v3s_opp8 | tool_change_s 0 | 392.3 |
| v2s_tc0 / v2s_tc8 | v_rail_tc0 / v_rail | two stages: rails 0-4 + modules 0-3 at offset 0, rails 5-9 + modules 4-8 at -5.12 m; module arm's rail_set/module_set stops dropped; order dropped; pin tracks -2.9..1.3 / -1.3..2.9 | 368.2 / 384.2 |
| v2s_share | v2s_tc0 | pin_arm_b rides pin_arm_a's beam (shares_beam_with) | 365.1 |
| v2s_opp / v2s_opp8 | v2s_tc0 | as v3s_opp, a's track -2.8..2.8 | 365.4 / 380.2 |
| u_rv_025, u_rail, u2s_tc0 | generate.build(rv_025 with UR10e pin arms) | as v_rail_ba / v2s_tc0 | 512.0 / 427.0 (1 pose missing) / 369.7 |
| **v3s_opp8c** | v3s_opp8 | b's wait joint 3 at 164 deg (10 deg margin), pins_1 nest at (-0.41, 2.3, 0.5), beams 0.5 m longer than their tracks, one_posture_per_module dropped: **conforms to rv_025** (conform_rover.differences + conform.tool_differences: none) | **421.8**, `FULL=1 probes_165/t.sh v3s_opp8c`: exit 0, 994 rows pass, 0 fail |

`floor_out.txt`: `python3 probes_165/floor.py` (duty splits x 2 or 3 stages x move model x tool change).
Not checked by the pinned checker (refuse by hand before scoring): pin_arm_b's beam and stowed arm in transit
on platform a's deck beside the module arm's beam (89 mm apart in plan); no pin lane item feeds the -X nest.
