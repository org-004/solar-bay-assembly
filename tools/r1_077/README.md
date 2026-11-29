# Run 077: v25, `_borrowed_early` planned and verified every 0.01 s

Measurement records. What landed in the code is the layout field `sample_s` (`src/layout.h`);
nothing here is built.

- `probe.patch`: run 076's clearance probe (`clearance_dips`, branch `org/076-clearance-dips`):
  the `VerifyOptions::sample_s` and `on_sample` fields, the verifier's use of them, the
  `//:clearance_dips` target and its source. Apply it (`git apply tools/r1_077/probe.patch`) and
  `bazel build --config=opt //:clearance_dips` to replay a committed plan at another interval.
  It is not landed because `src/layout_plan.h` is at its 600-line limit.
- `probe.sh`, `plan.sh`: the commands run (from copied runfiles trees under `/root/work`):
  one probe replay pinned to a core, and one three-bay plan of a seed
  (`--bays 3 --summary --budgets 5000,40000,160000,640000`).
- `results/`: the probe's outputs at 0.001 s (`# least`, `# samples_below`, then each step's
  least) for `_borrowed_early`'s 0.05 s plan of run 075 and for the 0.01 s plans of seeds 1
  and 2, and the plans' summaries of seeds 1 to 3.

| plan | interval | least m (step: pair) | samples < 0.015 m |
|---|---|---|---|
| run 075's, sample_s 0.05, seed 1 | 0.001 s | 0.011391 (13: module arm link 2 to pin arm C nutrunner socket) | 33 |
| run 077's, sample_s 0.01, seed 1 (committed) | 0.001 s | 0.015953 (143: pin arm C link 3 to holder stand 8 saddle) | 0 |
| run 077's, sample_s 0.01, seed 2 | 0.001 s | 0.015953 (143: the same pair) | 0 |
