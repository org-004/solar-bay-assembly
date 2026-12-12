"""Task 471: from a count's record (count_faults --out R.json), the grips it measured and what they give at any wet
share. Stdlib only.

    python3 -I expected.py R.json[.gz] [R.json ...]   (counts/*.json.gz: this study's records)

For each record: the takes, the friction the cups needed (largest per take, the count's grips table), the takes
whose cup was pulled off (peel >= 1), and the grip slips a take would make on dry glass (friction 0.5, captures.csv
cup_friction_dry) and on wet glass, as an expectation over the wet friction's spread (uniform 0.2-0.3: captures.csv
cup_friction_wet 0.25 and disturbances.csv cup_friction_wet +-0.05): P(slip | wet) is the mean over the takes of
P(mu <= needed). Then per 1,000 modules at the shares of wet_share.md: 0.1214 (no roof), 0.0340 (roof), and the
count itself (its own draws of which bays were wet).
"""

import gzip
import json
import sys

DRY, WET_LO, WET_HI = 0.5, 0.20, 0.30


def p_wet(f):
    return min(1.0, max(0.0, (f - WET_LO) / (WET_HI - WET_LO)))


def main(argv):
    print(
        "%-26s %6s %8s %8s %6s %9s %9s %9s %9s %9s"
        % (
            "record",
            "takes",
            "med need",
            "max need",
            "peel",
            "P(s|dry)",
            "P(s|wet)",
            "/1000 s=.1214",
            "/1000 s=.034",
            "count",
        )
    )
    for path in argv:
        r = json.load(gzip.open(path, "rt") if path.endswith(".gz") else open(path))
        g = r["grips"]
        cols = g["columns"]
        rows = [dict(zip(cols, x)) for x in g["takes"]]
        f = sorted(x["friction_needed"] for x in rows)
        peel = sum(1 for x in rows if x["peel"] >= 1.0)
        dry = sum(
            1.0 if (x["friction_needed"] >= DRY or x["peel"] >= 1.0) else 0.0 for x in rows
        ) / len(rows)
        wet = sum(1.0 if x["peel"] >= 1.0 else p_wet(x["friction_needed"]) for x in rows) / len(
            rows
        )
        per = lambda s: 1000.0 * (s * wet + (1 - s) * dry)
        slips = (
            sum(1 for x in r["faults"] if x.get("kind") == "grip_slip")
            if isinstance(r.get("faults"), list)
            else None
        )
        print(
            "%-26s %6d %8.4f %8.4f %6d %9.4f %9.4f %9.1f %9.1f %9s"
            % (
                path.split("/")[-1][:26],
                len(rows),
                f[len(f) // 2],
                f[-1],
                peel,
                dry,
                wet,
                per(0.1214),
                per(0.0340),
                "%s/%s" % (r.get("faults_total"), r.get("modules")),
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
