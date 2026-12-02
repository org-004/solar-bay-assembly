# Run 080's screen of v25 candidates (three bays, seed 1, sample_s 0.05)

Each candidate is v25's layout (`..._pallet_near_borrowed_early`) with the fields named changed and
`sample_s` 0.05. Planned with `plan.sh` (one core each, two side by side, from a copied
`plan_layout.runfiles`); `*.txt` is `plan_layout --summary`, `last6_b4.margins.txt` its `--margins`.
`arm_idle.py <plan>` prints each pin arm's idle time and its last hole step against the release.

| candidate | fields changed | cycle_s | verifies | critical chain | second chain's gap |
|---|---|---:|---|---|---|
| v25 (committed, 0.01 s) | - | 375.27 | yes | module arm -> C's module 8 (57.0 s after set 8) | B 1.94 s (bay 1) |
| `_pins_early` | `order.pin_tools` early | - | blocked, bay 0 | schedule blocked at set module 0 (B's magazine take, A, C wait) | - |
| `_last3` | `order.modules` 4,0,6,5,1,7,2,8,3 | - | blocked, bay 0 | A (locate 2/2) and B (locate 3/3) wait on each other at ~364 s | - |
| `_last6_b4` | `order.modules` 0,3,8,1,5,7,2,4,6 | 391.33 | yes | C's modules 7, 6 -> B's borrowed swages 6/1, 6/0 (12.5 s way wait for C) | C 13.68 s |
| `_last3_a1` | `order.modules` 4,0,6,5,2,7,1,8,3 | three bays unfinished after 40 min; one bay: release ends 403.68 s (v25 361.85) | one bay: yes | B's locate 3/0 waits 6.25 s for A, A's swage 3/1 14.75 s for B | - |
