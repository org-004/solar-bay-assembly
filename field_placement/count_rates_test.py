"""count_rates.py's rule on made-up records (task 513, R3): the rates, the site-cluster intervals and the
paired difference, against figures worked by hand."""

import os
import subprocess
import sys
import tempfile

SCRIPT = os.path.join("field_placement", "count_rates.py")


def record(path, faults):
    """Two sites of two bays a type; `faults` the set of (site, p, type) that fault."""
    with open(path, "w") as f:
        f.write("# fault_count: made up\n\nbays (...):\n")
        for s in range(2):
            for p in range(2):
                for t in (9, 8):
                    f.write(
                        "bay %d %d %d interior_north %s 12.0000 700.0 Z_far 50.0 - -\n"
                        % (s, p, t, "fault" if (s, p, t) in faults else "ok")
                    )
        f.write("bay 9: 1 of 4: 250.00 per 1,000; needs a person 0\n")  # a totals line, not a bay


def run(*args):
    p = subprocess.run([sys.executable, "-I", SCRIPT] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout


def check(ok, what):
    if not ok:
        sys.exit("count_rates_test: " + what)


def main():
    tmp = os.environ.get("TEST_TMPDIR") or tempfile.mkdtemp()
    a, b = os.path.join(tmp, "a.txt"), os.path.join(tmp, "b.txt")
    record(a, {(0, 0, 9), (0, 1, 9)})
    record(b, {(0, 0, 9), (1, 0, 9), (1, 1, 8)})
    code, out = run(a)
    check(code == 0, "one record: exit %d" % code)
    # The 9: 2 of 4 at one site: p 0.5, site sums (2, 0) of (2, 2): var = 2/1 * (1 + 1) / 16 = 0.25, se 0.5.
    check(
        "rate A 9      2 of    4:  500.00 per 1,000, 95 % -480.00..1480.00 (se 500.00 over 2 sites; binomial 250.00, x2.00)"
        in out,
        "the 9's rate:\n" + out,
    )
    code, out = run(a, b)
    check(code == 0, "two records: exit %d" % code)
    # The mix, paired: d_s = (-1, +2) of (4, 4), d = 1/8; var = 2 * ((-1.5)^2 + 1.5^2) / 64 = 0.140625, se 0.375.
    check(
        "diff mix B - A = +125.00 per 1,000 (A 250.00, B 375.00 on 8 bays), 95 % -610.00..+860.00; flips 3 "
        "(37.50 % of bays: 2 gained, 1 lost)" in out,
        "the paired mix:\n" + out,
    )
    check("not moved" in out.splitlines()[-1], "the mix moved:\n" + out)
    code, out = run(a, "--sites", "1:2")
    check(code == 0 and "rate A mix    0 of    4" in out, "--sites 1:2:\n" + out)
    check(
        run(a, "--bad")[0] == 2 and run(os.path.join(tmp, "none.txt"))[0] == 2,
        "a wrong argument exits 0",
    )
    print("count_rates_test: ok")


if __name__ == "__main__":
    main()
