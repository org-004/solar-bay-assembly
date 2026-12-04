# probes_175: which moves the rover generator lacks, over 1,000 held-out draws (run 175)

Read-only against main `7760a83` (`layout_gen/` identical to `e04f590`, run 164). Nothing under
`layout_gen/` is changed; these scripts import it.

```
python3 probes_175/sample.py --seeds 175001-175100 --csv probes_175/draws.csv --md probes_175/tables.md   # R1, R2 (~1 min, no checker)
python3 probes_175/sample.py --public --csv probes_175/public.csv --md probes_175/public.md              # R5
python3 probes_175/contexts.py --top 8                                                                   # sides of the draws each move unlocks
python3 probes_175/check.py --csv probes_175/draws.csv --out probes_175/checks.csv \
    --full loose=3,nominal=6,tight=6 --pick-seed 175175                                                  # R3 (~75 min, b9927f6)
```

- `sample.py`: draws with `draw_1.held_out_sets(seed)`, plans with `generate.build` and the
  conformity test `generate.main` runs; stops where `generate.main` would call `full_check`.
  Signatures iterate: the generator names a shown move's refusal only up to the first it meets,
  so the named moves are added and the draw planned again until it plans.
  Gains: `generate.build` re-run with a move's keys appended to `generate.SHOWN` and its refusals
  made no-ops. "Plannable" is a layout from `build`, not a passing one.
- `check.py`: rebuilds the layout `generate.py` writes and runs `check_layout` at `b9927f6`
  (harness clean build): `--checks time --steps` on every plannable draw with a bay-time cap,
  every row on a random 3/6/6 sample. One call at a time.
- `contexts.py`: the README's per-side findings (KR 210 only, modules and rails on opposite X
  sides, pins with modules or rails on one X side) among the draws each move unlocks.

After a build, rerun `sample.py` (and `check.py` with a new `--out`) to see the move's effect.
Results: `tables.md`, `public.md`, `contexts.txt`, `checks.csv`; the run's report holds the reading.
