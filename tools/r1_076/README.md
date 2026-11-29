# Run 076: how far clearance dips between the verifier's samples

Measurement only. Nothing committed on `main` is changed by it: no plan,
layout, version, score or physics record.

- `clearance_dips.cc` (`//:clearance_dips`): replays a committed plan with the
  verifier (`VerifyPlan`, schedule only; the edges check is off because it
  does not depend on the interval) at a sample interval given on the command
  line, and prints the least clearance over the plan, the samples below
  0.015 m and each step's least. It uses two probe fields added to
  `VerifyOptions` on this branch (`sample_s`, `on_sample`), which leave the
  verifier unchanged when unset.
- `plan_layout --sample-s S` (branch only, `PlanOptions::sample_s`): plans with
  the schedule checked every S s, to measure what option (a) costs.
- `run.sh`: one replay from a copied runfiles tree. `summarize.py`: the R1
  table and the R2 list from `results/raw/*.tsv`.
- `results/table.md`: the tables. `results/raw/`: the probe's outputs
  (`<plan>_<interval>.tsv`; v24 = chosen, bor = `_pallet_near_borrowed`,
  v23 = v23; `p05`/`p01` = one bay of v24 planned at 0.05/0.01 s).
