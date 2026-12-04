"""R5: the score vector from a CSV: success rate, PAR-2 wall time, total
dollars and median bay time of valid layouts, each with a bootstrap 95 %
interval over sets, public and held-out apart, never one number. The rows
carry constraint-set/1's ids (rv_ public, rh_ held-out)."""

import os
import subprocess
import sys

import bench_testing as bt
import harness
import score


def row(sid, valid, wall, dollars, bay):
    r = {c: "" for c in harness.COLUMNS}
    r.update({"set": sid, "group": "held-out" if sid.startswith("rh_") else "public",
              "tier": "anchor" if sid < "rv_002" else "loose", "valid": valid,
              "wall_s": str(wall), "dollars": str(dollars), "bay_time_s": str(bay) if bay else ""})
    return r


ROWS = [row("rv_000", "1", 100.0, 0.5, 600.0), row("rv_001", "1", 300.0, 1.0, 700.0),
        row("rv_002", "0", 1200.0, 2.0, None), row("rv_003", "1", 200.0, 0.5, 650.0),
        row("rh_000", "0", 50.0, 0.25, None), row("rh_001", "1", 400.0, 1.0, 800.0)]


def test_point_figures():
    pub = [r for r in ROWS if r["group"] == "public"]
    assert score.success_rate(pub) == 0.75
    assert score.par2_wall_s(pub) == (100 + 300 + 2400 + 200) / 4
    assert score.total_dollars(pub) == 4.0
    assert score.median_bay_time_s(pub) == 650.0
    ho = [r for r in ROWS if r["group"] == "held-out"]
    assert score.par2_wall_s(ho) == (2400 + 400) / 2 and score.median_bay_time_s(ho) == 800.0


def test_groups_apart_with_intervals():
    result = score.score(ROWS, reps=500)
    assert list(result) == ["public", "held-out", "public anchors", "public drawn"]
    for name, (n, figures) in result.items():
        assert sorted(figures) == sorted(m for m, _, _ in score.MEASURES)
        for v, ci in figures.values():
            assert ci[0] <= v <= ci[1], (name, v, ci)
    assert result["public"][0] == 4 and result["held-out"][0] == 2
    assert result["public anchors"][1]["success_rate"] == (1.0, (1.0, 1.0))


def test_the_command_prints_one_line_per_group():
    d = bt.tmpdir()
    path = os.path.join(d, "results.csv")
    harness.write_rows(path, ROWS)
    p = subprocess.run([bt.PY, os.path.join(bt.BENCH, "score.py"), path, "--reps", "200"],
                       stdout=subprocess.PIPE, text=True, check=True)
    lines = p.stdout.splitlines()
    assert lines[0].split()[:6] == ["sets", "n", "success_rate", "par2_wall_s", "total_dollars",
                                    "median_bay_time_s"], lines[0]
    assert [l.split()[0] for l in lines[1:]] == ["public", "held-out", "public", "public"], lines
    assert lines[1].split()[2] == "0.750", lines[1]


if __name__ == "__main__":
    sys.exit(bt.run([test_point_figures, test_groups_apart_with_intervals,
                     test_the_command_prints_one_line_per_group]))
